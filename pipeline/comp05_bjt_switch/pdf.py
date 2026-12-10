from common import (circuit, graph, ROWS, VCC, RL, RB, IC_SAT, IB_MIN, IB_DES, OD, HFE_MIN, RB_CALC, RB_STD, ON, P_ON, P_MAX,
                    P_LOAD, FORCED_B, WRONG, DMM_ROWS, VIN_HI, VBE_ON, VCE_SAT_DS)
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

TYPES = [["BC547", "NPN", "C – B – E", "100 mA, 45 V, 0.5 W", "Signal, LED / chhota relay"],
         ["2N2222A (PN2222A)", "NPN", "E – B – C", "600 mA, 40 V, 0.625 W", "Lamp, relay, 100 mA+ load"],
         ["2N2907A (PN2907A)", "PNP", "E – B – C", "600 mA, 60 V, 0.625 W", "High-side switch"]]
s = [Paragraph("Electronic Components 05: BJT — NPN / PNP as a Switch", h1),
     Paragraph("EasyRGPV  •  RGPV BT-104 Basic Electrical &amp; Electronics ke liye useful  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("BJT ke pins pehchanna aur multimeter se test karna; NPN transistor (2N2222A) ko low-side switch bana kar 5 V signal se 12 V, ~100 mA load chalana; base resistor design karna aur cutoff, active, saturation regions ko readings se pehchanna.", body),
     Paragraph("Apparatus", h2),
     bl(["Transistors: 2N2222A (NPN), BC547 (NPN), 2N2907A (PNP)", "RB = 1 kΩ, 10 kΩ (¼ W); RL = 120 Ω, 2 W (12 V / 100 mA load ki jagah)",
         "DC supply 0–5 V (input) aur 12 V (load)", "2 DC milliammeters, DC voltmeter, digital multimeter (diode mode)", "Breadboard, connecting wires"]),
     Paragraph("Theory", h2),
     Paragraph("BJT (bipolar junction transistor) me teen pins hain: <b>emitter, base, collector</b>. Chhota base current IB bada collector current IC control karta hai: <b>IC = hFE × IB</b> (active region me).", body),
     bl(["<b>Cutoff (OFF):</b> VBE &lt; ~0.6 V → IB ≈ 0, IC ≈ 0, VCE = VCC.",
         "<b>Active:</b> IC = hFE × IB; VCE beech me. Transistor amplifier ki tarah — switch ke liye bura, kyunki P = VCE × IC bada (garmi).",
         "<b>Saturation (ON):</b> IB itna zyada ki IC sirf load se limit ho: IC(sat) = (VCC − VCE(sat)) / RL, VCE(sat) ≈ 0.1–0.3 V.",
         "<b>Base resistor design:</b> IB(min) = IC(sat) / hFE(min); overdrive 3–5 guna → IB; RB = (Vin − VBE) / IB. Hamesha datasheet ka <b>minimum</b> hFE lo (hFE har piece me alag hota hai).",
         "<b>NPN (low-side):</b> load VCC aur collector ke beech, emitter GND; base HIGH = ON. <b>PNP (high-side):</b> emitter VCC par, load collector aur GND ke beech; base LOW = ON.",
         "<b>Inductive load</b> (relay, motor) ke across reverse diode (flyback) zaroori — OFF hote waqt L di/dt spike se transistor bachta hai."]),
     KeepTogether([Paragraph("Pehchaan (TO-92, flat side saamne, pins neeche, left → right)", h2),
                   tbl(["Part", "Type", "Pinout", "Max rating", "Use"], [[Paragraph(c, cell) for c in r] for r in TYPES], [36 * mm, 16 * mm, 24 * mm, 40 * mm, 50 * mm]),
                   Paragraph("Note: pinout manufacturer ke hisaab se badal sakta hai — hamesha us part ki datasheet check karo.", sub)]),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=160 * mm, height=87.3 * mm),
                   Paragraph("Input: Vin (0–5 V) → milliammeter (IB) → RB = 1 kΩ → base. Output: 12 V → milliammeter (IC) → RL = 120 Ω → collector. Emitter GND par; voltmeter collector-emitter ke beech. Dono supplies ka GND common.", body)]),
     Paragraph("Procedure", h2),
     nl(["Part A: datasheet se pinout dekho. DMM diode mode: red probe base par, black emitter phir collector par (~0.6–0.7 V). Baaki sab combinations OL aane chahiye.",
         "Part B: circuit banao. Vin = 0 rakh kar 12 V supply ON karo.",
         "Vin ko 0 se 5 V tak steps me badhao; har step par IB, IC aur VCE note karo.",
         "Har reading ka region likho: VCE ≈ VCC → cutoff; VCE beech me → active; VCE &lt; 0.4 V → saturation.",
         "Part C: supply OFF karke RB ki jagah 10 kΩ lagao; Vin = 5 V par readings lo aur compare karo."]),
     KeepTogether([Paragraph("Observation Table 1 — DMM diode mode, NPN (sample readings)", h2),
     tbl(["S.No", "Red probe", "Black probe", "Reading (V)"], [[k + 1, a, b, c] for k, (a, b, c) in enumerate(DMM_ROWS)],
         [14 * mm, 34 * mm, 34 * mm, 30 * mm])]),
     KeepTogether([Paragraph(f"Observation Table 2 — NPN switch, RB = 1 kΩ, VCC = 12 V, RL = 120 Ω (sample readings)", h2),
     tbl(["S.No", "Vin (V)", "IB (mA)", "IC (mA)", "VCE (V)", "P (mW)", "Region"],
         [[k + 1, f"{r['vin']:.1f}", f"{r['ib']:.3f}", f"{r['ic']:.1f}", f"{r['vce']:.2f}", f"{r['p']}", r["reg"]] for k, r in enumerate(ROWS)],
         [12 * mm, 16 * mm, 18 * mm, 18 * mm, 18 * mm, 30 * mm, 38 * mm]),
     Paragraph(f"Part C (RB = 10 kΩ, Vin = 5 V): IB = {WRONG['ib']:.2f} mA, IC = {WRONG['ic']:.1f} mA, VCE = {WRONG['vce']:.2f} V, P = {WRONG['p'] * 1e3:.0f} mW → saturate nahi hua.", body),
     Paragraph("Note: ye sample readings hain — apni lab ki actual readings file me likhein.", sub)]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph("Left: Vin badhne par IC badhta hai aur VCE girta hai — OFF, active aur saturation regions. Right: transistor me power; active region me sabse zyada (~300 mW), full ON par sirf ~15 mW.", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"IC(sat) = (VCC − VCE(sat)) / RL = (12 − {VCE_SAT_DS:g}) / 120 = <b>{IC_SAT * 1e3:.1f} mA</b>", body),
     Paragraph(f"IB(min) = IC(sat) / hFE(min) = {IC_SAT * 1e3:.1f} / {HFE_MIN} = <b>{IB_MIN * 1e3:.3f} mA</b>", body),
     Paragraph(f"Overdrive {OD}×: IB = {IB_DES * 1e3:.2f} mA;  RB = (Vin − VBE) / IB = (5 − {VBE_ON:g}) / {IB_DES * 1e3:.2f} mA = {RB_CALC:.0f} Ω → standard <b>{RB_STD / 1000:g} kΩ</b> (neeche wali value → thoda zyada IB, pakka saturation)", body),
     Paragraph(f"Measured (Vin = 5 V): IB = {ON['ib']:.2f} mA, IC = {ON['ic']:.1f} mA, VCE = {ON['vce']:.2f} V; forced β = IC / IB = {FORCED_B:.1f} (hFE se kaafi kam → saturation ✓)", body),
     Paragraph(f"Transistor dissipation (ON) = {ON['vce']:.2f} × {ON['ic']:.1f} mA = <b>{P_ON * 1e3:.0f} mW</b>;  load power = {P_LOAD:.2f} W", body),
     Paragraph(f"Worst case (active, VCE = VCC/2): P = VCC² / (4 RL) = 144 / 480 = <b>{P_MAX * 1e3:.0f} mW</b> (2N2222A TO-92 rating 625 mW)", body),
     KeepTogether([Paragraph("Result", h2),
     Paragraph(f"DMM test se NPN ke dono junction sahi mile (B-E {DMM_ROWS[0][2]} V, B-C {DMM_ROWS[1][2]} V). RB = 1 kΩ ke saath 5 V input par 2N2222A saturation me gaya: IC = {ON['ic']:.1f} mA, VCE = {ON['vce']:.2f} V, transistor me sirf {P_ON * 1e3:.0f} mW. Vin ≈ 0.6–1.3 V par transistor active region me tha (max ~300 mW garmi). RB = 10 kΩ par transistor saturate nahi hua (VCE = {WRONG['vce']:.2f} V).", body)]),
     Paragraph("Precautions", h2),
     bl(["Common mistake: base par seedha 5 V bina resistor — B-E junction aur driving pin dono kharab.",
         "Common mistake: RB bahut bada (jaise 10 kΩ) — saturation nahi, load dim aur transistor garam.",
         "Common mistake: ek transistor ka pinout doosre par maan lena (BC547 C-B-E vs 2N2222A E-B-C).",
         "Common mistake: relay / motor ke across flyback diode na lagana.",
         "Common mistake: control circuit (Arduino) aur load supply ka GND alag rakhna. Readings ke beech load resistor garam ho to supply OFF karke thanda hone do."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>Switch ke roop me BJT kin regions me kaam karta hai?</b> — Cutoff (OFF) aur saturation (ON).",
         "<b>Saturation me VCE kitna hota hai?</b> — Lagbhag 0.1–0.3 V.",
         "<b>Base resistor design me kaun sa hFE lete hain aur kyun?</b> — Datasheet ka minimum hFE, kyunki har transistor ka hFE alag hota hai; phir 3–5 guna overdrive.",
         "<b>NPN aur PNP switch me farak?</b> — NPN: low-side, base HIGH par ON. PNP: high-side, base LOW (emitter se ~0.7 V neeche) par ON.",
         "<b>Active region me transistor garam kyun hota hai?</b> — VCE aur IC dono bade hote hain, P = VCE × IC.",
         "<b>Forced beta kya hai?</b> — Saturation me IC / IB ka ratio; ye hFE se kam hota hai (yahan ~23)."])])]

SimpleDocTemplate(f"{O}/Comp05_BJT_Switch_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Components 05 - BJT: NPN / PNP as a Switch").build(s)
print("ok")
