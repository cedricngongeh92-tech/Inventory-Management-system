"""Receipt generation helpers for printable pharmacy sales receipts."""

from __future__ import annotations

from html import escape

from app.utils.branding import FACILITY_NAME, logo_uri
from app.utils.i18n import translate_text


def format_currency(amount: float) -> str:
    """Format receipt currency consistently."""
    return f"XAF {amount:,.2f}"


def generate_receipt_html(receipt_data: dict[str, object]) -> str:
    """Return a clean printable HTML receipt preview."""
    items = receipt_data.get("items", [])
    hospital_name = escape(str(receipt_data.get("hospital_name", "Centre Medical Eliakim")))
    footer_message = escape(
        str(
            receipt_data.get(
                "receipt_footer",
                "Thank you for choosing Centre Medical Eliakim",
            )
        )
    )
    logo = logo_uri()
    logo_html = (
        f'<img class="logo" src="{escape(logo)}" alt="{FACILITY_NAME}">'
        if logo
        else f'<div class="logo-fallback">{FACILITY_NAME}</div>'
    )
    rows = []
    for item in items:
        rows.append(
            """
            <tr>
                <td>{medicine_name}</td>
                <td class="right">{quantity}</td>
                <td class="right">{unit_price}</td>
                <td class="right">{line_total}</td>
            </tr>
            """.format(
                medicine_name=escape(str(item["medicine_name"])),
                quantity=escape(str(item["quantity"])),
                unit_price=format_currency(float(item["unit_price"])),
                line_total=format_currency(float(item["line_total"])),
            )
        )

    return """
    <!doctype html>
    <html>
    <head>
        <meta charset="utf-8">
        <style>
            body {{
                color: #111827;
                font-family: "Segoe UI", Arial, sans-serif;
                font-size: 12px;
                margin: 0;
            }}
            .receipt {{
                width: 360px;
                margin: 0 auto;
                padding: 18px;
            }}
            .center {{
                text-align: center;
            }}
            .facility {{
                font-size: 18px;
                font-weight: 800;
            }}
            .logo {{
                display: block;
                height: auto;
                margin: 0 auto 6px;
                max-height: 92px;
                max-width: 190px;
                object-fit: contain;
            }}
            .logo-fallback {{
                color: #4aac24;
                font-size: 17px;
                font-weight: 800;
                margin-bottom: 5px;
                text-align: center;
            }}
            .title {{
                font-size: 14px;
                font-weight: 700;
                margin-top: 4px;
                text-transform: uppercase;
            }}
            .meta {{
                border-top: 1px solid #d1d5db;
                border-bottom: 1px solid #d1d5db;
                margin: 14px 0;
                padding: 10px 0;
            }}
            .meta-row {{
                display: flex;
                justify-content: space-between;
                margin: 3px 0;
            }}
            table {{
                border-collapse: collapse;
                width: 100%;
            }}
            th {{
                border-bottom: 1px solid #9ca3af;
                font-size: 11px;
                padding: 6px 2px;
                text-align: left;
            }}
            td {{
                border-bottom: 1px solid #e5e7eb;
                padding: 6px 2px;
                vertical-align: top;
            }}
            .right {{
                text-align: right;
            }}
            .total {{
                font-size: 15px;
                font-weight: 800;
                margin-top: 12px;
                text-align: right;
            }}
            .footer {{
                border-top: 1px solid #d1d5db;
                margin-top: 16px;
                padding-top: 10px;
                text-align: center;
            }}
        </style>
    </head>
    <body>
        <div class="receipt">
            {logo_html}
            <div class="center facility">{hospital_name}</div>
            <div class="center title">{receipt_title}</div>

            <div class="meta">
                <div class="meta-row"><strong>{receipt_label}</strong><span>{receipt_number}</span></div>
                <div class="meta-row"><strong>{date_label}</strong><span>{sale_date}</span></div>
                <div class="meta-row"><strong>{cashier_label}</strong><span>{operator_name}</span></div>
                <div class="meta-row"><strong>{patient_label}</strong><span>{patient_name}</span></div>
            </div>

            <table>
                <thead>
                    <tr>
                        <th>{medicine_label}</th>
                        <th class="right">{quantity_label}</th>
                        <th class="right">{unit_label}</th>
                        <th class="right">{total_label}</th>
                    </tr>
                </thead>
                <tbody>
                    {rows}
                </tbody>
            </table>

            <div class="total">{grand_total_label} {grand_total}</div>
            <div class="footer">{footer_message}</div>
        </div>
    </body>
    </html>
    """.format(
        hospital_name=hospital_name,
        logo_html=logo_html,
        receipt_title=translate_text("Pharmacy Receipt"),
        receipt_label=translate_text("Receipt"),
        date_label=translate_text("Date"),
        cashier_label=translate_text("Cashier"),
        patient_label=translate_text("Patient"),
        medicine_label=translate_text("Medicine"),
        quantity_label=translate_text("Qty"),
        unit_label=translate_text("Unit"),
        total_label=translate_text("Total"),
        grand_total_label=translate_text("Grand Total:"),
        receipt_number=escape(str(receipt_data["receipt_number"])),
        sale_date=escape(str(receipt_data["sale_date"])),
        operator_name=escape(str(receipt_data["operator_name"])),
        patient_name=escape(str(receipt_data["patient_name"])),
        rows="\n".join(rows),
        grand_total=format_currency(float(receipt_data["grand_total"])),
        footer_message=footer_message,
    )
