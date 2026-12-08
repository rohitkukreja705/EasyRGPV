from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- Logic gates verification with 74LS series TTL ICs on a digital trainer kit
#  VCC = +5 V on pin 14, GND on pin 7.  Inputs from logic switches (1 = +5 V, 0 = 0 V).
#  Output pin -> 1 kΩ -> red LED -> GND, and a DC voltmeter from output to GND.
VCC = 5.0
R_LED, VF_LED = 1000.0, 1.8                     # LED series resistor, red LED forward drop
# 74LS datasheet limits (VCC = 5 V)
VIH_MIN, VIL_MAX, VOH_MIN, VOL_MAX = 2.0, 0.8, 2.7, 0.5

GATES = {   # name: (IC, function, Boolean expression, pins of gate 1)
    "AND":  ("7408", lambda a, b: a & b,       "Y = A·B",     "1, 2 → 3"),
    "OR":   ("7432", lambda a, b: a | b,       "Y = A + B",   "1, 2 → 3"),
    "NOT":  ("7404", lambda a, b=0: 1 - a,     "Y = A'",      "1 → 2"),
    "NAND": ("7400", lambda a, b: 1 - (a & b), "Y = (A·B)'",  "1, 2 → 3"),
    "NOR":  ("7402", lambda a, b: 1 - (a | b), "Y = (A + B)'", "2, 3 → 1"),
    "XOR":  ("7486", lambda a, b: a ^ b,       "Y = A ⊕ B",   "1, 2 → 3"),
}
TWO = ["AND", "OR", "NAND", "NOR", "XOR"]
COMBOS = [(0, 0), (0, 1), (1, 0), (1, 1)]

# ---- sample readings: output voltage for every input combination (74LS, LED + 1 kΩ load)
_rng = np.random.default_rng(15)
def _v(bit):
    return round(3.42 + _rng.uniform(-0.07, 0.05), 2) if bit else round(0.12 + _rng.uniform(-0.04, 0.05), 2)
TRUTH = {g: [GATES[g][1](a, b) for a, b in COMBOS] for g in TWO}
TRUTH["NOT"] = [GATES["NOT"][1](a) for a in (0, 1)]
VOUT = {g: [_v(y) for y in TRUTH[g]] for g in TWO + ["NOT"]}

def level(v):
    """logic level read from a measured voltage (74LS input thresholds)"""
    return 1 if v >= VIH_MIN else 0 if v <= VIL_MAX else None

# ---- derived values (computed, never by hand)
ALLV = [v for g in VOUT for v in VOUT[g]]
VOH_MEAS = min(v for v in ALLV if v >= VIH_MIN)          # worst (lowest) HIGH reading
VOL_MEAS = max(v for v in ALLV if v <= VIL_MAX)          # worst (highest) LOW reading
NMH_DS, NML_DS = round(VOH_MIN - VIH_MIN, 2), round(VIL_MAX - VOL_MAX, 2)
NMH_M, NML_M = round(VOH_MEAS - VIH_MIN, 2), round(VIL_MAX - VOL_MEAS, 2)
VOH_AVG = round(float(np.mean([v for v in ALLV if v >= VIH_MIN])), 2)
I_LED = round((VOH_AVG - VF_LED) / R_LED * 1e3, 2)       # mA
N_ROWS = sum(len(v) for v in VOUT.values())              # total readings


def _selfcheck():
    for g in VOUT:
        assert [level(v) for v in VOUT[g]] == TRUTH[g], g    # every reading gives the right logic level
    assert TRUTH["AND"] == [0, 0, 0, 1] and TRUTH["OR"] == [0, 1, 1, 1] and TRUTH["NAND"] == [1, 1, 1, 0]
    assert TRUTH["NOR"] == [1, 0, 0, 0] and TRUTH["XOR"] == [0, 1, 1, 0] and TRUTH["NOT"] == [1, 0]
    assert VOH_MEAS > VOH_MIN and VOL_MEAS < VOL_MAX and NMH_M > NMH_DS and NML_M > NML_DS
    assert 1.0 < I_LED < 2.5                                # visible LED, light load on a 74LS output
    assert N_ROWS == 22
_selfcheck()


# ---------- gate symbols (PIL)
def _bez(p0, p1, p2, n=30):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * np.array(p0) + 2 * (1 - t) * t * np.array(p1) + t ** 2 * np.array(p2)

