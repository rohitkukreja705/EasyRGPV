from common import (circuit, graph, LINE, LOAD, ADJ, V_DROP, V_NL, V_FL, LOAD_REG, V8, V20, LINE_REG_MV, R12, R20, TJ12, TJ20,
                    P_OUT12, P_IN12, EFF12, R1, VREF, IADJ, I_R1, R2_FOR_5V, IQ, THETA_JA, VIN_C)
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
circuit(f"{O}/circuit_light.png", fg=(20, 30, 50), accent=(200, 70, 10), bg=(255, 255, 255, 255), meter_c=(31, 111, 209))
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



COMPARE = [["Output", "Fixed +5 V (4.8–5.2 V)", "1.25 V se 37 V tak adjustable"],
           ["Pins (front view)", "1 IN, 2 GND, 3 OUT", "1 ADJ, 2 OUT, 3 IN"],
           ["Max current", "1 A (heatsink ke saath)", "1.5 A"],
           ["Dropout", "≈ 2 V", "≈ 2–3 V (Vin ≥ Vout + 3 V rakho)"],
           ["Capacitors", "Cin 0.33 µF, Cout 0.1 µF", "Cin 0.1 µF, Cout 1 µF"],
           ["Ground pin current", "≈ 5 mA (quiescent)", "Iadj ≈ 50 µA"]]
FAMILY = [["7805 / 7809 / 7812", "+5 / +9 / +12 V fixed"], ["7905 / 7912", "−5 / −12 V fixed (79xx: pins GND-IN-OUT)"],
          ["LM317", "+1.25 … +37 V adjustable"], ["LM337", "negative adjustable"], ["AMS1117-3.3", "3.3 V LDO (dropout ~1.1 V), ESP32 boards"]]
