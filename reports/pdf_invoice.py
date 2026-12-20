from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.pdfgen import canvas


def _shape_arabic(text: str) -> str:
    """Shape Arabic text if arabic_reshaper and python-bidi are installed."""
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
        return get_display(arabic_reshaper.reshape(str(text)))
    except Exception:
        return str(text)


def generate_invoice_pdf(invoice: dict, provider_info: dict, output_path: str | Path, currency: str = "EGP") -> Path:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    c = canvas.Canvas(str(output_path), pagesize=A4)
    width, height = A4

    # Header bar
    c.setFillColor(colors.HexColor("#0F172A"))
    c.rect(0, height - 90, width, 90, fill=1, stroke=0)

    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 18)
    c.drawString(40, height - 48, provider_info.get("business_name") or "My Business Manager")
    c.setFont("Helvetica", 11)
    c.drawString(40, height - 68, f"Invoice: {invoice.get('invoice_number', '')}  |  Date: {invoice.get('issue_date', '')}")

    # Provider & Client info
    y = height - 130
    c.setFillColor(colors.black)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(40, y, "Provider:")
    c.drawString(320, y, "Bill To:")

    c.setFont("Helvetica", 10)
    y -= 18
    c.drawString(40, y, provider_info.get("provider_name") or "-")
    c.drawString(320, y, _shape_arabic(invoice.get("client_name_snapshot", "")))
    y -= 15
    c.drawString(40, y, provider_info.get("provider_phone") or "")
    c.drawString(320, y, f"Status: {_shape_arabic(invoice.get('payment_status', ''))}")
    y -= 15
    c.drawString(40, y, provider_info.get("provider_email") or "")

    # Items Table Header
    y -= 40
    c.setFillColor(colors.HexColor("#E2E8F0"))
    c.rect(40, y - 6, width - 80, 24, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#0F172A"))
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, "Description")
    c.drawRightString(width - 50, y, f"Amount ({currency})")

    # Items Rows
    y -= 28
    c.setFont("Helvetica", 10)
    for item in invoice.get("items", []):
        c.drawString(50, y, _shape_arabic(item.get("description", "")))
        c.drawRightString(width - 50, y, f"{float(item.get('amount', 0)):,.2f}")
        c.setStrokeColor(colors.HexColor("#CBD5E1"))
        c.line(40, y - 8, width - 40, y - 8)
        y -= 24

    # Total
    y -= 12
    c.setFont("Helvetica-Bold", 13)
    c.drawString(50, y, "Total:")
    c.drawRightString(width - 50, y, f"{float(invoice.get('total_amount', 0)):,.2f} {currency}")

    # Footer
    footer = provider_info.get("invoice_footer") or "Thank you for your business"
    c.setFont("Helvetica-Oblique", 10)
    c.setFillColor(colors.HexColor("#64748B"))
    c.drawCentredString(width / 2, 50, _shape_arabic(footer))

    c.showPage()
    c.save()
    return output_path
