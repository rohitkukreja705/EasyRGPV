from common import circuit, equiv, graph, RLS, VTH, RTH, VTH_M, RTH_M, IL_M, IL_TH, ERR, N, K, TH_VTH, TH_P12, TH_RTH, TH_IL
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
equiv(f"{O}/equiv_light.png", fg=(20, 30, 50), accent=(200, 70, 10), bg=(255, 255, 255, 255), meter=(31, 111, 209))

ss = getSampleStyleSheet()
body = ParagraphStyle("b", parent=ss["BodyText"], fontName="DV", fontSize=10.5, leading=15)
h1 = ParagraphStyle("h1", parent=body, fontName="DVB", fontSize=18, leading=23, spaceAfter=4)
h2 = ParagraphStyle("h2", parent=body, fontName="DVB", fontSize=13, leading=18, spaceBefore=10, spaceAfter=4, textColor=colors.HexColor("#C2410C"))
sub = ParagraphStyle("s", parent=body, textColor=colors.HexColor("#555555"))
eq = ParagraphStyle("c", parent=body, fontSize=13, leading=21, alignment=1)

def bl(items): return ListFlowable([Paragraph(t, body) for t in items], bulletType="bullet", leftIndent=14)
def nl(items): return ListFlowable([Paragraph(t, body) for t in items], bulletType="1", leftIndent=16)

def tbl(head, rows):
    t = Table([head] + rows, colWidths=[16 * mm, 26 * mm, 40 * mm, 52 * mm, 24 * mm])
    t.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), "DV"), ("FONTNAME", (0, 0), (-1, 0), "DVB"), ("FONTNAME", (-1, 1), (-1, -1), "DVB"),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#FDE8D7")), ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                           ("ALIGN", (0, 0), (-1, -1), "CENTER")]))
    return t

