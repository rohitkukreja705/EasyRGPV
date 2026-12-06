from common import (circuit, graph, VSA, VZ_M, IZ_M, NA, VF, IF_M, KA, VZ_KNEE, P1, P2, RZ_M, RA, RS, VIN, VO_L, IZ_L, LA, LB,
                    LINE_REG, LINE_PCT, RL_LINE, VIN_LOAD, RLS, VO_D, IL_D, IZ_D, V_NL, V_FL, FL, LOAD_PCT, IS_12, RL_MIN, PZ_MAX, PRS_MAX)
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
graph(f"{O}/graph_reg_light.png", dark=False, which="reg")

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

s = [Paragraph("Experiment 11: Zener Diode Characteristics &amp; Voltage Regulator", h1),
     Paragraph("RGPV BT-104 Basic Electrical &amp; Electronics Engineering Lab  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("Zener diode ki forward aur reverse V-I characteristics plot karna, breakdown (Zener) voltage aur dynamic resistance nikaalna, aur Zener diode ko shunt voltage regulator ki tarah use karke line regulation aur load regulation nikaalna.", body),
     Paragraph("Apparatus", h2),
     bl(["Zener diode 1N4733A (VZ = 5.1 V ±5 %, 1 W)", f"Resistor {RA / 1000:.0f} kΩ (V-I ke liye current limit)", f"Series resistor RS = {RS:.0f} Ω, 1 W (regulator)",
         "Load: decade resistance box / rheostat (120 Ω – 2 kΩ)", "Variable DC regulated supply 0–15 V", "2 digital multimeters (mA + voltmeter), breadboard, connecting wires"]),
     Paragraph("Theory", h2),
     Paragraph("Zener diode ek <b>heavily doped</b> PN junction diode hai jise reverse breakdown region me kaam karne ke liye design kiya jaata hai. Heavy doping ki wajah se depletion layer bahut patli hoti hai aur breakdown ek sharp, fixed voltage VZ par hota hai.", body),
     bl(["<b>Forward bias:</b> normal Si diode jaisa — ~0.7 V ke baad conduct.",
         "<b>Reverse bias:</b> VZ se pehle sirf leakage (µA se kam). VZ par breakdown — current tezi se badhta hai, par voltage lagbhag VZ par hi rehta hai.",
         "<b>Zener breakdown</b> (VZ &lt; ~5 V): strong electric field covalent bonds tod deta hai. <b>Avalanche</b> (VZ &gt; ~6 V): carriers collision se aur carriers banate hain. 5–6 V zener me dono mechanisms hote hain.",
         "<b>Dynamic (zener) resistance</b> rz = ΔVZ / ΔIZ — breakdown region me curve ka slope (ideal = 0).",
         "<b>Shunt regulator:</b> RS series me, zener load ke parallel. IS = (Vin − VZ) / RS = IZ + IL. Vin badhe ya load ghate to extra current zener le leta hai, aur Vo ≈ VZ rehta hai — jab tak IZ &gt; IZK (~1 mA).",
         "<b>Line regulation</b> = ΔVo / ΔVin (load fixed).  <b>Load regulation</b> = (VNL − VFL) / VFL × 100 % (Vin fixed).",
         "RL(min) = VZ / (IS − IZK) — isse chhota load lagaya to zener OFF ho jaata hai."]),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=170 * mm, height=69.6 * mm),
                   Paragraph("(a) V-I: zener ka cathode (mudi hui patti) supply ke + se, 1 kΩ series me, mA meter series me aur voltmeter zener ke across. (b) Regulator: RS series me; zener aur RL parallel; mA meter load current IL ke liye, voltmeter output Vo ke liye.", body)]),
     Paragraph("Procedure", h2),
     Paragraph("<b>Part A — V-I characteristics</b>", body),
     nl(["Circuit (a) jodo; supply zero par.", "Supply 0 se 1 V steps me badhao; 4.5 V ke baad 0.5 V ya chhote steps (knee yahin aata hai).",
         "Har step par VZ aur IZ note karo; IZ ~10 mA par ruk jao.", "Forward ke liye zener ulta lagao aur VF = 0 se 0.7 V tak IF note karo."]),
     Paragraph("<b>Part B — Voltage regulator</b>", body),
     nl([f"Circuit (b) jodo. <b>Line regulation:</b> RL = {RL_LINE / 1000:.0f} kΩ fix, Vin = 6 se 15 V tak badhao, har step par Vo note karo.",
         f"<b>Load regulation:</b> Vin = {VIN_LOAD:.0f} V fix, RL ko open se 120 Ω tak ghatao; har step par IL aur Vo note karo.", "Supply zero karke OFF karo."]),
     KeepTogether([Paragraph("Observation Table — Part A (sample readings)", h2),
     Paragraph("<b>Reverse bias</b> (supply through 1 kΩ)", body), Spacer(1, 4),
     tbl(["S.No", "Supply (V)", "VZ (V)", "IZ (mA)"], [[k + 1, f"{VSA[k]:g}", f"{VZ_M[k]:.2f}", f"{IZ_M[k]:.2f}"] for k in range(NA)],
         [16 * mm, 28 * mm, 28 * mm, 28 * mm]),
     Spacer(1, 6), Paragraph("<b>Forward bias</b>", body), Spacer(1, 4),
     tbl(["S.No", "VF (V)", "IF (mA)"], [[k + 1, f"{VF[k]:g}", f"{IF_M[k]:.2f}"] for k in range(len(VF))], [16 * mm, 28 * mm, 28 * mm])]),
     KeepTogether([Paragraph("Observation Table — Part B (sample readings)", h2),
     Paragraph(f"<b>Line regulation</b> (RL = {RL_LINE / 1000:.0f} kΩ)", body), Spacer(1, 4),
     tbl(["S.No", "Vin (V)", "IZ (mA, calc.)", "Vo (V)"], [[k + 1, VIN[k], f"{IZ_L[k]:.1f}", f"{VO_L[k]:.2f}"] for k in range(len(VIN))],
         [16 * mm, 24 * mm, 30 * mm, 24 * mm]),
     Spacer(1, 6), Paragraph(f"<b>Load regulation</b> (Vin = {VIN_LOAD:.0f} V)", body), Spacer(1, 4),
     tbl(["S.No", "RL (Ω)", "IL (mA)", "IZ (mA, calc.)", "Vo (V)"],
         [[k + 1, "open" if RLS[k] is None else RLS[k], f"{IL_D[k]:.1f}", f"{IZ_D[k]:.1f}", f"{VO_D[k]:.2f}"] for k in range(len(RLS))],
         [16 * mm, 22 * mm, 22 * mm, 30 * mm, 22 * mm]),
     Paragraph("Note: ye sample readings hain — apni lab ki actual readings file me likhein. IZ = (Vin − Vo)/RS − IL se calculate hota hai.", sub)]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=76.5 * mm),
                   Image(f"{O}/graph_reg_light.png", width=170 * mm, height=76.5 * mm),
                   Paragraph("V-I: reverse side par ~4.9 V ke baad lagbhag vertical line (breakdown). Line regulation graph 8 V ke baad lagbhag flat; load regulation graph 220 Ω tak flat, 120 Ω par Vo gir jaata hai.", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"Breakdown voltage (IZ ≈ 1 mA par): VZ ≈ <b>{VZ_KNEE} V</b>;  IZ = {IZ_M[-1]:.2f} mA par VZ = <b>{VZ_M[-1]} V</b> (5.1 V ±5 % = 4.85–5.36 V ke andar)", body),
     Paragraph(f"Zener resistance: rz = ({VZ_M[P2]} − {VZ_M[P1]}) / (({IZ_M[P2]:.2f} − {IZ_M[P1]:.2f}) × 10⁻³) ≈ <b>{RZ_M} Ω</b>", body),
     Paragraph(f"Line regulation = ({VO_L[LB]:.2f} − {VO_L[LA]:.2f}) / ({VIN[LB]} − {VIN[LA]}) = <b>{LINE_REG} mV/V</b>  (Vo me sirf {LINE_PCT} % badlaav)", body),
     Paragraph(f"Load regulation = ({V_NL:.2f} − {V_FL:.2f}) / {V_FL:.2f} × 100 = <b>{LOAD_PCT} %</b>  (full load RL = {RLS[FL]} Ω, IL = {IL_D[FL]:.1f} mA)", body),
     Paragraph(f"IS (Vin = 12 V) = (12 − {V_NL:.2f}) / {RS:.0f} = {IS_12:.1f} mA;  RL(min) = {V_FL:.2f} / (({IS_12:.1f} − 1) × 10⁻³) ≈ <b>{RL_MIN} Ω</b>", body),
     Paragraph(f"Power check: PZ(max) ≈ {PZ_MAX:.2f} W (&lt; 1 W),  P(RS) max ≈ {PRS_MAX:.2f} W → 1 W resistor.", body),
     Paragraph("Result", h2),
     Paragraph(f"Zener diode 1N4733A ki V-I characteristics plot ki gayi. Breakdown ≈ {VZ_KNEE} V se shuru, 10 mA par VZ = {VZ_M[-1]} V, rz ≈ {RZ_M} Ω. Regulator ki line regulation {LINE_REG} mV/V aur load regulation {LOAD_PCT} % mili. RL &lt; ~{RL_MIN} Ω par regulation khatam ho jaata hai.", body),
     Paragraph("Precautions", h2),
     bl(["Zener ko kabhi bina series resistor ke supply par na lagayein.", "RS aur zener ki power rating check karein (P = I²R, PZ = VZ·IZ).",
         "Common mistake: zener ko forward me lagakar regulator banana — output sirf ~0.7 V aata hai.",
         "Common mistake: RL bahut chhota — IL &gt; IS − IZK hote hi zener OFF, regulation khatam.",
         "Common mistake: knee ke paas bade steps lena — breakdown point miss ho jaata hai.", "Readings jaldi lein; zener garam hone par VZ thoda badalta hai."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>Zener aur normal diode me farak?</b> — Zener heavily doped hai, breakdown sharp aur fixed VZ par; ise reverse breakdown me hi use karte hain.",
         "<b>Zener aur avalanche breakdown?</b> — Zener: strong field se bond tootna (&lt; 5 V, −ve temp. coefficient). Avalanche: collision ionisation (&gt; 6 V, +ve temp. coefficient).",
         "<b>Regulator me zener reverse me kyun?</b> — Breakdown region me current badalne par bhi voltage lagbhag constant rehta hai.",
         "<b>RS ka kaam?</b> — Vin − VZ ka extra voltage drop leta hai aur zener current limit karta hai.",
         "<b>Line aur load regulation kya hai?</b> — Vin badalne par Vo ka badlaav, aur load badalne par Vo ka badlaav. Dono jitne kam, regulator utna achha.",
         "<b>Zener ka knee current IZK kya hai?</b> — Minimum current jis par zener regulate karta hai (yahan ~1 mA)."])])]

SimpleDocTemplate(f"{O}/Exp11_Zener_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Exp 11 - Zener Diode & Voltage Regulator").build(s)
print("ok")
