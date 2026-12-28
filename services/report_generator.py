
from io import BytesIO
from xml.sax.saxutils import escape

import markdown
from bs4 import BeautifulSoup, NavigableString, Tag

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
    ListFlowable,
    ListItem,
    PageBreak
)


def inline_markup(element):
    """Convert inline HTML elements into ReportLab-compatible markup."""

    if isinstance(element, NavigableString):
        return escape(str(element))

    if not isinstance(element, Tag):
        return ""

    content = "".join(inline_markup(child) for child in element.children)

    if element.name in ["strong", "b"]:
        return f"<b>{content}</b>"

    if element.name in ["em", "i"]:
        return f"<i>{content}</i>"

    if element.name == "code":
        return f'<font name="Courier">{content}</font>'

    if element.name == "a":
        url = escape(element.get("href", ""), {'"': '&quot;'})
        return f'<link href="{url}" color="#2563EB">{content}</link>'

    if element.name == "br":
        return "<br/>"

    return content


def generate_pdf(report_text: str, title: str):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=25 * mm,
        bottomMargin=20 * mm
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="ReportTitle",
        parent=styles["Title"],
        fontSize=22,
        leading=28,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#17365D"),
        spaceAfter=20
    ))

    styles.add(ParagraphStyle(
        name="SectionHeading",
        parent=styles["Heading2"],
        fontSize=14,
        leading=18,
        textColor=colors.HexColor("#17365D"),
        spaceBefore=14,
        spaceAfter=8
    ))

    styles.add(ParagraphStyle(
        name="SubHeading",
        parent=styles["Heading3"],
        fontSize=11,
        leading=14,
        textColor=colors.HexColor("#2563EB"),
        spaceBefore=10,
        spaceAfter=5
    ))

    styles.add(ParagraphStyle(
        name="ReportBody",
        parent=styles["BodyText"],
        fontSize=9,
        leading=13,
        spaceAfter=7
    ))

    styles.add(ParagraphStyle(
        name="TableCell",
        parent=styles["BodyText"],
        fontSize=7.5,
        leading=10
    ))

    # Convert Markdown into HTML
    html = markdown.markdown(
        report_text,
        extensions=["tables", "fenced_code"]
    )

    soup = BeautifulSoup(html, "html.parser")

    content = [
        Paragraph(escape(title), styles["ReportTitle"]),
        Spacer(1, 5)
    ]

    # Convert HTML elements into ReportLab components
    for element in soup.children:

        if isinstance(element, NavigableString):
            continue

        if not isinstance(element, Tag):
            continue

        if element.name in ["h1", "h2"]:
            content.append(
                Paragraph(
                    inline_markup(element),
                    styles["SectionHeading"]
                )
            )

        elif element.name in ["h3", "h4"]:
            content.append(
                Paragraph(
                    inline_markup(element),
                    styles["SubHeading"]
                )
            )

        elif element.name == "p":
            content.append(
                Paragraph(
                    inline_markup(element),
                    styles["ReportBody"]
                )
            )

        elif element.name in ["ul", "ol"]:

            items = []

            for li in element.find_all("li", recursive=False):
                items.append(
                    ListItem(
                        Paragraph(
                            inline_markup(li),
                            styles["ReportBody"]
                        )
                    )
                )

            content.append(
                ListFlowable(
                    items,
                    bulletType="bullet" if element.name == "ul" else "1",
                    leftIndent=18,
                    bulletFontSize=8
                )
            )

            content.append(Spacer(1, 6))

        elif element.name == "table":

            rows = []

            for tr in element.find_all("tr"):
                cells = []

                for cell in tr.find_all(["th", "td"], recursive=False):
                    cells.append(
                        Paragraph(
                            inline_markup(cell),
                            styles["TableCell"]
                        )
                    )

                rows.append(cells)

            if rows:
                column_count = max(len(row) for row in rows)
                available_width = A4[0] - 40 * mm
                column_width = available_width / column_count

                table = Table(
                    rows,
                    colWidths=[column_width] * column_count,
                    repeatRows=1,
                    hAlign="LEFT"
                )

                table.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0),
                     colors.HexColor("#17365D")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("GRID", (0, 0), (-1, -1), 0.4,
                     colors.HexColor("#D1D5DB")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 5),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ]))

                content.append(table)
                content.append(Spacer(1, 10))

    # Page numbering
    def add_page_number(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.grey)
        canvas.drawRightString(
            A4[0] - 20 * mm,
            10 * mm,
            f"SalesIQ | Page {doc.page}"
        )
        canvas.restoreState()

    document.build(
        content,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number
    )

    buffer.seek(0)

    return buffer.getvalue()

