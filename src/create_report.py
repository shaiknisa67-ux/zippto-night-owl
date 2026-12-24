from pathlib import Path
import re

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    PageBreak,
    Table,
    TableStyle,
)
from reportlab.lib.utils import simpleSplit
from xml.sax.saxutils import escape


# File paths
BASE_DIR = Path(__file__).resolve().parent.parent

FINDINGS = BASE_DIR / "reports" / "findings.md"
CFO_MEMO = BASE_DIR / "reports" / "cfo_memo.md"
OUTPUT = BASE_DIR / "reports" / "Zippto_Night_Owl_Report.pdf"


# PDF styles
styles = getSampleStyleSheet()

styles.add(ParagraphStyle(
    name="ReportTitle",
    parent=styles["Title"],
    fontSize=23,
    leading=29,
    alignment=TA_CENTER,
    spaceAfter=16,
))

styles.add(ParagraphStyle(
    name="ReportSubtitle",
    parent=styles["Normal"],
    fontSize=11,
    leading=16,
    alignment=TA_CENTER,
    textColor=colors.HexColor("#555555"),
))

styles.add(ParagraphStyle(
    name="SectionHeading",
    parent=styles["Heading1"],
    fontSize=15,
    leading=19,
    spaceBefore=12,
    spaceAfter=8,
))

styles.add(ParagraphStyle(
    name="SubHeading",
    parent=styles["Heading2"],
    fontSize=11,
    leading=14,
    spaceBefore=8,
    spaceAfter=5,
))

styles.add(ParagraphStyle(
    name="BodyTextCustom",
    parent=styles["BodyText"],
    fontSize=9,
    leading=13,
    spaceAfter=6,
))

styles.add(ParagraphStyle(
    name="MemoBody",
    parent=styles["BodyText"],
    fontSize=8.5,
    leading=11,
    spaceAfter=4,
))

styles.add(ParagraphStyle(
    name="BulletCustom",
    parent=styles["BodyText"],
    fontSize=9,
    leading=12,
    leftIndent=12,
    firstLineIndent=-8,
    spaceAfter=3,
))


def clean_text(value):
    value = value.strip().replace("₹", "Rs ")
    value = escape(value)
    value = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", value)
    value = re.sub(r"\*(.*?)\*", r"<i>\1</i>", value)
    return value


def make_table(rows):
    table_data = []

    for row in rows:
        cells = [
            Paragraph(clean_text(cell), styles["BodyTextCustom"])
            for cell in row
        ]
        table_data.append(cells)

    table = Table(
        table_data,
        repeatRows=1,
        hAlign="LEFT",
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#263445")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CCCCCC")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))

    return table


def add_markdown(story, filepath, compact=False):
    if not filepath.exists():
        story.append(Paragraph(
            f"File not found: {filepath.name}",
            styles["BodyTextCustom"],
        ))
        return

    lines = filepath.read_text(encoding="utf-8").splitlines()

    paragraph_style = (
        styles["MemoBody"] if compact
        else styles["BodyTextCustom"]
    )

    i = 0

    while i < len(lines):
        line = lines[i].strip()

        if not line:
            story.append(Spacer(1, 3))
            i += 1
            continue

        # Markdown tables
        if line.startswith("|") and i + 1 < len(lines):
            next_line = lines[i + 1].strip()

            if re.match(r"^\|?[\s|:-]+\|?$", next_line):
                table_rows = []

                table_rows.append([
                    cell.strip()
                    for cell in line.strip("|").split("|")
                ])

                i += 2

                while i < len(lines) and lines[i].strip().startswith("|"):
                    table_rows.append([
                        cell.strip()
                        for cell in lines[i].strip().strip("|").split("|")
                    ])
                    i += 1

                story.append(make_table(table_rows))
                story.append(Spacer(1, 7))
                continue

        # Main heading
        if line.startswith("# "):
            story.append(Paragraph(
                clean_text(line[2:]),
                styles["SectionHeading"],
            ))

        # Subheading
        elif line.startswith("## "):
            story.append(Paragraph(
                clean_text(line[3:]),
                styles["SubHeading"],
            ))

        # Smaller heading
        elif line.startswith("### "):
            story.append(Paragraph(
                clean_text(line[4:]),
                styles["SubHeading"],
            ))

        # Bullet list
        elif line.startswith("- ") or line.startswith("* "):
            story.append(Paragraph(
                "• " + clean_text(line[2:]),
                paragraph_style,
            ))

        # Numbered list
        elif re.match(r"^\d+\.\s", line):
            story.append(Paragraph(
                clean_text(line),
                paragraph_style,
            ))

        # Normal paragraph
        else:
            story.append(Paragraph(
                clean_text(line),
                paragraph_style,
            ))

        i += 1


def add_footer(canvas, doc):
    canvas.saveState()

    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)

    canvas.drawString(
        20 * mm,
        12 * mm,
        "Zippto Night Owl | Business Analysis",
    )

    canvas.drawRightString(
        A4[0] - 20 * mm,
        12 * mm,
        f"Page {doc.page}",
    )

    canvas.restoreState()


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    story = []

    # Cover page
    story.append(Spacer(1, 55 * mm))

    story.append(Paragraph(
        "Zippto Night Owl",
        styles["ReportTitle"],
    ))

    story.append(Paragraph(
        "Business Analysis and CFO Memo",
        styles["ReportSubtitle"],
    ))

    story.append(Spacer(1, 12))

    story.append(Paragraph(
        "Day vs Night Delivery Performance",
        styles["ReportSubtitle"],
    ))

    story.append(Spacer(1, 8))

    story.append(Paragraph(
        "Analysis Period: 28 September – 22 November 2026",
        styles["ReportSubtitle"],
    ))

    story.append(PageBreak())

    # Main findings
    add_markdown(story, FINDINGS)

    # CFO memo on a separate page
    story.append(PageBreak())
    add_markdown(story, CFO_MEMO, compact=True)

    # Generate PDF
    doc = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=20 * mm,
        title="Zippto Night Owl Business Analysis and CFO Memo",
        author="Zippto Night Owl Project",
    )

    doc.build(
        story,
        onFirstPage=add_footer,
        onLaterPages=add_footer,
    )

    print("PDF report created successfully!")
    print(OUTPUT)


if __name__ == "__main__":
    main()