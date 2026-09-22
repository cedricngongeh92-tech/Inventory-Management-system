"""Authentication controller for login and role-based access."""

from __future__ import annotations

import sqlite3

from app.models.database import get_connection
from app.utils.auth import verify_password
from app.utils.i18n import tr
from app.utils.session import set_current_user


ROLE_PERMISSIONS = {
    "Administrator": {
        "dashboard",
        "inventory",
        "stock_alerts",
        "billing",
        "receipt",
        "sales_history",
        "reports",
        "users",
        "settings",
        "backup",
        "audit_logs",
    },
    "Pharmacist": {"dashboard", "billing", "receipt", "sales_history"},
    "Storekeeper": {"dashboard", "inventory", "stock_alerts"},
    "Manager": {"dashboard", "reports", "inventory_view", "sales_history"},
    "Accountant": {"dashboard", "sales_history", "reports"},
}


class AuthController:
    """Handle login validation and role permission checks."""

    def login(self, username: str, password: str) -> tuple[bool, str]:
        """Validate credentials and store the user in the session."""
        username = username.strip()
        if not username or not password:
            return False, tr("login_required")

        try:
            with get_connection() as connection:
                user = connection.execute(
                    """
                    SELECT id, full_name, username, password_hash, role, is_active
                    FROM users
                    WHERE username = ?
                    """,
                    (username,),
                ).fetchone()
        except (OSError, sqlite3.Error):
            return False, tr("database_unavailable")

        if user is None:
            return False, tr("login_failed")

        if not int(user["is_active"]):
            return False, tr("account_disabled")

        if not verify_password(password, user["password_hash"]):
            return False, tr("login_failed")

        set_current_user(dict(user))
        return True, "Login successful."

    @staticmethod
    def has_access(role: str, permission: str) -> bool:
        """Return True when a role is allowed to use a permission."""
        return permission in ROLE_PERMISSIONS.get(role, set())

    @staticmethod
    def menu_items_for_role(role: str) -> list[tuple[str, str]]:
        """Return sidebar menu labels and permissions for a role."""
        available_items = [
            ("Dashboard", "dashboard"),
            ("Inventory", "inventory"),
            ("Inventory View", "inventory_view"),
            ("Stock Alerts", "stock_alerts"),
            ("Billing", "billing"),
            ("Receipt", "receipt"),
            ("Sales History", "sales_history"),
            ("Reports", "reports"),
            ("Users", "users"),
            ("Settings", "settings"),
            ("Backup", "backup"),
            ("Audit Logs", "audit_logs"),
        ]
        return [
            (label, permission)
            for label, permission in available_items
            if AuthController.has_access(role, permission)
        ]
