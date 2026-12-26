"""Mini Project 05: Rain alarm (rain sensor plate + BC547 switch + 9 V active buzzer)."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Mini05_Rain_Alarm",
    tag="MINI PROJECTS  •  05  •  RAIN ALARM",
    stag="MINI PROJECT • 05",
    pdf_title="Mini Project 05: Rain Alarm with BC547",
    pdf_sub="EasyRGPV • Mini Projects • Theory notes",
)

# ---------- data (sample model: water between the plate tracks acts as a resistor R_w)
VB, VBE, R1, RPD, HFE, I_BZ = 9.0, 0.7, 1e3, 100e3, 200, 25e-3   # 9 V, 1 kΩ base, 100 kΩ pull-down, hFE≈200, buzzer ≈25 mA
I_PD = VBE / RPD                                                 # current lost in the pull-down when the transistor conducts


def ib(rw):                     # base current (A) for water resistance rw (Ω); 0 when dry
    if rw is None: return 0.0
    return max((VB - VBE) / (rw + R1) - I_PD, 0.0)


def state(rw):
    i = HFE * ib(rw)
    return "Silent" if i < 0.2 * I_BZ else ("Weak" if i < I_BZ else "LOUD")


IB_NEED = I_BZ / HFE                                       # 125 µA
R_TH = (VB - VBE) / (IB_NEED + I_PD) - R1                  # ≈ 62 kΩ: wetter than this → full sound
IB_SHORT = ib(0)                                           # plate fully shorted
CASES = [("Dry", None), ("Light mist", 500e3), ("Drizzle", 100e3), ("Rain", 47e3), ("Heavy rain", 10e3), ("Plate shorted", 0)]


def fmt_r(rw): return "∞ (open)" if rw is None else ("0" if rw == 0 else f"{rw / 1e3:.0f} kΩ")


ROWS = [[n, fmt_r(r), f"{ib(r) * 1e6:.0f}", f"{min(HFE * ib(r), I_BZ) * 1e3:.1f}", state(r)] for n, r in CASES]


def selfcheck():
    assert abs(IB_NEED - 125e-6) < 1e-9
    assert 55e3 < R_TH < 70e3, R_TH
    assert state(None) == "Silent" and state(500e3) == "Silent" and state(100e3) == "Weak" and state(47e3) == "LOUD"
    assert 8e-3 < IB_SHORT < 8.4e-3          # safe for BC547 thanks to 1 kΩ
    assert HFE * ib(R_TH) >= I_BZ * 0.999


# ---------- circuit
SPOTS = {"bat": (110, 280, 85), "plate": (330, 200, 95), "r1": (440, 330, 60), "pd": (520, 420, 65),
         "q": (600, 330, 85), "bz": (620, 185, 75)}
XN, YN = 330, 330


def draw(sc, wet=True, label=True):
    on = wet
    sc.wire((110, 70), (620, 70), color="red")
    sc.battery_v(110, 160, 400, "9 V"); sc.wire((110, 70), (110, 160)); sc.wire((110, 400), (110, 470)); sc.gnd(110, 470)
    # rain plate: two interleaved combs between +9 V and node N
    sc.wire((330, 70), (330, 120)); sc.wire((330, 280), (330, YN))
    d = sc.d; c = sc.c("acc" if on else "fg"); w = max(2, sc.lw - 2)
    d.rectangle([*sc.P(250, 120), *sc.P(410, 280)], outline=sc.c("mut"), width=w)
    d.line([*sc.P(265, 132), *sc.P(395, 132)], fill=c, width=w); d.line([*sc.P(265, 268), *sc.P(395, 268)], fill=c, width=w)
    d.line([*sc.P(330, 120), *sc.P(330, 132)], fill=c, width=w); d.line([*sc.P(330, 268), *sc.P(330, 280)], fill=c, width=w)
    for k, x in enumerate(range(270, 400, 22)):
        if k % 2 == 0: d.line([*sc.P(x, 132), *sc.P(x, 240)], fill=c, width=w)
        else: d.line([*sc.P(x, 160), *sc.P(x, 268)], fill=c, width=w)
    if on:
        for (x, y) in ((288, 175), (322, 215), (360, 190), (305, 250), (378, 235)):
            X, Y = sc.P(x, y); r = sc.s(8); d.ellipse([X - r, Y - r, X + r, Y + r], fill=sc.c("meter"))
    sc.text(420, 150, "Rain sensor", 14, "acc" if on else "fg"); sc.text(420, 172, "plate", 14, "acc" if on else "fg")
    sc.text(420, 250, "WET" if on else "DRY", 16, "meter" if on else "mut", "lm", "Bold")
    # base resistor, pull-down, transistor
    sc.dot(XN, YN); sc.resistor_h(XN, 480, YN, "1 kΩ"); sc.wire((480, YN), (565, YN)); sc.dot(520, YN)
    sc.wire((520, YN), (520, 360)); sc.resistor_v(520, 360, 460, "100 kΩ", side="l"); sc.gnd(520, 460)
    (xc, yc), (xe, ye) = sc.npn(565, YN, "BC547")
    sc.wire((xe, ye), (xe, 470)); sc.gnd(xe, 470)
    sc.wire((620, 70), (620, 110)); sc.buzzer(620, 110, yc + 20, on=on); sc.wire((620, yc + 20), (xc, yc + 20), (xc, yc))
    if label:
        r = 47e3 if on else None
        sc.text(30, 530, f"{'Wet plate ≈ 47 kΩ' if on else 'Dry plate = open'}:  I_B = {ib(r) * 1e6:.0f} µA  →  buzzer "
                + ("ON" if on else "OFF"), 17, "acc" if on else "meter")


def cimg(out, hl=None, zoom=False, light=False, label=True, wet=True):
    tag = f"{hl}_{int(zoom)}_{int(light)}_{int(label)}_{int(wet)}"
    return schem.render(draw, f"{out}/circ_{tag}.png", SPOTS, hl=hl, zoom=zoom, light=light, label=label, wet=wet)


def graph(out, light=False, size=(11, 5)):
    p = MPL_LIGHT if light else MPL_DARK
    rw = np.logspace(3, 6.3, 300); ic = [min(HFE * ib(r), I_BZ) * 1e3 for r in rw]
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    ax.semilogx(rw / 1e3, ic, color=p["line"], lw=3, label="Buzzer current (mA)")
    ax.axhline(I_BZ * 1e3, color=p["acc"], lw=2, ls="--", label="Full sound ≈ 25 mA")
    ax.axvline(R_TH / 1e3, color=p["red"], lw=1.5, ls=":")
    ax.text(1.3, 12, f"left of the red line\n(< {R_TH / 1e3:.0f} kΩ) → LOUD", color=p["red"], fontsize=13)
    ax.set_xlabel("Water resistance across the plate (kΩ, log scale)"); ax.set_ylabel("Buzzer current (mA)"); ax.set_ylim(0, 30)
    ax.legend(facecolor=p["bg"], labelcolor=p["fg"], edgecolor=p["fg"], loc="upper right")
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


# ---------- long video
def long(v, out):
    v.free("A few drops of rain on this plate, and the buzzer starts beeping. Dry it, and it goes quiet. One transistor, two resistors, no code. "
           "By the end, you will know why each part is there, the exact base current, and the viva answers.", [
        Frame(texts=[T("Dry plate → silent", 70, 200, 72, "fg")], image=(cimg(out, wet=False), 820, 320, 1060)),
        Frame(texts=[T("Rain drops → BEEP!", 70, 200, 76, "acc"), T("1 transistor • no code", 70, 320, 56, "fg")],
              image=(cimg(out), 820, 320, 1060), weight=1.4)])
    v.focus("The sensor plate has two tracks that do not touch. When it is dry, no current flows. Rain water bridges the tracks, "
            "and it behaves like a resistor of a few tens of kilo ohms. Now a small current flows from the nine volt battery towards the transistor.",
            "The Sensor Plate", [
        (cimg(out, "plate", wet=False), "!Dry: two tracks, not touching → open circuit"),
        (cimg(out, "plate"), "!Wet: water bridges the tracks → acts like ≈ 47 kΩ"),
        (cimg(out, "bat"), "9 V battery pushes a small current through the water")])
    v.focus(f"That current passes through the one kilo ohm resistor into the base of the B C five four seven. The transistor works as a switch. "
            f"A tiny base current, about {ib(47e3) * 1e6:.0f} microamperes, lets a much bigger collector current flow, so the buzzer gets enough current and beeps. "
            "The hundred kilo ohm resistor keeps the base at zero volts when the plate is dry.", "The Switch", [
        (cimg(out, "r1"), f"!1 kΩ limits base current (shorted plate → {IB_SHORT * 1e3:.1f} mA, safe)"),
        (cimg(out, "q"), f"!BC547 switch: I_C = hFE × I_B ≈ 200 × {ib(47e3) * 1e6:.0f} µA"),
        (cimg(out, "bz"), "Buzzer in the collector: needs ≈ 25 mA for full sound"),
        (cimg(out, "pd"), "!100 kΩ pull-down: base stays at 0 V when dry → no false beeps")])
    v.reveal("You need a rain sensor plate, or two tinned copper tracks on a small P C B, one B C five four seven transistor, "
             "a one kilo ohm and a hundred kilo ohm resistor, a nine volt active buzzer, and a nine volt battery with a clip.",
             "Components (≈ ₹70)", ["Rain sensor plate (or 2 interleaved copper tracks on a PCB)", "BC547 NPN transistor",
                                    "Resistors: 1 kΩ, 100 kΩ", "!9 V active buzzer (has its own oscillator)",
                                    "9 V battery + clip  •  breadboard + wires"], size=38)
    v.table("These are sample values from a simple model, with a gain of two hundred. A light mist gives too little current. In drizzle the buzzer is weak. "
            "Once the water resistance drops below about sixty two kilo ohms, the transistor saturates and the buzzer is loud.",
            "Plate condition vs Buzzer (sample values)", ["Plate", "R_water", "I_B (µA)", "I_buzzer (mA)", "Sound"], ROWS,
            foot=f"Full sound needs I_B ≥ 25 mA / 200 = {IB_NEED * 1e6:.0f} µA  →  R_water ≤ {R_TH / 1e3:.0f} kΩ")
    v.image("The blue curve is the buzzer current. As the plate gets wetter, from right to left, the current rises until it hits the twenty five milliampere line. "
            "Everything left of the red line beeps at full volume.", "Wetter plate → more current", graph(out), box=(140, 210, 1640))
    v.reveal(f"The calculation. The base needs twenty five milliamperes divided by two hundred, that is one hundred twenty five microamperes. "
             f"Add the seven microamperes lost in the pull-down. Eight point three volts divided by that current gives about sixty three kilo ohms in total, "
             f"so the water must be below about sixty two kilo ohms.", "Calculation", [
        f"I_B needed = I_C / hFE = 25 mA / 200 = {IB_NEED * 1e6:.0f} µA", f"Pull-down takes 0.7 V / 100 kΩ = {I_PD * 1e6:.0f} µA",
        f"R_water + 1 kΩ = (9 − 0.7) / {(IB_NEED + I_PD) * 1e6:.0f} µA = {(R_TH + R1) / 1e3:.0f} kΩ",
        f"!Result: buzzer is loud when R_water < {R_TH / 1e3:.0f} kΩ"], size=36)
    v.reveal("Common mistakes. Leaving out the one kilo ohm resistor: if the plate gets shorted, the transistor burns. Wrong B C five four seven pins: "
             "with the flat side facing you, it is collector, base, emitter. A passive buzzer, which stays silent on plain D C. "
             "And a plate left wet for days, which corrodes because of electrolysis.", "Common Mistakes", [
        "!No 1 kΩ base resistor → shorted plate burns the transistor", "BC547 pins (flat side facing you): C – B – E",
        "Passive buzzer used: it needs an AC signal, so it stays silent", "Plate corrodes with DC (electrolysis): use tinned tracks, dry it"], size=36)
    v.reveal("Viva questions. Why use a transistor? The plate current is too small to drive the buzzer, so the transistor amplifies it. "
             "Why the one kilo ohm? It limits the base current. Why the hundred kilo ohm? It keeps the transistor off when dry. "
             "Does pure distilled water work? Hardly, because it has very few ions. Rain water carries dissolved salts.", "Viva Questions", [
        "Q1. Why a transistor? → plate current is µA, buzzer needs mA", "Q2. Why 1 kΩ at the base? → limits I_B, protects the transistor",
        "Q3. Why 100 kΩ pull-down? → keeps the base at 0 V when dry", "Q4. Region of operation? → cut-off (dry) / saturation (wet)",
        "!Q5. Distilled water? → poor conductor: few ions"], size=34)
    v.outro("If this rain alarm helped your mini project, subscribe for a new working circuit every day. Next up: a clap switch, "
            "where one clap turns a light on and the next turns it off. The link is on screen.", "Clap Switch", "Clap once: ON. Clap again: OFF")


# ---------- Short
def short(v, out):
    v.free("Three drops of water, and this alarm screams. One transistor, no code.", [
        Frame(texts=[T("3 drops →", 540, 330, 110, "fg", "mm"), T("BEEP!", 540, 480, 140, "acc", "mm")],
              image=(cimg(out, label=False), 20, 760, 1040))])
    v.focus("Water joins the two tracks. A tiny current reaches the base. The B C five four seven switches the buzzer on.", None, [
        (cimg(out, "plate", zoom=True, label=False), "!Water joins the tracks"), (cimg(out, "r1", zoom=True, label=False), "!Tiny current to the base"),
        (cimg(out, "q", zoom=True, label=False), "!BC547 switches the buzzer ON")], size=52)
    v.free(f"Just {IB_NEED * 1e6:.0f} microamperes in, twenty five milliamperes out. Full circuit and free PDF on the channel. Three drops of water…", [
        Frame(texts=[T(f"{IB_NEED * 1e6:.0f} µA in", 540, 600, 120, "acc", "mm"), T("25 mA out", 540, 780, 120, "fg", "mm"),
                     T("gain ≈ 200", 540, 940, 70, "mut", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "Aim"), ("p", "To build a rain alarm that sounds a buzzer when rain water falls on a sensor plate, using one BC547 transistor as a switch."),
        ("h", "Components"), ("bullets", ["Rain sensor plate (two interleaved copper tracks)", "BC547 NPN transistor", "Resistors: 1 kΩ, 100 kΩ",
                                         "9 V active buzzer", "9 V battery with clip, breadboard, wires"]),
        ("h", "Working"), ("p", "When the plate is dry, its two tracks are not connected, so no base current flows and the transistor is in <b>cut-off</b>; "
                                "the 100 kΩ pull-down holds the base at 0 V. Rain water bridges the tracks and acts as a resistance R<sub>w</sub> of a few tens of kΩ. "
                                "Current flows from +9 V through R<sub>w</sub> and the 1 kΩ resistor into the base. The BC547 then conducts: "
                                "I<sub>C</sub> = h<sub>FE</sub> × I<sub>B</sub>. When I<sub>B</sub> is large enough, the transistor <b>saturates</b> and the buzzer gets its full current."),
        ("h", "Circuit Diagram"), ("image", cimg(out, light=True), 170, None),
        ("table", "Plate condition vs Buzzer (sample values, simple model)", ["Plate", "R_water", "I_B (µA)", "I_buzzer (mA)", "Sound"], ROWS, None,
         f"Model: hFE = 200, V_BE = 0.7 V, buzzer needs ≈25 mA. Real water resistance depends on plate size, track gap and how dirty the rain water is."),
        ("h", "Graph"), ("image", graph(out, light=True), 165),
        ("h", "Calculations"), ("bullets", [f"I_B needed = 25 mA / 200 = {IB_NEED * 1e6:.0f} µA", f"Pull-down current = 0.7 V / 100 kΩ = {I_PD * 1e6:.0f} µA",
                                           f"Threshold: R_w = (9 − 0.7) / ({IB_NEED * 1e6:.0f} + {I_PD * 1e6:.0f}) µA − 1 kΩ ≈ {R_TH / 1e3:.0f} kΩ",
                                           f"Worst case (plate shorted): I_B = 8.3 V / 1 kΩ ≈ {IB_SHORT * 1e3:.1f} mA (safe for BC547)"]),
        ("h", "Precautions"), ("bullets", ["Never omit the 1 kΩ base resistor.", "Check BC547 pins: flat side facing you, C–B–E from left.",
                                          "Use an active buzzer (it beeps on plain DC).", "Keep the plate tinned and dry it after use to slow corrosion."]),
        ("h", "Viva Questions"), ("qa", [("Why is a transistor needed?", "The plate passes only microamperes; the transistor amplifies it to drive a ~25 mA buzzer."),
                                        ("What does the 1 kΩ resistor do?", "It limits base current so a shorted plate cannot damage the transistor."),
                                        ("Why use a 100 kΩ pull-down?", "It keeps the base at 0 V when dry, preventing false beeps from moisture or noise."),
                                        ("In which regions does the transistor work?", "Cut-off when dry, saturation when wet: it acts as a switch."),
                                        ("Does distilled water trigger it?", "Barely: pure water has very few ions. Rain water has dissolved salts and dust.")]),
    ]
