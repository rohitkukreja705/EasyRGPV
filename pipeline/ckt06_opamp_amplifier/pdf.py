from common import *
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





def vpp(x): return f"{x:.2f}"
s = [Paragraph("Basic Circuits 06: Op-Amp Inverting &amp; Non-inverting Amplifier (741, gain −4.7 / 5.7)", h1),
     Paragraph("EasyRGPV  •  Basic Electronic Circuits  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("IC 741 op-amp se inverting aur non-inverting amplifier banana; 1 kHz sine input par output voltage (peak-to-peak) aur phase CRO se naapna; measured gain ko Av = −Rf/Rin aur Av = 1 + Rf/R1 se compare karna; clipping level dekhna.", body),
     Paragraph("Apparatus", h2),
     bl(["uA741 op-amp IC, ±12 V dual regulated DC supply, breadboard, connecting wires",
         "Resistors: Rin = R1 = 10 kΩ, Rf = 47 kΩ (¼ W, 5 % carbon film)",
         "Function generator (sine, 1 kHz, 0.5–5 Vpp)",
         "Dual-channel CRO, digital multimeter"]),
     Paragraph("Theory", h2),
     Paragraph("Op-amp ek high-gain differential amplifier hai: Vout = A (V+ − V−), jahan open-loop gain A ≈ 2,00,000. Itne gain par bina feedback ke 1 mV ka input bhi output ko saturation (≈ ±10.5 V, ±12 V supply par) tak le jaata hai. Negative feedback (output se Rf ke through pin 2 par) lagane se closed-loop gain sirf resistors par depend karta hai. Feedback ke saath do golden rules: (1) V+ ≈ V− (virtual short), (2) op-amp ke inputs me current ≈ 0.", body),
     bl(["<b>Inverting amplifier:</b> Vin → Rin → pin 2 (−); pin 3 (+) GND. V− ≈ 0 V (virtual ground). Rin ka current I = Vin/Rin poora Rf se jaata hai: Vout = −I·Rf → <b>Av = −Rf/Rin</b>. Output 180° phase shifted. Input impedance = Rin.",
         "<b>Non-inverting amplifier:</b> Vin → pin 3 (+); R1 pin 2 se GND, Rf pin 6 se pin 2. V− = Vout·R1/(R1 + Rf) = Vin → <b>Av = 1 + Rf/R1</b>. Output in-phase. Input impedance bahut high (MΩ+). Gain ≥ 1 hamesha (Rf = 0 → voltage follower).",
         "<b>Clipping:</b> output ±VCC se bahar nahi ja sakta; 741 par ≈ ±10.5 V (21 Vpp). Isse zyada chahiye to sine ka top flat ho jaata hai.",
         f"<b>Bandwidth:</b> f = GBW / (1 + Rf/Rin). Dono circuits ka noise gain 5.7 hai → 1 MHz/5.7 ≈ {BW / 1e3:.0f} kHz.",
         f"<b>Slew rate:</b> 741 = 0.5 V/µs → bade output par max frequency f = SR/(2π Vpeak); 10 V peak par ≈ {FPBW_10 / 1e3:.1f} kHz."]),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=165 * mm, height=93 * mm),
                   Paragraph("A (inverting): Vin → Rin 10 kΩ → pin 2; Rf 47 kΩ pin 6 → pin 2; pin 3 → GND. B (non-inverting): Vin → pin 3; R1 10 kΩ pin 2 → GND; Rf 47 kΩ pin 6 → pin 2. Dono me pin 7 → +12 V, pin 4 → −12 V, supply ka 0 V = common GND. CRO CH1 input, CH2 output (pin 6).", body)]),
     Paragraph("Procedure", h2),
     nl([f"DMM se resistors naapo (sample: Rin {RIN_M / 1e3:.2f} kΩ, R1 {R1_M / 1e3:.2f} kΩ, Rf {RF_M / 1e3:.1f} kΩ).",
         "Supply OFF rakh kar circuit A banao. IC ka notch, pin 7 (+12 V), pin 4 (−12 V) aur common GND check karo.",
         "Function generator ko 1 kHz sine, 1 Vpp par set karo. CRO CH1 input par, CH2 output par (DC coupling).",
         "Output ka peak-to-peak voltage aur phase (input ke saath ya ulta) note karo.",
         "Vin ko 0.5, 1, 2, 3, 4, 5 Vpp karke har baar Vout note karo; jahan sine ka top flat ho, use clipped likho.",
         "Yahi steps circuit B (non-inverting) ke liye repeat karo.",
         "Gain = Vout/Vin calculate karke theory se compare karo."]),
     KeepTogether([Paragraph("Observation Table — f = 1 kHz (sample readings)", h2),
     tbl(["S.No", "Vin (Vpp)", "Vout inv (Vpp)", "|Av| inv", "Vout non-inv (Vpp)", "Av non-inv"],
         [[k + 1, f"{q['vin']:.1f}", vpp(q["vi"]) + (" *" if q["ci"] else ""), f"{q['gi']:.2f}", vpp(q["vn"]) + (" *" if q["cn"] else ""), f"{q['gn']:.2f}"] for k, q in enumerate(TAB)],
         [12 * mm, 22 * mm, 30 * mm, 22 * mm, 36 * mm, 24 * mm]),
     Paragraph("* = clipped (output 21 Vpp par flat). Phase: inverting output 180° ulta, non-inverting output in-phase. Note: ye sample readings hain — practical file me apni lab ki actual readings likhein.", sub)]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph("Left: 1 Vpp input par CRO waveforms — non-inverting output (5.70 Vpp) input ke saath, inverting output (4.69 Vpp) ulta. Right: Vout vs Vin — seedhi line (slope = gain), 21 Vpp par flat (clipping); non-inverting pehle clip hota hai kyunki uska gain zyada hai.", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"Theory (nominal): Av(inv) = −47k/10k = <b>−4.7</b>;  Av(non-inv) = 1 + 47k/10k = <b>5.7</b>", body),
     Paragraph(f"DMM values se: Av(inv) = −46.7/9.96 = <b>{-GI_M:.2f}</b>;  Av(non-inv) = 1 + 46.7/9.93 = <b>{GN_M:.2f}</b>  (741 ka loop gain 1 kHz par ~175 hai, isliye extra error 0.01 % se kam)", body),
     Paragraph(f"Virtual ground check (inverting): Vin peak = 0.5 V → I = 0.5 V/10 kΩ = {I_IN_PK * 1e6:.0f} µA → Vout = −50 µA × 47 kΩ = {VOUT_PK_IDEAL:.2f} V peak (4.7 Vpp nominal).", body),
     Paragraph(f"Clipping start: Vin(max) = 21 Vpp / {GI_M:.2f} = {VIN_CLIP_I:.2f} Vpp (inverting);  21 / {GN_M:.2f} = {VIN_CLIP_N:.2f} Vpp (non-inverting).", body),
     Paragraph(f"Bandwidth = 1 MHz / 5.7 = {BW / 1e3:.0f} kHz (dono).  Source resistance 10 kΩ ho to inverting gain = −47/(10 + 10) = {G_RS10K:.2f}.", body),
     KeepTogether([Paragraph("Result", h2),
     Paragraph(f"Inverting amplifier ka measured gain {-GI_M:.2f} (theory −4.7) aur output 180° phase shifted mila. Non-inverting amplifier ka gain {GN_M:.2f} (theory 5.7), output in-phase. Dono me output 21 Vpp (±10.5 V) par clip hua. Gain sirf resistors ke ratio par depend karta hai.", body)]),
     Paragraph("Precautions &amp; Common Mistakes", h2),
     bl(["<b>−12 V nahi lagaya:</b> 741 output negative nahi ja paata — sine ka neeche wala aadha kat jaata hai.",
         "<b>Non-inverting gain galat formula:</b> Rf/R1 = 4.7 nahi, 1 + Rf/R1 = 5.7.",
         "<b>Input bahut bada:</b> output 21 Vpp cross kare to clipping — gain kam dikhega. Readings linear region me lo.",
         f"<b>Source resistance ignore:</b> inverting me source ka resistance Rin me jud jaata hai (10k source → gain {G_RS10K:.2f}). Non-inverting par asar nahi.",
         f"<b>Slew rate:</b> bada output high frequency par triangle jaisa ho jaata hai; 10 V peak par ~{FPBW_10 / 1e3:.0f} kHz tak hi theek.",
         "Supply ON karne se pehle IC orientation aur supply polarity check karo; CRO dono channel same ground se.",
         "Rf bahut bada (MΩ) mat lo — bias current se output me DC offset aata hai."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>Virtual ground kya hai?</b> — Inverting amplifier me pin 2 ka voltage ≈ 0 V rehta hai (kyunki V+ = 0 aur V+ ≈ V−), par woh ground se physically connected nahi hota.",
         "<b>Inverting amplifier ka gain?</b> — Av = −Rf/Rin; minus sign = 180° phase shift.",
         "<b>Non-inverting amplifier ka gain?</b> — Av = 1 + Rf/R1, hamesha ≥ 1.",
         "<b>Voltage follower kya hai?</b> — Non-inverting with Rf = 0 (aur R1 open): gain 1, high input impedance — buffer ke roop me.",
         "<b>Gain 0.5 kaise milega?</b> — Inverting me Rf = 5 kΩ, Rin = 10 kΩ. Non-inverting me possible nahi.",
         "<b>Input impedance kis circuit ki zyada?</b> — Non-inverting (MΩ); inverting ki sirf Rin.",
         f"<b>Bandwidth kaise nikalte hain?</b> — GBW/(1 + Rf/Rin) = 1 MHz/5.7 ≈ {BW / 1e3:.0f} kHz.",
         "<b>Slew rate kya hai?</b> — Output voltage change ki maximum speed; 741 me 0.5 V/µs.",
         "<b>Ideal op-amp ki properties?</b> — A = ∞, Rin = ∞, Rout = 0, bandwidth = ∞, offset = 0."])])]

SimpleDocTemplate(f"{O}/Ckt06_OpAmp_Amplifier_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Basic Circuits 06 - Op-Amp Inverting and Non-inverting Amplifier").build(s)
print("ok")
