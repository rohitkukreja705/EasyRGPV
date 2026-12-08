from common import (circuit, graph, symbols, GATES, TWO, COMBOS, TRUTH, VOUT, VIH_MIN, VIL_MAX, VOH_MIN, VOL_MAX,
                    VOH_MEAS, VOL_MEAS, NMH_DS, NML_DS, NMH_M, NML_M, VOH_AVG, I_LED, R_LED, VF_LED)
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
symbols(f"{O}/symbols_light.png", fg=(20, 30, 50), accent=(200, 70, 10), sub=(90, 100, 120), bg=(255, 255, 255, 255))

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

def cl(v): return f"{v:.2f} ({1 if v >= VIH_MIN else 0})"
s = [Paragraph("Experiment 15: Verification of Logic Gates (AND, OR, NOT, NAND, NOR, XOR)", h1),
     Paragraph("RGPV BT-104 Basic Electrical &amp; Electronics Engineering Lab  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("AND, OR, NOT, NAND, NOR aur XOR logic gates ki truth table integrated circuits (74LS series) ki madad se verify karna.", body),
     Paragraph("Apparatus", h2),
     bl(["ICs: 7408 (quad 2-input AND), 7432 (OR), 7404 (hex NOT), 7400 (NAND), 7402 (NOR), 7486 (XOR)", "Digital trainer kit: +5 V DC supply, logic input switches, breadboard",
         f"Red LED + {R_LED / 1e3:.0f} kΩ series resistor (output indicator)", "Digital multimeter (DC voltage)", "Connecting wires, IC datasheets"]),
     Paragraph("Theory", h2),
     Paragraph("Logic gate ek digital circuit hai jo ek ya zyada binary inputs par ek fixed Boolean function ka output deta hai. Digital me sirf do levels hote hain: logic 1 (HIGH) aur logic 0 (LOW).", body),
     bl(["<b>AND</b> (Y = A·B): output 1 sirf tab jab saare inputs 1 hon.", "<b>OR</b> (Y = A + B): koi bhi input 1 ho to output 1.",
         "<b>NOT</b> (Y = A'): input ka ulta (inverter).", "<b>NAND</b> (Y = (A·B)'): AND ka ulta. <b>NOR</b> (Y = (A + B)'): OR ka ulta. Dono <b>universal gates</b> hain — sirf NAND (ya sirf NOR) se koi bhi gate banaya ja sakta hai.",
         "<b>XOR</b> (Y = A ⊕ B = A'B + AB'): output 1 jab inputs alag hon (odd number of 1s). Half adder ka sum bit.",
         f"<b>74LS logic levels</b> (VCC = 5 V): input HIGH ≥ {VIH_MIN} V, input LOW ≤ {VIL_MAX} V; output HIGH ≥ {VOH_MIN} V, output LOW ≤ {VOL_MAX} V.",
         "<b>Noise margin</b>: NMH = VOH(min) − VIH(min), NML = VIL(max) − VOL(max) — kitna noise aane par bhi logic level sahi padha jaayega.",
         "TTL me khula (floating) input HIGH ki tarah behave karta hai, isliye unused inputs ko VCC ya GND se tie karte hain."]),
     KeepTogether([Paragraph("Gate Symbols &amp; ICs", h2), Image(f"{O}/symbols_light.png", width=165 * mm, height=61.6 * mm)]),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=160 * mm, height=87.3 * mm),
                   Paragraph("Pin 14 = +5 V (VCC), pin 7 = GND. 7408/7432/7400/7486: gate 1 ke inputs pin 1, 2 aur output pin 3. <b>7402 (NOR):</b> output pin 1, inputs pin 2, 3. <b>7404 (NOT):</b> input pin 1, output pin 2. Output → 1 kΩ → LED → GND, voltmeter output aur GND ke beech.", body)]),
     Paragraph("Procedure", h2),
     nl(["Supply OFF rakh kar IC ko breadboard ke centre gap par lagaayein (notch upar, pin 1 left-top).",
         "Pin 14 ko +5 V aur pin 7 ko GND se jodein. Gate 1 ke inputs logic switches A, B se, output LED aur voltmeter se.",
         "Supply ON karke A, B = 00, 01, 10, 11 set karein; har combination par LED state aur output voltage note karein.",
         "Supply OFF karke agla IC lagaayein (7432, 7400, 7402, 7486) aur repeat karein. 7404 ke liye sirf A = 0, 1.",
         "Observed table ko theoretical truth table se compare karein."]),
     KeepTogether([Paragraph("Observation Table — output voltage (logic level), sample readings", h2),
     tbl(["A", "B"] + [f"{g} ({GATES[g][0]})" for g in TWO],
         [[a, b] + [cl(VOUT[g][j]) for g in TWO] for j, (a, b) in enumerate(COMBOS)],
         [12 * mm, 12 * mm] + [30 * mm] * 5),
     Spacer(1, 6),
     tbl(["A", "NOT (7404) Y = A'"], [[a, cl(VOUT["NOT"][j])] for j, a in enumerate((0, 1))], [12 * mm, 45 * mm]),
     Paragraph(f"Voltage ≥ {VIH_MIN} V → 1, ≤ {VIL_MAX} V → 0. Note: ye sample readings hain (74LS, VCC = 5 V) — apni lab ki actual readings file me likhein.", sub)]),
     KeepTogether([Paragraph("Truth Table (theoretical)", h2),
     tbl(["A", "B", "AND", "OR", "NAND", "NOR", "XOR"], [[a, b] + [TRUTH[g][j] for g in TWO] for j, (a, b) in enumerate(COMBOS)], [14 * mm] * 7)]),
     KeepTogether([Paragraph("Timing Diagram", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=79.3 * mm),
                   Paragraph("Inputs A, B har time slot me badalte hain taaki chaaron combinations aayein; neeche har gate ka output.", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"Readings me lowest HIGH output VOH = {VOH_MEAS} V, highest LOW output VOL = {VOL_MEAS} V.", body),
     Paragraph(f"NMH = VOH − VIH(min) = {VOH_MEAS} − {VIH_MIN} = <b>{NMH_M} V</b>  (datasheet guarantee: {VOH_MIN} − {VIH_MIN} = {NMH_DS} V)", body),
     Paragraph(f"NML = VIL(max) − VOL = {VIL_MAX} − {VOL_MEAS} = <b>{NML_M} V</b>  (datasheet guarantee: {VIL_MAX} − {VOL_MAX} = {NML_DS} V)", body),
     Paragraph(f"LED current (output HIGH) = (VOH − VF) / R = ({VOH_AVG} − {VF_LED}) / {R_LED:.0f} Ω ≈ <b>{I_LED} mA</b>", body),
     Paragraph("Result", h2),
     Paragraph("AND, OR, NOT, NAND, NOR aur XOR gates ki truth tables ICs 7408, 7432, 7404, 7400, 7402, 7486 se verify ki gayi. Saare measured levels 74LS limits ke andar hain aur noise margins datasheet minimum se zyada hain.", body),
     Paragraph("Precautions", h2),
     bl(["IC lagaane/nikaalne se pehle supply OFF karein. VCC 5 V (±5%) rakhein — 74LS absolute max 7 V.",
         "Common mistake: pin 14 aur pin 7 ulta lagana — IC garam hokar kharab ho jaata hai.",
         "Common mistake: input floating chhodna — TTL use HIGH padhta hai, galat readings.",
         "Common mistake: 7402 ko 7408 jaisa wire karna — NOR ka output pin 1 par hota hai.",
         "LED hamesha series resistor ke saath lagaayein; IC ka part number padh kar hi lagaayein."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>Universal gates kaun se hain aur kyun?</b> — NAND aur NOR; sirf inse AND, OR, NOT (aur koi bhi circuit) ban sakta hai.",
         "<b>NAND se NOT kaise banega?</b> — Dono inputs jod do: Y = (A·A)' = A'.",
         "<b>XOR aur XNOR me fark?</b> — XOR inputs alag hone par 1, XNOR inputs same hone par 1 (equality detector).",
         "<b>TTL me floating input kya padhta hai?</b> — HIGH (1); isliye unused inputs ko tie karte hain.",
         "<b>Noise margin kya hai?</b> — NMH = VOH − VIH, NML = VIL − VOL; noise sehne ki capacity.",
         "<b>7408 me kitne gates hote hain?</b> — 4 two-input AND gates (quad); 7404 me 6 NOT gates (hex)."])])]

SimpleDocTemplate(f"{O}/Exp15_Logic_Gates_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Exp 15 - Logic Gates Verification").build(s)
print("ok")
