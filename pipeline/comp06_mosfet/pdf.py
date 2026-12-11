from common import (circuit, graph, ROWS, VDD, RL, RG, RPD, VTH, ON, VGS_ON, RDS_ON, ID_ON, VDS_ON, P_ON, P_LOAD, P_MAX,
                    TRISE_ON, TRISE_MAX, TJ_MAX_HALF, TJMAX, RTHJA, IG_PEAK, I_PD, DMM_ROWS, TAU)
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


TYPES = [["IRLZ44N", "N-ch, logic-level", "G – D – S", "55 V, 47 A", "≤ 25 mΩ @ 5 V, ≤ 35 mΩ @ 4 V", "1.0 – 2.0 V"],
         ["IRF540N", "N-ch, standard", "G – D – S", "100 V, 33 A", "≤ 44 mΩ @ 10 V (sirf)", "2.0 – 4.0 V"],
         ["IRF9540N", "P-ch, standard", "G – D – S", "−100 V, −23 A", "≤ 117 mΩ @ −10 V", "−2.0 – −4.0 V"]]
CMP = [["Control", "Base current (IB)", "Gate voltage (VGS), DC current ≈ 0"],
       ["ON drop", "VCE(sat) ≈ 0.1–0.3 V (fixed)", "ID × RDS(on) (resistor jaisa)"],
       ["ON region", "Saturation", "Ohmic / triode"],
       ["Beech wala region", "Active", "Saturation / linear (garam)"],
       ["Driver se current", "Lagataar (IB)", "Sirf switching edge pe (gate charge)"]]
