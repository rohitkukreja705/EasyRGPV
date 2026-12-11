from common import (circuit, graph, VCC, R_COIL, R_COIL_DS, PULL_IN_MAX, DROP_OUT_MIN, V_PICK, V_DROP, I_ARD_ABS, I_ARD_REC,
                    I_COIL, P_COIL, IC_SAT, IB_MIN, IB_DES, OD, HFE_MIN, RB_CALC, RB_STD, I_LAMP, I_MAINS, MAINS_W, GAIN, VCE_CLAMP,
                    PIN_ROWS, SWEEP, DRV, ON, P_Q, VCE_SAT_DS, VBE_ON)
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



SPEC = [["Coil voltage", "5 V DC"], ["Coil resistance", "70 Ω ± 10 %"], ["Coil current / power", f"{I_COIL * 1e3:.1f} mA / {P_COIL:.2f} W"],
        ["Pick-up (must operate)", f"≤ 75 % = {PULL_IN_MAX:.2f} V"], ["Drop-out (must release)", f"≥ 10 % = {DROP_OUT_MIN:.1f} V"],
        ["Contact", "SPDT (COM, NO, NC), 10 A 250 VAC / 10 A 30 VDC"]]
CMP = [["Isolation", "Haan (coil ↔ contact)", "Nahi (common GND)"], ["Load", "AC aur DC dono", "DC (ek MOSFET)"],
       ["Speed", "~10 ms, click awaaz", "µs, silent, PWM possible"], ["Life", "Mechanical wear (lakhon operations)", "Kaafi lambi"],
       ["Drive", "~70 mA coil → transistor chahiye", "Gate voltage, current ≈ 0"]]
