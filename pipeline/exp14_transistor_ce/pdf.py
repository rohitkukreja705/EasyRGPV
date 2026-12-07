from common import (circuit, graph, VBE_PTS, IB_IN, VCE_PTS, IC_OUT, IB_OUT, RI, RO, BDC, BAC, ALPHA, VKNEE, SHIFT_MV, RB, RC, BF, VA)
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

def fi(x): return "—" if x is None else f"{x:.1f}"
i68, i70 = VBE_PTS.index(0.68), VBE_PTS.index(0.70)
k4, k6, k10 = VCE_PTS.index(4), VCE_PTS.index(6), VCE_PTS.index(10)
s = [Paragraph("Experiment 14: Transistor CE Configuration Characteristics", h1),
     Paragraph("RGPV BT-104 Basic Electrical &amp; Electronics Engineering Lab  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("NPN transistor ki common-emitter (CE) configuration me input characteristics (IB vs VBE) aur output characteristics (IC vs VCE) plot karna, aur input resistance, output resistance aur current gain β nikaalna.", body),
     Paragraph("Apparatus", h2),
     bl(["NPN transistor BC547", f"Base resistor RB = {RB / 1e3:.0f} kΩ, collector resistor RC = {RC:.0f} Ω", "Dual variable DC power supply: VBB 0–12 V, VCC 0–15 V",
         "DC microammeter 0–200 µA, DC milliammeter 0–10 mA", "DC voltmeters 0–1 V (VBE) aur 0–20 V (VCE)", "Breadboard, connecting wires"]),
     Paragraph("Theory", h2),
     Paragraph("Common-emitter configuration me emitter input (base–emitter) aur output (collector–emitter) dono ka common terminal hota hai. Transistor ko amplifier ki tarah chalane ke liye B–E junction forward biased aur C–B junction reverse biased hona chahiye (active region).", body),
     bl(["<b>Input characteristic:</b> VCE constant rakh kar IB vs VBE. Ye forward-biased diode jaisa curve hai — silicon me ~0.6 V ke baad IB tezi se badhta hai.",
         f"VCE = 0 par C–B junction bhi forward hota hai, isliye same VBE par IB zyada — curve left me (yahan ~{SHIFT_MV} mV). VCE badhane par curve right shift hota hai (Early effect / base-width modulation).",
         "<b>Output characteristic:</b> IB constant rakh kar IC vs VCE. Teen regions: <b>saturation</b> (VCE &lt; ~0.2 V, dono junction forward, IC tezi se badhta hai), <b>active</b> (IC ≈ β·IB, lagbhag flat), <b>cut-off</b> (IB = 0, IC ≈ 0).",
         "Active region me halka upward slope <b>Early effect</b> ki wajah se: VCE badhne se effective base width kam, IC thoda badhta hai.",
         "<b>β</b> = IC / IB,  <b>α</b> = IC / IE = β / (1 + β),  IE = IB + IC.",
         "<b>Input resistance</b> ri = ΔVBE / ΔIB (VCE const).  <b>Output resistance</b> ro = ΔVCE / ΔIC (IB const).  <b>βac</b> = ΔIC / ΔIB (VCE const)."]),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=160 * mm, height=81.5 * mm),
                   Paragraph("Base circuit: VBB → RB → µA meter → base, VBE voltmeter B–E ke across. Collector circuit: VCC → RC → mA meter → collector, VCE voltmeter C–E ke across. Emitter dono supplies ke negative se (common). BC547 ka flat face saamne rakh kar leads: C, B, E.", body)]),
     Paragraph("Procedure", h2),
     nl(["Circuit jodo; dono supplies zero par rakh kar ON karo.",
         "<b>Input:</b> VCC se VCE = 0 V rakho. VBB dheere badhao aur har VBE par IB note karo (IB ~150 µA tak).",
         "VCE = 5 V fix karke same VBE values par IB note karo (VCE har reading par check karo).",
         "<b>Output:</b> VBB se IB = 10 µA set karo. VCC badhate hue VCE = 0.05 V se 10 V tak IC note karo.",
         "IB = 20 µA aur 30 µA ke liye repeat karo; IB drift ho to dobara set karo.",
         "Graphs plot karke slope se ri, ro, β nikaalo. Supplies zero karke OFF."]),
     KeepTogether([Paragraph("Observation Table 1 — Input characteristics (sample readings)", h2),
     tbl(["S.No", "VBE (V)", "IB (µA) at VCE = 0 V", "IB (µA) at VCE = 5 V"],
         [[j + 1, f"{v:.2f}", fi(IB_IN[0.0][j]), fi(IB_IN[5.0][j])] for j, v in enumerate(VBE_PTS)],
         [14 * mm, 24 * mm, 42 * mm, 42 * mm]),
     Paragraph("— : IB 150 µA se zyada, reading nahi li.", sub)]),
     KeepTogether([Paragraph("Observation Table 2 — Output characteristics (sample readings)", h2),
     tbl(["S.No", "VCE (V)"] + [f"IC (mA), IB = {b} µA" for b in IB_OUT],
         [[j + 1, f"{v:g}"] + [f"{IC_OUT[b][j]:.2f}" for b in IB_OUT] for j, v in enumerate(VCE_PTS)],
         [12 * mm, 18 * mm, 44 * mm, 44 * mm, 44 * mm]),
     Paragraph("Note: ye sample readings hain — apni lab ki actual readings file me likhein.", sub)]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph("Left: input characteristics (VCE = 5 V curve right me). Right: output characteristics — saturation (shaded), active region (lagbhag flat lines), cut-off (IB = 0).", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"Input resistance (VCE = 5 V): ri = ΔVBE / ΔIB = (0.70 − 0.68) / ({IB_IN[5.0][i70]} − {IB_IN[5.0][i68]}) µA = <b>{RI} Ω</b>", body),
     Paragraph(f"Output resistance (IB = 20 µA): ro = ΔVCE / ΔIC = (10 − 4) V / ({IC_OUT[20][k10]} − {IC_OUT[20][k4]}) mA = <b>{RO} kΩ</b>", body),
     Paragraph(f"DC current gain (VCE = 6 V): βdc = IC / IB = {IC_OUT[20][k6]} mA / 20 µA = <b>{BDC}</b>", body),
     Paragraph(f"AC current gain (VCE = 6 V): βac = ΔIC / ΔIB = ({IC_OUT[30][k6]} − {IC_OUT[10][k6]}) mA / (30 − 10) µA = <b>{BAC}</b>", body),
     Paragraph(f"α = β / (1 + β) = {BDC} / {BDC + 1:.1f} = <b>{ALPHA}</b>", body),
     Paragraph("Result", h2),
     Paragraph(f"CE configuration ki input aur output characteristics plot ki gayi. Input resistance ri ≈ {RI} Ω (low), output resistance ro ≈ {RO} kΩ (high), current gain β ≈ {BDC:.0f}, α ≈ {ALPHA}. Saturation VCE &lt; {VKNEE} V par.", body),
     Paragraph("Precautions", h2),
     bl(["Transistor ke pins datasheet se pehchaan kar lagaayein (BC547: flat face saamne — C, B, E).", "Meters ki polarity aur range sahi ho: base me µA meter, collector me mA meter.",
         "Common mistake: RB ke bina VBB seedha base par — IB bahut zyada, transistor damage.",
         "Common mistake: output readings ke dauraan IB constant na rakhna — har VCE par IB check karein.",
         "Common mistake: input readings me VCE constant na rakhna — curve galat jagah aata hai.",
         "Power dissipation IC × VCE 500 mW (BC547 rating) se kam rahe; supplies dheere badhayein."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>CE configuration sabse zyada kyun use hoti hai?</b> — Current gain aur voltage gain dono milte hain (power gain sabse zyada), output 180° phase shifted.",
         "<b>Active region ke liye biasing?</b> — B–E forward, C–B reverse.",
         "<b>Saturation aur cut-off kya hai?</b> — Saturation: dono junction forward, VCE ≈ 0.2 V (switch ON). Cut-off: dono reverse, IC ≈ 0 (switch OFF).",
         "<b>Early effect kya hai?</b> — VCE badhne se C–B depletion region chauda, effective base width kam; IC thoda badhta hai (output curve me slope).",
         "<b>α aur β ka relation?</b> — β = α / (1 − α), α = β / (1 + β). α hamesha 1 se kam.",
         "<b>Input resistance kam aur output resistance zyada kyun?</b> — Input forward-biased junction hai, output reverse-biased C–B junction se dikhta hai."])])]

SimpleDocTemplate(f"{O}/Exp14_Transistor_CE_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Exp 14 - Transistor CE Characteristics").build(s)
print("ok")
