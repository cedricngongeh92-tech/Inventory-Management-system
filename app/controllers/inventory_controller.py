"""Inventory controller for medicines, batches, and stock alerts."""

from __future__ import annotations

import sqlite3
from datetime import date

from app.models.batch_model import BatchModel
from app.models.database import get_connection
from app.models.medicine_model import MedicineModel
from app.utils.audit_logger import log_action
from app.utils.session import get_current_user
from app.utils.validators import (
    optional_text,
    require_date,
    require_non_negative_float,
    require_non_negative_int,
    require_text,
)


EDIT_ROLES = {"Administrator", "Storekeeper"}


class InventoryController:
    """Coordinate inventory view actions, permissions, validation, and audit."""

    def __init__(self) -> None:
        self.medicine_model = MedicineModel()
        self.batch_model = BatchModel()

    def can_edit_inventory(self) -> bool:
        """Return True when the current role may edit inventory data."""
        current_user = get_current_user()
        return bool(current_user and current_user["role"] in EDIT_ROLES)

    def get_medicines(
        self,
        search_text: str = "",
        category: str = "",
    ) -> list[dict[str, object]]:
        """Return filtered medicines for the inventory table."""
        return self.medicine_model.get_medicines(search_text, category)

    def get_categories(self) -> list[str]:
        """Return medicine categories."""
        return self.medicine_model.get_categories()

    def get_batches(self, medicine_id: int | None = None) -> list[dict[str, object]]:
        """Return batches for a selected medicine."""
        return self.batch_model.get_batches(medicine_id)

    def add_medicine(self, data: dict[str, object]) -> tuple[bool, str]:
        """Validate and insert a medicine."""
        if not self.can_edit_inventory():
            return False, "Your role can view inventory but cannot edit it."

        try:
            name = require_text(str(data.get("name", "")), "Medicine name")
            generic_name = optional_text(str(data.get("generic_name", "")))
            category = optional_text(str(data.get("category", "")))
            low_stock_threshold = require_non_negative_int(
                int(data.get("low_stock_threshold", 0)),
                "Low-stock threshold",
            )

            current_user = get_current_user()
            with get_connection() as connection:
                cursor = connection.execute(
                    """
                    INSERT INTO medicines (
                        name, generic_name, category, low_stock_threshold
                    )
                    VALUES (?, ?, ?, ?)
                    """,
                    (name, generic_name, category, low_stock_threshold),
                )
                log_action(
                    connection,
                    current_user["id"] if current_user else None,
                    "ADD_MEDICINE",
                    f"Added medicine '{name}' with id {cursor.lastrowid}.",
                )
            return True, "Medicine added successfully."
        except ValueError as error:
            return False, str(error)
        except sqlite3.IntegrityError:
            return False, "A medicine with this name already exists."

    def update_medicine(self, medicine_id: int, data: dict[str, object]) -> tuple[bool, str]:
        """Validate and update a medicine."""
        if not self.can_edit_inventory():
            return False, "Your role can view inventory but cannot edit it."

        try:
            name = require_text(str(data.get("name", "")), "Medicine name")
            generic_name = optional_text(str(data.get("generic_name", "")))
            category = optional_text(str(data.get("category", "")))
            low_stock_threshold = require_non_negative_int(
                int(data.get("low_stock_threshold", 0)),
                "Low-stock threshold",
            )

            current_user = get_current_user()
            with get_connection() as connection:
                connection.execute(
                    """
                    UPDATE medicines
                    SET name = ?,
                        generic_name = ?,
                        category = ?,
                        low_stock_threshold = ?
                    WHERE id = ?
                    """,
                    (name, generic_name, category, low_stock_threshold, medicine_id),
                )
                log_action(
                    connection,
                    current_user["id"] if current_user else None,
                    "UPDATE_MEDICINE",
                    f"Updated medicine '{name}' with id {medicine_id}.",
                )
            return True, "Medicine updated successfully."
        except ValueError as error:
            return False, str(error)
        except sqlite3.IntegrityError:
            return False, "A medicine with this name already exists."

    def add_batch(self, data: dict[str, object]) -> tuple[bool, str]:
        """Validate and insert a medicine batch."""
        if not self.can_edit_inventory():
            return False, "Your role can view inventory but cannot edit it."

        try:
            medicine_id = int(data.get("medicine_id", 0))
            if medicine_id <= 0:
                raise ValueError("Select a medicine before adding a batch.")

            batch_number = require_text(str(data.get("batch_number", "")), "Batch number")
            quantity = require_non_negative_int(int(data.get("quantity", 0)), "Quantity")
            expiry_date = require_date(data.get("expiry_date"), "Expiry date")
            cost_price = require_non_negative_float(
                float(data.get("cost_price", 0)),
                "Cost price",
            )
            selling_price = require_non_negative_float(
                float(data.get("selling_price", 0)),
                "Selling price",
            )

            current_user = get_current_user()
            with get_connection() as connection:
                cursor = connection.execute(
                    """
                    INSERT INTO batches (
                        medicine_id, batch_number, quantity, expiry_date,
                        cost_price, selling_price
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        medicine_id,
                        batch_number,
                        quantity,
                        expiry_date,
                        cost_price,
                        selling_price,
                    ),
                )
                log_action(
                    connection,
                    current_user["id"] if current_user else None,
                    "ADD_BATCH",
                    f"Added batch '{batch_number}' with id {cursor.lastrowid}.",
                )
            return True, "Batch added successfully."
        except ValueError as error:
            return False, str(error)
        except sqlite3.IntegrityError:
            return False, "This batch number already exists for the selected medicine."

    def update_batch(self, batch_id: int, data: dict[str, object]) -> tuple[bool, str]:
        """Validate and update a medicine batch."""
        if not self.can_edit_inventory():
            return False, "Your role can view inventory but cannot edit it."

        try:
            if batch_id <= 0:
                raise ValueError("Select a batch before updating it.")

            quantity = require_non_negative_int(int(data.get("quantity", 0)), "Quantity")
            expiry_date = require_date(data.get("expiry_date"), "Expiry date")
            cost_price = require_non_negative_float(
                float(data.get("cost_price", 0)),
                "Cost price",
            )
            selling_price = require_non_negative_float(
                float(data.get("selling_price", 0)),
                "Selling price",
            )

            current_user = get_current_user()
            with get_connection() as connection:
                connection.execute(
                    """
                    UPDATE batches
                    SET quantity = ?,
                        cost_price = ?,
                        selling_price = ?,
                        expiry_date = ?
                    WHERE id = ?
                    """,
                    (quantity, cost_price, selling_price, expiry_date, batch_id),
                )
                log_action(
                    connection,
                    current_user["id"] if current_user else None,
                    "UPDATE_BATCH",
                    f"Updated batch id {batch_id}.",
                )
            return True, "Batch updated successfully."
        except ValueError as error:
            return False, str(error)

    @staticmethod
    def today() -> date:
        """Return today's date for UI date widgets."""
        return date.today()
