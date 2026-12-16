from common import (circuit, graph, STATES, ON, OFF, SWEEP, VCC, V_GPIO, VOH_MIN, R_COIL_DS, R_COIL, P_COIL, V_PICK, V_DROP, PULL_IN_MAX, DROP_OUT_MIN, HFE_MIN, IC_NEED, IC_NEED_WC, IB_MIN, IB_DES, RB_CALC, RB, IB_ACT, IB_WC, IC_AVAIL_WC, OD_WC, V_EMITTER_COIL, VCE_CLAMP, VCEO, P_Q, VIN_PICK, VIN_DROP, VIN_SAT, FAN_I)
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





def ua(x): return f"{x * 1000:.0f} µA" if x < 1 else f"{x:.2f} mA"
s = [Paragraph("Basic Circuits 03: Transistor Switch se 12 V Relay chalana (3.3 V ESP32 GPIO)", h1),
     Paragraph("EasyRGPV  •  Basic Electronic Circuits  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("3.3 V logic output (ESP32 GPIO) se BC547 NPN transistor ko switch ki tarah use karke 12 V relay aur uske contacts se 12 V DC fan chalana; base resistor RB ko worst case ke liye design karna aur ON/OFF readings se saturation verify karna.", body),
     Paragraph("Apparatus", h2),
     bl(["12 V relay, SRD-12VDC type: coil 400 Ω ±10 %, 0.36 W, pull-in ≤ 9 V (75 %), drop-out ≥ 1.2 V (10 %), contacts 10 A 30 VDC",
         "BC547 NPN (VCEO 45 V, IC max 100 mA, 500 mW, hFE min 110), RB = 2.2 kΩ ¼ W, 1N4007 diode",
         "12 V DC supply, 12 V DC fan (0.2 A), ESP32 board ya 0–5 V variable supply, breadboard, wires",
         "Digital multimeter (V, mA); CRO optional"]),
     Paragraph("Theory", h2),
     Paragraph("Microcontroller ka GPIO pin 3.3 V aur kuch mA hi de sakta hai, jabki 12 V relay ki coil ko 12 V par ~30 mA chahiye. Isliye NPN transistor ko <b>low-side switch</b> banate hain: coil +12 V aur collector ke beech, emitter ground par. Chhota base current bada collector current control karta hai.", body),
     bl(["<b>OFF (cut-off):</b> GPIO = 0 V → IB = 0 → IC = 0 → VCE = 12 V, coil par 0 V, relay NC par.",
         "<b>ON (saturation):</b> IB itna do ki hFE × IB coil current se kaafi zyada ho. Tab IC sirf coil se limit hota hai: IC = (VCC − VCE(sat))/Rcoil, aur VCE ≈ 0.1 V — transistor me power bahut kam.",
         "<b>Design rule:</b> IB(min) = IC / hFE(min); safe saturation ke liye IB = 3–5 × IB(min); RB = (Vin − VBE)/IB. hFE(min) isliye kyunki har BC547 ka gain alag (110 se 800 tak) hota hai.",
         f"<b>Flyback diode:</b> coil ek inductor hai (V = L di/dt). Transistor OFF hote hi current achanak rukta hai aur coil ulta high-voltage spike banati hai jo BC547 ki VCEO = 45 V cross kar sakta hai. Coil ke across ulta diode (cathode +12 V par) current ko ghoomne ka raasta deta hai aur collector voltage ko ~{VCE_CLAMP:.2f} V par clamp kar deta hai.",
         "<b>Common ground:</b> base current GPIO se RB, base-emitter se hokar ground se wapas ESP32 tak jaata hai — isliye ESP32 GND aur 12 V supply ka minus jodna zaroori hai.",
         "<b>Isolation:</b> coil aur contacts ka electrical connection nahi hai, isliye contacts par alag load (rating ke andar) chala sakte hain."]),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=165 * mm, height=90 * mm),
                   Paragraph("GPIO → RB 2.2 kΩ → BC547 base; emitter GND; coil +12 V se collector tak; 1N4007 coil ke across (band +12 V ki taraf). Contacts: COM +12 V, NO → fan → GND, NC khaali. ESP32 GND = 12 V supply ka minus (common ground).", body)]),
     Paragraph("Procedure", h2),
     nl([f"DMM se coil resistance naapo (sample {R_COIL:.0f} Ω) aur COM–NC continuity (beep) check karo.",
         "Circuit banao. Supply ON karne se pehle diode ki direction aur common ground dobara check karo.",
         "GPIO LOW (0 V) par VBE, IB, IC, VCE aur coil voltage note karo — relay OFF, fan band.",
         "GPIO HIGH (3.3 V) par wahi readings lo — relay click, fan chalu; VCE ≈ 0.1 V aana chahiye.",
         "GPIO ki jagah variable supply lagao, Vin ko 0 se 3.3 V tak dheere badhao; jis Vin par click ho (pick-up) note karo. Phir ghatao aur jis par relay chhode (release) note karo."]),
     KeepTogether([Paragraph("Observation Table 1 — ON / OFF (sample readings)", h2),
     tbl(["GPIO", "VBE", "IB", "IC", "VCE", "V coil", "Relay / Fan"],
         [[f"{r['vin']:.1f} V", f"{r['vbe']:.2f} V", ua(r["ib"]) if r["ib"] else "0", f"{r['ic']:.1f} mA", f"{r['vce']:.2f} V", f"{r['vcoil']:.2f} V", r["relay"] + ", " + r["fan"]] for r in STATES],
         [18 * mm, 18 * mm, 20 * mm, 22 * mm, 20 * mm, 20 * mm, 52 * mm])]),
     KeepTogether([Paragraph("Observation Table 2 — Vin sweep through RB = 2.2 kΩ (sample readings)", h2),
     tbl(["S.No", "Vin (V)", "IB", "IC (mA)", "VCE (V)", "V coil (V)", "Relay"],
         [[k + 1, f"{r['vin']:.2f}", ua(r["ib"]) if r["ib"] else "0", f"{r['ic']:.1f}", f"{r['vce']:.2f}", f"{r['vcoil']:.2f}", r["st"]] for k, r in enumerate(SWEEP)],
         [12 * mm, 20 * mm, 22 * mm, 22 * mm, 22 * mm, 24 * mm, 20 * mm]),
     Paragraph(f"Note: ye sample readings hain — practical file me apni lab ki actual readings likhein. Sample relay ka pick-up {V_PICK} V aur drop-out {V_DROP} V (coil par) liya gaya hai: Vin badhate hue click ≈ {VIN_PICK:.2f} V par, ghatate hue release ≈ {VIN_DROP:.2f} V par.", sub)]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph(f"Left: Vin vs coil voltage — ~0.55 V tak cut-off, phir tez badhta hai, aur ~{VIN_SAT:.2f} V ke baad saturation (coil par ~11.9 V). Right: coil ko chahiye {IC_NEED * 1e3:.1f} mA (nominal) / {IC_NEED_WC * 1e3:.1f} mA (coil −10 %), jabki worst case me transistor hFE(min) × IB = {IC_AVAIL_WC * 1e3:.1f} mA tak de sakta hai.", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"Coil current: IC = (12 − 0.2)/400 = <b>{IC_NEED * 1e3:.1f} mA</b>;  coil power = 12²/400 = {P_COIL:.2f} W", body),
     Paragraph(f"IB(min) = {IC_NEED * 1e3:.1f} mA / 110 = {IB_MIN * 1e3:.3f} mA;  overdrive 4× → IB = {IB_DES * 1e3:.2f} mA", body),
     Paragraph(f"RB = (3.3 − 0.75)/{IB_DES * 1e3:.3f} mA = {RB_CALC:.0f} Ω → nearest lower standard value <b>2.2 kΩ</b>", body),
     Paragraph(f"Actual IB = 2.55 V / 2.2 kΩ = {IB_ACT * 1e3:.2f} mA (reading {ON['ib']:.2f} mA), GPIO ke liye halka load", body),
     Paragraph(f"Worst case: GPIO VOH(min) = 0.8 × 3.3 = {VOH_MIN:.2f} V, hFE = 110, coil 360 Ω → IB = {IB_WC * 1e3:.2f} mA → hFE × IB = {IC_AVAIL_WC * 1e3:.1f} mA vs chahiye {IC_NEED_WC * 1e3:.1f} mA → margin {OD_WC:.1f}× ✓", body),
     Paragraph(f"Transistor dissipation (ON): P = IC × VCE = {ON['ic']:.1f} mA × {ON['vce']:.2f} V = {P_Q:.1f} mW (limit 500 mW) ✓;  OFF ke waqt diode clamp ≈ {VCE_CLAMP:.2f} V &lt; VCEO 45 V ✓", body),
     Paragraph(f"Contacts: fan {FAN_I} A at 12 V DC, rating 10 A 30 VDC ✓", body),
     KeepTogether([Paragraph("Result", h2),
     Paragraph(f"3.3 V GPIO se BC547 dwara 12 V relay successfully switch hua. ON state me IC = {ON['ic']:.1f} mA, VCE = {ON['vce']:.2f} V (saturation), OFF state me IC = 0, VCE = 12 V. Relay Vin ≈ {VIN_PICK:.2f} V par ON aur ≈ {VIN_DROP:.2f} V par OFF hua, isliye 3.3 V logic par kaafi margin hai. RB = 2.2 kΩ worst case me bhi ~{OD_WC:.1f}× overdrive deta hai.", body)]),
     Paragraph("Precautions &amp; Common Mistakes", h2),
     bl(["<b>Diode ulta</b> (cathode collector side): transistor ON hote hi diode 12 V supply ko short karta hai — diode/transistor jal sakte hain.",
         "<b>Common ground bhoolna:</b> base current ka loop nahi banta, relay kabhi click nahi karta.",
         f"<b>Relay emitter me lagana</b> (emitter follower): coil ko sirf ~3.3 − 0.75 = {V_EMITTER_COIL:.2f} V milta hai, pick-up {V_PICK} V se bahut kam.",
         "<b>RB na lagana:</b> base-emitter junction seedha diode ki tarah GPIO ko load karta hai — pin damage.",
         "Relay ka coil voltage supply se match karo (12 V relay → 12 V supply). Contact rating se zyada load mat lagao.",
         "230 V AC load sirf proper wiring, insulation aur supervision ke saath; lab testing 12 V load se karo."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>Relay ko GPIO se seedha kyun nahi chalate?</b> — GPIO 3.3 V aur kuch mA deta hai; coil ko 12 V, ~30 mA chahiye.",
         "<b>Transistor switch kin regions me kaam karta hai?</b> — OFF = cut-off, ON = saturation (active region avoid).",
         "<b>Flyback / freewheeling diode kyun?</b> — Coil OFF hone par L di/dt spike banta hai; diode use clamp karke transistor (VCEO 45 V) bachata hai.",
         "<b>RB design me hFE(min) kyun?</b> — hFE har transistor me alag aur temperature ke saath badalta hai; worst case me bhi saturation chahiye.",
         "<b>Saturation me VCE kitna?</b> — ~0.1–0.2 V; isliye power IC × VCE bahut kam.",
         "<b>Low-side switching kya hai?</b> — Switch (transistor) load aur ground ke beech; NPN ke liye simple, emitter ground par.",
         "<b>Pick-up aur drop-out voltage me farak kyun?</b> — Armature kheenchne me zyada flux chahiye, pakde rakhne me kam (hysteresis).",
         "<b>Relay ki jagah MOSFET kab?</b> — Fast/PWM switching aur DC load ke liye logic-level MOSFET; isolation chahiye to relay."])])]

SimpleDocTemplate(f"{O}/Ckt03_Transistor_Relay_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Basic Circuits 03 - Transistor Switch Driving a Relay").build(s)
print("ok")
