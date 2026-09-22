"""Shared branding paths and helpers for Centre Medical Eliakim."""

from __future__ import annotations

from app.utils.paths import first_existing_path


LOGO_PATH = first_existing_path(
    "assets/images/eliakim_logo.png",
    "app/assets/images/eliakim_logo.png",
)
FACILITY_NAME = "Centre Medical Eliakim"


def logo_uri() -> str | None:
    """Return a local URI for the exact supplied logo, if it is available."""
    return LOGO_PATH.resolve().as_uri() if LOGO_PATH.is_file() else None
