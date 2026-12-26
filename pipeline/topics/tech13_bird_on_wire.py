"""Interesting Tech 13 (ECE, evergreen backup): why a bird on an 11 kV line doesn't get a shock.
No trend news used. Physics only: aluminium resistivity 2.82e-8 Ω·m, 50 mm² ACSR-class conductor (11 kV feeders),
illustrative bird body resistance 1 kΩ and capacitance ~10 pF (labelled as estimates), ~1 mA perception threshold.
"""
import math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Tech13_Bird_On_Wire",
    tag="INTERESTING TECH  •  13  •  BIRDS ON POWER LINES",
    stag="INTERESTING TECH • 13",
    pdf_title="Why Don't Birds on Power Lines Get a Shock?",
    pdf_sub="EasyRGPV • Interesting Tech (ECE) • Theory notes",
)

# ---------- data
RHO, AREA, GAP, I_LINE = 2.82e-8, 50e-6, 0.04, 200.0      # Al Ω·m, 50 mm², feet 4 cm apart, 200 A load current
R_BIRD, C_BIRD, F = 1e3, 10e-12, 50                         # illustrative bird body 1 kΩ, ~10 pF to ground, 50 Hz
V_LL = 11e3; V_PH = V_LL / math.sqrt(3)                     # 11 kV line-to-line → 6.35 kV to ground
R_PER_M = RHO / AREA                                        # 5.64e-4 Ω/m
R_FEET = R_PER_M * GAP                                      # 22.6 µΩ
V_FEET = I_LINE * R_FEET                                    # 4.5 mV
I_BIRD = V_FEET / R_BIRD                                    # 4.5 µA
I_CAP = V_PH * 2 * math.pi * F * C_BIRD                     # ≈ 20 µA (charging current through the air)
I_FEEL = 1e-3                                               # ~1 mA: humans just feel it
I_POLE = V_PH / R_BIRD                                      # ≈ 6 A: fatal
I_SHARE = I_LINE * R_FEET / (R_FEET + R_BIRD)               # current divider, same as I_BIRD


def selfcheck():
    assert abs(R_PER_M - 5.64e-4) < 1e-6
    assert 4e-3 < V_FEET < 5e-3 and 4e-6 < I_BIRD < 5e-6
    assert abs(I_SHARE - I_BIRD) / I_BIRD < 1e-6
    assert 6300 < V_PH < 6400 and 6 < I_POLE < 7
    assert 15e-6 < I_CAP < 25e-6 and I_BIRD < I_CAP < I_FEEL < I_POLE


def uA(x): return f"{x * 1e6:.1f} µA"


# ---------- circuit
SPOTS = {"feet": (500, 200, 110), "bird": (500, 115, 90), "wire": (250, 200, 80), "pole": (850, 330, 110)}


def draw(sc, case="safe", label=True):
    danger = case == "danger"
    sc.text(40, 200, "11 kV line", 16, "red", "lm", "Bold")
    sc.wire((150, 200), (400, 200), color="red")
    if danger: sc.hop(600, 1060, 200, 900, color="red")
    else: sc.wire((600, 200), (1060, 200), color="red")
    sc.resistor_h(400, 600, 200, None, color="red"); sc.text(500, 238, f"wire between feet ≈ {R_FEET * 1e6:.0f} µΩ", 14, "red", "mm")
    for x in (400, 600): sc.dot(x, 200, "red")
    # bird = resistor across its feet
    sc.wire((400, 200), (400, 115), color="acc"); sc.wire((600, 200), (600, 115), color="acc")
    sc.resistor_h(420, 580, 115, None, color="acc"); sc.wire((400, 115), (420, 115), color="acc"); sc.wire((580, 115), (600, 115), color="acc")
    sc.text(500, 75, "Bird ≈ 1 kΩ", 16, "acc", "mm", "Bold")
    for j in range(3): sc.arrow((180 + j * 70, 175), (230 + j * 70, 175), "meter")
    sc.text(230, 150, f"{I_LINE:.0f} A flows in the wire", 14, "meter", "mm")
    # pole / ground
    sc.text(900, 262, "insulator", 12, "mut", "mm"); sc.box(860, 290, 80, 190, "Pole", "mut", "earth"); sc.gnd(900, 480)
    if danger:
        sc.wire((600, 115), (900, 115), (900, 290), color="red"); sc.text(760, 95, "wing touches the pole", 15, "red", "mm", "Bold")
        sc.text(30, 530, f"Wing on pole: {V_PH / 1e3:.2f} kV across the bird →  ≈ {I_POLE:.1f} A  →  fatal", 17, "red")
    elif label:
        sc.text(30, 530, f"Both feet on one wire: only {V_FEET * 1e3:.1f} mV across the bird →  {uA(I_BIRD)}  →  safe", 17, "grn")


def cimg(out, hl=None, zoom=False, light=False, label=True, case="safe"):
    tag = f"{hl}_{int(zoom)}_{int(light)}_{int(label)}_{case}"
    return schem.render(draw, f"{out}/circ_{tag}.png", SPOTS, hl=hl, zoom=zoom, light=light, label=label, case=case)


