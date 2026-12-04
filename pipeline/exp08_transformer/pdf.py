from common import (circuit, graph, V1A, V2A_M, KA_M, K_AVG, V1_M, I1_M, W1_M, V2_M, I2_M, W2_M, ETA_M, LOSS_M, N, KMAX, KFL,
                    F_W1, F_W2, F_ETA, F_LOSS, F_PCU, ETA_MAX_T, P2_MAXETA, I2_MAXETA, REG, PI, PCU_FL, I2FL)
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

def tbl(head, rows, cw=None):
    t = Table([head] + rows, colWidths=cw or [12 * mm, 16 * mm, 16 * mm, 20 * mm, 16 * mm, 16 * mm, 18 * mm, 22 * mm, 22 * mm])
    t.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), "DV"), ("FONTNAME", (0, 0), (-1, 0), "DVB"), ("FONTNAME", (-1, 1), (-1, -1), "DVB"),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#FDE8D7")), ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                           ("ALIGN", (0, 0), (-1, -1), "CENTER"), ("FONTSIZE", (0, 0), (-1, -1), 9)]))
    return t

s = [Paragraph("Experiment 8: Single-Phase Transformer — Turns Ratio &amp; Efficiency", h1),
     Paragraph("RGPV BT-104 Basic Electrical &amp; Electronics Engineering Lab  •  Theory notes (Hinglish)", sub),
     Paragraph("Aim", h2), Paragraph("(A) Single-phase transformer ka turns ratio (transformation ratio) K nikaalna.  (B) Direct loading (resistive lamp load) se transformer ki efficiency alag-alag load par nikaalna.", body),
     Paragraph("Apparatus", h2),
     bl(["1-φ transformer: 1 kVA, 230 / 115 V, 50 Hz", "1-φ variac (0–270 V)", "Lamp load bank (resistive, ~1 kW, switches ke saath)",
         "MI ammeters: 0–5 A (primary), 0–10 A (secondary)", "MI voltmeters: 0–300 V (primary), 0–150 V (secondary)",
         "Wattmeters (UPF): W1 (300 V, 5 A) input, W2 (150 V, 10 A) output", "Connecting wires"]),
     Paragraph("Theory", h2),
     Paragraph("Transformer mutual induction par kaam karta hai: primary ka alternating current core me alternating flux banata hai, jo secondary me emf induce karta hai. Frequency same rehti hai.", body),
     bl(["Turns ratio: <b>K = N2 / N1 = E2 / E1 ≈ V2 / V1 ≈ I1 / I2</b>. K &lt; 1 → step-down, K &gt; 1 → step-up.",
         "Is transformer me 230 / 115 V → K = 0.5, N1 : N2 = 2 : 1.",
         "Efficiency: <b>η = output / input × 100 = W2 / W1 × 100</b>",
         "Input = output + losses:  W1 = W2 + Pi + Pcu",
         "Iron (core) loss Pi = hysteresis + eddy current loss; V aur f constant ho to lagbhag constant. No-load par input ≈ Pi.",
         "Copper loss Pcu = I1² R1 + I2² R2 = I2² R02; load current ke square ke saath badhta hai.",
         "<b>Maximum efficiency</b> tab jab Pcu ≈ Pi, yaani load = full load × √(Pi / Pcu,FL)."]),
     KeepTogether([Paragraph("Circuit Diagram", h2), Image(f"{O}/circuit_light.png", width=125 * mm, height=75.5 * mm),
                   Paragraph("Primary par W1, A1, V1; secondary par A2, W2, V2 aur lamp load. Wattmeter ki current coil series me aur pressure coil across (dashed). Part A me lamp load OFF (secondary open).", body)]),
     Paragraph("Procedure", h2),
     Paragraph("<b>Part A — Turns ratio</b>", body),
     nl(["Variac zero par rakh kar connections karo; load switch OFF.", "Variac se V1 = 50, 100, 150, 200, 230 V do; har baar V2 note karo.", "K = V2 / V1 nikaalo aur average lo."]),
     Paragraph("<b>Part B — Direct load test</b>", body),
     nl(["V1 = 230 V (rated) set karo; no-load par W1, I1, V2 note karo.", "Lamps ek-ek karke ON karo; har step par V1, I1, W1, V2, I2, W2 note karo.",
         "Secondary current rated value (8.7 A) tak hi badhao.", "η = W2 / W1 × 100 nikaalo; η vs output (W2) graph banao.", "Load OFF, variac zero, phir supply OFF."]),
     KeepTogether([Paragraph("Observation Table (sample readings)", h2),
     Paragraph("<b>Part A:</b> turns ratio (secondary open)", body), Spacer(1, 4),
     tbl(["S.No", "V1 (V)", "V2 (V)", "K = V2/V1"], [[k + 1, f"{V1A[k]}", f"{V2A_M[k]:.1f}", f"{KA_M[k]:.3f}"] for k in range(len(V1A))],
         cw=[16 * mm, 30 * mm, 30 * mm, 34 * mm]),
     Paragraph(f"Average K = {K_AVG}", body), Spacer(1, 6),
     Paragraph("<b>Part B:</b> direct load test (V1 = 230 V, lamp load)", body), Spacer(1, 4),
     tbl(["S.No", "V1 (V)", "I1 (A)", "W1 (W)", "V2 (V)", "I2 (A)", "W2 (W)", "W1−W2 (W)", "η (%)"],
         [[k + 1, f"{V1_M[k]:.0f}", f"{I1_M[k]:.2f}", f"{W1_M[k]:.1f}", f"{V2_M[k]:.1f}", f"{I2_M[k]:.2f}", f"{W2_M[k]:.1f}",
           f"{LOSS_M[k]:.1f}", f"{ETA_M[k]:.2f}" if k else "0"] for k in range(N)]),
     Paragraph("Note: ye sample readings hain — apni lab ki actual readings file me likhein.", sub)]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=76.5 * mm),
                   Paragraph(f"V2 vs V1 seedhi line hai (slope K = {K_AVG}). η pehle tezi se badhti hai, phir flat ho kar ~75 % load par maximum (~{ETA_MAX_T:.2f} %) hoti hai, aur full load par thodi kam ho jaati hai.", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"Turns ratio (V1 = 230 V): K = V2 / V1 = {V2A_M[-1]:.1f} / 230 = <b>{KA_M[-1]:.3f}</b>; average K = <b>{K_AVG}</b>  ⇒  N1 : N2 = 2 : 1", body),
     Paragraph(f"Full load (I2 = {I2_M[KFL]:.2f} A): η = W2 / W1 × 100 = {F_W2:.1f} / {F_W1:.1f} × 100 = <b>{F_ETA:.2f} %</b>", body),
     Paragraph(f"Total losses = W1 − W2 = {F_LOSS:.1f} W;  iron loss Pi = no-load input = {W1_M[0]:.1f} W", body),
     Paragraph(f"Copper loss at full load = {F_LOSS:.1f} − {W1_M[0]:.1f} = <b>{F_PCU:.1f} W</b>", body),
     Paragraph(f"Current ratio check: I1 / I2 = {I1_M[KFL]:.2f} / {I2_M[KFL]:.2f} = {I1_M[KFL] / I2_M[KFL]:.3f} ≈ K (no-load current ki wajah se thoda zyada)", body),
     Paragraph(f"Max efficiency (readings): <b>{ETA_M[KMAX]:.2f} %</b> at I2 = {I2_M[KMAX]:.2f} A. Theory: Pcu = Pi par I2 ≈ {I2FL:.2f} × √({PI:.0f}/{PCU_FL:.0f}) ≈ 6.7 A (V2 drop ko include karke exact peak ≈ {I2_MAXETA:.1f} A).", body),
     Paragraph("Result", h2),
     Paragraph(f"Transformer ka turns ratio K = {K_AVG} (N1 : N2 = 2 : 1) hai. Full load efficiency {F_ETA:.2f} % aur maximum efficiency {ETA_M[KMAX]:.2f} % (~75 % load par) mili, jahan copper loss lagbhag iron loss ke barabar hai.", body),
     Paragraph("Precautions", h2),
     bl(["Variac zero se shuru karein; HV (230 V) aur LV (115 V) terminals pehchaan kar connect karein.", "Secondary current rated (8.7 A) se zyada na ho.",
         "Common mistake: K = N1/N2 aur N2/N1 mix karna — ek convention pakdein.", "Common mistake: wattmeter ka current coil load ke parallel lagana.",
         "Common mistake: no-load W1 ko zero samajhna — wo iron loss hai.", "Meters ki range side ke hisaab se chunein."]),
     KeepTogether([Paragraph("Viva Questions", h2),
     nl(["<b>Transformer kis principle par kaam karta hai?</b> — Mutual induction (Faraday's law of electromagnetic induction).",
         "<b>Transformer DC par kyun nahi chalta?</b> — DC me flux change nahi hota, emf induce nahi hota; primary me bahut current behta hai aur winding jal sakti hai.",
         "<b>Iron loss constant kyun rehta hai?</b> — V aur f constant hain, isliye core flux constant hai.",
         "<b>Maximum efficiency ki condition?</b> — Copper loss = iron loss.",
         "<b>Transformer ki rating kVA me kyun hoti hai?</b> — Copper loss current par aur iron loss voltage par depend karta hai, load ke power factor par nahi.",
         "<b>Core laminated kyun hota hai?</b> — Eddy current loss kam karne ke liye."])])]

SimpleDocTemplate(f"{O}/Exp08_Transformer_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Exp 8 - Single-Phase Transformer").build(s)
print("ok")
