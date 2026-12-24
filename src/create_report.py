
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
)
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "reports" / "findings.md"
OUTPUT = ROOT / "reports" / "Zippto_Night_Owl_Report.pdf"

styles = getSampleStyleSheet()

styles.add(ParagraphStyle(
    name="ReportTitle",
    parent=styles["Title"],
    fontSize=23,
    leading=29,
    alignment=TA_CENTER,
    textColor=colors.HexColor("#172554"),
    spaceAfter=12,
))

styles.add(ParagraphStyle(
    name="Section",
    parent=styles["Heading2"],
    fontSize=13,
    leading=17,
    textColor=colors.HexColor("#1D4ED8"),
    spaceBefore=12,
    spaceAfter=7,
))

styles.add(ParagraphStyle(
    name="BodyCustom",
    parent=styles["BodyText"],
    fontSize=9,
    leading=13,
    spaceAfter=6,
))

def clean_text(value):
    return escape(value.strip()).replace("**", "")


def add_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawString(
        18 * mm, 12 * mm,
        "Zippto Night Owl | Business Analysis"
    )
    canvas.drawRightString(
        A4[0] - 18 * mm, 12 * mm,
        f"Page {doc.page}"
    )
    canvas.restoreState()


def make_table(rows):
    table = Table(rows, repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DBEAFE")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#172554")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    return table


if not SOURCE.exists():
    raise FileNotFoundError(f"Missing source file: {SOURCE}")

content = SOURCE.read_text(encoding="utf-8").splitlines()

story = []

# Cover page
story.append(Spacer(1, 25 * mm))
story.append(Paragraph("ZIPPTO NIGHT OWL", styles["ReportTitle"]))
story.append(Paragraph(
    "Business Analysis & Night Delivery Performance",
    styles["Heading2"]
))
story.append(Spacer(1, 8 * mm))
story.append(Paragraph(
    "Analysis Period: 28 September – 22 November 2026",
    styles["BodyCustom"]
))
story.append(Paragraph(
    "Prepared for Business and Leadership Review",
    styles["BodyCustom"]
))
story.append(PageBreak())

table_rows = []

for line in content:
    line = line.strip()

    if not line:
        continue

    if line.startswith("# "):
        continue

    # Flush any pending table BEFORE adding a heading
    if line.startswith("## ") or line.startswith("### "):
        if table_rows:
            story.append(make_table(table_rows))
            story.append(Spacer(1, 5))
            table_rows = []

        if line.startswith("## "):
            story.append(Paragraph(
                clean_text(line[3:]),
                styles["Section"]
            ))
        else:
            story.append(Paragraph(
                clean_text(line[4:]),
                styles["Heading3"]
            ))
        continue

    # Markdown table
    if line.startswith("|"):
        cells = [
            cell.strip()
            for cell in line.strip("|").split("|")
        ]

        # Skip Markdown separator rows
        if all(set(cell) <= {"-", ":"} for cell in cells):
            continue

        table_rows.append([
            Paragraph(clean_text(cell), styles["BodyCustom"])
            for cell in cells
        ])
        continue

    # Flush table before normal text
    if table_rows:
        story.append(make_table(table_rows))
        story.append(Spacer(1, 5))
        table_rows = []

    # Bullet points
    if line.startswith("- ") or line.startswith("* "):
        story.append(Paragraph(
            "• " + clean_text(line[2:]),
            styles["BodyCustom"]
        ))

    # Numbered points
    elif line[:1].isdigit() and ". " in line[:5]:
        story.append(Paragraph(
            clean_text(line),
            styles["BodyCustom"]
        ))

    # Normal paragraphs
    else:
        story.append(Paragraph(
            clean_text(line),
            styles["BodyCustom"]
        ))

# Flush the final table, if any
if table_rows:
    story.append(make_table(table_rows))

doc = SimpleDocTemplate(
    str(OUTPUT),
    pagesize=A4,
    rightMargin=18 * mm,
    leftMargin=18 * mm,
    topMargin=18 * mm,
    bottomMargin=20 * mm,
    title="Zippto Night Owl Business Analysis",
    author="Zippto Night Owl Project",
)

doc.build(
    story,
    onFirstPage=add_footer,
    onLaterPages=add_footer
)

print("PDF report created successfully!")
print(OUTPUT)
