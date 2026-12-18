from common import *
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





def sec(x): return f"{x:.2f} s"
s = [Paragraph("Basic Circuits 05: 555 Monostable Timer (10 s one-shot, T = 1.1 RC)", h1),
     Paragraph("EasyRGPV  •  Basic Electronic Circuits  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("NE555 timer ko monostable (one-shot) mode me jodkar 10 second ka timer design karna; push button se trigger karke output pulse ka time T CRO/stopwatch se naapna aur T = 1.1 RC se compare karna; R aur C badalne ka effect dekhna.", body),
     Paragraph("Apparatus", h2),
     bl(["NE555 timer IC (VCC 4.5–16 V, output 200 mA max), 9 V DC supply, breadboard, wires",
         "R = 91 kΩ (table ke liye 10k, 22k, 47k, 150k bhi), 10 kΩ pull-up, 470 Ω — sab ¼ W, 5 %",
         "C = 100 µF / 25 V electrolytic (±20 %), 10 µF aur 47 µF bhi; 10 nF ceramic (pin 5)",
         "Push button (START), red LED",
         "Dual-channel CRO (slow time-base / roll mode), digital multimeter (capacitance range), stopwatch"]),
     Paragraph("Theory", h2),
     Paragraph("Monostable multivibrator ki sirf ek stable state hoti hai (output LOW). Trigger milne par output ek fixed time T ke liye HIGH (quasi-stable state) hota hai aur phir apne aap LOW par lautta hai — isliye ise one-shot bhi kehte hain. 555 ke andar do comparator (2/3 VCC aur 1/3 VCC), ek flip-flop aur discharge transistor (pin 7) hota hai. Is circuit me pins 6 aur 7 jude hain aur capacitor se connected hain; pin 2 trigger input hai.", body),
     bl(["<b>Standby:</b> pin 7 ON hai aur C ko ~0 V par short rakhta hai. Output LOW, LED OFF. Pin 2 pull-up se 9 V par.",
         "<b>Trigger:</b> START dabane par pin 2 0 V par jaata hai (1/3 VCC = 3 V se neeche) → flip-flop set → output HIGH, pin 7 OFF.",
         "<b>Timing:</b> C, R se VCC ki taraf charge hota hai: Vc = VCC (1 − e<super>−t/RC</super>).",
         "<b>End:</b> Vc = 2/3 VCC par threshold comparator (pin 6) flip-flop reset karta hai → output LOW, pin 7 ON → C turant discharge.",
         "<b>Formula:</b> 2/3 VCC = VCC (1 − e<super>−T/RC</super>) → e<super>−T/RC</super> = 1/3 → T = RC ln 3 = 1.0986 RC ≈ <b>1.1 RC</b>.",
         "<b>VCC independent:</b> VCC dono taraf cancel ho jaata hai, isliye supply badalne par T nahi badalta (thresholds bhi VCC ke ratio me hain).",
         "<b>Non-retriggerable:</b> timing ke beech dobara trigger karne se T nahi badhta. Par agar pin 2 T ke end tak LOW hi rahe, to output tab tak HIGH rahega jab tak pin 2 HIGH na ho."]),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=165 * mm, height=90 * mm),
                   Paragraph("+9 V → R (91 kΩ) → pins 7+6 → C (100 µF, + side upar) → GND. Pin 2 → 10 kΩ → +9 V, aur START button pin 2 se GND. Pin 8 aur pin 4 (reset) +9 V, pin 1 GND, pin 5 → 10 nF → GND. Pin 3 → 470 Ω → LED → GND.", body)]),
     Paragraph("Procedure", h2),
     nl([f"DMM se R aur C naapo (sample: {R_M / 1e3:.1f} kΩ, {C_M * 1e6:.1f} µF).",
         "Circuit banao. Supply ON se pehle C ki polarity, IC ka notch, pin 4 → +9 V aur pin 2 ka pull-up check karo.",
         "CRO CH1 pin 3 par, CH2 capacitor (pins 6/7) par; DC coupling, 2 V/div, 1 s/div (ya roll mode).",
         "START ko ek pal (1 s se kam) dabao. Output HIGH rehne ka time T CRO se naapo; stopwatch se bhi check karo.",
         "R ko 10k, 22k, 47k, 91k, 150k se badal kar (C = 100 µF) har baar T note karo.",
         "R = 91 kΩ rakh kar C ko 10 µF, 47 µF, 100 µF se badal kar T note karo.",
         "Button ko T se zyada der (≈12 s) dabaye rakh kar dekho ki output kab LOW hota hai."]),
     KeepTogether([Paragraph("Observation Table 1 — R variation (C = 100 µF, DMM 104.2 µF, sample readings)", h2),
     tbl(["S.No", "R nominal", "R (DMM)", "T = 1.1 RC", "T measured", "Error"],
         [[k + 1, f"{q['r'] / 1e3:g} kΩ", f"{q['rm'] / 1e3:.2f} kΩ", sec(q["t"]), sec(q["tm"]), f"{q['e']:+.1f} %"] for k, q in enumerate(SWEEP)],
         [12 * mm, 26 * mm, 26 * mm, 28 * mm, 28 * mm, 22 * mm])]),
     KeepTogether([Paragraph("Observation Table 2 — C variation (R = 91 kΩ, DMM 90.4 kΩ, sample readings)", h2),
     tbl(["S.No", "C nominal", "C (DMM)", "T = 1.1 RC", "T measured"],
         [[k + 1, f"{q['c'] * 1e6:g} µF", f"{q['cm'] * 1e6:.1f} µF", sec(q["t"]), sec(q["tm"])] for k, q in enumerate(CSWEEP)],
         [12 * mm, 30 * mm, 30 * mm, 32 * mm, 32 * mm]),
     Paragraph("Note: ye sample readings hain — practical file me apni lab ki actual readings likhein. Measured T har jagah ~3 % zyada hai kyunki sample capacitor 104.2 µF nikla (electrolytic tolerance ±20 %). Button 12 s dabaye rakhne par output 12 s tak HIGH raha.", sub)]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph("Left: START dabate hi trigger 0 V, output HIGH; capacitor 0 V se exponential charge hokar 2/3 VCC (5.98 V) par pahunchta hai, tab output LOW aur C turant 0 V. Right: T vs R seedhi line (T ∝ R); sample points theory line ke thoda upar.", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"Design (T = 10 s, C = 100 µF): R = T / (1.1 C) = 10 / (1.1 × 100 × 10<super>−6</super>) = {R_DESIGN / 1e3:.1f} kΩ → standard <b>91 kΩ</b> (E24)", body),
     Paragraph(f"Check: T = 1.1 × 91 kΩ × 100 µF = <b>{T_11:.2f} s</b>  (exact RC ln 3 = {T_EXACT:.2f} s)", body),
     Paragraph(f"Measured: T = {T_M:.2f} s → error = {ERR:+.1f} %  (C = 104.2 µF se 10.01 × 104.2/100 × 90.4/91 ≈ 10.36 s; chip ka asli threshold 5.98 V hai, 6 V nahi, isliye {T_M:.2f} s)", body),
     Paragraph(f"Agar 100 kΩ (E12) lagaya: T = 1.1 × 100k × 100 µF = {T_IF_100K:.0f} s.  1 s timer 10 kΩ ke saath: C = 1/(1.1 × 10k) ≈ {C_FOR_1S * 1e6:.0f} µF.", body),
     Paragraph(f"LED current = (7.5 − 2.0)/470 = {I_LED * 1e3:.1f} mA (555 limit 200 mA) ✓;  button dabane par pull-up current = 9 V/10 kΩ = {I_PU * 1e3:.1f} mA ✓", body),
     Paragraph(f"Charging current: shuru me 9 V/90.4 kΩ = {I_CH_START * 1e6:.0f} µA, threshold ke paas (9 − 5.98)/90.4 kΩ = {I_CH_END * 1e6:.0f} µA. R = 1 MΩ par sirf {I_CH_END_1M * 1e6:.1f} µA bachta — electrolytic leakage ke barabar ho sakta hai.", body),
     KeepTogether([Paragraph("Result", h2),
     Paragraph(f"555 monostable timer successfully bana. R = 91 kΩ, C = 100 µF par theory T = {T_11:.2f} s; measured T = {T_M:.2f} s ({ERR:+.1f} %, capacitor tolerance ki wajah se). T, R aur C dono ke seedhe proportional mila (R double → T double).", body)]),
     Paragraph("Precautions &amp; Common Mistakes", h2),
     bl(["<b>Pin 2 pull-up nahi:</b> pin 2 floating — noise se khud trigger. 10 kΩ se +9 V par rakho.",
         "<b>Button T se zyada der dabana:</b> pin 2 LOW rahe to output HIGH hi rehta hai. Trigger pulse T se chhota rakho.",
         f"<b>R bahut bada (1 MΩ+):</b> threshold ke paas sirf ~{I_CH_END_1M * 1e6:.0f} µA; electrolytic leakage se timing bahut lambi ya kabhi khatam na ho.",
         "<b>Pin 4 (reset) khula:</b> timing beech me kat sakti hai — +9 V se jodo.",
         "<b>Electrolytic C ulta:</b> leakage, garam, phoolna — + side pins 6/7 ki taraf.",
         "<b>LED bina resistor:</b> 555 output 200 mA tak de sakta hai — LED jal jaati hai.",
         "Supply 4.5–16 V ke andar; CRO DC coupling par rakho."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>Monostable multivibrator kya hai?</b> — Ek stable state (LOW) aur ek quasi-stable state (HIGH); trigger par ek fixed width ka pulse deta hai (one-shot).",
         "<b>Pulse width formula?</b> — T = 1.1 RC.",
         "<b>1.1 kahan se aaya?</b> — C 0 se 2/3 VCC tak: T = RC ln 3 = 1.0986 RC.",
         "<b>VCC badalne par T?</b> — nahi badalta; thresholds VCC ke ratio (1/3, 2/3) me hain.",
         "<b>Trigger kab hota hai?</b> — Jab pin 2 ki voltage 1/3 VCC se neeche jaaye.",
         "<b>Pin 7 ka kaam?</b> — Standby me C ko discharge (0 V) karke rakhna; timing ke end me C ko khaali karna.",
         "<b>Retrigger karne se kya hota hai?</b> — 555 non-retriggerable hai; timing ke beech trigger ka asar nahi.",
         "<b>Pin 5 par 10 nF kyun?</b> — Control voltage (2/3 VCC) ko noise se bachaane ke liye.",
         "<b>Uses?</b> — Timer, staircase light, switch debounce, missing-pulse detector, PWM, frequency divider."])])]

SimpleDocTemplate(f"{O}/Ckt05_555_Monostable_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Basic Circuits 05 - 555 Monostable Timer").build(s)
print("ok")
