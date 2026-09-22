"""Backup controller for settings, database backup, restore, and audit logs."""

from __future__ import annotations

from pathlib import Path

from app.models.database import get_connection, get_settings, initialize_database
from app.utils.audit_logger import get_audit_logs, log_action
from app.utils.backup_restore import create_database_backup, restore_database_backup
from app.utils.session import get_current_user
from app.utils.validators import require_non_negative_int, require_text


class BackupController:
    """Administrator-only operations for settings, backup, restore, and audit."""

    def can_administer_system(self) -> bool:
        """Return True when the current user is an administrator."""
        current_user = get_current_user()
        return bool(current_user and current_user["role"] == "Administrator")

    def load_settings(self) -> dict[str, str]:
        """Load application settings."""
        if not self.can_administer_system():
            return {}
        return get_settings()

    def save_settings(self, data: dict[str, object]) -> tuple[bool, str]:
        """Validate and save system settings."""
        if not self.can_administer_system():
            return False, "Only administrators can update settings."

        try:
            settings = {
                "hospital_name": require_text(str(data.get("hospital_name", "")), "Hospital name"),
                "facility_name": require_text(str(data.get("hospital_name", "")), "Hospital name"),
                "receipt_footer": require_text(
                    str(data.get("receipt_footer", "")),
                    "Receipt footer message",
                ),
                "low_stock_default_threshold": str(
                    require_non_negative_int(
                        int(data.get("low_stock_default_threshold", 0)),
                        "Low-stock default threshold",
                    )
                ),
                "near_expiry_alert_days": str(
                    require_non_negative_int(
                        int(data.get("near_expiry_alert_days", 0)),
                        "Near-expiry alert days",
                    )
                ),
                "expiry_alert_days": str(
                    require_non_negative_int(
                        int(data.get("near_expiry_alert_days", 0)),
                        "Near-expiry alert days",
                    )
                ),
                "backup_folder": str(data.get("backup_folder", "")).strip(),
            }

            current_user = get_current_user()
            with get_connection() as connection:
                for key, value in settings.items():
                    connection.execute(
                        """
                        INSERT INTO settings (setting_key, setting_value)
                        VALUES (?, ?)
                        ON CONFLICT(setting_key)
                        DO UPDATE SET setting_value = excluded.setting_value
                        """,
                        (key, value),
                    )
                log_action(
                    connection,
                    current_user["id"] if current_user else None,
                    "UPDATE_SETTINGS",
                    "Updated system settings.",
                )
            return True, "Settings updated successfully."
        except ValueError as error:
            return False, str(error)

    def create_backup(self) -> tuple[bool, str, Path | None]:
        """Create a timestamped database backup."""
        if not self.can_administer_system():
            return False, "Only administrators can create backups.", None

        try:
            settings = get_settings()
            backup_path = create_database_backup(settings.get("backup_folder", ""))
            current_user = get_current_user()
            with get_connection() as connection:
                log_action(
                    connection,
                    current_user["id"] if current_user else None,
                    "CREATE_BACKUP",
                    f"Created database backup at {backup_path}.",
                )
            return True, "Backup created successfully.", backup_path
        except Exception as error:
            return False, f"Backup failed: {error}", None

    def restore_backup(self, backup_file: str) -> tuple[bool, str]:
        """Restore the database from a selected backup file."""
        if not self.can_administer_system():
            return False, "Only administrators can restore backups."

        try:
            restore_database_backup(backup_file)
            initialize_database()
            current_user = get_current_user()
            with get_connection() as connection:
                log_action(
                    connection,
                    current_user["id"] if current_user else None,
                    "RESTORE_BACKUP",
                    f"Restored database from backup {backup_file}.",
                )
            return True, "Database restored successfully. Please restart the application."
        except Exception as error:
            return False, f"Restore failed: {error}"

    def get_audit_logs(
        self,
        start_date: str = "",
        end_date: str = "",
        username: str = "",
    ) -> list[dict[str, object]]:
        """Load audit logs for display."""
        if not self.can_administer_system():
            return []
        return get_audit_logs(start_date=start_date, end_date=end_date, username=username)