s = [Paragraph("Electronic Components 07: Relay — Pins, Pick-up / Drop-out & Transistor Driver", h1),
     Paragraph("EasyRGPV  •  RGPV BT-104 Basic Electrical &amp; Electronics ke liye useful  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("5 V electromagnetic relay ke pins (coil, COM, NO, NC) multimeter se pehchanna; coil voltage badha aur ghata kar pick-up aur drop-out voltage naapna; aur NPN transistor driver + flyback diode se 5 V Arduino pin par relay chala kar 12 V lamp switch karna.", body),
     Paragraph("Apparatus", h2),
     bl(["Relay SRD-05VDC-SL-C (5 V coil, SPDT)", "2N2222A NPN transistor, RB = 1.5 kΩ, 1N4007 diode",
         "0–5 V variable DC supply, 5 V supply / Arduino, 12 V DC supply + 12 V / 5 W lamp", "Digital multimeter (Ω, continuity, mA), breadboard, wires"]),
     Paragraph("Theory", h2),
     Paragraph("Relay ek <b>electromechanical switch</b> hai. Coil me current jaane par electromagnet banta hai jo armature (lohe ki patti) ko kheenchta hai; armature ke saath juda moving contact <b>COM</b>, <b>NC</b> (normally closed) se hat kar <b>NO</b> (normally open) se jud jaata hai. Coil OFF hone par spring use wapas NC par le aati hai.", body),
     bl(["<b>Isolation:</b> coil circuit aur contact circuit ke beech koi electrical connection nahi — sirf magnetic coupling. Isliye 5 V logic 230 V AC load ko switch kar sakta hai.",
         "<b>Pick-up voltage:</b> jis coil voltage par contact NO par jaata hai. <b>Drop-out voltage:</b> jis par wapas NC aata hai. Drop-out hamesha pick-up se kam hota hai (hysteresis) kyunki armature khinchne ke baad air gap kam ho jaata hai, magnetic path ka reluctance ghat jaata hai.",
         "<b>Driver:</b> coil ~71 mA leti hai, jabki ATmega328P (Arduino Uno) pin ka absolute max 40 mA hai (20 mA recommended). Isliye NPN transistor ko saturation switch ki tarah use karte hain: IB = overdrive × IC / hFE(min), RB = (Vin − VBE) / IB.",
         "<b>Flyback diode:</b> coil ek inductor hai (v = L di/dt). Transistor OFF hote hi current achanak rukta hai, coil ulta high-voltage spike banati hai jo transistor (VCEO 40 V) ko kharab kar sakta hai. Coil ke across reverse diode (cathode +5 V par) current ko coil me hi ghumata hai; VCE ≈ 5 V + 0.8 V par clamp ho jaata hai. Side effect: release thoda slow.",
         "<b>Contact rating:</b> label par likha hota hai (jaise 10 A 250 VAC, 10 A 30 VDC). DC par rating kam hoti hai kyunki DC arc khud nahi bujhta."]),
     KeepTogether([Paragraph("Relay datasheet (SRD-05VDC-SL-C type)", h2),
                   tbl(["Parameter", "Value"], [[Paragraph(c, cell) for c in r] for r in SPEC], [60 * mm, 100 * mm])]),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=160 * mm, height=87.3 * mm),
                   Paragraph("Driver: Arduino pin (0 / 5 V) → RB = 1.5 kΩ → base; emitter GND; coil +5 V aur collector ke beech; 1N4007 coil ke across (cathode +5 V par). Load side: 12 V (+) → COM, NO → lamp → 12 V (−). Load side ka driver side se koi connection nahi.", body)]),
     Paragraph("Procedure", h2),
     nl(["Part A: DMM Ω range par coil pins dhoondo (~70 Ω). Continuity mode par COM–NC beep, COM–NO OL. Coil aur contact pins ke beech OL (isolation).",
         "Part B: coil ko 0–5 V variable supply se jodo, mA meter series me. COM–NO par continuity tester lagao.",
         "Voltage 0 se dheere badhao; 'click' aur COM–NO beep wala voltage = pick-up. Coil voltage aur current note karo.",
         "Ab dheere ghatao; jis voltage par contact wapas NC par aaye = drop-out.",
         "Part C: driver circuit banao (diode zaroor). Pin ko 0 V aur 5 V karo; IB, IC, VCE aur lamp ki state note karo.",
         "230 V load sirf teacher ki supervision me, insulated screw terminal aur enclosure ke saath."]),
     KeepTogether([Paragraph("Observation Table 1 — Pin identification (sample readings)", h2),
     tbl(["S.No", "Pins", "DMM mode", "Reading"], [[k + 1, a, b, c] for k, (a, b, c) in enumerate(PIN_ROWS)], [14 * mm, 44 * mm, 30 * mm, 34 * mm])]),
     KeepTogether([Paragraph("Observation Table 2 — Coil voltage sweep (sample readings)", h2),
     tbl(["S.No", "Direction", "Coil V (V)", "Coil I (mA)", "Contact"],
         [[k + 1, r["dir"], f"{r['v']:.1f}", f"{r['i']:.1f}", r["st"]] for k, r in enumerate(SWEEP)], [14 * mm, 24 * mm, 26 * mm, 28 * mm, 34 * mm]),
     Paragraph(f"Pick-up voltage = <b>{V_PICK:.2f} V</b> (between 3.2 and 3.4 V steps, fine adjust karke), drop-out voltage = <b>{V_DROP:.2f} V</b>.", body)]),
     KeepTogether([Paragraph(f"Observation Table 3 — Transistor driver, RB = {RB_STD / 1000:g} kΩ (sample readings)", h2),
     tbl(["S.No", "Pin (V)", "IB (mA)", "IC (mA)", "VCE (V)", "Coil V (V)", "Relay / lamp"],
         [[k + 1, f"{r['vin']:.0f}", f"{r['ib']:.2f}", f"{r['ic']:.1f}", f"{r['vce']:.2f}", f"{r['vcoil']:.2f}", r["st"] + (" / lamp ON" if r["st"].startswith("ON") else " / lamp OFF")] for k, r in enumerate(DRV)],
         [12 * mm, 16 * mm, 18 * mm, 18 * mm, 18 * mm, 20 * mm, 46 * mm]),
     Paragraph("Note: ye sample readings hain — apni lab ki actual readings file me likhein. Pick-up / drop-out har relay me thoda alag hota hai.", sub)]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph("Left: hysteresis — voltage badhate hue contact 3.40 V par NO par gaya, ghatate hue 1.30 V par wapas NC. Right: coil current Arduino pin ki limit se zyada hai, lekin transistor ka base current sirf ~2.8 mA.", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"Coil current (5 V seedha) = 5 / {R_COIL_DS:g} = <b>{I_COIL * 1e3:.1f} mA</b>;  coil power = 5² / {R_COIL_DS:g} = {P_COIL:.3f} W", body),
     Paragraph(f"Transistor ke saath: IC(sat) = (5 − {VCE_SAT_DS:g}) / {R_COIL_DS:g} = <b>{IC_SAT * 1e3:.1f} mA</b>", body),
     Paragraph(f"IB(min) = IC / hFE(min) = {IC_SAT * 1e3:.1f} / {HFE_MIN} = {IB_MIN * 1e3:.3f} mA;  {OD}× overdrive → IB = <b>{IB_DES * 1e3:.2f} mA</b>", body),
     Paragraph(f"RB = (5 − {VBE_ON:g}) / {IB_DES * 1e3:.2f} mA = {RB_CALC:.0f} Ω → standard <b>{RB_STD / 1000:g} kΩ</b> (neeche wali E12 value)", body),
     Paragraph(f"Measured (5 V pin): IB = {ON['ib']:.2f} mA (pin ke {I_ARD_REC:.0f} mA se kaafi kam ✓), IC = {ON['ic']:.1f} mA, VCE = {ON['vce']:.2f} V; transistor me P = {P_Q * 1e3:.1f} mW", body),
     Paragraph(f"Datasheet check: pick-up {V_PICK:.2f} V ≤ {PULL_IN_MAX:.2f} V ✓;  drop-out {V_DROP:.2f} V ≥ {DROP_OUT_MIN:.1f} V ✓", body),
     Paragraph(f"Load: 12 V / 5 W lamp = {I_LAMP:.3f} A; 230 V / {MAINS_W:g} W bulb = {MAINS_W:g} / 230 = <b>{I_MAINS:.3f} A</b> — dono contact rating (10 A) se bahut kam. {P_COIL:.2f} W coil se {MAINS_W:g} W load (~{GAIN:.0f} guna) control.", body),
     KeepTogether([Paragraph("Result", h2),
     Paragraph(f"Relay ke pins pehchane gaye (coil {R_COIL:.1f} Ω, COM–NC closed, COM–NO open). Pick-up voltage {V_PICK:.2f} V aur drop-out voltage {V_DROP:.2f} V mila (hysteresis), dono datasheet limits ke andar. 2N2222A driver ke saath RB = {RB_STD / 1000:g} kΩ par 5 V pin ne sirf {ON['ib']:.2f} mA dekar {ON['ic']:.1f} mA coil current chalaya aur lamp ON hua.", body)]),
     Paragraph("Precautions", h2),
     bl(["Common mistake: Arduino / microcontroller pin se seedha coil chalana (71 mA &gt; 40 mA abs max).",
         "Common mistake: flyback diode na lagana, ya ulta lagana (ulta diode 5 V supply ko transistor ON hote hi short kar deta hai).",
         "Common mistake: NO aur NC ki galat wiring.",
         "230 V wiring khuli mat chhodo; insulated terminal, enclosure aur teacher supervision. Power OFF karke hi wiring badlo.",
         "Contact rating se zyada load mat lagao; motor / compressor ka starting current running current se kai guna hota hai."]),
     KeepTogether([Paragraph("Relay vs MOSFET (switch ke roop me)", h2),
                   tbl(["", "Relay", "MOSFET"], [[Paragraph(c, cell) for c in r] for r in CMP], [30 * mm, 66 * mm, 66 * mm])]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>NO aur NC ka matlab?</b> — Normally Open: coil OFF par COM se alag; Normally Closed: coil OFF par COM se juda.",
         "<b>Drop-out voltage pick-up se kam kyun hota hai?</b> — Armature khinchne ke baad air gap kam, reluctance kam, isliye kam current me bhi magnet use pakde rakhta hai (hysteresis).",
         "<b>Relay coil ke across diode kyun lagate hain?</b> — Coil inductive hai; OFF hote waqt L di/dt spike transistor ko kharab kar sakta hai. Diode current ko ghuma kar spike clamp karta hai.",
         "<b>Relay isolation kaise deta hai?</b> — Coil aur contacts ke beech sirf magnetic coupling, koi electrical path nahi.",
         "<b>Arduino se relay seedha kyun nahi chalate?</b> — Coil ~71 mA leti hai, pin ka absolute max 40 mA hai; isliye transistor / ULN2003 driver.",
         "<b>SPDT ka matlab?</b> — Single Pole Double Throw: ek COM, do positions (NO aur NC)."])])]

SimpleDocTemplate(f"{O}/Comp07_Relay_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Components 07 - Relay").build(s)
print("ok")
