from common import (circuit, graph, LDR, NTC, SONAR, IR, SOIL, IR_RANGE, ADC_DRY, ADC_WET, R10, GAMMA, R25, BETA, US_PER_CM, CM_PER_US, V_SOUND)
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
circuit(f"{O}/circuit_light.png", fg=(20, 30, 50), accent=(200, 70, 10), bg=(255, 255, 255, 255), meter_c=(31, 111, 209))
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




SUMMARY = [["LDR (GL5528)", "Roshni", "R ghatta hai (10 lux ≈ 15 kΩ, dark ≥ 1 MΩ)", "Analog (divider) → A0", "Street light, auto brightness"],
           ["NTC 10k (B 3950)", "Temperature", "R ghatta hai (25 °C = 10 kΩ)", "Analog (divider) → A1", "Fire alarm, battery temp"],
           ["IR module (FC-51)", "Cheez paas hai?", "IR reflect → photodiode", "Digital, LOW = cheez", "Obstacle robot, counter"],
           ["HC-SR04", "Doori 2–400 cm", "40 kHz echo ka time", "Digital pulse (TRIG/ECHO)", "Smart dustbin, parking"],
           ["Capacitive soil v1.2", "Mitti ki nami", "Geela → capacitance zyada → V kam", "Analog → A2", "Plant watering"]]
