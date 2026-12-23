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
circuit(f"{O}/circuit_light.png", fg=(20, 30, 50), accent=(200, 70, 10), bg=(255, 255, 255, 255), meter=(31, 111, 209), level=33, water=(170, 210, 245))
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

ma = lambda i: f"{i * 1e3:.2f}"
def orow(k, q): return [k + 1, q["level"], f"{q['pct']:.0f}", q["n"], ", ".join(LED_COL[j] for j in range(4) if q["leds"][j]) or "none", "ON" if q["buzzer"] else "OFF", f"{q['i'] * 1e3:.1f}"]

s = [Paragraph("Mini Project 02: Water Level Indicator using BC547 Transistors (with Full-Tank Buzzer)", h1),
     Paragraph("EasyRGPV  •  Mini Projects for Engineering Students  •  Theory notes", sub),
     Paragraph("Aim", h2),
     Paragraph("To design and build a water level indicator that shows the level of water in a tank at four steps (25 %, 50 %, 75 % and FULL) using LEDs, and sounds a buzzer when the tank is full, using four BC547 transistors as switches and the conductivity of tap water; and to calculate the base current, LED current, battery current and the largest water resistance at which the circuit still works.", body),
     Paragraph("Components", h2),
     bl(["BC547 NPN transistors × 4 (h<sub>FE</sub> ≥ 110 for the A grade)",
         "Resistors: 1 kΩ × 4 (base, one per probe), 470 Ω × 4 (LED current limit)",
         "LEDs × 4: red (25 %), yellow (50 %), green (75 %), blue (FULL)",
         "9 V active buzzer (about 20 mA), 9 V battery or 9 V DC adapter, on/off switch",
         f"5 probe wires (stainless steel preferred): COM at the bottom; P1–P4 at {', '.join(str(h) for h in PROBE_CM)} cm in a {TANK_CM} cm tank",
         "PCB or breadboard, connecting wire, multimeter, measuring scale"]),
     Paragraph("Theory", h2),
     bl(["<b>Why water conducts:</b> pure (distilled) water is a very poor conductor, but tap, well and tank water contain dissolved salts (ions), so a small current can flow between two wires placed in it. The water between a probe tip and the COM wire behaves like a resistor R<sub>water</sub>. Its value depends on the water and on the probe spacing; in these notes we take a sample value of "
         + f"{R_W / 1e3:.0f} kΩ.",
         "<b>Probes as switches:</b> the COM probe reaches the bottom of the tank and is connected to +9 V. When the water rises above a probe tip, that probe is connected to +9 V through R<sub>water</sub>. When the water is below the tip, the probe is open (no current).",
         f"<b>Transistor as a switch:</b> each probe feeds the base of a BC547 through a 1 kΩ resistor. The base current I<sub>B</sub> = (9 − 0.7) / (R<sub>water</sub> + 1 kΩ) ≈ {IB * 1e3:.2f} mA. This is enough to drive the transistor into saturation, so it acts as a closed switch and the LED in its collector (with a 470 Ω resistor) glows. The water current alone (0.5 mA) is far too small to light an LED brightly; the transistor amplifies it.",
         "<b>Level display:</b> there is one probe, one transistor and one LED for each level. As the water rises it covers P1, P2, P3 and P4 in turn, so the number of glowing LEDs shows the level.",
         f"<b>Full-tank alarm:</b> the buzzer is connected in parallel with the blue LED branch, so Q4 switches both. Q4 therefore carries the largest current ({IC[3] * 1e3:.1f} mA) and is the first stage to fail if the water conducts poorly.",
         "<b>Why the 1 kΩ base resistor:</b> if a probe touches the COM wire directly (R<sub>water</sub> = 0), the base current is limited to 8.3 V / 1 kΩ = "
         + f"{IB_SHORT * 1e3:.1f} mA instead of a damaging value.",
         "<b>Electrolysis:</b> with DC flowing through water, the probe metal slowly dissolves or rusts (electrolysis). Stainless steel probes and a small probe current (here about 0.5 mA) reduce this. Commercial controllers often use AC excitation to avoid it."]),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=170 * mm, height=86.5 * mm),
                   Paragraph("+9 V → COM probe (tank bottom). Probe Pk → 1 kΩ (Rk) → base of Qk (BC547), k = 1…4. Emitters → GND (battery −). Collector of Qk → LED (cathode to collector) → 470 Ω → +9 V. Buzzer between +9 V and the collector of Q4 (in parallel with the blue LED branch). Shown with water at 33 cm: P1–P3 covered, three LEDs ON.", body)]),
     Paragraph("Procedure", h2),
     nl([f"Mark the probe heights on a {TANK_CM} cm tank or bottle: COM at the bottom (1 cm), P1 {PROBE_CM[0]} cm, P2 {PROBE_CM[1]} cm, P3 {PROBE_CM[2]} cm, P4 {PROBE_CM[3]} cm. Fix the bare probe tips at these heights.",
         "Assemble the circuit with the battery disconnected. Check the BC547 pins (E-B-C with the flat face towards you) and the LED polarity (long leg = anode, towards the 470 Ω).",
         "Connect the 9 V supply with the tank empty: all LEDs must be OFF and the current almost zero.",
         "Fill the tank slowly. At each level note the number of probes in water, the LEDs that glow, the buzzer and the battery current (multimeter in series).",
         "Empty the tank slowly and check that the LEDs turn OFF in the reverse order.",
         "Optional: measure the resistance between a probe and COM in your water with the multimeter and compare it with the limits calculated below."]),
     KeepTogether([Paragraph("Observation Table (sample readings)", h2),
     tbl(["S.No", "Level (cm)", "Level (%)", "Probes in water", "LEDs ON", "Buzzer", "Battery I (mA)"], [orow(k, q) for k, q in enumerate(OBS)],
         [11 * mm, 20 * mm, 19 * mm, 28 * mm, 40 * mm, 17 * mm, 27 * mm]),
     Paragraph(f"These are sample readings calculated with R<sub>water</sub> = {R_W / 1e3:.0f} kΩ and typical LED voltages (red {VF[0]} V, yellow {VF[1]} V, green {VF[2]} V, blue {VF[3]} V). Write your own lab readings in your practical file.", sub)]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph(f"Left: number of LEDs ON against water level: one step at each probe height. Right: base current against water resistance (log–log). Each stage works while I<sub>B</sub> is above I<sub>C</sub>/h<sub>FE</sub>: up to about {RW_MAX[0] / 1e3:.0f} kΩ for an LED stage and only {RW_MAX[3] / 1e3:.1f} kΩ for the LED + buzzer stage.", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"Base current: I<sub>B</sub> = (V<sub>CC</sub> − V<sub>BE</sub>) / (R<sub>water</sub> + R<sub>B</sub>) = (9 − 0.7) / ({R_W / 1e3:.0f} k + 1 k) = <b>{IB * 1e3:.3f} mA</b>", body),
     Paragraph(f"LED currents: I<sub>C</sub> = (9 − V<sub>F</sub> − V<sub>CE(sat)</sub>) / 470 Ω → red {ma(I_LED[0])} mA, yellow {ma(I_LED[1])} mA, green {ma(I_LED[2])} mA, blue {ma(I_LED[3])} mA", body),
     Paragraph(f"Forced β (LED stage) = {I_LED[0] * 1e3:.2f} / {IB * 1e3:.3f} = <b>{BETA_F[0]:.1f}</b> &lt; h<sub>FE(min)</sub> = {BETA_MIN} → the transistor is saturated.", body),
     Paragraph(f"Q4 (blue LED + buzzer): I<sub>C</sub> = {ma(I_LED[3])} + {I_BUZ * 1e3:.0f} = <b>{IC[3] * 1e3:.2f} mA</b>; forced β = <b>{BETA_F[3]:.1f}</b> &lt; {BETA_MIN} → still saturated.", body),
     Paragraph(f"Largest water resistance for saturation: R<sub>water(max)</sub> = 8.3 / (I<sub>C</sub> / {BETA_MIN}) − 1 k → LED stage <b>{RW_MAX[0] / 1e3:.1f} kΩ</b>, buzzer stage <b>{RW_MAX[3] / 1e3:.1f} kΩ</b>.", body),
     Paragraph(f"Battery current with a full tank: ΣI<sub>C</sub> + 4 I<sub>B</sub> = <b>{I_FULL * 1e3:.1f} mA</b>. A 9 V alkaline battery (about {BATT_MAH} mAh at light load, less at this current) lasts at most about <b>{BATT_H:.1f} hours</b> with a full tank, so use a 9 V adapter for a permanent installation. With an empty tank the current is almost zero.", body),
     KeepTogether([Paragraph("Result", h2),
     Paragraph(f"The water level indicator was built. The LEDs turned ON one by one as the water covered the probes at {', '.join(str(h) for h in PROBE_CM)} cm (25 %, 50 %, 75 % and FULL), and the buzzer sounded at the full level. With water of about {R_W / 1e3:.0f} kΩ the base current was {IB * 1e3:.2f} mA, every transistor was saturated, and the full-tank current was {I_FULL * 1e3:.1f} mA.", body)]),
     Paragraph("Precautions &amp; Common Mistakes", h2),
     bl(["<b>COM probe not at the bottom:</b> the probes never connect to +9 V and no LED glows.",
         "<b>No base resistor:</b> if two probes touch, the base current is limited only by the battery and the BC547 can burn.",
         "<b>Distilled or RO water in the lab:</b> it conducts very little (high resistance), so the stages, especially the buzzer stage, do not switch fully.",
         "<b>Ordinary iron or copper probes:</b> DC electrolysis corrodes them within days. Use stainless steel, and keep probe current small.",
         "<b>LED polarity / missing 470 Ω:</b> a reversed LED never glows; an LED without a resistor burns out.",
         "<b>Battery for long use:</b> a full tank draws about 77 mA, which empties a 9 V battery in a few hours. Use an adapter, and keep the electronics away from water."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>Why does tap water conduct electricity?</b> — It contains dissolved salts (ions) that carry current. Pure distilled water is a very poor conductor.",
         "<b>Why is a transistor needed?</b> — The current through water (about 0.5 mA) is too small to light an LED; the transistor works as a switch and lets about 14 mA flow through the LED.",
         "<b>In which region does the BC547 work here?</b> — Cut-off when the probe is dry and saturation when the probe is in water.",
         "<b>Why is the COM probe connected to +9 V and placed at the bottom?</b> — So that it is always in the water and every covered probe gets +9 V through the water.",
         "<b>What is the purpose of the 1 kΩ resistor in each base?</b> — It limits the base current if a probe touches COM directly.",
         "<b>Why is a 470 Ω resistor used with each LED?</b> — To limit the LED current to about 14 mA.",
         "<b>Why do the probes corrode and how can you reduce it?</b> — DC causes electrolysis; use stainless steel probes, low current, or AC excitation.",
         "<b>Why does the buzzer stage stop working first in poorly conducting water?</b> — Q4 carries LED + buzzer current (about 32 mA), so it needs the largest base current.",
         "<b>How can you add automatic pump control?</b> — Drive a relay (with a flyback diode) from the FULL stage to switch the pump OFF; add the LOW stage to switch it ON (with a latch)."])])]

SimpleDocTemplate(f"{O}/Mini02_Water_Level_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Mini Project 02 - Water Level Indicator").build(s)
print("ok")
