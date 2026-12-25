"""REFERENCE TOPIC for the shared engine — copy this file to start a new topic.
One file = data + checks + circuit + long video + Short + PDF. Narration sits next to each slide.
Run: OUT=/tmp/o python3 pipeline/engine/run.py pipeline/topics/example_ohms_law.py preview
"""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Example_Ohms_Law",
    tag="RGPV BT-104 LAB  •  EXPERIMENT 1  •  OHM'S LAW",
    stag="RGPV LAB • EXP 1",
    pdf_title="Experiment 1: Verification of Ohm's Law",
    pdf_sub="RGPV BT-104 Basic Electrical &amp; Electronics Engineering Lab  •  Theory notes",
)

# ---------- data (compute everything; never type a derived number by hand)
V = [2, 4, 6, 8, 10]
I_mA = [19.8, 40.1, 59.7, 80.3, 99.6]
R = [v / (i / 1000) for v, i in zip(V, I_mA)]
R_AVG = sum(R) / len(R)


def selfcheck():
    assert abs(R_AVG - 100) < 2, R_AVG
    assert all(98 < r < 102 for r in R)


# ---------- circuit: one function for video (dark), PDF (light), zooms and rings
SPOTS = {"ammeter": (300, 110, 55), "volt": (860, 300, 60), "r": (700, 300, 60)}


def draw(sc, label=True):
    L, T_, Rx, B = 200, 110, 700, 490
    sc.battery_v(L, T_, B, "DC 0–30 V")
    sc.wire((L, T_), (270, T_)); sc.meter(300, T_, "A"); sc.wire((330, T_), (450, T_))
    sc.resistor_h(450, 600, T_, "Rheostat"); sc.wire((600, T_), (Rx, T_))
    sc.wire((Rx, T_), (Rx, 220)); sc.resistor_v(Rx, 220, 380, "R 100 Ω", "acc", side="l"); sc.wire((Rx, 380), (Rx, B), (L, B))
    sc.wire((Rx, 200), (860, 200), (860, 270)); sc.meter(860, 300, "V"); sc.wire((860, 330), (860, 400), (Rx, 400))
    sc.dot(Rx, 200); sc.dot(Rx, 400)
    if label: sc.text(40, 535, "Ammeter in SERIES  •  Voltmeter in PARALLEL across R", 17, "meter")


def cimg(out, hl=None, zoom=False, light=False, label=True):
    tag = f"{hl}_{int(zoom)}_{int(light)}_{int(label)}"
    return schem.render(draw, f"{out}/circ_{tag}.png", SPOTS, hl=hl, zoom=zoom, light=light, label=label)


def graph(out, light=False, size=(8, 5.4)):
    p = MPL_LIGHT if light else MPL_DARK
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    ax.plot([0] + I_mA, [0] + V, color=p["acc"], lw=3); ax.scatter(I_mA, V, color=p["fg"], s=60, zorder=3)
    ax.set_xlabel("Current I (mA)"); ax.set_ylabel("Voltage V (volts)"); ax.set_title("V vs I: a straight line")
    ax.text(10, 8.5, f"Slope = V/I = R = {R_AVG:.1f} Ω", color=p["acc"], fontsize=13)
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


