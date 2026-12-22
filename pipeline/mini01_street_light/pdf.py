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
sub = ParagraphStyle("s", parent=body, textColor=colors.HexColor("#555555"))

def bl(items): return ListFlowable([Paragraph(t, body) for t in items], bulletType="bullet", leftIndent=14)
def nl(items): return ListFlowable([Paragraph(t, body) for t in items], bulletType="1", leftIndent=16)

def tbl(head, rows, cw):
    t = Table([head] + rows, colWidths=cw)
    t.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), "DV"), ("FONTNAME", (0, 0), (-1, 0), "DVB"), ("FONTNAME", (-1, 1), (-1, -1), "DVB"),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#FDE8D7")), ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                           ("ALIGN", (0, 0), (-1, -1), "CENTER"), ("FONTSIZE", (0, 0), (-1, -1), 9)]))
    return t

def kohm(r): return f"{r / 1e3:.1f}"
PAR = RB * RF / (RB + RF)
EV = [q for q in OBS if q["phase"] == "Evening"]; MO = [q for q in OBS if q["phase"] == "Morning"]
def orows(qs, k0): return [[k0 + k + 1, q["phase"], q["lux"], kohm(q["r"]), f"{q['va']:.2f}", f"{q['vb']:.2f}", "ON" if q["on"] else "OFF"] for k, q in enumerate(qs)]

