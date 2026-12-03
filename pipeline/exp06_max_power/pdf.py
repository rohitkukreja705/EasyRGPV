from common import circuit, graph, RLS, VL_M, IL_M, P_M, ETA, N, K, W_IL, W_VL, W_P, W_P2, W_P3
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
eq = ParagraphStyle("c", parent=body, fontSize=13, leading=21, alignment=1)

def bl(items): return ListFlowable([Paragraph(t, body) for t in items], bulletType="bullet", leftIndent=14)
def nl(items): return ListFlowable([Paragraph(t, body) for t in items], bulletType="1", leftIndent=16)

def tbl(head, rows):
    t = Table([head] + rows, colWidths=[16 * mm, 24 * mm, 26 * mm, 26 * mm, 40 * mm, 24 * mm])
    t.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), "DV"), ("FONTNAME", (0, 0), (-1, 0), "DVB"), ("FONTNAME", (-1, 1), (-1, -1), "DVB"),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#FDE8D7")), ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                           ("ALIGN", (0, 0), (-1, -1), "CENTER")]))
    return t

s = [Paragraph("Experiment 6: Verification of Maximum Power Transfer Theorem", h1),
     Paragraph("RGPV BT-104 Basic Electrical &amp; Electronics Engineering Lab  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("Ek DC source (Vs, Rs) se load resistance RL ko di gayi power naap kar verify karna ki maximum power tab transfer hoti hai jab RL = Rs, aur us condition par efficiency nikaalna.", body),
     Paragraph("Apparatus", h2),
     bl(["DC regulated power supply (0–30 V), 10 V par set", "Source resistance Rs = 1 kΩ (1/4 W)", "Decade resistance box (DRB) — load RL ke liye (200 Ω se 3 kΩ)",
         "DC milliammeter (0–10 mA) — 1 no.", "DC voltmeter (0–10 V) — 1 no.", "Breadboard aur connecting wires"]),
     Paragraph("Theory", h2),
     Paragraph("<b>Maximum Power Transfer Theorem:</b> Ek DC source jiska internal (ya Thevenin) resistance Rs hai, load ko maximum power tab deta hai jab load resistance <b>RL = Rs</b> ho.", body),
     bl(["Load current: IL = Vs / (Rs + RL)", "Load power: P = IL² × RL = Vs² × RL / (Rs + RL)²",
         "dP/dRL = 0 rakhne par:  (Rs + RL)² − 2RL(Rs + RL) = 0  ⇒  <b>RL = Rs</b>",
         "Maximum power: <b>Pmax = Vs² / (4 Rs)</b>",
         "Efficiency: η = RL / (Rs + RL); RL = Rs par <b>η = 50 %</b> (aadhi power Rs me loss)."]),
     Paragraph("Network ke case me Rs ki jagah load terminals se dekha gaya Thevenin resistance Rth liya jaata hai (RL = Rth).", body),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=125 * mm, height=75.5 * mm),
                   Paragraph("Dashed box = source (Vs aur Rs). Load RL decade box hai; ammeter RL ke series me aur voltmeter RL ke across. P = VL × IL (V × mA = mW).", body)]),
     Paragraph("Procedure", h2),
     nl(["Circuit diagram ke hisaab se connections karo; supply 10 V par set karo.", "DRB par RL = 200 Ω set karo; voltmeter se VL aur ammeter se IL note karo.",
         "RL ko 400, 600, 800, 1000, 1200, 1500, 2000, 3000 Ω tak badhao aur har baar VL, IL note karo.",
         "RL = Rs (1 kΩ) ke aas-paas chhote steps lo, taaki peak sahi mile.",
         "Har reading ke liye P = VL × IL aur η = RL/(Rs + RL) nikaalo.", "P vs RL graph plot karo aur peak wala RL note karo."]),
     KeepTogether([Paragraph("Observation Table (sample readings)", h2),
     Paragraph("Vs = 10 V,  Rs = 1 kΩ", body), Spacer(1, 4),
     tbl(["S.No", "RL (Ω)", "VL (V)", "IL (mA)", "P = VL × IL (mW)", "η (%)"],
         [[k + 1, f"{RLS[k]}", f"{VL_M[k]:.2f}", f"{IL_M[k]:.2f}", f"{P_M[k]:.2f}", f"{ETA[k]:.1f}"] for k in range(N)]),
     Paragraph("Note: ye sample readings hain — apni lab ki actual readings file me likhein.", sub)]),
     KeepTogether([Paragraph("Graph", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=76.5 * mm),
                   Paragraph("P vs RL curve ka peak RL = Rs = 1 kΩ par hai. RL isse kam ya zyada hone par power ghatti hai.", body)]),
     Paragraph("Calculation (RL = Rs = 1 kΩ)", h2),
     Paragraph(f"IL = Vs / (Rs + RL) = 10 / (1 + 1) kΩ = <b>{W_IL:.2f} mA</b>;   VL = IL × RL = <b>{W_VL:.2f} V</b>", body),
     Paragraph(f"P = VL × IL = {W_VL:.2f} × {W_IL:.2f} = <b>{W_P:.2f} mW</b>;   Pmax = Vs²/(4Rs) = 100/(4 × 1000) W = <b>25 mW</b>", body),
     Paragraph(f"Measured: {VL_M[K]:.2f} V × {IL_M[K]:.2f} mA = <b>{P_M[K]:.2f} mW</b> (table me sabse zyada)", body),
     Paragraph(f"Comparison: RL = 500 Ω par P = {W_P2:.2f} mW;  RL = 2 kΩ par P = {W_P3:.2f} mW — dono Pmax se kam.", body),
     Paragraph("Efficiency at RL = Rs: η = 1/(1 + 1) × 100 = <b>50 %</b>", body),
     Paragraph("Result", h2),
     Paragraph(f"Load power RL = Rs = 1 kΩ par maximum ({P_M[K]:.2f} mW, theoretical 25 mW) hai aur us waqt efficiency 50 % hai. Isliye Maximum Power Transfer Theorem verified hai.", body),
     Paragraph("Precautions", h2),
     bl(["Har reading par supply 10 V hi rahe.", "RL = Rs ke paas zyada readings lein taaki peak miss na ho.",
         "Common mistake: V × mA ko W likh dena — V × mA = mW.", "Common mistake: ammeter ko RL ke parallel lagana — ammeter hamesha series me.",
         "Common mistake: maan lena ki max power par efficiency bhi max hai — sirf 50 % hoti hai.", "Resistors ki power rating check karein (yahan max ~25 mW, 1/4 W kaafi)."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>Maximum power transfer ki condition kya hai?</b> — RL = Rs (network me RL = Rth).",
         "<b>Pmax ka formula?</b> — Pmax = Vs² / (4 Rs).",
         "<b>Maximum power par efficiency kitni hoti hai?</b> — 50 %.",
         "<b>Power transmission system me ye condition kyun nahi rakhi jaati?</b> — 50 % power loss hoga; wahan high efficiency chahiye, isliye RL ≫ Rs rakha jaata hai.",
         "<b>Ye theorem kahan use hota hai?</b> — Audio amplifier–speaker matching, antenna, communication circuits (impedance matching).",
         "<b>AC circuit me condition kya hoti hai?</b> — Load impedance = source impedance ka complex conjugate (ZL = Zs*)."])])]

SimpleDocTemplate(f"{O}/Exp06_Max_Power_Transfer_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Exp 6 - Maximum Power Transfer Theorem").build(s)
print("ok")