def gate_shape(d, kind, x, y, h, col, lw, fill=None, flip=False):
    """draw gate with input side at x, top y, height h. Returns (inputs y-list, input x, output (x, y))."""
    cy = y + h / 2; r = 0.09 * h
    bubble = kind in ("NAND", "NOR", "NOT")
    def P(pts): return [(float(px), float(py)) for px, py in pts]
    ins = [y + 0.25 * h, y + 0.75 * h] if kind != "NOT" else [cy]
    if kind in ("AND", "NAND"):
        a = np.linspace(-np.pi / 2, np.pi / 2, 40)
        arc = np.c_[x + 0.5 * h + 0.5 * h * np.cos(a), cy + 0.5 * h * np.sin(a)]
        pts = [(x, y)] + P(arc) + [(x, y + h)]                  # arc runs top (-90°) to bottom (+90°)
        d.polygon(pts, outline=col, fill=fill, width=lw)
        ox = x + h; inx = [x, x]
    elif kind in ("OR", "NOR", "XOR"):
        sx = x + (0.16 * h if kind == "XOR" else 0)
        tip = (sx + 1.05 * h, cy)
        top = _bez((sx, y), (sx + 0.65 * h, y), tip); bot = _bez(tip, (sx + 0.65 * h, y + h), (sx, y + h))
        back = _bez((sx, y + h), (sx + 0.3 * h, cy), (sx, y))
        d.polygon(P(np.vstack([top, bot, back])), outline=col, fill=fill, width=lw)
        if kind == "XOR":
            d.line(P(_bez((x, y + h), (x + 0.3 * h, cy), (x, y))), fill=col, width=lw)
        ox = tip[0]
        # back curve x at input heights: x(t) with y(t) known -> solve numerically
        bk = _bez((x, y + h), (x + 0.3 * h, cy), (x, y), 200)
        inx = [float(bk[np.argmin(abs(bk[:, 1] - yy)), 0]) + (2 if kind == "XOR" else 0) for yy in ins]
        if kind != "XOR":
            inx = [float(bk[np.argmin(abs(bk[:, 1] - yy)), 0]) for yy in ins]
    else:  # NOT
        d.polygon([(x, y + 0.1 * h), (x, y + 0.9 * h), (x + 0.8 * h, cy)], outline=col, fill=fill, width=lw)
        ox = x + 0.8 * h; inx = [x]
    if bubble:
        d.ellipse([ox, cy - r, ox + 2 * r, cy + r], outline=col, width=max(2, lw - 1)); ox += 2 * r
    return ins, inx, (ox, cy)


