from common import (circuit, graph, VCC, A_OL, RIN, IBIAS, SLEW, GBW, VOS, VSAT_P, VSAT_N, PINS, VREF, CMP, SWING, VD_FULL, T_SLEW,
                    RF, R1, BETA, G_IDEAL, G_REAL, BW, AMP, VIN_MAX, G_MEAS, VD_AT, I_RF)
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


SPEC = [["Open-loop gain A", f"~{A_OL:,} (200 V/mV typical)"], ["Input resistance", f"~{RIN / 1e6:.0f} MΩ"], ["Input bias current", f"~{IBIAS * 1e9:.0f} nA"],
        ["Input offset voltage", f"~{VOS * 1e3:.0f} mV"], ["Slew rate", f"{SLEW} V/µs"], ["Unity-gain bandwidth", f"~{GBW / 1e6:.0f} MHz"],
        ["Output swing (±12 V, light load)", f"~{VSAT_P:+.1f} V / {VSAT_N:.1f} V (sample)"]]
IDEAL = [["Gain A", "∞", f"~{A_OL:,}"], ["Input resistance", "∞", f"~{RIN / 1e6:.0f} MΩ"], ["Output resistance", "0", "~75 Ω"],
         ["Bandwidth", "∞", "~1 MHz (gain × BW constant)"], ["Offset", "0", "~1 mV"], ["Output swing", "= supply", "supply se 1–2 V kam"]]
