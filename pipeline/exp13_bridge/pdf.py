from common import (circuit, graph, VM, VM_CRO, RLS, VMO, VDC, VAC, RIP, VDC_F, VAC_F, VPP_F, VMO_F, RIP_F, K, VDC_TH, VRMS_K, ETA, ETA_IN,
                    RIP_TH_F, VPP_TH_F, IPK_F, IPK_NF, C_F, VS_RMS, HW_VDC, DROP2)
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

s = [Paragraph("Experiment 13: Full-Wave Bridge Rectifier (without &amp; with filter)", h1),
     Paragraph("RGPV BT-104 Basic Electrical &amp; Electronics Engineering Lab  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("Full-wave bridge rectifier banakar input aur output waveforms CRO par dekhna, aur DC output voltage, ripple factor aur rectification efficiency nikaalna — bina filter aur capacitor filter ke saath.", body),
     Paragraph("Apparatus", h2),
     bl([f"Step-down transformer 230 V / {VS_RMS:.0f} V, 50 Hz (centre-tap zaruri nahi)", "4 × diode 1N4007 (1 A, 1000 V PIV) ya bridge IC (W10M / DB107)", "Load resistors 470 Ω, 1 kΩ, 2.2 kΩ, 4.7 kΩ",
         f"Electrolytic capacitor {C_F * 1e6:.0f} µF / 35 V", "CRO (dual trace), DC voltmeter, true-RMS digital multimeter (AC mode)", "Breadboard, connecting wires"]),
     Paragraph("Theory", h2),
     Paragraph("Bridge rectifier me chaar diode diamond shape me lagte hain. Dono half cycles me load current ek hi direction me behta hai, isliye output me har input cycle ke do positive pulses milte hain (full-wave).", body),
     bl(["<b>Positive half cycle:</b> D1 aur D4 forward biased (ON), D2–D3 OFF. Current: secondary top → D1 → (+) → RL → (−) → D4 → secondary bottom.",
         "<b>Negative half cycle:</b> D2 aur D3 ON. Current: secondary bottom → D2 → (+) → RL → (−) → D3 → secondary top. RL me direction same.",
         "Har half me <b>do diode series</b> me conduct karte hain, isliye output peak ≈ Vm − 2×0.7 V.",
         "<b>Vdc</b> = 2Vm / π ≈ 0.637 Vm.   <b>Vrms</b> = Vm / √2.   <b>Idc</b> = Vdc / RL.",
         "<b>Ripple factor</b> γ = √((Vrms / Vdc)² − 1) = <b>0.482</b>. Ripple frequency = 2f = <b>100 Hz</b>.",
         "<b>Efficiency</b> η = (Vdc / Vrms)² = 8 / π² = <b>81.2 %</b> (ideal). <b>PIV</b> har diode = Vm (centre-tap FWR me 2Vm). TUF = 0.812.",
         "<b>Capacitor filter:</b> C har 10 ms me recharge hota hai. Ripple p-p ≈ Idc / (2f·C), γ = 1 / (4√3 · f · RL · C)."]),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=160 * mm, height=81.5 * mm),
                   Paragraph("Secondary ke dono sire bridge ke AC points (top &amp; bottom) par. Do cathodes ka junction = (+) output, do anodes ka junction = (−) output. CRO, DC voltmeter aur AC voltmeter RL ke across. Filter test me 470 µF RL ke parallel (+ terminal (+) line par).", body)]),
     Paragraph("Procedure", h2),
     nl(["Bridge circuit bina capacitor ke jodo; har diode ki direction check karke hi primary ko mains se jodo.", "CRO par output waveform dekho (har 10 ms par ek pulse); output peak note karo.",
         "DC voltmeter se Vdc aur DMM (AC mode) se Vac (ripple RMS) padho.", "RL = 470 Ω, 1 kΩ, 2.2 kΩ, 4.7 kΩ ke liye repeat karo.",
         "Supply OFF karke 470 µF capacitor RL ke parallel lagao (polarity dekh kar); Vdc, Vac aur CRO par ripple p-p note karo.", "γ aur η calculate karo; supply OFF."]),
     KeepTogether([Paragraph("Observation Table (sample readings)", h2),
     Paragraph(f"<b>Without filter</b> (secondary peak on CRO = {VM_CRO} V)", body), Spacer(1, 4),
     tbl(["S.No", "RL (Ω)", "Vm out (V)", "Vdc (V)", "Vac (V)", "γ = Vac/Vdc"],
         [[k + 1, RLS[k], f"{VMO[k]:.1f}", f"{VDC[k]:.2f}", f"{VAC[k]:.2f}", f"{RIP[k]:.3f}"] for k in range(len(RLS))],
         [14 * mm, 20 * mm, 24 * mm, 22 * mm, 22 * mm, 26 * mm]),
     Spacer(1, 6), Paragraph(f"<b>With filter</b> (C = {C_F * 1e6:.0f} µF)", body), Spacer(1, 4),
     tbl(["S.No", "RL (Ω)", "Vm out (V)", "Vdc (V)", "Vac (V)", "Ripple p-p (V)", "γ = Vac/Vdc"],
         [[k + 1, RLS[k], f"{VMO_F[k]:.1f}", f"{VDC_F[k]:.2f}", f"{VAC_F[k]:.3f}", f"{VPP_F[k]:.2f}", f"{RIP_F[k]:.4f}"] for k in range(len(RLS))],
         [14 * mm, 18 * mm, 22 * mm, 20 * mm, 20 * mm, 26 * mm, 26 * mm]),
     Paragraph("Note: ye sample readings hain — apni lab ki actual readings file me likhein.", sub)]),
     KeepTogether([Paragraph("Waveforms", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=79.3 * mm),
                   Paragraph("Bina filter: dono half cycles positive, har input cycle me 2 pulses (100 Hz). Filter ke saath: output lagbhag constant DC, chhota 100 Hz ripple.", body)]),
     Paragraph("Calculation (RL = 1 kΩ)", h2),
     Paragraph(f"Vdc (theory) = 2Vm / π = 2 × {VMO[K]} / π = <b>{VDC_TH} V</b>;  measured Vdc = <b>{VDC[K]} V</b> (thoda kam — do diode milkar ~1.2 V tak conduct nahi karte, har pulse ke shuru-ant me gap).", body),
     Paragraph(f"Ripple factor γ = Vac / Vdc = {VAC[K]} / {VDC[K]} = <b>{RIP[K]}</b> (ideal 0.482)", body),
     Paragraph(f"Vrms = √(Vdc² + Vac²) = √({VDC[K]}² + {VAC[K]}²) = {VRMS_K} V;  η = (Vdc / Vrms)² × 100 = <b>{ETA} %</b> (ideal max 81.2 %; diode loss jodne par ~{ETA_IN} %)", body),
     Paragraph(f"With filter: γ (theory) = 1 / (4√3 × 50 × 1000 × {C_F * 1e6:.0f}×10⁻⁶) = <b>{RIP_TH_F}</b>;  measured = <b>{RIP_F[K]}</b>", body),
     Paragraph(f"Ripple p-p ≈ Idc / (2f·C) = ({VDC_F[K]} / 1000) / (2 × 50 × {C_F * 1e6:.0f}×10⁻⁶) = <b>{VPP_TH_F} V</b>;  CRO par {VPP_F[K]} V (formula maanta hai C poore 10 ms discharge hota hai, isliye thoda zyada).", body),
     Paragraph(f"Half-wave (Exp 12, same transformer, 1 kΩ) Vdc = {HW_VDC} V vs bridge Vdc = {VDC[K]} V — lagbhag dugna (ek extra diode drop ki wajah se exact 2× nahi).", body),
     Paragraph("Result", h2),
     Paragraph(f"Bridge rectifier ke waveforms dekhe gaye. RL = 1 kΩ par Vdc = {VDC[K]} V, ripple factor = {RIP[K]}, efficiency ≈ {ETA} %. {C_F * 1e6:.0f} µF filter ke saath Vdc = {VDC_F[K]} V aur γ = {RIP_F[K]}. Ripple frequency 100 Hz hone se same C par half-wave se lagbhag aadha ripple.", body),
     Paragraph("Precautions", h2),
     bl(["Transformer primary par 230 V — connections hamesha supply OFF karke badlein.", "Electrolytic capacitor ki polarity sahi aur voltage rating peak voltage se zyada ho.",
         "Common mistake: CRO ke dono channels ki ground ek saath secondary aur output (−) par lagana — CRO me dono ground common hain, aur bridge me ye do alag potential ke points hain, isliye ek diode short ho jaata hai. Input aur output alag-alag dekhein ya isolation/differential probe use karein.",
         "Common mistake: ek diode ulta lagana — us half cycle me secondary short ho jaata hai (diode/fuse jal sakta hai).",
         "Common mistake: (+) aur (−) output ulte pakadna — Vdc negative aur electrolytic capacitor reverse.", "Vdc aur Vac ek hi load par ek saath padhein."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>Bridge me ek samay par kitne diode conduct karte hain?</b> — Do (positive half me D1, D4; negative half me D2, D3).",
         "<b>Har diode ka PIV?</b> — Vm. Centre-tap full-wave rectifier me 2Vm.",
         "<b>Ripple frequency kitni hoti hai?</b> — 2f = 100 Hz.",
         "<b>Centre-tap rectifier se bridge kyun behtar?</b> — Centre-tap transformer nahi chahiye, PIV aadha, TUF 0.812 (centre-tap me 0.693).",
         "<b>Bridge ka disadvantage?</b> — Har half me do diode drop (~1.4 V); low-voltage supply me ye loss bada hota hai.",
         "<b>Full-wave me ripple factor 0.482, half-wave me 1.21 — kyun?</b> — Full-wave output me beech ke gaps nahi hote, isliye AC component kam aur DC zyada."])])]

SimpleDocTemplate(f"{O}/Exp13_Bridge_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Exp 13 - Full-Wave Bridge Rectifier").build(s)
print("ok")
