"""SQLite connection, schema management, and default seed data."""

from __future__ import annotations

import sqlite3
import sys
from datetime import date, timedelta
from pathlib import Path

from app.utils.auth import hash_password
from app.utils.paths import runtime_base_dir


BASE_DIR = runtime_base_dir()
DATA_DIR = BASE_DIR / ("database" if getattr(sys, "frozen", False) else "data")
DATABASE_PATH = DATA_DIR / "pharmacy.db"
BACKUPS_DIR = BASE_DIR / "backups"


def get_database_path() -> Path:
    """Return the local SQLite database path."""
    DATA_DIR.mkdir(exist_ok=True)
    return DATABASE_PATH


def get_connection() -> sqlite3.Connection:
    """Create a SQLite connection with foreign keys enabled."""
    connection = sqlite3.connect(get_database_path())
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def get_settings() -> dict[str, str]:
    """Return application settings as key/value pairs."""
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT setting_key, setting_value FROM settings ORDER BY setting_key"
        ).fetchall()
    return {row["setting_key"]: row["setting_value"] for row in rows}


def update_settings(settings: dict[str, str]) -> None:
    """Persist application settings."""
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


def initialize_database() -> None:
    """Create all database tables and seed default local data."""
    DATA_DIR.mkdir(exist_ok=True)
    with get_connection() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS medicines (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                generic_name TEXT,
                category TEXT,
                low_stock_threshold INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS batches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                medicine_id INTEGER NOT NULL,
                batch_number TEXT NOT NULL,
                quantity INTEGER NOT NULL DEFAULT 0,
                expiry_date TEXT NOT NULL,
                cost_price REAL NOT NULL DEFAULT 0,
                selling_price REAL NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE (medicine_id, batch_number),
                FOREIGN KEY (medicine_id)
                    REFERENCES medicines (id)
                    ON UPDATE CASCADE
                    ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                receipt_number TEXT NOT NULL UNIQUE,
                patient_name TEXT NOT NULL,
                operator_id INTEGER,
                grand_total REAL NOT NULL DEFAULT 0,
                sale_date TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (operator_id)
                    REFERENCES users (id)
                    ON UPDATE CASCADE
                    ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS sale_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sale_id INTEGER NOT NULL,
                medicine_id INTEGER NOT NULL,
                batch_id INTEGER NOT NULL,
                quantity_sold INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                line_total REAL NOT NULL,
                FOREIGN KEY (sale_id)
                    REFERENCES sales (id)
                    ON UPDATE CASCADE
                    ON DELETE CASCADE,
                FOREIGN KEY (medicine_id)
                    REFERENCES medicines (id)
                    ON UPDATE CASCADE
                    ON DELETE RESTRICT,
                FOREIGN KEY (batch_id)
                    REFERENCES batches (id)
                    ON UPDATE CASCADE
                    ON DELETE RESTRICT
            );

            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                action TEXT NOT NULL,
                description TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id)
                    REFERENCES users (id)
                    ON UPDATE CASCADE
                    ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                setting_key TEXT NOT NULL UNIQUE,
                setting_value TEXT
            );
            """
        )
        seed_default_data(connection)


def seed_default_data(connection: sqlite3.Connection | None = None) -> None:
    """Insert default users, medicines, batches, and settings once."""
    owns_connection = connection is None
    db = connection or get_connection()

    try:
        default_users = [
            ("System Administrator", "admin", "admin123", "Administrator"),
            ("Default Pharmacist", "pharmacist", "pharm123", "Pharmacist"),
            ("Default Manager", "manager", "manager123", "Manager"),
            ("Default Storekeeper", "storekeeper", "store123", "Storekeeper"),
            ("Default Accountant", "accountant", "account123", "Accountant"),
        ]

        for full_name, username, password, role in default_users:
            existing_user = db.execute(
                "SELECT id FROM users WHERE username = ?",
                (username,),
            ).fetchone()
            if existing_user is None:
                db.execute(
                    """
                    INSERT INTO users (full_name, username, password_hash, role)
                    VALUES (?, ?, ?, ?)
                    """,
                    (full_name, username, hash_password(password), role),
                )

        today = date.today()
        sample_medicines = [
            {
                "name": "Paracetamol 500mg",
                "generic_name": "Acetaminophen",
                "category": "Analgesic",
                "low_stock_threshold": 50,
                "batches": [
                    ("PAR-001", 20, today + timedelta(days=45), 25.0, 50.0),
                    ("PAR-002", 100, today + timedelta(days=250), 25.0, 50.0),
                ],
            },
            {
                "name": "Amoxicillin 250mg",
                "generic_name": "Amoxicillin",
                "category": "Antibiotic",
                "low_stock_threshold": 30,
                "batches": [
                    ("AMX-001", 10, today + timedelta(days=60), 80.0, 150.0),
                    ("AMX-002", 5, today + timedelta(days=190), 82.0, 150.0),
                ],
            },
            {
                "name": "Ibuprofen 400mg",
                "generic_name": "Ibuprofen",
                "category": "Anti-inflammatory",
                "low_stock_threshold": 25,
                "batches": [
                    ("IBU-001", 30, today + timedelta(days=75), 35.0, 75.0),
                    ("IBU-002", 45, today + timedelta(days=300), 34.0, 75.0),
                ],
            },
            {
                "name": "Omeprazole 20mg",
                "generic_name": "Omeprazole",
                "category": "Gastrointestinal",
                "low_stock_threshold": 20,
                "batches": [
                    ("OME-001", 60, today + timedelta(days=120), 45.0, 90.0),
                    ("OME-002", 40, today + timedelta(days=365), 44.0, 90.0),
                ],
            },
            {
                "name": "Cetirizine 10mg",
                "generic_name": "Cetirizine",
                "category": "Antihistamine",
                "low_stock_threshold": 20,
                "batches": [
                    ("CET-001", 8, today + timedelta(days=30), 20.0, 45.0),
                    ("CET-002", 0, today + timedelta(days=210), 19.0, 45.0),
                ],
            },
        ]

        for medicine in sample_medicines:
            medicine_row = db.execute(
                "SELECT id FROM medicines WHERE name = ?",
                (medicine["name"],),
            ).fetchone()
            if medicine_row is None:
                cursor = db.execute(
                    """
                    INSERT INTO medicines (
                        name, generic_name, category, low_stock_threshold
                    )
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        medicine["name"],
                        medicine["generic_name"],
                        medicine["category"],
                        medicine["low_stock_threshold"],
                    ),
                )
                medicine_id = cursor.lastrowid
            else:
                medicine_id = medicine_row["id"]

            for batch_number, quantity, expiry_date, cost_price, selling_price in medicine["batches"]:
                db.execute(
                    """
                    INSERT OR IGNORE INTO batches (
                        medicine_id, batch_number, quantity, expiry_date,
                        cost_price, selling_price
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        medicine_id,
                        batch_number,
                        quantity,
                        expiry_date.isoformat(),
                        cost_price,
                        selling_price,
                    ),
                )

        default_settings = [
            ("facility_name", "Centre Medical Eliakim"),
            ("hospital_name", "Centre Medical Eliakim"),
            ("receipt_prefix", "CME"),
            ("receipt_footer", "Thank you for choosing Centre Medical Eliakim"),
            ("currency", "XAF"),
            ("expiry_alert_days", "90"),
            ("near_expiry_alert_days", "90"),
            ("low_stock_default_threshold", "10"),
            ("backup_folder", str(BACKUPS_DIR)),
        ]
        for key, value in default_settings:
            db.execute(
                """
                INSERT OR IGNORE INTO settings (setting_key, setting_value)
                VALUES (?, ?)
                """,
                (key, value),
            )

        if owns_connection:
            db.commit()
    except Exception:
        if owns_connection:
            db.rollback()
        raise
    finally:
        if owns_connection:
            db.close()
