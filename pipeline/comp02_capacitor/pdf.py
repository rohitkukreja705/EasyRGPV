from common import (circuit, graph, fmt_c, code_pf, CODES, CODE_VAL, ELECTRO, VS, R, C, TAU, T_PTS, VC_CH, VR_CH, I_CH, VC_DIS,
                    V63, V37, TAU_G_CH, TAU_G_DIS, TAU_FIT, Q, E, I0, T5, I_V60)
from reportlab.lib.pagesizes import A4
from reportlab.platypus import KeepTogether, SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, ListFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import math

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

TYPES = [["Ceramic disc", "1 pF – 1 µF", "Nahi", "Decoupling, high frequency, filters"],
         ["Polyester / film", "1 nF – 10 µF", "Nahi", "Timing, audio coupling, stable value"],
         ["Aluminium electrolytic", "1 µF – 10 mF", "Haan (+/−)", "Power supply filter, bulk storage"],
         ["Tantalum", "0.1 – 470 µF", "Haan (+/−)", "Chhota size, low leakage, SMD boards"]]
v_tau = VS * (1 - math.exp(-1))
err_g = (TAU_G_CH - TAU) / TAU * 100
s = [Paragraph("Electronic Components 02: Capacitor — Types, Charging &amp; Discharging", h1),
     Paragraph("EasyRGPV  •  RGPV BT-104 Basic Electrical &amp; Electronics ke liye useful  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("Capacitor ke types pehchanna aur printed code se value padhna; RC circuit me charging aur discharging curve plot karke time constant τ = RC verify karna.", body),
     Paragraph("Apparatus", h2),
     bl(["Ceramic capacitors 104, 222; polyester film capacitors 473J, 105K", "Electrolytic capacitor 470 µF, 25 V",
         "Resistor 100 kΩ (¼ W), 1 kΩ (discharge ke liye)", "DC power supply 10 V, SPDT (two-way) switch",
         "Digital multimeter (DC V), stopwatch", "Breadboard, connecting wires"]),
     Paragraph("Theory", h2),
     Paragraph("Capacitor me do conducting plates ke beech insulating dielectric hota hai. Voltage lagane par plates par barabar aur ulta charge jama hota hai: <b>Q = C × V</b>. Unit farad (F); practical values pF, nF, µF me.", body),
     bl(["<b>Code (3 digit):</b> pehle 2 digit, teesra digit = kitne zero, answer pF me. 104 = 10 × 10⁴ pF = 100 000 pF = 100 nF = 0.1 µF.",
         "<b>Tolerance letter:</b> J = ±5%, K = ±10%, M = ±20%. 473J = 47 nF ±5%.",
         "<b>Electrolytic:</b> polarised — lamba leg (+), body par stripe wala leg (−). Value aur max voltage seedha body par likha hota hai.",
         "<b>Voltage rating:</b> working voltage se kam se kam 1.5–2 guna rakho (10 V circuit → 25 V cap).",
         "<b>Charging (R ke through):</b> Vc = V (1 − e<super>−t/RC</super>), current i = (V/R) e<super>−t/RC</super>.",
         "<b>Discharging:</b> Vc = V e<super>−t/RC</super>.",
         "<b>Time constant τ = R × C:</b> t = τ par charging 63.2% aur discharging 36.8% par. 5τ me ~99.3% — practically full.",
         "<b>Energy stored:</b> E = ½ C V²."]),
     KeepTogether([Paragraph("Capacitor Types", h2),
                   tbl(["Type", "Range", "Polarity", "Use"], TYPES, [38 * mm, 28 * mm, 22 * mm, 82 * mm])]),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=160 * mm, height=81.5 * mm),
                   Paragraph("Switch position 1: 10 V supply → 100 kΩ → 470 µF (charging). Position 2: supply hat jaati hai, capacitor usi 100 kΩ ke through ground me discharge hota hai. Voltmeter capacitor ke across; electrolytic ka (+) leg supply ki (+) side.", body)]),
     Paragraph("Procedure", h2),
     nl(["Part A: har capacitor ka code padho, value pF/nF/µF me aur tolerance likho. Electrolytic ka (+)/(−) leg aur voltage rating note karo.",
         "Part B: capacitor ko 1 kΩ se short karke poora discharge karo (Vc = 0 V).",
         "Circuit jodo. Switch ko position 1 par daalo aur usi waqt stopwatch start karo.",
         "Har 20 s par (140 s ke baad 40–60 s par) Vc note karo, 240 s tak.",
         "Vc ~10 V hone par switch ko position 2 par daalo, stopwatch reset karke discharging readings lo.",
         "Vc vs t ke dono graph banao; 6.32 V (charging) aur 3.68 V (discharging) wale point se τ padho."]),
     KeepTogether([Paragraph("Observation Table 1 — Capacitor codes", h2),
     tbl(["S.No", "Code / marking", "Type", "Value", "Tolerance"],
         [[k + 1, c, t, v, tol] for k, ((c, t, tol), v) in enumerate(zip(CODES, CODE_VAL))] + [[len(CODES) + 1, f"{ELECTRO[0]}, {ELECTRO[1]}", "Electrolytic", ELECTRO[0], "±20% (typ.)"]],
         [12 * mm, 34 * mm, 40 * mm, 28 * mm, 30 * mm])]),
     KeepTogether([Paragraph("Observation Table 2 — R = 100 kΩ, C = 470 µF, V = 10 V (sample readings)", h2),
     tbl(["S.No", "t (s)", "Vc charging (V)", "VR = V − Vc (V)", "I = VR/R (µA)", "Vc discharging (V)"],
         [[j + 1, t, f"{a:.2f}", f"{r:.2f}", f"{i:.1f}", f"{b:.2f}"] for j, (t, a, r, i, b) in enumerate(zip(T_PTS, VC_CH, VR_CH, I_CH, VC_DIS))],
         [12 * mm, 16 * mm, 32 * mm, 32 * mm, 30 * mm, 34 * mm]),
     Paragraph("Note: ye sample readings hain — apni lab ki actual readings file me likhein. Electrolytic ki tolerance ±20% hoti hai aur DMM ka input resistance bhi thoda load karta hai, isliye aapka τ thoda alag aa sakta hai.", sub)]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph(f"Left: charging — exponential rise, 6.32 V wali line t ≈ τ par cut karti hai. Right: discharging — exponential decay, 3.68 V par t ≈ τ. Green dotted line = 5τ = {T5:g} s.", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"τ (theory) = R × C = 100 × 10³ × 470 × 10⁻⁶ = <b>{TAU:g} s</b>;  5τ = <b>{T5:g} s</b>", body),
     Paragraph(f"t = τ par Vc = 10 × (1 − e⁻¹) = <b>{v_tau:.2f} V</b>", body),
     Paragraph(f"Charging graph se (6.32 V par) τ ≈ <b>{TAU_G_CH:g} s</b>; % error = ({TAU_G_CH:g} − {TAU:g}) / {TAU:g} × 100 = {err_g:.1f}% (readings ke beech straight-line interpolation ki wajah se)", body),
     Paragraph(f"Discharging graph se (3.68 V par) τ ≈ <b>{TAU_G_DIS:g} s</b>; ln(Vc) vs t ki slope = −1/τ se τ = <b>{TAU_FIT:g} s</b>", body),
     Paragraph(f"Initial current I₀ = V / R = 10 / 100 000 = <b>{I0 * 1e6:g} µA</b>; t = 60 s par I = {I_CH[I_V60]:g} µA", body),
     Paragraph(f"Charge Q = C V = 470 µF × 10 V = <b>{Q * 1e3:g} mC</b>;  Energy E = ½ C V² = ½ × 470 × 10⁻⁶ × 10² = <b>{E * 1e3:g} mJ</b>", body),
     Paragraph("Result", h2),
     Paragraph(f"Capacitor codes sahi padhe gaye (104 = 100 nF, 222 = 2.2 nF, 473J = 47 nF ±5%, 105K = 1 µF ±10%). RC circuit me charging exponential rise aur discharging exponential decay mila. Graph se time constant τ ≈ {TAU_G_CH:g} s, jo theoretical τ = RC = {TAU:g} s ke kareeb hai ({err_g:.1f}% error). Isse Vc = V(1 − e<super>−t/RC</super>) verify hota hai.", body),
     Paragraph("Precautions", h2),
     bl(["Common mistake: electrolytic ulta lagana — leakage badhti hai, capacitor garam ho kar phat sakta hai. Stripe (−) ground ki taraf.",
         "Common mistake: voltage rating ignore karna — rating hamesha supply se upar (yahan 25 V).",
         "Common mistake: pehle se charged capacitor se shuru karna — t = 0 par Vc zero hona chahiye; pehle 1 kΩ se discharge karo.",
         "Common mistake: chhota R ya chhota C lena — τ seconds se kam ho to stopwatch se readings nahi le paoge; τ ≥ 30 s rakho.",
         "Switch aur stopwatch ek saath chalao; bade charged capacitor ke dono terminal haath se mat chhuo."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>Capacitor DC ko block kyun karta hai?</b> — Charge hone ke baad current zero ho jaata hai. AC me plates baar-baar charge/discharge hoti hain, isliye current flow hota hai (Xc = 1/2πfC).",
         "<b>Time constant kya hai?</b> — τ = RC; itne time me capacitor 63.2% charge hota hai (ya 36.8% tak discharge).",
         "<b>473J ka matlab?</b> — 47 × 10³ pF = 47 nF, J = ±5%.",
         "<b>Series aur parallel capacitors?</b> — Parallel: C = C₁ + C₂; Series: 1/C = 1/C₁ + 1/C₂ (resistor ka ulta).",
         "<b>Dielectric ka kaam?</b> — Plates ko insulate karna aur capacitance badhana (C = ε A / d).",
         "<b>Electrolytic aur ceramic me farak?</b> — Electrolytic: badi value, polarised, low frequency. Ceramic: chhoti value, non-polar, high frequency."])])]

SimpleDocTemplate(f"{O}/Comp02_Capacitor_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Components 02 - Capacitor Types, Charging & Discharging").build(s)
print("ok")
