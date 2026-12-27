"""Trending Tech 16 [ECE]: India's semiconductor exports jump ~7x (H1 FY27) → how a memory chip is assembled & tested (ATMP / OSAT)."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Tech16_Chip_Exports_ATMP",
    tag="TRENDING TECH  •  16  •  ECE  •  CHIP ASSEMBLY & TEST",
    stag="TRENDING TECH • 16",
    pdf_title="Trending Tech 16: India's Chip Exports Jump 7x — How Is a Memory Chip Packaged and Tested?",
    pdf_sub="EasyRGPV • Trending Tech (ECE) • Explainer notes",
)

# ---------- news data (Apr–Sep 2026 vs Apr–Sep 2025, US$ million; Dataquest 26 Dec 2026, Lapaas Voice 17 Dec 2026)
TOT_27, TOT_26 = 989.7, 133.6
MEM_27, MEM_26 = 562.4, 23.1
SSD_27, SSD_26 = 260.5, 14.6
DEST = [("Malaysia", 390.8), ("Singapore", 102.4), ("Hong Kong", 25.2)]
ELEC_27 = 31970.0                                   # all electronics exports, +44 %
X_TOT, X_MEM = TOT_27 / TOT_26, MEM_27 / MEM_26     # 7.4x, 24.3x
MEM_SHARE = MEM_27 / TOT_27 * 100                   # 57 %
SEMI_SHARE = TOT_27 / ELEC_27 * 100                 # 3.1 %


# ---------- engineering toy model: why every die is tested BEFORE stacking (known good die)
def stack_yield(p, n): return p ** n


P_DIE = 0.99
YROWS = [[f"{n}", f"{stack_yield(P_DIE, n) * 100:.1f} %", f"{(1 - stack_yield(P_DIE, n)) * 100:.1f} %"] for n in (1, 4, 8, 16)]


def selfcheck():
    assert 7.3 < X_TOT < 7.5 and 24 < X_MEM < 24.5
    assert 56 < MEM_SHARE < 57.5 and 3.0 < SEMI_SHARE < 3.2
    assert sum(v for _, v in DEST) < MEM_27                     # top 3 destinations are part of memory exports
    assert abs(stack_yield(0.99, 16) - 0.8515) < 1e-3 and abs(stack_yield(0.99, 8) - 0.9227) < 1e-3
    assert [r[1] for r in YROWS][0] == "99.0 %"


# ---------- block diagram: the snake from wafer to shipped chip
STEPS = [("fab", "Wafer fab", "made abroad"), ("probe", "Wafer test", "probe every die"), ("dice", "Thin + dice", "grind + saw"),
         ("stack", "Die attach", "stack good dies"), ("bond", "Wire bond", "die pads → package"), ("mould", "Mould + mark", "epoxy + laser"),
         ("test", "Final test", "hot & cold"), ("ship", "Ship", "mostly Malaysia")]
POS = {"fab": (30, 80), "probe": (300, 80), "dice": (570, 80), "stack": (840, 80),
       "bond": (840, 330), "mould": (570, 330), "test": (300, 330), "ship": (30, 330)}
SPOTS = {k: (x + 105, y + 60, 125) for k, (x, y) in POS.items()}


def draw(sc, hl_step=None, label=True):
    india = {"probe", "dice", "stack", "bond", "mould", "test"}
    for x in range(285, 1065, 26): sc.wire((x, 60), (x + 13, 60), color="acc"); sc.wire((x, 470), (x + 13, 470), color="acc")
    sc.text(560, 40, "India ATMP (e.g. Micron Sanand): Assembly • Test • Mark • Pack", 14, "acc", "mm", "Bold")
    for k, name, sub in STEPS:
        x, y = POS[k]
        c = "red" if k == hl_step else ("fg" if k in india else "mut")
        sc.box(x, y, 210, 120, name, color=c, sub=sub)
    for a, b in (("fab", "probe"), ("probe", "dice"), ("dice", "stack")):
        sc.arrow((POS[a][0] + 210, 140), (POS[b][0], 140), "fg")
    sc.arrow((945, 200), (945, 330), "fg")
    for a, b in (("bond", "mould"), ("mould", "test"), ("test", "ship")):
        sc.arrow((POS[a][0], 390), (POS[b][0] + 210, 390), "fg")
    if label:
        sc.text(30, 535, "Silicon is made abroad; India turns wafers into tested, packaged chips", 17, "meter")


def cimg(out, hl=None, zoom=False, light=False, label=True):
    return schem.render(draw, f"{out}/blk_{hl}_{int(zoom)}_{int(light)}_{int(label)}.png", SPOTS, hl=hl, zoom=zoom, light=light,
                        label=label, hl_step=hl)


def graph(out, light=False, size=(11, 5)):
    p = MPL_LIGHT if light else MPL_DARK
    cats = ["All chip exports", "Memory ICs", "SSD / storage"]; a = [TOT_26, MEM_26, SSD_26]; b = [TOT_27, MEM_27, SSD_27]
    x = np.arange(3); fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    ax.bar(x - 0.2, a, 0.38, color=p["fg"], alpha=0.5, label="Apr–Sep 2025"); ax.bar(x + 0.2, b, 0.38, color=p["acc"], label="Apr–Sep 2026")
    for i in range(3):
        ax.text(x[i] - 0.2, a[i] + 15, f"{a[i]:.0f}", ha="center", color=p["fg"], fontsize=12)
        ax.text(x[i] + 0.2, b[i] + 15, f"{b[i]:.0f}", ha="center", color=p["acc"], fontsize=13, fontweight="bold")
    ax.set_xticks(x); ax.set_xticklabels(cats); ax.set_ylabel("US$ million"); ax.set_ylim(0, 1120)
    ax.legend(facecolor=p["bg"], labelcolor=p["fg"], edgecolor=p["fg"], loc="upper right")
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


# ---------- long video
def long(v, out):
    v.free("India's chip exports jumped about seven times in six months, to nearly one billion dollars. But India did not suddenly start making silicon. "
           "By the end you will know what these factories really do, step by step, and why every single chip is tested.", [
        Frame(texts=[T("$134 M → $990 M", 70, 200, 72, "acc"), T("chip exports, 6 months", 70, 310, 46, "mut")], image=(cimg(out), 820, 320, 1060)),
        Frame(texts=[T("≈ 7.4 ×", 70, 200, 110, "red"), T("but not from Indian fabs", 70, 350, 46, "fg")], image=(cimg(out, "fab"), 820, 320, 1060), weight=1.2)])
    v.reveal(f"The news. From April to September this year, semiconductor exports were about nine hundred ninety million dollars, against about one hundred thirty four million a year earlier. "
             f"Memory chips alone went from twenty three million to five hundred sixty two million, more than half the total.", "The News (Dec 2026)", [
        f"!Apr–Sep 2026: ${TOT_27:.1f} M  vs  ${TOT_26:.1f} M  → ×{X_TOT:.1f}", f"Memory ICs: ${MEM_26} M → ${MEM_27} M  (×{X_MEM:.0f}, {MEM_SHARE:.0f} % of total)",
        f"SSD / storage: ${SSD_26} M → ${SSD_27} M", "Top buyers of memory: Malaysia $390.8 M, Singapore $102.4 M",
        "!Plants assemble & test chips — wafers are made abroad"], size=33)
    v.focus("A chip starts as a wafer from a fab abroad. In India, the first job is wafer test: needle probes touch every die and check it before anything else is spent on it. "
            "Then the wafer is ground thin and sawn into separate dies.", "Wafer → Dies", [
        (cimg(out, "fab"), "!Wafer fab (abroad): billions of transistors per die"), (cimg(out, "probe"), "Probe card touches every die → bad ones marked"),
        (cimg(out, "dice"), "!Back-grind thin, then saw into dies")])
    v.focus("Good dies are glued onto the package base. Memory chips often stack many dies, one on top of another. Then wires thinner than a hair join each die's pads to the package. "
            "Finally the stack is sealed in black epoxy and laser marked.", "Assembly", [
        (cimg(out, "stack"), "!Die attach: stack only known-good dies"), (cimg(out, "bond"), "Wire bond: pads → package pins, thinner than a hair"),
        (cimg(out, "mould"), "Mould in epoxy + laser mark")])
    v.focus("The last step is final test. Testers write and read memory patterns at hot and cold temperatures, sort chips by speed, and reject the weak ones. "
            "Only then are they packed and shipped, mostly to Malaysia and Singapore, where they go into modules and products.", "Final Test → Ship", [
        (cimg(out, "test"), "!Final test: write/read patterns, hot & cold, speed bins"), (cimg(out, "ship"), "Ship to Malaysia, Singapore, Hong Kong…")])
    v.table("Why test before stacking? Suppose each die is ninety nine percent good. Stack sixteen untested dies, and the whole package is good only eighty five percent of the time. "
            "One bad die wastes fifteen good ones. That is why every die is tested first.", "Why Test Every Die (example: 99 % good dies)",
            ["Dies in stack", "Package good", "Package scrapped"], YROWS, foot="Package yield = p^n  •  0.99^16 = 85.1 %  →  test first = 'known good die'")
    v.image("Here are the numbers side by side. The grey bars are last year, the yellow bars this year. Memory is the big jump, from twenty three to five hundred sixty two million dollars.",
            "Exports: Apr–Sep 2025 vs 2026 (US$ M)", graph(out), box=(140, 210, 1640))
    v.reveal("Myths and facts. Myth: India now makes chips from sand. Fact: these plants assemble, package and test wafers made abroad. "
             f"Myth: chips are now a big share of electronics exports. Fact: about three percent of thirty two billion dollars. Still, assembly and test is a real, skilled step.",
             "Myths vs Facts", [
        "Myth: India fabs the silicon now  →  Fact: assembly + test (ATMP)", f"Myth: chips lead electronics exports  →  Fact: ≈ {SEMI_SHARE:.0f} % of $31.97 B",
        "Myth: packaging is just a box  →  Fact: bonding, moulding, testing at µm scale", "!Jobs: test, process, equipment & reliability engineers"], size=33)
    v.reveal("Quick quiz. One: what does A T M P stand for? Assembly, test, marking and packaging. Two: with ninety nine percent good dies, what is the yield of an eight die stack? "
             "Point nine nine to the power eight, about ninety two percent. Three: which step uses needle probes? Wafer test.", "Quick Quiz", [
        "Q1. ATMP = ? → Assembly, Test, Marking, Packaging", f"Q2. 8-die stack at 99 %? → 0.99^8 = {stack_yield(0.99, 8) * 100:.1f} %",
        "Q3. Needle probes are used in? → wafer test", "!Q4. Is this chip fabrication? → No, wafers come from fabs abroad"], size=34)
    v.outro("If you want tech news explained like an engineer, subscribe, there is a new explainer every day. Next up: a night lamp that turns on when you switch off the light, "
            "and turns itself off after four minutes. The link is on screen.", "Auto-Off Night Lamp", "LDR + 555: light OFF → glow 4 min")


# ---------- Short
def short(v, out):
    v.free("India's chip exports jumped seven times. But these factories don't make silicon. Here's what they do.", [
        Frame(texts=[T("chip exports ×7.4", 540, 330, 100, "acc", "mm"), T("no silicon made?", 540, 480, 90, "fg", "mm")],
              image=(cimg(out, label=False), 20, 760, 1040))])
    v.focus("The wafers come from fabs abroad. Here, every die is probed, the wafer is cut, good dies are stacked, wired with gold or copper threads thinner than a hair, sealed in epoxy, and tested again, hot and cold.",
            None, [(cimg(out, "fab", zoom=True, label=False), "!wafer: abroad"), (cimg(out, "stack", zoom=True, label=False), "!India: stack"),
                   (cimg(out, "bond", zoom=True, label=False), "!wire bond"), (cimg(out, "test", zoom=True, label=False), "!final test")], size=52)
    v.free("That's assembly and test. Full video and free PDF on the channel. So, made in India?", [
        Frame(texts=[T("assembled +", 540, 600, 110, "fg", "mm"), T("tested in India", 540, 760, 100, "acc", "mm"), T("✓", 540, 930, 140, "grn", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "The News"), ("p", f"India's exports of semiconductors and related products were about <b>US${TOT_27} million</b> in April–September 2026, against about US${TOT_26} million "
                                 f"a year earlier (×{X_TOT:.1f}). Memory ICs rose from US${MEM_26} M to US${MEM_27} M and solid-state storage from US${SSD_26} M to US${SSD_27} M. "
                                 "The largest buyers of memory ICs were Malaysia (US$390.8 M), Singapore (US$102.4 M) and Hong Kong (US$25.2 M). "
                                 "Reports stress that the figure is <b>not</b> the value of chips fabricated in India: plants such as Micron's in Sanand (commercial production from "
                                 "28 Feb 2026), Kaynes Semicon and CG Semi assemble, package and test chips."),
        ("h", "From Wafer to Chip"), ("image", cimg(out, light=True), 170, None),
        ("bullets", ["<b>Wafer fab</b> (front end, abroad): transistors and wiring are built on a silicon wafer, hundreds of dies per wafer.",
                     "<b>Wafer test / probe</b>: a probe card touches every die's pads; failing dies are marked so no more money is spent on them.",
                     "<b>Back-grind and dicing</b>: the wafer is thinned and sawn into individual dies.",
                     "<b>Die attach and stacking</b>: good dies are bonded to the substrate; memory packages often stack several dies.",
                     "<b>Wire bonding</b>: fine wires, thinner than a hair, join die pads to the package; some chips use flip-chip bumps instead.",
                     "<b>Moulding and marking</b>: epoxy protects the dies; a laser marks part number and lot.",
                     "<b>Final test</b>: automatic testers write/read patterns at different temperatures and sort chips into speed grades."]),
        ("table", "Why test before stacking (example, 99 % good dies)", ["Dies in stack", "Package good", "Package scrapped"], YROWS, None,
         "Package yield = p^n. Testing each die first ('known good die') stops one bad die from wasting a whole stack."),
        ("h", "Graph"), ("image", graph(out, light=True), 165),
        ("h", "Key Numbers"), ("bullets", [f"Growth: {TOT_27} / {TOT_26} = ×{X_TOT:.2f}; memory {MEM_27} / {MEM_26} = ×{X_MEM:.1f}",
                                          f"Memory share of the basket: {MEM_27} / {TOT_27} = {MEM_SHARE:.1f} %",
                                          f"Share of all electronics exports (US$31.97 B, +44 %): {SEMI_SHARE:.1f} %",
                                          f"Stack yield: 0.99^8 = {stack_yield(0.99, 8) * 100:.1f} %, 0.99^16 = {stack_yield(0.99, 16) * 100:.1f} %"]),
        ("h", "What It Means for Students"), ("bullets", ["ATMP/OSAT plants need test, process, equipment, reliability and quality engineers.",
                                                         "Useful subjects: semiconductor devices, digital electronics (memory testing), materials, measurement and instrumentation.",
                                                         "Fabrication (front end) is a separate, much costlier step; India's first fabs are still being built."]),
        ("h", "Quick Quiz"), ("qa", [("What does ATMP stand for?", "Assembly, Testing, Marking and Packaging."),
                                    ("What is a 'known good die'?", "A die tested and passed before it is assembled or stacked."),
                                    ("Yield of an 8-die stack with 99 % good dies?", f"0.99^8 = {stack_yield(0.99, 8) * 100:.1f} %."),
                                    ("Are these exports chips fabricated in India?", "No — wafers are fabricated abroad; India assembles, packages and tests them.")]),
        ("h", "Sources"), ("bullets", ["Dataquest, 'India semiconductor exports near $1 billion…', 26 Dec 2026",
                                      "Lapaas Voice, 'India semiconductor exports near 1 billion in first half of FY27', 17 Dec 2026",
                                      "ThePrint (PTI), 'Micron to scale up assembly and testing of semiconductors at India unit…', 17 Sep 2026"]),
    ]
