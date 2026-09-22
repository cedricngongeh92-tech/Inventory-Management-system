"""PDF export helpers for reports and receipts."""

from __future__ import annotations

from pathlib import Path

from app.models.database import BASE_DIR
from app.utils.branding import FACILITY_NAME, LOGO_PATH, logo_uri
from app.utils.i18n import translate_text
from app.utils.receipt_generator import format_currency, generate_receipt_html


RECEIPTS_DIR = BASE_DIR / "receipts"
REPORTS_DIR = BASE_DIR / "reports"


def default_receipt_pdf_path(receipt_number: str) -> Path:
    """Return the default PDF output path for a receipt."""
    RECEIPTS_DIR.mkdir(exist_ok=True)
    safe_name = receipt_number.replace("/", "_").replace("\\", "_")
    return RECEIPTS_DIR / f"{safe_name}.pdf"


def default_report_pdf_path(report_title: str) -> Path:
    """Return the default PDF output path for a report."""
    REPORTS_DIR.mkdir(exist_ok=True)
    safe_name = _safe_filename(report_title)
    return REPORTS_DIR / f"{safe_name}.pdf"


def save_report_pdf(report_data: dict[str, object], output_path: Path | None = None) -> Path:
    """Save a generic report as PDF."""
    path = output_path or default_report_pdf_path(str(report_data["title"]))
    path.parent.mkdir(parents=True, exist_ok=True)

    try:
        return _save_report_pdf_with_reportlab(report_data, path)
    except ModuleNotFoundError:
        return _save_report_pdf_with_pyqt(report_data, path)


def save_receipt_pdf(receipt_data: dict[str, object], output_path: Path | None = None) -> Path:
    """Save receipt data as a hospital-pharmacy styled PDF."""
    path = output_path or default_receipt_pdf_path(str(receipt_data["receipt_number"]))
    path.parent.mkdir(parents=True, exist_ok=True)

    try:
        return _save_receipt_pdf_with_reportlab(receipt_data, path)
    except ModuleNotFoundError:
        return _save_receipt_pdf_with_pyqt(receipt_data, path)


def _save_receipt_pdf_with_reportlab(
    receipt_data: dict[str, object],
    path: Path,
) -> Path:
    """Save a receipt PDF with ReportLab when it is installed."""
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A5
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.utils import ImageReader
    from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    styles = getSampleStyleSheet()
    document = SimpleDocTemplate(
        str(path),
        pagesize=A5,
        rightMargin=28,
        leftMargin=28,
        topMargin=28,
        bottomMargin=28,
    )

    story = []
    if LOGO_PATH.is_file():
        width, height = ImageReader(str(LOGO_PATH)).getSize()
        logo_width = min(130, float(width))
        story.extend([Image(str(LOGO_PATH), width=logo_width, height=logo_width * height / width), Spacer(1, 5)])
    story.extend([
        Paragraph(
            f"<b>{receipt_data.get('hospital_name', 'Centre Medical Eliakim')}</b>",
            styles["Title"],
        ),
        Paragraph(translate_text("Pharmacy Receipt"), styles["Heading2"]),
        Spacer(1, 10),
    ])

    meta_table = Table(
        [
            [translate_text("Receipt number"), receipt_data["receipt_number"]],
            [translate_text("Date and time"), receipt_data["sale_date"]],
            [translate_text("Cashier/operator"), receipt_data["operator_name"]],
            [translate_text("Patient"), receipt_data["patient_name"]],
        ],
        colWidths=[105, 250],
    )
    meta_table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("LINEBELOW", (0, -1), (-1, -1), 0.5, colors.lightgrey),
            ]
        )
    )
    story.extend([meta_table, Spacer(1, 12)])

    item_rows = [[
        translate_text("Medicine"),
        translate_text("Qty"),
        translate_text("Unit Price"),
        translate_text("Line Total"),
    ]]
    for item in receipt_data["items"]:
        item_rows.append(
            [
                item["medicine_name"],
                str(item["quantity"]),
                format_currency(float(item["unit_price"])),
                format_currency(float(item["line_total"])),
            ]
        )

    item_table = Table(item_rows, colWidths=[155, 45, 75, 80])
    item_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eef5f8")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.lightgrey),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.extend([item_table, Spacer(1, 12)])
    story.append(
        Paragraph(
            f"<b>{translate_text('Grand Total:')} {format_currency(float(receipt_data['grand_total']))}</b>",
            styles["Heading3"],
        )
    )
    story.extend(
        [
            Spacer(1, 14),
            Paragraph(
                str(
                    receipt_data.get(
                        "receipt_footer",
                        "Thank you for choosing Centre Medical Eliakim",
                    )
                ),
                styles["Normal"],
            ),
        ]
    )

    document.build(story)
    return path


def _save_receipt_pdf_with_pyqt(receipt_data: dict[str, object], path: Path) -> Path:
    """Fallback PDF export using PyQt's PDF printer."""
    from PyQt6.QtPrintSupport import QPrinter
    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtGui import QTextDocument

    if QApplication.instance() is None:
        raise RuntimeError(
            "ReportLab is not installed and PyQt PDF export requires the app to be running."
        )

    document = QTextDocument()
    document.setHtml(generate_receipt_html(receipt_data))

    printer = QPrinter(QPrinter.PrinterMode.HighResolution)
    printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
    printer.setOutputFileName(str(path))
    document.print(printer)
    return path