def symbols(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, sub=(140, 155, 180), scale=1.0):
    """3x2 grid: symbol, name, expression, IC number"""
    s = lambda v: int(v * scale)
    W, H = s(1500), s(560)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    lw = max(3, s(5))
    for k, g in enumerate(["AND", "OR", "NOT", "NAND", "NOR", "XOR"]):
        cx0 = s(30) + (k % 3) * s(500); cy0 = s(20) + (k // 3) * s(280)
        h = s(110); gx = cx0 + s(60); gy = cy0 + s(30)
        ins, inx, (ox, oy) = gate_shape(d, g, gx, gy, h, accent, lw)
        for yy, xx in zip(ins, inx): d.line([(gx - s(50), yy), (xx, yy)], fill=fg, width=lw)
        d.line([(ox, oy), (ox + s(50), oy)], fill=fg, width=lw)
        tx = cx0 + s(270)
        d.text((tx, gy + s(10)), g, font=font(s(44), "Bold"), fill=fg)
        d.text((tx, gy + s(64)), GATES[g][2], font=font(s(32), "Medium"), fill=accent)
        d.text((tx, gy + s(110)), "IC " + GATES[g][0], font=font(s(26), "Medium"), fill=sub)
    img.save(path); return img


# ---------- circuit: IC 7408 on trainer kit, gate 1 used
def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255), label=True, kind="AND"):
    W0, H0 = 1100, 600
    W = int(W0 * scale); H = int(H0 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(5))
    def line(*pts, c=fg, w=lw): d.line([tuple(map(float, p)) for p in pts], fill=c, width=w, joint="curve")
    def dot(x, y): d.ellipse([x - s(8), y - s(8), x + s(8), y + s(8)], fill=fg)
    VR, GR = s(70), s(530)                                   # +5 V rail, GND rail
    PIN = lambda p: (s(400), s(140 + 50 * (p - 1))) if p <= 7 else (s(700), s(140 + 50 * (14 - p)))
    # rails
    line((s(150), VR), (s(900), VR), c=(255, 107, 107)); line((s(150), GR), (s(900), GR))
    d.text((s(880), VR - s(10)), "+5 V", font=font(s(22), "Bold"), fill=(255, 107, 107), anchor="rb")
    d.text((s(150), GR + s(12)), "GND", font=font(s(22), "Bold"), fill=fg, anchor="lt")
    # supply
    bx, mid = s(900), (VR + GR) // 2
    line((bx, VR), (bx, mid - s(10))); line((bx, mid + s(10)), (bx, GR))
    line((bx - s(32), mid - s(10)), (bx + s(32), mid - s(10)), c=accent)
    line((bx - s(18), mid + s(10)), (bx + s(18), mid + s(10)), c=accent, w=lw + s(3))
    d.text((bx - s(40), mid - s(14)), "+", font=font(s(26), "Bold"), fill=accent, anchor="rb")
    d.multiline_text((bx + s(44), mid - s(10)), "VCC\n+5 V DC", font=font(s(22), "Bold"), fill=fg, anchor="lm")
    # IC body
    d.rounded_rectangle([s(420), s(105), s(680), s(475)], s(10), outline=fg, width=lw)
    d.arc([s(520), s(85), s(580), s(125)], 0, 180, fill=fg, width=lw)
    d.text((s(550), s(450)), "IC " + GATES[kind][0], font=font(s(24), "Bold"), fill=accent, anchor="mb")
    for p in range(1, 15):
        x, y = PIN(p)
        line((x, y), (x + s(20), y), w=lw + s(2))
        tx = x + s(10)
        d.text((tx, y - s(6)), str(p), font=font(s(17), "Bold"), fill=(140, 155, 180), anchor="mb")
    # gate 1 inside (pins 1, 2 -> 3)
    ins, inx, (ox, oy) = gate_shape(d, kind, s(470), s(115), s(100), accent, lw)
    line((s(420), ins[0]), (inx[0], ins[0])); line((s(420), ins[1]), (inx[1], ins[1]))
    line((ox, oy), (s(625), oy), (s(625), s(240)), (s(420), s(240)))
    # VCC pin 14, GND pin 7
    x14, y14 = PIN(14); line((x14, y14), (s(770), y14), (s(770), VR)); dot(s(770), VR)
    d.text((s(668), y14), "VCC", font=font(s(18), "Bold"), fill=(255, 107, 107), anchor="rm")
    x7, y7 = PIN(7); line((x7, y7), (s(360), y7), (s(360), GR)); dot(s(360), GR)
    d.text((s(432), y7), "GND", font=font(s(18), "Bold"), fill=fg, anchor="lm")
    # logic input switches
    for p, nm in ((1, "A"), (2, "B")):
        x, y = PIN(p)
        d.rounded_rectangle([s(205), y - s(19), s(330), y + s(19)], s(8), outline=meter, width=max(2, lw - 2))
        d.text((s(222), y), nm, font=font(s(24), "Bold"), fill=meter, anchor="lm")
        d.rounded_rectangle([s(262), y - s(9), s(316), y + s(9)], s(9), fill=meter)
        d.ellipse([s(298), y - s(9), s(316), y + s(9)], fill=fg)
        line((s(330), y), (x, y))
    d.text((s(200), PIN(1)[1] - s(32)), "Logic switch (1 = +5 V)", font=font(s(18), "Medium"), fill=meter, anchor="lb")
    # output: pin 3 -> node -> 1 kΩ -> LED -> GND, voltmeter to GND
    x3, y3 = PIN(3); NX = s(300)
    line((x3, y3), (NX, y3)); dot(NX, y3)
    line((NX, y3), (NX, s(290)))
    n = 8; pts = [(NX, s(290))] + [(NX + (s(14) if k % 2 else -s(14)), s(290) + s(80) * k / n) for k in range(1, n)] + [(NX, s(370))]
    d.line(pts, fill=accent, width=lw, joint="curve")
    d.text((NX + s(24), s(330)), "1 kΩ", font=font(s(20), "Bold"), fill=fg, anchor="lm")
    line((NX, s(370)), (NX, s(400)))
    d.polygon([(NX - s(22), s(400)), (NX + s(22), s(400)), (NX, s(436))], fill=(255, 90, 90))
    line((NX - s(24), s(438)), (NX + s(24), s(438)), c=(255, 90, 90))
    for k in (0, 1):
        ax = NX + s(28) + k * s(14); d.line([(ax, s(404) + k * s(10)), (ax + s(20), s(390) + k * s(10))], fill=(255, 90, 90), width=max(2, lw - 2))
    d.text((NX - s(30), s(418)), "LED", font=font(s(20), "Bold"), fill=fg, anchor="rm")
    line((NX, s(438)), (NX, GR)); dot(NX, GR)
    MX = s(190)
    line((NX, y3), (MX, y3), (MX, s(350)))
    d.ellipse([MX - s(34), s(350), MX + s(34), s(418)], outline=meter, width=lw)
    d.text((MX, s(384)), "V", font=font(s(24), "Bold"), fill=meter, anchor="mm")
    line((MX, s(418)), (MX, GR)); dot(MX, GR)
    d.text((NX + s(12), y3 - s(10)), "Y", font=font(s(24), "Bold"), fill=accent, anchor="lb")
    if label:
        d.text((s(20), s(10)), f"LOGIC GATE VERIFICATION  (IC {GATES[kind][0]}, gate 1)", font=font(s(30), "Bold"), fill=accent)
        d.text((s(20), GR + s(40)), "Pin 14 = +5 V, pin 7 = GND  •  7408/7432/7400/7486 same pins, 7404 & 7402 alag", font=font(s(21), "Medium"), fill=meter)
    img.save(path)
    return img


