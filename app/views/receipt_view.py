"""Receipt preview, PDF save, and printing view."""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtPrintSupport import QPrinter, QPrinterInfo
from PyQt6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTextBrowser,
    QVBoxLayout,
)

from app.utils.pdf_export import save_receipt_pdf
from app.utils.i18n import apply_language, translate_text
from app.utils.receipt_generator import generate_receipt_html


class ReceiptView(QDialog):
    """Dialog for previewing, saving, and printing a receipt."""

    def __init__(self, receipt_data: dict[str, object], parent=None) -> None:
        super().__init__(parent)
        self.receipt_data = receipt_data
        self.setWindowTitle(f"Receipt {receipt_data['receipt_number']}")
        self.setMinimumSize(560, 720)
        self._build_ui()
        apply_language(self)

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        title = QLabel("Receipt Preview")
        title.setObjectName("receiptTitle")

        self.preview = QTextBrowser()
        self.preview.setObjectName("receiptPreview")
        self.preview.setOpenExternalLinks(False)
        self.preview.setHtml(generate_receipt_html(self.receipt_data))

        buttons = QHBoxLayout()
        buttons.addStretch(1)

        self.save_button = QPushButton("Save PDF")
        self.save_button.setObjectName("primaryButton")
        self.save_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.save_button.clicked.connect(self._save_pdf)

        self.print_button = QPushButton("Print")
        self.print_button.setObjectName("secondaryButton")
        self.print_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.print_button.clicked.connect(self._print_receipt)

        self.close_button = QPushButton("Close")
        self.close_button.setObjectName("secondaryButton")
        self.close_button.clicked.connect(self.accept)

        buttons.addWidget(self.save_button)
        buttons.addWidget(self.print_button)
        buttons.addWidget(self.close_button)

        layout.addWidget(title)
        layout.addWidget(self.preview, 1)
        layout.addLayout(buttons)

    def _save_pdf(self) -> None:
        try:
            path = save_receipt_pdf(self.receipt_data)
        except Exception as error:
            QMessageBox.warning(
                self,
                translate_text("Save receipt"),
                translate_text(f"Receipt PDF could not be saved: {error}"),
            )
            return

        QMessageBox.information(
            self,
            translate_text("Save receipt"),
            translate_text(f"Receipt saved to:\n{path}"),
        )

    def _print_receipt(self) -> None:
        default_printer = QPrinterInfo.defaultPrinter()
        if default_printer.isNull():
            QMessageBox.warning(
                self,
                "Print receipt",
                "No default printer is available. The sale has already been saved.",
            )
            return

        try:
            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            printer.setPrinterName(default_printer.printerName())
            self.preview.document().print(printer)

            if printer.printerState() == QPrinter.PrinterState.Error:
                raise RuntimeError("The printer reported an error.")
        except Exception as error:
            QMessageBox.warning(
                self,
                "Print receipt",
                f"Receipt could not be printed: {error}\nThe sale has already been saved.",
            )
            return

        QMessageBox.information(self, "Print receipt", "Receipt sent to the default printer.")
