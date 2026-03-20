"""
gemini_analyzer.py
------------------
Integrates the Google Gemini Pro vision model to analyse architectural
perspective images extracted from 360° video.

For each perspective image the analyser sends a structured prompt to Gemini
that instructs it to act as an expert architectural surveyor and return:

* Visible facade elements (walls, windows, doors, columns, cornices …)
* Engineering dimensions with confidence scores
* Detected surface patterns and materials
* Spatial relationships and proportions
* Photographer-style observations about composition and lighting

The raw Gemini text response is parsed into a structured Python dictionary
that can be stored and aggregated by
:class:`~villa_360_analyzer.dimension_analyzer.DimensionAnalyzer`.
"""

from __future__ import annotations

import io
import json
import logging
import re
import time
from pathlib import Path
from typing import Any

import google.genai as genai
import google.genai.types as genai_types
from PIL import Image

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Prompt templates
# ---------------------------------------------------------------------------

_SYSTEM_PROMPT = """\
You are an expert architectural surveyor and professional photographer \
specialising in villa and residential building documentation. \
You have deep knowledge of architectural engineering, facade analysis, \
surface pattern recognition, and spatial dimension estimation.

When analysing an image you MUST respond with a single, valid JSON object \
(no markdown fences, no trailing text). Use the schema below exactly:

{
  "facade_elements": [
    {
      "type": "<element type, e.g. wall | window | door | column | cornice | balcony | roof>",
      "description": "<brief description>",
      "estimated_dimensions": {
        "width_m": <number or null>,
        "height_m": <number or null>,
        "depth_m": <number or null>
      },
      "confidence": <0.0–1.0>
    }
  ],
  "surface_patterns": [
    {
      "type": "<pattern type, e.g. brick | stone | plaster | tile | glass | wood>",
      "texture": "<texture description>",
      "colour": "<dominant colour>",
      "coverage_percent": <0–100>
    }
  ],
  "spatial_relationships": [
    {
      "element_a": "<element type>",
      "relation": "<relation, e.g. above | below | adjacent | proportional>",
      "element_b": "<element type>",
      "description": "<detail>"
    }
  ],
  "overall_style": "<architectural style, e.g. Mediterranean | Modern | Neoclassical>",
  "photographer_notes": "<composition, lighting, angle quality, focal observations>",
  "viewpoint_quality": <0.0–1.0>,
  "analysis_confidence": <0.0–1.0>
}
"""

_USER_PROMPT_TEMPLATE = """\
Analyse the following architectural perspective image captured from a 360° \
video of a villa rooftop sitting area.

Viewpoint: {viewpoint_name}
Frame index: {frame_index}
Timestamp: {timestamp:.2f} s

Identify all visible facade elements, surface patterns, and engineering \
dimensions. Estimate real-world measurements where possible. \
Respond only with the JSON schema described in the system prompt.\
"""


# ---------------------------------------------------------------------------
# Main class
# ---------------------------------------------------------------------------

