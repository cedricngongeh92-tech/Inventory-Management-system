"""Medicine batch data model for FEFO stock tracking."""

from __future__ import annotations

from app.models.database import get_connection


class BatchModel:
    """Database operations for medicine batches."""

    def get_batches(self, medicine_id: int | None = None) -> list[dict[str, object]]:
        """Return batches, optionally filtered by medicine."""
        query = """
            SELECT
                b.id,
                b.medicine_id,
                m.name AS medicine_name,
                b.batch_number,
                b.quantity,
                b.expiry_date,
                b.cost_price,
                b.selling_price,
                CASE
                    WHEN date(b.expiry_date) < date('now', 'localtime')
                        THEN 'expired'
                    WHEN date(b.expiry_date) <= date('now', 'localtime', '+3 months')
                        THEN 'near_expiry'
                    ELSE 'valid'
                END AS expiry_status
            FROM batches AS b
            INNER JOIN medicines AS m ON m.id = b.medicine_id
            WHERE (? IS NULL OR b.medicine_id = ?)
            ORDER BY date(b.expiry_date) ASC, m.name ASC, b.batch_number ASC
        """

        with get_connection() as connection:
            rows = connection.execute(query, (medicine_id, medicine_id)).fetchall()
        return [dict(row) for row in rows]

    def get_available_stock(self, medicine_id: int) -> int:
        """Return non-expired stock available for sale."""
        with get_connection() as connection:
            row = connection.execute(
                """
                SELECT COALESCE(SUM(quantity), 0)
                FROM batches
                WHERE medicine_id = ?
                  AND quantity > 0
                  AND date(expiry_date) >= date('now', 'localtime')
                """,
                (medicine_id,),
            ).fetchone()
        return int(row[0])

    def get_fefo_batches(self, medicine_id: int) -> list[dict[str, object]]:
        """Return saleable batches ordered by earliest expiry first."""
        with get_connection() as connection:
            rows = connection.execute(
                """
                SELECT
                    id,
                    medicine_id,
                    batch_number,
                    quantity,
                    expiry_date,
                    selling_price
                FROM batches
                WHERE medicine_id = ?
                  AND quantity > 0
                  AND date(expiry_date) >= date('now', 'localtime')
                ORDER BY date(expiry_date) ASC, id ASC
                """,
                (medicine_id,),
            ).fetchall()
        return [dict(row) for row in rows]

    def add_batch(
        self,
        medicine_id: int,
        batch_number: str,
        quantity: int,
        expiry_date: str,
        cost_price: float,
        selling_price: float,
    ) -> int:
        """Insert a new medicine batch and return its id."""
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
            return int(cursor.lastrowid)

    def update_batch(
        self,
        batch_id: int,
        quantity: int,
        cost_price: float,
        selling_price: float,
        expiry_date: str,
    ) -> None:
        """Update quantity, prices, and expiry date for an existing batch."""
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