s = [Paragraph("Electronic Components 06: MOSFET as a Switch", h1),
     Paragraph("EasyRGPV  •  RGPV BT-104 Basic Electrical &amp; Electronics ke liye useful  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("MOSFET ke pins pehchanna aur multimeter se test karna; logic-level N-channel MOSFET (IRLZ44N) ko low-side switch bana kar 0–5 V gate signal se 12 V, 1 A load chalana; VGS badhane par cutoff, linear aur ohmic (ON) region readings se pehchanna aur RDS(on) nikalna.", body),
     Paragraph("Apparatus", h2),
     bl(["MOSFET: IRLZ44N (logic-level N-ch); comparison ke liye IRF540N", "RG = 220 Ω, pull-down 10 kΩ (¼ W); RL = 12 Ω, 25 W (12 V / 1 A load ki jagah)",
         "DC supply 0–5 V (gate) aur 12 V / 2 A (load)", "DC ammeter 0–2 A, 2 DC voltmeters, digital multimeter (diode mode)", "Breadboard (gate side), load ke liye moti wires / screw terminal"]),
     Paragraph("Theory", h2),
     Paragraph("MOSFET (Metal Oxide Semiconductor Field Effect Transistor) me teen pins hain: <b>gate, drain, source</b>. Gate ek patli oxide layer se insulated hai, isliye ye <b>voltage-controlled</b> device hai: DC gate current lagbhag zero (IRLZ44N: IGSS ≤ 100 nA). Power MOSFET ke andar drain aur source ke beech ek <b>body diode</b> bhi hota hai.", body),
     bl(["<b>Cutoff (OFF):</b> VGS &lt; Vth → channel nahi bana, ID ≈ 0, VDS = VDD. Datasheet me Vth wo VGS hai jahan ID = 250 µA — ye 'poora ON' voltage <b>nahi</b> hai.",
         "<b>Linear / saturation region:</b> VGS thoda Vth se upar, ID gate se control hota hai, VDS beech me → P = VDS × ID bada (garmi). Switch me isse jaldi paar karna hai.",
         "<b>Ohmic (triode) region = ON:</b> VGS kaafi upar → MOSFET ek chhota resistor RDS(on) ban jaata hai: VDS = ID × RDS(on), P = ID² × RDS(on).",
         "<b>Gate = capacitor</b> (IRLZ44N Ciss ≈ 1.7 nF). RG (100–470 Ω) switching ke waqt driver pin ka peak current limit karta hai; pull-down (10 kΩ) gate ko discharge karke MOSFET ko pakka OFF rakhta hai jab driver disconnected / reset ho.",
         "<b>Logic-level vs standard:</b> 3.3 / 5 V microcontroller ke liye wo MOSFET lo jiska RDS(on) 4–5 V (ya 2.5 V) VGS par rated ho (jaise IRLZ44N). IRF540N ka RDS(on) sirf VGS = 10 V par guaranteed hai.",
         "<b>N-ch (low-side):</b> load VDD aur drain ke beech, source GND; gate HIGH = ON. <b>P-ch (high-side):</b> source VDD par, load drain aur GND ke beech; gate ko source se neeche le jao = ON.",
         "<b>Inductive load</b> (relay, motor) ke across flyback diode lagao."]),
     KeepTogether([Paragraph("BJT vs MOSFET (switch ke roop me)", h2),
                   tbl(["", "BJT (Comp 05)", "MOSFET"], [[Paragraph(c, cell) for c in r] for r in CMP], [34 * mm, 60 * mm, 72 * mm])]),
     KeepTogether([Paragraph("Pehchaan (TO-220, label saamne, pins neeche, left → right)", h2),
                   tbl(["Part", "Type", "Pinout", "Rating", "RDS(on) max", "VGS(th)"], [[Paragraph(c, cell) for c in r] for r in TYPES],
                       [22 * mm, 28 * mm, 20 * mm, 24 * mm, 46 * mm, 26 * mm]),
                   Paragraph("Note: TO-220 MOSFET ka metal tab drain se juda hota hai. Hamesha us part ki datasheet check karo.", sub)]),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=160 * mm, height=87.3 * mm),
                   Paragraph("Gate side: Vin (0–5 V) → RG = 220 Ω → gate; 10 kΩ gate se source; voltmeter G–S par (VGS). Load side: 12 V → ammeter (ID) → RL = 12 Ω → drain; source GND par; voltmeter D–S par. Dono supplies ka GND common.", body)]),
     Paragraph("Procedure", h2),
     nl(["Part A: DMM diode mode — red probe source par, black drain par: body diode ~0.4–0.6 V. Ulta aur gate ke saath sab OL.",
         "Gate test: red probe gate par, black source par (gate charge ho jaata hai). Ab D–S par DMM ~0 V dikhata hai (ON). Gate–source ko short karo → D–S phir OL (OFF).",
         "Part B: circuit banao. Vin = 0 rakh kar 12 V supply ON karo.",
         "Vin ko 0 se 5 V tak steps me badhao; har step par VGS, ID aur VDS note karo. 1.6–2.0 V ke paas zyada der mat ruko (MOSFET garam).",
         "Har reading ka region likho; VGS ≈ 4.9 V par RDS(on) = VDS / ID nikalo."]),
     KeepTogether([Paragraph("Observation Table 1 — DMM diode mode, N-MOSFET (sample readings)", h2),
     tbl(["S.No", "Red probe", "Black probe", "Reading (V)"], [[k + 1, a, b, c] for k, (a, b, c) in enumerate(DMM_ROWS)],
         [14 * mm, 50 * mm, 30 * mm, 30 * mm])]),
     KeepTogether([Paragraph(f"Observation Table 2 — IRLZ44N switch, VDD = 12 V, RL = 12 Ω, RG = 220 Ω, pull-down 10 kΩ (sample readings)", h2),
     tbl(["S.No", "Vin (V)", "VGS (V)", "ID (A)", "VDS (V)", "P (mW)", "Region"],
         [[k + 1, f"{r['vin']:.1f}", f"{r['vgs']:.2f}", f"{r['id']:.3f}", f"{r['vds']:.3f}", f"{r['p']}", r["reg"]] for k, r in enumerate(ROWS)],
         [12 * mm, 16 * mm, 18 * mm, 18 * mm, 18 * mm, 22 * mm, 38 * mm]),
     Paragraph("Gate DC current (µA meter gate ke series me): 0.00 µA har step par. VGS = Vin × 10 kΩ / 10.22 kΩ (RG aur pull-down ka divider).", body),
     Paragraph("Note: ye sample readings hain — apni lab ki actual readings file me likhein. Vth har piece me 1–2 V ke beech alag ho sakta hai.", sub)]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph("Left: VGS ≈ 1.6 V se 2.1 V ke beech MOSFET OFF se poora ON ho jaata hai. Right: MOSFET me power — linear region me peak 3 W, full ON par sirf ~25 mW.", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"RDS(on) @ VGS = {VGS_ON:.2f} V = VDS / ID = {ON['vds'] * 1e3:.0f} mV / {ON['id']:.3f} A ≈ <b>{RDS_ON * 1e3:.0f} mΩ</b> (datasheet max 25 mΩ @ 5 V)", body),
     Paragraph(f"ID = VDD / (RL + RDS(on)) = 12 / ({RL:g} + {RDS_ON:.3f}) = <b>{ID_ON:.3f} A</b>", body),
     Paragraph(f"P(MOSFET) = ID² × RDS(on) = {ID_ON:.3f}² × {RDS_ON:.4f} = <b>{P_ON * 1e3:.0f} mW</b>;  load power = ID² × RL = {P_LOAD:.2f} W", body),
     Paragraph(f"Temperature rise (bina heatsink) = P × RθJA = {P_ON:.4f} × {RTHJA:g} °C/W ≈ <b>{TRISE_ON:.1f} °C</b>", body),
     Paragraph(f"Worst case aadha ON (VDS = VDD/2, ID = 0.5 A): P = VDD² / (4 RL) = 144 / 48 = <b>{P_MAX:g} W</b> → rise = {P_MAX:g} × {RTHJA:g} = {TRISE_MAX:.0f} °C → TJ ≈ {TJ_MAX_HALF:.0f} °C &gt; TJ(max) {TJMAX:.0f} °C. Isliye MOSFET ko linear region me mat chhodo (ya heatsink lagao).", body),
     Paragraph(f"Gate drive: peak charging current = 5 V / {RG:g} Ω = <b>{IG_PEAK * 1e3:.1f} mA</b> (sirf switching edge par); steady current pull-down me = 5 / 10.22 kΩ = {I_PD * 1e3:.2f} mA; gate RC ≈ RG × Ciss = {TAU * 1e9:.0f} ns.", body),
     KeepTogether([Paragraph("Result", h2),
     Paragraph(f"DMM test me body diode {DMM_ROWS[0][2]} V mila aur gate charge/discharge se MOSFET ON/OFF hua. IRLZ44N VGS ≈ 1.6 V tak OFF raha, 1.66–1.96 V par linear region (max ~2.9 W garmi), aur VGS ≥ 2.15 V par poora ON. VGS = {VGS_ON:.2f} V par ID = {ON['id']:.3f} A, VDS = {ON['vds'] * 1e3:.0f} mV, RDS(on) ≈ {RDS_ON * 1e3:.0f} mΩ, MOSFET me sirf {P_ON * 1e3:.0f} mW. Gate DC current zero raha.", body)]),
     Paragraph("Precautions", h2),
     bl(["Common mistake: pull-down na lagana — gate float hota hai, MOSFET khud ON / aadha ON reh sakta hai.",
         "Common mistake: 5 V / 3.3 V logic ke saath standard MOSFET (IRF540N) — RDS(on) sirf 10 V par guaranteed; logic-level MOSFET lo.",
         "Common mistake: drain aur source ulte lagana — body diode conduct karke load hamesha ON.",
         "Common mistake: motor / relay ke across flyback diode na lagana.",
         "MOSFET ko pins se pakdo, gate ko haath mat lagao (ESD). Load resistor garam hota hai — readings ke beech supply OFF karo."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>MOSFET ko voltage-controlled kyun kehte hain?</b> — Gate oxide se insulated hai; DC gate current lagbhag zero, ID ko VGS control karta hai.",
         "<b>Threshold voltage Vth kya hai?</b> — Jis VGS par ID ek chhote fixed current (jaise 250 µA) tak pahunchta hai. Poora ON karne ke liye Vth se kaafi zyada VGS chahiye.",
         "<b>Switch ON hone par MOSFET kis region me hota hai?</b> — Ohmic / triode region; VDS = ID × RDS(on).",
         "<b>Gate resistor aur pull-down kyun?</b> — RG gate capacitor ke charging current ko limit karta hai; pull-down gate ko discharge karke OFF rakhta hai.",
         "<b>Logic-level MOSFET kya hai?</b> — Jiska RDS(on) 4–5 V (ya kam) VGS par specified ho, jaise IRLZ44N.",
         "<b>Body diode kya hai?</b> — MOSFET structure me drain-source ke beech bana diode; N-ch me anode source par, cathode drain par."])])]

SimpleDocTemplate(f"{O}/Comp06_MOSFET_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Components 06 - MOSFET as a Switch").build(s)
print("ok")
