"""Report controller for sales and stock reporting workflows."""

from __future__ import annotations

from calendar import monthrange
from datetime import date
from pathlib import Path

from app.models.report_model import ReportModel
from app.utils.excel_export import save_report_excel
from app.utils.pdf_export import save_report_pdf
from app.utils.session import get_current_user


REPORT_ROLES = {"Administrator", "Manager", "Accountant"}

REPORT_TYPES = {
    "daily_sales": "Daily Sales Report",
    "monthly_sales": "Monthly Sales Report",
    "yearly_sales": "Yearly Sales Report",
    "date_range": "Date Range Sales Report",
    "low_stock": "Low-Stock Report",
    "expiry": "Expired and Near-Expiry Medicines Report",
    "best_selling": "Best-Selling Medicines Report",
    "profit_estimate": "Profit Estimate Report",
}


class ReportController:
    """Coordinate report access, generation, and exports."""

    def __init__(self) -> None:
        self.report_model = ReportModel()

    def can_access_reports(self) -> bool:
        """Return True when the current role may view financial reports."""
        current_user = get_current_user()
        return bool(current_user and current_user["role"] in REPORT_ROLES)

    def generate_report(
        self,
        report_type: str,
        start_date: date,
        end_date: date,
    ) -> dict[str, object]:
        """Generate the selected report."""
        if not self.can_access_reports():
            raise PermissionError("Your role is not allowed to access reports.")

        start_text, end_text = self._resolve_period(report_type, start_date, end_date)
        if report_type == "daily_sales":
            return self.report_model.get_sales_report(start_text, end_text, REPORT_TYPES[report_type])
        if report_type == "monthly_sales":
            return self.report_model.get_sales_report(start_text, end_text, REPORT_TYPES[report_type])
        if report_type == "yearly_sales":
            return self.report_model.get_sales_report(start_text, end_text, REPORT_TYPES[report_type])
        if report_type == "date_range":
            return self.report_model.get_sales_report(start_text, end_text, REPORT_TYPES[report_type])
        if report_type == "low_stock":
            return self.report_model.get_low_stock_report()
        if report_type == "expiry":
            return self.report_model.get_expiry_report()
        if report_type == "best_selling":
            return self.report_model.get_best_selling_report(start_text, end_text)
        if report_type == "profit_estimate":
            return self.report_model.get_profit_estimate_report(start_text, end_text)

        raise ValueError("Unknown report type.")

    def export_pdf(self, report_data: dict[str, object]) -> Path:
        """Export report data to PDF."""
        if not self.can_access_reports():
            raise PermissionError("Your role is not allowed to export reports.")
        return save_report_pdf(report_data)

    def export_excel(self, report_data: dict[str, object]) -> Path:
        """Export report data to Excel."""
        if not self.can_access_reports():
            raise PermissionError("Your role is not allowed to export reports.")
        return save_report_excel(report_data)

    def _resolve_period(
        self,
        report_type: str,
        start_date: date,
        end_date: date,
    ) -> tuple[str, str]:
        if report_type == "daily_sales":
            return start_date.isoformat(), start_date.isoformat()

        if report_type == "monthly_sales":
            month_start = start_date.replace(day=1)
            month_end = start_date.replace(day=monthrange(start_date.year, start_date.month)[1])
            return month_start.isoformat(), month_end.isoformat()

        if report_type == "yearly_sales":
            return date(start_date.year, 1, 1).isoformat(), date(start_date.year, 12, 31).isoformat()

        if end_date < start_date:
            raise ValueError("End date cannot be before start date.")
        return start_date.isoformat(), end_date.isoformat()
