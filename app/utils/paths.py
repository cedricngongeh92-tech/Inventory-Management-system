"""Filesystem paths shared by development and packaged application modes."""

from __future__ import annotations

import sys
from pathlib import Path


def runtime_base_dir() -> Path:
    """Return the writable folder beside the executable or project entry point."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[2]


def bundled_base_dir() -> Path:
    """Return PyInstaller's bundled resource folder, or the project root."""
    bundle_dir = getattr(sys, "_MEIPASS", None)
    return Path(bundle_dir).resolve() if bundle_dir else runtime_base_dir()


def first_existing_path(*relative_paths: str) -> Path:
    """Return the first existing runtime/bundled resource candidate."""
    runtime = runtime_base_dir()
    bundled = bundled_base_dir()
    candidates = [
        *(runtime / path for path in relative_paths),
        *(bundled / path for path in relative_paths),
    ]
    return next((path for path in candidates if path.is_file()), candidates[0])
