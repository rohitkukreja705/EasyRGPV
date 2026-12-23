from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import math

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

def kfont(size, bold=True):   # DejaVu has the ket bracket ⟩ that Inter lacks
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans" + ("-Bold" if bold else "") + ".ttf", size)

# ---- News (21 Dec 2026): India's first indigenously designed & packaged 10-qubit superconducting quantum processor,
#      by Srsti Quantum + SRM Institute of Science and Technology, unveiled at Quantum Leap Day, Vijayawada (Amaravati Quantum Valley).
#      Sources: Business Today 21 Dec, Business Standard 20 Dec, Hans India 21 Dec, Indian Defence News 22 Dec 2026; DST (NQM).
N_QUBITS = 10
NQM_CRORE = 6003.65                       # National Quantum Mission outlay, 2023-24 to 2030-31 (DST)
NQM_QUBITS = (50, 1000)                   # target: 50-1000 physical qubits in 8 years

# ---- Physics (teaching values; TYPICAL for superconducting transmon qubits, not figures published for this chip)
h, kB = 6.62607015e-34, 1.380649e-23
L_Q, C_Q = 10e-9, 100e-15                 # 10 nH, 100 fF  -> about 5 GHz
F_Q = 1 / (2 * math.pi * math.sqrt(L_Q * C_Q))
E_Q = h * F_Q                             # energy of one step |0> -> |1>
T_ROOM, T_FRIDGE, T_SPACE = 300.0, 0.010, 2.7
KT_ROOM, KT_FRIDGE = kB * T_ROOM, kB * T_FRIDGE
RATIO_ROOM = KT_ROOM / E_Q                # heat energy / qubit step at room temperature
X_FRIDGE = E_Q / KT_FRIDGE                # hf / kT at 10 mK
P_EXC_FRIDGE = math.exp(-X_FRIDGE)        # Boltzmann factor: chance of a heat-driven jump to |1>
P_EXC_ROOM = math.exp(-E_Q / KT_ROOM)
ONE_IN = 1 / P_EXC_FRIDGE
TC_AL = 1.2                               # aluminium becomes superconducting below about 1.2 K
ANH = -250e6                              # typical transmon anharmonicity (f12 - f01)
T_COH, T_GATE = 100e-6, 50e-9             # typical coherence time and gate time
OPS = round(T_COH / T_GATE)

# ---- State size: n qubits need 2^n complex amplitudes to describe on a normal computer (16 bytes each, complex128)
def amps(n): return 2 ** n
def mem_bytes(n): return 16 * 2 ** n
QUIZ_N = 20

# ---- Measurement example: qubit prepared with P(0) = 0.7, measured 1000 times (seeded so the numbers are fixed)
P0 = 0.7; SHOTS = 1000
_rng = np.random.default_rng(21)
COUNT0 = int((_rng.random(SHOTS) < P0).sum()); COUNT1 = SHOTS - COUNT0


def human_bytes(b):
    for u, k in (("PB", 1e15), ("TB", 1e12), ("GB", 1e9), ("MB", 1e6), ("KB", 1e3)):
        if b >= k: return f"{b / k:.3g} {u}"
    return f"{b:.0f} B"


def _selfcheck():
    assert abs(F_Q - 5.03e9) < 0.01e9
    assert 1200 < RATIO_ROOM < 1300                       # room heat ≈ 1,250 × one qubit step
    assert 23.5 < X_FRIDGE < 24.5 and 2e-11 < P_EXC_FRIDGE < 6e-11
    assert P_EXC_ROOM > 0.99                              # at room temperature both levels are equally likely
    assert T_FRIDGE < T_SPACE < 300 and T_FRIDGE < TC_AL
    assert amps(10) == 1024 and mem_bytes(10) == 16384 and amps(QUIZ_N) == 1048576
    assert 1.7e16 < mem_bytes(50) < 1.9e16                # ≈ 18 PB for 50 qubits
    assert OPS == 2000 and abs(COUNT0 - 700) < 40
_selfcheck()

