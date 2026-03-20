"""
dimension_analyzer.py
---------------------
Accumulates per-frame Gemini analysis results into a persistent JSON
**knowledge base** that captures engineering dimensions and architectural
patterns for the entire recorded 360° scene.

The knowledge base records:

* **Facade elements** — merged across frames; repeated observations strengthen
  the dimension estimates via a confidence-weighted average.
* **Surface patterns** — unique patterns identified across all frames.
* **Architectural style** — voted from all frame observations.
* **Analysis statistics** — frame count, viewpoint coverage, overall
  confidence, etc.

The knowledge base is saved to a JSON file after every update so that the
pipeline can be resumed if interrupted.
"""

from __future__ import annotations

import json
import logging
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from .utils import ensure_dir

logger = logging.getLogger(__name__)


class DimensionAnalyzer:
    """Build and maintain a knowledge base of facade dimensions and patterns.

    Parameters
    ----------
    knowledge_base_path:
        Path to the JSON file used to persist the knowledge base.
    confidence_threshold:
        Minimum Gemini confidence score (0.0–1.0) for a dimension measurement
        to be included in the aggregate estimates.
    """

    def __init__(
        self,
        knowledge_base_path: str | Path = "output/knowledge_base.json",
        confidence_threshold: float = 0.6,
    ) -> None:
        self.knowledge_base_path = Path(knowledge_base_path)
        self.confidence_threshold = confidence_threshold
        ensure_dir(self.knowledge_base_path.parent)

        # In-memory knowledge base
        self._kb: dict[str, Any] = self._load_or_init()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def update(self, analyses: list[dict[str, Any]]) -> None:
        """Incorporate a list of Gemini analysis dicts into the knowledge base.

        Typically called once per video frame with the analyses for all
        viewpoints of that frame.

        Parameters
        ----------
        analyses:
            List of dicts as returned by
            :meth:`~villa_360_analyzer.gemini_analyzer.GeminiAnalyzer.analyse_frame_all_viewpoints`.
        """
        for analysis in analyses:
            if analysis.get("parse_error"):
                logger.warning(
                    "Skipping analysis with parse error (frame %s / viewpoint '%s').",
                    analysis.get("_meta", {}).get("frame_index", "?"),
                    analysis.get("_meta", {}).get("viewpoint_name", "?"),
                )
                continue

            self._ingest_facade_elements(analysis.get("facade_elements", []))
            self._ingest_surface_patterns(analysis.get("surface_patterns", []))
            self._ingest_style_vote(analysis.get("overall_style", ""))
            self._ingest_spatial_relationships(
                analysis.get("spatial_relationships", [])
            )

            meta = analysis.get("_meta", {})
            self._kb["frames_processed"].add(meta.get("frame_index", -1))
            self._kb["viewpoints_seen"].add(meta.get("viewpoint_name", ""))
            self._kb["total_observations"] += 1

        self.save()

    def get_summary(self) -> dict[str, Any]:
        """Return a serialisable summary of the current knowledge base.

        Returns
        -------
        dict
            Human-readable summary suitable for JSON serialisation.
        """
        return self._serialise()

    def save(self) -> None:
        """Persist the current knowledge base to :attr:`knowledge_base_path`."""
        serialisable = self._serialise()
        with self.knowledge_base_path.open("w", encoding="utf-8") as fh:
            json.dump(serialisable, fh, indent=2, ensure_ascii=False)
        logger.debug("Knowledge base saved → %s", self.knowledge_base_path)

    def print_summary(self) -> None:
        """Log a human-readable summary of the knowledge base to the console."""
        summary = self.get_summary()
        logger.info("=" * 60)
        logger.info("Knowledge Base Summary")
        logger.info("=" * 60)
        logger.info("Frames processed : %d", summary["frames_processed"])
        logger.info("Viewpoints seen  : %s", ", ".join(summary["viewpoints_seen"]))
        logger.info("Total observations: %d", summary["total_observations"])
        logger.info("Dominant style   : %s", summary["dominant_style"])
        logger.info("Facade elements  : %d unique types", len(summary["facade_elements"]))
        logger.info("Surface patterns : %d unique types", len(summary["surface_patterns"]))
        logger.info("=" * 60)

    # ------------------------------------------------------------------
    # Ingestion helpers
    # ------------------------------------------------------------------

    def _ingest_facade_elements(self, elements: list[dict]) -> None:
        """Merge *elements* into the accumulated facade element records."""
        for elem in elements:
            etype = elem.get("type", "unknown").strip().lower()
            confidence = float(elem.get("confidence", 0.0))
            if confidence < self.confidence_threshold:
                continue

            dims = elem.get("estimated_dimensions", {})
            record = self._kb["facade_elements"].setdefault(
                etype,
                {
                    "type": etype,
                    "observations": 0,
                    "total_confidence": 0.0,
                    "dim_width_m": [],
                    "dim_height_m": [],
                    "dim_depth_m": [],
                    "descriptions": [],
                },
            )

            record["observations"] += 1
            record["total_confidence"] += confidence

            for dim_key, val_key in [
                ("dim_width_m", "width_m"),
                ("dim_height_m", "height_m"),
                ("dim_depth_m", "depth_m"),
            ]:
                val = dims.get(val_key)
                if val is not None:
                    try:
                        record[dim_key].append(float(val) * confidence)
                    except (TypeError, ValueError):
                        pass

            desc = elem.get("description", "").strip()
            if desc and desc not in record["descriptions"]:
                record["descriptions"].append(desc)

    def _ingest_surface_patterns(self, patterns: list[dict]) -> None:
        """Merge *patterns* into the accumulated surface pattern records."""
        for pat in patterns:
            ptype = pat.get("type", "unknown").strip().lower()
            record = self._kb["surface_patterns"].setdefault(
                ptype,
                {
                    "type": ptype,
                    "observations": 0,
                    "textures": [],
                    "colours": [],
                    "coverage_samples": [],
                },
            )
            record["observations"] += 1

            texture = pat.get("texture", "").strip()
            if texture and texture not in record["textures"]:
                record["textures"].append(texture)

            colour = pat.get("colour", "").strip()
            if colour and colour not in record["colours"]:
                record["colours"].append(colour)

            coverage = pat.get("coverage_percent")
            if coverage is not None:
                try:
                    record["coverage_samples"].append(float(coverage))
                except (TypeError, ValueError):
                    pass

    def _ingest_style_vote(self, style: str) -> None:
        """Add a style vote from one observation."""
        if style and style.lower() not in ("unknown", ""):
            self._kb["style_votes"][style.strip()] += 1

    def _ingest_spatial_relationships(self, relationships: list[dict]) -> None:
        """Store unique spatial relationship observations."""
        for rel in relationships:
            key = (
                rel.get("element_a", ""),
                rel.get("relation", ""),
                rel.get("element_b", ""),
            )
            if key not in self._kb["spatial_relationships"]:
                self._kb["spatial_relationships"][key] = rel

    # ------------------------------------------------------------------
    # Serialisation / initialisation
    # ------------------------------------------------------------------

    def _serialise(self) -> dict[str, Any]:
        """Convert the in-memory knowledge base to a JSON-safe dict."""
        # Compute confidence-weighted dimension averages
        facade_summary = {}
        for etype, rec in self._kb["facade_elements"].items():
            obs = rec["observations"]
            total_conf = rec["total_confidence"]
            avg_conf = total_conf / obs if obs else 0.0

            def _weighted_avg(vals: list[float], conf: float) -> float | None:
                if not vals:
                    return None
                return round(sum(vals) / conf, 3) if conf > 0 else None

            facade_summary[etype] = {
                "type": etype,
                "observations": obs,
                "average_confidence": round(avg_conf, 3),
                "estimated_dimensions": {
                    "width_m": _weighted_avg(rec["dim_width_m"], total_conf),
                    "height_m": _weighted_avg(rec["dim_height_m"], total_conf),
                    "depth_m": _weighted_avg(rec["dim_depth_m"], total_conf),
                },
                "descriptions": rec["descriptions"],
            }

        # Surface pattern summary
        pattern_summary = {}
        for ptype, rec in self._kb["surface_patterns"].items():
            samples = rec["coverage_samples"]
            pattern_summary[ptype] = {
                "type": ptype,
                "observations": rec["observations"],
                "textures": rec["textures"],
                "colours": rec["colours"],
                "average_coverage_percent": (
                    round(sum(samples) / len(samples), 1) if samples else None
                ),
            }

        # Dominant architectural style
        dominant_style = (
            max(self._kb["style_votes"], key=self._kb["style_votes"].get)
            if self._kb["style_votes"]
            else "unknown"
        )

        return {
            "frames_processed": len(self._kb["frames_processed"]),
            "viewpoints_seen": sorted(self._kb["viewpoints_seen"]),
            "total_observations": self._kb["total_observations"],
            "dominant_style": dominant_style,
            "style_votes": dict(self._kb["style_votes"]),
            "facade_elements": facade_summary,
            "surface_patterns": pattern_summary,
            "spatial_relationships": [
                v for v in self._kb["spatial_relationships"].values()
            ],
        }

    @staticmethod
    def _load_or_init() -> dict[str, Any]:
        """Return a fresh in-memory knowledge base structure."""
        return {
            "frames_processed": set(),
            "viewpoints_seen": set(),
            "total_observations": 0,
            "facade_elements": {},
            "surface_patterns": {},
            "style_votes": Counter(),
            "spatial_relationships": {},
        }