s = [Paragraph("Electronic Components 08: Op-amp 741 — Pins, Golden Rules & First Amplifier", h1),
     Paragraph("EasyRGPV  •  RGPV BT-104 Basic Electrical &amp; Electronics ke liye useful  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("UA741 op-amp ke pins pehchanna; bina feedback (open-loop comparator) aur negative feedback (non-inverting amplifier, gain 11) me output voltage naapna; aur golden rules (V+ = V−, input current ≈ 0) verify karna.", body),
     Paragraph("Apparatus", h2),
     bl(["IC UA741 (DIP-8), breadboard", "Dual DC supply ±12 V (common ground)", "Resistors Rf = 10 kΩ, R1 = 1 kΩ; 10 kΩ potentiometers (Vin, Vref)", "Digital multimeter (DC V), wires"]),
     Paragraph("Theory", h2),
     Paragraph("Op-amp (operational amplifier) ek high-gain <b>differential amplifier</b> hai: <b>Vout = A (V+ − V−)</b>. 741 me A lagbhag 2,00,000 hai. Output supply rails ke bahar nahi ja sakta; ±12 V supply par 741 ka output lagbhag ±10.5 se ±11 V par ruk jaata hai — ise <b>saturation</b> kehte hain.", body),
     bl([f"<b>Open loop (comparator):</b> full output swing ({SWING:.1f} V) ke liye sirf {SWING:.1f} / {A_OL:,} = {VD_FULL * 1e6:.0f} µV input difference chahiye. Isliye bina feedback op-amp linear amplifier nahi, comparator hai: V+ &gt; V− → +Vsat, V+ &lt; V− → −Vsat.",
         "<b>Negative feedback:</b> output ka hissa β = R1/(R1 + Rf) (−) pin par wapas aata hai. Closed-loop gain = A / (1 + Aβ) ≈ 1/β = <b>1 + Rf/R1</b>. Ab gain resistors tay karte hain, chip ka A nahi.",
         "<b>Golden rule 1 (virtual short):</b> negative feedback ke saath, saturation se pehle, V+ ≈ V−. <b>Golden rule 2:</b> op-amp ke input pins me current ≈ 0 (741: ~80 nA bias).",
         "<b>Voltage follower:</b> Rf = 0 (output seedha (−) pin par), R1 hata do → gain 1. High input resistance, low output resistance — buffer.",
         f"<b>Gain-bandwidth:</b> gain × bandwidth ≈ 1 MHz. Gain 11 par bandwidth ≈ {BW / 1e3:.0f} kHz. <b>Slew rate</b> {SLEW} V/µs: output {SWING:.1f} V badalne me ~{T_SLEW:.0f} µs."]),
     KeepTogether([Paragraph("741 Pin Diagram (DIP-8, top view, notch upar)", h2),
                   tbl(["Pin", "Function"], [[str(a), b] for a, b in PINS], [20 * mm, 80 * mm])]),
     KeepTogether([Paragraph("741 typical data", h2), tbl(["Parameter", "Value"], [[Paragraph(c, cell) for c in r] for r in SPEC], [70 * mm, 90 * mm])]),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=160 * mm, height=87.3 * mm),
                   Paragraph("A (comparator): Vin → pin 3 (+), Vref 2.0 V → pin 2 (−), koi feedback nahi. B (non-inverting): Vin → pin 3 (+); Rf = 10 kΩ output (pin 6) se pin 2 (−); R1 = 1 kΩ pin 2 se GND. Dono me pin 7 = +12 V, pin 4 = −12 V, ground common; DMM output aur GND ke beech.", body)]),
     Paragraph("Procedure", h2),
     nl(["Supply OFF karke IC breadboard ke beech lagao (notch upar). Pin 7 ko +12 V, pin 4 ko −12 V, supply ka common GND circuit ke GND se jodo.",
         "Part A: pin 2 par Vref = 2.0 V (pot se) set karo. Pin 3 par Vin 0 se 4 V tak badhao, har step par Vout note karo. 2.0 V ke paas chhote steps lo.",
         "Part B: Rf aur R1 jodo. Vin 0 se 1.1 V tak badhao; har step par Vout aur pin 2 (V−) ka voltage naapo.",
         "Vout/Vin aur V− ki Vin se tulna karo. Saturation point note karo.",
         "Supply OFF karke hi circuit badlo."]),
     KeepTogether([Paragraph(f"Observation Table 1 — Comparator, Vref = {VREF:.1f} V (sample readings)", h2),
     tbl(["S.No", "Vin (V)", "Vout (V)", "State"], [[k + 1, f"{r['vin']:.2f}", f"{r['vout']:+.1f}", "+Vsat" if r["vout"] > 0 else "−Vsat"] for k, r in enumerate(CMP)],
         [14 * mm, 28 * mm, 28 * mm, 28 * mm])]),
     KeepTogether([Paragraph("Observation Table 2 — Non-inverting amplifier, Rf = 10 kΩ, R1 = 1 kΩ (sample readings)", h2),
     tbl(["S.No", "Vin (V)", "Vout (V)", "V− (V)", "Gain Vout/Vin"],
         [[k + 1, f"{r['vin']:.1f}", f"{r['vout']:.2f}", f"{r['vneg']:.3f}", "—" if r["gain"] is None else f"{r['gain']:.2f}" + (" (saturated)" if r["sat"] else "")] for k, r in enumerate(AMP)],
         [14 * mm, 24 * mm, 24 * mm, 24 * mm, 40 * mm]),
     Paragraph("Note: ye sample readings hain — apni lab ki actual readings file me likhein. Chhote Vin par Vout/Vin thoda 11 se zyada dikhta hai kyunki ~1 mV input offset bhi 11 guna hota hai; isliye gain slope se nikalo.", sub)]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph(f"Left: comparator — Vref = 2.0 V par output {VSAT_N:.1f} V se {VSAT_P:+.1f} V par chhalang. Right: non-inverting amplifier — slope 11 ki seedhi line, ~{VIN_MAX:.2f} V ke baad output {VSAT_P:.1f} V par flat (saturation).", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"Ideal gain = 1 + Rf/R1 = 1 + 10 kΩ / 1 kΩ = <b>{G_IDEAL:.0f}</b>", body),
     Paragraph(f"Finite A ke saath: β = R1/(R1 + Rf) = 1/11;  A/(1 + Aβ) = {A_OL:,} / (1 + {A_OL:,}/11) = <b>{G_REAL:.4f}</b> (ideal se 0.006 % kam)", body),
     Paragraph(f"Measured gain (slope) = ({AMP[5]['vout']:.2f} − {AMP[2]['vout']:.2f}) / (0.8 − 0.2) = <b>{G_MEAS:.2f}</b>", body),
     Paragraph(f"Virtual short check (Vin = 0.8 V): V+ − V− = Vout / A = {AMP[5]['vout']:.2f} / {A_OL:,} = <b>{VD_AT * 1e6:.0f} µV</b> ≈ 0 ✓ (DMM par V− = {AMP[5]['vneg']:.3f} V)", body),
     Paragraph(f"Feedback current = Vout / (Rf + R1) = {AMP[5]['vout']:.2f} / 11 kΩ = {I_RF * 1e3:.2f} mA, jabki op-amp input bias current sirf ~{IBIAS * 1e9:.0f} nA ✓", body),
     Paragraph(f"Max linear input = +Vsat / 11 = {VSAT_P:.1f} / 11 ≈ <b>{VIN_MAX:.2f} V</b>;  bandwidth = 1 MHz / 11 ≈ {BW / 1e3:.0f} kHz", body),
     Paragraph(f"Comparator: {SWING:.1f} V swing / {A_OL:,} = {VD_FULL * 1e6:.0f} µV; slew time = {SWING:.1f} / {SLEW} = {T_SLEW:.1f} µs", body),
     KeepTogether([Paragraph("Result", h2),
     Paragraph(f"Comparator ka output Vin = 1.99 V tak {VSAT_N:.1f} V aur 2.01 V se {VSAT_P:+.1f} V raha (Vref = 2.0 V). Non-inverting amplifier ka measured gain {G_MEAS:.2f} mila (theory 11), output ~{VIN_MAX:.2f} V input tak linear aur phir {VSAT_P:.1f} V par saturate. Linear region me V− ≈ Vin (virtual short) verify hua; saturation me golden rule lagu nahi hota.", body)]),
     Paragraph("Precautions", h2),
     bl(["Common mistake: sirf +12 V dena aur pin 4 ko GND karna — 741 negative output nahi de payega, aur input range bhi kam ho jaati hai.",
         "Common mistake: Rf ko (+) pin par jodna — ye positive feedback hai, output ek rail par chipak jaata hai.",
         "Common mistake: output ko poore supply (12 V) tak expect karna — 741 rail-to-rail nahi hai.",
         "IC ki direction (notch / dot) check karo; ulta lagane par pin 4 aur 7 ulte ho jaate hain aur IC garam ho jaata hai.",
         "Dono supplies ka common ground zaroor jodo; supply ON rehte wiring mat badlo."]),
     KeepTogether([Paragraph("Ideal vs practical op-amp (741)", h2),
                   tbl(["Parameter", "Ideal", "741 (typical)"], [[Paragraph(c, cell) for c in r] for r in IDEAL], [50 * mm, 40 * mm, 70 * mm])]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>Ideal op-amp ki properties?</b> — Gain ∞, input resistance ∞, output resistance 0, bandwidth ∞, offset 0.",
         "<b>Virtual short kya hai?</b> — Negative feedback ke saath V+ ≈ V−, lekin dono pins ke beech koi current nahi behta (isliye 'virtual').",
         "<b>Non-inverting amplifier ka gain?</b> — 1 + Rf/R1. Rf = 0 aur R1 = ∞ par voltage follower (gain 1).",
         "<b>Op-amp open loop me amplifier kyun nahi?</b> — Gain itna zyada hai ki µV level ka input bhi output ko saturate kar deta hai; offset aur noise bhi amplify hote hain.",
         f"<b>Slew rate kya hai?</b> — Output voltage ke badalne ki maximum rate; 741 me {SLEW} V/µs.",
         "<b>741 me pin 1 aur 5 kis kaam ke?</b> — Offset null: 10 kΩ pot lagakar output offset zero karte hain.",
         "<b>Comparator aur amplifier me farak?</b> — Comparator open-loop, output sirf ±Vsat; amplifier negative feedback ke saath, output input ke proportional."])])]

SimpleDocTemplate(f"{O}/Comp08_OpAmp_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Components 08 - Op-amp 741").build(s)
print("ok")
