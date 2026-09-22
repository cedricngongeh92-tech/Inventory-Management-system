"""Medicine data model for inventory records."""

from __future__ import annotations

from app.models.database import get_connection


class MedicineModel:
    """Database operations for medicines and total stock."""

    def get_medicines(
        self,
        search_text: str = "",
        category: str = "",
    ) -> list[dict[str, object]]:
        """Return medicines with computed total stock and stock status."""
        search_pattern = f"%{search_text.strip()}%"
        category_filter = category.strip()

        query = """
            SELECT
                m.id,
                m.name,
                m.generic_name,
                m.category,
                m.low_stock_threshold,
                m.created_at,
                COALESCE(SUM(b.quantity), 0) AS total_stock
            FROM medicines AS m
            LEFT JOIN batches AS b ON b.medicine_id = m.id
            WHERE (? = ''
                   OR m.name LIKE ?
                   OR COALESCE(m.generic_name, '') LIKE ?)
              AND (? = '' OR COALESCE(m.category, '') = ?)
            GROUP BY m.id
            ORDER BY m.name ASC
        """

        with get_connection() as connection:
            rows = connection.execute(
                query,
                (
                    search_text.strip(),
                    search_pattern,
                    search_pattern,
                    category_filter,
                    category_filter,
                ),
            ).fetchall()

        medicines = [dict(row) for row in rows]
        for medicine in medicines:
            medicine["is_low_stock"] = (
                int(medicine["total_stock"]) <= int(medicine["low_stock_threshold"])
            )
        return medicines

    def get_categories(self) -> list[str]:
        """Return medicine categories for the filter dropdown."""
        with get_connection() as connection:
            rows = connection.execute(
                """
                SELECT DISTINCT category
                FROM medicines
                WHERE category IS NOT NULL AND TRIM(category) != ''
                ORDER BY category ASC
                """
            ).fetchall()
        return [row["category"] for row in rows]

    def add_medicine(
        self,
        name: str,
        generic_name: str,
        category: str,
        low_stock_threshold: int,
    ) -> int:
        """Insert a new medicine and return its id."""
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
            return int(cursor.lastrowid)

    def update_medicine(
        self,
        medicine_id: int,
        name: str,
        generic_name: str,
        category: str,
        low_stock_threshold: int,
    ) -> None:
        """Update an existing medicine."""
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
