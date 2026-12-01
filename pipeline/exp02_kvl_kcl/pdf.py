from common import circuit, graph, VS, V1, V2, I1, I2, I3, VSUM, ISUM, VERR, IERR, RP, RT, TH_I1, TH_V1, TH_V2, TH_I2, TH_I3, N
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
circuit(f"{O}/circuit_light.png", fg=(20, 30, 50), accent=(200, 70, 10), bg=(255, 255, 255, 255), meter=(31, 111, 209))
graph(f"{O}/graph_light.png", dark=False)

ss = getSampleStyleSheet()
body = ParagraphStyle("b", parent=ss["BodyText"], fontName="DV", fontSize=10.5, leading=15)
h1 = ParagraphStyle("h1", parent=body, fontName="DVB", fontSize=18, leading=23, spaceAfter=4)
h2 = ParagraphStyle("h2", parent=body, fontName="DVB", fontSize=13, leading=18, spaceBefore=10, spaceAfter=4, textColor=colors.HexColor("#C2410C"))
sub = ParagraphStyle("s", parent=body, textColor=colors.HexColor("#555555"))
eq = ParagraphStyle("c", parent=body, fontSize=13, leading=21, alignment=1)

def bl(items): return ListFlowable([Paragraph(t, body) for t in items], bulletType="bullet", leftIndent=14)
def nl(items): return ListFlowable([Paragraph(t, body) for t in items], bulletType="1", leftIndent=16)

def tbl(head, rows):
    t = Table([head] + rows, colWidths=[20 * mm, 32 * mm, 32 * mm, 32 * mm, 36 * mm])
    t.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), "DV"), ("FONTNAME", (0, 0), (-1, 0), "DVB"), ("FONTNAME", (-1, 1), (-1, -1), "DVB"),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#FDE8D7")), ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                           ("ALIGN", (0, 0), (-1, -1), "CENTER")]))
    return t

e3v = round(abs(VERR[2]) / VS[2] * 100, 2); e3i = round(abs(IERR[2]) / I1[2] * 100, 2)