BARS = [("Bird, both feet\non one wire", I_BIRD), ("Charging current\n(through the air)", I_CAP),
        ("A human just\nfeels it", I_FEEL), ("Bird touching\nthe pole", I_POLE)]


def graph(out, light=False, size=(11, 5)):
    p = MPL_LIGHT if light else MPL_DARK
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    names = [b[0] for b in BARS]; vals = [b[1] * 1e6 for b in BARS]
    cols = [p["line"], p["line"], p["acc"], p["red"]]
    ax.barh(names, vals, color=cols); ax.set_xscale("log"); ax.invert_yaxis()
    for i, v in enumerate(vals):
        ax.text(v * 1.4, i, (f"{v:,.1f} µA" if v < 10 else f"{v:,.0f} µA") if v < 1e5 else f"{v / 1e6:.1f} A", va="center", color=p["fg"], fontsize=13)
    ax.set_xlim(1, 1e8); ax.set_xlabel("Current through the body (µA, log scale)")
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


# ---------- long video
def long(v, out):
    v.free("Eleven thousand volts under its feet, and this bird is perfectly fine. But if one wing touches the pole, it dies instantly. "
           "By the end, you will be able to calculate exactly how much current goes through the bird, and why your kite string can kill you.", [
        Frame(texts=[T("11,000 V → bird is fine", 70, 200, 70, "grn")], image=(cimg(out), 820, 320, 1060)),
        Frame(texts=[T("One wing on the pole → dead", 70, 200, 70, "red"), T("Same line. Different path.", 70, 320, 54, "fg")],
              image=(cimg(out, case="danger"), 820, 320, 1060), weight=1.4)])
    v.focus("Here is the key idea. Current does not flow because of high voltage. It flows because of a voltage difference between two points. "
            "Both feet of the bird sit on the same wire, so both feet are at almost the same voltage, about six thousand three hundred volts to earth.",
            "Voltage Difference, Not Voltage", [
        (cimg(out, "wire"), "!Current needs a DIFFERENCE between two points"),
        (cimg(out, "feet"), f"!Both feet ≈ same voltage ({V_PH / 1e3:.2f} kV to earth)"),
        (cimg(out, "bird"), "Bird's body sits in parallel with 4 cm of wire")])
    v.reveal(f"Let's calculate. An aluminium wire of fifty square millimetres has about zero point five six milliohms per metre. "
             f"Four centimetres between the feet is only about twenty three micro ohms. With two hundred amperes in the line, "
             f"the voltage between the feet is just four point five millivolts. Through a one kilo ohm bird, that is about four point five microamperes.",
             "The Calculation", [
        f"R per metre = ρ / A = 2.82×10⁻⁸ / 50×10⁻⁶ = {R_PER_M * 1e3:.2f} mΩ/m", f"R between feet (4 cm) = {R_FEET * 1e6:.1f} µΩ",
        f"V between feet = 200 A × {R_FEET * 1e6:.1f} µΩ = {V_FEET * 1e3:.1f} mV", f"!Bird current = {V_FEET * 1e3:.1f} mV / 1 kΩ ≈ {uA(I_BIRD)}"], size=36)
    v.focus("It is a current divider. The wire is about twenty three micro ohms, the bird about one kilo ohm. "
            "Almost all two hundred amperes take the wire, because it is forty million times easier. "
            "Now let one wing touch the earthed pole. The bird now bridges six thousand three hundred volts. That is several amperes, and it is fatal.",
            "Safe Path vs Deadly Path", [
        (cimg(out, "feet"), "!Current divider: wire 23 µΩ vs bird 1 kΩ"),
        (cimg(out, "bird"), f"Bird's share = 200 A × 23 µΩ / 1 kΩ ≈ {uA(I_BIRD)}"),
        (cimg(out, "pole", case="danger"), f"!Wing on pole: {V_PH / 1e3:.2f} kV → ≈ {I_POLE:.0f} A → fatal")])
    v.image("Compare the currents on a log scale. The bird on one wire gets about four microamperes. Even the tiny charging current through the air "
            "is only about twenty microamperes. A human just starts to feel one milliampere. Touching the pole gives millions of times more.",
            "How big is each current?", graph(out), box=(140, 210, 1640))
    v.reveal("This is also how line workers repair live lines. They wear a conductive suit and are bonded to the wire, so their whole body "
             "is at the same voltage as the line. There is no difference, so no current flows through them, just like the bird.", "Same Trick, Used by Linemen", [
        "Live-line (bare-hand) work: worker bonded to the conductor", "!Conductive suit = whole body at line voltage", "No voltage difference across the body → no current",
        "But: insulated from earth and from the other phases"], size=38)
    v.reveal("Common myths. Birds have rubber feet: no, their feet conduct. The bird is too small to matter: no, it is the path that matters. "
             "Big birds like eagles and peacocks die because their wings can touch two wires at once. And kite strings with metal or wet manja "
             "can carry current to you. Never touch a fallen wire. Call the electricity board.", "Myths & Safety", [
        "Myth: birds have rubber feet → their feet conduct", "Myth: small means safe → the PATH decides", "Big birds die: wingspan touches two wires / wire + pole",
        "!Metal or wet manja on a line can shock you", "!Never touch a fallen wire: call the electricity board"], size=36)
    v.reveal("Interview and viva questions. Why is the bird safe? Both feet are at the same potential. What decides the current? The voltage difference "
             "and the resistance of the path. Why do squirrels cause power cuts? They bridge a live part and earth in substations.", "Viva / Interview Questions", [
        "Q1. Why is the bird safe? → no potential difference between its feet", "Q2. What decides body current? → V difference ÷ path resistance",
        "Q3. Which law gives the bird's share? → current divider (KCL + Ohm's law)", "Q4. Line-to-earth voltage of 11 kV? → 11 / √3 ≈ 6.35 kV",
        "!Q5. Squirrels & power cuts? → they bridge live and earth"], size=34)
    v.outro("If you like knowing the electronics behind everyday things, subscribe. New explainers every day. Next up: a clap switch, "
            "one clap for on, one for off. The link is on screen.", "Clap Switch", "Clap once: ON. Clap again: OFF")


