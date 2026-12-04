from common import (circuit, graph, phasor, CS, V_M, I_M, VR_M, VL_M, VC_M, W_M, Z_M, PF_M, KIND, N, K, KR, C_RES, XL,
                    E_V, E_I, E_VR, E_VL, E_VC, E_W, E_Z, E_PF, E_PHI, E_R, E_RT, E_r, E_ZCOIL, E_XL, E_L, E_XC, E_C, E_SUM, T_Z, T_PF, T_XC, T_XL)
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
phasor(f"{O}/phasor_light.png", dark=False)

ss = getSampleStyleSheet()
body = ParagraphStyle("b", parent=ss["BodyText"], fontName="DV", fontSize=10.5, leading=15)
h1 = ParagraphStyle("h1", parent=body, fontName="DVB", fontSize=18, leading=23, spaceAfter=4)
h2 = ParagraphStyle("h2", parent=body, fontName="DVB", fontSize=13, leading=18, spaceBefore=10, spaceAfter=4, textColor=colors.HexColor("#C2410C"))
sub = ParagraphStyle("s", parent=body, textColor=colors.HexColor("#555555"))
eq = ParagraphStyle("c", parent=body, fontSize=13, leading=21, alignment=1)

def bl(items): return ListFlowable([Paragraph(t, body) for t in items], bulletType="bullet", leftIndent=14)
def nl(items): return ListFlowable([Paragraph(t, body) for t in items], bulletType="1", leftIndent=16)

def tbl(head, rows):
    t = Table([head] + rows, colWidths=[15 * mm, 16 * mm, 17 * mm, 17 * mm, 17 * mm, 17 * mm, 16 * mm, 21 * mm, 23 * mm])
    t.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), "DV"), ("FONTNAME", (0, 0), (-1, 0), "DVB"), ("FONTNAME", (-1, 1), (-1, -1), "DVB"),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#FDE8D7")), ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                           ("ALIGN", (0, 0), (-1, -1), "CENTER"), ("FONTSIZE", (0, 0), (-1, -1), 9)]))
    return t

