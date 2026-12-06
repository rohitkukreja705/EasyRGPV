from common import (circuit, graph, VM, VM_CRO, RLS, VMO, VDC, VAC, RIP, VDC_F, VAC_F, VPP_F, VMO_F, RIP_F, K, VDC_TH, VRMS_K, ETA, ETA_IN,
                    RIP_TH_F, VPP_TH_F, IPK_F, IPK_NF, C_F, VS_RMS)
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

s = [Paragraph("Experiment 12: Half-Wave Rectifier (without &amp; with filter)", h1),
     Paragraph("RGPV BT-104 Basic Electrical &amp; Electronics Engineering Lab  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("Half-wave rectifier banakar input aur output waveforms CRO par dekhna, aur DC output voltage, ripple factor aur rectification efficiency nikaalna — bina filter aur capacitor filter ke saath.", body),
     Paragraph("Apparatus", h2),
     bl([f"Step-down transformer 230 V / {VS_RMS:.0f} V, 50 Hz", "Diode 1N4007 (1 A, 1000 V PIV)", "Load resistors 470 Ω, 1 kΩ, 2.2 kΩ, 4.7 kΩ",
         f"Electrolytic capacitor {C_F * 1e6:.0f} µF / 35 V", "CRO (dual trace), DC voltmeter, true-RMS digital multimeter (AC mode)", "Breadboard, connecting wires"]),
     Paragraph("Theory", h2),
     Paragraph("Rectifier AC ko pulsating DC me badalta hai. Half-wave rectifier me sirf ek diode hota hai, isliye har cycle ka sirf ek half load tak pahunchta hai.", body),
     bl(["<b>Positive half cycle:</b> anode +, diode forward biased (ON) — current load se behta hai, Vo ≈ Vs − 0.7 V.",
         "<b>Negative half cycle:</b> diode reverse biased (OFF) — Vo = 0. Diode par poora Vm reverse voltage aata hai (PIV = Vm).",
         "<b>Vdc</b> = Vm / π ≈ 0.318 Vm.   <b>Vrms</b> = Vm / 2.   <b>Idc</b> = Vdc / RL.",
         "<b>Ripple factor</b> γ = Vac / Vdc = √((Vrms / Vdc)² − 1) = <b>1.21</b> (output me DC se zyada AC!).",
         "<b>Efficiency</b> η = Pdc / Pac = (Vdc / Vrms)² = 4 / π² = <b>40.6 %</b> (ideal diode, rf = 0). Ripple frequency = 50 Hz. TUF = 0.287.",
         "<b>Capacitor filter:</b> C peak tak charge hota hai aur diode OFF hone par RL se dheere discharge. Ripple p-p ≈ Idc / (f·C), γ = 1 / (2√3 · f · RL · C). Filter ke saath PIV ≈ 2Vm."]),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=160 * mm, height=81.5 * mm),
                   Paragraph("Secondary → diode ka anode; cathode (band) → load RL. CRO, DC voltmeter aur AC voltmeter RL ke across. Filter test me 470 µF RL ke parallel (+ terminal cathode wali line par).", body)]),
     Paragraph("Procedure", h2),
     nl(["Circuit bina capacitor ke jodo; transformer primary ko mains se dhyan se jodo.", "CRO par secondary (input) aur RL (output) waveform dekho; peak Vm note karo.",
         "DC voltmeter se Vdc aur DMM (AC mode) se Vac (ripple RMS) padho.", "RL = 470 Ω, 1 kΩ, 2.2 kΩ, 4.7 kΩ ke liye repeat karo.",
         "Supply OFF karke 470 µF capacitor RL ke parallel lagao (polarity dekh kar); Vdc, Vac aur CRO par ripple p-p note karo.", "γ aur η calculate karo; supply OFF."]),
     KeepTogether([Paragraph("Observation Table (sample readings)", h2),
     Paragraph(f"<b>Without filter</b> (secondary peak on CRO = {VM_CRO} V)", body), Spacer(1, 4),
     tbl(["S.No", "RL (Ω)", "Vm out (V)", "Vdc (V)", "Vac (V)", "γ = Vac/Vdc"],
         [[k + 1, RLS[k], f"{VMO[k]:.1f}", f"{VDC[k]:.2f}", f"{VAC[k]:.2f}", f"{RIP[k]:.2f}"] for k in range(len(RLS))],
         [14 * mm, 20 * mm, 24 * mm, 22 * mm, 22 * mm, 26 * mm]),
     Spacer(1, 6), Paragraph(f"<b>With filter</b> (C = {C_F * 1e6:.0f} µF)", body), Spacer(1, 4),
     tbl(["S.No", "RL (Ω)", "Vm out (V)", "Vdc (V)", "Vac (V)", "Ripple p-p (V)", "γ = Vac/Vdc"],
         [[k + 1, RLS[k], f"{VMO_F[k]:.1f}", f"{VDC_F[k]:.2f}", f"{VAC_F[k]:.3f}", f"{VPP_F[k]:.2f}", f"{RIP_F[k]:.4f}"] for k in range(len(RLS))],
         [14 * mm, 18 * mm, 22 * mm, 20 * mm, 20 * mm, 26 * mm, 26 * mm]),
     Paragraph("Note: ye sample readings hain — apni lab ki actual readings file me likhein.", sub)]),
     KeepTogether([Paragraph("Waveforms", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=79.3 * mm),
                   Paragraph("Bina filter: output me sirf positive half cycles, beech me zero. Filter ke saath: output lagbhag constant DC, chhota sawtooth ripple (C ka charge–discharge).", body)]),
     Paragraph("Calculation (RL = 1 kΩ)", h2),
     Paragraph(f"Vdc (theory) = Vm / π = {VMO[K]} / π = <b>{VDC_TH} V</b>;  measured Vdc = <b>{VDC[K]} V</b> (thoda kam — diode ~0.6 V tak conduct nahi karta, conduction half cycle se thoda chhota).", body),
     Paragraph(f"Ripple factor γ = Vac / Vdc = {VAC[K]} / {VDC[K]} = <b>{RIP[K]}</b> (theory 1.21)", body),
     Paragraph(f"Vrms = √(Vdc² + Vac²) = √({VDC[K]}² + {VAC[K]}²) = {VRMS_K} V;  η = (Vdc / Vrms)² × 100 = <b>{ETA} %</b> (ideal max 40.6 %; diode loss jodne par ~{ETA_IN} %)", body),
     Paragraph(f"With filter: γ (theory) = 1 / (2√3 × 50 × 1000 × {C_F * 1e6:.0f}×10⁻⁶) = <b>{RIP_TH_F}</b>;  measured = <b>{RIP_F[K]}</b>", body),
     Paragraph(f"Ripple p-p ≈ Idc / (f·C) = ({VDC_F[K]} / 1000) / (50 × {C_F * 1e6:.0f}×10⁻⁶) = <b>{VPP_TH_F} V</b>;  CRO par {VPP_F[K]} V", body),
     Paragraph(f"Diode peak current: bina filter ~{IPK_NF:.0f} mA, filter ke saath ~{IPK_F:.0f} mA (C chhote time me charge hota hai).", body),
     Paragraph("Result", h2),
     Paragraph(f"Half-wave rectifier ke waveforms dekhe gaye. RL = 1 kΩ par Vdc = {VDC[K]} V, ripple factor = {RIP[K]}, efficiency ≈ {ETA} %. {C_F * 1e6:.0f} µF filter lagane par Vdc = {VDC_F[K]} V aur γ = {RIP_F[K]} — ripple ~100 guna kam. Load badhane (RL bada) par filtered ripple aur kam hota hai.", body),
     Paragraph("Precautions", h2),
     bl(["Transformer primary par 230 V — connections hamesha supply OFF karke badlein.", "Electrolytic capacitor ki polarity sahi aur voltage rating peak voltage se zyada ho.",
         "Common mistake: CRO ke dono probes ki ground alag-alag points par — ground ek hi common point par lagayein, warna short circuit.",
         "Common mistake: DMM ke AC mode ki reading ko poora Vrms maan lena — ye sirf ripple (AC component) padhta hai.",
         "Common mistake: diode ulta — output negative half cycles, Vdc minus me.", "Vdc aur Vac ek hi load par ek saath padhein."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>Rectifier kya hai?</b> — AC ko pulsating (unidirectional) DC me badalne wala circuit.",
         "<b>HWR ka PIV kitna hai?</b> — Vm (bina filter). Capacitor filter ke saath lagbhag 2Vm.",
         "<b>HWR ki ripple frequency?</b> — Input ke barabar, 50 Hz. Full-wave me 100 Hz.",
         "<b>HWR ki efficiency 40.6 % hi kyun?</b> — Aadha cycle use nahi hota aur output me AC component bahut hai.",
         "<b>TUF kya hai?</b> — Transformer utilisation factor = Pdc / transformer VA rating; HWR me 0.287 (secondary me DC current se core saturation).",
         "<b>Filter capacitor bada karein to?</b> — Ripple kam, Vdc Vm ke kareeb, par diode ka peak (surge) current badhta hai."])])]

SimpleDocTemplate(f"{O}/Exp12_Half_Wave_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Exp 12 - Half-Wave Rectifier").build(s)
print("ok")