L10 = [r for r in LDR if r["lux"] == 10][0]; N60 = [r for r in NTC if r["t"] == 60][0]; S50 = [r for r in SONAR if r["d"] == 50][0]; S3 = SOIL[2]
VA = N60["adc"] * 5 / 1023; RA = 10e3 * VA / (5 - VA)
s = [Paragraph("Electronic Components 11: Sensors — LDR, Thermistor, IR, Ultrasonic &amp; Soil Moisture", h1),
     Paragraph("EasyRGPV  •  RGPV BT-104 Basic Electrical &amp; Electronics / mini projects ke liye useful  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("Paanch common sensors (LDR, NTC thermistor, IR obstacle module, HC-SR04 ultrasonic, capacitive soil moisture) ko Arduino UNO se jodna, unka output (ADC count / digital / pulse time) naapna aur use physical unit (lux, °C, cm, %) me badalna.", body),
     Paragraph("Apparatus", h2),
     bl(["Arduino UNO (5 V, 10-bit ADC: 0–1023), breadboard, USB cable, jumper wires",
         "LDR GL5528 + 10 kΩ resistor;  NTC thermistor 10 kΩ, B = 3950 + 10 kΩ resistor",
         "IR obstacle module (FC-51 type), ultrasonic module HC-SR04, capacitive soil moisture sensor v1.2",
         "Multimeter, thermometer, garam paani, scale (cm), white &amp; black card, mitti ka gamla"]),
     Paragraph("Theory", h2),
     Paragraph("Arduino ka ADC sirf voltage padhta hai: ADC = V / 5 × 1023. Isliye har sensor ka output pehle voltage (ya digital signal) me badalna padta hai.", body),
     bl(["<b>Voltage divider (resistive sensors):</b> 5 V — 10 kΩ — A-pin — sensor — GND.  V = 5 × R<sub>s</sub> / (R<sub>s</sub> + 10 kΩ). Sensor ka R badla → V badla.",
         f"<b>LDR (photoresistor):</b> CdS material; roshni par electrons free hote hain → R kam. R ≈ R<sub>10</sub> × (lux/10)<sup>−γ</sup>, sample R<sub>10</sub> = {R10 / 1e3:g} kΩ, γ = {GAMMA}. Log-log graph seedhi line.",
         f"<b>NTC thermistor:</b> Negative Temperature Coefficient — garam → R kam. Beta equation: 1/T = 1/T<sub>0</sub> + (1/B) ln(R/R<sub>0</sub>), T Kelvin me, R<sub>0</sub> = {R25 / 1e3:g} kΩ @ 25 °C, B = {BETA:g}. PTC ulta (garam → R zyada).",
         "<b>IR obstacle module:</b> IR LED light bhejta hai, photodiode reflected light pakadta hai, LM393 comparator se digital OUT. Cheez paas ho to OUT = LOW. Range module ke pot se set hoti hai; kaali surface IR absorb karti hai → range kam.",
         f"<b>HC-SR04:</b> TRIG par 10 µs pulse → 8 cycles 40 kHz ultrasound → ECHO pin utni der HIGH jitna time awaaz jaakar wapas aayi. d = t × v / 2 (v = {V_SOUND:g} m/s @ 20 °C) → d(cm) = t(µs) / {US_PER_CM:.1f}. Range 2–400 cm.",
         "<b>Capacitive soil sensor:</b> PCB ke tracks ek capacitor banate hain; geeli mitti ka dielectric zyada → output voltage kam. Two-point calibration: Moisture % = (ADC<sub>dry</sub> − ADC) / (ADC<sub>dry</sub> − ADC<sub>wet</sub>) × 100."]),
     KeepTogether([Paragraph("Sensors at a glance", h2),
                   tbl(["Sensor", "Kya naapta", "Principle", "Output", "Project"], [[Paragraph(c, cell) for c in r] for r in SUMMARY],
                       [30 * mm, 24 * mm, 44 * mm, 32 * mm, 30 * mm])]),
     KeepTogether([Paragraph("Circuit / Wiring Diagram", h2), Image(f"{O}/circuit_light.png", width=160 * mm, height=87.3 * mm),
                   Paragraph("LDR: 5 V — 10 kΩ — A0 — LDR — GND.  NTC: 5 V — 10 kΩ — A1 — NTC — GND.  IR OUT → D2.  HC-SR04: TRIG → D9, ECHO → D10.  Soil AOUT → A2.  Sab modules ka VCC → 5 V, GND common.", body)]),
     Paragraph("Procedure", h2),
     nl(["Wiring karke sketch me analogRead(A0/A1/A2), digitalRead(2) aur pulseIn(10, HIGH) ko Serial Monitor par print karo.",
         "LDR: sensor ko andhere, chaand jitni roshni, dim kamra, tube light aur khidki ke paas rakh kar A0 note karo (lux meter / phone app se lux).",
         "NTC: thermistor aur thermometer ko paani me rakho; 25, 40, 60, 80 °C par A1 note karo. ADC se Beta equation dwara °C nikalo.",
         "IR: white aur black card ko 3, 8, 12, 20 cm par rakh kar D2 (HIGH/LOW) note karo.",
         "HC-SR04: samne flat surface 10, 25, 50, 100, 200 cm par (scale se) rakho, echo time note karo aur distance nikalo.",
         "Soil: sensor ko hawa (dry) aur paani (wet) me rakh kar calibration values lo, phir alag-alag mitti me naapo."]),
     KeepTogether([Paragraph("Observation Table 1 — LDR on A0 (sample readings)", h2),
     tbl(["S.No", "Jagah", "Lux", "R_LDR", "V_A0 (V)", "ADC"],
         [[k + 1, r["name"], f"{r['lux']:g}", f"{r['r'] / 1e3:.1f} kΩ" if r["r"] < 1e6 else "≥ 1 MΩ", f"{r['v']:.2f}", r["adc"]] for k, r in enumerate(LDR)],
         [12 * mm, 40 * mm, 16 * mm, 24 * mm, 22 * mm, 16 * mm])]),
     KeepTogether([Paragraph("Observation Table 2 — NTC thermistor on A1 (sample readings)", h2),
     tbl(["S.No", "Thermometer (°C)", "R_NTC (kΩ)", "V_A1 (V)", "ADC", "ADC se T (°C)"],
         [[k + 1, f"{r['t']:g}", f"{r['r'] / 1e3:.2f}", f"{r['v']:.2f}", r["adc"], f"{r['t_back']:.1f}"] for k, r in enumerate(NTC)],
         [12 * mm, 34 * mm, 26 * mm, 20 * mm, 16 * mm, 28 * mm])]),
     KeepTogether([Paragraph("Observation Table 3 — HC-SR04 (sample readings)", h2),
     tbl(["S.No", "Scale distance (cm)", "Echo time (µs)", "d = t/58.3 (cm)"],
         [[k + 1, r["d"], r["t"], f"{r['d_back']:.1f}"] for k, r in enumerate(SONAR)], [12 * mm, 36 * mm, 30 * mm, 32 * mm])]),
     KeepTogether([Paragraph("Observation Table 4 — IR module D2 (sample readings, pot mid position)", h2),
     tbl(["S.No", "Doori (cm)", "White card", "Black card"], [[k + 1, r["d"], r["white"], r["black"]] for k, r in enumerate(IR)],
         [12 * mm, 24 * mm, 28 * mm, 28 * mm])]),
     KeepTogether([Paragraph("Observation Table 5 — Capacitive soil sensor on A2 (sample readings)", h2),
     tbl(["S.No", "Jagah", "ADC", "V (V)", "Moisture %"], [[k + 1, r["name"], r["adc"], f"{r['v']:.2f}", f"{r['pct']:.0f}"] for k, r in enumerate(SOIL)],
         [12 * mm, 40 * mm, 18 * mm, 20 * mm, 24 * mm]),
     Paragraph("Note: ye sample readings hain — apni lab ki actual readings file me likhein. LDR aur soil sensor ke values har piece me alag hote hain, isliye calibration zaroori hai.", sub)]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph("Left: LDR resistance vs lux (log-log) — seedhi line, roshni 10 guna → R ≈ 4 guna kam; har point par A0 voltage. Right: NTC resistance vs temperature — exponential curve, linear nahi.", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"LDR @ 10 lux: V = 5 × 15k / (15k + 10k) = <b>{L10['v']:.2f} V</b> → ADC = {L10['v']:.2f} / 5 × 1023 = <b>{L10['adc']}</b>", body),
     Paragraph(f"NTC: ADC = {N60['adc']} → V = {N60['adc']} × 5 / 1023 = {VA:.3f} V → R = 10k × V / (5 − V) = {RA / 1e3:.2f} kΩ", body),
     Paragraph(f"1/T = 1/298.15 + ln({RA / 1e3:.2f}/10) / 3950 → T = {N60['t_back'] + 273.15:.1f} K = <b>{N60['t_back']:.1f} °C</b> (thermometer {N60['t']:g} °C)", body),
     Paragraph(f"HC-SR04: d = t × 0.0343 / 2 = {S50['t']} × 0.0343 / 2 = <b>{S50['d_back']:.1f} cm</b>  (ya {S50['t']} / 58.3)", body),
     Paragraph(f"Soil: Moisture = ({ADC_DRY} − {S3['adc']}) / ({ADC_DRY} − {ADC_WET}) × 100 = <b>{S3['pct']:.1f} %</b>", body),
     Paragraph(f"ADC resolution = 5 V / 1023 = <b>{5 / 1023 * 1000:.2f} mV</b> per count", body),
     KeepTogether([Paragraph("Result", h2),
     Paragraph(f"Paancho sensors ka output naapa gaya aur unit me badla gaya. LDR aur NTC dono ka R badhte input ke saath ghata (LDR: {LDR[1]['adc']} → {LDR[-1]['adc']} counts, 1 → 1000 lux; NTC: {NTC[0]['adc']} → {NTC[-1]['adc']} counts, 25 → 80 °C). HC-SR04 se distance scale se match hua. IR module ne white card {IR_RANGE['White']} cm tak aur black card sirf {IR_RANGE['Black']} cm tak detect kiya. Soil sensor ka output nami badhne par ghata.", body)]),
     Paragraph("Precautions", h2),
     bl(["Common mistake: LDR / NTC ko bina 10 kΩ ke seedha analog pin par lagana — divider ke bina voltage change nahi milta.",
         "Common mistake: HC-SR04 ka ECHO (5 V) seedha ESP32 / 3.3 V board par — 1 kΩ / 2 kΩ divider lagao. HC-SR04 ko 5 V supply chahiye.",
         "NTC ko linear mat maano — Beta equation ya datasheet table use karo; thermistor ko paani me lagate waqt leads insulate karo.",
         "Resistive (do-prong) soil probe ko lagataar ON rakhne se electrodes corrode hote hain — reading ke time hi ON karo, ya capacitive sensor lo.",
         "IR module ko seedhi dhoop me test mat karo — sunlight me IR hota hai, false trigger. Range pot se set karo."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>LDR ka resistance roshni me kya hota hai?</b> — Kam hota hai (photoconductivity). Andhere me MΩ, tez roshni me kuch sau Ω.",
         "<b>NTC aur PTC me farak?</b> — NTC: temperature badhne par R ghatta; PTC: R badhta (PTC resettable fuse me use).",
         "<b>Resistive sensor ke saath divider kyun?</b> — ADC voltage padhta hai, resistance nahi; divider R ko V me badalta hai.",
         "<b>HC-SR04 ka formula?</b> — d = (echo time × speed of sound) / 2; 2 isliye kyunki awaaz jaati aur wapas aati hai.",
         "<b>HC-SR04 kis frequency par kaam karta hai?</b> — 40 kHz (insaan ke sunne ki range 20 kHz se upar).",
         "<b>Arduino UNO ka ADC kitne bit ka?</b> — 10-bit, 0–1023; 5 V reference par ≈ 4.9 mV per step.",
         "<b>Capacitive soil sensor resistive se better kyun?</b> — Metal mitti ko seedha nahi chhoota, isliye corrode nahi hota."])])]

SimpleDocTemplate(f"{O}/Comp11_Sensors_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Components 11 - Sensors").build(s)
print("ok")