def _save_report_pdf_with_reportlab(report_data: dict[str, object], path: Path) -> Path:
    """Save a report PDF with ReportLab when available."""
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import landscape, letter
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.utils import ImageReader
    from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    styles = getSampleStyleSheet()
    document = SimpleDocTemplate(
        str(path),
        pagesize=landscape(letter),
        rightMargin=28,
        leftMargin=28,
        topMargin=28,
        bottomMargin=28,
    )

    story = []
    if LOGO_PATH.is_file():
        width, height = ImageReader(str(LOGO_PATH)).getSize()
        logo_width = min(150, float(width))
        story.extend([Image(str(LOGO_PATH), width=logo_width, height=logo_width * height / width), Spacer(1, 5)])
    story.extend([
        Paragraph(f"<b>{FACILITY_NAME}</b>", styles["Title"]),
        Paragraph(translate_text(str(report_data["title"])), styles["Heading2"]),
        Paragraph(f"{translate_text('Period:')} {report_data.get('period', '')}", styles["Normal"]),
        Spacer(1, 10),
    ])

    summary_rows = [[translate_text("Metric"), translate_text("Value")]]
    for key, value in dict(report_data.get("summary", {})).items():
        summary_rows.append([translate_text(str(key)), _format_report_value(value)])
    summary_table = Table(summary_rows)
    summary_table.setStyle(_basic_table_style())
    story.extend([summary_table, Spacer(1, 12)])

    columns = [translate_text(str(column)) for column in report_data.get("columns", [])]
    table_rows = [columns]
    for row in report_data.get("rows", []):
        table_rows.append([_format_report_value(value) for value in row])
    if len(table_rows) == 1:
        table_rows.append(["No data"] + [""] * max(0, len(columns) - 1))

    data_table = Table(table_rows, repeatRows=1)
    data_table.setStyle(_basic_table_style())
    story.append(data_table)
    document.build(story)
    return path


def _save_report_pdf_with_pyqt(report_data: dict[str, object], path: Path) -> Path:
    """Fallback report PDF export using PyQt's PDF printer."""
    from PyQt6.QtGui import QTextDocument
    from PyQt6.QtPrintSupport import QPrinter
    from PyQt6.QtWidgets import QApplication

    if QApplication.instance() is None:
        raise RuntimeError(
            "ReportLab is not installed and PyQt PDF export requires the app to be running."
        )

    document = QTextDocument()
    document.setHtml(generate_report_html(report_data))
    printer = QPrinter(QPrinter.PrinterMode.HighResolution)
    printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
    printer.setOutputFileName(str(path))
    document.print(printer)
    return path


def generate_report_html(report_data: dict[str, object]) -> str:
    """Return printable HTML for a generic report."""
    columns = [translate_text(str(column)) for column in report_data.get("columns", [])]
    rows = report_data.get("rows", [])
    header_html = "".join(f"<th>{column}</th>" for column in columns)
    if rows:
        row_html = "\n".join(
            "<tr>"
            + "".join(f"<td>{_format_report_value(value)}</td>" for value in row)
            + "</tr>"
            for row in rows
        )
    else:
        row_html = f"<tr><td colspan='{max(1, len(columns))}'>No data available</td></tr>"

    summary_html = "".join(
        f"<div><strong>{translate_text(str(key))}:</strong> {_format_report_value(value)}</div>"
        for key, value in dict(report_data.get("summary", {})).items()
    )
    logo = logo_uri()
    logo_html = (
        f'<img class="logo" src="{logo}" alt="{FACILITY_NAME}">'
        if logo
        else f'<div class="logo-fallback">{FACILITY_NAME}</div>'
    )
    return f"""
    <html>
    <head>
        <style>
            body {{ font-family: Segoe UI, Arial, sans-serif; color: #111827; }}
            h1, h2 {{ color: #08629b; }}
            .logo {{ max-height: 100px; max-width: 210px; width: auto; height: auto; object-fit: contain; }}
            .logo-fallback {{ color: #4aac24; font-size: 24px; font-weight: 800; }}
            .summary {{ margin: 12px 0; }}
            table {{ border-collapse: collapse; width: 100%; }}
            th {{ background: #eef5f8; text-align: left; }}
            th, td {{ border: 1px solid #d1d5db; padding: 6px; }}
        </style>
    </head>
    <body>
        {logo_html}
        <h1>{FACILITY_NAME}</h1>
        <h2>{translate_text(str(report_data["title"]))}</h2>
        <p><strong>{translate_text("Period:")}</strong> {report_data.get("period", "")}</p>
        <div class="summary">{summary_html}</div>
        <table><thead><tr>{header_html}</tr></thead><tbody>{row_html}</tbody></table>
    </body>
    </html>
    """


def _basic_table_style():
    """Return a shared ReportLab table style."""
    from reportlab.lib import colors
    from reportlab.platypus import TableStyle

    return TableStyle(
        [
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eef5f8")),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.25, colors.lightgrey),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
        ]
    )


def _format_report_value(value: object) -> str:
    if isinstance(value, float):
        return f"{value:,.2f}"
    return str(value)


def _safe_filename(value: str) -> str:
    cleaned = "".join(character if character.isalnum() else "_" for character in value)
    return "_".join(part for part in cleaned.split("_") if part)
