from common import circuit, equiv, graph, RLS, IN, RN, IN_M, RN_M, IL_M, IL_N, ERR, N, K, W_RTOT, W_ITOT, W_IN, W_P12, W_RN, W_IL, VTH_EQ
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
circuit(f"{O}/circuit_short_light.png", fg=(20, 30, 50), accent=(200, 70, 10), bg=(255, 255, 255, 255), meter=(31, 111, 209), mode="short")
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

s = [Paragraph("Experiment 5: Verification of Norton's Theorem", h1),
     Paragraph("RGPV BT-104 Basic Electrical &amp; Electronics Engineering Lab  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("Ek DC resistive network ka Norton equivalent circuit (IN, RN) nikaal kar load current calculate karna, aur use direct measured load current se compare karke Norton's Theorem verify karna.", body),
     Paragraph("Apparatus", h2),
     bl(["DC regulated power supply (0–30 V), 10 V par set", "DC milliammeter (0–10 mA) — 1 no.", "Digital multimeter (resistance range)", "DC voltmeter (0–20 V) — supply set karne ke liye",
         "Resistors: R1 = 470 Ω, R2 = 1 kΩ, R3 = 680 Ω (1/4 W)", "Load resistors RL = 470 Ω, 1 kΩ, 2.2 kΩ", "Breadboard aur connecting wires"]),
     Paragraph("Theory", h2),
     Paragraph("<b>Norton's Theorem:</b> Koi bhi linear, bilateral network, jo do terminals A–B par load ko feed karta hai, terminals A–B se dekhne par ek current source <b>IN</b> aur uske <b>parallel</b> me ek resistance <b>RN</b> ke barabar hota hai.", body),
     bl(["<b>IN</b> = terminals A–B ko short karne par bahne wala current (short-circuit current).",
         "<b>RN</b> = terminals A–B se dekha gaya resistance, jab saare independent sources hata diye jaayein (voltage source → short, current source → open). RN = Rth.",
         "Load current (current divider rule):  <b>IL = IN × RN / (RN + RL)</b>",
         "Norton aur Thevenin ek doosre ke dual hain:  Vth = IN × RN,  IN = Vth / Rth."]),
     Paragraph("RN parallel me kyun? Ideal current source ka internal resistance infinite hota hai, isliye network ka resistance source ke parallel me dikhaya jaata hai.", body),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=125 * mm, height=75.5 * mm),
                   Paragraph("Dashed box ke andar ka network (Vs, R1, R2, R3) Norton equivalent se replace hoga. Load RL aur ammeter terminals A–B ke beech series me.", body)]),
     KeepTogether([Paragraph("Short-circuit test (IN naapna)", h2), Image(f"{O}/circuit_short_light.png", width=110 * mm, height=66.4 * mm),
                   Paragraph("RL hata kar A–B ke beech sirf ammeter lagaya jaata hai. Ammeter ka resistance lagbhag zero hai, isliye ye A–B ka short hai aur reading = IN.", body)]),
     KeepTogether([Paragraph("Norton Equivalent Circuit", h2), Image(f"{O}/equiv_light.png", width=95 * mm, height=60.2 * mm)]),
     Paragraph("Procedure", h2),
     nl(["Circuit diagram ke hisaab se connections karo; supply 10 V par set karo.", "RL = 470 Ω lagao aur ammeter se load current IL (direct) note karo.",
         "RL hatao; terminals A–B ke beech sirf ammeter lagao. Ammeter ki reading = IN (short-circuit current).",
         "Supply OFF karke circuit se hatao aur uski jagah ek wire (short) lagao. Terminals A–B par multimeter se resistance naapo — yahi RN hai.",
         "IL = IN × RN / (RN + RL) calculate karo.", "RL = 1 kΩ aur 2.2 kΩ ke liye direct IL note karo aur calculated IL se compare karo."]),
     KeepTogether([Paragraph("Observation Table (sample readings)", h2),
     Paragraph(f"Measured IN (ammeter, A–B shorted) = <b>{IN_M:.2f} mA</b>;  measured RN (multimeter, Vs shorted) = <b>{RN_M:.3f} kΩ</b>", body), Spacer(1, 4),
     tbl(["S.No", "RL (kΩ)", "IL direct (mA)", "IL = IN·RN/(RN+RL) (mA)", "% diff"],
         [[k + 1, f"{RLS[k]/1000:g}", f"{IL_M[k]:.2f}", f"{IL_N[k]:.2f}", f"{ERR[k]:.2f}"] for k in range(N)]),
     Paragraph("Note: ye sample readings hain — apni lab ki actual readings file me likhein.", sub)]),
     KeepTogether([Paragraph("Graph", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=76.5 * mm),
                   Paragraph("Curve Norton formula se hai aur points ammeter ki direct readings hain. RL = 0 par curve IN se shuru hoti hai; RL badhne par IL ghatta hai.", body)]),
     Paragraph("Calculation (RL = 1 kΩ)", h2),
     Paragraph(f"A–B short karne par source ko dikhne wala resistance = R1 + (R2 ∥ R3) = 0.47 + (1 × 0.68)/(1 + 0.68) = <b>{W_RTOT} kΩ</b>", body),
     Paragraph(f"Total current = 10 / {W_RTOT} = <b>{W_ITOT} mA</b>", body),
     Paragraph(f"IN = current in R3 branch = {W_ITOT} × R2 / (R2 + R3) = {W_ITOT} × 1 / 1.68 = <b>{W_IN:.2f} mA</b>", body),
     Paragraph(f"RN = (R1 ∥ R2) + R3 = (0.47 × 1)/(0.47 + 1) + 0.68 = {W_P12} + 0.68 = <b>{W_RN} kΩ</b>", body),
     Paragraph(f"IL (theoretical) = {W_IN:.2f} × {W_RN} / ({W_RN} + 1) = <b>{W_IL:.2f} mA</b>", body),
     Paragraph(f"IL (from measured IN, RN) = {IN_M:.2f} × {RN_M:.3f} / ({RN_M:.3f} + 1) = {IL_N[K]:.2f} mA;  IL (direct ammeter) = {IL_M[K]:.2f} mA;  % diff = {ERR[K]} %", body),
     Paragraph(f"Check: Vth = IN × RN = {VTH_EQ:.2f} V (Thevenin equivalent bhi yahi deta).", body),
     Paragraph("Result", h2),
     Paragraph(f"Teeno load values par direct measured load current aur Norton equivalent se calculated load current lagbhag barabar hain (difference {min(ERR)}–{max(ERR)} %). Isliye Norton's Theorem verified hai.", body),
     Paragraph("Precautions", h2),
     bl(["IN naapte waqt RL poori tarah hata dein; A–B ke beech sirf ammeter ho.", "Ammeter ki range short-circuit current se zyada rakhein (yahan ≥ 10 mA).",
         "Common mistake: IN ke liye A–B par voltmeter lagana — Norton me short-circuit current chahiye.", "Common mistake: RN naapte waqt supply hata kar us jagah open chhod dena — voltage source ki jagah short lagana hai.",
         "Common mistake: current divider ulta lagana — IL = IN × RN/(RN + RL).", "RN multimeter se sirf tab naapein jab supply OFF aur hati ho."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>Norton equivalent circuit me kya hota hai?</b> — Current source IN aur uske parallel me resistance RN.",
         "<b>IN kaise naapte hain?</b> — Load hata kar terminals A–B short karke, ammeter se.",
         "<b>RN aur Rth me kya relation hai?</b> — Dono barabar hote hain.",
         "<b>Norton se Thevenin kaise banate hain?</b> — Vth = IN × RN, aur Rth = RN (source transformation).",
         "<b>Ideal current source ka internal resistance?</b> — Infinite; isliye RN parallel me lagta hai.",
         "<b>Kya ye non-linear circuits par lagta hai?</b> — Nahi, sirf linear bilateral networks par."])])]

SimpleDocTemplate(f"{O}/Exp05_Norton_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Exp 5 - Verification of Norton's Theorem").build(s)
print("ok")
