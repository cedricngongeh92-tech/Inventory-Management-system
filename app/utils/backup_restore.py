"""Database backup and restore helpers."""

from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path

from app.models.database import BACKUPS_DIR, DATABASE_PATH, get_database_path


def create_database_backup(backup_folder: str = "") -> Path:
    """Copy the SQLite database to a timestamped backup file."""
    source = get_database_path()
    if not source.exists():
        raise FileNotFoundError("Database file does not exist yet.")

    folder = Path(backup_folder).expanduser() if backup_folder else BACKUPS_DIR
    folder.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = folder / f"pharmacy_backup_{timestamp}.db"
    shutil.copy2(source, backup_path)
    return backup_path


def restore_database_backup(backup_file: str | Path) -> Path:
    """Replace the active database with the selected backup file."""
    backup_path = Path(backup_file).expanduser()
    if not backup_path.exists():
        raise FileNotFoundError("Selected backup file does not exist.")
    if backup_path.resolve() == DATABASE_PATH.resolve():
        raise ValueError("Cannot restore from the active database file.")

    DATABASE_PATH.parent.mkdir(exist_ok=True)
    shutil.copy2(backup_path, DATABASE_PATH)
    return DATABASE_PATH