s = [Paragraph("Experiment 4: Verification of Thevenin's Theorem", h1),
     Paragraph("RGPV BT-104 Basic Electrical &amp; Electronics Engineering Lab  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("Ek DC resistive network ka Thevenin equivalent circuit (Vth, Rth) nikaal kar load current calculate karna, aur use direct measured load current se compare karke Thevenin's Theorem verify karna.", body),
     Paragraph("Apparatus", h2),
     bl(["DC regulated power supply (0–30 V), 12 V par set", "DC milliammeter (0–10 mA) — 1 no.", "DC voltmeter (0–20 V) — 1 no.", "Digital multimeter (resistance range)",
         "Resistors: R1 = 1 kΩ, R2 = 2.2 kΩ, R3 = 470 Ω (1/4 W)", "Load resistors RL = 1 kΩ, 2.2 kΩ, 3.3 kΩ", "Breadboard aur connecting wires"]),
     Paragraph("Theory", h2),
     Paragraph("<b>Thevenin's Theorem:</b> Koi bhi linear, bilateral network, jo do terminals A–B par load ko feed karta hai, terminals A–B se dekhne par ek single voltage source <b>Vth</b> aur uske series me ek resistance <b>Rth</b> ke barabar hota hai.", body),
     bl(["<b>Vth</b> = load hata kar terminals A–B ka open-circuit voltage.",
         "<b>Rth</b> = terminals A–B se dekha gaya resistance, jab saare independent sources hata diye jaayein (voltage source → short, current source → open; internal resistance rehta hai).",
         "Load current:  <b>IL = Vth / (Rth + RL)</b>"]),
     Paragraph("Fayda: load badalne par poora network dobara solve nahi karna padta — sirf RL badal kar formula lagao.", body),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=125 * mm, height=75.5 * mm),
                   Paragraph("Dashed box ke andar ka network (Vs, R1, R2, R3) Thevenin equivalent se replace hoga. Load RL aur ammeter terminals A–B ke beech series me.", body)]),
     KeepTogether([Paragraph("Thevenin Equivalent Circuit", h2), Image(f"{O}/equiv_light.png", width=90 * mm, height=61.6 * mm)]),
     Paragraph("Procedure", h2),
     nl(["Circuit diagram ke hisaab se connections karo; supply 12 V par set karo.", "RL = 1 kΩ lagao aur ammeter se load current IL (direct) note karo.",
         "RL hatao; terminals A–B par voltmeter lagakar open-circuit voltage note karo — yahi Vth hai.",
         "Supply OFF karke circuit se hatao aur uski jagah ek wire (short) lagao. Terminals A–B par multimeter se resistance naapo — yahi Rth hai.",
         "IL = Vth / (Rth + RL) calculate karo.", "RL = 2.2 kΩ aur 3.3 kΩ ke liye direct IL note karo aur calculated IL se compare karo."]),
     KeepTogether([Paragraph("Observation Table (sample readings)", h2),
     Paragraph(f"Measured Vth (open-circuit A–B) = <b>{VTH_M:.2f} V</b>;  measured Rth (multimeter, Vs shorted) = <b>{RTH_M:.3f} kΩ</b>", body), Spacer(1, 4),
     tbl(["S.No", "RL (kΩ)", "IL direct (mA)", "IL = Vth/(Rth+RL) (mA)", "% diff"],
         [[k + 1, f"{RLS[k]/1000:g}", f"{IL_M[k]:.2f}", f"{IL_TH[k]:.2f}", f"{ERR[k]:.2f}"] for k in range(N)]),
     Paragraph("Note: ye sample readings hain — apni lab ki actual readings file me likhein.", sub)]),
     KeepTogether([Paragraph("Graph", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=76.5 * mm),
                   Paragraph("Curve Thevenin formula se hai aur points ammeter ki direct readings hain; teeno points curve par hain. RL badhne par IL ghatta hai.", body)]),
     Paragraph("Calculation (RL = 2.2 kΩ)", h2),
     Paragraph(f"Vth = Vs × R2 / (R1 + R2) = 12 × 2.2 / 3.2 = <b>{TH_VTH} V</b>", body),
     Paragraph(f"Rth = (R1 ∥ R2) + R3 = (1 × 2.2)/(1 + 2.2) + 0.47 = {TH_P12} + 0.47 = <b>{TH_RTH} kΩ</b>", body),
     Paragraph(f"IL (theoretical) = {TH_VTH} / ({TH_RTH} + 2.2) = <b>{TH_IL} mA</b>", body),
     Paragraph(f"IL (from measured Vth, Rth) = {VTH_M:.2f} / ({RTH_M:.3f} + 2.2) = {IL_TH[K]:.2f} mA;  IL (direct ammeter) = {IL_M[K]:.2f} mA;  % diff = {ERR[K]} %", body),
     Paragraph("Result", h2),
     Paragraph(f"Teeno load values par direct measured load current aur Thevenin equivalent se calculated load current lagbhag barabar hain (difference {min(ERR)}–{max(ERR)} %). Isliye Thevenin's Theorem verified hai.", body),
     Paragraph("Precautions", h2),
     bl(["Vth naapte waqt RL poori tarah hata dein (A–B open).", "Rth multimeter se sirf tab naapein jab supply OFF aur circuit se hati ho — supply ON par ohmmeter galat reading deta hai aur kharab ho sakta hai.",
         "Common mistake: supply hata kar us jagah open chhod dena — voltage source ki jagah short lagana hai.", "Common mistake: RL laga rehte hue Vth naapna — woh load voltage hai, Thevenin voltage nahi.",
         "Ammeter RL ke series me, polarity sahi ho.", "Connections tight hon; supply voltmeter se set karein."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>Thevenin equivalent circuit me kya hota hai?</b> — Ek voltage source Vth aur uske series me resistance Rth.",
         "<b>Vth kaise naapte hain?</b> — Load hata kar terminals A–B ka open-circuit voltage.",
         "<b>Rth nikalte waqt sources ka kya karte hain?</b> — Voltage source short, current source open (internal resistance rehne dete hain).",
         "<b>Thevenin aur Norton me relation?</b> — Rth = Rn aur Vth = In × Rn.",
         "<b>Thevenin theorem kab useful hai?</b> — Jab ek hi branch (load) ko baar-baar badalna ho.",
         "<b>Kya ye non-linear circuits par lagta hai?</b> — Nahi, sirf linear networks par."])])]

SimpleDocTemplate(f"{O}/Exp04_Thevenin_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Exp 4 - Verification of Thevenin's Theorem").build(s)
print("ok")
