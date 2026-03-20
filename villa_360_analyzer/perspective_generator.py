"""
perspective_generator.py
------------------------
Converts equirectangular (360°) frames into rectilinear perspective images
that simulate shots taken by a professional photographer from any horizontal
(yaw) and vertical (pitch) angle.

Algorithm
~~~~~~~~~
For every output pixel ``(u, v)``:

1. Map ``(u, v)`` to a 3-D direction vector on the unit sphere using the
   rectilinear camera model (FOV + focal length).
2. Rotate that vector by the requested *yaw* (horizontal pan) and *pitch*
   (vertical tilt) angles.
3. Convert the rotated direction back to equirectangular ``(lon, lat)``
   coordinates and sample the source panorama with bilinear interpolation.

This is a fully vectorised NumPy implementation — no Python-level loops over
pixels — so it is fast enough for production use.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

import cv2
import numpy as np

from .utils import ensure_dir

logger = logging.getLogger(__name__)


@dataclass
class Viewpoint:
    """A named camera viewpoint for perspective projection."""

    name: str
    yaw: float    # Horizontal pan angle in degrees (0 = front, clockwise +)
    pitch: float  # Vertical tilt angle in degrees (0 = horizon, up is −, down is +)


# Predefined viewpoints that mimic professional architectural photography
DEFAULT_VIEWPOINTS: list[Viewpoint] = [
    Viewpoint("front_facade",       yaw=0,   pitch=0),
    Viewpoint("right_facade",       yaw=90,  pitch=0),
    Viewpoint("rear_facade",        yaw=180, pitch=0),
    Viewpoint("left_facade",        yaw=270, pitch=0),
    Viewpoint("overhead_detail",    yaw=0,   pitch=-60),
    Viewpoint("low_angle_dramatic", yaw=45,  pitch=20),
    Viewpoint("three_quarter_view", yaw=315, pitch=-15),
]


class PerspectiveGenerator:
    """Project equirectangular panoramas into rectilinear perspective images.

    Parameters
    ----------
    output_width:
        Width of each generated perspective image in pixels.
    output_height:
        Height of each generated perspective image in pixels.
    fov_degrees:
        Horizontal field of view of the simulated camera in degrees.
    perspectives_dir:
        Directory where generated perspective images are written.
    viewpoints:
        Sequence of :class:`Viewpoint` objects to render.  Defaults to
        :data:`DEFAULT_VIEWPOINTS`.
    """

    def __init__(
        self,
        output_width: int = 1920,
        output_height: int = 1080,
        fov_degrees: float = 90.0,
        perspectives_dir: str | Path = "output/perspectives",
        viewpoints: Sequence[Viewpoint] | None = None,
    ) -> None:
        self.output_width = output_width
        self.output_height = output_height
        self.fov_degrees = fov_degrees
        self.perspectives_dir = ensure_dir(perspectives_dir)
        self.viewpoints: list[Viewpoint] = (
            list(viewpoints) if viewpoints is not None else list(DEFAULT_VIEWPOINTS)
        )

        # Pre-compute focal length and normalised pixel grid (constant across
        # all frames — reused for every projection call).
        self._focal_length = (output_width / 2.0) / np.tan(
            np.radians(fov_degrees / 2.0)
        )
        self._uf, self._vf = self._build_pixel_grid()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def generate_perspectives(
        self, equirect: np.ndarray, frame_index: int
    ) -> list[dict]:
        """Generate all configured viewpoints for one equirectangular frame.

        Parameters
        ----------
        equirect:
            RGB equirectangular image as a ``(H, W, 3)`` NumPy array.
        frame_index:
            Zero-based frame number used to name the output files.

        Returns
        -------
        list[dict]
            One entry per viewpoint with keys ``"viewpoint"``, ``"file_path"``,
            and ``"image"`` (the rendered RGB array).
        """
        results = []
        for vp in self.viewpoints:
            rendered = self._project(equirect, vp.yaw, vp.pitch)
            file_path = self._save_perspective(rendered, frame_index, vp.name)
            results.append({
                "viewpoint": vp,
                "file_path": file_path,
                "image": rendered,
            })
            logger.debug(
                "Frame %d | viewpoint '%s' → %s",
                frame_index, vp.name, file_path.name,
            )
        return results

    def project_single(
        self, equirect: np.ndarray, yaw: float, pitch: float
    ) -> np.ndarray:
        """Project one viewpoint without writing to disk.

        Parameters
        ----------
        equirect:
            Source equirectangular RGB image.
        yaw:
            Horizontal pan angle in degrees.
        pitch:
            Vertical tilt angle in degrees.

        Returns
        -------
        np.ndarray
            Rendered RGB perspective image.
        """
        return self._project(equirect, yaw, pitch)

    @classmethod
    def viewpoints_from_config(cls, cfg_list: list[dict]) -> list[Viewpoint]:
        """Convert config-file viewpoint dicts into :class:`Viewpoint` objects.

        Parameters
        ----------
        cfg_list:
            List of dicts with keys ``name``, ``yaw``, and ``pitch``.

        Returns
        -------
        list[Viewpoint]
        """
        return [
            Viewpoint(
                name=entry["name"],
                yaw=float(entry.get("yaw", 0)),
                pitch=float(entry.get("pitch", 0)),
            )
            for entry in cfg_list
        ]

    # ------------------------------------------------------------------
    # Core projection (vectorised NumPy)
    # ------------------------------------------------------------------

    def _build_pixel_grid(self) -> tuple[np.ndarray, np.ndarray]:
        """Build normalised output-pixel coordinate grids.

        Returns
        -------
        tuple[np.ndarray, np.ndarray]
            ``(uf, vf)`` — arrays of shape ``(H, W)`` with the x and y pixel
            offsets from the optical centre.
        """
        u = np.arange(self.output_width, dtype=np.float64) - (self.output_width - 1) / 2.0
        v = np.arange(self.output_height, dtype=np.float64) - (self.output_height - 1) / 2.0
        uf, vf = np.meshgrid(u, v)
        return uf, vf

    def _project(
        self, equirect: np.ndarray, yaw_deg: float, pitch_deg: float
    ) -> np.ndarray:
        """Perform the equirectangular-to-rectilinear projection.

        Parameters
        ----------
        equirect:
            Source RGB panorama of shape ``(src_h, src_w, 3)``.
        yaw_deg:
            Camera yaw in degrees (pan left/right).
        pitch_deg:
            Camera pitch in degrees (tilt up/down; negative = up).

        Returns
        -------
        np.ndarray
            Rendered RGB image of shape
            ``(self.output_height, self.output_width, 3)``.
        """
        src_h, src_w = equirect.shape[:2]
        f = self._focal_length

        # --- Step 1: Direction vectors in camera space -------------------------
        # (x right, y down, z forward) convention
        x_cam = self._uf
        y_cam = self._vf
        z_cam = np.full_like(x_cam, f)

        # Normalise to unit sphere
        norm = np.sqrt(x_cam ** 2 + y_cam ** 2 + z_cam ** 2)
        x_cam = x_cam / norm
        y_cam = y_cam / norm
        z_cam = z_cam / norm

        # --- Step 2: Rotate by pitch then yaw ----------------------------------
        yaw_rad = np.radians(yaw_deg)
        pitch_rad = np.radians(pitch_deg)

        # Pitch rotation around X-axis (tilt camera up / down)
        cos_p, sin_p = np.cos(pitch_rad), np.sin(pitch_rad)
        x_r = x_cam
        y_r = cos_p * y_cam - sin_p * z_cam
        z_r = sin_p * y_cam + cos_p * z_cam

        # Yaw rotation around Y-axis (pan camera left / right)
        cos_y, sin_y = np.cos(yaw_rad), np.sin(yaw_rad)
        x_w = cos_y * x_r + sin_y * z_r
        y_w = y_r
        z_w = -sin_y * x_r + cos_y * z_r

        # --- Step 3: Spherical coordinates → equirectangular pixel coords ------
        lon = np.arctan2(x_w, z_w)          # −π … π
        lat = np.arcsin(np.clip(y_w, -1, 1))  # −π/2 … π/2

        # Map longitude / latitude to source pixel coordinates
        src_x = (lon / (2 * np.pi) + 0.5) * (src_w - 1)
        src_y = (lat / np.pi + 0.5) * (src_h - 1)

        # --- Step 4: Bilinear sampling -----------------------------------------
        return self._bilinear_sample(equirect, src_x, src_y)

    @staticmethod
    def _bilinear_sample(
        image: np.ndarray, xs: np.ndarray, ys: np.ndarray
    ) -> np.ndarray:
        """Bilinear interpolation over *image* at floating-point positions.

        Parameters
        ----------
        image:
            Source image of shape ``(H, W, C)``.
        xs:
            Horizontal source pixel coordinates, shape ``(out_H, out_W)``.
        ys:
            Vertical source pixel coordinates, shape ``(out_H, out_W)``.

        Returns
        -------
        np.ndarray
            Sampled image of shape ``(out_H, out_W, C)`` with dtype uint8.
        """
        h, w = image.shape[:2]

        # Clamp coordinates
        xs = np.clip(xs, 0, w - 1)
        ys = np.clip(ys, 0, h - 1)

        x0 = np.floor(xs).astype(np.int32)
        y0 = np.floor(ys).astype(np.int32)
        x1 = np.clip(x0 + 1, 0, w - 1)
        y1 = np.clip(y0 + 1, 0, h - 1)

        dx = (xs - x0)[..., np.newaxis].astype(np.float32)
        dy = (ys - y0)[..., np.newaxis].astype(np.float32)

        img = image.astype(np.float32)
        top = img[y0, x0] * (1 - dx) + img[y0, x1] * dx
        bot = img[y1, x0] * (1 - dx) + img[y1, x1] * dx
        result = top * (1 - dy) + bot * dy

        return np.clip(result, 0, 255).astype(np.uint8)

    # ------------------------------------------------------------------
    # I/O helpers
    # ------------------------------------------------------------------

    def _save_perspective(
        self, rgb: np.ndarray, frame_index: int, viewpoint_name: str
    ) -> Path:
        """Write a perspective image to disk and return its path."""
        filename = f"frame_{frame_index:05d}_{viewpoint_name}.jpg"
        file_path = self.perspectives_dir / filename
        bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        cv2.imwrite(str(file_path), bgr, [cv2.IMWRITE_JPEG_QUALITY, 95])
        return file_path
