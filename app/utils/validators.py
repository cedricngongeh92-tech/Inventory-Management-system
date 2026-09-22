"""Input validation helpers shared by controllers and views."""

from __future__ import annotations

from datetime import date


def require_text(value: str, field_name: str) -> str:
    """Return stripped text or raise a clear validation error."""
    cleaned_value = value.strip()
    if not cleaned_value:
        raise ValueError(f"{field_name} is required.")
    return cleaned_value


def optional_text(value: str) -> str:
    """Return stripped optional text."""
    return value.strip()


def require_non_negative_int(value: int, field_name: str) -> int:
    """Validate that an integer value is zero or greater."""
    if value < 0:
        raise ValueError(f"{field_name} cannot be negative.")
    return value


def require_non_negative_float(value: float, field_name: str) -> float:
    """Validate that a numeric price value is zero or greater."""
    if value < 0:
        raise ValueError(f"{field_name} cannot be negative.")
    return value


def require_date(value: date | None, field_name: str) -> str:
    """Validate that a date exists and return it as ISO text."""
    if value is None:
        raise ValueError(f"{field_name} is required.")
    return value.isoformat()
