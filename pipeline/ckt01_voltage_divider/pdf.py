from common import (circuit, graph, T1, T2, R1, R2, R1M, R2M, K, KM, V_NL, VL, VBAT, V_BAT_A0, ADC_BAT, P_R1, P_R2, I_NL, RTH, V_10X, DROP_10X)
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





T10 = [r for r in T2 if r["rl"] == 10e3][0]
R2L = R2 * 10e3 / (R2 + 10e3)
s = [Paragraph("Basic Circuits 01: Voltage Divider — Formula, Verification &amp; Loading Effect", h1),
     Paragraph("EasyRGPV  •  RGPV BT-104 Basic Electrical &amp; Electronics  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("Do resistors se voltage divider banakar Vout = Vin × R2 / (R1 + R2) verify karna, aur output par load (RL) lagane se Vout kitna girta hai (loading effect) woh naapna.", body),
     Paragraph("Apparatus", h2),
     bl(["Variable DC regulated power supply 0–12 V, breadboard, connecting wires",
         "R1 = 10 kΩ, R2 = 4.7 kΩ (¼ W, ±5 %);  load resistors RL: 1 MΩ, 100 kΩ, 47 kΩ, 10 kΩ, 4.7 kΩ, 1 kΩ;  SPST switch",
         "Digital multimeter (DMM, input resistance ≈ 10 MΩ), DC milliammeter 0–2 mA"]),
     Paragraph("Theory", h2),
     Paragraph("R1 aur R2 series me hain, isliye dono me same current behta hai. KVL se Vin = I·R1 + I·R2.", body),
     bl(["<b>Current:</b> I = Vin / (R1 + R2)",
         "<b>Output:</b> Vout = I × R2 = Vin × R2 / (R1 + R2).  Ratio k = R2/(R1 + R2) sirf resistors par depend karta hai, Vin par nahi.",
         f"Is circuit me k = 4.7 / 14.7 = <b>{K:.4f}</b> → Vout hamesha Vin ka ~{K * 100:.0f} %.",
         "<b>Loading effect:</b> output par RL lagate hi woh R2 ke parallel aa jaata hai: R2' = R2·RL/(R2 + RL) &lt; R2, isliye Vout = Vin × R2'/(R1 + R2') ghat jaata hai.",
         f"<b>Thevenin view:</b> Vout node se divider ek source jaisa dikhta hai: Vth = Vin·k = {V_NL:.3f} V (12 V par), Rth = R1 ∥ R2 = {RTH / 1e3:.3f} kΩ. Load par Vout = Vth × RL/(Rth + RL), aur % drop = Rth/(Rth + RL) × 100.",
         f"<b>Thumb rule:</b> RL ≥ 10 × R2 rakho (yahan 47 kΩ → drop {DROP_10X:.1f} %); 1 % se kam drop ke liye RL ≈ 100 × Rth.",
         "<b>Uses:</b> sensor (LDR, NTC) ko ADC se padhna, battery voltage monitor, transistor biasing, op-amp ka reference, pot se volume control.",
         "<b>Kahan nahi:</b> power dene ke liye (motor, relay, LED) — output regulated nahi hai; wahan 7805 / LM317 / buck converter use karo."]),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=160 * mm, height=87.3 * mm),
                   Paragraph("Supply (+) → mA meter → R1 → Vout node → R2 → supply (−). Voltmeter Vout aur GND ke beech (R2 ke parallel). Switch S band karne par RL R2 ke parallel judta hai.", body)]),
     Paragraph("Procedure", h2),
     nl([f"DMM se R1 aur R2 ki actual value naapo (sample: R1 = {R1M / 1e3:.2f} kΩ, R2 = {R2M / 1e3:.2f} kΩ).",
         "Circuit diagram ke hisaab se connections karo; supply knob zero par, switch S open.",
         "Vin ko 2, 4, 6, 8, 10, 12 V par set karo; har step par I aur Vout note karo (Table 1).",
         "Vin = 12 V fix karo, S band karo, aur RL ko 1 MΩ se 1 kΩ tak badal kar Vout note karo (Table 2).",
         "Vout/Vin aur % drop calculate karke theory se compare karo; graphs plot karo."]),
     KeepTogether([Paragraph("Observation Table 1 — bina load, S open (sample readings)", h2),
     tbl(["S.No", "Vin (V)", "I (mA)", "Vout (V)", "Vout theory (V)", "Error %", "Vout/Vin"],
         [[k + 1, r["vin"], f"{r['i']:.3f}", f"{r['vout']:.3f}", f"{r['vth']:.3f}", f"{r['err']:.2f}", f"{r['ratio']:.4f}"] for k, r in enumerate(T1)],
         [12 * mm, 18 * mm, 20 * mm, 22 * mm, 30 * mm, 20 * mm, 22 * mm])]),
     KeepTogether([Paragraph(f"Observation Table 2 — loading effect, Vin = {VL:g} V (sample readings)", h2),
     tbl(["S.No", "RL", "R2 ∥ RL (kΩ)", "Vout theory (V)", "Vout reading (V)", "Drop %"],
         [[k + 1, r["name"], f"{(R2 if r['rl'] is None else R2 * r['rl'] / (R2 + r['rl'])) / 1e3:.3f}", f"{r['vout']:.3f}", f"{r['vmeas']:.3f}", f"{r['drop']:.1f}"] for k, r in enumerate(T2)],
         [12 * mm, 22 * mm, 28 * mm, 30 * mm, 30 * mm, 18 * mm]),
     Paragraph("Note: ye sample readings hain — practical file me apni lab ki actual readings likhein. Reading column measured R1, R2 se nikala gaya hai, isliye theory (nominal 10k, 4.7k) se ~0.4 % alag hai.", sub)]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph(f"Left: Vout vs Vin — origin se seedhi line, slope = k ≈ {K:.3f}. Right: Vin = 12 V par Vout vs RL (log scale) — RL bada ho to Vout ≈ {V_NL:.2f} V, RL R2 ke paas aate hi tezi se girta hai.", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"Theory: Vout = 12 × 4.7 / (10 + 4.7) = <b>{V_NL:.3f} V</b>;  reading = {T1[-1]['vout']:.3f} V → % error = {T1[-1]['err']:.2f} %", body),
     Paragraph(f"Current: I = 12 / 14.7 kΩ = <b>{I_NL * 1e3:.3f} mA</b>;  P(R1) = {P_R1 * 1e3:.2f} mW, P(R2) = {P_R2 * 1e3:.2f} mW (¼ W resistor kaafi)", body),
     Paragraph(f"RL = 10 kΩ: R2 ∥ RL = 4.7 × 10 / 14.7 = {R2L / 1e3:.3f} kΩ → Vout = 12 × {R2L / 1e3:.3f} / (10 + {R2L / 1e3:.3f}) = <b>{T10['vout']:.3f} V</b> (drop {T10['drop']:.1f} %)", body),
     Paragraph(f"Thevenin check: Rth = 10 ∥ 4.7 = {RTH / 1e3:.3f} kΩ → Vout = {V_NL:.3f} × 10 / ({RTH / 1e3:.3f} + 10) = {T10['vout']:.3f} V ✓", body),
     Paragraph(f"Design use: 12.6 V battery → Vout = 12.6 × {K:.4f} = <b>{V_BAT_A0:.3f} V</b> (&lt; 5 V) → Arduino ADC = {V_BAT_A0:.3f}/5 × 1023 = <b>{ADC_BAT}</b>", body),
     KeepTogether([Paragraph("Result", h2),
     Paragraph(f"Bina load Vout/Vin ratio sabhi readings me {T1[0]['ratio']:.3f} (constant) aaya, jo theory {K:.3f} ke bahut paas hai — formula verify hua. Load lagane par Vout gira: 100 kΩ par {T2[2]['drop']:.1f} %, 10 kΩ par {T10['drop']:.1f} %, 1 kΩ par {T2[-1]['drop']:.1f} %. Isliye divider ko high-resistance load (ADC, op-amp input, meter) ke saath hi use karna chahiye.", body)]),
     Paragraph("Precautions", h2),
     bl(["Common mistake: divider se motor / relay / LED chalana — load current se output gir jaata hai; regulator use karo.",
         "Common mistake: R1 aur R2 ulta lagana — Vout usi resistor ke across hai jo formula ke numerator me hai (R2).",
         "Bahut chhote R se current aur heat zyada; bahut bade (MΩ) R par voltmeter (10 MΩ) khud load ban jaata hai.",
         "Voltmeter parallel me, ammeter series me; supply zero se dheere badhao.",
         "Colour code ke bajaye DMM se R naap kar theory calculate karo; loose breadboard contacts check karo."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>Voltage divider ka formula?</b> — Vout = Vin × R2 / (R1 + R2).",
         "<b>Kis law par based hai?</b> — Ohm's law aur KVL; series me current same rehta hai.",
         "<b>Loading effect kya hai?</b> — Output par load R2 ke parallel aakar effective R aur Vout dono ghata deta hai.",
         "<b>Load kitna bada hona chahiye?</b> — Kam se kam 10 × R2 (better 100 × Rth).",
         "<b>Divider ka Thevenin equivalent?</b> — Vth = Vin·R2/(R1 + R2), Rth = R1 ∥ R2.",
         "<b>Divider ko power supply kyun nahi maante?</b> — Output load ke saath badalta hai (regulation nahi), aur R1 me power waste hoti hai.",
         "<b>Potentiometer kya hai?</b> — Adjustable voltage divider: wiper ki position se R1 aur R2 ka ratio badalta hai."])])]

SimpleDocTemplate(f"{O}/Ckt01_Voltage_Divider_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Basic Circuits 01 - Voltage Divider").build(s)
print("ok")
