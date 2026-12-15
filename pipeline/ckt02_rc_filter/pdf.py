from common import (circuit, graph, TLP, THP, R, C, RM, CM, FC, FCM, TAU, VIN, V_FC, lp, hp, db, PWM_F, PR, PC, PWM_FC, PWM_G, FC_WRONG)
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
circuit(f"{O}/circuit_light.png", fg=(20, 30, 50), accent=(200, 70, 10), bg=(255, 255, 255, 255), meter_c=(31, 111, 209))
graph(f"{O}/graph_light.png", dark=False)

ss = getSampleStyleSheet()
body = ParagraphStyle("b", parent=ss["BodyText"], fontName="DV", fontSize=10.5, leading=15)
h1 = ParagraphStyle("h1", parent=body, fontName="DVB", fontSize=18, leading=23, spaceAfter=4)
h2 = ParagraphStyle("h2", parent=body, fontName="DVB", fontSize=13, leading=18, spaceBefore=10, spaceAfter=4, textColor=colors.HexColor("#C2410C"))
cell = ParagraphStyle("c", parent=body, fontSize=8.5, leading=11)
sub = ParagraphStyle("s", parent=body, textColor=colors.HexColor("#555555"))

def bl(items): return ListFlowable([Paragraph(t, body) for t in items], bulletType="bullet", leftIndent=14)
def nl(items): return ListFlowable([Paragraph(t, body) for t in items], bulletType="1", leftIndent=16)

def tbl(head, rows, cw):
    t = Table([head] + rows, colWidths=cw)
    t.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), "DV"), ("FONTNAME", (0, 0), (-1, 0), "DVB"), ("FONTNAME", (-1, 1), (-1, -1), "DVB"),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#FDE8D7")), ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                           ("ALIGN", (0, 0), (-1, -1), "CENTER"), ("FONTSIZE", (0, 0), (-1, -1), 9)]))
    return t