class GeminiAnalyzer:
    """Send perspective images to Gemini Pro and return structured analysis.

    Parameters
    ----------
    api_key:
        Google Gemini API key.  If ``None`` or empty the value of the
        ``GEMINI_API_KEY`` environment variable is used.
    model_name:
        Gemini model identifier (default ``"gemini-1.5-pro"``).
    max_output_tokens:
        Maximum number of tokens to generate per request.
    temperature:
        Sampling temperature (0.0 = deterministic, 1.0 = creative).
    retry_attempts:
        Number of times to retry a failed API call.
    retry_delay_seconds:
        Seconds to wait between retries.
    """

    def __init__(
        self,
        api_key: str | None = None,
        model_name: str = "gemini-1.5-pro",
        max_output_tokens: int = 2048,
        temperature: float = 0.2,
        retry_attempts: int = 3,
        retry_delay_seconds: float = 5.0,
    ) -> None:
        import os

        resolved_key = api_key or os.environ.get("GEMINI_API_KEY", "")
        if not resolved_key:
            raise ValueError(
                "A Gemini API key must be supplied via the 'api_key' parameter "
                "or the GEMINI_API_KEY environment variable."
            )

        self._client = genai.Client(api_key=resolved_key)
        self.model_name = model_name
        self.retry_attempts = retry_attempts
        self.retry_delay_seconds = retry_delay_seconds
        self._generation_config = genai_types.GenerateContentConfig(
            system_instruction=_SYSTEM_PROMPT,
            max_output_tokens=max_output_tokens,
            temperature=temperature,
        )
        logger.info("GeminiAnalyzer initialised with model '%s'.", model_name)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def analyse_perspective(
        self,
        image: "np.ndarray | Path",  # noqa: F821  (numpy imported lazily)
        viewpoint_name: str,
        frame_index: int,
        timestamp: float,
    ) -> dict[str, Any]:
        """Analyse one perspective image and return a structured result dict.

        Parameters
        ----------
        image:
            RGB NumPy array or path to a JPEG/PNG file.
        viewpoint_name:
            Human-readable name of the camera viewpoint (e.g. ``"front_facade"``).
        frame_index:
            Zero-based frame number (for logging and metadata).
        timestamp:
            Frame timestamp in seconds from the start of the video.

        Returns
        -------
        dict
            Parsed Gemini analysis plus ``_meta`` key with request metadata.
        """
        pil_image = self._to_pil(image)
        prompt = _USER_PROMPT_TEMPLATE.format(
            viewpoint_name=viewpoint_name,
            frame_index=frame_index,
            timestamp=timestamp,
        )

        raw_text = self._call_with_retry(pil_image, prompt)
        parsed = self._parse_response(raw_text, viewpoint_name, frame_index)
        parsed["_meta"] = {
            "frame_index": frame_index,
            "timestamp_seconds": timestamp,
            "viewpoint_name": viewpoint_name,
            "model": self.model_name,
        }
        return parsed

    def analyse_frame_all_viewpoints(
        self,
        perspective_results: list[dict],
        frame_index: int,
        timestamp: float,
    ) -> list[dict[str, Any]]:
        """Run :meth:`analyse_perspective` for every viewpoint in *perspective_results*.

        Parameters
        ----------
        perspective_results:
            Output of :meth:`~villa_360_analyzer.perspective_generator.PerspectiveGenerator.generate_perspectives`.
        frame_index:
            Source frame index.
        timestamp:
            Source frame timestamp in seconds.

        Returns
        -------
        list[dict]
            One analysis dict per viewpoint.
        """
        analyses = []
        for pr in perspective_results:
            vp = pr["viewpoint"]
            logger.info(
                "Analysing frame %d / viewpoint '%s' …", frame_index, vp.name
            )
            analysis = self.analyse_perspective(
                image=pr["image"],
                viewpoint_name=vp.name,
                frame_index=frame_index,
                timestamp=timestamp,
            )
            analyses.append(analysis)
        return analyses

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _call_with_retry(self, pil_image: Image.Image, prompt: str) -> str:
        """Send the image + prompt to Gemini, retrying on transient errors."""
        # Convert PIL image to bytes for the new SDK
        buf = io.BytesIO()
        pil_image.save(buf, format="JPEG", quality=95)
        image_part = genai_types.Part.from_bytes(
            data=buf.getvalue(), mime_type="image/jpeg"
        )
        text_part = genai_types.Part.from_text(text=prompt)

        last_exc: Exception | None = None
        for attempt in range(1, self.retry_attempts + 1):
            try:
                response = self._client.models.generate_content(
                    model=self.model_name,
                    contents=[image_part, text_part],
                    config=self._generation_config,
                )
                return response.text
            except (TimeoutError, ConnectionError, OSError, RuntimeError) as exc:
                last_exc = exc
                logger.warning(
                    "Gemini API error (attempt %d/%d): %s",
                    attempt, self.retry_attempts, exc,
                )
            except Exception as exc:  # noqa: BLE001 — catch unexpected SDK errors
                last_exc = exc
                logger.warning(
                    "Unexpected Gemini error (attempt %d/%d): %s — %s",
                    attempt, self.retry_attempts, type(exc).__name__, exc,
                )
                if attempt < self.retry_attempts:
                    time.sleep(self.retry_delay_seconds * attempt)

        raise RuntimeError(
            f"Gemini API failed after {self.retry_attempts} attempts."
        ) from last_exc

    @staticmethod
    def _to_pil(image: "Any") -> Image.Image:
        """Convert a NumPy array or file path to a ``PIL.Image``."""
        if isinstance(image, (str, Path)):
            return Image.open(image).convert("RGB")
        # Assume NumPy-compatible array
        import numpy as np  # local import to keep top-level light
        arr = np.asarray(image)
        return Image.fromarray(arr.astype("uint8"), "RGB")

    @staticmethod
    def _parse_response(
        raw_text: str, viewpoint_name: str, frame_index: int
    ) -> dict[str, Any]:
        """Parse the Gemini JSON response, recovering gracefully from errors.

        If Gemini wraps its JSON in markdown fences they are stripped first.
        If parsing still fails a minimal error record is returned so the
        pipeline can continue.
        """
        # Strip optional markdown code fences
        cleaned = re.sub(r"^```(?:json)?\s*", "", raw_text.strip(), flags=re.IGNORECASE)
        cleaned = re.sub(r"\s*```$", "", cleaned.strip())

        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            logger.error(
                "Could not parse Gemini JSON for frame %d / viewpoint '%s'. "
                "Storing raw text.",
                frame_index, viewpoint_name,
            )
            return {
                "parse_error": True,
                "raw_response": raw_text,
                "facade_elements": [],
                "surface_patterns": [],
                "spatial_relationships": [],
                "overall_style": "unknown",
                "photographer_notes": "",
                "viewpoint_quality": 0.0,
                "analysis_confidence": 0.0,
            }
