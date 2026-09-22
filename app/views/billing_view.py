"""Billing view for prescriptions, sales, and FEFO stock deduction."""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.controllers.billing_controller import BillingController
from app.utils.i18n import translate_text
from app.views.receipt_view import ReceiptView


class BillingView(QWidget):
    """Prescription billing screen with basket and sale finalization."""

    def __init__(self) -> None:
        super().__init__()
        self.controller = BillingController()
        self.selected_medicine: dict[str, object] | None = None
        self.search_results: list[dict[str, object]] = []
        self.basket_items: list[dict[str, object]] = []
        self._build_ui()
        self._set_processing_enabled(self.controller.can_process_sales())
        self._search_medicines()

    def _build_ui(self) -> None:
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(30, 26, 30, 30)
        root_layout.setSpacing(18)

        header = QVBoxLayout()
        header.setSpacing(4)
        title = QLabel("Billing")
        title.setObjectName("pageTitle")
        subtitle = QLabel("Enter prescriptions, build a basket, and finalize FEFO stock deduction")
        subtitle.setObjectName("pageMessage")
        header.addWidget(title)
        header.addWidget(subtitle)

        patient_panel = QFrame()
        patient_panel.setObjectName("billingPanel")
        patient_layout = QGridLayout(patient_panel)
        patient_layout.setContentsMargins(18, 16, 18, 16)
        patient_layout.setHorizontalSpacing(12)
        patient_layout.addWidget(QLabel("Patient name"), 0, 0)
        self.patient_name_input = QLineEdit()
        self.patient_name_input.setPlaceholderText("Required patient name")
        patient_layout.addWidget(self.patient_name_input, 0, 1)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setObjectName("billingSplitter")
        splitter.addWidget(self._build_search_panel())
        splitter.addWidget(self._build_basket_panel())
        splitter.setSizes([520, 620])

        root_layout.addLayout(header)
        root_layout.addWidget(patient_panel)
        root_layout.addWidget(splitter, 1)

    def _build_search_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("billingPanel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(18, 16, 18, 18)
        layout.setSpacing(12)

        title = QLabel("Medicine Search")
        title.setObjectName("sectionTitle")

        search_row = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setObjectName("billingSearch")
        self.search_input.setPlaceholderText("Search by medicine or generic name")
        self.search_input.textChanged.connect(self._search_medicines)

        search_button = QPushButton("Search")
        search_button.setObjectName("secondaryButton")
        search_button.clicked.connect(self._search_medicines)
        search_row.addWidget(self.search_input, 1)
        search_row.addWidget(search_button)

        self.results_table = QTableWidget(0, 5)
        self.results_table.setObjectName("dataTable")
        self.results_table.setHorizontalHeaderLabels(
            ["ID", "Medicine", "Generic", "Available", "FEFO Price"]
        )
        self.results_table.setColumnHidden(0, True)
        self.results_table.verticalHeader().setVisible(False)
        self.results_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.results_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.results_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.results_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.results_table.itemSelectionChanged.connect(self._medicine_selected)

        quantity_row = QGridLayout()
        quantity_row.setHorizontalSpacing(10)
        self.available_stock_label = QLabel("Available stock: 0")
        self.available_stock_label.setObjectName("mutedText")
        self.quantity_input = QSpinBox()
        self.quantity_input.setRange(1, 1_000_000)
        self.quantity_input.setValue(1)
        self.add_to_basket_button = QPushButton("Add to Basket")
        self.add_to_basket_button.setObjectName("primaryButton")
        self.add_to_basket_button.clicked.connect(self._add_to_basket)

        quantity_row.addWidget(self.available_stock_label, 0, 0, 1, 2)
        quantity_row.addWidget(QLabel("Quantity"), 1, 0)
        quantity_row.addWidget(self.quantity_input, 1, 1)
        quantity_row.addWidget(self.add_to_basket_button, 2, 0, 1, 2)

        layout.addWidget(title)
        layout.addLayout(search_row)
        layout.addWidget(self.results_table, 1)
        layout.addLayout(quantity_row)
        return panel

    def _build_basket_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("billingPanel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(18, 16, 18, 18)
        layout.setSpacing(12)

        title = QLabel("Basket")
        title.setObjectName("sectionTitle")

        self.basket_table = QTableWidget(0, 5)
        self.basket_table.setObjectName("dataTable")
        self.basket_table.setHorizontalHeaderLabels(
            ["Medicine ID", "Medicine", "Quantity", "Unit Price", "Line Total"]
        )
        self.basket_table.setColumnHidden(0, True)
        self.basket_table.verticalHeader().setVisible(False)
        self.basket_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.basket_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.basket_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.basket_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        actions = QHBoxLayout()
        self.remove_item_button = QPushButton("Remove Item")
        self.remove_item_button.setObjectName("secondaryButton")
        self.remove_item_button.clicked.connect(self._remove_selected_item)
        actions.addWidget(self.remove_item_button)
        actions.addStretch(1)

        total_row = QHBoxLayout()
        total_caption = QLabel("Grand Total")
        total_caption.setObjectName("sectionTitle")
        self.grand_total_label = QLabel("XAF 0")
        self.grand_total_label.setObjectName("grandTotal")
        total_row.addWidget(total_caption)
        total_row.addStretch(1)
        total_row.addWidget(self.grand_total_label)

        self.finalize_button = QPushButton("Finalize Sale")
        self.finalize_button.setObjectName("primaryButton")
        self.finalize_button.clicked.connect(self._finalize_sale)

        layout.addWidget(title)
        layout.addWidget(self.basket_table, 1)
        layout.addLayout(actions)
        layout.addLayout(total_row)
        layout.addWidget(self.finalize_button)
        return panel

    def refresh(self) -> None:
        """Refresh search results after stock changes."""
        self._search_medicines()

    def _search_medicines(self) -> None:
        self.search_results = self.controller.search_medicines(self.search_input.text())
        self.results_table.setRowCount(len(self.search_results))
        for row_index, medicine in enumerate(self.search_results):
            values = [
                medicine["id"],
                medicine["name"],
                medicine["generic_name"] or "",
                medicine["available_stock"],
                f"XAF {medicine['selling_price']:,.2f}",
            ]
            for column_index, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                if column_index in {3, 4}:
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
                    )
                self.results_table.setItem(row_index, column_index, item)

        if self.search_results:
            self.results_table.selectRow(0)
        else:
            self.selected_medicine = None
            source = "Available stock: 0"
            self.available_stock_label.setProperty("i18nSourceText", source)
            self.available_stock_label.setText(translate_text(source))

    def _medicine_selected(self) -> None:
        row = self.results_table.currentRow()
        if row < 0 or row >= len(self.search_results):
            return
        self.selected_medicine = self.search_results[row]
        available_stock = int(self.selected_medicine["available_stock"])
        source = f"Available stock: {available_stock}"
        self.available_stock_label.setProperty("i18nSourceText", source)
        self.available_stock_label.setText(translate_text(source))
        self.quantity_input.setMaximum(max(1, available_stock))

    def _add_to_basket(self) -> None:
        if self.selected_medicine is None:
            self._show_warning("Select a medicine before adding it to the basket.")
            return

        success, message, quote = self.controller.quote_item(
            int(self.selected_medicine["id"]),
            self.quantity_input.value(),
        )
        if not success or quote is None:
            self._show_warning(message)
            return

        self.basket_items.append(quote)
        self._refresh_basket()

    def _remove_selected_item(self) -> None:
        row = self.basket_table.currentRow()
        if row < 0 or row >= len(self.basket_items):
            self._show_warning("Select a basket item to remove.")
            return
        self.basket_items.pop(row)
        self._refresh_basket()

    def _refresh_basket(self) -> None:
        self.basket_table.setRowCount(len(self.basket_items))
        for row_index, item in enumerate(self.basket_items):
            values = [
                item["medicine_id"],
                item["medicine_name"],
                item["quantity"],
                f"XAF {item['unit_price']:,.2f}",
                f"XAF {item['line_total']:,.2f}",
            ]
            for column_index, value in enumerate(values):
                table_item = QTableWidgetItem(str(value))
                if column_index in {2, 3, 4}:
                    table_item.setTextAlignment(
                        Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
                    )
                self.basket_table.setItem(row_index, column_index, table_item)

        grand_total = sum(float(item["line_total"]) for item in self.basket_items)
        self.grand_total_label.setText(f"XAF {grand_total:,.2f}")

    def _finalize_sale(self) -> None:
        success, message, result = self.controller.finalize_sale(
            self.patient_name_input.text(),
            self.basket_items,
        )
        if not success or result is None:
            self._show_warning(message)
            return

        receipt_dialog = ReceiptView(result["receipt"], self)
        receipt_dialog.exec()
        self.patient_name_input.clear()
        self.basket_items.clear()
        self._refresh_basket()
        self.refresh()

    def _set_processing_enabled(self, enabled: bool) -> None:
        widgets = [
            self.patient_name_input,
            self.search_input,
            self.quantity_input,
            self.add_to_basket_button,
            self.remove_item_button,
            self.finalize_button,
        ]
        for widget in widgets:
            widget.setEnabled(enabled)

    def _show_warning(self, message: str) -> None:
        QMessageBox.warning(
            self,
            translate_text("Billing"),
            translate_text(message),
        )