s = [Paragraph("Experiment 7: R-L-C Series AC Circuit — Impedance &amp; Power Factor", h1),
     Paragraph("RGPV BT-104 Basic Electrical &amp; Electronics Engineering Lab  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("R-L-C series AC circuit me current, voltages aur power naap kar circuit ka impedance Z aur power factor cos φ nikaalna, aur dekhna ki C badalne par ye kaise badalte hain.", body),
     Paragraph("Apparatus", h2),
     bl(["1-φ variac / autotransformer (0–270 V), output 100 V, 50 Hz", "Rheostat R = 100 Ω, 2 A", "Choke coil (L ≈ 0.4 H, coil resistance r ≈ 20 Ω)",
         "Capacitor bank 10–50 µF (voltage rating ≥ 250 V AC)", "MI ammeter (0–1 A) — 1 no.;  MI voltmeters (0–300 V) — 4 nos.",
         "Wattmeter (UPF, 150 W / 300 V / 1 A)", "Connecting wires"]),
     Paragraph("Theory", h2),
     Paragraph("Series R-L-C circuit me sab elements se same current I behta hai. Har element ka voltage alag phase me hota hai: VR current ke in-phase, VL current se 90° aage, VC current se 90° peeche.", body),
     bl(["Inductive reactance: XL = 2πfL;  capacitive reactance: XC = 1/(2πfC)",
         "Impedance: <b>Z = √[(R + r)² + (XL − XC)²]</b>,  I = V / Z  (r = choke coil ka resistance)",
         "Power factor: <b>cos φ = (R + r) / Z = W / (V × I)</b>",
         "XL &gt; XC → lagging pf;  XC &gt; XL → leading pf",
         f"XL = XC (resonance) → Z = R + r (minimum), I maximum, pf = 1. Yahan XL = {XL:.1f} Ω, isliye C ≈ {C_RES:.1f} µF par.",
         "<b>V ≠ VR + VL + VC</b> (arithmetic sum). Supply voltage in teeno ka <b>phasor sum</b> hai."]),
     KeepTogether([Paragraph("Phasor Diagram (C = 40 µF, theory)", h2), Image(f"{O}/phasor_light.png", width=95 * mm, height=80 * mm),
                   Paragraph("I reference hai. VR aur Ir current ke saath; I·XL upar, I·XC neeche. Inka resultant V = 100 V, angle φ.", body)]),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=125 * mm, height=75.5 * mm),
                   Paragraph("Wattmeter ki current coil (CC) series me, pressure coil (PC) supply ke across. VL voltmeter coil ke across hai, isliye wo coil ka poora voltage (r + L dono) padhta hai.", body)]),
     Paragraph("Procedure", h2),
     nl(["Variac ko zero position par rakh kar circuit diagram ke hisaab se connections karo.", "Supply ON karke variac se V = 100 V set karo.",
         "Capacitor bank par C = 10 µF rakho; V, I, VR, VL, VC aur W note karo.",
         "Variac zero karke C ko 15, 20, 25, 30, 40, 50 µF karo; har baar 100 V set karke readings lo.",
         "Har reading ke liye Z = V/I aur pf = W/(VI) nikaalo; I aur pf vs C graph banao.", "Kaam khatam hone par variac zero, supply OFF, capacitor discharge karo."]),
     KeepTogether([Paragraph("Observation Table (sample readings)", h2),
     Paragraph("V ≈ 100 V, f = 50 Hz, R = 100 Ω (rheostat)", body), Spacer(1, 4),
     tbl(["C (µF)", "V (V)", "I (A)", "VR (V)", "VL (V)", "VC (V)", "W (W)", "Z = V/I (Ω)", "pf = W/VI"],
         [[f"{CS[k]}", f"{V_M[k]:.1f}", f"{I_M[k]:.3f}", f"{VR_M[k]:.1f}", f"{VL_M[k]:.1f}", f"{VC_M[k]:.1f}", f"{W_M[k]:.1f}",
           f"{Z_M[k]:.1f}", f"{PF_M[k]:.3f} {KIND[k]}"] for k in range(N)]),
     Paragraph("Note: ye sample readings hain — apni lab ki actual readings file me likhein. C = 25 µF par VL aur VC dono supply (100 V) se zyada hain.", sub)]),
     KeepTogether([Paragraph("Graph", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=76.5 * mm),
                   Paragraph(f"Current aur power factor dono C ≈ {C_RES:.1f} µF (XL = XC) par maximum hain. Isse kam C par circuit leading, zyada C par lagging hai.", body)]),
     Paragraph("Calculation (C = 40 µF reading)", h2),
     Paragraph(f"Z = V / I = {E_V:.1f} / {E_I:.3f} = <b>{E_Z:.1f} Ω</b>   (theory: {T_Z:.1f} Ω)", body),
     Paragraph(f"cos φ = W / (V × I) = {E_W:.1f} / ({E_V:.1f} × {E_I:.3f}) = <b>{E_PF:.3f} lagging</b>, φ = {E_PHI:.1f}°   (theory: {T_PF:.3f})", body),
     Paragraph(f"Total resistance R + r = W / I² = <b>{E_RT:.1f} Ω</b>;  R = VR / I = {E_R:.1f} Ω  ⇒  coil r = <b>{E_r:.1f} Ω</b>", body),
     Paragraph(f"Coil impedance = VL / I = {E_ZCOIL:.1f} Ω;  XL = √(Zcoil² − r²) = <b>{E_XL:.1f} Ω</b>  ⇒  L = XL / 2πf = <b>{E_L:.2f} H</b>", body),
     Paragraph(f"XC = VC / I = <b>{E_XC:.1f} Ω</b>  ⇒  C = 1 / (2πf XC) = <b>{E_C:.1f} µF</b>  (bank: 40 µF)", body),
     Paragraph(f"Check: VR + VL + VC = {E_SUM:.1f} V, jabki V = {E_V:.1f} V — voltages phasor me judte hain.", body),
     Paragraph("Result", h2),
     Paragraph(f"C = 40 µF par circuit ka impedance {E_Z:.1f} Ω aur power factor {E_PF:.3f} lagging mila, jo theory ({T_Z:.1f} Ω, {T_PF:.3f}) se match karta hai. C ≈ 25 µF par pf ≈ 1 aur current maximum hai (XL = XC). Coil parameters: r ≈ {E_r:.1f} Ω, L ≈ {E_L:.2f} H.", body),
     Paragraph("Precautions", h2),
     bl(["Variac hamesha zero se shuru karein; C badalne se pehle supply zero karein.", "Capacitor ki voltage rating dekhein — yahan VC 143 V tak jaata hai.",
         "Common mistake: VR + VL + VC = V maan lena — ye phasor sum hai.", "Common mistake: wattmeter ka pressure coil series me lagana.",
         "Common mistake: choke coil ka resistance r ignore karna.", "Supply OFF ke baad capacitor ko discharge karke hi chhuein."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>Series RLC circuit ka impedance?</b> — Z = √[R² + (XL − XC)²].",
         "<b>Power factor kya hai aur kaise naapte hain?</b> — cos φ = true power / apparent power = W / (VI) = R / Z.",
         "<b>Circuit lagging kab aur leading kab hota hai?</b> — XL &gt; XC par lagging, XC &gt; XL par leading.",
         "<b>XL = XC hone par kya hota hai?</b> — Series resonance: Z = R, current maximum, pf = 1; f = 1 / (2π√LC).",
         "<b>VL ya VC supply voltage se zyada kaise ho sakta hai?</b> — VL aur VC 180° opposite phase me hain aur ek-doosre ko cancel karte hain; isliye dono bade hone par bhi resultant chhota rehta hai.",
         "<b>Choke coil ka resistance kaise nikaala?</b> — R + r = W / I² se, phir R = VR / I ghata kar."])])]

SimpleDocTemplate(f"{O}/Exp07_RLC_Series_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Exp 7 - R-L-C Series AC Circuit").build(s)
print("ok")
