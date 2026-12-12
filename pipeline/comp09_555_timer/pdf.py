from common import (circuit, graph, VCC, UT_TH, LT_TH, UT, LT, I_DIV, VOH, VOL, VLED, R_LED, I_LED, VCC_MIN, VCC_MAX, I_OUT_MAX,
                    PINS, PIN_V, SWEEP, HYST, CV, T_MONO, F_AST, R_M, C_M, RA, RB, C_A)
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


TRUTH = [["&gt; 1/3 VCC", "&gt; 2/3 VCC", "LOW", "ON (GND)", "Reset (C1)"],
         ["&lt; 1/3 VCC", "&lt; 2/3 VCC", "HIGH", "OFF", "Set (C2)"],
         ["&gt; 1/3 VCC", "&lt; 2/3 VCC", "Pehle jaisa", "Pehle jaisa", "Memory"],
         ["kuch bhi", "kuch bhi (pin 4 &lt; 0.7 V)", "LOW", "ON", "Reset pin"]]
MODES = [["Monostable", "Ek trigger → ek fixed-time pulse", "T = 1.1 R C", "Timer, debounce"],
         ["Astable", "Khud ON/OFF, bina trigger", "f = 1.44 / ((Ra + 2Rb) C)", "LED blinker, tone"],
         ["Bistable", "Pin 2 se SET, pin 4/6 se RESET", "—", "Toggle / latch"]]