L1k = [r for r in TLP if r["f"] == 1000][0]; H1k = [r for r in THP if r["f"] == 1000][0]
L16 = [r for r in TLP if r["f"] == 1600][0]; H16 = [r for r in THP if r["f"] == 1600][0]
L10 = [r for r in TLP if r["f"] == 10000][0]
G10 = lp(10000)
def z(x): return x.replace("-0.0", "0.0")
s = [Paragraph("Basic Circuits 02: RC Low-pass &amp; High-pass Filter — Frequency Response, Cut-off &amp; Bode Plot", h1),
     Paragraph("EasyRGPV  •  RGPV BT-104 Basic Electrical &amp; Electronics  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("RC low-pass aur high-pass filter bana kar unka frequency response (gain aur phase) plot karna, aur cut-off frequency fc = 1/(2πRC) verify karna.", body),
     Paragraph("Apparatus", h2),
     bl(["Function generator (sine, 10 Vpp), dual-channel CRO / DSO with 2 probes",
         "R = 1 kΩ (¼ W, ±1 %), C = 0.1 µF ceramic (code 104), breadboard, connecting wires",
         "Digital multimeter (aur LCR meter, agar ho), semi-log graph paper"]),
     Paragraph("Theory", h2),
     Paragraph("Capacitor ka reactance frequency par depend karta hai: <b>Xc = 1/(2πfC)</b>. Low frequency par Xc bahut bada (capacitor open jaisa), high frequency par chhota (short jaisa). R aur C series me ek AC voltage divider banate hain.", body),
     bl(["<b>Low-pass (Vout across C):</b> Vout/Vin = Xc/√(R² + Xc²) = 1/√(1 + (f/fc)²);  phase φ = −tan⁻¹(f/fc).",
         "<b>High-pass (Vout across R):</b> Vout/Vin = R/√(R² + Xc²) = (f/fc)/√(1 + (f/fc)²);  phase φ = 90° − tan⁻¹(f/fc).",
         f"<b>Cut-off:</b> jab Xc = R → <b>fc = 1/(2πRC)</b> = 1/(2π × 1000 × 0.1×10⁻⁶) = <b>{FC:.1f} Hz</b>. Time constant τ = RC = {TAU * 1e6:.0f} µs.",
         "fc par gain = 1/√2 = 0.707 → 20 log(0.707) = <b>−3 dB</b>; power ∝ V², isliye 0.707² = 0.5 → <b>half-power point</b>. Phase: LPF −45°, HPF +45°.",
         "fc ke baad first-order filter <b>−20 dB/decade</b> (−6 dB/octave) se girta hai (LPF), ya utni hi rate se badhta hai neeche ki taraf (HPF).",
         "Har frequency par (LPF gain)² + (HPF gain)² = 1, aur dono ke phase me hamesha 90° ka farak.",
         "<b>Uses:</b> LPF — PWM ko DC banana, sensor/ADC noise hatana, audio bass; HPF — coupling capacitor (DC block), treble, AC signal ko DC level se alag karna."]),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=165 * mm, height=90 * mm),
                   Paragraph("Low-pass: function generator → R → C → GND, Vout C ke across. High-pass: R aur C ki jagah badlo, Vout R ke across. CRO CH1 input par, CH2 output par; dono probes ki ground clip circuit GND par.", body)]),
     Paragraph("Procedure", h2),
     nl([f"DMM/LCR se R aur C ki actual value naapo (sample: R = {RM / 1e3:.2f} kΩ, C = {CM * 1e6:.3f} µF → expected fc = {FCM:.0f} Hz).",
         "Low-pass circuit banao. Function generator ko sine, 10 Vpp, 100 Hz par set karo.",
         "Frequency ko 100 Hz, 200, 500, 1k, 1.6k, 2k, 5k, 10k, 20 kHz par badlo. Har step par CH1 ko dobara 10 Vpp karo.",
         "CH2 par Vout (Vpp) aur dono waves ka time shift Δt note karo; phase φ = Δt × f × 360°.",
         "R aur C swap karke high-pass ke liye same readings lo.",
         "Gain (dB) = 20 log₁₀(Vout/Vin) nikalo aur semi-log paper par gain vs frequency (Bode plot) aur phase vs frequency plot karo."]),
     KeepTogether([Paragraph("Observation Table — Vin = 10 Vpp (sample readings)", h2),
     tbl(["S.No", "f (Hz)", "LPF Vout\n(Vpp)", "LPF gain\n(dB)", "LPF\nphase", "HPF Vout\n(Vpp)", "HPF gain\n(dB)", "HPF\nphase"],
         [[k + 1, f"{l['f']:,}", f"{l['vout']:.2f}", z(f"{l['db']:.1f}"), f"{l['ph']:.0f}°", f"{h['vout']:.2f}", z(f"{h['db']:.1f}"), f"{h['ph']:.0f}°"] for k, (l, h) in enumerate(zip(TLP, THP))],
         [11 * mm, 20 * mm, 22 * mm, 22 * mm, 18 * mm, 22 * mm, 22 * mm, 18 * mm]),
     Paragraph(f"Note: ye sample readings hain — practical file me apni lab ki actual readings likhein. Readings measured R, C (fc = {FCM:.0f} Hz) se nikali gayi hain aur CRO par 0.05 V tak round ki gayi hain.", sub)]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph(f"Left: Bode plot (gain dB vs log f). LPF fc tak ~0 dB, phir −20 dB/decade; HPF uska ulta. Dono curves −3 dB par fc ≈ {FC:.0f} Hz par milte hain. Right: phase — LPF 0° → −90°, HPF +90° → 0°, fc par ±45°.", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"Cut-off: fc = 1/(2π × 1000 × 0.1×10⁻⁶) = <b>{FC:.1f} Hz</b>;  measured parts se fc = 1/(2π × {RM:.0f} × {CM * 1e6:.3f}×10⁻⁶) = {FCM:.0f} Hz", body),
     Paragraph(f"fc par Xc = 1/(2π × {FC:.1f} × 0.1×10⁻⁶) = {1 / (2 * 3.141592653589793 * FC * C):.0f} Ω = R → Vout = 10/√2 = <b>{V_FC:.2f} Vpp</b>;  reading (1.6 kHz): LPF {L16['vout']:.2f}, HPF {H16['vout']:.2f} Vpp ✓", body),
     Paragraph(f"LPF at 10 kHz: gain = 1/√(1 + (10000/{FC:.1f})²) = {G10:.4f} → Vout = {VIN * G10:.2f} Vpp, {db(G10):.1f} dB (reading {L10['vout']:.2f} Vpp)", body),
     Paragraph(f"Slope: 10 kHz → 100 kHz par LPF gain {db(lp(1e4)):.1f} dB → {db(lp(1e5)):.1f} dB, yaani {db(lp(1e5)) - db(lp(1e4)):.1f} dB/decade", body),
     Paragraph(f"Check @1 kHz: {L1k['gain']:.3f}² + {H1k['gain']:.3f}² = {L1k['gain'] ** 2 + H1k['gain'] ** 2:.3f} ≈ 1 ✓", body),
     Paragraph(f"Design use: Arduino PWM {PWM_F} Hz → R = 10 kΩ, C = 10 µF → fc = {PWM_FC:.2f} Hz → {PWM_F} Hz par gain = {PWM_G:.5f} ({db(PWM_G):.1f} dB) → ripple sirf ~{PWM_G * 100:.2f} % (first-harmonic estimate)", body),
     KeepTogether([Paragraph("Result", h2),
     Paragraph(f"Low-pass aur high-pass dono ka −3 dB point ≈ {FCM:.0f} Hz mila (theory {FC:.0f} Hz, measured parts se {FCM:.0f} Hz). fc par output ≈ 7.07 Vpp aur phase ≈ ±45° mila. fc ke baad LPF ka gain lagbhag −20 dB/decade se gira. fc = 1/(2πRC) verify hua.", body)]),
     Paragraph("Precautions", h2),
     bl([f"Common mistake: fc = 1/(RC) likhna — 2π bhoolne se {FC_WRONG:.0f} Hz aata hai, jabki sahi {FC:.0f} Hz hai.",
         "Common mistake: output galat component ke across lena — LPF me C ke across, HPF me R ke across.",
         "Dono CRO probes ki ground clip circuit ke same GND point par lagao; alag points par lagane se circuit ka hissa short ho sakta hai.",
         "Vpp aur Vrms mix mat karo; har frequency par input amplitude dobara 10 Vpp set karo.",
         "R ko function generator ke ~50 Ω output resistance se bahut bada rakho, warna fc khisak jaata hai.",
         "Frequency log steps me lo (1-2-5 pattern) taaki graph smooth bane."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>Cut-off frequency kya hai?</b> — Jis frequency par gain 0.707 (−3 dB) ho jaaye; RC filter me jab Xc = R.",
         "<b>−3 dB ko half-power point kyun kehte hain?</b> — Power ∝ V²; 0.707² = 0.5.",
         "<b>RC filter ka formula?</b> — fc = 1/(2πRC).",
         "<b>First-order filter ka roll-off?</b> — 20 dB/decade (6 dB/octave).",
         "<b>fc par phase kitna?</b> — LPF −45°, HPF +45°.",
         "<b>Low-pass ko integrator aur high-pass ko differentiator kyun kehte hain?</b> — Jab signal ki frequency fc se bahut zyada (LPF) ya bahut kam (HPF) ho, to output input ka integral / derivative jaisa dikhta hai.",
         "<b>Coupling capacitor kaun sa filter hai?</b> — High-pass: DC block karta hai, AC signal pass karta hai.",
         "<b>Bode plot me x-axis log kyun?</b> — Kai decades (10 Hz se 100 kHz) ek graph me aa jaate hain aur slope seedhi line banti hai."])])]

SimpleDocTemplate(f"{O}/Ckt02_RC_Filter_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Basic Circuits 02 - RC Low-pass and High-pass Filter").build(s)
print("ok")
