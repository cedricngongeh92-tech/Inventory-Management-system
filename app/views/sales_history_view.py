"""Sales history view for completed sales and receipt reprints."""

from __future__ import annotations

from PyQt6.QtCore import QDate, Qt
from PyQt6.QtWidgets import (
    QCheckBox,
    QDateEdit,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.controllers.sales_history_controller import SalesHistoryController
from app.utils.i18n import translate_text
from app.views.receipt_view import ReceiptView


class SalesHistoryView(QWidget):
    """Filterable sales history table with receipt reopening."""

    def __init__(self) -> None:
        super().__init__()
        self.controller = SalesHistoryController()
        self.sales: list[dict[str, object]] = []
        self._build_ui()
        self._set_access_enabled(self.controller.can_view_sales_history())
        self.refresh()

    def _build_ui(self) -> None:
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(30, 26, 30, 30)
        root_layout.setSpacing(18)

        header = QVBoxLayout()
        header.setSpacing(4)
        title = QLabel("Sales History")
        title.setObjectName("pageTitle")
        subtitle = QLabel("Review completed pharmacy sales and reopen receipts")
        subtitle.setObjectName("pageMessage")
        header.addWidget(title)
        header.addWidget(subtitle)

        filter_panel = QFrame()
        filter_panel.setObjectName("salesHistoryPanel")
        filter_layout = QGridLayout(filter_panel)
        filter_layout.setContentsMargins(18, 16, 18, 16)
        filter_layout.setHorizontalSpacing(12)
        filter_layout.setVerticalSpacing(10)

        self.use_date_filter = QCheckBox("Use date range")
        self.use_date_filter.setChecked(False)
        self.use_date_filter.stateChanged.connect(self.refresh)

        self.start_date_input = QDateEdit()
        self.start_date_input.setCalendarPopup(True)
        self.start_date_input.setDisplayFormat("yyyy-MM-dd")
        self.start_date_input.setDate(QDate.currentDate().addMonths(-1))
        self.start_date_input.dateChanged.connect(self.refresh)

        self.end_date_input = QDateEdit()
        self.end_date_input.setCalendarPopup(True)
        self.end_date_input.setDisplayFormat("yyyy-MM-dd")
        self.end_date_input.setDate(QDate.currentDate())
        self.end_date_input.dateChanged.connect(self.refresh)

        self.receipt_filter = QLineEdit()
        self.receipt_filter.setPlaceholderText("Receipt number")
        self.receipt_filter.textChanged.connect(self.refresh)

        self.patient_filter = QLineEdit()
        self.patient_filter.setPlaceholderText("Patient name")
        self.patient_filter.textChanged.connect(self.refresh)

        self.operator_filter = QLineEdit()
        self.operator_filter.setPlaceholderText("Operator name")
        self.operator_filter.textChanged.connect(self.refresh)

        refresh_button = QPushButton("Refresh")
        refresh_button.setObjectName("secondaryButton")
        refresh_button.clicked.connect(self.refresh)

        filter_layout.addWidget(self.use_date_filter, 0, 0)
        filter_layout.addWidget(QLabel("From"), 0, 1)
        filter_layout.addWidget(self.start_date_input, 0, 2)
        filter_layout.addWidget(QLabel("To"), 0, 3)
        filter_layout.addWidget(self.end_date_input, 0, 4)
        filter_layout.addWidget(refresh_button, 0, 5)
        filter_layout.addWidget(self.receipt_filter, 1, 0, 1, 2)
        filter_layout.addWidget(self.patient_filter, 1, 2, 1, 2)
        filter_layout.addWidget(self.operator_filter, 1, 4, 1, 2)

        table_panel = QFrame()
        table_panel.setObjectName("salesHistoryPanel")
        table_layout = QVBoxLayout(table_panel)
        table_layout.setContentsMargins(18, 16, 18, 18)
        table_layout.setSpacing(12)

        table_header = QHBoxLayout()
        section_title = QLabel("Completed Sales")
        section_title.setObjectName("sectionTitle")
        self.open_receipt_button = QPushButton("Open Receipt")
        self.open_receipt_button.setObjectName("primaryButton")
        self.open_receipt_button.clicked.connect(self._open_selected_sale)
        table_header.addWidget(section_title)
        table_header.addStretch(1)
        table_header.addWidget(self.open_receipt_button)

        self.sales_table = QTableWidget(0, 6)
        self.sales_table.setObjectName("dataTable")
        self.sales_table.setHorizontalHeaderLabels(
            ["ID", "Receipt", "Patient", "Operator", "Grand Total", "Sale Date"]
        )
        self.sales_table.setColumnHidden(0, True)
        self.sales_table.verticalHeader().setVisible(False)
        self.sales_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.sales_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.sales_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.sales_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.sales_table.itemDoubleClicked.connect(self._open_selected_sale)

        table_layout.addLayout(table_header)
        table_layout.addWidget(self.sales_table, 1)

        root_layout.addLayout(header)
        root_layout.addWidget(filter_panel)
        root_layout.addWidget(table_panel, 1)

    def refresh(self) -> None:
        """Reload sales history from the database."""
        if not self.controller.can_view_sales_history():
            self.sales = []
            self._fill_table()
            return

        start_date = ""
        end_date = ""
        if self.use_date_filter.isChecked():
            start_date = self.start_date_input.date().toString("yyyy-MM-dd")
            end_date = self.end_date_input.date().toString("yyyy-MM-dd")

        self.sales = self.controller.get_sales(
            start_date=start_date,
            end_date=end_date,
            receipt_number=self.receipt_filter.text(),
            patient_name=self.patient_filter.text(),
            operator_name=self.operator_filter.text(),
        )
        self._fill_table()

    def _fill_table(self) -> None:
        self.sales_table.setRowCount(len(self.sales))
        for row_index, sale in enumerate(self.sales):
            values = [
                sale["id"],
                sale["receipt_number"],
                sale["patient_name"],
                sale["operator_name"],
                f"XAF {sale['grand_total']:,.2f}",
                sale["sale_date"],
            ]
            for column_index, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                if column_index == 4:
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
                    )
                self.sales_table.setItem(row_index, column_index, item)

    def _open_selected_sale(self, *_args) -> None:
        row = self.sales_table.currentRow()
        if row < 0 or row >= len(self.sales):
            QMessageBox.warning(
                self,
                translate_text("Sales History"),
                translate_text("Select a sale to open."),
            )
            return

        sale_id = int(self.sales_table.item(row, 0).text())
        try:
            receipt_data = self.controller.get_receipt_data(sale_id)
        except Exception as error:
            QMessageBox.warning(
                self,
                translate_text("Sales History"),
                translate_text(f"Sale details could not be opened: {error}"),
            )
            return

        receipt_dialog = ReceiptView(receipt_data, self)
        receipt_dialog.exec()

    def _set_access_enabled(self, enabled: bool) -> None:
        widgets = [
            self.use_date_filter,
            self.start_date_input,
            self.end_date_input,
            self.receipt_filter,
            self.patient_filter,
            self.operator_filter,
            self.open_receipt_button,
        ]
        for widget in widgets:
            widget.setEnabled(enabled)