s = [Paragraph("Experiment 2: Verification of Kirchhoff's Laws (KVL &amp; KCL)", h1),
     Paragraph("RGPV BT-104 Basic Electrical &amp; Electronics Engineering Lab  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("Ek series-parallel DC circuit me Kirchhoff's Voltage Law (KVL) aur Kirchhoff's Current Law (KCL) ko verify karna.", body),
     Paragraph("Apparatus", h2),
     bl(["DC regulated power supply (0–30 V)", "DC voltmeter (0–20 V) — 2 nos.", "DC milliammeter (0–10 mA) — 3 nos.",
         "Resistors: R1 = 1 kΩ, R2 = 2.2 kΩ, R3 = 3.3 kΩ (1/4 W)", "Breadboard aur connecting wires"]),
     Paragraph("Theory", h2),
     Paragraph("<b>KVL (Kirchhoff's Voltage Law):</b> Kisi bhi closed loop me saare voltages (EMF aur voltage drops) ka algebraic sum zero hota hai: ΣV = 0. Ye <b>energy conservation</b> par based hai — ek charge loop ghoom ke wapas aaye to net energy change zero.", body),
     Paragraph("<b>KCL (Kirchhoff's Current Law):</b> Kisi bhi node par aane wale currents ka sum, jaane wale currents ke sum ke barabar hota hai: ΣI(in) = ΣI(out). Ye <b>charge conservation</b> par based hai — node par charge na banta hai, na jama hota hai.", body),
     Paragraph("Is circuit me R1 series me hai aur R2, R3 aapas me parallel (nodes P aur Q ke beech). Isliye:", body),
     Paragraph("<b>KVL (loop):  Vs − V1 − V2 = 0  →  Vs = V1 + V2</b>", eq),
     Paragraph("<b>KCL (node P):  I1 = I2 + I3</b>", eq),
     Paragraph(f"R2 ∥ R3 = (2.2 × 3.3) / (2.2 + 3.3) = {RP/1000:.2f} kΩ;  total R = 1 + {RP/1000:.2f} = {RT/1000:.2f} kΩ.", body),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=125 * mm, height=75.5 * mm)]),
     Paragraph("A1 main line me (I1), A2 aur A3 apni-apni branch me series me (I2, I3). V1 resistor R1 ke across aur V2 parallel combination (P–Q) ke across.", body),
     Paragraph("Procedure", h2),
     nl(["Circuit diagram ke hisaab se connections karo; har meter ki polarity check karo.", "Supply knob zero pe rakh ke supply ON karo.",
         "Supply voltage Vs = 4 V set karo; V1, V2, I1, I2, I3 note karo.", "Vs = 8 V aur 12 V par readings repeat karo.",
         "Har reading me V1 + V2 aur I2 + I3 calculate karo.", "V1 + V2 ko Vs se aur I2 + I3 ko I1 se compare karo."]),
     Paragraph("Observation Tables (sample readings)", h2),
     Paragraph("<b>Table 1 — KVL</b>", body),
     tbl(["S.No", "Vs (V)", "V1 (V)", "V2 (V)", "V1 + V2 (V)"], [[k + 1, f"{VS[k]:.2f}", f"{V1[k]:.2f}", f"{V2[k]:.2f}", f"{VSUM[k]:.2f}"] for k in range(N)]),
     Spacer(1, 6), Paragraph("<b>Table 2 — KCL</b>", body),
     tbl(["S.No", "I1 (mA)", "I2 (mA)", "I3 (mA)", "I2 + I3 (mA)"], [[k + 1, f"{I1[k]:.2f}", f"{I2[k]:.2f}", f"{I3[k]:.2f}", f"{ISUM[k]:.2f}"] for k in range(N)]),
     Paragraph("Note: ye sample readings hain — apni lab ki actual readings file me likhein.", sub),
     KeepTogether([Paragraph("Graph", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=76.5 * mm),
                   Paragraph("Har supply setting par grey bar (Vs ya I1) aur stacked bar (V1+V2 ya I2+I3) lagbhag barabar height ke hain.", body)]),
     Paragraph("Calculation (reading 3, Vs = 12 V)", h2),
     Paragraph(f"KVL: V1 + V2 = {V1[2]:.2f} + {V2[2]:.2f} = {VSUM[2]:.2f} V;  Vs = {VS[2]:.2f} V;  % error = {abs(VERR[2]):.2f} / {VS[2]:.2f} × 100 = {e3v} %", body),
     Paragraph(f"KCL: I2 + I3 = {I2[2]:.2f} + {I3[2]:.2f} = {ISUM[2]:.2f} mA;  I1 = {I1[2]:.2f} mA;  % error = {abs(IERR[2]):.2f} / {I1[2]:.2f} × 100 = {e3i} %", body),
     Paragraph(f"Theoretical: I1 = 12 / {RT/1000:.2f} kΩ = {TH_I1} mA;  V1 = {TH_V1} V;  V2 = {TH_V2} V;  I2 = V2 / 2.2 kΩ = {TH_I2} mA;  I3 = V2 / 3.3 kΩ = {TH_I3} mA.", body),
     Paragraph("Result", h2),
     Paragraph("Teeno readings me Vs ≈ V1 + V2 aur I1 ≈ I2 + I3 (error 1 % se kam). Measured values theoretical values se match karti hain. Isliye KVL aur KCL verified hain.", body),
     Paragraph("Precautions", h2),
     bl(["Saare connections tight hon; breadboard ke loose holes avoid karein.", "Meters ki polarity sahi ho (+ terminal supply ke + side ki taraf).",
         "Supply zero se dheere-dheere badhayein; ammeter ki range pehle badi rakhein.", "Ek setting ki saari readings saath me lein, taaki supply drift na ho.",
         "Common mistake: V1 + V2 jodte waqt V2 ki jagah supply voltage likh dena.", "Ammeter kabhi resistor ke across (parallel) na lagayein — fuse/meter damage ho sakta hai."]),
     Paragraph("Viva Questions", h2),
     nl(["<b>KVL kis conservation law par based hai?</b> — Energy conservation.",
         "<b>KCL kis conservation law par based hai?</b> — Charge conservation.",
         "<b>Node aur junction me kya fark hai?</b> — Node woh point hai jahan do ya zyada elements milte hain; junction (principal node) par teen ya zyada branches milti hain.",
         "<b>Readings me thoda error kyu aata hai?</b> — Meters ka internal resistance, resistor tolerance (±5 %), contact resistance aur reading error.",
         "<b>Kya KVL/KCL AC circuits me bhi lagu hote hain?</b> — Haan, instantaneous values ya phasor form me.",
         "<b>KVL me sign convention kya hai?</b> — Loop me ghoomte hue voltage rise ko + aur voltage drop ko − lete hain (ya ulta, par poore loop me ek hi convention)."])]

SimpleDocTemplate(f"{O}/Exp02_KVL_KCL_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Exp 2 - Verification of KVL & KCL").build(s)
print("ok")
