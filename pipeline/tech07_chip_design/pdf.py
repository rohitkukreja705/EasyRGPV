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
LK = dict(fg=(20, 30, 50), accent=(200, 110, 0), bg=(255, 255, 255, 255), meter_c=(31, 111, 209), red=(200, 40, 40), green=(20, 140, 70), fill=(248, 249, 252, 255))
circuit(f"{O}/flow_light.png", **LK); circuit(f"{O}/gates_light.png", mode="gates", **LK)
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





SRC = [("Semicon 2.0: India targets 200 firms in chip design, strategic semiconductors — Business Today, 18 Dec 2026", "https://www.businesstoday.in/technology/story/semicon-2-0-chip-design-india-targets-200-firms-strategic-semiconductors-574361-2026-12-18"),
       ("Union Minister Ashwini Vaishnaw sets ten-year target for Indian fabless semiconductor industry — All India Radio News, 18 Dec 2026", "https://newsonair.gov.in/union-minister-ashwini-vaishnaw-sets-ten-year-target-for-indian-fabless-semiconductor-industry/"),
       ("Chip design top priority under Semicon 2.0 (ANI) — NewKerala, 18 Dec 2026", "https://www.newkerala.com/news/a/chip-design-top-priority-under-semicon-20-india-729.htm"),
       ("India Targets 200 Chip Design Companies as Ashwini Vaishnaw Launches Semicon 2.0 Design Pillar — Indian Masterminds, 19 Dec 2026", "https://indianmasterminds.com/news/semicon-2-design-pillar-ashwini-vaishnaw-indian-chip-design-259738/"),
       ("10 Chips, 1 Mission: How India Plans to Take On the Global Semiconductor Giants — IndianWeb2, 20 Dec 2026", "https://www.indianweb2.com/2026/12/10-chips-1-mission-how-india-plans-to.html")]
link = ParagraphStyle("l", parent=body, fontSize=9, leading=12)

