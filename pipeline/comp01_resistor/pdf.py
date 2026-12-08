from common import (circuit, graph, decode, fmt_r, short_name, SAMPLES, NOM, MEAS, ERR, IPW, R_NOM, R_ACT,
                    V_PTS, I_MA, P_VI, P_FORM, R_CALC, V_QW, V_HW, P12, P_SAFE, CHOSEN, GOLD_EX)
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

def bl(items): return ListFlowable([Paragraph(t, body) for t in items], bulletType="bullet", leftIndent=14)
def nl(items): return ListFlowable([Paragraph(t, body) for t in items], bulletType="1", leftIndent=16)

def tbl(head, rows, cw):
    t = Table([head] + rows, colWidths=cw)
    t.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), "DV"), ("FONTNAME", (0, 0), (-1, 0), "DVB"), ("FONTNAME", (-1, 1), (-1, -1), "DVB"),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#FDE8D7")), ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                           ("ALIGN", (0, 0), (-1, -1), "CENTER"), ("FONTSIZE", (0, 0), (-1, -1), 9)]))
    return t

CC = [["Black", "0", "×1", "—"], ["Brown", "1", "×10", "±1%"], ["Red", "2", "×100", "±2%"], ["Orange", "3", "×1k", "—"],
      ["Yellow", "4", "×10k", "—"], ["Green", "5", "×100k", "±0.5%"], ["Blue", "6", "×1M", "±0.25%"], ["Violet", "7", "×10M", "±0.1%"],
      ["Grey", "8", "×100M", "±0.05%"], ["White", "9", "×1G", "—"], ["Gold", "—", "×0.1", "±5%"], ["Silver", "—", "×0.01", "±10%"]]
