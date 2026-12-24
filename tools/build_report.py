"""Build the GP1 draft PDF from its editable Markdown source."""
from pathlib import Path
import html
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Image, KeepTogether, Preformatted

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "documentation" / "gp1-final"


def build():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle("ReportBody", fontName="Times-Roman", fontSize=12,
                             leading=15, spaceAfter=8, allowWidows=0, allowOrphans=0))
    styles.add(ParagraphStyle("ReportHeading", fontName="Times-Bold", fontSize=16,
                             leading=20, spaceBefore=15, spaceAfter=8, keepWithNext=True))
    styles.add(ParagraphStyle("Flow", fontName="Courier", fontSize=8, leading=12,
                             leftIndent=8, spaceAfter=8))
    doc = SimpleDocTemplate(str(FOLDER / "REPORT.pdf"), pagesize=(612, 792),
                            leftMargin=72, rightMargin=72, topMargin=65, bottomMargin=65,
                            title="AIOS GP1 project report")
    story = []
    for line in (FOLDER / "REPORT.md").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        if line.startswith("# "):
            story.append(Paragraph(html.escape(line[2:]), styles["Title"]))
        elif line.startswith("## "):
            story.append(Paragraph(html.escape(line[3:]), styles["ReportHeading"]))
        elif line.startswith("Figure: "):
            path, caption = line[8:].split(" | ", 1)
            image = Image(str(ROOT / path))
            ratio = min(450 / image.imageWidth, 270 / image.imageHeight)
            image.drawWidth = image.imageWidth * ratio
            image.drawHeight = image.imageHeight * ratio
            story.append(KeepTogether([image, Paragraph(html.escape(caption), styles["ReportBody"])]))
        elif " -> " in line:
            story.append(Preformatted(line.replace("->", ">"), styles["Flow"]))
        else:
            story.append(Paragraph(html.escape(line), styles["ReportBody"]))
    def footer(canvas, document):
        canvas.setFont("Times-Roman", 10)
        canvas.drawCentredString(306, 35, str(document.page))
    doc.build(story, onFirstPage=footer, onLaterPages=footer)


if __name__ == "__main__":
    build()