SPOT = {"jj": (440, 300, 70), "cap": (230, 300, 70), "ladder": (840, 290, 150), "chip": (550, 505, 60), "wire": (550, 250, 80)}
LEV = [80, 222, 236, 248]


def arrow(d, a, b, color, lw, s):
    d.line([a, b], fill=color, width=lw)
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); L = s(14)
    d.polygon([b, (b[0] - L * math.cos(ang - 0.45), b[1] - L * math.sin(ang - 0.45)),
               (b[0] - L * math.cos(ang + 0.45), b[1] - L * math.sin(ang + 0.45))], fill=color)


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255), label=True, mode="jj", hl=None, hlc=(255, 80, 80)):
    """The qubit 'circuit': mode 'lc' = ordinary LC oscillator (equal steps), 'jj' = transmon (capacitor + Josephson junction, unequal steps)."""
    W, H = int(1100 * scale), int(560 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    s = lambda v: v * scale; lw = max(3, int(s(4)))
    green, red = (80, 220, 140), (255, 90, 90)
    lf = font(int(s(24)), "Bold"); sf = font(int(s(18)), "Medium"); tf = font(int(s(16)), "Medium")
    YT, YB = s(150), s(450)
    XC, XL = s(230), s(440)
    d.line([(XC, YT), (XL, YT)], fill=fg, width=lw); d.line([(XC, YB), (XL, YB)], fill=fg, width=lw)
    # capacitor (left branch)
    ym = (YT + YB) / 2
    d.line([(XC, YT), (XC, ym - s(14))], fill=fg, width=lw); d.line([(XC, ym + s(14)), (XC, YB)], fill=fg, width=lw)
    d.line([(XC - s(40), ym - s(14)), (XC + s(40), ym - s(14))], fill=meter, width=lw + 2)
    d.line([(XC - s(40), ym + s(14)), (XC + s(40), ym + s(14))], fill=meter, width=lw + 2)
    d.text((XC - s(52), ym), "C", font=lf, fill=meter, anchor="rm"); d.text((XC - s(52), ym + s(30)), "≈ 100 fF", font=tf, fill=meter, anchor="rm")
    # right branch: inductor (lc) or Josephson junction (jj)
    if mode == "lc":
        d.line([(XL, YT), (XL, ym - s(60))], fill=fg, width=lw); d.line([(XL, ym + s(60)), (XL, YB)], fill=fg, width=lw)
        for k in range(4):
            d.arc([XL - s(22), ym - s(60) + k * s(30), XL + s(22), ym - s(30) + k * s(30)], 270, 90, fill=accent, width=lw)
        d.text((XL + s(34), ym), "L", font=lf, fill=accent, anchor="lm"); d.text((XL + s(34), ym + s(30)), "≈ 10 nH", font=tf, fill=accent, anchor="lm")
    else:
        d.line([(XL, YT), (XL, ym - s(30))], fill=fg, width=lw); d.line([(XL, ym + s(30)), (XL, YB)], fill=fg, width=lw)
        d.rectangle([XL - s(30), ym - s(30), XL + s(30), ym + s(30)], outline=accent, width=lw)
        d.line([(XL - s(30), ym - s(30)), (XL + s(30), ym + s(30))], fill=accent, width=lw)
        d.line([(XL - s(30), ym + s(30)), (XL + s(30), ym - s(30))], fill=accent, width=lw)
        d.text((XL + s(42), ym - s(14)), "Josephson", font=sf, fill=accent, anchor="lm"); d.text((XL + s(42), ym + s(10)), "junction", font=sf, fill=accent, anchor="lm")
        d.text((XL + s(42), ym + s(36)), "Al / AlOx / Al", font=tf, fill=fg, anchor="lm")
    d.text((s(335), YB + s(22)), "LC oscillator (≈ 5 GHz)" if mode == "lc" else "transmon qubit (superconducting)", font=sf, fill=fg, anchor="mt")
    # microwave drive line
    d.line([(s(60), s(220)), (XC - s(60), s(220))], fill=red, width=max(2, lw - 1))
    for k in range(5):
        x0 = s(62 + k * 18); d.arc([x0, s(200), x0 + s(18), s(240)], 180 if k % 2 else 0, 360 if k % 2 else 180, fill=red, width=max(2, lw - 2))
    d.text((s(60), s(186)), "microwave", font=tf, fill=red, anchor="lb"); d.text((s(60), s(254)), "pulse in", font=tf, fill=red, anchor="lt")
    d.line([(XC - s(60), s(220)), (XC - s(60), s(250))], fill=red, width=max(2, lw - 1))
    d.line([(XC - s(72), s(250)), (XC - s(48), s(250))], fill=red, width=lw); d.line([(XC - s(72), s(260)), (XC - s(48), s(260))], fill=red, width=lw)
    d.line([(XC - s(60), s(260)), (XC - s(60), s(272)), (XC, s(272))], fill=red, width=max(2, lw - 1))
    r = s(6); d.ellipse([XC - r, s(272) - r, XC + r, s(272) + r], fill=fg)
    # energy ladder
    X0, X1 = s(700), s(980); Yg = s(470)
    d.line([(X0 - s(30), s(110)), (X0 - s(30), Yg + s(10))], fill=fg, width=max(2, lw - 2)); arrow(d, (X0 - s(30), s(140)), (X0 - s(30), s(100)), fg, max(2, lw - 2), s)
    d.text((X0 - s(42), s(110)), "energy", font=tf, fill=fg, anchor="rt")
    if mode == "lc":
        ys = [Yg - k * s(110) for k in range(4)]
    else:
        gaps = [110, 92, 76]; ys = [Yg]
        for g in gaps: ys.append(ys[-1] - s(g))
    names = ["|0⟩", "|1⟩", "|2⟩", "|3⟩"]
    for k, y in enumerate(ys):
        c = green if (mode != "lc" and k < 2) else (fg if k < 2 or mode == "lc" else (120, 130, 150))
        d.line([(X0, y), (X1, y)], fill=c, width=lw)
        d.text((X1 + s(12), y), names[k], font=kfont(int(s(24))), fill=c, anchor="lm")
    for k in range(3):
        ym2 = (ys[k] + ys[k + 1]) / 2
        txt = "hf" if mode == "lc" else [f"f01 ≈ {F_Q / 1e9:.2f} GHz", f"f12 ≈ {(F_Q + ANH) / 1e9:.2f} GHz", "even smaller"][k]
        d.text((X0 + s(18), ym2), txt, font=tf, fill=meter if k == 0 else fg, anchor="lm")
    d.text((s(840), s(70)), "equal steps → can't pick 2 levels" if mode == "lc" else "unequal steps → use |0⟩ and |1⟩ only", font=kfont(int(s(18)), False), fill=accent if mode != "lc" else red, anchor="mm")
    if label:
        d.text((s(20), s(18)), "SUPERCONDUCTING QUBIT = a tiny LC circuit with a Josephson junction", font=font(int(s(24)), "Bold"), fill=accent)
    if hl:
        x, y, r = SPOT[hl]
        for k, c in ((max(6, lw + 3), (0, 0, 0)), (max(4, lw), hlc)):
            d.ellipse([s(x - r), s(y - r), s(x + r), s(y + r)], outline=c, width=k)
    img.save(path)
    return img


def bits(path, fg=(230, 236, 245), accent=(255, 196, 61), meter=(88, 166, 255), stage=2):
    """bit vs qubit card: stage 1 = bit only, 2 = + qubit with probability bars"""
    W, H = 1100, 520
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    lf, bf, sf = font(34, "Bold"), font(64, "Bold"), font(26, "Medium")
    d.rounded_rectangle([20, 20, 500, 500], 24, outline=fg, width=4)
    d.text((260, 70), "Normal bit", font=lf, fill=fg, anchor="mm")
    for k, (v, c) in enumerate([("0", fg), ("1", fg)]):
        d.rounded_rectangle([90 + k * 190, 150, 220 + k * 190, 300], 18, outline=c, width=4); d.text((155 + k * 190, 225), v, font=bf, fill=c, anchor="mm")
    d.text((260, 360), "exactly one of them", font=sf, fill=fg, anchor="mm"); d.text((260, 400), "at any time", font=sf, fill=fg, anchor="mm")
    if stage >= 2:
        d.rounded_rectangle([580, 20, 1080, 500], 24, outline=accent, width=4)
        d.text((830, 70), "Qubit", font=lf, fill=accent, anchor="mm")
        d.text((830, 140), "α|0⟩ + β|1⟩", font=kfont(52), fill=accent, anchor="mm")
        for k, (lab, p, c) in enumerate([("P(0) = |α|²", P0, meter), ("P(1) = |β|²", 1 - P0, (255, 107, 107))]):
            y = 230 + k * 90
            d.text((610, y + 22), lab, font=sf, fill=c, anchor="lm")
            d.rectangle([800, y, 800 + 250, y + 44], outline=c, width=3); d.rectangle([800, y, 800 + int(250 * p), y + 44], fill=c)
            d.text((1060, y + 22), f"{p:.1f}", font=sf, fill=fg, anchor="rm")
        d.text((830, 430), "measure → you get 0 or 1", font=sf, fill=fg, anchor="mm"); d.text((830, 468), "with these chances", font=sf, fill=fg, anchor="mm")
    return img


def fridge(path, fg=(230, 236, 245), accent=(255, 196, 61), meter=(88, 166, 255), hl=None, scale=1.0):
    """dilution refrigerator stages + cryogenic wiring down to the chip"""
    W, H = int(1100 * scale), int(560 * scale)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img); s = lambda v: v * scale
    sf, lf = font(int(s(20)), "Medium"), font(int(s(22)), "Bold")
    stages = [("300 K", "room: control electronics", (255, 107, 107)), ("50 K", "", (255, 150, 80)), ("4 K", "amplifiers", (255, 196, 61)),
              ("0.7 K", "", (180, 220, 120)), ("0.1 K", "", (120, 220, 230)), ("0.01 K", "chip (10 qubits)", meter)]
    y = s(40)
    for k, (t, note, c) in enumerate(stages):
        w = s(560 - k * 60); x0 = s(550) - w / 2
        d.rounded_rectangle([x0, y, x0 + w, y + s(22)], int(s(8)), fill=c)
        d.text((x0 - s(16), y + s(11)), t, font=lf, fill=c, anchor="rm")
        if note: d.text((x0 + w + s(16), y + s(11)), note, font=sf, fill=fg, anchor="lm")
        y += s(80)
    for xo in (-40, 0, 40):
        d.line([(s(550 + xo), s(62)), (s(550 + xo), s(480))], fill=fg, width=max(2, int(s(3))))
    d.rounded_rectangle([s(490), s(480), s(610), s(540)], int(s(10)), outline=meter, width=max(3, int(s(4))))
    d.text((s(550), s(510)), "QPU", font=lf, fill=meter, anchor="mm")
    d.text((s(840), s(118)), "cryogenic wiring:", font=lf, fill=accent, anchor="lm")
    d.text((s(840), s(148)), "microwave pulses down,", font=sf, fill=fg, anchor="lm"); d.text((s(840), s(176)), "readout signals up", font=sf, fill=fg, anchor="lm")
    if hl:
        x, y, r = SPOT[hl]
        for k, c in ((max(6, int(s(7))), (0, 0, 0)), (max(4, int(s(4))), (255, 80, 80))):
            d.ellipse([s(x - r), s(y - r), s(x + r), s(y + r)], outline=c, width=k)
    img.save(path); return img