def _style(ax, fg, bg):
    ax.set_facecolor(bg); ax.tick_params(colors=fg)
    for sp in ["top", "right", "left"]: ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(fg)


def graph(path, dark=True, size=(12, 5.6)):
    """timing diagram: A, B and the six outputs"""
    fg, bg, c1, c2, c3 = (("#E6ECF5", "#0F1724", "#FFC43D", "#58A6FF", "#50DC8C") if dark
                          else ("#1A2233", "white", "#D9480F", "#1F6FD1", "#1E8E4E"))
    t = np.arange(0, 9)                                          # 8 time slots
    A = np.array([(k // 1) % 2 for k in range(8)]); B = np.array([(k // 2) % 2 for k in range(8)])
    sig = [("A", A, c2), ("B", B, c2)]
    for g in ["AND", "OR", "NAND", "NOR", "XOR"]:
        sig.append((g, np.array([GATES[g][1](int(a), int(b)) for a, b in zip(A, B)]), c1))
    sig.append(("NOT A", 1 - A, c3))
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(bg)
    vert = size[1] > size[0]
    gap = 1.6
    for i, (nm, v, col) in enumerate(sig):
        base = (len(sig) - 1 - i) * gap
        ax.step(t, np.r_[v, v[-1]] + base, where="post", color=col, lw=2.6)
        ax.text(-0.25, base + 0.5, nm, color=col, ha="right", va="center", fontsize=11 if vert else 12, fontweight="bold")
        for k in range(8):
            ax.text(k + 0.5, base + 0.5, str(v[k]), color=fg, ha="center", va="center", fontsize=8 if vert else 10, alpha=0.6)
    for k in range(9): ax.axvline(k, color=fg, alpha=0.12, lw=1)
    ax.axhline((len(sig) - 2) * gap - 0.3, color=fg, alpha=0.35, lw=1, ls="--")
    ax.set_yticks([]); ax.set_xticks(range(9)); ax.set_xlim(-1.6 if vert else -1.3, 8.1); ax.set_ylim(-0.3, len(sig) * gap)
    ax.set_xlabel("time (har slot me inputs badalte hain)", color=fg, fontsize=11)
    ax.set_title("Timing diagram: inputs A, B → har gate ka output", color=fg, fontsize=13)
    _style(ax, fg, bg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    for g in VOUT: print(g, TRUTH[g], VOUT[g])
    print("VOH meas", VOH_MEAS, "VOL meas", VOL_MEAS, "NM ds", NMH_DS, NML_DS, "NM meas", NMH_M, NML_M, "VOH avg", VOH_AVG, "I_LED", I_LED)
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c15.png", bg=(15, 23, 36, 255)); graph(f"{o}/g15.png"); graph(f"{o}/g15v.png", size=(6.6, 8.4))
    symbols(f"{o}/s15.png", bg=(15, 23, 36, 255))
