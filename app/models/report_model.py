"""Report data model for dashboard and reporting queries."""

from __future__ import annotations

from datetime import date

from app.models.database import get_connection


class ReportModel:
    """Read-only database queries used by dashboards and reports."""

    def get_sales_report(self, start_date: str, end_date: str, title: str) -> dict[str, object]:
        """Return sales totals and completed sales for a date range."""
        with get_connection() as connection:
            summary = connection.execute(
                """
                SELECT
                    COALESCE(SUM(grand_total), 0) AS total_revenue,
                    COUNT(*) AS transactions
                FROM sales
                WHERE date(sale_date) >= date(?)
                  AND date(sale_date) <= date(?)
                """,
                (start_date, end_date),
            ).fetchone()
            rows = connection.execute(
                """
                SELECT
                    s.receipt_number,
                    s.patient_name,
                    COALESCE(u.full_name, 'Unknown') AS operator_name,
                    s.grand_total,
                    s.sale_date
                FROM sales AS s
                LEFT JOIN users AS u ON u.id = s.operator_id
                WHERE date(s.sale_date) >= date(?)
                  AND date(s.sale_date) <= date(?)
                ORDER BY datetime(s.sale_date) DESC, s.id DESC
                """,
                (start_date, end_date),
            ).fetchall()

        return {
            "title": title,
            "period": f"{start_date} to {end_date}",
            "summary": {
                "Total revenue": float(summary["total_revenue"]),
                "Transactions": int(summary["transactions"]),
            },
            "columns": ["Receipt", "Patient", "Operator", "Grand Total", "Sale Date"],
            "rows": [
                [
                    row["receipt_number"],
                    row["patient_name"],
                    row["operator_name"],
                    float(row["grand_total"]),
                    row["sale_date"],
                ]
                for row in rows
            ],
        }

    def get_low_stock_report(self) -> dict[str, object]:
        """Return medicines at or below low-stock threshold."""
        rows = self.get_low_stock_medicines(limit=10_000)
        return {
            "title": "Low-Stock Report",
            "period": f"As of {date.today().isoformat()}",
            "summary": {"Low-stock items": len(rows)},
            "columns": ["Medicine", "Category", "Threshold", "Total Stock"],
            "rows": [
                [
                    row["name"],
                    row["category"] or "",
                    int(row["low_stock_threshold"]),
                    int(row["total_quantity"]),
                ]
                for row in rows
            ],
        }

    def get_expiry_report(self) -> dict[str, object]:
        """Return expired and near-expiry batches."""
        with get_connection() as connection:
            rows = connection.execute(
                """
                SELECT
                    m.name,
                    b.batch_number,
                    b.quantity,
                    b.expiry_date,
                    CASE
                        WHEN date(b.expiry_date) < date('now', 'localtime')
                            THEN 'Expired'
                        WHEN date(b.expiry_date) <= date('now', '+3 months', 'localtime')
                            THEN 'Near expiry'
                        ELSE 'Valid'
                    END AS status
                FROM batches AS b
                INNER JOIN medicines AS m ON m.id = b.medicine_id
                WHERE b.quantity > 0
                  AND date(b.expiry_date) <= date('now', '+3 months', 'localtime')
                ORDER BY date(b.expiry_date) ASC, m.name ASC
                """
            ).fetchall()

        expired_count = sum(1 for row in rows if row["status"] == "Expired")
        near_expiry_count = sum(1 for row in rows if row["status"] == "Near expiry")
        return {
            "title": "Expired and Near-Expiry Medicines Report",
            "period": f"As of {date.today().isoformat()}",
            "summary": {
                "Expired batches": expired_count,
                "Near-expiry batches": near_expiry_count,
            },
            "columns": ["Medicine", "Batch", "Quantity", "Expiry Date", "Status"],
            "rows": [
                [
                    row["name"],
                    row["batch_number"],
                    int(row["quantity"]),
                    row["expiry_date"],
                    row["status"],
                ]
                for row in rows
            ],
        }

    def get_best_selling_report(self, start_date: str, end_date: str) -> dict[str, object]:
        """Return best-selling medicines by quantity and revenue."""
        with get_connection() as connection:
            rows = connection.execute(
                """
                SELECT
                    m.name,
                    COALESCE(m.generic_name, '') AS generic_name,
                    SUM(si.quantity_sold) AS quantity_sold,
                    SUM(si.line_total) AS revenue
                FROM sale_items AS si
                INNER JOIN sales AS s ON s.id = si.sale_id
                INNER JOIN medicines AS m ON m.id = si.medicine_id
                WHERE date(s.sale_date) >= date(?)
                  AND date(s.sale_date) <= date(?)
                GROUP BY m.id
                ORDER BY quantity_sold DESC, revenue DESC
                """
                ,
                (start_date, end_date),
            ).fetchall()

        return {
            "title": "Best-Selling Medicines Report",
            "period": f"{start_date} to {end_date}",
            "summary": {"Medicines sold": len(rows)},
            "columns": ["Medicine", "Generic Name", "Quantity Sold", "Revenue"],
            "rows": [
                [
                    row["name"],
                    row["generic_name"],
                    int(row["quantity_sold"]),
                    float(row["revenue"]),
                ]
                for row in rows
            ],
        }

    def get_profit_estimate_report(self, start_date: str, end_date: str) -> dict[str, object]:
        """Estimate profit from sale prices minus current batch cost prices."""
        with get_connection() as connection:
            rows = connection.execute(
                """
                SELECT
                    m.name,
                    SUM(si.quantity_sold) AS quantity_sold,
                    AVG(b.cost_price) AS average_cost_price,
                    AVG(si.unit_price) AS average_selling_price,
                    SUM(si.line_total) AS revenue,
                    SUM(si.quantity_sold * b.cost_price) AS estimated_cost,
                    SUM(si.line_total - (si.quantity_sold * b.cost_price)) AS estimated_profit
                FROM sale_items AS si
                INNER JOIN sales AS s ON s.id = si.sale_id
                INNER JOIN medicines AS m ON m.id = si.medicine_id
                INNER JOIN batches AS b ON b.id = si.batch_id
                WHERE date(s.sale_date) >= date(?)
                  AND date(s.sale_date) <= date(?)
                GROUP BY m.id
                ORDER BY estimated_profit DESC
                """,
                (start_date, end_date),
            ).fetchall()

        total_profit = sum(float(row["estimated_profit"] or 0) for row in rows)
        total_revenue = sum(float(row["revenue"] or 0) for row in rows)
        return {
            "title": "Profit Estimate Report",
            "period": f"{start_date} to {end_date}",
            "summary": {
                "Total revenue": total_revenue,
                "Estimated profit": total_profit,
            },
            "columns": [
                "Medicine",
                "Qty Sold",
                "Avg Cost",
                "Avg Selling",
                "Revenue",
                "Estimated Cost",
                "Estimated Profit",
            ],
            "rows": [
                [
                    row["name"],
                    int(row["quantity_sold"]),
                    float(row["average_cost_price"] or 0),
                    float(row["average_selling_price"] or 0),
                    float(row["revenue"] or 0),
                    float(row["estimated_cost"] or 0),
                    float(row["estimated_profit"] or 0),
                ]
                for row in rows
            ],
        }

    def get_dashboard_summary(self) -> dict[str, float | int]:
        """Return high-level sales, stock, and expiry metrics."""
        with get_connection() as connection:
            today_sales = connection.execute(
                """
                SELECT COALESCE(SUM(grand_total), 0)
                FROM sales
                WHERE date(sale_date) = date('now', 'localtime')
                """
            ).fetchone()[0]
            transactions_today = connection.execute(
                """
                SELECT COUNT(*)
                FROM sales
                WHERE date(sale_date) = date('now', 'localtime')
                """
            ).fetchone()[0]
            low_stock_count = connection.execute(
                """
                SELECT COUNT(*)
                FROM medicines AS m
                WHERE (
                    SELECT COALESCE(SUM(b.quantity), 0)
                    FROM batches AS b
                    WHERE b.medicine_id = m.id
                ) <= m.low_stock_threshold
                """
            ).fetchone()[0]
            expired_count = connection.execute(
                """
                SELECT COUNT(DISTINCT medicine_id)
                FROM batches
                WHERE quantity > 0
                  AND date(expiry_date) < date('now', 'localtime')
                """
            ).fetchone()[0]
            near_expiry_count = connection.execute(
                """
                SELECT COUNT(DISTINCT medicine_id)
                FROM batches
                WHERE quantity > 0
                  AND date(expiry_date) >= date('now', 'localtime')
                  AND date(expiry_date) <= date('now', '+3 months', 'localtime')
                """
            ).fetchone()[0]

        return {
            "today_sales_revenue": float(today_sales),
            "transactions_today": int(transactions_today),
            "low_stock_medicines": int(low_stock_count),
            "expired_medicines": int(expired_count),
            "near_expiry_medicines": int(near_expiry_count),
        }

    def get_recent_sales(self, limit: int = 8) -> list[dict[str, str | float]]:
        """Return the most recent sales for the dashboard table."""
        with get_connection() as connection:
            rows = connection.execute(
                """
                SELECT
                    s.receipt_number,
                    s.patient_name,
                    COALESCE(u.full_name, 'Unknown') AS operator_name,
                    s.grand_total,
                    s.sale_date
                FROM sales AS s
                LEFT JOIN users AS u ON u.id = s.operator_id
                ORDER BY datetime(s.sale_date) DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

        return [dict(row) for row in rows]

    def get_low_stock_medicines(self, limit: int = 8) -> list[dict[str, str | int]]:
        """Return medicines whose total stock is at or below threshold."""
        with get_connection() as connection:
            rows = connection.execute(
                """
                SELECT
                    m.name,
                    m.category,
                    m.low_stock_threshold,
                    COALESCE(SUM(b.quantity), 0) AS total_quantity
                FROM medicines AS m
                LEFT JOIN batches AS b ON b.medicine_id = m.id
                GROUP BY m.id
                HAVING total_quantity <= m.low_stock_threshold
                ORDER BY total_quantity ASC, m.name ASC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

        return [dict(row) for row in rows]

    def get_expiry_alerts(self, limit: int = 8) -> dict[str, list[dict[str, str | int]]]:
        """Return expired and near-expiry medicine batches."""
        with get_connection() as connection:
            expired_rows = connection.execute(
                """
                SELECT
                    m.name,
                    b.batch_number,
                    b.quantity,
                    b.expiry_date
                FROM batches AS b
                INNER JOIN medicines AS m ON m.id = b.medicine_id
                WHERE b.quantity > 0
                  AND date(b.expiry_date) < date('now', 'localtime')
                ORDER BY date(b.expiry_date) ASC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
            near_expiry_rows = connection.execute(
                """
                SELECT
                    m.name,
                    b.batch_number,
                    b.quantity,
                    b.expiry_date
                FROM batches AS b
                INNER JOIN medicines AS m ON m.id = b.medicine_id
                WHERE b.quantity > 0
                  AND date(b.expiry_date) >= date('now', 'localtime')
                  AND date(b.expiry_date) <= date('now', '+3 months', 'localtime')
                ORDER BY date(b.expiry_date) ASC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

        return {
            "expired": [dict(row) for row in expired_rows],
            "near_expiry": [dict(row) for row in near_expiry_rows],
        }