s = [Paragraph("Electronic Components 09: 555 Timer IC — Pins, Internal Circuit & 1/3–2/3 Rule", h1),
     Paragraph("EasyRGPV  •  RGPV BT-104 Basic Electrical &amp; Electronics ke liye useful  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("NE555 timer IC ke pins pehchanna; pins 2 aur 6 ko jod kar (Schmitt-trigger test) andar ke threshold (2/3 VCC) aur trigger (1/3 VCC) levels naapna; aur pin 5 (control voltage) se in levels ko badal kar verify karna.", body),
     Paragraph("Apparatus", h2),
     bl(["IC NE555 (DIP-8), breadboard", f"DC supply {VCC:g} V (NE555 range {VCC_MIN}–{VCC_MAX:g} V)", "10 kΩ potentiometer × 2, 1 kΩ resistor, LED",
         "Digital multimeter (DC V), wires"]),
     Paragraph("Theory", h2),
     Paragraph("555 ke andar paanch hisse hain: <b>3 resistors ka divider</b> (5 kΩ–5 kΩ–5 kΩ; isi se naam '555' mashhoor hua), <b>do comparators</b>, ek <b>S-R flip-flop</b>, output buffer aur ek <b>discharge transistor</b>.", body),
     bl([f"Divider se do reference bante hain: <b>2/3 VCC</b> (pin 5 par bhi milta hai) aur <b>1/3 VCC</b>. {VCC:g} V par: {UT_TH:.0f} V aur {LT_TH:.0f} V.",
         "<b>C1 (threshold, pin 6):</b> pin 6 &gt; 2/3 VCC → flip-flop RESET → output (pin 3) LOW, discharge transistor (pin 7) ON.",
         "<b>C2 (trigger, pin 2):</b> pin 2 &lt; 1/3 VCC → flip-flop SET → output HIGH, discharge OFF.",
         "Dono conditions na hon (pin 2 &gt; 1/3, pin 6 &lt; 2/3) to flip-flop <b>purani state yaad</b> rakhta hai — yahi hysteresis / memory hai.",
         "<b>Pin 4 (reset)</b> active LOW hai: ~0.7 V se neeche jaate hi output LOW. Normal use me +VCC se jodo.",
         "<b>Pin 5 (control voltage):</b> yahan Vc lagao to upper threshold = Vc aur lower = Vc/2 ho jaata hai. Use na ho to 10 nF capacitor GND par (noise filter).",
         "Pins 2 aur 6 jodne par 555 ek <b>inverting Schmitt trigger</b> ban jaata hai — isi se dono levels seedhe naap sakte hain. Isi node par capacitor lagane se astable/monostable timer bante hain."]),
     KeepTogether([Paragraph("555 Pin Diagram (DIP-8, top view, notch upar)", h2),
                   tbl(["Pin", "Function"], [[str(a), b] for a, b in PINS], [20 * mm, 80 * mm])]),
     KeepTogether([Paragraph("Function table", h2),
                   tbl(["Trigger (pin 2)", "Threshold (pin 6)", "Output (pin 3)", "Pin 7 (DIS)", "Kyun"], [[Paragraph(c, cell) for c in r] for r in TRUTH],
                       [30 * mm, 38 * mm, 28 * mm, 30 * mm, 28 * mm])]),
     KeepTogether([Paragraph("Block Diagram & Test Circuit", h2), Image(f"{O}/circuit_light.png", width=160 * mm, height=87.3 * mm),
                   Paragraph(f"Pin 8 → +{VCC:g} V, pin 1 → GND, pin 4 → +{VCC:g} V. Pins 2 aur 6 ek saath jode, 10 kΩ pot ke wiper se 0–{VCC:g} V. Output pin 3 → 1 kΩ → LED → GND. Pin 7 khaali. Pin 5 par DMM (Part A/B) ya doosre pot ka wiper (Part C).", body)]),
     Paragraph("Procedure", h2),
     nl(["Supply OFF karke IC lagao (notch upar), pin 8 aur 4 ko +9 V, pin 1 ko GND jodo.",
         "Part A: supply ON karke pins 8, 1, 4 aur 5 ka voltage DMM se naapo.",
         "Part B: pins 2 + 6 ka voltage pot se 0 V se dheere badhao. Jis voltage par LED bujhe (output LOW) = upper threshold.",
         "Ab voltage dheere ghatao. Jis voltage par LED wapas jale = lower threshold. Beech ke voltages par dono direction me state note karo.",
         "Part C: pin 5 par doosre pot se 4, 5, 6, 7 V lagao (DMM se set karo) aur har baar dono thresholds Part B ki tarah naapo."]),
     KeepTogether([Paragraph("Observation Table 1 — Pin voltages (sample readings)", h2),
     tbl(["S.No", "Pin", "Voltage (V)"], [[k + 1, a, b] for k, (a, b) in enumerate(PIN_V)], [14 * mm, 40 * mm, 34 * mm])]),
     KeepTogether([Paragraph("Observation Table 2 — Pins 2 + 6 sweep (sample readings)", h2),
     tbl(["S.No", "Direction", "Pins 2+6 (V)", "Output pin 3 (V)", "LED"],
         [[k + 1, r["dir"], f"{r['v']:.1f}", f"{r['vout']:.2f}", r["led"]] for k, r in enumerate(SWEEP)], [14 * mm, 24 * mm, 28 * mm, 32 * mm, 20 * mm]),
     Paragraph(f"Fine adjust karke: upper threshold = <b>{UT:.2f} V</b>, lower threshold = <b>{LT:.2f} V</b>. Dono thresholds ke beech (jaise 5.0 V up-sweep me) output HIGH raha, aur down-sweep me 4.5 V par LOW — yahi memory hai.", body)]),
     KeepTogether([Paragraph("Observation Table 3 — Control voltage on pin 5 (sample readings)", h2),
     tbl(["S.No", "Vc on pin 5 (V)", "Upper (V)", "Lower (V)", "Hysteresis (V)"],
         [[k + 1, f"{r['vc']:.1f}", f"{r['ut']:.2f}", f"{r['lt']:.2f}", f"{r['hyst']:.2f}"] for k, r in enumerate(CV)], [14 * mm, 30 * mm, 26 * mm, 26 * mm, 30 * mm]),
     Paragraph("Note: ye sample readings hain — apni lab ki actual readings file me likhein. Andar ke resistors ke chhote mismatch se thresholds 2/3 aur 1/3 se kuch mV alag aa sakte hain.", sub)]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph(f"Left: hysteresis — badhate hue {UT:.2f} V par output LOW, ghatate hue {LT:.2f} V par wapas HIGH. Right: pin 5 par Vc lagane se upper = Vc aur lower = Vc/2 (dono seedhi line).", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"Upper threshold = (2/3) × {VCC:g} = <b>{UT_TH:.2f} V</b> (measured {UT:.2f} V, error {abs(UT - UT_TH) / UT_TH * 100:.1f} %)", body),
     Paragraph(f"Lower threshold = (1/3) × {VCC:g} = <b>{LT_TH:.2f} V</b> (measured {LT:.2f} V, error {abs(LT - LT_TH) / LT_TH * 100:.1f} %)", body),
     Paragraph(f"Hysteresis = {UT:.2f} − {LT:.2f} = <b>{HYST:.2f} V</b>;  divider current = {VCC:g} / 15 kΩ = {I_DIV * 1e3:.1f} mA", body),
     Paragraph(f"Pin 5 par Vc = 4 V: upper = 4.0 V, lower = 4/2 = 2.0 V (Table 3 se match)", body),
     Paragraph(f"LED current = (VOH − VLED) / R = ({VOH} − {VLED:g}) / 1 kΩ = <b>{I_LED * 1e3:.1f} mA</b> (NE555 output {I_OUT_MAX} mA tak)", body),
     Paragraph(f"Timing preview: monostable T = 1.1 × 100 kΩ × 10 µF = <b>{T_MONO:.1f} s</b>;  astable (Ra 10 kΩ, Rb 68 kΩ, 10 µF) f = 1.44 / (146 kΩ × 10 µF) = <b>{F_AST:.2f} Hz</b>", body),
     KeepTogether([Paragraph("Result", h2),
     Paragraph(f"NE555 ke pins pehchane gaye. {VCC:g} V supply par output {UT:.2f} V (≈ 2/3 VCC) par LOW aur {LT:.2f} V (≈ 1/3 VCC) par HIGH hua; beech me IC ne purani state yaad rakhi (hysteresis {HYST:.2f} V). Pin 5 par Vc lagane se thresholds Vc aur Vc/2 ho gaye — theory verify hui.", body)]),
     Paragraph("Precautions", h2),
     bl(["Common mistake: pin 4 (reset) khula chhodna — output random LOW ho sakta hai; hamesha +VCC se jodo.",
         "Common mistake: pin 2 aur 6 ka role ulta samajhna — pin 6 (threshold) output OFF karta hai, pin 2 (trigger) ON.",
         "Pin 5 use na ho to 10 nF capacitor GND par lagao.",
         f"Supply {VCC_MAX:g} V se zyada mat do; IC ki direction (notch) check karo.",
         "CMOS version (7555 / TLC555) ke current aur voltage numbers NE555 se alag hote hain — datasheet dekho."]),
     KeepTogether([Paragraph("555 ke 3 modes (aage ke videos)", h2),
                   tbl(["Mode", "Kaam", "Formula", "Use"], [[Paragraph(c, cell) for c in r] for r in MODES], [26 * mm, 52 * mm, 44 * mm, 36 * mm])]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>555 me kitne comparators hain?</b> — Do: threshold comparator (2/3 VCC) aur trigger comparator (1/3 VCC).",
         "<b>Naam '555' kyun?</b> — Andar ke teen 5 kΩ resistors ki wajah se mashhoor hai (divider).",
         "<b>Pin 5 (control voltage) ka kaam?</b> — Threshold levels badalna: upper = Vc, lower = Vc/2. Use na ho to 10 nF se GND.",
         "<b>Pin 7 (discharge) kya karta hai?</b> — Output LOW hote hi transistor ON hokar timing capacitor ko GND se discharge karta hai.",
         "<b>Reset pin active LOW kyun kaha jaata hai?</b> — Pin 4 ko LOW karne par output LOW ho jaata hai, baaki pins kuch bhi hon.",
         "<b>Monostable aur astable me farak?</b> — Monostable: ek trigger par ek pulse (T = 1.1RC). Astable: lagataar square wave, koi stable state nahi.",
         "<b>Pins 2 aur 6 jodne par kya banta hai?</b> — Inverting Schmitt trigger, hysteresis 1/3 VCC."])])]

SimpleDocTemplate(f"{O}/Comp09_555_Timer_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Components 09 - 555 Timer IC").build(s)
print("ok")
