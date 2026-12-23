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
DK = (20, 30, 50)
circuit(f"{O}/qlc_light.png", fg=DK, accent=(200, 70, 10), bg=(255, 255, 255, 255), meter=(31, 111, 209), mode="lc", label=False)
circuit(f"{O}/qjj_light.png", fg=DK, accent=(200, 70, 10), bg=(255, 255, 255, 255), meter=(31, 111, 209), mode="jj", label=False)
fridge(f"{O}/fridge_light.png", fg=DK, accent=(200, 70, 10), meter=(31, 111, 209))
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

S = [("Business Today – India's first homegrown quantum chip debuts in Andhra today: why it's a big deal (21 Dec 2026)", "https://www.businesstoday.in/india/story/indias-first-homegrown-quantum-chip-debuts-in-andhra-today-why-its-a-big-deal-574595-2026-12-21"),
     ("Business Standard – India's quantum leap gets a Made-in-Amaravati tag as first chip debuts (20 Dec 2026)", "https://www.business-standard.com/technology/tech-news/india-s-first-homegrown-quantum-chip-to-debut-in-amaravati-on-monday-126122000471_1.html"),
     ("The Hans India – India unveils first homegrown quantum chip in Amaravati: why it matters (21 Dec 2026)", "https://www.thehansindia.com/tech/india-unveils-first-homegrown-quantum-chip-in-amaravati-why-it-matters-1154132"),
     ("Indian Defence News – Andhra Pradesh unveils India's first indigenous 10-qubit quantum chip (22 Dec 2026)", "https://www.indiandefensenews.in/2026/12/andhra-pradesh-unveils-indias-first.html"),
     ("DST – National Quantum Mission (NQM)", "https://dst.gov.in/national-quantum-mission-nqm")]
def L(t, u): return Paragraph(f'{t}: <link href="{u}" color="blue">{u}</link>', body)

