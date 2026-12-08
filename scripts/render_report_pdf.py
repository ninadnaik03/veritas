"""Render the measured Markdown technical report as a restrained A4 PDF."""
import html
import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether

root = Path(__file__).resolve().parents[1]
source = root / "reports/VERITAS_Technical_Report.md"
target = root / "reports/VERITAS_Technical_Report.pdf"
styles = getSampleStyleSheet()
title = ParagraphStyle("TitleVeritas", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=16, leading=20, textColor=colors.HexColor("#17191c"), spaceAfter=9)
h2 = ParagraphStyle("HeadingVeritas", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=10.5, leading=14, spaceBefore=13, spaceAfter=5, textColor=colors.HexColor("#17191c"))
body = ParagraphStyle("BodyVeritas", parent=styles["BodyText"], fontName="Helvetica", fontSize=9.1, leading=13.4, spaceAfter=6)
small = ParagraphStyle("SmallVeritas", parent=body, fontSize=8.2, leading=11)
header = ParagraphStyle("HeaderVeritas", parent=small, alignment=TA_CENTER, fontName="Helvetica-Bold")

def clean(text):
    for old, new in {"→":"->", "—":"-", "–":"-", "·":" | ", "€":"EUR ", "’":"'", "“":"\"", "”":"\""}.items():
        text = text.replace(old, new)
    text = html.escape(text)
    text = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"`([^`]+)`", r"<font name='Courier'>\1</font>", text)
    text = re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", text)
    return text

def footer(canvas, doc):
    canvas.saveState()
    w, _ = A4
    canvas.setStrokeColor(colors.HexColor("#d0d4d8"))
    canvas.line(18*mm, 17*mm, w-18*mm, 17*mm)
    canvas.setFont("Helvetica", 7)
    canvas.drawString(18*mm, 12*mm, "VERITAS | Applied engineering prototype | synthetic evaluation")
    canvas.drawRightString(w-18*mm, 12*mm, str(doc.page))
    canvas.restoreState()

story = []
lines = source.read_text(encoding="utf-8").splitlines()
i = 0
while i < len(lines):
    line = lines[i].strip()
    if not line:
        i += 1
        continue
    if line.startswith("# "):
        story += [Paragraph(clean(line[2:]), title), Spacer(1, 2*mm)]
    elif line.startswith("## "):
        story.append(Paragraph(clean(line[3:]), h2))
        if line == "## Architecture":
            steps = ["Response", "Claims", "Retrieval", "NLI", "Rules", "Verdict + trace"]
            diagram = Table([[Paragraph(x, header) for x in steps]], colWidths=[(A4[0]-36*mm)/6]*6)
            diagram.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),colors.HexColor("#eef0f2")), ("BOX",(0,0),(-1,-1),.4,colors.HexColor("#cbd0d5")), ("INNERGRID",(0,0),(-1,-1),.3,colors.HexColor("#cbd0d5")), ("VALIGN",(0,0),(-1,-1),"MIDDLE"), ("TOPPADDING",(0,0),(-1,-1),8), ("BOTTOMPADDING",(0,0),(-1,-1),8)]))
            story += [diagram, Spacer(1,3*mm)]
    elif line.startswith("| "):
        rows = []
        while i < len(lines) and lines[i].strip().startswith("|"):
            cells = [x.strip() for x in lines[i].strip().strip("|").split("|")]
            if not all(re.fullmatch(r"[-: ]+", x) for x in cells):
                rows.append([Paragraph(clean(x), header if not rows else small) for x in cells])
            i += 1
        if rows:
            widths = [60*mm] + [(A4[0]-36*mm-60*mm)/(len(rows[0])-1)]*(len(rows[0])-1)
            table = Table(rows, colWidths=widths, repeatRows=1, hAlign="LEFT")
            table.setStyle(TableStyle([("BACKGROUND", (0,0),(-1,0), colors.HexColor("#eef0f2")), ("LINEBELOW",(0,0),(-1,0),.5,colors.HexColor("#cbd0d5")), ("LINEBELOW",(0,1),(-1,-1),.2,colors.HexColor("#e0e3e6")), ("VALIGN",(0,0),(-1,-1),"TOP"), ("LEFTPADDING",(0,0),(-1,-1),5), ("RIGHTPADDING",(0,0),(-1,-1),5), ("TOPPADDING",(0,0),(-1,-1),4), ("BOTTOMPADDING",(0,0),(-1,-1),4)]))
            story.append(KeepTogether([table, Spacer(1,3*mm)]))
        continue
    elif line.startswith("- "):
        story.append(Paragraph("&#8226; " + clean(line[2:]), body))
    else:
        story.append(Paragraph(clean(line), body))
    i += 1
doc = SimpleDocTemplate(str(target), pagesize=A4, leftMargin=18*mm, rightMargin=18*mm, topMargin=17*mm, bottomMargin=21*mm, title="VERITAS technical report", author="Ninad Naik")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(target)
