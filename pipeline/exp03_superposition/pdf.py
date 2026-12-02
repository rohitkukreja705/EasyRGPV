from common import circuit, graph, SETS, IA, IB, IT, ISUM, ERR, N, K, V1K, V2K, TH_A, TH_B, TH_I, TH_RA, TH_RB, TH_ISA, TH_ISB, P23, P13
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
eq = ParagraphStyle("c", parent=body, fontSize=13, leading=21, alignment=1)

def bl(items): return ListFlowable([Paragraph(t, body) for t in items], bulletType="bullet", leftIndent=14)
def nl(items): return ListFlowable([Paragraph(t, body) for t in items], bulletType="1", leftIndent=16)

def tbl(head, rows):
    t = Table([head] + rows, colWidths=[14 * mm, 20 * mm, 20 * mm, 26 * mm, 26 * mm, 26 * mm, 30 * mm])
    t.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), "DV"), ("FONTNAME", (0, 0), (-1, 0), "DVB"), ("FONTNAME", (-1, 1), (-1, -1), "DVB"),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#FDE8D7")), ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                           ("ALIGN", (0, 0), (-1, -1), "CENTER")]))
    return t

ek = round(abs(ISUM[K] - IT[K]) / IT[K] * 100, 2)

s = [Paragraph("Experiment 3: Verification of Superposition Theorem", h1),
     Paragraph("RGPV BT-104 Basic Electrical &amp; Electronics Engineering Lab  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("Do DC voltage sources wale linear resistive circuit me Superposition Theorem ko verify karna.", body),
     Paragraph("Apparatus", h2),
     bl(["Dual-channel DC regulated power supply (0–30 V) — V1 aur V2", "DC milliammeter (0–10 mA) — 1 no.", "DC voltmeter (0–20 V) — supply set karne ke liye",
         "Resistors: R1 = 1 kΩ, R2 = 1.5 kΩ, R3 = 2.2 kΩ (1/4 W)", "Two-way (SPDT) switches S1, S2 — 2 nos.", "Breadboard aur connecting wires"]),
     Paragraph("Theory", h2),
     Paragraph("<b>Superposition Theorem:</b> Kisi linear, bilateral network me agar ek se zyada independent sources hon, to kisi bhi branch ka current (ya voltage) har source ke <b>akele</b> kaam karne par us branch me aane wale currents ka <b>algebraic sum</b> hota hai.", body),
     Paragraph("Ek source ka effect nikalte waqt baaki sources ko hata dete hain: <b>ideal voltage source → short circuit</b>, <b>ideal current source → open circuit</b>. Agar source ka internal resistance ho to woh circuit me rehta hai.", body),
     Paragraph("Is circuit me R3 ka current:", body),
     Paragraph("<b>I = I' + I''</b>", eq),
     Paragraph("I' = sirf V1 active (V2 short) par R3 ka current;  I'' = sirf V2 active (V1 short) par R3 ka current. Theorem power par lagu nahi hota, kyunki P = I²R current ke saath linear nahi hai.", body),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=125 * mm, height=75.5 * mm)]),
     Paragraph("S1 aur S2 two-way switches hain: upar ki position par source juda hai, neeche ki position par source hat jaata hai aur us jagah branch short ho jaati hai. Ammeter A, R3 ke series me hai.", body),
     Paragraph("Procedure", h2),
     nl(["Circuit diagram ke hisaab se connections karo; ammeter ka + terminal node N ki taraf.", "Voltmeter se V1 = 12 V aur V2 = 8 V set karo.",
         "S1 aur S2 dono source position par rakho; ammeter se I note karo.", "S2 ko short position par karo (sirf V1 active); I' note karo.",
         "S2 wapas source par, S1 ko short par karo (sirf V2 active); I'' note karo.", "(10 V, 5 V) aur (15 V, 10 V) ke liye repeat karo.",
         "Har set me I' + I'' calculate karke I se compare karo."]),
     Paragraph("Observation Table (sample readings)", h2),
     tbl(["S.No", "V1 (V)", "V2 (V)", "I' (mA)", "I'' (mA)", "I (mA)", "I' + I'' (mA)"],
         [[k + 1, SETS[k][0], SETS[k][1], f"{IA[k]:.2f}", f"{IB[k]:.2f}", f"{IT[k]:.2f}", f"{ISUM[k]:.2f}"] for k in range(N)]),
     Paragraph("Note: ye sample readings hain — apni lab ki actual readings file me likhein.", sub),
     KeepTogether([Paragraph("Graph", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=76.5 * mm),
                   Paragraph("Har set par grey bar (I, dono sources) aur stacked bar (I' + I'') lagbhag barabar height ke hain.", body)]),
     Paragraph(f"Calculation (set {K + 1}: V1 = {V1K} V, V2 = {V2K} V)", h2),
     Paragraph(f"<b>Sirf V1 active (V2 short):</b> R2 ∥ R3 = (1.5 × 2.2)/(1.5 + 2.2) = {P23/1000:.3f} kΩ;  R_total = 1 + {P23/1000:.3f} = {TH_RA} kΩ;  I_s = {V1K} / {TH_RA} = {TH_ISA} mA;  I' = I_s × R2/(R2 + R3) = {TH_ISA} × 1.5/3.7 = <b>{TH_A} mA</b>", body),
     Paragraph(f"<b>Sirf V2 active (V1 short):</b> R1 ∥ R3 = (1 × 2.2)/(1 + 2.2) = {P13/1000:.4f} kΩ;  R_total = 1.5 + {P13/1000:.4f} = {TH_RB} kΩ;  I_s = {V2K} / {TH_RB} = {TH_ISB} mA;  I'' = I_s × R1/(R1 + R3) = {TH_ISB} × 1/3.2 = <b>{TH_B} mA</b>", body),
     Paragraph(f"<b>Theoretical:</b> I = I' + I'' = {TH_A} + {TH_B} = <b>{TH_I} mA</b>", body),
     Paragraph(f"<b>Measured:</b> I' + I'' = {IA[K]:.2f} + {IB[K]:.2f} = {ISUM[K]:.2f} mA;  I = {IT[K]:.2f} mA;  % difference = {abs(ISUM[K]-IT[K]):.2f} / {IT[K]:.2f} × 100 = {ek} %", body),
     Paragraph("Result", h2),
     Paragraph(f"Teeno sets me R3 ka current I, I' + I'' ke lagbhag barabar hai (difference {min(ERR)}–{max(ERR)} %), aur theoretical value se bhi match karta hai. Isliye Superposition Theorem verified hai.", body),
     Paragraph("Precautions", h2),
     bl(["Supply voltage voltmeter se set karein, knob ke scale par bharosa na karein.", "Ammeter R3 ke series me ho, polarity sahi ho.",
         "Source hatane ke liye power supply ke terminals ko kabhi seedha short na karein — supply damage ho sakti hai. Switch se branch short karein.",
         "Common mistake: source hata kar branch open chhod dena — voltage source ki jagah short chahiye.",
         "Agar koi current ulti direction me aaye to use negative sign ke saath jodein.", "Readings jaldi lein taaki resistors garam na hon."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>Superposition theorem kin circuits par lagu hota hai?</b> — Linear aur bilateral elements wale circuits par.",
         "<b>Voltage source ko kaise remove karte hain?</b> — Short circuit karke (ya uske internal resistance se replace karke).",
         "<b>Current source ko kaise remove karte hain?</b> — Open circuit karke.",
         "<b>Power par superposition kyu nahi lagta?</b> — P = I²R; (I' + I'')² ≠ I'² + I''², isliye power linear nahi hai.",
         "<b>Diode ya transistor wale circuit me lagega?</b> — Nahi, ye non-linear elements hain.",
         "<b>Dependent sources ka kya karte hain?</b> — Unhe hataya nahi jaata, woh circuit me rehte hain."])])]

SimpleDocTemplate(f"{O}/Exp03_Superposition_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Exp 3 - Verification of Superposition Theorem").build(s)
print("ok")