s = [Paragraph("Electronic Components 10: Voltage Regulators — 7805 (fixed 5 V) &amp; LM317 (adjustable)", h1),
     Paragraph("EasyRGPV  •  RGPV BT-104 Basic Electrical &amp; Electronics ke liye useful  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("7805 fixed regulator ki line regulation, load regulation aur dropout voltage naapna; power dissipation aur efficiency nikalna; aur LM317 adjustable regulator me R2 badal kar Vout = 1.25 (1 + R2/R1) verify karna.", body),
     Paragraph("Apparatus", h2),
     bl(["IC 7805 aur LM317 (TO-220 package), heatsink, breadboard", "Variable DC power supply 0–20 V",
         "Capacitors: 0.33 µF, 0.1 µF, 0.1 µF, 1 µF", "Resistors: 240 Ω (R1), 2 kΩ potentiometer (R2), load resistors 220 Ω, 100 Ω, 47 Ω, 22 Ω (2 W)",
         "Digital multimeter (4½ digit) × 2, wires"]),
     Paragraph("Theory", h2),
     Paragraph("Voltage regulator input voltage ya load badalne par bhi output voltage ko constant rakhta hai. 7805 aur LM317 <b>linear regulators</b> hain: andar ek series pass transistor, ek reference voltage aur ek error amplifier hota hai. Error amplifier output ko reference se compare karke pass transistor ko itna kholta/band karta hai ki output fix rahe. Extra voltage (Vin − Vout) transistor par girta hai aur <b>heat</b> banta hai.", body),
     bl(["<b>7805:</b> 78xx series (positive, fixed). '05' = 5 V. Output 4.8–5.2 V, 1 A tak. Vin kam se kam ≈ Vout + 2 V = 7 V; max 35 V.",
         "<b>Dropout voltage:</b> regulate karne ke liye Vin aur Vout ka minimum farak. Isse kam input par output Vin − Vdrop ho jaata hai.",
         "<b>Power dissipation:</b> P = (Vin − Vout) × IL + Vin × Iq. Junction temperature Tj = Ta + P × θJA (TO-220 bina heatsink θJA ≈ 65 °C/W). Tj ~150 °C par thermal shutdown.",
         f"<b>LM317:</b> OUT aur ADJ pin ke beech hamesha Vref = {VREF} V rakhta hai. R1 me current = 1.25 / R1; wahi current (aur Iadj ≈ 50 µA) R2 se GND jaata hai. Isliye <b>Vout = 1.25 (1 + R2/R1) + Iadj × R2</b>.",
         f"R1 = 240 Ω kyun? 1.25 / 240 = {I_R1 * 1e3:.1f} mA — LM317 ka minimum load current (≈ 3.5 mA typ., 10 mA max) chip khud R1 se le leta hai, output khula ho tab bhi.",
         "<b>Line regulation</b> = input badalne par output ka change; <b>load regulation</b> = (V<sub>NL</sub> − V<sub>FL</sub>) / V<sub>FL</sub> × 100 %."]),
     KeepTogether([Paragraph("7805 vs LM317", h2),
                   tbl(["", "7805", "LM317"], [[Paragraph(c, cell) for c in r] for r in COMPARE], [34 * mm, 60 * mm, 66 * mm])]),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=160 * mm, height=87.3 * mm),
                   Paragraph("7805: Vin → pin 1, pin 2 → GND, pin 3 → Vout. 0.33 µF input par aur 0.1 µF output par, IC ke paas. LM317: Vin → pin 3, pin 2 → Vout, R1 = 240 Ω pin 2 se pin 1 (ADJ), R2 (2 kΩ pot) ADJ se GND. 0.1 µF input, 1 µF output.", body)]),
     Paragraph("Procedure", h2),
     nl(["Supply OFF karke 7805 circuit banao, heatsink lagao, output par RL = 47 Ω aur DMM.",
         "Part A (line regulation): Vin ko 5, 6, 6.5, 7, 9, 12, 15, 20 V par set karo aur har baar Vout note karo.",
         "Part B (load regulation): Vin = 12 V fix rakho. RL = khula, 220, 100, 47, 22 Ω lagao aur Vout note karo.",
         "Part C (LM317): Vin = 15 V. Supply OFF karke DMM se R2 ko 0, 240, 470, 720, 1000, 1500, 2000 Ω par set karo, circuit me lagao aur Vout naapo.",
         "Har set ke liye formula value calculate karke compare karo."]),
     KeepTogether([Paragraph("Observation Table 1 — 7805 line regulation, RL = 47 Ω (sample readings)", h2),
     tbl(["S.No", "Vin (V)", "Vout (V)", "IL (mA)", "Pd (W)", "Regulating?"],
         [[k + 1, f"{r['vin']:g}", f"{r['vo']:.3f}", f"{r['il'] * 1e3:.0f}", f"{r['pd']:.2f}", r["reg"]] for k, r in enumerate(LINE)],
         [14 * mm, 22 * mm, 24 * mm, 22 * mm, 22 * mm, 34 * mm])]),
     KeepTogether([Paragraph("Observation Table 2 — 7805 load regulation, Vin = 12 V (sample readings)", h2),
     tbl(["S.No", "RL (Ω)", "IL (mA)", "Vout (V)"],
         [[k + 1, "khula (∞)" if r["rl"] is None else f"{r['rl']:g}", f"{r['il'] * 1e3:.0f}", f"{r['vo']:.3f}"] for k, r in enumerate(LOAD)],
         [14 * mm, 30 * mm, 26 * mm, 26 * mm])]),
     KeepTogether([Paragraph(f"Observation Table 3 — LM317, R1 = 240 Ω, Vin = {VIN_C:g} V (sample readings)", h2),
     tbl(["S.No", "R2 (Ω)", "1.25(1 + R2/R1) (V)", "Measured Vout (V)"],
         [[k + 1, f"{r['r2']:g}", f"{r['ideal']:.2f}", f"{r['vo']:.2f}"] for k, r in enumerate(ADJ)], [14 * mm, 24 * mm, 44 * mm, 36 * mm]),
     Paragraph("Note: ye sample readings hain — apni lab ki actual readings file me likhein. Measured Vout formula se thoda zyada hai kyunki Iadj (≈ 50 µA) bhi R2 se behta hai; Vref chip-to-chip 1.20–1.30 V ho sakta hai.", sub)]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph(f"Left: 7805 ka Vout vs Vin — ~7 V tak dropout (Vout = Vin − {V_DROP} V), uske baad flat ≈ 5.02 V. Right: LM317 ka Vout vs R2 — seedhi line, R2 = 720 Ω par 5 V.", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"Line regulation (9 → 20 V) = {V20:.3f} − {V8:.3f} = <b>{LINE_REG_MV:.0f} mV</b> (11 V input change par)", body),
     Paragraph(f"Load regulation = ({V_NL:.3f} − {V_FL:.3f}) / {V_FL:.3f} × 100 = <b>{LOAD_REG:.2f} %</b>", body),
     Paragraph(f"Power @ 12 V, RL 47 Ω: Pd = (12 − {R12['vo']:.3f}) × {R12['il']:.4f} + 12 × {IQ * 1e3:g} mA = <b>{R12['pd']:.2f} W</b> → Tj ≈ 25 + {R12['pd']:.2f} × {THETA_JA:g} = {TJ12:.0f} °C", body),
     Paragraph(f"Power @ 20 V: Pd = <b>{R20['pd']:.2f} W</b> → Tj ≈ {TJ20:.0f} °C bina heatsink — heatsink zaroori", body),
     Paragraph(f"Efficiency @ 12 V = Pout / Pin = {P_OUT12:.3f} / {P_IN12:.3f} = <b>{EFF12:.0f} %</b> (≈ Vout / Vin)", body),
     Paragraph(f"LM317 ke liye 5 V: R2 = R1 (Vout/1.25 − 1) = 240 × (4 − 1) = <b>{R2_FOR_5V:.0f} Ω</b>; Iadj ke saath 1.25 × 4 + 50 µA × 720 Ω = {ADJ[3]['vo']:.2f} V", body),
     KeepTogether([Paragraph("Result", h2),
     Paragraph(f"7805 ne Vin = 7 V se 20 V tak output ≈ 5.02 V constant rakha (line change {LINE_REG_MV:.0f} mV, load regulation {LOAD_REG:.2f} %). 7 V se kam input par regulator dropout me gaya (dropout ≈ {V_DROP} V). 20 V input par {R20['pd']:.2f} W heat bani. LM317 ka output R2 ke saath 1.25 V se 11.77 V tak badla aur formula 1.25 (1 + R2/R1) se match hua.", body)]),
     Paragraph("Precautions", h2),
     bl(["Common mistake: 7805 aur LM317 ke pins same samajhna — 7805: IN-GND-OUT, LM317: ADJ-OUT-IN (front view). 79xx ka pinout bhi alag hai.",
         "Common mistake: 7805 ko sirf 5–6 V dena — kam se kam ~7 V chahiye.",
         "1 W se zyada dissipation ho to heatsink lagao; 7805 ka tab GND hai, LM317 ka tab OUT hai — dono ko ek hi heatsink par bina insulation mat lagao.",
         "Input/output capacitors IC ke paas lagao, warna regulator oscillate kar sakta hai.",
         "LM317 me R1 bada (jaise 10 kΩ) mat lagao — minimum load current poora nahi hoga aur output upar chala jaayega."]),
     KeepTogether([Paragraph("Regulator family (quick reference)", h2),
                   tbl(["IC", "Output"], [[Paragraph(c, cell) for c in r] for r in FAMILY], [44 * mm, 110 * mm])]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>7805 me 78 aur 05 ka matlab?</b> — 78 = positive fixed regulator series, 05 = 5 V output.",
         "<b>Dropout voltage kya hai?</b> — Regulation ke liye Vin − Vout ka minimum farak; 7805 me ≈ 2 V.",
         "<b>LM317 ka output formula?</b> — Vout = 1.25 (1 + R2/R1) + Iadj·R2.",
         "<b>R1 = 240 Ω hi kyun?</b> — 1.25/240 ≈ 5.2 mA minimum load current dene ke liye.",
         "<b>−5 V ke liye kaun sa IC?</b> — 7905 (79xx series) ya adjustable LM337.",
         "<b>Linear regulator ki kami?</b> — Efficiency ≈ Vout/Vin, baaki power heat; zyada farak par SMPS (buck converter) better.",
         "<b>Line aur load regulation me farak?</b> — Line: input badalne par output change; load: load current badalne par output change."])])]

SimpleDocTemplate(f"{O}/Comp10_Voltage_Regulators_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Components 10 - Voltage Regulators 7805 and LM317").build(s)
print("ok")
