"""Current-user session state helpers."""

from __future__ import annotations

from typing import Any


_current_user: dict[str, Any] | None = None


def set_current_user(user: dict[str, Any]) -> None:
    """Store the authenticated user's safe session details."""
    global _current_user
    _current_user = {
        "id": user["id"],
        "full_name": user["full_name"],
        "username": user["username"],
        "role": user["role"],
        "is_active": user["is_active"],
    }


def get_current_user() -> dict[str, Any] | None:
    """Return the current authenticated user, if any."""
    if _current_user is None:
        return None
    return dict(_current_user)


def clear_session() -> None:
    """Clear all current-user session data during logout."""
    global _current_user
    _current_user = None


def is_logged_in() -> bool:
    """Return True when a user is currently authenticated."""
    return _current_user is not None


def current_user_role() -> str | None:
    """Return the current user's role."""
    if _current_user is None:
        return None
    return str(_current_user["role"])