def _style(ax, fg, bg):
    ax.set_facecolor(bg); ax.tick_params(colors=fg)
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
    for sp in ["left", "bottom"]: ax.spines[sp].set_color(fg)
    ax.grid(alpha=0.15, color=fg, which="both")


def graph(path, dark=True, size=(12, 5.2)):
    fg, bg, c1, c2, c3, c4 = (("#E6ECF5", "#0F1724", "#FFC43D", "#58A6FF", "#FF6B6B", "#50DC8C") if dark
                              else ("#1A2233", "white", "#D9480F", "#1F6FD1", "#C92A2A", "#2B8A3E"))
    vert = size[1] > size[0]
    fig, (a1, a2) = plt.subplots(2 if vert else 1, 1 if vert else 2, figsize=size, dpi=150); fig.patch.set_facecolor(bg)
    fs = 9 if vert else 10.5
    T = np.logspace(-3, np.log10(400), 400)
    p = np.exp(-E_Q / (kB * T)) / (1 + np.exp(-E_Q / (kB * T)))      # thermal population of |1> (two-level)
    a1.loglog(T, p, color=c1, lw=2.6, label="chance qubit is knocked into |1⟩ by heat")
    for t, lab, c in ((T_FRIDGE, "fridge 10 mK", c4), (T_SPACE, "outer space 2.7 K", c2), (T_ROOM, "room 300 K", c3)):
        pt = math.exp(-E_Q / (kB * t)) / (1 + math.exp(-E_Q / (kB * t)))
        a1.plot([t], [pt], "o", color=c, ms=8); a1.annotate(f"{lab}\n{pt:.2g}", (t, pt), textcoords="offset points", xytext=(8, -26 if t > 1 else 6), color=c, fontsize=fs - 1.5)
    a1.axvline(TC_AL, color=fg, lw=1, ls=":"); a1.text(TC_AL * 1.1, 1e-14, "Al superconducts\nbelow 1.2 K", color=fg, fontsize=fs - 2)
    a1.set_ylim(1e-16, 1); a1.set_xlabel("Temperature (K, log)", color=fg, fontsize=fs + 1); a1.set_ylabel("Thermal error chance (log)", color=fg, fontsize=fs + 1)
    a1.set_title("Why the chip must be colder than space (5 GHz qubit)", color=fg, fontsize=fs + 1.5, pad=10); _style(a1, fg, bg)
    a1.legend(loc="lower right", frameon=False, fontsize=fs - 1.5, labelcolor=fg)
    n = np.arange(1, 61)
    a2.semilogy(n, mem_bytes(n.astype(float)), color=c2, lw=2.6, label="memory to store 2ⁿ amplitudes")
    for b, lab in ((16e9, "16 GB laptop"), (1e15, "1 PB")):
        a2.axhline(b, color=fg, lw=0.9, ls="--", alpha=0.7); a2.text(1.5, b * 1.6, lab, color=fg, fontsize=fs - 1.5)
    for q, c in ((10, c4), (50, c3)):
        a2.plot([q], [mem_bytes(q)], "o", color=c, ms=8); a2.annotate(f"{q} qubits: {human_bytes(mem_bytes(q))}", (q, mem_bytes(q)), textcoords="offset points", xytext=(-150 if q > 30 else 8, 4), color=c, fontsize=fs - 1)
    a2.set_xlabel("Number of qubits n", color=fg, fontsize=fs + 1); a2.set_ylabel("Bytes (log)", color=fg, fontsize=fs + 1)
    a2.set_title("Every extra qubit doubles the numbers", color=fg, fontsize=fs + 1.5, pad=10); _style(a2, fg, bg)
    a2.legend(loc="lower right", frameon=False, fontsize=fs - 1.5, labelcolor=fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print(f"f {F_Q/1e9:.3f} GHz  E {E_Q:.3e} J = {E_Q/1.602e-19*1e6:.1f} ueV  room kT/hf {RATIO_ROOM:.0f}  hf/kT(10mK) {X_FRIDGE:.2f}  P {P_EXC_FRIDGE:.2e} (1 in {ONE_IN:.3g})")
    print(f"amps10 {amps(10)} mem10 {mem_bytes(10)}  mem50 {human_bytes(mem_bytes(50))}  ops {OPS:.0f}  counts {COUNT0}/{COUNT1}")
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c.png", bg=(15, 23, 36, 255)); circuit(f"{o}/c2.png", bg=(15, 23, 36, 255), mode="lc", label=False)
    bits(f"{o}/b.png").save(f"{o}/b.png"); fridge(f"{o}/f.png")
    graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
