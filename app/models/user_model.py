"""User data model for authentication, roles, and user management."""

from __future__ import annotations

from app.models.database import get_connection


class UserModel:
    """Database operations for application users."""

    def get_users(self) -> list[dict[str, object]]:
        """Return all users without password hashes for display."""
        with get_connection() as connection:
            rows = connection.execute(
                """
                SELECT id, full_name, username, role, is_active, created_at
                FROM users
                ORDER BY full_name ASC, username ASC
                """
            ).fetchall()
        return [dict(row) for row in rows]

    def get_user_by_id(self, user_id: int) -> dict[str, object] | None:
        """Return one user including the password hash."""
        with get_connection() as connection:
            row = connection.execute(
                """
                SELECT id, full_name, username, password_hash, role, is_active, created_at
                FROM users
                WHERE id = ?
                """,
                (user_id,),
            ).fetchone()
        return dict(row) if row else None

    def username_exists(self, username: str, exclude_user_id: int | None = None) -> bool:
        """Return True when a username is already used by another user."""
        with get_connection() as connection:
            row = connection.execute(
                """
                SELECT COUNT(*)
                FROM users
                WHERE username = ?
                  AND (? IS NULL OR id != ?)
                """,
                (username, exclude_user_id, exclude_user_id),
            ).fetchone()
        return int(row[0]) > 0
