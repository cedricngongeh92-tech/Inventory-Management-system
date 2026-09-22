"""Dashboard controller for summary cards, alerts, and navigation."""

from __future__ import annotations

from app.models.report_model import ReportModel


class DashboardController:
    """Coordinate dashboard view data from read-only report queries."""

    def __init__(self) -> None:
        self.report_model = ReportModel()

    def get_dashboard_data(self) -> dict[str, object]:
        """Return all dashboard data in one structure for the view."""
        expiry_alerts = self.report_model.get_expiry_alerts()
        return {
            "summary": self.report_model.get_dashboard_summary(),
            "recent_sales": self.report_model.get_recent_sales(),
            "low_stock": self.report_model.get_low_stock_medicines(),
            "expired": expiry_alerts["expired"],
            "near_expiry": expiry_alerts["near_expiry"],
        }
