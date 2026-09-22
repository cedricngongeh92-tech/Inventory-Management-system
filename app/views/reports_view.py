"""Reports view for financial and stock reports."""

from __future__ import annotations

from PyQt6.QtCore import QDate, Qt
from PyQt6.QtGui import QTextDocument
from PyQt6.QtPrintSupport import QPrinter, QPrinterInfo
from PyQt6.QtWidgets import (
    QComboBox,
    QDateEdit,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.controllers.report_controller import REPORT_TYPES, ReportController
from app.utils.i18n import apply_language, translate_text
from app.utils.pdf_export import generate_report_html


class ReportsView(QWidget):
    """Report screen with in-app display, export, and printing."""

    def __init__(self) -> None:
        super().__init__()
        self.controller = ReportController()
        self.current_report: dict[str, object] | None = None
        self._build_ui()
        self._set_access_enabled(self.controller.can_access_reports())
        self.refresh()

    def _build_ui(self) -> None:
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(30, 26, 30, 30)
        root_layout.setSpacing(18)

        header = QVBoxLayout()
        header.setSpacing(4)
        title = QLabel("Reports")
        title.setObjectName("pageTitle")
        subtitle = QLabel("Sales, stock, expiry, best-selling, and profit estimate reports")
        subtitle.setObjectName("pageMessage")
        header.addWidget(title)
        header.addWidget(subtitle)

        controls = QFrame()
        controls.setObjectName("reportsPanel")
        controls_layout = QGridLayout(controls)
        controls_layout.setContentsMargins(18, 16, 18, 16)
        controls_layout.setHorizontalSpacing(12)
        controls_layout.setVerticalSpacing(10)

        self.report_type_input = QComboBox()
        for report_key, label in REPORT_TYPES.items():
            self.report_type_input.addItem(label, report_key)
        self.report_type_input.currentIndexChanged.connect(self.refresh)

        self.start_date_input = QDateEdit()
        self.start_date_input.setCalendarPopup(True)
        self.start_date_input.setDisplayFormat("yyyy-MM-dd")
        self.start_date_input.setDate(QDate.currentDate())

        self.end_date_input = QDateEdit()
        self.end_date_input.setCalendarPopup(True)
        self.end_date_input.setDisplayFormat("yyyy-MM-dd")
        self.end_date_input.setDate(QDate.currentDate())

        generate_button = QPushButton("Generate")
        generate_button.setObjectName("primaryButton")
        generate_button.clicked.connect(self.refresh)

        self.export_pdf_button = QPushButton("Export PDF")
        self.export_pdf_button.setObjectName("secondaryButton")
        self.export_pdf_button.clicked.connect(self._export_pdf)

        self.export_excel_button = QPushButton("Export Excel")
        self.export_excel_button.setObjectName("secondaryButton")
        self.export_excel_button.clicked.connect(self._export_excel)

        self.print_button = QPushButton("Print")
        self.print_button.setObjectName("secondaryButton")
        self.print_button.clicked.connect(self._print_report)

        controls_layout.addWidget(QLabel("Report"), 0, 0)
        controls_layout.addWidget(self.report_type_input, 0, 1, 1, 2)
        controls_layout.addWidget(QLabel("Start date"), 0, 3)
        controls_layout.addWidget(self.start_date_input, 0, 4)
        controls_layout.addWidget(QLabel("End date"), 0, 5)
        controls_layout.addWidget(self.end_date_input, 0, 6)
        controls_layout.addWidget(generate_button, 0, 7)
        controls_layout.addWidget(self.export_pdf_button, 1, 5)
        controls_layout.addWidget(self.export_excel_button, 1, 6)
        controls_layout.addWidget(self.print_button, 1, 7)

        summary_panel = QFrame()
        summary_panel.setObjectName("reportsPanel")
        summary_layout = QVBoxLayout(summary_panel)
        summary_layout.setContentsMargins(18, 16, 18, 16)
        summary_layout.setSpacing(8)
        self.report_title_label = QLabel("Report")
        self.report_title_label.setObjectName("sectionTitle")
        self.period_label = QLabel("")
        self.period_label.setObjectName("mutedText")
        self.summary_label = QLabel("")
        self.summary_label.setObjectName("pageMessage")
        self.summary_label.setWordWrap(True)
        summary_layout.addWidget(self.report_title_label)
        summary_layout.addWidget(self.period_label)
        summary_layout.addWidget(self.summary_label)

        table_panel = QFrame()
        table_panel.setObjectName("reportsPanel")
        table_layout = QVBoxLayout(table_panel)
        table_layout.setContentsMargins(18, 16, 18, 18)
        table_layout.setSpacing(12)

        self.no_data_label = QLabel("")
        self.no_data_label.setObjectName("mutedText")
        self.no_data_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.report_table = QTableWidget(0, 0)
        self.report_table.setObjectName("dataTable")
        self.report_table.verticalHeader().setVisible(False)
        self.report_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.report_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.report_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        table_layout.addWidget(self.no_data_label)
        table_layout.addWidget(self.report_table, 1)

        root_layout.addLayout(header)
        root_layout.addWidget(controls)
        root_layout.addWidget(summary_panel)
        root_layout.addWidget(table_panel, 1)

    def refresh(self) -> None:
        """Generate and display the selected report."""
        if not self.controller.can_access_reports():
            self.current_report = None
            self.no_data_label.setText("Your role is not allowed to access reports.")
            return

        try:
            self.current_report = self.controller.generate_report(
                str(self.report_type_input.currentData()),
                self.start_date_input.date().toPyDate(),
                self.end_date_input.date().toPyDate(),
            )
        except Exception as error:
            QMessageBox.warning(self, translate_text("Reports"), translate_text(str(error)))
            return

        self._display_report(self.current_report)
        apply_language(self)

    def _display_report(self, report: dict[str, object]) -> None:
        title_source = str(report["title"])
        period_source = f"Period: {report.get('period', '')}"
        summary_source = "   ".join(
            f"{key}: {self._format_value(value)}"
            for key, value in dict(report.get("summary", {})).items()
        )
        self.report_title_label.setProperty("i18nSourceText", title_source)
        self.report_title_label.setText(translate_text(title_source))
        self.period_label.setProperty("i18nSourceText", period_source)
        self.period_label.setText(translate_text(period_source))
        self.summary_label.setProperty("i18nSourceText", summary_source)
        self.summary_label.setText(translate_text(summary_source))

        columns = [translate_text(str(column)) for column in report.get("columns", [])]
        rows = list(report.get("rows", []))
        self.report_table.setColumnCount(len(columns))
        self.report_table.setHorizontalHeaderLabels(columns)
        self.report_table.setRowCount(len(rows))

        self.no_data_label.setText("" if rows else "No data exists for this report.")

        for row_index, row in enumerate(rows):
            for column_index, value in enumerate(row):
                item = QTableWidgetItem(self._format_value(value))
                if isinstance(value, (int, float)):
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
                    )
                self.report_table.setItem(row_index, column_index, item)

    def _export_pdf(self) -> None:
        if self.current_report is None:
            QMessageBox.warning(self, translate_text("Reports"), translate_text("Generate a report before exporting."))
            return
        try:
            path = self.controller.export_pdf(self.current_report)
        except Exception as error:
            QMessageBox.warning(self, translate_text("Reports"), translate_text(f"PDF export failed: {error}"))
            return
        QMessageBox.information(self, translate_text("Reports"), translate_text(f"PDF exported to:\n{path}"))

    def _export_excel(self) -> None:
        if self.current_report is None:
            QMessageBox.warning(self, translate_text("Reports"), translate_text("Generate a report before exporting."))
            return
        try:
            path = self.controller.export_excel(self.current_report)
        except Exception as error:
            QMessageBox.warning(self, translate_text("Reports"), translate_text(f"Excel export failed: {error}"))
            return
        QMessageBox.information(self, translate_text("Reports"), translate_text(f"Excel exported to:\n{path}"))

    def _print_report(self) -> None:
        if self.current_report is None:
            QMessageBox.warning(self, translate_text("Reports"), translate_text("Generate a report before printing."))
            return

        default_printer = QPrinterInfo.defaultPrinter()
        if default_printer.isNull():
            QMessageBox.warning(self, translate_text("Reports"), translate_text("No default printer is available."))
            return

        try:
            document = QTextDocument()
            document.setHtml(generate_report_html(self.current_report))
            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            printer.setPrinterName(default_printer.printerName())
            document.print(printer)
            if printer.printerState() == QPrinter.PrinterState.Error:
                raise RuntimeError("The printer reported an error.")
        except Exception as error:
            QMessageBox.warning(self, translate_text("Reports"), translate_text(f"Report could not be printed: {error}"))
            return

        QMessageBox.information(self, translate_text("Reports"), translate_text("Report sent to the default printer."))

    def _set_access_enabled(self, enabled: bool) -> None:
        widgets = [
            self.report_type_input,
            self.start_date_input,
            self.end_date_input,
            self.export_pdf_button,
            self.export_excel_button,
            self.print_button,
        ]
        for widget in widgets:
            widget.setEnabled(enabled)

    @staticmethod
    def _format_value(value: object) -> str:
        if isinstance(value, float):
            return f"{value:,.2f}"
        return str(value)
