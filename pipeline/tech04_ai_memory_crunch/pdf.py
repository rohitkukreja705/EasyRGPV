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
circuit(f"{O}/circuit_light.png", fg=(20, 30, 50), accent=(200, 110, 0), bg=(255, 255, 255, 255), meter_c=(31, 111, 209), red=(200, 40, 40), green=(20, 140, 70), fill=(248, 249, 252, 255))
graph(f"{O}/graph_light.png", dark=False)
dram_cell(f"{O}/cell_light.png", fg=(20, 30, 50), accent=(200, 110, 0), blue=(31, 111, 209), scale=1.5)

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





SRC = [("OpenAI and Anthropic Confirm Internet Cryptography Weaknesses Found During AI Model Testing — The Hacker News, 5 Dec 2026", "https://thehackernews.com/2026/12/openai-and-anthropic-confirm.html"),
       ("AI models found flaws in internet cryptography, OpenAI and Anthropic confirmed — Help Net Security, 7 Dec 2026 (updated 9 Dec)", "https://www.helpnetsecurity.com/2026/12/07/openai-anthropic-ai-models-cryptography-flaws/"),
       ("Anthropic, OpenAI confirm flaws in cryptography securing the internet — BleepingComputer, Dec 2026", "https://www.bleepingcomputer.com/news/security/anthropic-openai-confirm-flaws-in-cryptography-securing-the-internet/"),
       ("CERT-In asks organisations to start moving to quantum-safe encryption — Communications Today, 7 Dec 2026", "https://www.communicationstoday.co.in/cert-in-asks-organisations-to-start-moving-to-quantum-safe-encryption/"),
       ("Are Indian companies ready for quantum threats? CERT-In issues critical warning — DQ India, 7 Dec 2026", "https://www.dqindia.com/cybersecurity/cert-in-ai-quantum-cryptography-warning-india-12873902"),
       ("RFC 10024: Post-Quantum Traditional (PQ/T) Hybrid Key Agreement Mechanisms for TLS 1.3 — IETF, Aug 2026", "https://www.rfc-editor.org/rfc/rfc10024.html")]
link = ParagraphStyle("l", parent=body, fontSize=9, leading=12)

SRC = [("Business Standard (16 Dec 2026): Consumer electronics in 2026 — how rising hardware costs reshaped the market", "https://www.business-standard.com/technology/tech-news/consumer-electronics-in-2026-how-rising-hardware-costs-reshaped-the-market-126121600885_1.html"),
       ("BW Businessworld (15 Dec 2026): Memory chip crunch set to pressure India's electronics industry in 2027", "https://www.businessworld.in/article/memory-chip-crunch-set-to-pressure-india-s-electronics-industry-in-2027-638291"),
       ("Communications Today (10 Dec 2026): India's 2026 smartphone weak market likely to continue into 2027", "https://www.communicationstoday.co.in/indias-2026-smartphone-weak-market-likely-to-continue-into-2027/"),
       ("Inc42 (17 Dec 2026): Nothing joins smartphone price hike wave", "https://inc42.com/buzz/nothing-joins-smartphone-price-hike-wave-raises-rates-by-%E2%82%B92000/"),
       ("Tom's Hardware (25 Aug 2026): Micron says the silicon gap between HBM and DDR5 is widening", "https://www.tomshardware.com/tech-industry/semiconductors/micron-says-the-silicon-gap-between-hbm-and-ddr5-is-widening-with-every-generation"),
       ("Guru3D: Micron — HBM memory consumes 3 times the wafer space", "https://www.guru3d.com/story/micron-hbm-memory-consumes-3-times-the-wafer-space/")]