# ---------- long video (retention rules: result first, circuit within 20 s, scenes ≤ 20 s)
def long(v, out):
    v.free("Six volts in, fifty nine point seven milliamperes out. Every reading gives about one hundred ohms. "
           "By the end, you will have the full observation table, the graph, and the five viva answers examiners ask.", [
        Frame(texts=[T("6 V  →  59.7 mA", 70, 200, 96, "acc")], image=(cimg(out), 900, 300, 960)),
        Frame(texts=[T("6 V  →  59.7 mA", 70, 200, 96, "acc"), T(f"R = {R_AVG:.1f} Ω every time", 70, 340, 64, "fg")],
              image=(cimg(out), 900, 300, 960), weight=1.6)])
    v.focus("Here is the circuit. The ammeter goes in series, so the full current flows through it. "
            "The voltmeter goes in parallel, across the resistor. The rheostat lets us control the current.", "The Circuit", [
        (cimg(out, "ammeter"), "!Ammeter in SERIES"),
        (cimg(out, "volt"), "!Voltmeter in PARALLEL, across R"),
        (cimg(out, "r"), "Rheostat controls the current")])
    v.reveal("Aim: verify Ohm's law. You need a DC supply from zero to thirty volts, a DC ammeter, a DC voltmeter, "
             "a one hundred ohm resistor, a rheostat, and wires.", "Aim & Apparatus", [
        "!Aim: verify Ohm's law, V = I × R, with R constant",
        "DC supply 0–30 V  •  DC ammeter 0–200 mA  •  DC voltmeter 0–20 V",
        "Resistor 100 Ω  •  Rheostat  •  Connecting wires"], size=42)
    v.table("Here are the sample readings. At two volts, nineteen point eight milliamperes. At ten volts, ninety nine point six. "
            "Every row gives about one hundred ohms. Write your own lab readings in your file.",
            "Observation Table (sample readings)", ["S.No", "V (volt)", "I (mA)", "R = V/I (Ω)"],
            [[k + 1, V[k], I_mA[k], f"{R[k]:.1f}"] for k in range(5)], foot=f"Mean R = {R_AVG:.1f} Ω")
    v.image("Plot V on the Y axis and I on the X axis. You get a straight line through the origin. Its slope is the resistance.",
            "Graph: V vs I", graph(out), box=(260, 230, 1400))
    v.outro("If this helped with your practical file, subscribe. There is a new practical every day. "
            "Next up: KVL and KCL verification. The link is on screen.", "KVL & KCL Verification", "Two laws, one circuit")


# ---------- Short (25–40 s, payoff in the first 2 s, one idea, loops)
def short(v, out):
    v.free("Six volts in, fifty nine point seven milliamperes out.", [
        Frame(texts=[T("6 V → 59.7 mA", 540, 500, 110, "acc", "mm")], image=(cimg(out, label=False), 20, 820, 1040))])
    v.focus("The ammeter goes in series. The voltmeter, in parallel.", None, [
        (cimg(out, "ammeter", zoom=True), "!Ammeter → SERIES"), (cimg(out, "volt", zoom=True), "!Voltmeter → PARALLEL")], size=54)
    v.free("Divide them, and you get one hundred ohms. Full video and free PDF on the channel. Six volts in…", [
        Frame(texts=[T(f"R = {R_AVG:.0f} Ω", 540, 700, 150, "acc", "mm"), T("Ohm's law VERIFIED", 540, 900, 80, "grn", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "Aim"), ("p", "To verify Ohm's law by measuring current at different voltages across a fixed resistor."),
        ("h", "Apparatus"), ("bullets", ["DC regulated power supply (0–30 V)", "DC ammeter (0–200 mA)", "DC voltmeter (0–20 V)",
                                        "Resistor 100 Ω", "Rheostat", "Connecting wires"]),
        ("h", "Theory"), ("p", "At constant temperature, the current through a conductor is directly proportional to the voltage across it: "
                               "<b>V = I × R</b>. The V–I graph is a straight line through the origin whose slope equals R."),
        ("h", "Circuit Diagram"), ("image", cimg(out, light=True), 160, "Ammeter in series with R; voltmeter in parallel across R."),
        ("table", "Observation Table (sample readings)", ["S.No", "V (V)", "I (mA)", "R = V/I (Ω)"],
         [[k + 1, V[k], I_mA[k], f"{R[k]:.1f}"] for k in range(5)], None, "Sample values. Write your own lab readings in your file."),
        ("h", "Graph"), ("image", graph(out, light=True), 150),
        ("h", "Result"), ("p", f"The V–I graph is a straight line and R stays constant (mean {R_AVG:.1f} Ω), so Ohm's law is verified."),
        ("h", "Viva Questions"), ("qa", [("What is Ohm's law?", "At constant temperature, V = IR."),
                                        ("Why is the ammeter connected in series?", "Its resistance is very low, so the full current flows through it."),
                                        ("Why is the voltmeter connected in parallel?", "Its resistance is very high, so it draws almost no current.")]),
    ]
