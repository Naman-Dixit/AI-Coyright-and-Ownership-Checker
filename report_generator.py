"""Create a PDF summary for a copyright-awareness assessment."""
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether
)
from reportlab.lib.units import mm
from xml.sax.saxutils import escape

def create_pdf(result: dict) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=18*mm, leftMargin=18*mm,
        topMargin=16*mm, bottomMargin=16*mm
    )
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="ReportTitle", parent=styles["Title"],
        alignment=TA_CENTER, textColor=colors.HexColor("#17365D"),
        spaceAfter=8
    ))
    styles.add(ParagraphStyle(
        name="SmallNote", parent=styles["BodyText"],
        fontSize=8, leading=11, textColor=colors.HexColor("#555555")
    ))
    story = [
        Paragraph("AI Copyright &amp; Ownership Checker", styles["ReportTitle"]),
        Paragraph("Copyright Awareness Assessment Report", styles["Heading2"]),
        Spacer(1, 8),
    ]

    rows = [
        ["Content title", escape(str(result.get("title", "")))],
        ["Creator / submitter", escape(str(result.get("creator", "")))],
        ["Content type", escape(str(result.get("content_type", "")))],
        ["Jurisdiction selected", escape(str(result.get("jurisdiction", "")))],
        ["Assessment date", escape(str(result.get("created_at", "")))],
        ["Attention level", escape(str(result.get("attention", "")))],
    ]
    table = Table(rows, colWidths=[42*mm, 125*mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (0,-1), colors.HexColor("#EAF0F7")),
        ("TEXTCOLOR", (0,0), (-1,-1), colors.HexColor("#202B38")),
        ("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#D5DDE7")),
        ("FONTNAME", (0,0), (0,-1), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,-1), 9),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("PADDING", (0,0), (-1,-1), 7),
    ]))
    story += [table, Spacer(1, 12), Paragraph("Assessment findings", styles["Heading2"])]

    for item in result.get("findings", []):
        block = [
            Paragraph(
                f"<b>{escape(str(item.get('area','')))} — "
                f"{escape(str(item.get('level','')))}</b>",
                styles["BodyText"]
            ),
            Paragraph(escape(str(item.get("detail", ""))), styles["BodyText"]),
            Spacer(1, 6)
        ]
        story.append(KeepTogether(block))

    story += [Paragraph("Suggested next steps", styles["Heading2"])]
    recs = result.get("recommendations", [])
    if recs:
        for rec in recs:
            story.append(Paragraph("• " + escape(str(rec)), styles["BodyText"]))
            story.append(Spacer(1, 4))
    else:
        story.append(Paragraph("No additional steps were generated from the answers.", styles["BodyText"]))

    story += [
        Spacer(1, 8),
        Paragraph("Jurisdiction note", styles["Heading2"]),
        Paragraph(escape(str(result.get("ownership_note", ""))), styles["BodyText"]),
        Spacer(1, 12),
        Paragraph("Important limitation", styles["Heading2"]),
        Paragraph(escape(str(result.get("disclaimer", ""))), styles["SmallNote"]),
        Spacer(1, 6),
        Paragraph(
            "This report reflects user-provided information at the time of assessment. "
            "It is not a legal opinion or a finding of infringement.",
            styles["SmallNote"]
        )
    ]
    doc.build(story)
    return buffer.getvalue()