# ---------- Short
def short(v, out):
    v.free(f"Eleven thousand volts, and this bird feels only four point five millivolts.", [
        Frame(texts=[T("11,000 V line", 540, 330, 100, "red", "mm"), T(f"Bird feels {V_FEET * 1e3:.1f} mV", 540, 480, 90, "grn", "mm")],
              image=(cimg(out, label=False), 20, 760, 1040))])
    v.focus("Both feet are on the same wire, so they are at the same voltage. No difference, no current. But one wing on the pole, and it is over.", None, [
        (cimg(out, "feet", zoom=True, label=False), "!Same wire = same voltage"), (cimg(out, "bird", zoom=True, label=False), "!No difference → no current"),
        (cimg(out, "pole", case="danger", label=False), "!Wing on pole → fatal")], size=52)
    v.free("Current needs a difference, not just high voltage. Full calculation and free PDF on the channel. Eleven thousand volts…", [
        Frame(texts=[T("Current needs a", 540, 650, 90, "fg", "mm"), T("DIFFERENCE", 540, 800, 130, "acc", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "The Question"), ("p", "Birds sit on 11 kV lines every day without harm, yet the same line can kill a person or a bird that touches a pole. Why?"),
        ("h", "Key Idea"), ("p", "Current flows through a body only when there is a <b>potential difference</b> across it. Both feet of a bird are on the same conductor, "
                                 f"so they are at almost the same potential (≈ {V_PH / 1e3:.2f} kV to earth). The tiny difference between them comes only from the wire's own resistance."),
        ("h", "Circuit Model"), ("image", cimg(out, light=True), 170, None),
        ("h", "Calculation"), ("bullets", [f"Aluminium: ρ = 2.82×10⁻⁸ Ω·m, A = 50 mm² → R = {R_PER_M * 1e3:.2f} mΩ per metre",
                                          f"Feet 4 cm apart → R_wire = {R_FEET * 1e6:.1f} µΩ", f"Line current 200 A → V between feet = {V_FEET * 1e3:.1f} mV",
                                          f"Bird ≈ 1 kΩ (illustrative) → I_bird ≈ {uA(I_BIRD)} (current divider)",
                                          f"Charging current through the air (≈10 pF, 50 Hz): ≈ {uA(I_CAP)}",
                                          f"Wing touching an earthed pole: {V_PH / 1e3:.2f} kV / 1 kΩ ≈ {I_POLE:.1f} A → fatal"]),
        ("table", "Current through the body (estimates)", ["Situation", "Current"], [[n.replace("\n", " "), uA(c) if c < 0.1 else f"{c:.1f} A"] for n, c in BARS], None,
         "Body resistance and capacitance are rough illustrative values; the comparison, not the exact number, is the point."),
        ("h", "Graph"), ("image", graph(out, light=True), 165),
        ("h", "Where the Same Idea Is Used"), ("bullets", ["Live-line (bare-hand) work: the lineman is bonded to the conductor in a conductive suit, so no voltage appears across the body.",
                                                          "Equipotential bonding in buildings keeps metal parts at the same potential."]),
        ("h", "Safety"), ("bullets", ["Never fly kites with metallic or wet manja near power lines.", "Never touch a fallen or sagging wire; keep away and call the electricity board.",
                                      "Big birds die when their wingspan bridges two conductors or a conductor and a pole."]),
        ("h", "Viva / Interview Questions"), ("qa", [("Why doesn't the bird get a shock?", "There is almost no potential difference between its feet."),
                                                    ("What decides the current through a body?", "The voltage difference across it divided by the path resistance."),
                                                    ("Line-to-earth voltage of an 11 kV three-phase line?", "11 kV / √3 ≈ 6.35 kV."),
                                                    ("How do linemen work on live lines safely?", "They are bonded to the line, so their body is at line potential, and insulated from earth."),
                                                    ("Why do squirrels cause outages?", "They bridge a live part and earth, creating a fault.")]),
    ]
