"""Theory-notes PDF from a short list of blocks.

    build_pdf(path, "Mini Project 04: Rain Alarm", "EasyRGPV • Mini Projects • Theory notes", [
        ("h", "Aim"), ("p", "To build ..."),
        ("h", "Components"), ("bullets", ["...", "..."]),
        ("image", "circuit_light.png", 170, "caption"),     # width in mm
        ("h", "Procedure"), ("steps", ["...", "..."]),
        ("table", "Observation Table (sample readings)", head, rows, [mm widths] or None, "note"),
        ("qa", [("What is ...?", "It is ..."), ...]),
    ])
Text may use reportlab mini-HTML: <b>, <sub>, <super>; escape & as &amp; and < as &lt;.
"""
from reportlab.lib.pagesizes import A4
from reportlab.platypus import KeepTogether, SimpleDocTemplate, Paragraph, Image, Table, TableStyle, ListFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image as PILImage

pdfmetrics.registerFont(TTFont("DV", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
_ss = getSampleStyleSheet()
BODY = ParagraphStyle("b", parent=_ss["BodyText"], fontName="DV", fontSize=10.5, leading=15)
H1 = ParagraphStyle("h1", parent=BODY, fontName="DVB", fontSize=18, leading=23, spaceAfter=4)
H2 = ParagraphStyle("h2", parent=BODY, fontName="DVB", fontSize=13, leading=18, spaceBefore=10, spaceAfter=4, textColor=colors.HexColor("#C2410C"))
SUB = ParagraphStyle("s", parent=BODY, textColor=colors.HexColor("#555555"))
FULL_W = 174  # mm usable width


def _img(path, wmm):
    w, h = PILImage.open(path).size
    return Image(path, width=wmm * mm, height=wmm * mm * h / w)


def _table(head, rows, widths):
    n = len(head); widths = widths or [FULL_W / n] * n
    t = Table([head] + rows, colWidths=[w * mm for w in widths], repeatRows=1)
    t.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), "DV"), ("FONTNAME", (0, 0), (-1, 0), "DVB"),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#FDE8D7")), ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                           ("ALIGN", (0, 0), (-1, -1), "CENTER"), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("FONTSIZE", (0, 0), (-1, -1), 9)]))
    return t


def build_pdf(path, title, subtitle, blocks):
    story = [Paragraph(title, H1), Paragraph(subtitle, SUB)]
    i = 0
    while i < len(blocks):
        b = blocks[i]; kind = b[0]
        if kind == "h":
            nxt = blocks[i + 1] if i + 1 < len(blocks) else None
            head = Paragraph(b[1], H2)
            if nxt and nxt[0] in ("image", "table", "p"):
                story.append(KeepTogether([head] + _flow(nxt))); i += 2; continue
            story.append(head)
        else:
            story += _flow(b)
        i += 1
    SimpleDocTemplate(path, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                      title=title).build(story)
    return path


def _flow(b):
    kind = b[0]
    if kind == "p": return [Paragraph(b[1], BODY)]
    if kind == "note": return [Paragraph(b[1], SUB)]
    if kind == "bullets": return [ListFlowable([Paragraph(t, BODY) for t in b[1]], bulletType="bullet", leftIndent=14)]
    if kind == "steps": return [ListFlowable([Paragraph(t, BODY) for t in b[1]], bulletType="1", leftIndent=16)]
    if kind == "image":
        out = [_img(b[1], b[2] if len(b) > 2 else 170)]
        if len(b) > 3 and b[3]: out.append(Paragraph(b[3], BODY))
        return [KeepTogether(out)]
    if kind == "table":
        _, caption, head, rows = b[:4]; widths = b[4] if len(b) > 4 else None; note = b[5] if len(b) > 5 else None
        out = [Paragraph(caption, H2), _table(head, rows, widths)]
        if note: out.append(Paragraph(note, SUB))
        return [KeepTogether(out)]
    if kind == "qa":
        return [ListFlowable([Paragraph(f"<b>{q}</b> — {a}", BODY) for q, a in b[1]], bulletType="1", leftIndent=16)]
    raise ValueError(kind)
