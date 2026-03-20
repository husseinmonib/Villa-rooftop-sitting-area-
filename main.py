#!/usr/bin/env python3
"""
main.py
-------
Command-line entry point for the Villa 360° Video Analysis pipeline.

Usage
~~~~~
::

    python main.py [OPTIONS]

    Options:
      --config PATH          Path to YAML config file  [default: config.yaml]
      --video PATH           Override video input path from config
      --api-key KEY          Override Gemini API key from config / env
      --frames-only          Only extract frames; skip Gemini analysis
      --perspectives-only    Only generate perspective images; skip analysis
      --max-frames N         Process at most N frames (0 = no limit)
      --help                 Show this message and exit

The pipeline runs the following steps in order:

1. Load configuration (``config.yaml`` + optional ``config.local.yaml``).
2. Set up output directories and logging.
3. Extract frames from the 360° video at the configured interval.
4. For each frame, project equirectangular panoramas into rectilinear
   perspective images for all configured viewpoints.
5. Send each perspective image to Gemini Pro for facade / dimension analysis.
6. Aggregate Gemini results into a persistent JSON knowledge base.
7. Print a final summary of discovered dimensions and patterns.
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
from pathlib import Path

from villa_360_analyzer import (
    DimensionAnalyzer,
    GeminiAnalyzer,
    PerspectiveGenerator,
    VideoProcessor,
    load_config,
    setup_logging,
)
from villa_360_analyzer.perspective_generator import Viewpoint
from villa_360_analyzer.utils import ensure_output_dirs

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Argument parsing
# ---------------------------------------------------------------------------

def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="villa_360_analyzer",
        description=(
            "Analyse 360° architectural video with Gemini Pro — "
            "extract facade dimensions, patterns, and professional perspectives."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--config",
        default="config.yaml",
        metavar="PATH",
        help="Path to YAML configuration file (default: config.yaml).",
    )
    parser.add_argument(
        "--video",
        default=None,
        metavar="PATH",
        help="Override the video input path from config.",
    )
    parser.add_argument(
        "--api-key",
        default=None,
        metavar="KEY",
        help="Override Gemini API key (also readable from GEMINI_API_KEY env var).",
    )
    parser.add_argument(
        "--frames-only",
        action="store_true",
        help="Extract frames and generate perspectives only; skip Gemini analysis.",
    )
    parser.add_argument(
        "--perspectives-only",
        action="store_true",
        help="Generate perspective images only; skip Gemini analysis.",
    )
    parser.add_argument(
        "--max-frames",
        type=int,
        default=None,
        metavar="N",
        help="Process at most N frames (0 = no limit). Overrides config value.",
    )
    return parser


# ---------------------------------------------------------------------------
# Pipeline steps
# ---------------------------------------------------------------------------

def run_pipeline(args: argparse.Namespace) -> int:
    """Execute the full analysis pipeline.

    Parameters
    ----------
    args:
        Parsed command-line arguments.

    Returns
    -------
    int
        Exit code: 0 = success, non-zero = failure.
    """
    # --- 1. Configuration --------------------------------------------------
    config = load_config(args.config)

    log_cfg = config.get("logging", {})
    setup_logging(
        level=log_cfg.get("level", "INFO"),
        log_file=log_cfg.get("log_file") or None,
    )

    # Apply CLI overrides
    if args.video:
        config.setdefault("video", {})["input_path"] = args.video
    if args.max_frames is not None:
        config.setdefault("video", {})["max_frames"] = args.max_frames
    api_key = args.api_key or config.get("gemini", {}).get("api_key") or ""

    ensure_output_dirs(config)

    video_cfg = config.get("video", {})
    perspective_cfg = config.get("perspective", {})
    analysis_cfg = config.get("analysis", {})
    gemini_cfg = config.get("gemini", {})

    video_path = video_cfg.get("input_path", "input/360_video.mp4")
    frames_dir = video_cfg.get("frames_dir", "output/frames")
    frame_interval = float(video_cfg.get("frame_interval_seconds", 2.0))
    max_frames = int(video_cfg.get("max_frames", 0))
    perspectives_dir = analysis_cfg.get("perspectives_dir", "output/perspectives")
    analysis_output_dir = analysis_cfg.get("output_dir", "output/analysis")
    kb_path = analysis_cfg.get("knowledge_base_path", "output/knowledge_base.json")
    conf_threshold = float(
        analysis_cfg.get("dimension_confidence_threshold", 0.6)
    )

    logger.info("Villa 360° Video Analyzer — starting pipeline.")
    logger.info("Video input : %s", video_path)

    # --- 2. Perspective viewpoints -----------------------------------------
    vp_config = perspective_cfg.get("viewpoints", [])
    if vp_config:
        viewpoints = PerspectiveGenerator.viewpoints_from_config(vp_config)
    else:
        viewpoints = None  # use defaults

    perspective_gen = PerspectiveGenerator(
        output_width=int(perspective_cfg.get("output_width", 1920)),
        output_height=int(perspective_cfg.get("output_height", 1080)),
        fov_degrees=float(perspective_cfg.get("fov_degrees", 90)),
        perspectives_dir=perspectives_dir,
        viewpoints=viewpoints,
    )

    # --- 3. Gemini analyzer (only if analysis is requested) ----------------
    gemini: GeminiAnalyzer | None = None
    dim_analyzer: DimensionAnalyzer | None = None

    if not args.frames_only and not args.perspectives_only:
        if not api_key:
            logger.error(
                "No Gemini API key found. "
                "Set GEMINI_API_KEY env var, use --api-key, or add it to config.yaml."
            )
            return 1
        try:
            gemini = GeminiAnalyzer(
                api_key=api_key,
                model_name=gemini_cfg.get("model", "gemini-1.5-pro"),
                max_output_tokens=int(gemini_cfg.get("max_output_tokens", 2048)),
                temperature=float(gemini_cfg.get("temperature", 0.2)),
            )
        except ValueError as exc:
            logger.error("Failed to initialise Gemini: %s", exc)
            return 1

        dim_analyzer = DimensionAnalyzer(
            knowledge_base_path=kb_path,
            confidence_threshold=conf_threshold,
        )

    # --- 4. Video processing loop ------------------------------------------
    video_proc = VideoProcessor(
        video_path=video_path,
        frames_dir=frames_dir,
        frame_interval_seconds=frame_interval,
        max_frames=max_frames,
    )

    try:
        meta = video_proc.get_video_metadata()
        logger.info(
            "Video metadata: %dx%d px | %.1f fps | %.1f s",
            meta["width"], meta["height"], meta["fps"], meta["duration_seconds"],
        )
    except (FileNotFoundError, RuntimeError) as exc:
        logger.error("Cannot read video: %s", exc)
        return 1

    frame_analyses_all: list[dict] = []

    try:
        for frame_info in video_proc.extract_frames():
            logger.info(
                "Processing frame %d (%.2f s) …",
                frame_info.index, frame_info.timestamp_seconds,
            )

            # Generate perspective images
            perspective_results = perspective_gen.generate_perspectives(
                frame_info.image, frame_info.index
            )
            logger.info(
                "  Generated %d perspective images.", len(perspective_results)
            )

            if args.frames_only or args.perspectives_only:
                continue

            # Gemini analysis for each perspective (gemini and dim_analyzer are
            # guaranteed non-None here: an earlier check returns exit code 1 if
            # no API key is provided when analysis mode is active).
            assert gemini is not None and dim_analyzer is not None
            analyses = gemini.analyse_frame_all_viewpoints(
                perspective_results,
                frame_index=frame_info.index,
                timestamp=frame_info.timestamp_seconds,
            )

            # Persist raw analysis JSON
            _save_frame_analyses(analyses, frame_info.index, analysis_output_dir)
            frame_analyses_all.extend(analyses)

            # Update knowledge base
            dim_analyzer.update(analyses)

    except (FileNotFoundError, RuntimeError) as exc:
        logger.error("Pipeline error: %s", exc)
        return 1

    # --- 5. Final summary --------------------------------------------------
    if dim_analyzer is not None:
        dim_analyzer.print_summary()
        logger.info(
            "Knowledge base written to: %s", kb_path
        )

    logger.info("Pipeline complete.")
    return 0


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _save_frame_analyses(
    analyses: list[dict], frame_index: int, output_dir: str | Path
) -> None:
    """Write raw Gemini analysis results for one frame to a JSON file."""
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    file_path = out_dir / f"frame_{frame_index:05d}_analysis.json"
    with file_path.open("w", encoding="utf-8") as fh:
        json.dump(analyses, fh, indent=2, ensure_ascii=False, default=str)
    logger.debug("Analysis saved → %s", file_path.name)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    parser = build_arg_parser()
    args = parser.parse_args()
    sys.exit(run_pipeline(args))


if __name__ == "__main__":
    main()
