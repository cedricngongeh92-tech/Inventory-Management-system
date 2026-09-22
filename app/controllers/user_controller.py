"""User controller for administrator user-management actions."""

from __future__ import annotations

import sqlite3

from app.models.database import get_connection
from app.models.user_model import UserModel
from app.utils.audit_logger import log_action
from app.utils.auth import hash_password, verify_password
from app.utils.session import get_current_user
from app.utils.validators import require_text


ROLES = ["Administrator", "Pharmacist", "Manager", "Storekeeper", "Accountant"]


class UserController:
    """Handle user-management permissions, validation, and audit logging."""

    def __init__(self) -> None:
        self.user_model = UserModel()

    def can_manage_users(self) -> bool:
        """Return True when the current user is an administrator."""
        current_user = get_current_user()
        return bool(current_user and current_user["role"] == "Administrator")

    def get_users(self) -> list[dict[str, object]]:
        """Return all users for the table."""
        if not self.can_manage_users():
            return []
        return self.user_model.get_users()

    def create_user(self, data: dict[str, object]) -> tuple[bool, str]:
        """Create a new user with a bcrypt password hash."""
        if not self.can_manage_users():
            return False, "Only administrators can create users."

        try:
            full_name = require_text(str(data.get("full_name", "")), "Full name")
            username = require_text(str(data.get("username", "")), "Username")
            password = require_text(str(data.get("password", "")), "Password")
            role = require_text(str(data.get("role", "")), "Role")
            if role not in ROLES:
                raise ValueError("Select a valid role.")

            current_user = get_current_user()
            with get_connection() as connection:
                cursor = connection.execute(
                    """
                    INSERT INTO users (full_name, username, password_hash, role, is_active)
                    VALUES (?, ?, ?, ?, 1)
                    """,
                    (full_name, username, hash_password(password), role),
                )
                log_action(
                    connection,
                    current_user["id"] if current_user else None,
                    "CREATE_USER",
                    f"Created user '{username}' with role {role}.",
                )
                user_id = int(cursor.lastrowid)
            return True, f"User created successfully with id {user_id}."
        except ValueError as error:
            return False, str(error)
        except sqlite3.IntegrityError:
            return False, "This username already exists."

    def update_user(self, user_id: int, data: dict[str, object]) -> tuple[bool, str]:
        """Update a user's name, username, and role."""
        if not self.can_manage_users():
            return False, "Only administrators can edit users."

        try:
            full_name = require_text(str(data.get("full_name", "")), "Full name")
            username = require_text(str(data.get("username", "")), "Username")
            role = require_text(str(data.get("role", "")), "Role")
            if role not in ROLES:
                raise ValueError("Select a valid role.")

            current_user = get_current_user()
            with get_connection() as connection:
                connection.execute(
                    """
                    UPDATE users
                    SET full_name = ?, username = ?, role = ?
                    WHERE id = ?
                    """,
                    (full_name, username, role, user_id),
                )
                log_action(
                    connection,
                    current_user["id"] if current_user else None,
                    "UPDATE_USER",
                    f"Updated user '{username}' with id {user_id}.",
                )
            return True, "User updated successfully."
        except ValueError as error:
            return False, str(error)
        except sqlite3.IntegrityError:
            return False, "This username already exists."

    def reset_password(self, user_id: int, new_password: str) -> tuple[bool, str]:
        """Reset another user's password."""
        if not self.can_manage_users():
            return False, "Only administrators can reset passwords."

        try:
            password = require_text(new_password, "New password")
            current_user = get_current_user()
            with get_connection() as connection:
                target = connection.execute(
                    "SELECT username FROM users WHERE id = ?",
                    (user_id,),
                ).fetchone()
                if target is None:
                    return False, "Selected user was not found."

                connection.execute(
                    "UPDATE users SET password_hash = ? WHERE id = ?",
                    (hash_password(password), user_id),
                )
                log_action(
                    connection,
                    current_user["id"] if current_user else None,
                    "RESET_PASSWORD",
                    f"Reset password for user '{target['username']}'.",
                )
            return True, "Password reset successfully."
        except ValueError as error:
            return False, str(error)

    def set_user_active(self, user_id: int, is_active: bool) -> tuple[bool, str]:
        """Enable or disable a user account."""
        if not self.can_manage_users():
            return False, "Only administrators can enable or disable users."

        current_user = get_current_user()
        if current_user and int(current_user["id"]) == user_id and not is_active:
            return False, "You cannot disable your own administrator account."

        with get_connection() as connection:
            target = connection.execute(
                "SELECT username, role FROM users WHERE id = ?",
                (user_id,),
            ).fetchone()
            if target is None:
                return False, "Selected user was not found."

            connection.execute(
                "UPDATE users SET is_active = ? WHERE id = ?",
                (1 if is_active else 0, user_id),
            )
            log_action(
                connection,
                current_user["id"] if current_user else None,
                "ENABLE_USER" if is_active else "DISABLE_USER",
                f"{'Enabled' if is_active else 'Disabled'} user '{target['username']}'.",
            )
        return True, "User enabled successfully." if is_active else "User disabled successfully."

    def change_own_password(
        self,
        current_password: str,
        new_password: str,
    ) -> tuple[bool, str]:
        """Allow the logged-in user to change their own password."""
        current_user = get_current_user()
        if current_user is None:
            return False, "No logged-in user found."

        try:
            current_password = require_text(current_password, "Current password")
            new_password = require_text(new_password, "New password")
        except ValueError as error:
            return False, str(error)

        with get_connection() as connection:
            user = connection.execute(
                "SELECT username, password_hash FROM users WHERE id = ?",
                (current_user["id"],),
            ).fetchone()
            if user is None:
                return False, "Current user was not found."
            if not verify_password(current_password, user["password_hash"]):
                return False, "Current password is incorrect."

            connection.execute(
                "UPDATE users SET password_hash = ? WHERE id = ?",
                (hash_password(new_password), current_user["id"]),
            )
            log_action(
                connection,
                int(current_user["id"]),
                "CHANGE_OWN_PASSWORD",
                f"User '{user['username']}' changed their own password.",
            )
        return True, "Password changed successfully."
