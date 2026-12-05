from common import (circuit, graph, R, VL, N, K, S_VPH, S_IL, S_IPH, S_RV, S_P, D_VPH, D_IPH, D_IL, D_RI, D_P, S_RV_AVG, D_RI_AVG)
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

def tbl(head, rows):
    t = Table([head] + rows, colWidths=[14 * mm, 26 * mm, 26 * mm, 26 * mm, 26 * mm, 34 * mm])
    t.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), "DV"), ("FONTNAME", (0, 0), (-1, 0), "DVB"), ("FONTNAME", (-2, 1), (-2, -1), "DVB"),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#FDE8D7")), ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                           ("ALIGN", (0, 0), (-1, -1), "CENTER"), ("FONTSIZE", (0, 0), (-1, -1), 9)]))
    return t

P_RATIO = D_P[K] / S_P[K]
s = [Paragraph("Experiment 9: Star &amp; Delta Connection — Line vs Phase Voltage &amp; Current", h1),
     Paragraph("RGPV BT-104 Basic Electrical &amp; Electronics Engineering Lab  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("Balanced 3-phase resistive load ko star (Y) aur delta (Δ) me jod kar line aur phase voltage / current ka relation verify karna.", body),
     Paragraph("Apparatus", h2),
     bl(["3-φ AC supply: 400 V (line), 50 Hz", "3-φ variac (0–470 V)", f"3 rheostats (load): {R:.0f} Ω, 2 A each", "TPST switch with fuse",
         "Voltmeters: 0–500 V (2 nos)", "Ammeters: 0–5 A AC, digital (2 nos)", "Connecting wires"]),
     Paragraph("Theory", h2),
     Paragraph("3-phase supply me teen voltages (R, Y, B) barabar magnitude ki aur ek doosre se 120° phase difference par hoti hain. <b>Line voltage VL</b> do lines ke beech hoti hai, <b>phase voltage Vph</b> ek load element (phase) ke across. Isi tarah <b>line current IL</b> supply line me aur <b>phase current Iph</b> ek phase element me behta hai.", body),
     bl(["<b>Star (Y):</b> teeno phases ka ek end common point (neutral N) par.  <b>VL = √3 Vph</b>,  <b>IL = Iph</b>. VL apne phase voltage se 30° aage hoti hai.",
         "<b>Delta (Δ):</b> teeno phases ek closed loop me (R–Y, Y–B, B–R).  <b>VL = Vph</b>,  <b>IL = √3 Iph</b>.",
         "√3 kyun: do 120° wale equal phasors ka difference = 2 V cos 30° = √3 V.",
         "Power (balanced): <b>P = √3 VL IL cos φ = 3 Vph Iph cos φ</b>. Resistive load par cos φ = 1.",
         "Same R aur same VL par delta ki power star se 3 guna hoti hai (har phase par √3 guna voltage → 3 guna power).",
         "Ghar ki supply star hai: 400 V line, 400/√3 ≈ 230 V phase (line to neutral)."]),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=170 * mm, height=75 * mm),
                   Paragraph("Star: AL line R me, VL lines R–Y ke beech, Vph R1 ke across (R node se star point N tak). Delta: AL line R me, VL = Vph R–Y ke beech, Aph R1 ke series me.", body)]),
     Paragraph("Procedure", h2),
     Paragraph("<b>Part A — Star</b>", body),
     nl(["Teeno rheostats 300 Ω par set karke star me jodo; variac zero par rakho.", "Supply ON karke variac se VL = 100, 200, 300, 400 V karo.", "Har step par VL, Vph aur IL note karo."]),
     Paragraph("<b>Part B — Delta</b>", body),
     nl(["Variac zero, supply OFF karke load ko delta me jodo; Aph ek phase ke series me lagao.", "Wahi VL steps par VL, Iph aur IL note karo.",
         "VL/Vph (star) aur IL/Iph (delta) nikaalo; Vph vs VL aur IL vs Iph graph banao.", "Variac zero karke supply OFF."]),
     KeepTogether([Paragraph("Observation Table (sample readings)", h2),
     Paragraph("<b>Part A: Star</b>", body), Spacer(1, 4),
     tbl(["S.No", "VL (V)", "Vph (V)", "IL = Iph (A)", "VL / Vph", "P = √3 VL IL (W)"],
         [[k + 1, f"{VL[k]}", f"{S_VPH[k]:.1f}", f"{S_IL[k]:.3f}", f"{S_RV[k]:.3f}", f"{S_P[k]:.1f}"] for k in range(N)]),
     Paragraph(f"Average VL / Vph = {S_RV_AVG}", body), Spacer(1, 6),
     Paragraph("<b>Part B: Delta</b>", body), Spacer(1, 4),
     tbl(["S.No", "VL = Vph (V)", "Iph (A)", "IL (A)", "IL / Iph", "P = √3 VL IL (W)"],
         [[k + 1, f"{D_VPH[k]:.0f}", f"{D_IPH[k]:.3f}", f"{D_IL[k]:.3f}", f"{D_RI[k]:.3f}", f"{D_P[k]:.1f}"] for k in range(N)]),
     Paragraph(f"Average IL / Iph = {D_RI_AVG}", body),
     Paragraph("Note: ye sample readings hain — apni lab ki actual readings file me likhein.", sub)]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=76.5 * mm),
                   Paragraph("Vph vs VL: delta ki line ka slope 1, star ka 1/√3 = 0.577. IL vs Iph: star ka slope 1, delta ka √3 = 1.732. Sab seedhi lines origin se.", body)]),
     Paragraph("Calculation (VL = 400 V)", h2),
     Paragraph(f"Star: VL / Vph = 400 / {S_VPH[K]:.1f} = <b>{S_RV[K]:.3f}</b> ≈ √3;  theory Vph = 400/√3 = 230.9 V;  IL = Iph = {S_IL[K]:.3f} A (theory 230.9/300 = 0.770 A)", body),
     Paragraph(f"Delta: IL / Iph = {D_IL[K]:.3f} / {D_IPH[K]:.3f} = <b>{D_RI[K]:.3f}</b> ≈ √3;  theory Iph = 400/300 = 1.333 A, IL = 2.309 A", body),
     Paragraph(f"Power: star = √3 × 400 × {S_IL[K]:.3f} = {S_P[K]:.1f} W;  delta = √3 × 400 × {D_IL[K]:.3f} = {D_P[K]:.1f} W;  ratio = <b>{P_RATIO:.2f}</b> ≈ 3", body),
     Paragraph("Result", h2),
     Paragraph(f"Star connection me VL / Vph = {S_RV_AVG} ≈ √3 aur IL = Iph; delta connection me VL = Vph aur IL / Iph = {D_RI_AVG} ≈ √3 paaya gaya. Relations verified. Same supply par delta load ne star se ~3 guna power li.", body),
     Paragraph("Precautions", h2),
     bl(["Variac zero se shuru karein; connection badalne se pehle supply OFF karein.", "Rheostat ka current rating (2 A) exceed na ho; teeno phases ka resistance barabar rakhein.",
         "Common mistake: star me Vph ko do lines ke beech naapna — wo VL hai; phase voltage line aur star point ke beech naapein.",
         "Common mistake: delta me phase ammeter ko line me lagana — wo IL padhega.",
         "Common mistake: 230 V rated lamps ko delta me 400 V par chalana.", "3-φ par line-to-line 400 V hota hai — meters aur wires rated hone chahiye."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>Star me VL aur Vph ka relation?</b> — VL = √3 Vph, aur VL apne Vph se 30° aage.",
         "<b>Delta me neutral kyun nahi hota?</b> — Teeno phases loop me hain, koi common point nahi.",
         "<b>Balanced star me neutral current kitna?</b> — Zero; teeno phase currents ka phasor sum zero.",
         "<b>Star-delta starter kyun use hota hai?</b> — Start par star me phase voltage 1/√3 guna, isliye starting current aur torque 1/3.",
         "<b>Distribution me star kyun?</b> — Neutral milta hai, isliye 230 V (single phase) aur 400 V (3-φ) dono mil jaate hain.",
         "<b>Phase sequence kya hai?</b> — R, Y, B voltages kis order me peak par aate hain; ye motor ki rotation direction decide karta hai."])])]

SimpleDocTemplate(f"{O}/Exp09_Star_Delta_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Exp 9 - Star & Delta Connection").build(s)
print("ok")
