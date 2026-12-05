from common import (circuit, graph, VF, IF_M, VSUP, NF_, VR, IR_M, KN, V_CUTIN, A, B, RD, RD_T, KS, RSTAT, RREV, RS)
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

s = [Paragraph("Experiment 10: PN Junction Diode — V-I Characteristics", h1),
     Paragraph("RGPV BT-104 Basic Electrical &amp; Electronics Engineering Lab  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("PN junction (silicon) diode ki forward aur reverse bias V-I characteristics plot karna, aur cut-in voltage, static resistance, dynamic resistance aur reverse resistance nikaalna.", body),
     Paragraph("Apparatus", h2),
     bl(["Si diode 1N4007 (1 A, 1000 V PIV)", f"Resistor {RS / 1000:.0f} kΩ (current limiting)", "Variable DC regulated supply 0–30 V",
         "Digital multimeters: mA range (forward), µA range 0.1 µA resolution (reverse), voltmeter 0–2 V / 0–30 V", "Breadboard / diode trainer kit, connecting wires"]),
     Paragraph("Theory", h2),
     Paragraph("P-type aur N-type semiconductor ke junction par electrons aur holes diffuse hokar recombine hote hain, aur junction ke paas immobile ions ka <b>depletion layer</b> ban jaata hai. Isme ek barrier potential hota hai (Si ≈ 0.7 V, Ge ≈ 0.3 V).", body),
     bl(["<b>Forward bias:</b> P (anode) → +, N (cathode) → −. Barrier ghatta hai, depletion layer patli. Cut-in (knee) voltage ke baad current tezi se badhta hai.",
         "<b>Diode equation:</b> I = Is (e^(V / n·VT) − 1), VT ≈ 26 mV (room temp.), n = 1–2. Isliye curve exponential hai.",
         "<b>Reverse bias:</b> P → −, N → +. Depletion layer chaudi; sirf minority carriers ka reverse saturation current (nA–µA) behta hai. Ye temperature ke saath badhta hai.",
         "<b>Static resistance</b> R = V / I (ek point par).  <b>Dynamic resistance</b> rd = ΔV / ΔI (curve ka slope; theory me rd ≈ n·VT / I).",
         "Bahut zyada reverse voltage par breakdown (avalanche / Zener) hota hai — 1N4007 ke liye ~1000 V, lab me nahi pahunchte."]),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=170 * mm, height=69.6 * mm),
                   Paragraph("Forward: voltmeter seedha diode ke across, mA meter series me. Reverse: µA meter diode ke bilkul series me, aur voltmeter (µA meter + diode) ke across — taaki voltmeter ka apna current µA reading me na jude.", body)]),
     Paragraph("Procedure", h2),
     Paragraph("<b>Forward bias</b>", body),
     nl(["Circuit forward bias me jodo; supply zero par.", "Supply dheere-dheere badhao; diode voltage VF = 0 se 0.5 V tak 0.1 V steps me, phir 0.55, 0.6, 0.65 … chhote steps me.",
         "Har step par VF aur IF note karo; IF ~25 mA par ruk jao."]),
     Paragraph("<b>Reverse bias</b>", body),
     nl(["Diode ulta lagao, µA range select karo.", "VR = 0, 5, 10 … 30 V par IR note karo.", "Forward (mA) aur reverse (µA) graph alag scale par banao. Supply zero karke OFF."]),
     KeepTogether([Paragraph("Observation Table (sample readings)", h2),
     Paragraph("<b>Forward bias</b>", body), Spacer(1, 4),
     tbl(["S.No", "VF (V)", "IF (mA)", "Supply (V, approx.)"], [[k + 1, f"{VF[k]:g}", f"{IF_M[k]:.2f}", f"{VSUP[k]:.1f}"] for k in range(NF_)],
         [16 * mm, 30 * mm, 30 * mm, 40 * mm]),
     Spacer(1, 6), Paragraph("<b>Reverse bias</b>", body), Spacer(1, 4),
     tbl(["S.No", "VR (V)", "IR (µA)"], [[k + 1, f"{VR[k]}", f"{IR_M[k]:.1f}"] for k in range(len(VR))], [16 * mm, 30 * mm, 30 * mm]),
     Paragraph("Note: ye sample readings hain — apni lab ki actual readings file me likhein.", sub)]),
     KeepTogether([Paragraph("Graph", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=76.5 * mm),
                   Paragraph("Forward curve ~0.6 V tak lagbhag zero, phir exponentially upar (knee). Reverse current µA scale par bhi bahut chhota — mA scale par ye bilkul flat line dikhega.", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"Cut-in voltage ≈ <b>{V_CUTIN} V</b> (yahan IF = {IF_M[KN]:.2f} mA)", body),
     Paragraph(f"Static resistance at VF = {VF[KS]} V: R = {VF[KS]} / ({IF_M[KS]:.2f} × 10⁻³) = <b>{RSTAT} Ω</b>", body),
     Paragraph(f"Dynamic resistance: rd = ΔV / ΔI = ({VF[B]} − {VF[A]}) / (({IF_M[B]:.2f} − {IF_M[A]:.2f}) × 10⁻³) = <b>{RD} Ω</b>  (theory n·VT / I at {VF[KS]} V ≈ {RD_T:.2f} Ω)", body),
     Paragraph(f"Reverse resistance at 30 V: R = 30 / ({IR_M[-1]:.1f} × 10⁻⁶) ≈ <b>{RREV:.0f} MΩ</b>", body),
     Paragraph("Result", h2),
     Paragraph(f"Si diode 1N4007 ki V-I characteristics plot ki gayi. Cut-in voltage ≈ {V_CUTIN} V, static resistance {RSTAT} Ω (at {VF[KS]} V), dynamic resistance ≈ {RD} Ω aur reverse resistance ≈ {RREV:.0f} MΩ. Diode forward me conduct karta hai aur reverse me lagbhag open circuit hai.", body),
     Paragraph("Precautions", h2),
     bl(["Series resistor zaroor lagayein; forward current rating se upar na jaayein.", "Knee ke paas chhote voltage steps lein.",
         "Common mistake: reverse bias me voltmeter seedha diode ke across lagana — µA reading me voltmeter ka current judta hai.",
         "Common mistake: polarity ulti — band (stripe) wala end cathode hai.", "Common mistake: forward aur reverse ek hi scale par plot karna.",
         "Diode zyada der high current par na rakhein; garam hone par readings badalti hain."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>Cut-in voltage kya hai?</b> — Wo voltage jiske baad forward current tezi se badhta hai; Si ≈ 0.6–0.7 V, Ge ≈ 0.2–0.3 V.",
         "<b>Reverse saturation current kyun behta hai?</b> — Minority carriers ki wajah se; temperature har ~10 °C badhne par lagbhag double.",
         "<b>Depletion layer kya hai?</b> — Junction ke paas ka region jahan free carriers nahi, sirf immobile ions hain.",
         "<b>Static aur dynamic resistance me farak?</b> — Static = V/I ek point par; dynamic = ΔV/ΔI, curve ka slope.",
         "<b>Avalanche aur Zener breakdown?</b> — Avalanche: high reverse V par collision ionisation (light doping). Zener: heavy doping, strong field se electrons bond se tootte hain (~5 V se kam).",
         "<b>Ideal diode kaisa hota hai?</b> — Forward me short (0 Ω), reverse me open (∞ Ω)."])])]

SimpleDocTemplate(f"{O}/Exp10_PN_Diode_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Exp 10 - PN Junction Diode V-I").build(s)
print("ok")
