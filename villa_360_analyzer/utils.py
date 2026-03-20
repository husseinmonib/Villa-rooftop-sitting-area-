"""
utils.py
--------
Shared utility helpers for the villa_360_analyzer package.

Responsibilities
~~~~~~~~~~~~~~~~
* Load and merge YAML configuration files.
* Initialise Python's standard logging with console and optional file handlers.
* Ensure output directories exist before any module tries to write to them.
"""

from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Any

import yaml


# ---------------------------------------------------------------------------
# Configuration loading
# ---------------------------------------------------------------------------

def load_config(config_path: str | Path = "config.yaml") -> dict[str, Any]:
    """Load a YAML configuration file.

    If a ``config.local.yaml`` file exists in the same directory as
    *config_path*, it is loaded and **merged on top of** the base config so
    that local overrides can be kept out of version control.

    Parameters
    ----------
    config_path:
        Path to the base YAML configuration file.

    Returns
    -------
    dict
        Merged configuration dictionary.
    """
    config_path = Path(config_path)
    config: dict[str, Any] = {}

    if config_path.exists():
        with config_path.open("r", encoding="utf-8") as fh:
            config = yaml.safe_load(fh) or {}
    else:
        logging.warning("Config file not found: %s — using defaults.", config_path)

    # Optional local override file
    local_path = config_path.with_name("config.local.yaml")
    if local_path.exists():
        with local_path.open("r", encoding="utf-8") as fh:
            local_config: dict[str, Any] = yaml.safe_load(fh) or {}
        config = _deep_merge(config, local_config)
        logging.info("Loaded local config overrides from %s.", local_path)

    return config


def _deep_merge(base: dict, override: dict) -> dict:
    """Recursively merge *override* into *base*, returning a new dict."""
    result = dict(base)
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value
    return result


# ---------------------------------------------------------------------------
# Logging setup
# ---------------------------------------------------------------------------

def setup_logging(level: str = "INFO", log_file: str | None = None) -> None:
    """Configure root logger with a consistent format.

    Parameters
    ----------
    level:
        Logging level string (``"DEBUG"``, ``"INFO"``, ``"WARNING"``,
        ``"ERROR"``).
    log_file:
        Optional path to a file where log records should also be written.
    """
    numeric_level = getattr(logging, level.upper(), logging.INFO)
    fmt = "%(asctime)s [%(levelname)s] %(name)s — %(message)s"
    datefmt = "%Y-%m-%d %H:%M:%S"

    handlers: list[logging.Handler] = [logging.StreamHandler()]
    if log_file:
        ensure_dir(os.path.dirname(log_file))
        handlers.append(logging.FileHandler(log_file, encoding="utf-8"))

    logging.basicConfig(level=numeric_level, format=fmt, datefmt=datefmt,
                        handlers=handlers, force=True)


# ---------------------------------------------------------------------------
# Directory helpers
# ---------------------------------------------------------------------------

def ensure_dir(path: str | Path) -> Path:
    """Create *path* and all parents if they do not exist.

    Parameters
    ----------
    path:
        Directory path to create.

    Returns
    -------
    Path
        The resolved ``Path`` object.
    """
    resolved = Path(path).resolve()
    resolved.mkdir(parents=True, exist_ok=True)
    return resolved


def ensure_output_dirs(config: dict[str, Any]) -> None:
    """Create all output directories specified in *config*.

    Parameters
    ----------
    config:
        Merged configuration dictionary as returned by :func:`load_config`.
    """
    dirs = [
        config.get("video", {}).get("frames_dir", "output/frames"),
        config.get("analysis", {}).get("output_dir", "output/analysis"),
        config.get("analysis", {}).get("perspectives_dir", "output/perspectives"),
    ]
    log_file = config.get("logging", {}).get("log_file", "")
    if log_file:
        dirs.append(os.path.dirname(log_file))

    for d in dirs:
        if d:
            ensure_dir(d)
