"""Sales data model for prescriptions, billing, and stock deduction."""

from __future__ import annotations

from datetime import datetime

from app.models.database import get_connection, get_settings
from app.utils.audit_logger import log_action


class SaleModel:
    """Database operations for billing and FEFO stock deduction."""

    def get_sales_history(
        self,
        start_date: str = "",
        end_date: str = "",
        receipt_number: str = "",
        patient_name: str = "",
        operator_name: str = "",
    ) -> list[dict[str, object]]:
        """Return completed sales filtered by date, receipt, patient, or operator."""
        receipt_pattern = f"%{receipt_number.strip()}%"
        patient_pattern = f"%{patient_name.strip()}%"
        operator_pattern = f"%{operator_name.strip()}%"

        with get_connection() as connection:
            rows = connection.execute(
                """
                SELECT
                    s.id,
                    s.receipt_number,
                    s.patient_name,
                    COALESCE(u.full_name, 'Unknown') AS operator_name,
                    s.grand_total,
                    s.sale_date
                FROM sales AS s
                LEFT JOIN users AS u ON u.id = s.operator_id
                WHERE (? = '' OR date(s.sale_date) >= date(?))
                  AND (? = '' OR date(s.sale_date) <= date(?))
                  AND (? = '' OR s.receipt_number LIKE ?)
                  AND (? = '' OR s.patient_name LIKE ?)
                  AND (? = '' OR COALESCE(u.full_name, '') LIKE ?)
                ORDER BY datetime(s.sale_date) DESC, s.id DESC
                """,
                (
                    start_date,
                    start_date,
                    end_date,
                    end_date,
                    receipt_number.strip(),
                    receipt_pattern,
                    patient_name.strip(),
                    patient_pattern,
                    operator_name.strip(),
                    operator_pattern,
                ),
            ).fetchall()
        return [dict(row) for row in rows]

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
                raise ValueError("Sale record was not found.")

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

    def search_saleable_medicines(self, search_text: str = "") -> list[dict[str, object]]:
        """Search medicines with available non-expired stock and FEFO price."""
        search_pattern = f"%{search_text.strip()}%"
        with get_connection() as connection:
            rows = connection.execute(
                """
                SELECT
                    m.id,
                    m.name,
                    m.generic_name,
                    m.category,
                    COALESCE(SUM(b.quantity), 0) AS available_stock,
                    (
                        SELECT selling_price
                        FROM batches AS fb
                        WHERE fb.medicine_id = m.id
                          AND fb.quantity > 0
                          AND date(fb.expiry_date) >= date('now', 'localtime')
                        ORDER BY date(fb.expiry_date) ASC, fb.id ASC
                        LIMIT 1
                    ) AS selling_price
                FROM medicines AS m
                INNER JOIN batches AS b ON b.medicine_id = m.id
                WHERE b.quantity > 0
                  AND date(b.expiry_date) >= date('now', 'localtime')
                  AND (? = ''
                       OR m.name LIKE ?
                       OR COALESCE(m.generic_name, '') LIKE ?)
                GROUP BY m.id
                HAVING available_stock > 0
                ORDER BY m.name ASC
                LIMIT 30
                """,
                (search_text.strip(), search_pattern, search_pattern),
            ).fetchall()
        return [dict(row) for row in rows]

    def quote_item(self, medicine_id: int, quantity: int) -> dict[str, object]:
        """Return FEFO allocation and total price for a basket item."""
        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero.")

        with get_connection() as connection:
            medicine = connection.execute(
                """
                SELECT id, name, generic_name
                FROM medicines
                WHERE id = ?
                """,
                (medicine_id,),
            ).fetchone()
            if medicine is None:
                raise ValueError("Selected medicine was not found.")

            batches = connection.execute(
                """
                SELECT id, batch_number, quantity, expiry_date, selling_price
                FROM batches
                WHERE medicine_id = ?
                  AND quantity > 0
                  AND date(expiry_date) >= date('now', 'localtime')
                ORDER BY date(expiry_date) ASC, id ASC
                """,
                (medicine_id,),
            ).fetchall()

        remaining = quantity
        allocations: list[dict[str, object]] = []
        for batch in batches:
            if remaining <= 0:
                break
            sold_quantity = min(remaining, int(batch["quantity"]))
            allocations.append(
                {
                    "batch_id": batch["id"],
                    "batch_number": batch["batch_number"],
                    "quantity": sold_quantity,
                    "unit_price": float(batch["selling_price"]),
                    "line_total": sold_quantity * float(batch["selling_price"]),
                    "expiry_date": batch["expiry_date"],
                }
            )
            remaining -= sold_quantity

        if remaining > 0:
            available = quantity - remaining
            raise ValueError(f"Insufficient stock. Available quantity is {available}.")

        line_total = sum(float(item["line_total"]) for item in allocations)
        return {
            "medicine_id": medicine["id"],
            "medicine_name": medicine["name"],
            "generic_name": medicine["generic_name"],
            "quantity": quantity,
            "unit_price": line_total / quantity,
            "line_total": line_total,
            "allocations": allocations,
        }

    def finalize_sale(
        self,
        patient_name: str,
        operator_id: int,
        basket_items: list[dict[str, object]],
    ) -> dict[str, object]:
        """Create a sale and deduct stock using FEFO inside one transaction."""
        receipt_number = self._generate_receipt_number()

        with get_connection() as connection:
            try:
                sale_lines: list[dict[str, object]] = []
                grand_total = 0.0

                aggregated_items: dict[int, int] = {}
                for item in basket_items:
                    medicine_id = int(item["medicine_id"])
                    aggregated_items[medicine_id] = (
                        aggregated_items.get(medicine_id, 0) + int(item["quantity"])
                    )

                for medicine_id, quantity in aggregated_items.items():
                    allocation = self._allocate_inside_transaction(
                        connection,
                        medicine_id,
                        quantity,
                    )
                    sale_lines.extend(allocation)
                    grand_total += sum(float(line["line_total"]) for line in allocation)

                sale_cursor = connection.execute(
                    """
                    INSERT INTO sales (
                        receipt_number, patient_name, operator_id, grand_total
                    )
                    VALUES (?, ?, ?, ?)
                    """,
                    (receipt_number, patient_name, operator_id, grand_total),
                )
                sale_id = int(sale_cursor.lastrowid)

                for line in sale_lines:
                    connection.execute(
                        """
                        INSERT INTO sale_items (
                            sale_id, medicine_id, batch_id, quantity_sold,
                            unit_price, line_total
                        )
                        VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        (
                            sale_id,
                            line["medicine_id"],
                            line["batch_id"],
                            line["quantity_sold"],
                            line["unit_price"],
                            line["line_total"],
                        ),
                    )
                    connection.execute(
                        """
                        UPDATE batches
                        SET quantity = quantity - ?
                        WHERE id = ?
                        """,
                        (line["quantity_sold"], line["batch_id"]),
                    )

                log_action(
                    connection,
                    operator_id,
                    "FINALIZE_SALE",
                    (
                        f"Finalized sale {receipt_number} for {patient_name}; "
                        f"total XAF {grand_total:,.0f}."
                    ),
                )

                return {
                    "sale_id": sale_id,
                    "receipt_number": receipt_number,
                    "grand_total": grand_total,
                    "line_count": len(sale_lines),
                }
            except Exception:
                connection.rollback()
                raise

    def _allocate_inside_transaction(
        self,
        connection,
        medicine_id: int,
        quantity: int,
    ) -> list[dict[str, object]]:
        rows = connection.execute(
            """
            SELECT id, quantity, selling_price
            FROM batches
            WHERE medicine_id = ?
              AND quantity > 0
              AND date(expiry_date) >= date('now', 'localtime')
            ORDER BY date(expiry_date) ASC, id ASC
            """,
            (medicine_id,),
        ).fetchall()

        remaining = quantity
        allocation: list[dict[str, object]] = []
        for row in rows:
            if remaining <= 0:
                break
            quantity_sold = min(remaining, int(row["quantity"]))
            unit_price = float(row["selling_price"])
            allocation.append(
                {
                    "medicine_id": medicine_id,
                    "batch_id": row["id"],
                    "quantity_sold": quantity_sold,
                    "unit_price": unit_price,
                    "line_total": quantity_sold * unit_price,
                }
            )
            remaining -= quantity_sold

        if remaining > 0:
            available = quantity - remaining
            raise ValueError(f"Insufficient stock. Available quantity is {available}.")
        return allocation

    @staticmethod
    def _generate_receipt_number() -> str:
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S%f")
        return f"CME-{timestamp}"
