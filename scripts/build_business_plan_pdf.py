from pathlib import Path
import markdown
from bs4 import BeautifulSoup, NavigableString
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, ListFlowable, ListItem

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Business_Plan_3D_Printing" / "Бизнес-план_3D-печать_2026-12.md"
OUTPUT = ROOT / "Business_Plan_3D_Printing" / "Бизнес-план_3D-печать_2026-12.pdf"

font = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
bold = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
pdfmetrics.registerFont(TTFont("DV", font))
pdfmetrics.registerFont(TTFont("DVB", bold))
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="Cover", fontName="DVB", fontSize=20, leading=25, alignment=TA_CENTER, textColor=colors.HexColor("#17243A"), spaceAfter=12))
styles.add(ParagraphStyle(name="H1ru", fontName="DVB", fontSize=15, leading=19, textColor=colors.HexColor("#17243A"), spaceBefore=13, spaceAfter=7, keepWithNext=True))
styles.add(ParagraphStyle(name="H2ru", fontName="DVB", fontSize=11, leading=14, textColor=colors.HexColor("#294563"), spaceBefore=9, spaceAfter=5, keepWithNext=True))
styles.add(ParagraphStyle(name="Bodyru", fontName="DV", fontSize=8.5, leading=12, spaceAfter=5))
styles.add(ParagraphStyle(name="Smallru", fontName="DV", fontSize=7.1, leading=9))
styles.add(ParagraphStyle(name="Cellru", fontName="DV", fontSize=7, leading=9))
styles.add(ParagraphStyle(name="CellHeadru", fontName="DVB", fontSize=7, leading=9))

def inline(node):
    if isinstance(node, NavigableString):
        return str(node).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    if not getattr(node, "name", None):
        return ""
    content = "".join(inline(c) for c in node.children)
    if node.name in ("strong", "b"): return "<b>" + content + "</b>"
    if node.name in ("em", "i"): return "<i>" + content + "</i>"
    if node.name == "code": return "<font name='DV'>" + content + "</font>"
    if node.name == "br": return "<br/>"
    if node.name == "a": return content
    return content

def render():
    raw = SOURCE.read_text(encoding="utf-8")
    html = markdown.markdown(raw, extensions=["tables", "sane_lists"])
    soup = BeautifulSoup(html, "html.parser")
    story = []
    first_h1 = True
    for el in soup.contents:
        if isinstance(el, NavigableString) or not getattr(el, "name", None):
            continue
        name = el.name
        if name == "h1":
            story.append(Paragraph(inline(el), styles["Cover"] if first_h1 else styles["H1ru"]))
            first_h1 = False
        elif name == "h2":
            story.append(Paragraph(inline(el), styles["H1ru"]))
        elif name in ("h3", "h4"):
            story.append(Paragraph(inline(el), styles["H2ru"]))
        elif name == "p":
            story.append(Paragraph(inline(el), styles["Bodyru"]))
        elif name == "blockquote":
            story.append(Paragraph(inline(el), ParagraphStyle("Quote", parent=styles["Bodyru"], backColor=colors.HexColor("#EEF3F8"), borderPadding=7, textColor=colors.HexColor("#294563"))))
        elif name in ("ul", "ol"):
            items = []
            for li in el.find_all("li", recursive=False):
                items.append(ListItem(Paragraph(inline(li), styles["Bodyru"]), leftIndent=8))
            story.append(ListFlowable(items, bulletType="bullet" if name == "ul" else "1", leftIndent=15, bulletFontName="DV", bulletFontSize=7))
            story.append(Spacer(1, 3))
        elif name == "table":
            rows = []
            for ri, tr in enumerate(el.find_all("tr")):
                cells = tr.find_all(["th", "td"], recursive=False)
                rows.append([Paragraph(inline(c), styles["CellHeadru"] if ri == 0 or c.name == "th" else styles["Cellru"]) for c in cells])
            if rows:
                n = max(len(r) for r in rows)
                usable = A4[0] - 40*mm
                t = Table(rows, colWidths=[usable/n]*n, repeatRows=1, hAlign="LEFT")
                t.setStyle(TableStyle([
                    ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#E8EEF5")),
                    ("GRID",(0,0),(-1,-1),0.35,colors.HexColor("#C8D1DC")),
                    ("VALIGN",(0,0),(-1,-1),"TOP"),
                    ("LEFTPADDING",(0,0),(-1,-1),4),("RIGHTPADDING",(0,0),(-1,-1),4),
                    ("TOPPADDING",(0,0),(-1,-1),4),("BOTTOMPADDING",(0,0),(-1,-1),4),
                    ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#FAFBFC")])
                ]))
                story.extend([t, Spacer(1,5)])
    def footer(canvas, doc):
        canvas.saveState()
        w, h = A4
        canvas.setStrokeColor(colors.HexColor("#D7DEE7"))
        canvas.line(18*mm, 14*mm, w-18*mm, 14*mm)
        canvas.setFont("DV", 7)
        canvas.setFillColor(colors.HexColor("#657286"))
        canvas.drawString(18*mm, 9*mm, "Бизнес-план 3D-печати · 24.12.2026")
        canvas.drawRightString(w-18*mm, 9*mm, f"Страница {doc.page}")
        canvas.restoreState()
    doc = SimpleDocTemplate(str(OUTPUT), pagesize=A4, rightMargin=20*mm, leftMargin=20*mm, topMargin=17*mm, bottomMargin=20*mm, title="Бизнес-план 3D-печати — декабрь 2026", author="Project")
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print(f"Generated {OUTPUT} ({OUTPUT.stat().st_size} bytes)")

if __name__ == "__main__":
    render()
