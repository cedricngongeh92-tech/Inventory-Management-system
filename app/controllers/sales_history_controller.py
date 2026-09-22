"""Sales history controller for filtering and receipt reprints."""

from __future__ import annotations

from app.models.sale_model import SaleModel
from app.utils.session import get_current_user


SALES_HISTORY_ROLES = {"Administrator", "Pharmacist", "Manager", "Accountant"}


class SalesHistoryController:
    """Coordinate sales history access and data loading."""

    def __init__(self) -> None:
        self.sale_model = SaleModel()

    def can_view_sales_history(self) -> bool:
        """Return True when the current user may view completed sales."""
        current_user = get_current_user()
        return bool(current_user and current_user["role"] in SALES_HISTORY_ROLES)

    def get_sales(
        self,
        start_date: str = "",
        end_date: str = "",
        receipt_number: str = "",
        patient_name: str = "",
        operator_name: str = "",
    ) -> list[dict[str, object]]:
        """Return filtered sales if the user has access."""
        if not self.can_view_sales_history():
            return []

        return self.sale_model.get_sales_history(
            start_date=start_date,
            end_date=end_date,
            receipt_number=receipt_number,
            patient_name=patient_name,
            operator_name=operator_name,
        )

    def get_receipt_data(self, sale_id: int) -> dict[str, object]:
        """Return receipt details for a selected sale."""
        if not self.can_view_sales_history():
            raise PermissionError("Your role is not allowed to view sales history.")
        return self.sale_model.get_receipt_data(sale_id)
