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

def rl(q): return "open (LED only)" if q["rl"] is None else f"{q['rl']:.0f}"
F_ = FULL

s = [Paragraph("Basic Circuits 08: 5 V Regulated Power Supply (Transformer, Bridge, Filter, 7805)", h1),
     Paragraph("EasyRGPV  •  Basic Electronic Circuits  •  Theory notes", sub),
     Paragraph("Aim", h2),
     Paragraph("To build a 5 V regulated DC power supply from 230 V, 50 Hz AC mains using a step-down transformer, a bridge rectifier, a capacitor filter and a 7805 regulator; to measure the input ripple and output voltage from no load to about 500 mA; and to calculate the load regulation, regulator power loss and the filter capacitor needed.", body),
     Paragraph("Apparatus", h2),
     bl(["Step-down transformer 230 V / 9 V, 1 A, with a fuse (250 mA slow-blow) in the primary",
         "4 × 1N4007 rectifier diodes (1 A, 1000 V PIV)",
         "C1 = 2200 µF, 25 V electrolytic; C2 = 0.33 µF and C3 = 0.1 µF ceramic",
         "7805 regulator IC (TO-220) with a heat sink; LED with 330 Ω series resistor",
         "Load resistors 100 Ω, 47 Ω, 22 Ω, 10 Ω (5 W rating), digital multimeter, CRO, connecting wires"]),
     Paragraph("Theory", h2),
     Paragraph("A linear regulated supply has four stages. Each stage removes one problem of the mains supply.", body),
     bl([f"<b>Step down:</b> the transformer converts 230 V AC to 9 V RMS (turns ratio 230/9 ≈ {TURNS:.1f} : 1). Peak secondary voltage V<sub>pk</sub> = 9 × √2 = {V_PK:.2f} V. It also isolates the circuit from the mains.",
         f"<b>Rectify:</b> in a bridge rectifier two diodes conduct in each half cycle (D1 + D4, then D2 + D3), so both halves of the AC appear as positive pulses at 100 Hz. Two diode drops are lost: peak DC = {V_PK:.2f} − 2 × {V_D} = {V_PK_DC:.2f} V. (Textbooks use 0.7 V per diode; at the high charging-current pulses it is closer to 0.9 V.) Each diode must block about V<sub>pk</sub> ≈ {PIV:.1f} V (PIV).",
         "<b>Smooth:</b> the filter capacitor C1 charges to the peak and supplies the load between peaks. The voltage falls a little between peaks; this saw-tooth variation is the <i>ripple</i>. For a full-wave rectifier: V<sub>r(p-p)</sub> ≈ I<sub>L</sub> / (2 f C). A larger C or a smaller load current gives less ripple.",
         "<b>Regulate:</b> the 7805 gives a fixed +5 V (4.8–5.2 V) while its input stays at least about 2 V higher (dropout), i.e. V<sub>in</sub> ≥ 7 V at every instant, including the bottom of the ripple. It also rejects most of the ripple (about 70 dB). Pins (front view, left to right): 1 Input, 2 Ground, 3 Output.",
         "C2 (0.33 µF) at the input and C3 (0.1 µF) at the output, placed close to the 7805 pins, keep the regulator stable. The LED with 330 Ω shows that the supply is on (≈ 9 mA).",
         "A linear regulator burns the extra voltage as heat: P = (V<sub>in</sub> − V<sub>out</sub>) × I. This is why the efficiency is only about 50 % here and a heat sink is needed above about 1 W."]),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=170 * mm, height=86.5 * mm),
                   Paragraph("Fuse → T1 (230 V / 9 V) → bridge D1–D4 (cathodes meet at +, anodes meet at −) → C1 2200 µF (+ lead to + rail) and C2 0.33 µF → 7805 (pin 1 IN, pin 2 GND, pin 3 OUT) → C3 0.1 µF → LED + 330 Ω and the load RL with an ammeter in series. V1 measures the DC input to the 7805, V2 the regulated output.", body)]),
     Paragraph("Procedure", h2),
     nl(["With the mains OFF, wire the circuit. Insulate all 230 V joints and fit the fuse in the primary.",
         "Check the diode band directions, C1 polarity and the 7805 pin order before switching on.",
         "Switch on with no load. The LED should glow. Note V1 (DC input) and V2 (output).",
         "Connect RL = 100 Ω, 47 Ω, 22 Ω and 10 Ω one by one. For each, note the load current, V1, V2, and the peak-to-peak ripple across C1 on the CRO (AC coupling).",
         "Optional: repeat the last reading with C1 = 1000 µF and observe the ripple and the output on the CRO.",
         "Switch off and let C1 discharge (or discharge it through a resistor) before changing any connection.",
         "Calculate the load regulation, regulator power and efficiency."]),
     KeepTogether([Paragraph("Observation Table — C1 = 2200 µF, 9 V secondary (sample readings)", h2),
     tbl(["S.No", "RL (Ω)", "I load (mA)", "V1 avg (V)", "Ripple p-p (V)", "Lowest V1 (V)", "V2 out (V)"],
         [[k + 1, rl(q), f"{q['i'] * 1000:.0f}", f"{q['vavg']:.2f}", f"{q['vr']:.2f}", f"{q['vmin']:.2f}", f"{q['vo']:.2f}"] for k, q in enumerate(OBS)],
         [12 * mm, 28 * mm, 22 * mm, 22 * mm, 26 * mm, 26 * mm, 22 * mm]),
     Paragraph("Load current includes about 9 mA for the LED. These are sample readings; write your own lab readings in your practical file.", sub)]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph(f"Left: waveforms at {I_FULL * 1000:.0f} mA — 9 V AC, the bridge output (positive humps at 100 Hz), the voltage across C1 with saw-tooth ripple, and the flat 5 V output. Right: the lowest voltage across C1 against load current for 2200 µF and 1000 µF. With 1000 µF it crosses the 7 V limit at about {(V_PK_DC - 7) * 2 * FREQ * C_SMALL * 1000:.0f} mA; the measured output (green) stays near 5.0 V.", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"Peak DC: V<sub>pk</sub> − 2V<sub>D</sub> = {V_PK:.2f} − {2 * V_D:.1f} = <b>{V_PK_DC:.2f} V</b>", body),
     Paragraph(f"Ripple at {I_FULL * 1000:.0f} mA: V<sub>r</sub> = I / (2fC) = {I_FULL:.3f} / (2 × 50 × 0.0022) = <b>{F_['vr']:.2f} V</b>; lowest V1 = {V_PK_DC:.2f} − {F_['vr']:.2f} = <b>{F_['vmin']:.2f} V</b> (≥ 7 V, OK)", body),
     Paragraph(f"With 1000 µF: V<sub>r</sub> = {VR_SMALL:.2f} V; lowest V1 = {VMIN_SMALL:.2f} V &lt; 7 V → the 7805 drops out every 10 ms and the output dips.", body),
     Paragraph(f"Capacitor needed: C = I / (2f (V<sub>pk,dc</sub> − 7)) = {I_FULL:.3f} / (100 × {V_PK_DC - 7:.2f}) = <b>{C_NEED * 1e6:.0f} µF</b> → choose the next standard value, 2200 µF.", body),
     Paragraph(f"Regulator power: P = (V1<sub>avg</sub> − V2) × I = ({F_['vavg']:.2f} − {F_['vo']:.2f}) × {I_FULL:.3f} = <b>{F_['p_reg']:.2f} W</b> → heat sink needed. Efficiency (regulator stage) ≈ V2 / V1<sub>avg</sub> = {EFF:.0f} %.", body),
     Paragraph(f"Load regulation = (V<sub>NL</sub> − V<sub>FL</sub>) / V<sub>FL</sub> × 100 = ({OBS[0]['vo']:.2f} − {F_['vo']:.2f}) / {F_['vo']:.2f} × 100 = <b>{LOAD_REG:.1f} %</b>", body),
     Paragraph(f"Output ripple ≈ {F_['vr']:.2f} V × 10<super>−70/20</super> ≈ {F_['vr_out_mv']:.1f} mV. LED current = (5 − 2) / 330 = {I_LED * 1000:.1f} mA.", body),
     KeepTogether([Paragraph("Result", h2),
     Paragraph(f"A 5 V regulated supply was built. The output stayed between {F_['vo']:.2f} V and {OBS[0]['vo']:.2f} V from no load to {I_FULL * 1000:.0f} mA (load regulation {LOAD_REG:.1f} %), while the ripple at the 7805 input rose to {F_['vr']:.2f} V. With 2200 µF the input never fell below 7 V; 1000 µF is too small for a 500 mA load.", body)]),
     Paragraph("Precautions &amp; Common Mistakes", h2),
     bl(["<b>Mains safety:</b> 230 V can kill. Use a fuse, insulate every primary joint, and never touch the primary side with power on.",
         f"<b>Filter capacitor too small:</b> 1000 µF at 500 mA lets V1 fall to {VMIN_SMALL:.1f} V; the output dips every 10 ms (100 Hz hum).",
         "<b>Electrolytic reversed or under-rated:</b> it can bulge or burst. Use 25 V or more, + lead to the + rail.",
         "<b>7805 pins swapped:</b> front view, left to right: IN, GND, OUT. (7905 has a different order: GND, IN, OUT.)",
         f"<b>No heat sink:</b> {F_['p_reg']:.1f} W at full load overheats the 7805 and its thermal protection shuts it down.",
         "<b>C2 / C3 missing or far from the pins:</b> the regulator can oscillate.",
         "<b>Transformer current rating:</b> with a capacitor filter the RMS transformer current is well above the DC load current; use a 1 A transformer for a 500 mA load.",
         "Switch off and discharge C1 before changing connections; load resistors get hot (10 Ω dissipates 2.5 W)."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>Why do we need a regulator after the filter?</b> — The filtered DC still has ripple and changes with load and mains voltage; the regulator holds a constant 5 V.",
         "<b>Why a bridge rather than a half-wave rectifier?</b> — Both halves are used, the ripple is at 100 Hz and is half as large for the same C; no centre-tap needed.",
         "<b>What is the ripple frequency of a full-wave rectifier on 50 Hz mains?</b> — 100 Hz.",
         "<b>What is dropout voltage?</b> — The minimum input-output difference for regulation, about 2 V for the 7805, so V<sub>in</sub> ≥ 7 V.",
         f"<b>PIV of each bridge diode?</b> — About V<sub>pk</sub> ≈ {PIV:.1f} V; the 1N4007 is rated 1000 V.",
         "<b>Why is the efficiency of a linear supply low?</b> — The extra voltage (V<sub>in</sub> − V<sub>out</sub>) × I is wasted as heat. SMPS supplies are more efficient.",
         "<b>Purpose of C2 and C3?</b> — They keep the regulator stable and improve its response to fast load changes.",
         "<b>What is load regulation?</b> — The change in output from no load to full load, as a percentage of the full-load output.",
         "<b>How do you get −5 V or an adjustable voltage?</b> — Use a 7905 for −5 V, or an LM317 with two resistors for an adjustable output."])])]

SimpleDocTemplate(f"{O}/Ckt08_5V_Power_Supply_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Basic Circuits 08 - 5 V Regulated Power Supply").build(s)
print("ok")
