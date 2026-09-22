"""Dashboard view for stock, sales, low-stock, and expiry summaries."""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QScrollArea,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.controllers.dashboard_controller import DashboardController
from app.version import APP_VERSION


class DashboardView(QWidget):
    """Professional dashboard backed by live database values."""

    def __init__(self) -> None:
        super().__init__()
        self.controller = DashboardController()
        self.summary_cards: dict[str, QLabel] = {}
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        page_layout = QVBoxLayout(self)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.setSpacing(0)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)

        content = QWidget()
        content.setObjectName("dashboardContent")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(30, 26, 30, 30)
        content_layout.setSpacing(22)

        header = self._build_header()
        cards = self._build_summary_cards()

        body_grid = QGridLayout()
        body_grid.setHorizontalSpacing(18)
        body_grid.setVerticalSpacing(18)

        self.recent_sales_table = self._build_recent_sales_table()
        sales_section = self._section_frame("Recent Sales", self.recent_sales_table)

        self.low_stock_list = QVBoxLayout()
        low_stock_section = self._section_frame("Low-Stock Alerts", self.low_stock_list)

        self.expired_list = QVBoxLayout()
        expired_section = self._section_frame("Expired Batches", self.expired_list)

        self.near_expiry_list = QVBoxLayout()
        near_expiry_section = self._section_frame("Near-Expiry Batches", self.near_expiry_list)

        body_grid.addWidget(sales_section, 0, 0, 2, 2)
        body_grid.addWidget(low_stock_section, 0, 2)
        body_grid.addWidget(expired_section, 1, 2)
        body_grid.addWidget(near_expiry_section, 2, 0, 1, 3)
        body_grid.setColumnStretch(0, 2)
        body_grid.setColumnStretch(1, 2)
        body_grid.setColumnStretch(2, 2)

        content_layout.addLayout(header)
        content_layout.addLayout(cards)
        content_layout.addLayout(body_grid)
        content_layout.addStretch(1)
        version_label = QLabel(f"Centre Medical Eliakim Pharmacy  •  Version {APP_VERSION}")
        version_label.setObjectName("versionFooter")
        version_label.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        )
        content_layout.addWidget(version_label)

        scroll_area.setWidget(content)
        page_layout.addWidget(scroll_area)

    def _build_header(self) -> QHBoxLayout:
        header = QHBoxLayout()
        header.setSpacing(14)

        title_block = QVBoxLayout()
        title_block.setSpacing(4)

        title = QLabel("Dashboard")
        title.setObjectName("dashboardTitle")

        subtitle = QLabel("Daily pharmacy activity, stock risk, and expiry overview")
        subtitle.setObjectName("dashboardSubtitle")

        title_block.addWidget(title)
        title_block.addWidget(subtitle)
        header.addLayout(title_block)
        header.addStretch(1)
        return header

    def _build_summary_cards(self) -> QGridLayout:
        cards = QGridLayout()
        cards.setHorizontalSpacing(14)
        cards.setVerticalSpacing(14)

        card_specs = [
            ("today_sales_revenue", "Today's Sales Revenue", "XAF 0"),
            ("transactions_today", "Transactions Today", "0"),
            ("low_stock_medicines", "Low-Stock Medicines", "0"),
            ("expired_medicines", "Expired Medicines", "0"),
            ("near_expiry_medicines", "Near-Expiry Medicines", "0"),
        ]

        for column, (key, label, value) in enumerate(card_specs):
            card = QFrame()
            card.setObjectName("summaryCard")
            card.setProperty("metric", key)
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(20, 18, 20, 18)
            card_layout.setSpacing(10)

            label_widget = QLabel(label)
            label_widget.setObjectName("summaryLabel")
            label_widget.setWordWrap(True)

            value_widget = QLabel(value)
            value_widget.setObjectName("summaryValue")
            value_widget.setWordWrap(True)

            card_layout.addWidget(label_widget)
            card_layout.addWidget(value_widget)
            self.summary_cards[key] = value_widget
            cards.addWidget(card, 0, column)

        return cards

    def _build_recent_sales_table(self) -> QTableWidget:
        table = QTableWidget(0, 5)
        table.setObjectName("dataTable")
        table.setHorizontalHeaderLabels(
            ["Receipt", "Patient", "Operator", "Total", "Date"]
        )
        table.verticalHeader().setVisible(False)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        table.setAlternatingRowColors(True)
        table.horizontalHeader().setStretchLastSection(True)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setMinimumHeight(300)
        return table

    def _section_frame(self, title: str, child: QWidget | QVBoxLayout) -> QFrame:
        frame = QFrame()
        frame.setObjectName("dashboardSection")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(18, 16, 18, 18)
        layout.setSpacing(12)

        title_label = QLabel(title)
        title_label.setObjectName("sectionTitle")
        layout.addWidget(title_label)

        if isinstance(child, QVBoxLayout):
            layout.addLayout(child)
        else:
            layout.addWidget(child)

        return frame

    def refresh(self) -> None:
        """Refresh all dashboard widgets from the database."""
        data = self.controller.get_dashboard_data()
        summary = data["summary"]

        self.summary_cards["today_sales_revenue"].setText(
            f"XAF {summary['today_sales_revenue']:,.0f}"
        )
        self.summary_cards["transactions_today"].setText(
            str(summary["transactions_today"])
        )
        self.summary_cards["low_stock_medicines"].setText(
            str(summary["low_stock_medicines"])
        )
        self.summary_cards["expired_medicines"].setText(
            str(summary["expired_medicines"])
        )
        self.summary_cards["near_expiry_medicines"].setText(
            str(summary["near_expiry_medicines"])
        )

        self._fill_recent_sales(data["recent_sales"])
        self._fill_alert_list(
            self.low_stock_list,
            data["low_stock"],
            lambda item: (
                f"{item['name']} - {item['total_quantity']} left "
                f"(threshold {item['low_stock_threshold']})"
            ),
            "No low-stock medicines.",
            "low",
        )
        self._fill_alert_list(
            self.expired_list,
            data["expired"],
            lambda item: (
                f"{item['name']} / Batch {item['batch_number']} - "
                f"expired {item['expiry_date']}"
            ),
            "No expired batches.",
            "expired",
        )
        self._fill_alert_list(
            self.near_expiry_list,
            data["near_expiry"],
            lambda item: (
                f"{item['name']} / Batch {item['batch_number']} - "
                f"expires {item['expiry_date']} ({item['quantity']} in stock)"
            ),
            "No batches expiring within 3 months.",
            "near",
        )

    def _fill_recent_sales(self, rows: list[dict[str, object]]) -> None:
        self.recent_sales_table.setRowCount(len(rows))
        if not rows:
            self.recent_sales_table.setRowCount(1)
            empty_item = QTableWidgetItem("No sales recorded yet")
            empty_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.recent_sales_table.setItem(0, 0, empty_item)
            self.recent_sales_table.setSpan(0, 0, 1, 5)
            return

        self.recent_sales_table.clearSpans()
        for row_index, row in enumerate(rows):
            values = [
                row["receipt_number"],
                row["patient_name"],
                row["operator_name"],
                f"XAF {row['grand_total']:,.0f}",
                row["sale_date"],
            ]
            for column_index, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                if column_index == 3:
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
                    )
                self.recent_sales_table.setItem(row_index, column_index, item)

    def _fill_alert_list(
        self,
        layout: QVBoxLayout,
        rows: list[dict[str, object]],
        formatter,
        empty_text: str,
        severity: str,
    ) -> None:
        while layout.count():
            child = layout.takeAt(0)
            widget = child.widget()
            if widget is not None:
                widget.deleteLater()

        if not rows:
            empty_label = QLabel(empty_text)
            empty_label.setObjectName("mutedText")
            layout.addWidget(empty_label)
            layout.addStretch(1)
            return

        for row in rows:
            alert = QLabel(formatter(row))
            alert.setObjectName("alertItem")
            alert.setProperty("severity", severity)
            alert.setWordWrap(True)
            layout.addWidget(alert)
        layout.addStretch(1)
