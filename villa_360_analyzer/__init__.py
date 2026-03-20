"""
villa_360_analyzer
==================
Python package for analysing 360-degree architectural video with Gemini Pro.

Modules
-------
video_processor
    Reads a 360° equirectangular video and extracts raw frames at configurable
    intervals.
perspective_generator
    Projects equirectangular frames into rectilinear (perspective) images from
    any yaw / pitch angle — simulating a professional photographer's viewpoint.
gemini_analyzer
    Sends perspective images to the Gemini Pro vision model and returns
    structured analysis of facades, patterns, and engineering dimensions.
dimension_analyzer
    Accumulates per-frame Gemini responses into a persistent JSON knowledge
    base of façade dimensions and patterns.
utils
    Shared helpers: config loading, directory setup, logging configuration.
"""

from .utils import load_config, setup_logging
from .video_processor import VideoProcessor
from .perspective_generator import PerspectiveGenerator
from .gemini_analyzer import GeminiAnalyzer
from .dimension_analyzer import DimensionAnalyzer

__all__ = [
    "load_config",
    "setup_logging",
    "VideoProcessor",
    "PerspectiveGenerator",
    "GeminiAnalyzer",
    "DimensionAnalyzer",
]
