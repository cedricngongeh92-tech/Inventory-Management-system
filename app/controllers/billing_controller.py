"""Billing controller for prescription entry, sales, and receipts."""

from __future__ import annotations

from app.models.database import get_connection, get_settings
from app.models.sale_model import SaleModel
from app.utils.session import get_current_user
from app.utils.validators import require_non_negative_int, require_text


SALES_ROLES = {"Administrator", "Pharmacist"}


class BillingController:
    """Coordinate billing validation, access control, and sales."""

    def __init__(self) -> None:
        self.sale_model = SaleModel()

    def can_process_sales(self) -> bool:
        """Return True when the current user can finalize sales."""
        current_user = get_current_user()
        return bool(current_user and current_user["role"] in SALES_ROLES)

    def search_medicines(self, search_text: str) -> list[dict[str, object]]:
        """Search saleable medicines by name or generic name."""
        return self.sale_model.search_saleable_medicines(search_text)

    def quote_item(self, medicine_id: int, quantity: int) -> tuple[bool, str, dict[str, object] | None]:
        """Validate quantity and return a FEFO quote for the basket."""
        if not self.can_process_sales():
            return False, "Your role is not allowed to process sales.", None

        try:
            valid_quantity = require_non_negative_int(quantity, "Quantity")
            if valid_quantity == 0:
                raise ValueError("Quantity must be greater than zero.")
            quote = self.sale_model.quote_item(medicine_id, valid_quantity)
            return True, "Item added to basket.", quote
        except ValueError as error:
            return False, str(error), None
        except Exception as error:
            return False, f"Sale could not be finalized: {error}", None

    def finalize_sale(
        self,
        patient_name: str,
        basket_items: list[dict[str, object]],
    ) -> tuple[bool, str, dict[str, object] | None]:
        """Validate and finalize a sale transaction."""
        if not self.can_process_sales():
            return False, "Your role is not allowed to process sales.", None

        try:
            cleaned_patient_name = require_text(patient_name, "Patient name")
            if not basket_items:
                raise ValueError("Add at least one medicine to the basket.")

            current_user = get_current_user()
            if current_user is None:
                raise ValueError("No logged-in user found.")

            result = self.sale_model.finalize_sale(
                cleaned_patient_name,
                int(current_user["id"]),
                basket_items,
            )
            result["receipt"] = self.get_receipt_data(int(result["sale_id"]))
            return True, "Sale finalized successfully.", result
        except ValueError as error:
            return False, str(error), None
        except Exception as error:
            return False, f"Sale receipt could not be prepared: {error}", None

    def get_receipt_data(self, sale_id: int) -> dict[str, object]:
        """Return saved sale details formatted for receipt preview/export."""
        with get_connection() as connection:
            sale = connection.execute(
                """
                SELECT
                    s.id,
                    s.receipt_number,
                    s.patient_name,
                    s.grand_total,
                    s.sale_date,
                    COALESCE(u.full_name, 'Unknown') AS operator_name
                FROM sales AS s
                LEFT JOIN users AS u ON u.id = s.operator_id
                WHERE s.id = ?
                """,
                (sale_id,),
            ).fetchone()
            if sale is None:
                raise ValueError("Receipt sale record was not found.")

            rows = connection.execute(
                """
                SELECT
                    m.name AS medicine_name,
                    si.quantity_sold AS quantity,
                    si.unit_price,
                    si.line_total
                FROM sale_items AS si
                INNER JOIN medicines AS m ON m.id = si.medicine_id
                WHERE si.sale_id = ?
                ORDER BY si.id ASC
                """,
                (sale_id,),
            ).fetchall()

        settings = get_settings()
        return {
            "sale_id": sale["id"],
            "hospital_name": settings.get("hospital_name", "Centre Medical Eliakim"),
            "receipt_footer": settings.get(
                "receipt_footer",
                "Thank you for choosing Centre Medical Eliakim",
            ),
            "receipt_number": sale["receipt_number"],
            "patient_name": sale["patient_name"],
            "grand_total": float(sale["grand_total"]),
            "sale_date": sale["sale_date"],
            "operator_name": sale["operator_name"],
            "items": [
                {
                    "medicine_name": row["medicine_name"],
                    "quantity": int(row["quantity"]),
                    "unit_price": float(row["unit_price"]),
                    "line_total": float(row["line_total"]),
                }
                for row in rows
            ],
        }
