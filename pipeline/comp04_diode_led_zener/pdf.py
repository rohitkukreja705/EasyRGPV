from common import (circuit, graph, v_at, DMM_ROWS, V_DMM_SI, V_DMM_RED, V_DMM_BLUE, VS, R_LIST, I_LED, V_LED, I_CHECK, SAFE,
                    I_MAX, VF_DES, R5, R5S, I5, P5, R12, R12S, I12, P12, I_NOR, VD_S, RD, VZ_REV, IZ_REV, VN_REV)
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
cell = ParagraphStyle("c", parent=body, fontSize=8.5, leading=11)
sub = ParagraphStyle("s", parent=body, textColor=colors.HexColor("#555555"))

def bl(items): return ListFlowable([Paragraph(t, body) for t in items], bulletType="bullet", leftIndent=14)
def nl(items): return ListFlowable([Paragraph(t, body) for t in items], bulletType="1", leftIndent=16)

def tbl(head, rows, cw):
    t = Table([head] + rows, colWidths=cw)
    t.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), "DV"), ("FONTNAME", (0, 0), (-1, 0), "DVB"), ("FONTNAME", (-1, 1), (-1, -1), "DVB"),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#FDE8D7")), ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                           ("ALIGN", (0, 0), (-1, -1), "CENTER"), ("FONTSIZE", (0, 0), (-1, -1), 9)]))
    return t

TYPES = [["1N4007 (rectifier)", "Black body, silver band", "Band = cathode", "~0.7 V", "Rectifier, reverse-polarity protection"],
         ["LED (5 mm)", "Coloured dome", "Lamba leg = anode; flat edge = cathode", "Red ~2 V, Green ~2.2 V, Blue/White ~3 V", "Indicator, lighting"],
         ["Zener 1N4733A", "Glass body, code 5V1", "Black band = cathode", "Forward ~0.7 V; reverse 5.1 V", "Voltage reference / regulator"]]
