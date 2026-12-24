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
circuit(f"{O}/circuit_light.png", fg=(20, 30, 50), accent=(200, 70, 10), bg=(255, 255, 255, 255), meter=(31, 111, 209), temp=60)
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

def orow(k, q): return [k + 1, q["t"], f"{q['r'] / 1e3:.2f}", f"{q['vp']:.2f}", f"{q['vm']:.2f}", f"{q['vout']:.2f}" if not q["on"] else f"{q['vout']:.1f}", "ON" if q["on"] else "OFF", f"{q['i'] * 1e3:.1f}"]
TT = f"{T_TRIP:.1f} °C"

s = [Paragraph("Mini Project 03: Fire (Heat) Alarm using an NTC Thermistor, LM358 Comparator and BC547", h1),
     Paragraph("EasyRGPV  •  Mini Projects for Engineering Students  •  Theory notes", sub),
     Paragraph("Aim", h2),
     Paragraph(f"To design and build a heat-sensing fire alarm that sounds a buzzer and lights a red LED when the temperature rises above a set value, using a 10 kΩ NTC thermistor in a voltage divider, an LM358 op-amp as a comparator and a BC547 transistor as a switch; and to calculate the trip temperature ({TT}), the transistor currents and the battery current.", body),
     Paragraph("Components", h2),
     bl(["NTC thermistor 10 kΩ at 25 °C, B(25/50) = 3950 K (common MF52-type bead/disc)",
         "LM358 dual op-amp IC (one half used) and an 8-pin IC base",
         "BC547 NPN transistor (h<sub>FE</sub> ≥ 110 for the A grade)",
         "Resistors: R1 = 2.7 kΩ (sets the trip point), 2 × 10 kΩ (reference), RB = 4.7 kΩ (base), 470 Ω (LED)",
         "9 V active buzzer (about 20 mA), red LED, 9 V battery or 9 V DC adapter, on/off switch",
         "Breadboard or PCB, wires, heat-shrink tube, multimeter, thermometer (0–100 °C), cup of water, kettle"]),
     Paragraph("Theory", h2),
     bl([f"<b>NTC thermistor:</b> NTC means Negative Temperature Coefficient: the resistance falls as the temperature rises. It follows the B-equation R(T) = R<sub>25</sub> · e<super>B(1/T − 1/298.15)</super> with T in kelvin. For our part, R = 10 kΩ at 25 °C, {r_ntc(60) / 1e3:.2f} kΩ at 60 °C and {r_ntc(80) / 1e3:.2f} kΩ at 80 °C. Near the trip point it changes by about {DR_DT:.0f} Ω/°C ({ALPHA:.1f} % per °C).",
         f"<b>Voltage divider:</b> the NTC is the upper arm (from +9 V) and R1 = 2.7 kΩ is the lower arm. The middle point A gives V<sub>A</sub> = 9 × R1 / (R1 + R<sub>NTC</sub>). As the NTC heats up its resistance falls, so V<sub>A</sub> rises: {float(v_plus(30)):.2f} V at 30 °C and {float(v_plus(60)):.2f} V at 60 °C. Near the trip point V<sub>A</sub> rises by about {SLOPE * 1e3:.0f} mV per °C.",
         "<b>Reference:</b> two equal 10 kΩ resistors fix point B at V<sub>B</sub> = 9 × 10k / 20k = 4.50 V.",
         f"<b>Comparator:</b> the LM358 is used without feedback, so its very high gain makes it a comparator. A goes to the non-inverting input (pin 3) and B to the inverting input (pin 2). If V<sub>3</sub> &lt; V<sub>2</sub> the output (pin 1) is LOW (about 0 V); if V<sub>3</sub> &gt; V<sub>2</sub> it is HIGH (about V<sub>CC</sub> − 1.5 V = {VOH:.1f} V). The change is sharp, so the buzzer is either fully ON or OFF.",
         f"<b>Transistor switch:</b> the LM358 output drives the BC547 base through RB = 4.7 kΩ. The transistor saturates and switches the buzzer ({I_BUZ * 1e3:.0f} mA) and the red LED with 470 Ω ({I_LED * 1e3:.1f} mA), a total of {IC * 1e3:.1f} mA. This keeps the load current away from the op-amp output.",
         "<b>Setting the trip point:</b> the alarm trips when V<sub>A</sub> = V<sub>B</sub> = V<sub>CC</sub>/2, which happens when R<sub>NTC</sub> = R1. So the trip temperature is simply the temperature at which the NTC equals R1. A larger R1 gives a lower trip temperature; a preset in place of R1 makes it adjustable. Because both sides are ratios of the same supply, the trip point does not change when the battery voltage drops.",
         "<b>Heat, not smoke:</b> this circuit is a heat detector. Fixed-temperature heat detectors are commonly rated at about 57 °C (135 °F), close to our design. Smoke detectors use a different sensor (optical or ionisation) and usually react earlier to a smouldering fire."]),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=170 * mm, height=86.5 * mm),
                   Paragraph("+9 V → NTC → A → R1 (2.7 kΩ) → GND; A → LM358 pin 3 (+). +9 V → 10 kΩ → B → 10 kΩ → GND; B → pin 2 (−). Pin 8 → +9 V, pin 4 → GND. Pin 1 → RB 4.7 kΩ → BC547 base; emitter → GND. Collector → buzzer → +9 V, and collector → red LED (cathode to collector) → 470 Ω → +9 V. Shown at 60 °C (alarm ON).", body)]),
     Paragraph("Procedure", h2),
     nl(["Insert the LM358 in an IC base. Connect pin 8 to +9 V and pin 4 to GND. Build the NTC divider on pin 3 and the 10 kΩ + 10 kΩ reference on pin 2.",
         "Connect pin 1 → 4.7 kΩ → BC547 base. Check the BC547 pins (E-B-C with the flat face towards you), the LED polarity and the buzzer polarity (red wire to +9 V).",
         "Solder long wires to the NTC and cover its legs with heat-shrink so water cannot leak between them.",
         "Switch on at room temperature: pin 2 must read 4.50 V, pin 3 about 2 V, pin 1 about 0 V, buzzer OFF.",
         "Place the NTC and a thermometer together in a cup of water. Add hot water slowly and stir. At each temperature note V at pin 3, pin 2, pin 1 and the buzzer state.",
         "Note the temperature at which the buzzer starts. Let the water cool and note where it stops. Compare with the calculated trip point."]),
     KeepTogether([Paragraph("Observation Table (sample readings)", h2),
     tbl(["S.No", "Temp\n(°C)", "R_NTC\n(kΩ)", "V+ pin 3\n(V)", "V− pin 2\n(V)", "Output\npin 1 (V)", "Buzzer", "Battery I\n(mA)"], [orow(k, q) for k, q in enumerate(OBS)],
         [11 * mm, 18 * mm, 21 * mm, 22 * mm, 22 * mm, 26 * mm, 16 * mm, 26 * mm]),
     Paragraph("These are sample readings calculated from the B-equation (10 kΩ, B = 3950), R1 = 2.7 kΩ, V<sub>CC</sub> = 9 V, V<sub>OH</sub> ≈ 7.5 V and an LM358 supply current of 0.7 mA. Real thermistors have a tolerance (often ±1 % to ±5 % in R<sub>25</sub> and about ±1 % in B), so your trip point may differ by a degree or two. Write your own lab readings in your practical file.", sub)]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph(f"Left: NTC resistance against temperature (log scale); it crosses R1 = 2.7 kΩ at {TT}. Right: V+ (pin 3) rises smoothly with temperature, V− stays at 4.5 V, and the comparator output jumps from about 0 V to {VOH:.1f} V where the two lines cross.", body)]),
     Paragraph("Calculation", h2),
     Paragraph("Trip condition: V<sub>A</sub> = V<sub>B</sub> → 9 × R1 / (R1 + R<sub>NTC</sub>) = 4.5 → <b>R<sub>NTC</sub> = R1 = 2.7 kΩ</b>", body),
     Paragraph(f"Trip temperature: 1/T = 1/298.15 + ln(R<sub>NTC</sub>/R<sub>25</sub>)/B = 1/298.15 + ln(2.7/10)/3950 → T = <b>{T_TRIP + 273.15:.2f} K = {T_TRIP:.2f} °C</b>", body),
     Paragraph(f"Base current: I<sub>B</sub> = (V<sub>OH</sub> − V<sub>BE</sub>)/RB = ({VOH:.1f} − 0.7)/4.7 kΩ = <b>{IB * 1e3:.3f} mA</b>", body),
     Paragraph(f"Collector current: I<sub>LED</sub> = (9 − 2.0 − 0.2)/470 = {I_LED * 1e3:.2f} mA; I<sub>C</sub> = {I_LED * 1e3:.2f} + {I_BUZ * 1e3:.0f} = <b>{IC * 1e3:.2f} mA</b>", body),
     Paragraph(f"Forced β = I<sub>C</sub>/I<sub>B</sub> = <b>{BETA_F:.1f}</b> &lt; h<sub>FE(min)</sub> = {BETA_MIN} → saturated (minimum base current needed = {IB_NEED * 1e3:.3f} mA).", body),
     Paragraph(f"Supply current: standby at 25 °C = divider {i_div(25) * 1e3:.2f} mA + reference {I_REF * 1e3:.2f} mA + LM358 {I_Q * 1e3:.1f} mA = <b>{I_IDLE * 1e3:.2f} mA</b> → a 9 V battery (about {BATT_MAH} mAh) lasts about {BATT_IDLE_H:.0f} h ≈ <b>{BATT_IDLE_D:.0f} days</b>. During an alarm the current is about <b>{I_ALARM * 1e3:.1f} mA</b> (at most about {BATT_ALARM_H:.0f} h of beeping).", body),
     Paragraph(f"Input range check: at 100 °C V<sub>A</sub> = {V_PLUS_100:.2f} V, still below V<sub>CC</sub> − 1.5 V = 7.5 V, so the LM358 inputs stay in their working range. Power in the NTC at the trip point = {P_NTC_TRIP * 1e3:.1f} mW (small, but it warms the bead slightly; keep the current low).", body),
     KeepTogether([Paragraph("Result", h2),
     Paragraph(f"The heat alarm was built. The comparator output stayed LOW and the buzzer was OFF up to 57 °C; above the calculated trip temperature of {TT} (where R<sub>NTC</sub> = R1 = 2.7 kΩ) the output went HIGH ({VOH:.1f} V), the BC547 saturated (forced β = {BETA_F:.0f}) and the buzzer and LED turned ON. Standby current was {I_IDLE * 1e3:.2f} mA and alarm current {I_ALARM * 1e3:.1f} mA.", body)]),
     Paragraph("Precautions &amp; Common Mistakes", h2),
     bl(["<b>Pins 2 and 3 swapped:</b> the logic reverses; the buzzer is ON when cold and OFF when hot.",
         "<b>NTC at the bottom of the divider:</b> V<sub>A</sub> then falls with heat, which also reverses the logic (swap R1 and the NTC, or swap the op-amp inputs).",
         "<b>Testing with a flame or a soldering iron:</b> the epoxy bead can melt or crack. Use warm water, a hair dryer or a cup of hot tea, with a thermometer beside the NTC.",
         "<b>Bare NTC legs in water:</b> leakage through the water changes the reading. Seal the legs with heat-shrink.",
         "<b>Buzzer driven straight from the LM358:</b> it overloads the output and lowers V<sub>OH</sub>; always use the transistor.",
         f"<b>Chatter near the trip point:</b> with no hysteresis the output can flicker while the temperature sits at {TT}. Add a large feedback resistor (about 1 MΩ) from pin 1 to pin 3, or a latch so the alarm stays ON until reset.",
         "<b>Not a smoke detector:</b> it detects heat only. Do not use it as the only fire safety device in a home or hostel."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>What is an NTC thermistor?</b> — A resistor whose resistance decreases as its temperature increases (negative temperature coefficient).",
         "<b>What is the difference between NTC and PTC?</b> — A PTC's resistance increases with temperature; it is used for over-current protection and self-regulating heaters.",
         "<b>Why is an LM358 used as a comparator here?</b> — With no feedback its gain is very large, so the output switches sharply between LOW and HIGH when V+ crosses V−.",
         "<b>Why is pin 2 at 4.5 V?</b> — Two equal 10 kΩ resistors divide 9 V in half; this is the reference voltage.",
         "<b>At what condition does the alarm trip?</b> — When R<sub>NTC</sub> = R1, because then V<sub>A</sub> = V<sub>CC</sub>/2 = V<sub>B</sub>.",
         "<b>How can you change the trip temperature?</b> — Change R1 (or use a preset): a larger R1 gives a lower trip temperature.",
         "<b>Why does the trip point not change when the battery gets weak?</b> — Both inputs are fractions of the same supply, so the ratio comparison stays the same.",
         "<b>Why is a transistor used?</b> — The buzzer and LED need about 34.5 mA; the transistor switches this current so the op-amp output is not overloaded.",
         "<b>How would you make the alarm latch ON?</b> — Add positive feedback/hysteresis or use an SCR or a flip-flop that stays ON until a reset switch is pressed."])])]

SimpleDocTemplate(f"{O}/Mini03_Fire_Alarm_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Mini Project 03 - Fire (Heat) Alarm with NTC Thermistor").build(s)
print("ok")