i47 = 3; r47, t47 = NOM[i47]
gr, gt = decode(GOLD_EX)
s = [Paragraph("Electronic Components 01: Resistor — Colour Code &amp; Power Rating", h1),
     Paragraph("EasyRGPV  •  RGPV BT-104 Basic Electrical &amp; Electronics ke liye useful  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("Colour code se resistor ki value aur tolerance padhna, digital multimeter se verify karna, aur ek resistor me power dissipation naap kar sahi power rating chunna.", body),
     Paragraph("Apparatus", h2),
     bl(["Carbon film resistors: 220 Ω, 470 Ω, 1 kΩ, 4.7 kΩ, 10 kΩ (4-band, ±5%) aur 1.2 kΩ (5-band, ±1%)",
         "Digital multimeter (Ω, DC V, DC mA)", "Variable DC power supply 0–12 V", "470 Ω, ½ W resistor (power test ke liye)", "Breadboard, connecting wires"]),
     Paragraph("Theory", h2),
     Paragraph("Resistor current ka flow limit karta hai (V = I R). Chhote resistors par value number ki jagah rangon ki bands se likhi hoti hai (IEC 60062 colour code).", body),
     bl(["<b>4-band:</b> 1st digit, 2nd digit, multiplier, tolerance. <b>5-band:</b> 3 digits, multiplier, tolerance (precision resistors).",
         "Tolerance band (gold/silver/brown) baaki bands se thoda door, <b>right side</b> par hota hai — padhai hamesha left se.",
         "Nominal value ± tolerance = allowed range. Measured value is range me ho to resistor theek hai.",
         "<b>Power:</b> P = V × I = I²R = V²/R. Ye energy heat ban kar nikalti hai.",
         "<b>Power rating</b> (⅛, ¼, ½, 1, 2 W …) = body itni heat lagataar safely nikaal sakti hai. Badi body = zyada rating.",
         "<b>Design rule:</b> rating ≥ 2 × actual dissipation (garmi aur value drift se bachne ke liye)."]),
     KeepTogether([Paragraph("Colour Code Table", h2),
                   tbl(["Colour", "Digit", "Multiplier", "Tolerance"] * 2, [a + b for a, b in zip(CC[:6], CC[6:])], [22 * mm, 14 * mm, 20 * mm, 22 * mm] * 2),
                   Paragraph("Yaad rakhne ki line: <b>B B ROY of Great Britain had a Very Good Wife</b> (Black, Brown, Red, Orange, Yellow, Green, Blue, Violet, Grey, White).", sub)]),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=160 * mm, height=81.5 * mm),
                   Paragraph("Part A: resistor body — gold band right, bands left se: Yellow (4), Violet (7), Brown (×10) = 470 Ω ±5%. Part B: DC supply → milliammeter (series) → 470 Ω ½ W resistor; voltmeter resistor ke across (parallel).", body)]),
     Paragraph("Procedure", h2),
     nl(["Resistor ko aise pakdo ki gold/silver band right side me ho. Bands left se padh kar nominal value aur tolerance likho.",
         "Allowed range nikaalo: R(1 − tol%) se R(1 + tol%).",
         "DMM ko Ω range par rakho, probes short karke zero check karo. Resistor ko circuit/board se alag rakh kar naapo; ungliyaan probe tips se door.",
         "% error = (measured − nominal) / nominal × 100 nikaalo aur tolerance se compare karo.",
         "Part B: circuit jodo. Supply 2 V se 12 V tak 2 V steps me badhao; har step par V aur I note karo.",
         "P = V × I aur V²/R nikaalo; ¼ W aur ½ W limit se compare karo. Supply zero karke OFF."]),
     KeepTogether([Paragraph("Observation Table 1 — Colour code vs multimeter (sample readings)", h2),
     tbl(["S.No", "Bands", "Nominal", "Tolerance", "Measured", "% error"],
         [[k + 1, short_name(b), fmt_r(r), f"±{t:g}%", fmt_r(mv), f"{e:+.2f}%"] for k, (b, (r, t), mv, e) in enumerate(zip(SAMPLES, NOM, MEAS, ERR))],
         [11 * mm, 56 * mm, 22 * mm, 22 * mm, 26 * mm, 22 * mm])]),
     KeepTogether([Paragraph(f"Observation Table 2 — Power test, {fmt_r(R_NOM)} ½ W resistor (sample readings)", h2),
     tbl(["S.No", "V (V)", "I (mA)", "P = V × I (mW)", "V²/R (mW), R = 470 Ω"],
         [[j + 1, f"{v:g}", f"{i:.2f}", f"{p:.1f}", f"{q:.1f}"] for j, (v, i, p, q) in enumerate(zip(V_PTS, I_MA, P_VI, P_FORM))],
         [12 * mm, 20 * mm, 24 * mm, 34 * mm, 44 * mm]),
     Paragraph("Note: ye sample readings hain — apni lab ki actual readings file me likhein.", sub)]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph(f"Left: har resistor ki % error, green box = tolerance window. Right: P vs V parabola (P ∝ V²); ¼ W line ~{V_QW:g} V par cross hoti hai.", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"Yellow-Violet-Red-Gold = 47 × 100 = <b>{fmt_r(r47)} ±{t47:g}%</b>, range {r47 * (1 - t47 / 100):.0f} – {r47 * (1 + t47 / 100):.0f} Ω", body),
     Paragraph(f"% error = ({MEAS[i47]:g} − {r47:g}) / {r47:g} × 100 = <b>{ERR[i47]:+.2f}%</b> (±{t47:g}% ke andar)", body),
     Paragraph(f"Part B: R = V / I = 12 V / {I_MA[-1]} mA = <b>{12 / (I_MA[-1] * 1e-3):.1f} Ω</b> (470 Ω ±5% ke andar; sab readings ka average {R_CALC:g} Ω)", body),
     Paragraph(f"P (12 V) = V × I = 12 × {I_MA[-1]} mA = <b>{P12:g} mW</b> &gt; 250 mW → ¼ W resistor overload", body),
     Paragraph(f"¼ W limit voltage = √(P × R) = √(0.25 × 470) = <b>{V_QW:g} V</b>;  ½ W limit = √(0.5 × 470) = {V_HW:g} V", body),
     Paragraph(f"Safe rating ≥ 2 × {P12:g} mW = {P_SAFE:.0f} mW → standard rating <b>{CHOSEN / 1000:g} W</b>", body),
     Paragraph("Result", h2),
     Paragraph(f"Sabhi resistors ki measured value apni tolerance ke andar mili (max error {max(abs(e) for e in ERR):.2f}%). 470 Ω resistor 12 V par ~{P12:.0f} mW dissipate karta hai: ¼ W rating {V_QW:g} V ke upar cross ho jaati hai, ½ W minimum hai, aur 2× rule se {CHOSEN / 1000:g} W resistor sahi choice hai.", body),
     Paragraph("Precautions", h2),
     bl(["Common mistake: bands ulte padhna — tolerance (gold/silver) band hamesha right side.",
         "Common mistake: circuit me lage resistor ko ya power ON me Ω naapna — parallel paths se galat reading, meter damage ho sakta hai.",
         "Common mistake: dono probe tips ungliyon se pakadna — high value (10 kΩ+) par body resistance parallel aa kar reading kam kar deta hai.",
         "Common mistake: sirf value dekh kar resistor lagana, watt nahi — overload me resistor garam ho kar value drift / jal sakta hai.",
         "DMM range value se thoda upar rakho; power test me supply dheere badhao aur resistor ko chhoo kar mat dekho (garam hota hai)."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl([f"<b>3rd band gold ho to?</b> — Multiplier ×0.1. Green-Blue-Gold-Gold = {fmt_r(gr)} ±{gt:g}%.",
         "<b>4-band aur 5-band me farak?</b> — 5-band me 3 significant digits, zyada precise (±1%, ±2%).",
         "<b>Power rating kis par depend karti hai?</b> — Body size, material aur cooling par; badi body zyada heat nikaalti hai.",
         "<b>Tolerance kya hai?</b> — Nominal value se allowed maximum deviation, % me.",
         "<b>E12 series kya hai?</b> — Standard values ka set: 10, 12, 15, 18, 22, 27, 33, 39, 47, 56, 68, 82 (× power of 10), ±10% ke liye banayi gayi.",
         "<b>Temperature coefficient?</b> — Temperature badalne par resistance kitna badalta hai (ppm/°C); carbon film me negative hota hai."])])]

SimpleDocTemplate(f"{O}/Comp01_Resistor_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Components 01 - Resistor Colour Code & Power Rating").build(s)
print("ok")
