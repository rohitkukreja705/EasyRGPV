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





def ms(x): return f"{x * 1000:.0f} ms"
s = [Paragraph("Basic Circuits 04: 555 Astable LED Blinker (≈1 Hz, alternate flasher)", h1),
     Paragraph("EasyRGPV  •  Basic Electronic Circuits  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("NE555 timer ko astable (free-running) mode me jodkar lagbhag 1 Hz ka LED blinker design karna; CRO se HIGH time (tH), LOW time (tL), frequency aur duty cycle naap kar formula se compare karna; RB badalne par frequency ka effect dekhna.", body),
     Paragraph("Apparatus", h2),
     bl(["NE555 timer IC (VCC 4.5–16 V, output 200 mA max), 9 V DC supply, breadboard, wires",
         "RA = 4.7 kΩ, RB = 68 kΩ (table ke liye 22k, 33k, 47k, 100k bhi), sab ¼ W, 5 %",
         "C = 10 µF / 25 V electrolytic (±20 %), 10 nF ceramic (pin 5)",
         "Red LED + green LED, 2 × 470 Ω",
         "Dual-channel CRO, digital multimeter (capacitance range), stopwatch"]),
     Paragraph("Theory", h2),
     Paragraph("Astable multivibrator ki koi stable state nahi hoti — output apne aap HIGH aur LOW ke beech badalta rehta hai, isliye isse free-running oscillator kehte hain. 555 ke andar do comparator (levels 2/3 VCC aur 1/3 VCC), ek flip-flop aur ek discharge transistor (pin 7) hota hai. Pins 2 aur 6 dono capacitor se jude hain.", body),
     bl(["<b>Charging (output HIGH):</b> C, RA + RB se hokar VCC ki taraf charge hota hai. Pin 7 OFF hai.",
         "<b>C = 2/3 VCC:</b> threshold comparator (pin 6) flip-flop reset karta hai → output LOW, pin 7 ON (GND se juda).",
         "<b>Discharging (output LOW):</b> C sirf RB se pin 7 me discharge hota hai. RA ka current bhi seedha pin 7 me jaata hai.",
         "<b>C = 1/3 VCC:</b> trigger comparator (pin 2) flip-flop set karta hai → output HIGH, pin 7 OFF → cycle dobara.",
         "<b>Timing:</b> RC circuit me 1/3 se 2/3 tak ka time = RC·ln 2 = 0.693 RC. Isliye tH = 0.693 (RA + RB) C, tL = 0.693 RB C, T = 0.693 (RA + 2RB) C, f = 1.44 / ((RA + 2RB) C).",
         "<b>Duty cycle:</b> D = tH / T = (RA + RB)/(RA + 2RB). Charge path (RA + RB) hamesha discharge path (RB) se bada hai, isliye D &gt; 50 %. Lagbhag 50 % ke liye RB ke across diode laga kar RA = RB lete hain.",
         f"<b>Pehla cycle:</b> power ON par C 0 V se shuru hota hai, isliye pehla HIGH = (RA + RB) C ln 3 ≈ 1.1 (RA + RB) C — baaki se lamba.",
         f"<b>Alternate flasher:</b> red LED pin 3 se GND (HIGH me ON); green LED +9 V se pin 3 (LOW me ON). Output HIGH ({VOH} V) par green LED + resistor ke across sirf {V_LED2_WHEN_HIGH:.1f} V bachta hai, jo LED ke {VF2} V se kam hai — isliye green OFF."]),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=165 * mm, height=90 * mm),
                   Paragraph("+9 V → RA → pin 7 → RB → pins 2+6 → C (+ side upar) → GND. Pin 8 aur pin 4 (reset) +9 V, pin 1 GND, pin 5 → 10 nF → GND. Pin 3 → 470 Ω → red LED → GND; +9 V → 470 Ω → green LED → pin 3.", body)]),
     Paragraph("Procedure", h2),
     nl([f"DMM se RA, RB aur C naapo (sample: {RA_M / 1e3:.2f} kΩ, {RB_M / 1e3:.1f} kΩ, {C_M * 1e6:.1f} µF).",
         "Circuit banao. Supply ON se pehle C ki polarity, IC ka notch aur pin 4 → +9 V check karo.",
         "CRO CH1 pin 3 par, CH2 capacitor (pins 2/6) par; DC coupling, 2 V/div, 0.2 s/div.",
         "Output waveform se tH aur tL naapo; capacitor waveform ke upar-neeche levels (≈ 6 V, 3 V) note karo.",
         "Stopwatch se 60 s me red LED ke blink gino aur f = blinks/60 se compare karo.",
         "RB ko 22k, 33k, 47k, 68k, 100k se badal kar har baar tH, tL aur f note karo."]),
     KeepTogether([Paragraph("Observation Table 1 — RA = 4.7 kΩ, RB = 68 kΩ, C = 10 µF (sample readings)", h2),
     tbl(["", "tH", "tL", "T", "f", "Duty"],
         [["Theory (0.693 formula)", ms(TH), ms(TL), ms(T), f"{FREQ:.2f} Hz", f"{DUTY * 100:.1f} %"],
          ["CRO (sample)", ms(TH_M), ms(TL_M), ms(T_M), f"{F_M:.2f} Hz", f"{DUTY_M * 100:.1f} %"]],
         [44 * mm, 22 * mm, 22 * mm, 24 * mm, 24 * mm, 22 * mm]),
     Paragraph(f"Stopwatch: 60 s me {BLINKS_60} blink → f ≈ {BLINKS_60 / 60:.2f} Hz.  Capacitor levels (CRO): {UT:.2f} V aur {LT:.2f} V.  Pehla HIGH (power ON ke baad): {T_FIRST_M:.2f} s.", sub)]),
     KeepTogether([Paragraph("Observation Table 2 — RB variation (RA = 4.7 kΩ, C = 10 µF, sample readings)", h2),
     tbl(["S.No", "RB", "tH (CRO)", "tL (CRO)", "f theory", "f measured", "Duty"],
         [[k + 1, f"{r['rb'] / 1e3:g} kΩ", ms(r["thm"]), ms(r["tlm"]), f"{r['f']:.2f} Hz", f"{r['fm']:.2f} Hz", f"{r['dm']:.1f} %"] for k, r in enumerate(SWEEP)],
         [12 * mm, 20 * mm, 24 * mm, 24 * mm, 24 * mm, 26 * mm, 20 * mm]),
     Paragraph("Note: ye sample readings hain — practical file me apni lab ki actual readings likhein. Measured f thoda kam hai kyunki sample capacitor 10.6 µF nikla (electrolytic tolerance ±20 %).", sub)]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph("Left: capacitor voltage 1/3 VCC aur 2/3 VCC ke beech exponential charge/discharge karta hai; output square wave hai (pehla HIGH lamba). Right: RB badhne par frequency ghatati hai; sample points theory curve ke paas, thoda neeche.", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"Design (f = 1 Hz, C = 10 µF, RA = 4.7 kΩ): RB = (1.44/(f·C) − RA)/2 = (144 k − 4.7 k)/2 = {RB_DESIGN / 1e3:.2f} kΩ → standard <b>68 kΩ</b>", body),
     Paragraph(f"tH = 0.693 × (4.7k + 68k) × 10 µF = <b>{ms(TH)}</b>;  tL = 0.693 × 68k × 10 µF = <b>{ms(TL)}</b>", body),
     Paragraph(f"T = {ms(T)} → f = 1/T = <b>{FREQ:.2f} Hz</b> (shortcut 1.44/((RA+2RB)C) = {F_SHORTCUT:.3f} Hz);  D = 72.7/140.7 = <b>{DUTY * 100:.1f} %</b>", body),
     Paragraph(f"Measured: f = 1/{T_M:.3f} s = {F_M:.2f} Hz → error = {ERR:+.1f} % (C = {C_M * 1e6:.1f} µF se f ≈ 1.03 × 10/10.6 ≈ 0.97 Hz — mil gaya)", body),
     Paragraph(f"LED currents: red = (7.5 − 2.0)/470 = {I_LED1 * 1e3:.1f} mA;  green = (9 − 2.1 − 0.1)/470 = {I_LED2 * 1e3:.1f} mA (555 limit 200 mA) ✓", body),
     Paragraph(f"Pin 7 discharge current = 9 V / 4.7 kΩ = {I_DIS * 1e3:.2f} mA ✓ (RA = 100 Ω hota to {I_DIS_RA0 * 1e3:.0f} mA — galat)", body),
     KeepTogether([Paragraph("Result", h2),
     Paragraph(f"555 astable LED blinker successfully bana. RA = 4.7 kΩ, RB = 68 kΩ, C = 10 µF par theory f = {FREQ:.2f} Hz aur duty {DUTY * 100:.1f} %; measured f = {F_M:.2f} Hz ({BLINKS_60} blink/minute), tH = {ms(TH_M)}, tL = {ms(TL_M)}, duty {DUTY_M * 100:.1f} %. Difference {abs(ERR):.1f} % capacitor tolerance ki wajah se. RB badhane par frequency ghati aur duty 50 % ki taraf aayi, par 50 % se upar hi rahi.", body)]),
     Paragraph("Precautions &amp; Common Mistakes", h2),
     bl(["<b>Pin 4 (reset) khula:</b> noise se output random LOW ho jaata hai — hamesha VCC se jodo.",
         "<b>Electrolytic C ulta:</b> leakage, garam, phoolna — + side pins 2/6 ki taraf, − GND.",
         f"<b>RA bahut chhota:</b> discharge ke waqt VCC/RA current pin 7 me; RA = 100 Ω par ~{I_DIS_RA0 * 1e3:.0f} mA — RA ≥ 1 kΩ rakho.",
         "<b>LED bina resistor:</b> 555 output 200 mA tak de sakta hai — LED jal jaati hai.",
         "<b>50 % duty ki ummeed:</b> basic astable me tH &gt; tL hamesha; 50 % ke liye diode across RB.",
         "Supply 4.5–16 V ke andar; IC ka notch (pin 1) dhyaan se; CRO DC coupling par rakho warna levels galat dikhte hain."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>Astable multivibrator kya hai?</b> — Jiski koi stable state nahi; bina trigger ke square wave deta hai (free-running).",
         "<b>Capacitor kin voltages ke beech charge/discharge hota hai?</b> — 1/3 VCC aur 2/3 VCC (9 V par 3 V ↔ 6 V).",
         "<b>0.693 kya hai?</b> — ln 2; RC circuit ka 1/3 se 2/3 tak jaane ka time RC ln 2 hai.",
         "<b>Frequency formula?</b> — f = 1.44 / ((RA + 2RB) C).",
         "<b>Duty cycle 50 % se kam kyun nahi ho sakta?</b> — Charge RA + RB se, discharge sirf RB se → tH &gt; tL.",
         "<b>50 % duty kaise paayein?</b> — RB ke across diode (charge sirf RA se), aur RA = RB.",
         "<b>Pin 5 par 10 nF kyun?</b> — Control voltage ko noise se bachaane ke liye; thresholds stable rehte hain.",
         "<b>Pehla pulse lamba kyun?</b> — C 0 V se 2/3 VCC tak jaata hai: t = 1.1 (RA + RB) C.",
         "<b>Uses?</b> — LED flasher, clock pulse, tone generator/buzzer, PWM, indicator lights."])])]

SimpleDocTemplate(f"{O}/Ckt04_555_Astable_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Basic Circuits 04 - 555 Astable LED Blinker").build(s)
print("ok")
