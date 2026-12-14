from common import (circuit, graph, NUMBERS, VAC, VPK, VMIN, VAVG, C_BULK, FSW, TSW, F_RATIO, N, VF, DUTY, T_ON, V_REFL, V_DS_MAX, VOUT, IOUT, POUT, ETA, PIN, HEAT_SMPS, ETA_LIN, V_LIN_DC, HEAT_LIN, P_NOLOAD, KWH_YEAR, RATE, COST_YEAR, IOUT_MAINS_EQ)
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





s = [Paragraph("Interesting Tech 01: Phone Charger 230 V AC ko 5 V DC kaise banata hai? (SMPS)", h1),
     Paragraph("EasyRGPV  •  Electronics (RGPV BT-104: rectifier, transformer, regulator se juda)  •  Theory notes (Hinglish)", sub),
     Paragraph("Sawaal", h2), Paragraph("Socket me 230 V AC (50 Hz) hai aur phone ko 5 V DC chahiye. Purane chargers me iske liye bhaari 50 Hz iron transformer lagta tha. Aaj ka 10 W charger maachis ki dibbi jitna chhota aur thanda kaise hai? Jawab: <b>SMPS — Switched Mode Power Supply</b>.", body),
     Paragraph("Charger ke andar kya hai (5 V / 2 A, 10 W)", h2),
     bl(["Fuse resistor + EMI filter (common-mode choke, X-capacitor) — safety aur noise control",
         "Bridge rectifier (4 diodes) + bulk capacitor 10 µF / 400 V",
         "Power MOSFET (600–650 V) + PWM controller IC",
         "Chhota ferrite transformer (flyback transformer) — isolation bhi deta hai",
         "TL431 (precision reference) + optocoupler — feedback, isolation ke paar",
         "Schottky diode (ya synchronous MOSFET) + output capacitor → USB"]),
     Paragraph("Kaise kaam karta hai", h2),
     Paragraph("Transformer EMF equation: E = 4.44 f N A B. Same voltage, turns (N) aur flux density (B) par core area A ~ 1/f. Isliye agar transformer 50 Hz ki jagah 65 kHz par chale to core bahut chhota ho jaata hai. (Ferrite ka B iron se kam hota hai, isliye 1300 guna nahi, par phir bhi kaafi chhota.)", body),
     nl([f"<b>Rectify:</b> 230 V rms ka peak = 230 × √2 = {VPK:.1f} V. Bridge + 10 µF capacitor se ~{VMIN:.0f}–{VPK:.0f} V DC.",
         f"<b>Chop:</b> MOSFET is DC ko {FSW / 1e3:.0f} kHz par ON/OFF karta hai (period {TSW * 1e6:.1f} µs).",
         f"<b>ON time ({T_ON * 1e6:.1f} µs):</b> primary me current badhta hai, energy transformer ke core (air gap) me store hoti hai.",
         "<b>OFF time:</b> stored energy secondary winding se Schottky diode ke through output capacitor me jaati hai — isliye naam <i>flyback</i>.",
         f"<b>Transformer {N} : 1</b> voltage kam karta hai aur 230 V side ko 5 V side se electrically alag (isolated) rakhta hai.",
         "<b>Feedback:</b> TL431 output ko 5 V se compare karta hai; zyada hua to optocoupler ki LED tez jalti hai, PWM IC MOSFET ka ON-time (duty) kam kar deta hai. Load badla to duty badhti hai."]),
     KeepTogether([Paragraph("Block Diagram", h2), Image(f"{O}/circuit_light.png", width=160 * mm, height=87.3 * mm),
                   Paragraph("Laal blocks: high-voltage (primary) side. Hare blocks: safe 5 V (secondary) side. Dashed line: isolation barrier — sirf transformer aur optocoupler ise paar karte hain. Neela loop: feedback.", body)]),
     KeepTogether([Paragraph("Real numbers (10 W charger — example design values)", h2),
     tbl(["Stage", "Value"], [[a, b] for a, b in NUMBERS], [70 * mm, 70 * mm]),
     Paragraph("Note: ye ek typical design ke sample/example values hain; har charger ka exact design (frequency, turns ratio, capacitor) alag hota hai.", sub)]),
     KeepTogether([Paragraph("Waveforms", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph("1) Socket ka 230 V rms sine (peak 325 V). 2) Bridge + capacitor ke baad ripple wala DC. 3) MOSFET drain par 65 kHz square wave (µs scale) — OFF me Vin + reflected voltage. 4) Output par steady 5 V.", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"Peak: V<sub>pk</sub> = 230 × √2 = <b>{VPK:.1f} V</b>", body),
     Paragraph(f"Bulk cap ripple (worst case, 10 ms): E = P<sub>in</sub>/(2f) = {PIN:.2f}/100 = {PIN / 100:.4f} J;  V<sub>min</sub> = √(V<sub>pk</sub>² − 2E/C) = √({VPK:.1f}² − 2 × {PIN / 100:.4f}/10 µF) = <b>{VMIN:.0f} V</b>; average ≈ {VAVG:.0f} V", body),
     Paragraph(f"Frequency ratio: {FSW / 1e3:.0f} kHz / 50 Hz = <b>{F_RATIO:.0f}×</b>", body),
     Paragraph(f"Duty (flyback, CCM): V<sub>out</sub> + V<sub>f</sub> = V<sub>in</sub> × D / (1 − D) / N → {VOUT + VF:.1f} = {VAVG:.0f} × D/(1 − D)/{N} → <b>D = {DUTY * 100:.1f} %</b>, T<sub>on</sub> = {T_ON * 1e6:.2f} µs", body),
     Paragraph(f"MOSFET stress: V<sub>DS</sub> = V<sub>in</sub> + N(V<sub>out</sub> + V<sub>f</sub>) = {VPK:.0f} + {V_REFL:.1f} ≈ <b>{V_DS_MAX:.0f} V</b> (+ leakage spike) → 600–650 V MOSFET", body),
     Paragraph(f"Efficiency: SMPS η = {ETA * 100:.0f} % → P<sub>in</sub> = {POUT:g}/{ETA} = {PIN:.2f} W, garmi = <b>{HEAT_SMPS:.2f} W</b>. Linear (50 Hz transformer η 85 % + 7805 at {V_LIN_DC} V): η ≈ 5/{V_LIN_DC} × 0.85 = {ETA_LIN * 100:.1f} % → garmi = <b>{HEAT_LIN:.1f} W</b>", body),
     Paragraph(f"No-load: {P_NOLOAD} W × 24 × 365 = {KWH_YEAR:.3f} kWh/saal → ₹{RATE:g}/unit par ≈ <b>₹{COST_YEAR:.0f}/saal</b>", body),
     Paragraph("Myths vs Sach", h2),
     bl(["<b>Myth:</b> andar 230 V → 5 V ka chhota 50 Hz transformer hai. <b>Sach:</b> transformer kHz par chalta hai, isliye chhota hai.",
         f"<b>Myth:</b> khaali charger socket me laga rahe to bahut bijli khaata hai. <b>Sach:</b> modern charger ≈ {P_NOLOAD} W — saal me ~{KWH_YEAR:.2f} unit (≈ ₹{COST_YEAR:.0f}). Phir bhi switch off karna achhi aadat hai.",
         "<b>Myth:</b> 3 A ka charger 2 A wale phone ko jala dega. <b>Sach:</b> current load (phone) khud leta hai; voltage match hona chahiye (5 V USB; fast charging me phone aur charger baat karke voltage tay karte hain).",
         "<b>Myth:</b> 230 V seedha phone tak aata hai. <b>Sach:</b> transformer + optocoupler isolation; USB par 5 V (USB PD fast charging me ~20 V tak)."]),
     Paragraph("Safety", h2),
     bl(["Plug me laga charger kabhi mat kholo — andar ~325 V DC hai.",
         "Plug nikaalne ke baad bhi 400 V bulk capacitor kuch der charged reh sakta hai.",
         "BIS registration mark (IS 13252, R-number) wala charger hi lo — saste nakli chargers me isolation gap aur fuse aksar kam hote hain.",
         "Phoola hua, bahut garam ya jalne ki smell wala charger turant band karo; geele haath se charging mat karo."]),
     KeepTogether([Paragraph("Quick Quiz", h2),
     nl(["<b>230 V rms ka peak kitna?</b> — 230 × √2 ≈ 325 V.",
         "<b>SMPS ka transformer chhota kyun hota hai?</b> — High switching frequency; E = 4.44 f N A B, A ~ 1/f.",
         "<b>Feedback isolation barrier kaise paar karta hai?</b> — Optocoupler (LED + phototransistor), light ke through.",
         "<b>Output 5 V par kaise tikta hai?</b> — PWM IC MOSFET ka duty cycle (ON-time) badalta hai.",
         "<b>SMPS vs linear supply efficiency?</b> — SMPS ~80–90 %, linear ~40–50 %.",
         "<b>Flyback naam kyun?</b> — Energy ON time me core me store hoti hai aur OFF time me output par 'fly back' karti hai."])])]

SimpleDocTemplate(f"{O}/Tech01_Phone_Charger_SMPS_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Interesting Tech 01 - Phone Charger SMPS").build(s)
print("ok")
