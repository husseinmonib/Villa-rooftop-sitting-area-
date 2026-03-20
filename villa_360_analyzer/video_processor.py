"""
video_processor.py
------------------
Extracts frames from a 360-degree equirectangular video file at configurable
time intervals using OpenCV.

The raw frames (full equirectangular panoramas) are saved to disk and also
returned as NumPy arrays for downstream processing by
:class:`~villa_360_analyzer.perspective_generator.PerspectiveGenerator`.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Generator

import cv2
import numpy as np

from .utils import ensure_dir

logger = logging.getLogger(__name__)


@dataclass
class FrameInfo:
    """Metadata for a single extracted frame."""

    index: int
    timestamp_seconds: float
    file_path: Path
    image: np.ndarray = field(repr=False)

    @property
    def width(self) -> int:
        return int(self.image.shape[1])

    @property
    def height(self) -> int:
        return int(self.image.shape[0])


class VideoProcessor:
    """Reads a 360° equirectangular video and yields individual frames.

    Parameters
    ----------
    video_path:
        Path to the source ``.mp4`` (or any OpenCV-readable) video file.
    frames_dir:
        Directory where extracted JPEG frames are written.
    frame_interval_seconds:
        Extract one frame every *n* seconds of video playback.
    max_frames:
        Stop after extracting at most *max_frames* frames (0 = no limit).
    """

    def __init__(
        self,
        video_path: str | Path,
        frames_dir: str | Path,
        frame_interval_seconds: float = 2.0,
        max_frames: int = 0,
    ) -> None:
        self.video_path = Path(video_path)
        self.frames_dir = ensure_dir(frames_dir)
        self.frame_interval_seconds = max(0.1, frame_interval_seconds)
        self.max_frames = max_frames

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def extract_frames(self) -> Generator[FrameInfo, None, None]:
        """Yield :class:`FrameInfo` objects for each extracted frame.

        Frames are written to ``self.frames_dir`` as
        ``frame_{index:05d}_{timestamp_ms}ms.jpg``.

        Yields
        ------
        FrameInfo
            Metadata and pixel data for each extracted frame.

        Raises
        ------
        FileNotFoundError
            If the video file does not exist.
        RuntimeError
            If OpenCV cannot open the video file.
        """
        if not self.video_path.exists():
            raise FileNotFoundError(f"Video file not found: {self.video_path}")

        cap = cv2.VideoCapture(str(self.video_path))
        if not cap.isOpened():
            raise RuntimeError(f"OpenCV could not open video: {self.video_path}")

        try:
            fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            duration = total_frames / fps
            frame_step = max(1, int(round(fps * self.frame_interval_seconds)))

            logger.info(
                "Video: %s | %.1f fps | %d frames | %.1f s",
                self.video_path.name, fps, total_frames, duration,
            )
            logger.info(
                "Extracting every %d source frames (~%.1f s interval).",
                frame_step, self.frame_interval_seconds,
            )

            frame_index = 0
            extracted = 0
            while True:
                ret, bgr = cap.read()
                if not ret:
                    break

                if frame_index % frame_step == 0:
                    timestamp = frame_index / fps
                    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
                    file_path = self._save_frame(rgb, extracted, timestamp)

                    logger.debug(
                        "Frame %d extracted at %.2f s → %s",
                        extracted, timestamp, file_path.name,
                    )
                    yield FrameInfo(
                        index=extracted,
                        timestamp_seconds=timestamp,
                        file_path=file_path,
                        image=rgb,
                    )

                    extracted += 1
                    if self.max_frames > 0 and extracted >= self.max_frames:
                        logger.info("Reached max_frames limit (%d).", self.max_frames)
                        break

                frame_index += 1

        finally:
            cap.release()

        logger.info("Extracted %d frames from %s.", extracted, self.video_path.name)

    def get_video_metadata(self) -> dict:
        """Return basic metadata for the video without extracting frames.

        Returns
        -------
        dict
            Keys: ``width``, ``height``, ``fps``, ``frame_count``,
            ``duration_seconds``.

        Raises
        ------
        FileNotFoundError
            If the video file does not exist.
        RuntimeError
            If OpenCV cannot open the video file.
        """
        if not self.video_path.exists():
            raise FileNotFoundError(f"Video file not found: {self.video_path}")

        cap = cv2.VideoCapture(str(self.video_path))
        if not cap.isOpened():
            raise RuntimeError(f"OpenCV could not open video: {self.video_path}")

        try:
            fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            return {
                "width": int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
                "height": int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
                "fps": fps,
                "frame_count": frame_count,
                "duration_seconds": frame_count / fps,
            }
        finally:
            cap.release()

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _save_frame(
        self, rgb: np.ndarray, index: int, timestamp: float
    ) -> Path:
        """Write *rgb* to disk as a JPEG and return its path."""
        timestamp_ms = int(timestamp * 1000)
        filename = f"frame_{index:05d}_{timestamp_ms:010d}ms.jpg"
        file_path = self.frames_dir / filename
        bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        cv2.imwrite(str(file_path), bgr, [cv2.IMWRITE_JPEG_QUALITY, 95])
        return file_path