s = [Paragraph("Interesting Tech 04 (ECE): Phone mehenga kyu? AI aur memory chips — DRAM, NAND, HBM", h1),
     Paragraph("EasyRGPV  •  Electronics, IT &amp; CSE explained  •  Theory notes (Hinglish)  •  Trend: Dec 2026", sub),
     Paragraph("Khabar (news peg)", h2),
     bl(["AI data centres ki high-bandwidth memory (HBM) demand ki wajah se memory companies ne capacity HBM aur server memory ki taraf modi; phone, laptop, TV wali conventional DRAM aur NAND ki supply tight hui aur daam kai guna badhe (Business Standard 16 Dec 2026, BW Businessworld 15 Dec 2026).",
         f"India me Jul–Sep 2026 smartphone shipments {Q3_DROP_RANGE[0]}–{Q3_DROP_RANGE[1]} % gire; IDC ke hisaab se −{Q3_DROP_IDC} % (Business Standard, Communications Today 10 Dec 2026).",
         f"Rs 20,000 se saste phones ki shipments {SUB20K_DROP} % giri (Counterpoint). Samsung, OnePlus samet kai brands ne existing phones ke daam badhaye (Business Standard, Inc42 17 Dec 2026).",
         f"Smart TV ke daam Oct 2025 → Oct 2026 me +{TV_PRICE_UP} % (Techarc, 1,097 products ka study; Business Standard, BW Businessworld).",
         "Analysts (TrendForce, IDC) ke anumaan me 2027 me bhi DRAM supply tight / memory daam ooche rahenge."]),
     Paragraph("1. Memory ke do type", h2),
     tbl(["", "DRAM (RAM)", "NAND flash (storage)"],
         [[Paragraph(c, cell) for c in r] for r in [["Kaam", "chal rahi app ka data, CPU ka working space", "OS, apps, photos — permanent"],
          ["Power off", "data mit jaata hai (volatile)", "data safe (non-volatile)"],
          ["Cell", "1 transistor + 1 capacitor (1T1C)", "charge-trap transistor"],
          ["Speed", "nanoseconds, bahut fast", "DRAM se slow"],
          ["Phone me", "8–12 GB LPDDR5X", "128–512 GB UFS"]]], [30 * mm, 70 * mm, 70 * mm]),
     KeepTogether([Paragraph("2. DRAM aur NAND cell kaise kaam karte hain", h2),
     Image(f"{O}/cell_light.png", width=120 * mm, height=81.3 * mm),
     bl(["<b>DRAM:</b> word line transistor (darwaza) ko ON karti hai, bit line se capacitor charge hota hai (1) ya khaali (0). Padhte waqt chhota sa charge bit line par aata hai, sense amplifier use pehchaanta hai.",
         f"<b>Refresh:</b> capacitor ka charge leak hota hai, isliye har cell ko {REFRESH_MS} ms ke andar dobara likha jaata hai. 8 GB = 8 × 2³⁰ × 8 = {CELLS:,} cells → ~{REFRESH_PER_S:.2e} cell-refresh per second (row-by-row hota hai).",
         f"<b>NAND:</b> gate aur channel ke beech charge-trap layer me electrons qaid hote hain; insulation ki wajah se bina power ke bhi wahi rehte hain. Charge ke level se bit pehchaana jaata hai: TLC = 3 bit/cell = {TLC_LEVELS} levels, QLC = 4 bit/cell = {QLC_LEVELS} levels."])]),
     KeepTogether([Paragraph("3. Phone RAM vs AI ki HBM (diagram)", h2),
     Image(f"{O}/circuit_light.png", width=165 * mm, height=90 * mm),
     bl([f"<b>Phone:</b> LPDDR5X, 64-bit bus, 8533 MT/s → {BW_PHONE:.1f} GB/s.",
         f"<b>HBM:</b> kai DRAM dies ek ke upar ek (Micron HBM4: {HBM4_HIGH}-high, {HBM4_STACK_GB} GB = {DIE_GB:.0f} GB per die), TSV (through-silicon via) se jude, base die ke upar, silicon interposer par GPU ke bilkul paas. JEDEC HBM4: 2048-bit interface, 8 Gb/s per pin → {BW_HBM4:.0f} GB/s per stack (~{BW_RATIO:.0f}× phone).",
         "<b>Memory wall:</b> AI model ke arabon weights har output ke liye memory se compute tak aate hain; bandwidth kam ho to GPU idle rehta hai. Isliye AI chips ko HBM chahiye.",
         f"<b>Wafer cost:</b> Micron ke mutabik same capacity ke liye HBM3E ko DDR5 se ~{HBM_WAFER_X}× wafer area lagta hai (bade dies, TSV area, stack yield) — aur yeh gap har generation me badh raha hai."])]),
     Paragraph("4. Supply ka hisaab (simple example, market data nahi)", h2),
     Paragraph(f"Factory 100 wafer → 100 unit normal DRAM. {TOY_SHIFT} wafer HBM ko diye: normal DRAM = 100 − {TOY_SHIFT} = <b>{TOY_NORMAL:.0f}</b> unit ({TOY_NORMAL_DROP:.0f} % kam); HBM = {TOY_SHIFT} ÷ {HBM_WAFER_X} = <b>{TOY_HBM:.0f}</b> unit; total GB = {TOY_TOTAL:.0f} ({TOY_TOTAL_DROP:.0f} % kam). Demand same aur supply kam → daam badhte hain; nayi fab banane me saalon lagte hain.", body),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph("Left: upar wala simple example. Right: India 2026 — Jul–Sep shipments (IDC), Rs 20k se saste phones (Counterpoint), smart TV daam (Techarc).", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"Phone bandwidth = 8533 × 10⁶ × 64 ÷ 8 = <b>{BW_PHONE:.1f} GB/s</b>", body),
     Paragraph(f"HBM4 stack = 8 × 10⁹ × 2048 ÷ 8 = <b>{BW_HBM4:.0f} GB/s</b>;  ratio = {BW_HBM4:.0f} ÷ {BW_PHONE:.1f} ≈ <b>{BW_RATIO:.0f}×</b>", body),
     Paragraph(f"DRAM cells in 8 GB = {CELLS:,};  refresh rate = {CELLS:,} ÷ 0.064 s ≈ <b>{REFRESH_PER_S:.2e} /s</b>", body),
     Paragraph(f"HBM4 die = {HBM4_STACK_GB} GB ÷ {HBM4_HIGH} = <b>{DIE_GB:.0f} GB</b> (24 Gb) per die", body),
     Paragraph("Myths vs Sach", h2),
     bl(["<b>Myth:</b> brands sirf lalach me daam badha rahe. <b>Sach:</b> RAM + storage phone ke bade cost parts hain aur unki keemat kai guna hui.",
         "<b>Myth:</b> AI sirf software hai. <b>Sach:</b> AI hardware ki demand ne memory factories ka production plan badal diya.",
         "<b>Myth:</b> zyada RAM = hamesha behtar phone. <b>Sach:</b> normal use me 8 GB kaafi; processor, software updates, battery bhi dekho.",
         "<b>Myth:</b> agle mahine sab sasta. <b>Sach:</b> analysts 2027 me bhi supply tight bata rahe hain."]),
     Paragraph("Students ke liye", h2),
     bl(["Device kharidne se pehle apni RAM/storage zaroorat socho — bade variant ka extra daam ab zyada hai.",
         "VLSI/ECE topics jo news me hain: DRAM 1T1C cell, sense amplifier, refresh, NAND charge trap, MLC/TLC/QLC, 3D packaging (TSV, interposer).",
         "Career: memory design &amp; test, advanced packaging (OSAT), semiconductor supply chain."]),
     KeepTogether([Paragraph("Viva / Quiz", h2),
     nl(["<b>DRAM cell kis se bana hai?</b> — 1 transistor + 1 capacitor.",
         f"<b>DRAM ko refresh kyun?</b> — capacitor leak karta hai; har cell {REFRESH_MS} ms ke andar refresh.",
         "<b>DRAM volatile aur NAND non-volatile kyun?</b> — DRAM ka charge power ke bina leak ho jaata hai; NAND me electrons insulated charge trap me qaid rehte hain.",
         f"<b>TLC NAND me kitne charge levels?</b> — 2³ = {TLC_LEVELS}.",
         "<b>HBM kya hai?</b> — TSV se jude stacked DRAM dies, bahut chaudi (1024/2048-bit) bus ke saath, GPU ke paas interposer par.",
         "<b>TSV kya hai?</b> — silicon die ke aar-paar banaya vertical connection.",
         "<b>Memory wall?</b> — compute ki speed memory bandwidth se aage nikal jaana.",
         "<b>HBM ki demand se phone RAM mehngi kyun?</b> — same fabs; HBM ko per GB ~3× wafer area, capacity AI ki taraf gayi."])]),
     Paragraph("Sources", h2),
     bl([f'{t} — <link href="{u}" color="blue">{u}</link>' for t, u in SRC])]

SimpleDocTemplate(f"{O}/Tech04_AI_Memory_Crunch_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Interesting Tech 04 - AI and memory chips (DRAM, NAND, HBM)").build(s)
print("ok")