s = [Paragraph("Interesting Tech 10: India's First Quantum Chip – How Does a Superconducting Qubit Work?", h1),
     Paragraph("EasyRGPV  •  Interesting Tech: Electronics, IT &amp; CSE  •  Theory notes", sub),
     Paragraph("The news (21 Dec 2026)", h2),
     bl(["On 21 December 2026, at the Quantum Leap Day event in Vijayawada hosted by Amaravati Quantum Valley, a <b>10-qubit superconducting quantum processor</b> was handed to Andhra Pradesh Chief Minister N Chandrababu Naidu. It is described as India's first indigenously designed and packaged quantum processor.",
         "It was developed by <b>Srsti Quantum</b> and <b>SRM Institute of Science and Technology (SRMIST)</b>. A homegrown quantum control system and power systems were also shown, and cryogenic wiring made in Amaravati was flagged off for export.",
         "Reports describe it as an experimental achievement, not yet a powerful computer: its usefulness depends on error correction, stability, precise control and scaling.",
         f"Context: India's National Quantum Mission (₹{NQM_CRORE:,.2f} crore, 2023-24 to 2030-31) targets quantum computers with {NQM_QUBITS[0]}–{NQM_QUBITS[1]} physical qubits in eight years."]),
     Paragraph("Bit vs qubit", h2),
     bl(["A classical bit is exactly 0 or 1.",
         "A qubit's state is α|0⟩ + β|1⟩, where α and β are complex numbers with |α|² + |β|² = 1. Measuring it gives 0 with probability |α|² and 1 with probability |β|², and the state then becomes the result.",
         f"Example: with |α|² = {P0}, {SHOTS} measurements gave {COUNT0} zeros and {COUNT1} ones in our simulation (close to 700 : 300).",
         f"n qubits need 2<super>n</super> complex amplitudes to describe on a normal computer. At 16 bytes each: 10 qubits → {amps(10):,} numbers ({human_bytes(mem_bytes(10))}), 20 → {amps(20):,} ({human_bytes(mem_bytes(20))}), 50 → {amps(50):,} ({human_bytes(mem_bytes(50))})."]),
     Paragraph("How a superconducting qubit is built", h2),
     bl([f"<b>Start: an LC circuit.</b> A capacitor and an inductor on the chip oscillate at f = 1/(2π√LC). With L = 10 nH and C = 100 fF, f = {F_Q / 1e9:.2f} GHz (microwave). In quantum terms its energy levels are equally spaced by hf.",
         "<b>Problem:</b> with equal steps, a microwave pulse that drives 0 → 1 also drives 1 → 2, 2 → 3 …, so you cannot keep the circuit in just two states.",
         f"<b>Josephson junction:</b> two superconducting aluminium layers separated by a very thin aluminium-oxide barrier. Electron pairs tunnel through it, and it behaves like a <b>non-linear inductor</b>. The levels become unequal (typical transmon: f<sub>01</sub> ≈ {F_Q / 1e9:.2f} GHz, f<sub>12</sub> ≈ {(F_Q + ANH) / 1e9:.2f} GHz), so a pulse at f<sub>01</sub> addresses only the lowest two levels = |0⟩ and |1⟩. This design is called a transmon.",
         "<b>Control:</b> a microwave pulse at f<sub>01</sub> rotates the qubit's state. A π/2 pulse makes a 50 : 50 superposition; a π pulse (twice as long) flips 0 → 1.",
         "<b>Readout:</b> the qubit is coupled to a microwave resonator whose frequency shifts slightly depending on whether the qubit is 0 or 1; a weak probe signal is amplified and measured."]),
     KeepTogether([Paragraph("Diagram: LC oscillator vs transmon qubit", h2), Image(f"{O}/qlc_light.png", width=150 * mm, height=76.4 * mm), Image(f"{O}/qjj_light.png", width=150 * mm, height=76.4 * mm)]),
     Paragraph("Why millikelvin temperature?", h2),
     bl([f"Energy of one qubit step: E = hf = 6.626 × 10<super>−34</super> × {F_Q:.3g} = <b>{E_Q:.3g} J</b>.",
         f"At room temperature (300 K) the thermal energy kT = {KT_ROOM:.3g} J is about <b>{RATIO_ROOM:.0f} times</b> larger, so heat randomly kicks the qubit between levels.",
         f"At 10 mK, hf/kT = {X_FRIDGE:.2f}. The chance of a heat-driven jump ≈ e<super>−{X_FRIDGE:.1f}</super> ≈ <b>{P_EXC_FRIDGE:.1e}</b>, about 1 in {ONE_IN / 1e9:.0f} billion.",
         f"Even outer space (2.7 K) is too warm: there the two levels would be almost equally populated (≈ 48 % error chance).",
         f"Aluminium is superconducting only below about {TC_AL} K. Superconductivity removes resistance, so the oscillation is not damped."]),
     KeepTogether([Paragraph("Dilution refrigerator and cryogenic wiring", h2), Image(f"{O}/fridge_light.png", width=150 * mm, height=76.4 * mm),
                   Paragraph("A dilution refrigerator cools in stages (300 K → 50 K → 4 K → 0.7 K → 0.1 K → about 10 mK). Coaxial cryogenic wires carry control pulses down and readout signals up; amplifiers sit at the 4 K stage. The wiring must carry microwaves while letting in almost no heat.", body)]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph("Left: thermal error chance of a 5 GHz qubit against temperature; only near 10 mK does it become negligible. Right: memory needed to store 2<super>n</super> amplitudes; 10 qubits fit in 16 KB, 50 qubits need about 18 PB.", body)]),
     Paragraph("Errors and error correction (typical values)", h2),
     Paragraph(f"A typical superconducting qubit keeps its state for about {T_COH * 1e6:.0f} µs, and one gate takes about {T_GATE * 1e9:.0f} ns, so roughly {T_COH * 1e6:.0f} µs / {T_GATE * 1e9:.0f} ns = <b>{OPS:,} operations</b> are possible before noise dominates. Quantum error correction spreads one reliable (logical) qubit over many physical qubits, which is why targets are given in physical qubits. (These are typical published values for transmon qubits, not figures announced for this chip.)", body),
     Paragraph("Myths vs Facts", h2),
     bl(["<b>Myth:</b> a quantum computer tries every answer at once and picks the best. <b>Fact:</b> a measurement returns one result; quantum algorithms use interference so that wrong answers cancel and the right one becomes likely.",
         f"<b>Myth:</b> this 10-qubit chip can break bank or internet encryption. <b>Fact:</b> 10 qubits = {amps(10):,} amplitudes ({human_bytes(mem_bytes(10))}); a laptop can simulate it. It is a first step.",
         "<b>Myth:</b> quantum computers will replace laptops. <b>Fact:</b> they are special machines for certain problems (simulation of molecules, some optimisation and search), controlled by normal computers."]),
     Paragraph("What it means for students", h2),
     bl(["Most of a quantum computer is electronics around a tiny chip: microwave and RF design, low-noise cryogenic amplifiers, cryogenic wiring, FPGA-based control, precise power supplies, packaging.",
         "CSE/IT: quantum algorithms, simulators and the software stack that compiles programs into microwave pulses."]),
     Paragraph("Quick quiz", h2),
     Paragraph(f"How many complex amplitudes describe {QUIZ_N} qubits? <b>Answer:</b> 2<super>{QUIZ_N}</super> = {amps(QUIZ_N):,} (about {human_bytes(mem_bytes(QUIZ_N))} at 16 bytes each).", body),
     KeepTogether([Paragraph("Viva / interview questions", h2),
     nl(["<b>What is a qubit?</b> — A two-level quantum system whose state can be a superposition α|0⟩ + β|1⟩.",
         "<b>What is a Josephson junction?</b> — Two superconductors separated by a thin insulator; it acts as a non-linear inductor.",
         "<b>Why can't a plain LC circuit be a qubit?</b> — Its energy levels are equally spaced, so pulses cannot address only two levels.",
         "<b>Why are superconducting qubits cooled to millikelvin?</b> — So that kT is much smaller than hf (about 24 times at 10 mK for 5 GHz) and the material is superconducting.",
         "<b>How is a qubit controlled?</b> — With microwave pulses at its transition frequency; pulse length and phase set the rotation.",
         "<b>What is decoherence?</b> — The loss of the quantum state because of noise and coupling to the environment.",
         "<b>Why do 50 qubits need about 18 PB to simulate?</b> — 2<super>50</super> amplitudes × 16 bytes ≈ 1.8 × 10<super>16</super> bytes."])]),
     Paragraph("Sources", h2)] + [L(t, u) for t, u in S]

SimpleDocTemplate(f"{O}/Tech10_Quantum_Chip_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Interesting Tech 10 - India's First Quantum Chip").build(s)
print("ok")
