"""Audit logging helpers for important user and system actions."""

from __future__ import annotations

import sqlite3

from app.models.database import get_connection


def log_action(
    connection: sqlite3.Connection,
    user_id: int | None,
    action: str,
    description: str,
) -> None:
    """Insert an audit log entry using an existing database connection."""
    if not action:
        raise ValueError("Audit action cannot be empty.")

    connection.execute(
        """
        INSERT INTO audit_logs (user_id, action, description)
        VALUES (?, ?, ?)
        """,
        (user_id, action, description),
    )


def get_audit_logs(
    start_date: str = "",
    end_date: str = "",
    username: str = "",
) -> list[dict[str, object]]:
    """Return audit logs filtered by optional date range and username."""
    username_pattern = f"%{username.strip()}%"
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT
                COALESCE(u.username, 'System') AS username,
                COALESCE(u.full_name, 'System') AS full_name,
                a.action,
                a.description,
                a.created_at
            FROM audit_logs AS a
            LEFT JOIN users AS u ON u.id = a.user_id
            WHERE (? = '' OR date(a.created_at) >= date(?))
              AND (? = '' OR date(a.created_at) <= date(?))
              AND (? = ''
                   OR COALESCE(u.username, '') LIKE ?
                   OR COALESCE(u.full_name, '') LIKE ?)
            ORDER BY datetime(a.created_at) DESC, a.id DESC
            LIMIT 1000
            """,
            (
                start_date,
                start_date,
                end_date,
                end_date,
                username.strip(),
                username_pattern,
                username_pattern,
            ),
        ).fetchall()
    return [dict(row) for row in rows]
