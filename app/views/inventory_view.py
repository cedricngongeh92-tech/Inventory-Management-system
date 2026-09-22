"""Inventory view for medicines and batch management."""

from __future__ import annotations

from PyQt6.QtCore import QDate, Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QComboBox,
    QDateEdit,
    QDoubleSpinBox,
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

from app.controllers.inventory_controller import InventoryController
from app.utils.i18n import translate_text


class InventoryView(QWidget):
    """Inventory management screen with role-aware editing controls."""

    def __init__(self, view_only: bool = False) -> None:
        super().__init__()
        self.controller = InventoryController()
        self.view_only = view_only or not self.controller.can_edit_inventory()
        self.selected_medicine_id: int | None = None
        self.selected_batch_id: int | None = None
        self.medicines: list[dict[str, object]] = []
        self.batches: list[dict[str, object]] = []
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(30, 26, 30, 30)
        root_layout.setSpacing(18)

        header = QHBoxLayout()
        title_block = QVBoxLayout()
        title_block.setSpacing(4)

        title = QLabel("Inventory")
        title.setObjectName("pageTitle")
        subtitle_text = "Manage medicines, batches, stock levels, and expiry risk"
        if self.view_only:
            subtitle_text = "View medicines, batches, stock levels, and expiry risk"
        subtitle = QLabel(subtitle_text)
        subtitle.setObjectName("pageMessage")

        title_block.addWidget(title)
        title_block.addWidget(subtitle)
        header.addLayout(title_block)
        header.addStretch(1)

        controls = QHBoxLayout()
        controls.setSpacing(10)

        self.search_input = QLineEdit()
        self.search_input.setObjectName("inventorySearch")
        self.search_input.setPlaceholderText("Search medicine or generic name")
        self.search_input.textChanged.connect(self.refresh)

        self.category_filter = QComboBox()
        self.category_filter.setObjectName("inventoryFilter")
        self.category_filter.setProperty("skipTranslation", True)
        self.category_filter.currentIndexChanged.connect(self.refresh)

        refresh_button = QPushButton("Refresh")
        refresh_button.setObjectName("secondaryButton")
        refresh_button.clicked.connect(self.refresh)

        controls.addWidget(self.search_input, 2)
        controls.addWidget(self.category_filter, 1)
        controls.addWidget(refresh_button)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setObjectName("inventorySplitter")

        medicine_panel = self._build_medicine_panel()
        batch_panel = self._build_batch_panel()
        splitter.addWidget(medicine_panel)
        splitter.addWidget(batch_panel)
        splitter.setSizes([620, 520])

        root_layout.addLayout(header)
        root_layout.addLayout(controls)
        root_layout.addWidget(splitter, 1)
        self._set_edit_controls_enabled(not self.view_only)

    def _build_medicine_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("inventoryPanel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(18, 16, 18, 18)
        layout.setSpacing(12)

        panel_title = QLabel("Medicines")
        panel_title.setObjectName("sectionTitle")

        self.medicine_table = QTableWidget(0, 7)
        self.medicine_table.setObjectName("dataTable")
        self.medicine_table.setHorizontalHeaderLabels(
            ["ID", "Name", "Generic", "Category", "Threshold", "Total Stock", "Status"]
        )
        self.medicine_table.setColumnHidden(0, True)
        self.medicine_table.verticalHeader().setVisible(False)
        self.medicine_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.medicine_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.medicine_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.medicine_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.medicine_table.itemSelectionChanged.connect(self._medicine_selected)

        form = QGridLayout()
        form.setHorizontalSpacing(10)
        form.setVerticalSpacing(8)

        self.medicine_name_input = QLineEdit()
        self.medicine_generic_input = QLineEdit()
        self.medicine_category_input = QLineEdit()
        self.low_stock_input = QSpinBox()
        self.low_stock_input.setRange(0, 1_000_000)

        form.addWidget(QLabel("Name"), 0, 0)
        form.addWidget(self.medicine_name_input, 0, 1)
        form.addWidget(QLabel("Generic"), 1, 0)
        form.addWidget(self.medicine_generic_input, 1, 1)
        form.addWidget(QLabel("Category"), 2, 0)
        form.addWidget(self.medicine_category_input, 2, 1)
        form.addWidget(QLabel("Low-stock threshold"), 3, 0)
        form.addWidget(self.low_stock_input, 3, 1)

        buttons = QHBoxLayout()
        self.new_medicine_button = QPushButton("New")
        self.new_medicine_button.setObjectName("secondaryButton")
        self.new_medicine_button.clicked.connect(self._clear_medicine_form)

        self.add_medicine_button = QPushButton("Add Medicine")
        self.add_medicine_button.setObjectName("primaryButton")
        self.add_medicine_button.clicked.connect(self._add_medicine)

        self.update_medicine_button = QPushButton("Update Medicine")
        self.update_medicine_button.setObjectName("secondaryButton")
        self.update_medicine_button.clicked.connect(self._update_medicine)

        buttons.addWidget(self.new_medicine_button)
        buttons.addWidget(self.add_medicine_button)
        buttons.addWidget(self.update_medicine_button)

        layout.addWidget(panel_title)
        layout.addWidget(self.medicine_table, 1)
        layout.addLayout(form)
        layout.addLayout(buttons)
        return panel

    def _build_batch_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("inventoryPanel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(18, 16, 18, 18)
        layout.setSpacing(12)

        panel_title = QLabel("Batches")
        panel_title.setObjectName("sectionTitle")

        self.batch_table = QTableWidget(0, 7)
        self.batch_table.setObjectName("dataTable")
        self.batch_table.setHorizontalHeaderLabels(
            ["ID", "Batch", "Quantity", "Expiry", "Cost", "Selling", "Status"]
        )
        self.batch_table.setColumnHidden(0, True)
        self.batch_table.verticalHeader().setVisible(False)
        self.batch_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.batch_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.batch_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.batch_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.batch_table.itemSelectionChanged.connect(self._batch_selected)

        form = QGridLayout()
        form.setHorizontalSpacing(10)
        form.setVerticalSpacing(8)

        self.batch_number_input = QLineEdit()
        self.batch_quantity_input = QSpinBox()
        self.batch_quantity_input.setRange(0, 1_000_000)
        self.expiry_input = QDateEdit()
        self.expiry_input.setCalendarPopup(True)
        self.expiry_input.setDisplayFormat("yyyy-MM-dd")
        self.expiry_input.setDate(QDate.currentDate().addYears(1))

        self.cost_price_input = QDoubleSpinBox()
        self.cost_price_input.setRange(0, 1_000_000_000)
        self.cost_price_input.setDecimals(2)
        self.cost_price_input.setPrefix("XAF ")

        self.selling_price_input = QDoubleSpinBox()
        self.selling_price_input.setRange(0, 1_000_000_000)
        self.selling_price_input.setDecimals(2)
        self.selling_price_input.setPrefix("XAF ")

        form.addWidget(QLabel("Batch number"), 0, 0)
        form.addWidget(self.batch_number_input, 0, 1)
        form.addWidget(QLabel("Quantity"), 1, 0)
        form.addWidget(self.batch_quantity_input, 1, 1)
        form.addWidget(QLabel("Expiry date"), 2, 0)
        form.addWidget(self.expiry_input, 2, 1)
        form.addWidget(QLabel("Cost price"), 3, 0)
        form.addWidget(self.cost_price_input, 3, 1)
        form.addWidget(QLabel("Selling price"), 4, 0)
        form.addWidget(self.selling_price_input, 4, 1)

        buttons = QHBoxLayout()
        self.new_batch_button = QPushButton("New")
        self.new_batch_button.setObjectName("secondaryButton")
        self.new_batch_button.clicked.connect(self._clear_batch_form)

        self.add_batch_button = QPushButton("Add Batch")
        self.add_batch_button.setObjectName("primaryButton")
        self.add_batch_button.clicked.connect(self._add_batch)

        self.update_batch_button = QPushButton("Update Batch")
        self.update_batch_button.setObjectName("secondaryButton")
        self.update_batch_button.clicked.connect(self._update_batch)

        buttons.addWidget(self.new_batch_button)
        buttons.addWidget(self.add_batch_button)
        buttons.addWidget(self.update_batch_button)

        layout.addWidget(panel_title)
        layout.addWidget(self.batch_table, 1)
        layout.addLayout(form)
        layout.addLayout(buttons)
        return panel

    def refresh(self) -> None:
        """Reload medicines, categories, and selected medicine batches."""
        self._refresh_categories()
        category = self.category_filter.currentData()
        self.medicines = self.controller.get_medicines(
            self.search_input.text(),
            "" if category is None else str(category),
        )
        self._fill_medicine_table()
        self._refresh_batches()

    def _refresh_categories(self) -> None:
        current_value = self.category_filter.currentData()
        self.category_filter.blockSignals(True)
        self.category_filter.clear()
        self.category_filter.addItem(translate_text("All categories"), "")
        for category in self.controller.get_categories():
            self.category_filter.addItem(category, category)
        index = self.category_filter.findData(current_value)
        self.category_filter.setCurrentIndex(index if index >= 0 else 0)
        self.category_filter.blockSignals(False)

    def _refresh_batches(self) -> None:
        self.batches = self.controller.get_batches(self.selected_medicine_id)
        self._fill_batch_table()

    def _fill_medicine_table(self) -> None:
        self.medicine_table.setRowCount(len(self.medicines))
        selected_still_visible = False

        for row_index, medicine in enumerate(self.medicines):
            values = [
                medicine["id"],
                medicine["name"],
                medicine["generic_name"],
                medicine["category"],
                medicine["low_stock_threshold"],
                medicine["total_stock"],
                "Low stock" if medicine["is_low_stock"] else "OK",
            ]
            for column_index, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                if column_index in {4, 5}:
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
                    )
                if medicine["is_low_stock"]:
                    item.setBackground(QColor("#fff7ed"))
                self.medicine_table.setItem(row_index, column_index, item)

            if medicine["id"] == self.selected_medicine_id:
                selected_still_visible = True
                self.medicine_table.selectRow(row_index)

        if not selected_still_visible:
            self.selected_medicine_id = None
            self._clear_medicine_form()
            self._clear_batch_form()

    def _fill_batch_table(self) -> None:
        self.batch_table.setRowCount(len(self.batches))

        for row_index, batch in enumerate(self.batches):
            status = str(batch["expiry_status"]).replace("_", " ").title()
            values = [
                batch["id"],
                batch["batch_number"],
                batch["quantity"],
                batch["expiry_date"],
                f"XAF {batch['cost_price']:,.2f}",
                f"XAF {batch['selling_price']:,.2f}",
                status,
            ]
            for column_index, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                if column_index in {2, 4, 5}:
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
                    )
                if batch["expiry_status"] == "expired":
                    item.setBackground(QColor("#fee2e2"))
                elif batch["expiry_status"] == "near_expiry":
                    item.setBackground(QColor("#fef3c7"))
                self.batch_table.setItem(row_index, column_index, item)

    def _medicine_selected(self) -> None:
        row = self.medicine_table.currentRow()
        if row < 0:
            return

        medicine_id = int(self.medicine_table.item(row, 0).text())
        self.selected_medicine_id = medicine_id
        medicine = next(
            item for item in self.medicines if int(item["id"]) == medicine_id
        )
        self.medicine_name_input.setText(str(medicine["name"]))
        self.medicine_generic_input.setText(str(medicine["generic_name"] or ""))
        self.medicine_category_input.setText(str(medicine["category"] or ""))
        self.low_stock_input.setValue(int(medicine["low_stock_threshold"]))
        self._clear_batch_form()
        self._refresh_batches()

    def _batch_selected(self) -> None:
        row = self.batch_table.currentRow()
        if row < 0:
            return

        batch_id = int(self.batch_table.item(row, 0).text())
        self.selected_batch_id = batch_id
        batch = next(item for item in self.batches if int(item["id"]) == batch_id)

        self.batch_number_input.setText(str(batch["batch_number"]))
        self.batch_quantity_input.setValue(int(batch["quantity"]))
        self.expiry_input.setDate(QDate.fromString(str(batch["expiry_date"]), "yyyy-MM-dd"))
        self.cost_price_input.setValue(float(batch["cost_price"]))
        self.selling_price_input.setValue(float(batch["selling_price"]))

    def _medicine_data(self) -> dict[str, object]:
        return {
            "name": self.medicine_name_input.text(),
            "generic_name": self.medicine_generic_input.text(),
            "category": self.medicine_category_input.text(),
            "low_stock_threshold": self.low_stock_input.value(),
        }

    def _batch_data(self) -> dict[str, object]:
        return {
            "medicine_id": self.selected_medicine_id or 0,
            "batch_number": self.batch_number_input.text(),
            "quantity": self.batch_quantity_input.value(),
            "expiry_date": self.expiry_input.date().toPyDate(),
            "cost_price": self.cost_price_input.value(),
            "selling_price": self.selling_price_input.value(),
        }

    def _add_medicine(self) -> None:
        success, message = self.controller.add_medicine(self._medicine_data())
        self._show_result(success, message)
        if success:
            self.selected_medicine_id = None
            self.refresh()

    def _update_medicine(self) -> None:
        if self.selected_medicine_id is None:
            self._show_result(False, "Select a medicine before updating it.")
            return

        success, message = self.controller.update_medicine(
            self.selected_medicine_id,
            self._medicine_data(),
        )
        self._show_result(success, message)
        if success:
            self.refresh()

    def _add_batch(self) -> None:
        success, message = self.controller.add_batch(self._batch_data())
        self._show_result(success, message)
        if success:
            self._clear_batch_form()
            self.refresh()

    def _update_batch(self) -> None:
        if self.selected_batch_id is None:
            self._show_result(False, "Select a batch before updating it.")
            return

        success, message = self.controller.update_batch(
            self.selected_batch_id,
            self._batch_data(),
        )
        self._show_result(success, message)
        if success:
            self.refresh()

    def _clear_medicine_form(self) -> None:
        self.selected_medicine_id = None
        self.medicine_name_input.clear()
        self.medicine_generic_input.clear()
        self.medicine_category_input.clear()
        self.low_stock_input.setValue(0)
        self.medicine_table.clearSelection()

    def _clear_batch_form(self) -> None:
        self.selected_batch_id = None
        self.batch_number_input.clear()
        self.batch_quantity_input.setValue(0)
        self.expiry_input.setDate(QDate.currentDate().addYears(1))
        self.cost_price_input.setValue(0)
        self.selling_price_input.setValue(0)
        self.batch_table.clearSelection()

    def _set_edit_controls_enabled(self, enabled: bool) -> None:
        edit_widgets = [
            self.medicine_name_input,
            self.medicine_generic_input,
            self.medicine_category_input,
            self.low_stock_input,
            self.new_medicine_button,
            self.add_medicine_button,
            self.update_medicine_button,
            self.batch_number_input,
            self.batch_quantity_input,
            self.expiry_input,
            self.cost_price_input,
            self.selling_price_input,
            self.new_batch_button,
            self.add_batch_button,
            self.update_batch_button,
        ]
        for widget in edit_widgets:
            widget.setEnabled(enabled)

    def _show_result(self, success: bool, message: str) -> None:
        if success:
            QMessageBox.information(
                self,
                translate_text("Inventory"),
                translate_text(message),
            )
        else:
            QMessageBox.warning(
                self,
                translate_text("Inventory"),
                translate_text(message),
            )
