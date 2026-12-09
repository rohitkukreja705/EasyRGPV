from common import (circuit, graph, fmt_l, MARKS, MARK_VAL, mark_txt, V_DC, I_DC, R_MEAS, V_AC, I_AC, Z_EACH, Z_AVG,
                    XL, L_MEAS, L_WRONG, PHI, PF, QF, E_DC, XL100, FREQ)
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

TYPES = [["Air core", "nH – few µH", "Radio / RF circuits, saturation nahi hota"],
         ["Ferrite rod / toroid", "µH – mH", "SMPS, EMI filter, DC-DC converter"],
         ["Colour coded (axial)", "0.1 µH – 10 mH", "Chhote signal filters, oscillators"],
         ["SMD (chip / power)", "nH – mH", "Mobile, laptop boards, buck converter"],
         ["Iron core (laminated) choke", "0.1 – 10 H", "50 Hz: tube-light choke, power supply filter"]]
s = [Paragraph("Electronic Components 03: Inductor — Types, Reactance &amp; L Measurement", h1),
     Paragraph("EasyRGPV  •  RGPV BT-104 Basic Electrical &amp; Electronics ke liye useful  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("Inductor ke types pehchanna aur marking se value padhna; V-I method se ek iron-core choke ka resistance r, impedance Z, reactance XL aur inductance L nikaalna.", body),
     Paragraph("Apparatus", h2),
     bl(["Colour-coded inductors (10 µH, 220 µH), SMD inductors (101, 4R7, 472)", "Iron-core choke (unknown L)",
         "Variac / auto-transformer 0–60 V, 50 Hz; 6 V DC supply", "AC voltmeter 0–75 V, AC milliammeter 0–200 mA",
         "DC voltmeter, DC milliammeter", "Fuse, connecting wires"]),
     Paragraph("Theory", h2),
     Paragraph("Inductor taar ki coil hai. Current badalne par coil me back-emf banta hai jo us badlaav ka virodh karta hai (Lenz's law): <b>V = L di/dt</b>. Unit henry (H).", body),
     bl(["<b>Marking:</b> colour code resistor jaisa (digit, digit, multiplier, tolerance), par value <b>µH</b> me. SMD: 101 = 10 × 10¹ = 100 µH; 'R' = decimal point, 4R7 = 4.7 µH.",
         "<b>DC par:</b> steady current me di/dt = 0, isliye coil sirf apne taar ka resistance <b>r</b> dikhati hai.",
         "<b>AC par:</b> inductive reactance <b>XL = 2πfL</b>. Coil ka total impedance <b>Z = √(r² + XL²)</b>.",
         "Isliye r DC test se, Z AC test se: <b>XL = √(Z² − r²)</b>, <b>L = XL / (2πf)</b>.",
         "Phase angle φ = tan⁻¹(XL / r); current voltage se φ peeche (lagging). Power factor = cos φ = r / Z.",
         "Quality factor Q = XL / r. Stored energy E = ½ L I²."]),
     KeepTogether([Paragraph("Inductor Types", h2),
                   tbl(["Type", "Range", "Use"], TYPES, [48 * mm, 30 * mm, 92 * mm])]),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=160 * mm, height=81.5 * mm),
                   Paragraph("Variac (50 Hz) → AC milliammeter (series) → choke; AC voltmeter choke ke across. DC test ke liye wahi circuit, variac ki jagah 6 V DC supply aur DC meters.", body)]),
     Paragraph("Procedure", h2),
     nl(["Part A: har inductor ki colour bands / SMD code padho aur value µH / mH me likho.",
         "DC test: choke par 6 V DC lagao, current note karo; r = V / I.",
         "AC test: variac zero par rakh kar supply ON karo. Voltage 20 V se 60 V tak 10 V steps me badhao.",
         "Har step par V aur I note karo; Z = V / I nikaalo aur average lo.",
         "XL = √(Z² − r²) aur L = XL / (2π × 50) calculate karo.",
         "Variac wapas zero, phir supply OFF."]),
     KeepTogether([Paragraph("Observation Table 1 — Inductor markings", h2),
     tbl(["S.No", "Marking", "Value", "Tolerance"],
         [[k + 1, mark_txt(mk), v, t] for k, (mk, (v, t)) in enumerate(zip(MARKS, MARK_VAL))],
         [12 * mm, 62 * mm, 30 * mm, 26 * mm])]),
     KeepTogether([Paragraph("Observation Table 2 — Choke, DC and AC (50 Hz) test (sample readings)", h2),
     tbl(["S.No", "Supply", "V (V)", "I (mA)", "V / I (Ω)"],
         [[1, "DC", f"{V_DC:g}", f"{I_DC:g}", f"r = {R_MEAS:g}"]] +
         [[j + 2, "AC 50 Hz", f"{v:g}", f"{i:.1f}", f"Z = {z:.1f}"] for j, (v, i, z) in enumerate(zip(V_AC, I_AC, Z_EACH))],
         [12 * mm, 26 * mm, 22 * mm, 24 * mm, 34 * mm]),
     Paragraph(f"Z (average) = {Z_AVG:g} Ω. Note: ye sample readings hain — apni lab ki actual readings file me likhein.", sub)]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph(f"Left: same coil ka I vs V — DC line ka slope r = {R_MEAS:g} Ω, AC line ka slope Z = {Z_AVG:g} Ω. Right: XL = 2πfL frequency ke saath seedha badhta hai; r constant rehta hai.", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"r = V / I = {V_DC:g} / {I_DC:g} mA = <b>{R_MEAS:g} Ω</b>", body),
     Paragraph(f"Z (average) = <b>{Z_AVG:g} Ω</b>", body),
     Paragraph(f"XL = √(Z² − r²) = √({Z_AVG:g}² − {R_MEAS:g}²) = <b>{XL:g} Ω</b>", body),
     Paragraph(f"L = XL / (2πf) = {XL:g} / (2π × 50) = <b>{L_MEAS:g} H</b>", body),
     Paragraph(f"φ = tan⁻¹(XL / r) = tan⁻¹({XL:g} / {R_MEAS:g}) = <b>{PHI:g}°</b>;  power factor = r / Z = {PF:.3f} (lagging);  Q = XL / r = {QF:g}", body),
     Paragraph(f"Check: agar r ignore karke L = Z / 2πf lete to {L_WRONG:g} H aata (yahan farak kam, kyunki r ≪ XL). 100 Hz par XL = {XL100:.0f} Ω (double).", body),
     Paragraph(f"DC test current par stored energy E = ½ L I² = ½ × {L_MEAS:g} × ({I_DC:g} × 10⁻³)² = <b>{E_DC * 1e3:.1f} mJ</b>", body),
     KeepTogether([Paragraph("Result", h2),
     Paragraph(f"Inductor markings sahi padhi gayi (10 µH ±10%, 220 µH ±5%, 100 µH, 4.7 µH, 4.7 mH). Iron-core choke ka resistance r = {R_MEAS:g} Ω, impedance Z = {Z_AVG:g} Ω (50 Hz), reactance XL = {XL:g} Ω aur inductance <b>L = {L_MEAS:g} H</b>. 6 V DC aur 60 V AC par lagbhag same current mila — DC par sirf r, AC par Z current ko limit karta hai.", body)]),
     Paragraph("Precautions", h2),
     bl(["Common mistake: choke ko seedha 230 V mains par lagana — current bahut badhta hai, core saturate ho kar garam; variac se low voltage lo.",
         "Common mistake: AC test me DC meters (ya DC test me AC meters) — galat ya zero reading.",
         "Common mistake: Z ko hi XL maan lena — high-resistance coils me bada error; hamesha XL = √(Z² − r²).",
         "Common mistake: DC current chalte hue circuit tod dena — L di/dt se spark aur high-voltage kick; pehle supply zero karo.",
         "Variac hamesha zero se shuru; iron-core ka L current ke saath thoda badalta hai, isliye chhote current par readings lo."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>Inductor DC par short jaisa kyun behave karta hai?</b> — Steady DC me di/dt = 0, back-emf nahi banta; sirf taar ka resistance bachta hai.",
         "<b>XL kis par depend karta hai?</b> — XL = 2πfL; frequency ya inductance double to XL double.",
         "<b>SMD inductor par 4R7 ka matlab?</b> — 4.7 µH ('R' decimal point).",
         "<b>Series / parallel inductors?</b> — Series: L = L₁ + L₂; Parallel: 1/L = 1/L₁ + 1/L₂ (mutual coupling na ho to).",
         "<b>Iron core aur laminations kyun?</b> — Iron ki permeability zyada → kam turns me bada L; laminations eddy current loss kam karti hain.",
         "<b>Inductor me current voltage se kitna lag karta hai?</b> — Ideal inductor me 90°; real coil (r ke saath) me 90° se thoda kam (yahan ~84°)."])])]

SimpleDocTemplate(f"{O}/Comp03_Inductor_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Components 03 - Inductor Types, Reactance & L Measurement").build(s)
print("ok")
