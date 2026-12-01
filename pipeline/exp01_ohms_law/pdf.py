from common import circuit, graph, V, I, R, RAVG
from reportlab.lib.pagesizes import A4
from reportlab.platypus import KeepTogether, SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, ListFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

pdfmetrics.registerFont(TTFont("DV", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
import os
O = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(O, exist_ok=True)
circuit(f"{O}/circuit_light.png", fg=(20, 30, 50), accent=(200, 70, 10), bg=(255, 255, 255, 255))
graph(f"{O}/graph_light.png", dark=False)

ss = getSampleStyleSheet()
body = ParagraphStyle("b", parent=ss["BodyText"], fontName="DV", fontSize=10.5, leading=15)
h1 = ParagraphStyle("h1", parent=body, fontName="DVB", fontSize=18, leading=23, spaceAfter=4)
h2 = ParagraphStyle("h2", parent=body, fontName="DVB", fontSize=13, leading=18, spaceBefore=10, spaceAfter=4, textColor=colors.HexColor("#C2410C"))
sub = ParagraphStyle("s", parent=body, textColor=colors.HexColor("#555555"))

def bl(items): return ListFlowable([Paragraph(t, body) for t in items], bulletType="bullet", leftIndent=14)
def nl(items): return ListFlowable([Paragraph(t, body) for t in items], bulletType="1", leftIndent=16)

s = [Paragraph("Experiment 1: Verification of Ohm's Law", h1),
     Paragraph("RGPV BT-104 Basic Electrical &amp; Electronics Engineering Lab  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("Ohm's law verify karna — resistance constant rakh ke voltage (V) aur current (I) ka relation check karna.", body),
     Paragraph("Apparatus", h2),
     bl(["DC regulated power supply (0–30 V)", "DC ammeter (0–200 mA)", "DC voltmeter (0–20 V)", "Resistor 100 Ω (1/2 W ya zyada)", "Rheostat", "Connecting wires / breadboard"]),
     Paragraph("Theory", h2),
     Paragraph("Ohm's law ke anusaar, agar temperature aur baaki physical conditions same rahein, to kisi conductor me bahne wala current I uske across lagaye gaye voltage V ke directly proportional hota hai:", body),
     Paragraph("<b>V ∝ I  →  V = I × R</b>", ParagraphStyle("c", parent=body, fontSize=14, leading=22, alignment=1)),
     Paragraph("Yahan R conductor ka resistance hai, jiski unit ohm (Ω) hai. 1 Ω = 1 V / 1 A. Jo devices is law ko follow karte hain unhe <b>ohmic</b> kehte hain (jaise metal wire, carbon resistor). Diode, transistor aur bulb ka filament <b>non-ohmic</b> hain — unka V–I graph straight line nahi hota.", body),
     Paragraph("V–I graph ek straight line hota hai jo origin se guzarti hai, aur iska slope (V/I) resistance R ke barabar hota hai.", body),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=150 * mm, height=90 * mm)]),
     Paragraph("Ammeter series me (kam resistance, poora current isme se guzre) aur voltmeter resistor ke parallel me (zyada resistance, sirf voltage measure kare).", body),
     Paragraph("Procedure", h2),
     nl(["Circuit diagram ke hisaab se connections karo; meters ki polarity check karo.", "Supply knob zero pe rakh ke supply ON karo.", "Voltage 2 V pe set karo aur voltmeter va ammeter ki reading note karo.", "2 V ke steps me 10 V tak voltage badhate hue readings lo.", "Har reading ke liye R = V / I calculate karo.", "V (Y-axis) vs I (X-axis) graph plot karo."]),
     Paragraph("Observation Table (sample readings)", h2)]

data = [["S.No", "V (volt)", "I (mA)", "R = V/I (Ω)"]] + [[i + 1, V[i], I[i], R[i]] for i in range(5)] + [["", "", "Mean R", RAVG]]
t = Table(data, colWidths=[25 * mm, 35 * mm, 35 * mm, 40 * mm])
t.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), "DV"), ("FONTNAME", (0, 0), (-1, 0), "DVB"), ("FONTNAME", (0, -1), (-1, -1), "DVB"),
                       ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#FDE8D7")), ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                       ("ALIGN", (0, 0), (-1, -1), "CENTER")]))
s += [t, Paragraph("Note: ye sample readings hain — apni lab ki actual readings file me likhein.", sub),
      KeepTogether([Paragraph("Graph", h2), Image(f"{O}/graph_light.png", width=150 * mm, height=101 * mm)]),
      Paragraph("Calculation", h2),
      Paragraph("Reading 3 ke liye: R = V / I = 6 V / 0.0597 A = 100.5 Ω", body),
      Paragraph(f"Mean R = (101.0 + 99.8 + 100.5 + 99.6 + 100.4) / 5 = {RAVG} Ω", body),
      Paragraph(f"Percentage error = (100.3 − 100) / 100 × 100 = 0.3 %", body),
      Paragraph("Result", h2),
      Paragraph(f"V–I graph straight line hai aur resistance lagbhag constant (~{RAVG} Ω) hai. Isliye Ohm's law verified hai.", body),
      Paragraph("Precautions", h2),
      bl(["Saare connections tight hone chahiye.", "Meters ki polarity sahi ho (+ to +).", "Supply hamesha zero se dheere-dheere badhayein.", "Resistor zyada garam na ho; high current pe zyada der circuit ON na rakhein.", "Reading lete samay parallax error se bachein.", "Ammeter kabhi parallel me na lagayein — ammeter ya fuse damage ho sakta hai."]),
      Paragraph("Viva Questions", h2),
      nl(["<b>Ohm's law kya hai?</b> — Temperature constant ho to V ∝ I, yaani V = IR.",
          "<b>Ohm's law kab follow nahi hota?</b> — Non-ohmic devices (diode, transistor, filament bulb) me, aur jab temperature badalta hai.",
          "<b>Ammeter series me kyu lagate hain?</b> — Iska resistance bahut kam hota hai, isliye poora current isme se guzarta hai.",
          "<b>Voltmeter parallel me kyu?</b> — Iska resistance bahut zyada hota hai, isliye ye circuit ka current nahi leta aur same voltage measure karta hai.",
          "<b>V–I graph ka slope kya batata hai?</b> — Resistance R.",
          "<b>Resistance kis par depend karta hai?</b> — Length, area, material (resistivity) aur temperature: R = ρL / A."])]

SimpleDocTemplate(f"{O}/Exp01_Ohms_Law_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Exp 1 - Verification of Ohm's Law").build(s)
print("ok")