s = [Paragraph("Electronic Components 04: Diode, LED &amp; Zener — Pehchaan, Testing &amp; LED Resistor", h1),
     Paragraph("EasyRGPV  •  RGPV BT-104 Basic Electrical &amp; Electronics ke liye useful  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("Diode, LED aur zener ki polarity pehchanna; digital multimeter ke diode mode se inhe test karna; LED ke liye series resistor calculate karke verify karna; aur reverse test se zener ko normal diode se alag pehchanna.", body),
     Paragraph("Apparatus", h2),
     bl(["1N4007 diode, 5 mm red / green / blue LEDs, zener 1N4733A (5V1, 1 W)", "Resistors 1 kΩ, 470 Ω, 330 Ω, 220 Ω, 150 Ω, 100 Ω (¼ W)",
         "Digital multimeter (diode mode), DC milliammeter 0–50 mA, DC voltmeter 0–20 V", "DC supply 5 V aur 12 V, breadboard, connecting wires"]),
     Paragraph("Theory", h2),
     Paragraph("Diode ek one-way valve hai: current sirf <b>anode (+) se cathode (−)</b> ki taraf behta hai jab forward voltage knee se zyada ho. Reverse me sirf nA–µA leakage.", body),
     bl(["<b>Si diode:</b> ~0.6–0.7 V par conduct karta hai.",
         "<b>LED:</b> forward voltage Vf semiconductor ke bandgap par depend karta hai — wahi rang bhi decide karta hai. Red ~2 V, green ~2.2 V, blue/white ~3 V. 5 mm LED ka continuous current ~20 mA.",
         "<b>Series resistor:</b> LED ka V-I curve bahut steep hai, isliye current resistor se set karte hain: <b>R = (Vs − Vf) / I</b>, power P = I²R.",
         "<b>Zener:</b> reverse bias me breakdown voltage (Vz) par current badhta hai par voltage almost constant — isliye zener <b>reverse</b> me lagta hai.",
         "<b>DMM diode mode:</b> ~1 mA test current, open-circuit ~3 V. Display = forward voltage (V). OL = conduct nahi kiya. 5.1 V zener reverse me OL hi dikhayega — ye normal hai."]),
     KeepTogether([Paragraph("Pehchaan (Identification)", h2),
                   tbl(["Part", "Look", "Polarity", "Voltage", "Use"], [[Paragraph(c, cell) for c in r] for r in TYPES], [28 * mm, 30 * mm, 38 * mm, 38 * mm, 40 * mm])]),
     KeepTogether([Paragraph("Circuit Diagram (Part C)", h2), Image(f"{O}/circuit_light.png", width=160 * mm, height=81.5 * mm),
                   Paragraph("5 V DC → milliammeter (series) → R → LED (anode supply ki taraf) → wapas. Voltmeter LED ke across. Part D me isi tarah 12 V + 1 kΩ ke saath diode / zener ko reverse me lagate hain.", body)]),
     Paragraph("Procedure", h2),
     nl(["Part A: band, lamba/chhota leg aur flat edge dekh kar har part ka anode-cathode mark karo.",
         "Part B: DMM ko diode mode par rakho. Red probe anode par, black cathode par — reading note karo. Phir probes ulte karo.",
         "Part C: 5 V supply, milliammeter, R aur red LED series me lagao; voltmeter LED ke across. R = 1 kΩ se shuru karke 100 Ω tak badlo; har baar I aur Vf note karo (R supply OFF karke badlo).",
         "Part D: zener ko 12 V supply aur 1 kΩ ke saath reverse me lagao, uske across voltage naapo. Same test 1N4007 ke saath repeat karo.",
         "Har reading ke liye I = (Vs − Vf) / R se check karo."]),
     KeepTogether([Paragraph("Observation Table 1 — DMM diode mode (sample readings)", h2),
     tbl(["S.No", "Part", "Red probe on", "Reading (V)", "Matlab"],
         [[k + 1, a, b, c, e] for k, (a, b, c, e) in enumerate(DMM_ROWS)],
         [12 * mm, 26 * mm, 32 * mm, 24 * mm, 56 * mm])]),
     KeepTogether([Paragraph(f"Observation Table 2 — Red LED with series resistor, Vs = {VS:g} V (sample readings)", h2),
     tbl(["S.No", "R (Ω)", "I (mA)", "Vf (V)", "(Vs − Vf)/R (mA)", "Check"],
         [[k + 1, f"{r:g}", f"{i:.2f}", f"{v:.2f}", f"{c:.2f}", sf] for k, (r, i, v, c, sf) in enumerate(zip(R_LIST, I_LED, V_LED, I_CHECK, SAFE))],
         [12 * mm, 20 * mm, 22 * mm, 22 * mm, 34 * mm, 22 * mm])]),
     KeepTogether([Paragraph("Observation Table 3 — Reverse test, 12 V through 1 kΩ (sample readings)", h2),
     tbl(["Part (reverse)", "V across part (V)", "Current (mA)", "Conclusion"],
         [["Zener 1N4733A", f"{VZ_REV:.2f}", f"{IZ_REV:.2f}", "Breakdown par clamp → zener"],
          ["1N4007", f"{VN_REV:.2f}", "≈ 0", "Pura supply across → normal diode"]],
         [34 * mm, 34 * mm, 26 * mm, 70 * mm]),
     Paragraph("Note: ye sample readings hain — apni lab ki actual readings file me likhein.", sub)]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph("Left: Si diode, red, green aur blue LED ke forward curves — har ek ka knee alag voltage par. Right: 5 V par red LED ka current vs series R; 150 Ω se neeche current 20 mA limit cross karta hai.", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"Check (R = 220 Ω): I = (5 − {V_LED[3]:.2f}) / 220 = <b>{I_CHECK[3]:.2f} mA</b>; measured {I_LED[3]:.2f} mA ✓", body),
     Paragraph(f"Design, 15 mA from 5 V: Vf (15 mA) = {VF_DES:.2f} V → R = (5 − {VF_DES:.2f}) / 0.015 = {R5:.1f} Ω → next standard (E12) <b>{R5S} Ω</b> → I = {I5 * 1e3:.1f} mA, P = {P5 * 1e3:.0f} mW", body),
     Paragraph(f"Design, 15 mA from 12 V: R = (12 − {VF_DES:.2f}) / 0.015 = {R12:.1f} Ω → <b>{R12S} Ω</b> → I = {I12 * 1e3:.1f} mA, P = I²R = {P12 * 1e3:.0f} mW (¼ W resistor OK)", body),
     Paragraph("Standard value hamesha <b>upar</b> wali lo, taaki current design se kam rahe.", body),
     Paragraph(f"Bina resistor (5 V, sirf ~1 Ω wiring): current 300 mA se upar — LED ki 20 mA rating se 15 guna zyada, LED turant kharab.", body),
     KeepTogether([Paragraph("Result", h2),
     Paragraph(f"1N4007, LED aur zener ki polarity pehchani gayi. DMM diode mode par Si diode ≈ {V_DMM_SI:.2f} V, red LED ≈ {V_DMM_RED:.2f} V forward, reverse me OL. Red LED ka Vf ≈ 2 V; 5 V supply ke liye <b>{R5S} Ω</b> aur 12 V ke liye <b>{R12S} Ω</b> resistor sahi hai. Reverse test me zener {VZ_REV:.2f} V par clamp hua (5V1 ±5% ke andar), jabki 1N4007 ke across pura {VN_REV:.0f} V aaya.", body)]),
     Paragraph("Precautions", h2),
     bl(["Common mistake: LED ko bina resistor supply / battery par lagana — LED jal jaati hai.",
         "Common mistake: LED ulti lagana — jalegi nahi (reverse me ~5 V se zyada lagne par kharab bhi ho sakti hai).",
         "Common mistake: zener ko forward me lagana — 5.1 V ki jagah ~0.7 V milta hai.",
         "Common mistake: DMM par zener reverse OL dekh kar use kharab maan lena — DMM ka test voltage ~3 V hi hai.",
         "Kai LEDs ko parallel me ek hi resistor se mat chalao; har LED ka apna resistor lagao. R hamesha supply OFF karke badlo."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>Diode par silver / black band kya batata hai?</b> — Cathode (−) side.",
         "<b>LED ka Vf Si diode se zyada kyun hota hai?</b> — LED material (GaAsP, InGaN) ka bandgap zyada hai; bandgap hi rang (wavelength) decide karta hai.",
         f"<b>5 V par red LED ke liye resistor?</b> — (5 − 2) / 15 mA ≈ 200 Ω → {R5S} Ω standard.",
         "<b>Zener reverse me kyun lagate hain?</b> — Breakdown region me current badalne par bhi voltage almost constant rehta hai.",
         "<b>Zener aur normal diode me farak kaise pata kare?</b> — Reverse me supply + resistor lagao: zener apne Vz par ruk jaata hai, normal diode ke across pura supply aata hai.",
         "<b>Blue LED kai multimeters par diode mode me kyun nahi jalti?</b> — Uska Vf ~3 V hai, jo DMM ke ~3 V test voltage ke barabar ya zyada hai."])])]

SimpleDocTemplate(f"{O}/Comp04_Diode_LED_Zener_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Components 04 - Diode, LED & Zener: Identification, Testing & LED Resistor").build(s)
print("ok")
