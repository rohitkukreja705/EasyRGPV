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





def sv(x): return "— (open)" if x is None else ("0" if x == 0 else f"{x:+.1f}")
s = [Paragraph("Basic Circuits 07: H-Bridge Motor Driver (L293D) — Forward, Reverse, Brake &amp; Coast", h1),
     Paragraph("EasyRGPV  •  Basic Electronic Circuits  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("H-bridge ka 4-switch principle samajhna; L293D IC se ek DC motor ko forward, reverse, brake aur coast mode me chalana; motor terminals ka voltage aur current naap kar IC ka internal voltage drop, motor speed aur power loss calculate karna.", body),
     Paragraph("Apparatus", h2),
     bl(["L293D motor driver IC (16-pin DIP, built-in clamp diodes), breadboard, connecting wires",
         f"Small DC motor (armature resistance Ra = {RA:.0f} Ω, DMM se naapa)",
         "9 V DC supply (motor, pin 8) aur 5 V DC supply (logic, pin 16)",
         "Arduino Uno (D7, D8 direction, D9 PWM enable) — ya 3 SPDT slide switches",
         "Digital multimeter (DC voltage, DC current)"]),
     Paragraph("Theory", h2),
     Paragraph("DC motor ki ghoomne ki direction uske armature current ki direction par depend karti hai. Direction ulti karne ke liye motor ke terminals par voltage ki polarity ulti karni padti hai. H-bridge chaar switches (S1, S2, S3, S4) ka circuit hai jiske beech me motor lagi hoti hai — diagram ka shape angrezi ke 'H' jaisa dikhta hai.", body),
     bl(["<b>Forward:</b> S1 (upar-left) + S4 (neeche-right) ON → current +9 V → A → motor → B → GND.",
         "<b>Reverse:</b> S3 (upar-right) + S2 (neeche-left) ON → current B se A — polarity ulti, battery wahi.",
         "<b>Shoot-through:</b> ek hi leg ke dono switch (S1 + S2 ya S3 + S4) ON → supply seedha GND se short. Discrete transistor bridge me ye sabse badi galti hai; switching ke beech thoda 'dead time' rakha jaata hai.",
         "<b>L293D:</b> isme 4 half-bridge (2 poore H-bridge) hain. Har output (OUT) ya high hai ya low, isliye same-leg short logic se hi nahi hota. VS (pin 8) = 4.5–36 V motor supply, VCC1 (pin 16) = 5 V logic. Output current 600 mA continuous per channel (1.2 A peak).",
         "<b>Brake vs coast:</b> IN1 = IN2 (dono 0 ya dono 1) → motor ke dono terminal same voltage par → motor ka back-EMF khud ko short karke jaldi rukti hai (brake). EN = 0 → outputs high-impedance (open) → motor friction se dheere rukti hai (coast).",
         "<b>Speed control:</b> EN pin par PWM — duty cycle zyada = average power zyada = speed zyada.",
         f"<b>Voltage drop:</b> L293D ke andar ke bipolar transistors high side par ~{V_HI_DROP} V aur low side par ~{V_LO_DROP} V kha lete hain (datasheet: 1 A par typ. 1.4 V aur 1.2 V). Isliye motor ko VS − {V_DROP:.1f} V milta hai."]),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=165 * mm, height=96 * mm),
                   Paragraph("Left: concept — S1 + S4 ON, current A → B (forward). Right: L293D — pin 1 EN1 ← D9 (PWM), pin 2 IN1 ← D7, pin 7 IN2 ← D8, motor pin 3 (OUT1) aur pin 6 (OUT2) ke beech, pin 8 VS = +9 V, pin 16 VCC1 = +5 V, pins 4, 5, 12, 13 = GND. Arduino GND, 9 V supply ka (−) aur IC GND common hone chahiye.", body)]),
     Paragraph("Procedure", h2),
     nl([f"DMM (Ω range) se motor ka armature resistance naapo (sample: {RA:.0f} Ω).",
         "Supply OFF rakh kar circuit banao. IC ka notch, pin 8 (9 V), pin 16 (5 V) aur sab GND connections check karo.",
         "EN1 = 1 karo. IN1 = 1, IN2 = 0 dekar OUT1 aur OUT2 ka voltage (GND se), motor voltage (OUT1 − OUT2) aur series current note karo; direction dekho.",
         "IN1 = 0, IN2 = 1 karke repeat karo — motor voltage ka sign aur direction ulta hona chahiye.",
         "IN1 = IN2 = 0 aur IN1 = IN2 = 1 (brake) aur EN1 = 0 (coast) try karo; motor rukne ka time compare karo.",
         "Motor voltage aur VS ka farak = IC drop calculate karo."]),
     KeepTogether([Paragraph("Observation Table — VS = 9 V, motor no-load (sample readings)", h2),
     tbl(["S.No", "EN", "IN1", "IN2", "OUT1 / OUT2", "V motor (V)", "I (mA)", "Motor"],
         [[k + 1, q["en"], q["a"], q["b"], f"{q['o1']} / {q['o2']}", sv(q["vm"]), f"{q['i'] * 1000:.0f}", q["st"]] for k, q in enumerate(TT)],
         [11 * mm, 11 * mm, 11 * mm, 11 * mm, 24 * mm, 24 * mm, 18 * mm, 40 * mm]),
     Paragraph(f"H ≈ {OUT_H:.1f} V, L ≈ {OUT_L:.1f} V (GND se, forward running par), Z = high impedance (open). Note: ye sample readings hain — practical file me apni lab ki actual readings likhein.", sub)]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph(f"Left: ek sequence — forward (+{VM:.1f} V), brake (0 V, speed jaldi zero), reverse (−{VM:.1f} V), coast (open, speed dheere girti) — speed curve sample model hai. Right: supply vs motor voltage — L293D line ideal se hamesha {V_DROP:.1f} V neeche; 5 V par sirf {SUP[0]['pct']} %, 12 V par {SUP[2]['pct']} %.", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"Motor voltage: V<sub>M</sub> = VS − (V<sub>high</sub> + V<sub>low</sub>) = 9 − ({V_HI_DROP} + {V_LO_DROP}) = <b>{VM:.1f} V</b>  (= OUT1 − OUT2 = {OUT_H:.1f} − {OUT_L:.1f})", body),
     Paragraph(f"Back EMF: E = V<sub>M</sub> − I·Ra = {VM:.1f} − {I0:.2f} × {RA:.0f} = {VM - I0 * RA:.2f} V;  speed N = E / Ke = {VM - I0 * RA:.2f} / {KE} = <b>{RPM:.0f} rpm</b> (sample motor, Ke = {KE} V/rpm)", body),
     Paragraph(f"Power: motor me {VM:.1f} × {I0:.2f} = {P_MOT:.3f} W;  L293D me {V_DROP:.1f} × {I0:.2f} = {P_IC:.3f} W;  supply se motor tak efficiency = {VM:.1f}/9 = {EFF * 100:.0f} %", body),
     Paragraph(f"Stall (shaft pakad li, E = 0): I ≈ {VM:.1f} / {RA:.0f} = <b>{I_STALL:.3f} A</b> → L293D ki 600 mA continuous rating se zyada (estimate).", body),
     Paragraph(f"Doosri supply par: 5 V → {SUP[0]['vm']:.1f} V ({SUP[0]['rpm']} rpm);  12 V → {SUP[2]['vm']:.1f} V ({SUP[2]['rpm']} rpm).", body),
     KeepTogether([Paragraph("Result", h2),
     Paragraph(f"L293D H-bridge se motor ki direction sirf IN1/IN2 logic se badli: forward par motor voltage +{VM:.1f} V aur reverse par −{VM:.1f} V mila. IN1 = IN2 par motor brake hui (jaldi ruki), EN = 0 par coast (dheere ruki). 9 V me se {V_DROP:.1f} V IC ke andar drop hua.", body)]),
     Paragraph("Precautions &amp; Common Mistakes", h2),
     bl(["<b>Common GND nahi:</b> Arduino GND aur motor supply ka (−) alag → logic levels float, motor random chalti hai.",
         "<b>Motor Arduino ke 5 V pin se:</b> motor ka starting current board ko reset kar deta hai — motor ke liye alag supply pin 8 par.",
         f"<b>Low supply:</b> 5 V par L293D se motor ko sirf ~{SUP[0]['vm']:.1f} V; motor ke rating se ~2.5 V zyada VS do (limit ke andar).",
         f"<b>Bada motor:</b> stall current ({I_STALL:.2f} A) 600 mA se upar → IC garam / thermal shutdown. Bade motor ke liye L298N ya MOSFET H-bridge, aur IC ke GND pins ko heat sink ki tarah copper area.",
         "<b>Shoot-through:</b> discrete bridge me S1 + S2 (ya S3 + S4) kabhi saath ON nahi; direction badalne se pehle dono band karo.",
         "<b>L293 (bina D):</b> internal diodes nahi — bahar se 4 flyback diodes lagao.",
         "Direction achanak full speed par mat badlo — pehle brake, phir reverse; current spike kam hota hai."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>H-bridge kya hai?</b> — 4 switches ka circuit jisse motor par dono polarity ka voltage lag sakta hai; shape 'H' jaisa.",
         "<b>Motor ki direction kaise badalti hai?</b> — Terminal voltage ki polarity ulti karke (S1+S4 ↔ S3+S2).",
         "<b>Shoot-through kya hai?</b> — Ek hi leg ke upar-neeche dono switch ON → supply short.",
         "<b>Brake aur coast me farak?</b> — Brake: dono terminal same voltage, back-EMF short → turant rukti. Coast: outputs open → friction se dheere.",
         "<b>L293D me 'D' ka matlab?</b> — Built-in clamp (flyback) diodes.",
         "<b>L293D kitne motor chala sakta hai?</b> — 2 DC motor (dono direction) ya 4 motor ek direction me; 600 mA per channel.",
         "<b>Pin 8 aur pin 16 me farak?</b> — Pin 8 VS motor supply (4.5–36 V), pin 16 VCC1 logic 5 V.",
         "<b>Speed control kaise?</b> — EN pin par PWM; duty cycle se average power badalti hai.",
         "<b>Motor ko poora 9 V kyun nahi milta?</b> — L293D ke bipolar output transistors ~2.4 V drop karte hain; MOSFET driver me drop kam hota hai."])])]

SimpleDocTemplate(f"{O}/Ckt07_HBridge_Motor_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Basic Circuits 07 - H-Bridge Motor Driver (L293D)").build(s)
print("ok")
