"""Excel export helpers for reports."""

from __future__ import annotations

import csv
from pathlib import Path

from app.models.database import BASE_DIR

REPORTS_DIR = BASE_DIR / "reports"


def save_report_excel(report_data: dict[str, object], output_path: Path | None = None) -> Path:
    """Save a generic report as an Excel workbook."""
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill
        from openpyxl.utils import get_column_letter
    except ModuleNotFoundError:
        return save_report_csv(report_data)

    path = output_path or default_report_excel_path(str(report_data["title"]))
    path.parent.mkdir(parents=True, exist_ok=True)

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Report"

    sheet["A1"] = "Centre Medical Eliakim"
    sheet["A1"].font = Font(bold=True, size=16)
    sheet["A2"] = str(report_data["title"])
    sheet["A2"].font = Font(bold=True, size=14)
    sheet["A3"] = f"Period: {report_data.get('period', '')}"

    row_index = 5
    sheet.cell(row=row_index, column=1, value="Metric").font = Font(bold=True)
    sheet.cell(row=row_index, column=2, value="Value").font = Font(bold=True)
    row_index += 1
    for key, value in dict(report_data.get("summary", {})).items():
        sheet.cell(row=row_index, column=1, value=key)
        sheet.cell(row=row_index, column=2, value=value)
        row_index += 1

    row_index += 1
    header_fill = PatternFill("solid", fgColor="EEF5F8")
    columns = [str(column) for column in report_data.get("columns", [])]
    for column_index, column_name in enumerate(columns, start=1):
        cell = sheet.cell(row=row_index, column=column_index, value=column_name)
        cell.font = Font(bold=True)
        cell.fill = header_fill

    for data_row in report_data.get("rows", []):
        row_index += 1
        for column_index, value in enumerate(data_row, start=1):
            sheet.cell(row=row_index, column=column_index, value=value)

    if not report_data.get("rows"):
        row_index += 1
        sheet.cell(row=row_index, column=1, value="No data available")

    for column_cells in sheet.columns:
        max_length = 0
        column_letter = get_column_letter(column_cells[0].column)
        for cell in column_cells:
            max_length = max(max_length, len(str(cell.value or "")))
        sheet.column_dimensions[column_letter].width = min(max_length + 3, 45)

    workbook.save(path)
    return path


def default_report_excel_path(report_title: str) -> Path:
    """Return the default Excel output path for a report."""
    REPORTS_DIR.mkdir(exist_ok=True)
    safe_name = "".join(character if character.isalnum() else "_" for character in report_title)
    safe_name = "_".join(part for part in safe_name.split("_") if part)
    return REPORTS_DIR / f"{safe_name}.xlsx"


def save_report_csv(report_data: dict[str, object]) -> Path:
    """Fallback export that Excel can open when openpyxl is unavailable."""
    path = default_report_csv_path(str(report_data["title"]))
    path.parent.mkdir(exist_ok=True)

    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["Centre Medical Eliakim"])
        writer.writerow([report_data["title"]])
        writer.writerow([f"Period: {report_data.get('period', '')}"])
        writer.writerow([])
        writer.writerow(["Metric", "Value"])
        for key, value in dict(report_data.get("summary", {})).items():
            writer.writerow([key, value])
        writer.writerow([])
        writer.writerow(report_data.get("columns", []))
        for row in report_data.get("rows", []):
            writer.writerow(row)
        if not report_data.get("rows"):
            writer.writerow(["No data available"])

    return path


def default_report_csv_path(report_title: str) -> Path:
    """Return the default CSV output path for Excel fallback export."""
    REPORTS_DIR.mkdir(exist_ok=True)
    safe_name = "".join(character if character.isalnum() else "_" for character in report_title)
    safe_name = "_".join(part for part in safe_name.split("_") if part)
    return REPORTS_DIR / f"{safe_name}.csv"