s = [Paragraph("Mini Project 01: Automatic Street Light using LDR and LM358 (with Hysteresis)", h1),
     Paragraph("EasyRGPV  •  Mini Projects for Engineering Students  •  Theory notes", sub),
     Paragraph("Aim", h2),
     Paragraph("To design and build an automatic street light that switches a lamp ON at dusk and OFF at dawn without any manual switch, using an LDR light sensor, an LM358 comparator with hysteresis, a BC547 transistor and a 12 V relay; and to calculate and verify the ON and OFF light levels.", body),
     Paragraph("Components", h2),
     bl(["LDR (GL5528 type, CdS): about 8–20 kΩ at 10 lux, 1 MΩ or more in darkness",
         "Resistors: R1 = 10 kΩ, RA = 10 kΩ, RB = 6.8 kΩ (or a 10 kΩ preset to adjust), RF = 47 kΩ, R4 = 4.7 kΩ",
         "LM358 dual op-amp (one half used as a comparator), BC547 NPN transistor",
         "12 V relay (400 Ω coil, contacts rated well above the lamp current), 1N4007 diode",
         "12 V, 5 W LED lamp, 12 V 1 A DC adapter, multimeter, lux meter (or a phone lux-meter app), breadboard or PCB"]),
     Paragraph("Theory", h2),
     bl(["<b>LDR (light dependent resistor):</b> a cadmium sulphide (CdS) cell whose resistance falls as light increases. A common model is R = R<sub>10</sub> × (E / 10 lux)<super>−γ</super>; here R<sub>10</sub> = 15 kΩ and γ = 0.6, so it is about "
         + f"{kohm(float(r_ldr(300)))} kΩ at 300 lux, {kohm(float(r_ldr(10)))} kΩ at 10 lux and {kohm(float(r_ldr(1)))} kΩ at 1 lux.",
         "<b>Sensor divider:</b> the LDR (top) and R1 (bottom) form a voltage divider. V<sub>A</sub> = 12 × R1 / (R1 + R<sub>LDR</sub>). As it gets darker, R<sub>LDR</sub> rises and V<sub>A</sub> falls.",
         f"<b>Comparator:</b> the LM358 has no negative feedback, so its output is either LOW (about 0 V) or HIGH (about {VOH} V, i.e. 1.5 V below the supply). V<sub>A</sub> goes to the inverting input (pin 2) and the reference V<sub>B</sub> goes to the non-inverting input (pin 3). When V<sub>A</sub> &lt; V<sub>B</sub> the output goes HIGH and the lamp turns ON.",
         f"<b>Hysteresis (Schmitt trigger):</b> RF (47 kΩ) feeds the output back to node B. With the output LOW, RF is in parallel with RB and V<sub>B</sub> = {VL:.2f} V. With the output HIGH, RF pulls B up to {VU:.2f} V. So the lamp turns ON when V<sub>A</sub> falls below {VL:.2f} V but turns OFF only when V<sub>A</sub> rises above {VU:.2f} V. The {HYST:.2f} V gap stops the relay from chattering at dusk, when the light changes slowly and noisily.",
         "<b>Driver:</b> the LM358 output cannot supply a relay coil, so it drives the BC547 through R4. The transistor works as a saturated switch. The relay's normally open (NO) contact switches the lamp.",
         "<b>Flyback diode:</b> when the transistor turns off, the coil's stored energy produces a large reverse voltage spike (back-EMF). The 1N4007 across the coil, with its band towards +12 V, gives this current a safe path."]),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=170 * mm, height=86.5 * mm),
                   Paragraph("+12 V → LDR → node A → R1 → GND; node A → LM358 pin 2 (−). +12 V → RA → node B → RB → GND; node B → pin 3 (+); RF from pin 1 (output) to node B. Pin 8 → +12 V, pin 4 → GND. Pin 1 → R4 → BC547 base; emitter → GND; collector → relay coil → +12 V; 1N4007 across the coil (cathode to +12 V). Relay NO contact in series with the 12 V lamp.", body)]),
     Paragraph("Procedure", h2),
     nl(["Assemble the circuit with the supply OFF. Check the BC547 pins (E-B-C with the flat face towards you), the diode band and the LM358 pin 1 notch.",
         "Mount the LDR facing the sky, shielded so that the lamp's own light cannot fall on it.",
         "Switch on the 12 V supply. Measure V<sub>A</sub> (node A) and V<sub>B</sub> (pin 3) with a multimeter, and the light level with a lux meter.",
         "Reduce the light slowly (evening test, e.g. by covering the LDR). Note the light level, V<sub>A</sub>, V<sub>B</sub> and the lamp state at each step, and the level at which the relay clicks ON.",
         "Increase the light slowly (morning test). Note the level at which the lamp turns OFF.",
         "Compare the measured ON/OFF levels with the calculated values. To change the switch-on level, replace RB with a 10 kΩ preset."]),
     KeepTogether([Paragraph("Observation Table (sample readings)", h2),
     tbl(["S.No", "Test", "Light (lux)", "R_LDR (kΩ)", "V_A (V)", "V_B (V)", "Lamp"], orows(EV, 0) + orows(MO, len(EV)),
         [12 * mm, 22 * mm, 22 * mm, 26 * mm, 22 * mm, 22 * mm, 20 * mm]),
     Paragraph("At 10 lux the lamp is OFF in the evening test but ON in the morning test: this is hysteresis. These are sample readings computed from the LDR model; write your own lab readings in your practical file.", sub)]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph(f"Left: LDR resistance against light (log–log), with the ON level ({kohm(R_ON)} kΩ) and OFF level ({kohm(R_OFF)} kΩ). Right: lamp state against light. Going darker, the lamp turns ON at {LUX_ON:.1f} lux; going brighter, it turns OFF at {LUX_OFF:.1f} lux. Between these levels (shaded band) the lamp keeps its previous state.", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"Lamp OFF (output ≈ 0 V): RB ∥ RF = 6.8 × 47 / 53.8 = {PAR / 1e3:.2f} kΩ; V<sub>B</sub> = 12 × {PAR / 1e3:.2f} / (10 + {PAR / 1e3:.2f}) = <b>{VL:.2f} V</b>", body),
     Paragraph(f"Switch ON when V<sub>A</sub> &lt; {VL:.2f} V: R<sub>LDR</sub> &gt; R1 × (12 / V<sub>B</sub> − 1) = 10 × (12 / {VL:.2f} − 1) = <b>{kohm(R_ON)} kΩ</b> → E = 10 × ({R_ON / 1e3:.1f} / 15)<super>−1/0.6</super> ≈ <b>{LUX_ON:.1f} lux</b>", body),
     Paragraph(f"Lamp ON (output ≈ {VOH} V): V<sub>B</sub> = (12/RA + {VOH}/RF) / (1/RA + 1/RB + 1/RF) = <b>{VU:.2f} V</b>", body),
     Paragraph(f"Switch OFF when V<sub>A</sub> &gt; {VU:.2f} V: R<sub>LDR</sub> &lt; 10 × (12 / {VU:.2f} − 1) = <b>{kohm(R_OFF)} kΩ</b> → ≈ <b>{LUX_OFF:.1f} lux</b>. Hysteresis = {VU:.2f} − {VL:.2f} = <b>{HYST:.2f} V</b>", body),
     Paragraph(f"Base current: I<sub>B</sub> = ({VOH} − {VBE}) / 4.7 kΩ = <b>{IB * 1e3:.2f} mA</b>. Coil current: I<sub>C</sub> = (12 − {VCE_SAT}) / 400 = <b>{IC * 1e3:.1f} mA</b>. Forced β = {IC * 1e3:.1f} / {IB * 1e3:.2f} ≈ {BETA_F:.0f}, far below the BC547 minimum h<sub>FE</sub> ({BETA_MIN}), so the transistor is saturated.", body),
     Paragraph(f"Lamp current = 5 W / 12 V = {I_LAMP:.2f} A (through the relay contact). Reference divider current ≈ 12 / (10 k + 6.8 k) = {I_REF * 1e3:.2f} mA.", body),
     KeepTogether([Paragraph("Result", h2),
     Paragraph(f"The automatic street light was built. The lamp switched ON at about {LUX_ON:.1f} lux (LDR ≈ {kohm(R_ON)} kΩ) while getting darker and OFF at about {LUX_OFF:.1f} lux (LDR ≈ {kohm(R_OFF)} kΩ) while getting brighter. The {HYST:.2f} V hysteresis gave clean switching with no flicker. (Exact light levels depend on your LDR; adjust with a preset in place of RB.)", body)]),
     Paragraph("Precautions &amp; Common Mistakes", h2),
     bl(["<b>Lamp light reaching the LDR:</b> the lamp turns ON, lights the LDR, turns itself OFF, and repeats (oscillation). Shield the LDR and point it at the sky.",
         "<b>No hysteresis resistor (RF):</b> with a single threshold the relay chatters at dusk.",
         "<b>Flyback diode missing or reversed:</b> missing, the coil spike can destroy the BC547; reversed, it shorts the coil supply when the transistor turns on.",
         "<b>Relay driven directly from the op-amp:</b> the LM358 cannot supply about 30 mA reliably; always use the transistor stage.",
         "<b>Wrong transistor pins:</b> check E-B-C for your BC547 package.",
         "<b>Mains lamp:</b> for a 230 V lamp use a relay rated for mains, an insulated relay module, a fuse, and never touch the contacts with power on."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>What is an LDR and what is it made of?</b> — A light dependent resistor made of cadmium sulphide; its resistance falls as light increases.",
         "<b>Why is the LDR placed at the top of the divider here?</b> — So that V<sub>A</sub> falls in the dark; with V<sub>A</sub> on the inverting input, the output goes HIGH in the dark.",
         "<b>What is a comparator?</b> — An op-amp without negative feedback that gives a HIGH or LOW output depending on which input is higher.",
         "<b>What is hysteresis and why is it needed?</b> — Two different switching levels (ON and OFF) created by positive feedback; it prevents flicker and relay chatter at dusk.",
         "<b>Is RF negative or positive feedback?</b> — Positive feedback (output to the non-inverting input).",
         "<b>Why is a transistor used between the LM358 and the relay?</b> — The relay coil needs about 30 mA; the transistor provides it, switched by about 2 mA of base current.",
         "<b>What does the diode across the relay coil do?</b> — It is a flyback (freewheeling) diode that absorbs the back-EMF when the coil turns off.",
         "<b>How can you change the light level at which the lamp turns ON?</b> — Change V<sub>B</sub>: replace RB with a preset (or change R1).",
         "<b>Name other uses of this circuit.</b> — Automatic garden lights, night lamps, dark-activated alarms, solar street-light controllers."])])]

SimpleDocTemplate(f"{O}/Mini01_Street_Light_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Mini Project 01 - Automatic Street Light (LDR)").build(s)
print("ok")