s = [Paragraph("Interesting Tech 07: India ke 10 desi chips — chip design asal me hota kaise hai?", h1),
     Paragraph("EasyRGPV  •  Interesting Tech (ECE)  •  Theory notes (Hinglish)", sub),
     Paragraph("Khabar (18 Dec 2026)", h2),
     bl([f"18 Dec 2026 ko New Delhi me Electronics &amp; IT minister Ashwini Vaishnaw ne <b>Semicon 2.0 ka Design Pillar</b> launch kiya.",
         f"Target: kam se kam <b>{TARGET_COS} companies aur startups</b> ko chip design me laana.",
         f"Duniya ke chip-design workforce me India ka hissa ~{SHARE_NOW} % hai; lakshya <b>{SHARE_2032} % (2032 tak)</b>.",
         f"Lakshya: {TOP5_YEARS} saal me kam se kam ek Indian fabless company duniya ki top 5 me.",
         f"{CHIPS_SHOWN} Indian-designed chips (DLI scheme se support wali companies) dikhaye gaye. Semicon 1.0 ke design results: {TAPEOUTS} designs tape-out ({TAPE_SCL} SCL Mohali me), {EDA_ORGS} sansthaon ne {EDA_HOURS_CR} crore ghante EDA tools use kiye, 4 saal me 1 lakh+ engineers trained ({TRAIN_TARGET:,} ke target ke against)."]),
     tbl(["Company", "Chip", "Node"], [[a, Paragraph(b_, cell), c] for a, b_, c in CHIPS], [32 * mm, 105 * mm, 22 * mm]),
     Paragraph("Kai chips prototype / sample stage par hain; production 2027 ke aas-paas bataya gaya hai.", sub),
     Paragraph("Technology: chip design ke 8 steps", h2),
     Image(f"{O}/flow_light.png", width=165 * mm, height=81 * mm),
     nl(["<b>Spec:</b> chip kya karegi, kitni power, speed, area, cost.",
         "<b>RTL:</b> Verilog/VHDL me register-transfer level logic (registers + unke beech ka logic).",
         "<b>Verification:</b> testbench, random tests, corner cases, formal proof — bug tape-out se pehle pakadna.",
         "<b>Synthesis:</b> RTL ko standard-cell library ke gates ki netlist me badalna, area/timing/power optimise karke.",
         "<b>Place &amp; Route:</b> gates ko silicon par rakhna, clock tree banana, metal layers se taar jodna.",
         "<b>Signoff:</b> static timing analysis (STA), power, design rules (DRC), layout vs schematic (LVS).",
         "<b>Tape-out:</b> final layout (GDSII/OASIS) foundry ko — iske masks bante hain.",
         "<b>Fab + test:</b> wafer par chips, phir cutting (die), packaging, testing."]),
     Paragraph("<b>Fabless model:</b> company steps 1–7 karti hai (design + IP), manufacturing foundry karti hai (jaise TSMC, GlobalFoundries; India me SCL Mohali). Qualcomm, Nvidia, AMD bhi fabless hain.", body),
     KeepTogether([Paragraph("Synthesis example", h2), Image(f"{O}/gates_light.png", width=165 * mm, height=81 * mm),
                   Paragraph(f"y = (a·b) + c. Seedha: AND2 (NAND2 4T + INV 2T) + OR2 (NOR2 4T + INV 2T) = <b>{T_NAIVE} transistors</b>, 4 stages. Smart: AOI21 (6T) deta hai NOT((a·b)+c), phir INV (2T) = <b>{T_OPT} transistors</b>, 2 stages → {SAVE * 100:.0f} % kam. Dono ka truth table 8/8 combinations me same.", body)]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph(f"Left: max clock = 1 / (logic depth × gate delay), example {GATE_PS} ps/gate. Right: 300 mm wafer par dies aur good dies vs die area (Poisson yield, D0 = {D0}/cm², example).", body)]),
     Paragraph("Calculation (example values)", h2),
     Paragraph(f"Timing: {DEPTH} gates × {GATE_PS} ps = {T_PATH_NS} ns → f<sub>max</sub> = 1/{T_PATH_NS} ns = <b>{F_MAX_GHZ} GHz</b>.", body),
     Paragraph(f"Exhaustive verification: 8-bit adder → 2<sup>16</sup> = 65,536 inputs → {SEC_8 * 1e6:.1f} µs (10<super>9</super> tests/s). 32-bit adder → 2<sup>64</sup> ≈ 1.84 × 10<super>19</super> → <b>{YRS_32:.0f} saal</b>.", body),
     Paragraph(f"Dies per wafer ≈ π(d/2)²/A − πd/√(2A): d = 300 mm, A = {A_EX} mm² → {DPW_EX:.0f}. Yield Y = e<super>−D0·A</super> = e<super>−0.1×1</super> = {Y_EX * 100:.1f} % → ~{GOOD_EX:.0f} good dies.", body),
     Paragraph(f"A = {A_BIG} mm²: {DPW_BIG:.0f} dies, Y = e<super>−0.4</super> = {Y_BIG * 100:.1f} % → ~{GOOD_BIG:.0f} good dies. Area 4× → good dies ~{GOOD_EX / GOOD_BIG:.0f}× kam.", body),
     Paragraph("Myths vs Sach", h2),
     bl(["<b>Myth:</b> India me fab nahi hui to chip desi nahi. <b>Sach:</b> design aur IP ownership sabse keemti hissa; fabless model duniya bhar me normal.",
         "<b>Myth:</b> 12 nm = transistor 12 nm ka. <b>Sach:</b> aaj ke node naam generation labels hain, kisi ek physical size ka naap nahi.",
         "<b>Myth:</b> chip design sirf hardware hai. <b>Sach:</b> Verilog, SystemVerilog, scripting, Python — kaam ka bada hissa code jaisa.",
         "<b>Myth:</b> launch = market me available. <b>Sach:</b> kai chips prototype stage par; production 2027 ke aas-paas."]),
     Paragraph("Aapke liye (ECE students)", h2),
     bl(["Roles: RTL design, design verification, physical design, DFT (design for test), analog/RF layout, STA.",
         "Base: Digital Electronics, CMOS (VLSI subject), Verilog, timing basics, thoda Python/Tcl.",
         "Free tools: Icarus Verilog (simulation), Yosys (synthesis), OpenROAD (place &amp; route).",
         "Project: 4-bit ALU Verilog me + testbench; Yosys se gate count; GitHub par daalo."]),
     KeepTogether([Paragraph("Viva / Quiz", h2),
     nl(["<b>Fabless company?</b> — Chip design karti hai, manufacturing foundry se karwaati hai.",
         "<b>RTL kya hai?</b> — Register Transfer Level: registers aur unke beech data ka flow, Verilog/VHDL me.",
         "<b>Synthesis?</b> — RTL → gate-level netlist (standard cells).",
         "<b>Tape-out?</b> — Final layout file foundry ko masks ke liye bhejna.",
         "<b>STA kya hai?</b> — Static timing analysis: har path ka delay check karna bina simulation ke.",
         f"<b>AOI21 me kitne transistor?</b> — 6 (CMOS).",
         f"<b>Path delay 0.8 ns → max clock?</b> — {F_MAX_GHZ} GHz.",
         "<b>Badi die me yield kyun girti hai?</b> — Zyada area par defect girne ka chance zyada (Y = e<super>−D0·A</super>).",
         "<b>Exhaustive testing kyun possible nahi?</b> — Inputs ke combinations 2<super>n</super> se badhte hain."])]),
     Paragraph("Sources", h2)] + [Paragraph(f'{t}<br/><font color="#1F6FD1">{u}</font>', link) for t, u in SRC] + [
     Paragraph("Note: khabar ke facts 21 Dec 2026 tak ki reports se hain. Timing, verification aur wafer calculations samjhane ke liye example values hain, kisi specific chip ke numbers nahi.", sub)]

SimpleDocTemplate(f"{O}/Tech07_Chip_Design_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Interesting Tech 07 - How a chip is designed").build(s)
print("ok")
