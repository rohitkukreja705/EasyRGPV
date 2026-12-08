from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- Colour code (IEC 60062): name -> (digit, multiplier, tolerance %, rgb)
CODE = {
    "black":  (0, 1,     None, (25, 25, 25)),
    "brown":  (1, 10,    1.0,  (125, 72, 32)),
    "red":    (2, 1e2,   2.0,  (214, 34, 34)),
    "orange": (3, 1e3,   None, (245, 132, 20)),
    "yellow": (4, 1e4,   None, (248, 222, 30)),
    "green":  (5, 1e5,   0.5,  (30, 165, 70)),
    "blue":   (6, 1e6,   0.25, (35, 95, 225)),
    "violet": (7, 1e7,   0.1,  (145, 65, 205)),
    "grey":   (8, 1e8,   0.05, (140, 140, 140)),
    "white":  (9, 1e9,   None, (245, 245, 245)),
    "gold":   (None, 0.1,  5.0,  (212, 175, 55)),
    "silver": (None, 0.01, 10.0, (195, 195, 200)),
}

def decode(bands):
    """4-band: d d mult tol;  5-band: d d d mult tol.  Returns (ohms, tol %)."""
    nd = len(bands) - 2
    assert nd in (2, 3)
    val = 0
    for b in bands[:nd]:
        dg = CODE[b][0]; assert dg is not None; val = val * 10 + dg
    r = round(val * CODE[bands[nd]][1], 6)
    tol = CODE[bands[-1]][2]; assert tol is not None
    return r, tol

def fmt_r(r):
    if r >= 1e6: return f"{r / 1e6:g} MΩ"
    if r >= 1e3: return f"{r / 1e3:g} kΩ"
    return f"{r:g} Ω"

def short_name(bands): return "-".join(b.capitalize() for b in bands)

# ---- Sample resistors (Part A): colour bands -> nominal, sample multimeter reading
SAMPLES = [
    ["red", "red", "brown", "gold"],
    ["yellow", "violet", "brown", "gold"],
    ["brown", "black", "red", "gold"],
    ["yellow", "violet", "red", "gold"],
    ["brown", "black", "orange", "gold"],
    ["brown", "red", "black", "brown", "brown"],          # 5-band, 1 %
]
NOM = [decode(b) for b in SAMPLES]                       # (R, tol)

def _res(r):  # DMM display resolution (4-digit meter, auto range)
    return 0.1 if r < 2000 else (1.0 if r < 20000 else 10.0)

_rng = np.random.default_rng(104)
MEAS = []
for (r, tol) in NOM:
    q = _res(r)
    m = round(r * (1 + _rng.uniform(-0.6, 0.6) * tol / 100) / q) * q
    MEAS.append(round(m, 1))
ERR = [round((m - r) / r * 100, 2) for m, (r, _) in zip(MEAS, NOM)]

# ---- Power rating test (Part B): 470 Ω (sample #2) on 0–12 V DC, a 1/2 W resistor used in the lab
IPW = 1
R_NOM = NOM[IPW][0]
R_ACT = MEAS[IPW]
V_PTS = [2.0, 4.0, 6.0, 8.0, 10.0, 12.0]
I_MA = [round(v / R_ACT * 1e3, 2) for v in V_PTS]        # mA, 0.01 mA resolution
P_VI = [round(v * i, 1) for v, i in zip(V_PTS, I_MA)]    # mW
P_FORM = [round(v * v / R_NOM * 1e3, 1) for v in V_PTS]  # mW from V²/R (nominal)
R_CALC = round(float(np.mean([v / (i * 1e-3) for v, i in zip(V_PTS, I_MA)])), 1)
V_QW = round(float(np.sqrt(0.25 * R_NOM)), 1)            # V where 1/4 W is reached
V_HW = round(float(np.sqrt(0.5 * R_NOM)), 1)
P12 = P_VI[-1]                                            # mW at 12 V
P_SAFE = 2 * P12                                          # 2x safety rule
RATINGS = [125, 250, 500, 1000, 2000]                     # mW standard ratings
CHOSEN = next(x for x in RATINGS if x >= P_SAFE)
# extra viva example: gold as multiplier
GOLD_EX = ["green", "blue", "gold", "gold"]


def _selfcheck():
    assert NOM[0] == (220, 5.0) and NOM[1] == (470, 5.0) and NOM[2] == (1000, 5.0)
    assert NOM[3] == (4700, 5.0) and NOM[4] == (10000, 5.0) and NOM[5] == (1200, 1.0)
    assert decode(GOLD_EX) == (5.6, 5.0)
    for e, (_, tol) in zip(ERR, NOM): assert abs(e) <= tol
    assert abs(R_CALC - R_ACT) < 1.0
    assert all(abs(a - b) / b < 0.02 for a, b in zip(P_VI, P_FORM))
    assert 10.8 <= V_QW <= 10.9 and P12 > 250 and P12 < 500
    assert CHOSEN == 1000
_selfcheck()


def _meter(d, s, c, r, letter, color, lw, fs=28):
    x, y = c
    d.ellipse([x - r, y - r, x + r, y + r], outline=color, width=lw)
    d.text((x, y), letter, font=font(s(fs), "Bold"), fill=color, anchor="mm")


def draw_body(d, s, x0, x1, y, h, bands, lw, lead=(200, 205, 215)):
    """resistor body (horizontal) with colour bands; tolerance band spaced apart at the right"""
    d.line([(x0 - s(80), y), (x0, y)], fill=lead, width=lw); d.line([(x1, y), (x1 + s(80), y)], fill=lead, width=lw)
    d.rounded_rectangle([x0, y - h // 2, x1, y + h // 2], radius=h // 2, fill=(222, 196, 150), outline=(90, 70, 40), width=max(2, lw // 2))
    L = x1 - x0; bw = max(4, int(L * 0.075)); n = len(bands)
    xs = [x0 + L * (0.2 + 0.14 * k) for k in range(n - 1)] + [x0 + L * 0.84]
    for b, xc in zip(bands, xs):
        d.rectangle([xc - bw / 2, y - h // 2 + max(2, lw // 3), xc + bw / 2, y + h // 2 - max(2, lw // 3)], fill=CODE[b][3])
    return xs


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255), label=True):
    W0, H0 = 1100, 560
    W = int(W0 * scale); H = int(H0 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(5))
    def line(a, b, c=fg, w=lw): d.line([a, b], fill=c, width=w)
    def dot(x, y): d.ellipse([x - s(8), y - s(8), x + s(8), y + s(8)], fill=fg)
    # ---- Part A: big resistor body with bands (470 Ω sample)
    bands = SAMPLES[IPW]
    xs = draw_body(d, s, s(130), s(430), s(270), s(110), bands, lw, lead=fg)
    tags = ["1st digit", "2nd digit", "× mult", "± tol"]
    for k, (xc, t) in enumerate(zip(xs, tags)):
        up = k % 2 == 0
        yy = s(195) if up else s(345)
        d.line([(xc, s(215) if up else s(325)), (xc, yy + (s(8) if up else -s(8)))], fill=meter, width=max(2, lw // 2))
        d.text((xc, yy), t, font=font(s(19), "Bold"), fill=meter, anchor="mb" if up else "mt")
    r, tol = decode(bands)
    dg = "".join(str(CODE[b][0]) for b in bands[:2])
    d.text((s(280), s(400)), f"{dg} × {CODE[bands[2]][1]:g} = {fmt_r(r)}  ±{tol:g}%", font=font(s(26), "Bold"), fill=accent, anchor="mt")
    d.text((s(280), s(440)), "gold/silver band hamesha RIGHT side", font=font(s(18), "Medium"), fill=fg, anchor="mt")
    # ---- Part B: power test circuit
    TOP, GND, BX, RX = s(150), s(470), s(620), s(1000)
    mid = (TOP + GND) // 2
    line((BX, TOP), (BX, mid - s(8))); line((BX, mid + s(8)), (BX, GND))
    line((BX - s(30), mid - s(8)), (BX + s(30), mid - s(8)), accent)
    line((BX - s(16), mid + s(8)), (BX + s(16), mid + s(8)), accent, lw + s(3))
    d.line([(BX - s(34), mid + s(34)), (BX + s(30), mid - s(30))], fill=accent, width=max(2, lw - 2))
    d.polygon([(BX + s(36), mid - s(36)), (BX + s(16), mid - s(30)), (BX + s(30), mid - s(16))], fill=accent)
    d.text((BX - s(36), mid - s(14)), "+", font=font(s(26), "Bold"), fill=accent, anchor="rb")
    d.multiline_text((BX + s(40), mid + s(16)), "DC\n0–12 V", font=font(s(20), "Bold"), fill=fg, anchor="la")
    line((BX, TOP), (s(745), TOP)); _meter(d, s, (s(780), TOP), s(34), "mA", meter, lw, 22); line((s(814), TOP), (RX, TOP))
    # resistor vertical (zigzag) at RX
    line((RX, TOP), (RX, s(240)))
    n = 8; pts = [(RX, s(240))] + [(RX + (s(14) if k % 2 else -s(14)), s(240) + s(140) * k / n) for k in range(1, n)] + [(RX, s(380))]
    d.line(pts, fill=accent, width=lw, joint="curve")
    line((RX, s(380)), (RX, GND)); line((BX, GND), (RX, GND))
    d.multiline_text((RX + s(26), s(310)), "470 Ω\n½ W", font=font(s(20), "Bold"), fill=fg, anchor="lm")
    # voltmeter across R
    dot(RX, s(210)); dot(RX, s(420))
    line((RX, s(210)), (s(880), s(210))); line((s(880), s(210)), (s(880), s(276)))
    _meter(d, s, (s(880), s(310)), s(34), "V", meter, lw, 24)
    line((s(880), s(344)), (s(880), s(420))); line((s(880), s(420)), (RX, s(420)))
    d.text((s(780), TOP + s(48)), "series", font=font(s(18), "Medium"), fill=meter, anchor="mt")
    d.text((s(838), s(310)), "parallel", font=font(s(18), "Medium"), fill=meter, anchor="rm")
    if label:
        d.text((s(20), s(30)), "RESISTOR: COLOUR CODE + POWER TEST", font=font(s(34), "Bold"), fill=accent)
        d.text((s(20), GND + s(36)), "A: bands padho, DMM se R naapo   •   B: V aur I naapo, P = V × I", font=font(s(22), "Medium"), fill=meter)
    img.save(path)
    return img


def _style(ax, fg, bg):
    ax.set_facecolor(bg); ax.tick_params(colors=fg)
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
    for sp in ["left", "bottom"]: ax.spines[sp].set_color(fg)
    ax.grid(alpha=0.15, color=fg)


def graph(path, dark=True, size=(12, 5.2)):
    fg, bg, c1, c2, c3, sh = (("#E6ECF5", "#0F1724", "#FFC43D", "#58A6FF", "#50DC8C", "#FF6B6B") if dark
                              else ("#1A2233", "white", "#D9480F", "#1F6FD1", "#1E8E4E", "#C92A2A"))
    vert = size[1] > size[0]
    fig, (a1, a2) = plt.subplots(2 if vert else 1, 1 if vert else 2, figsize=size, dpi=150); fig.patch.set_facecolor(bg)
    fs = 9 if vert else 10.5
    # panel 1: % error vs tolerance window
    x = np.arange(len(SAMPLES))
    for k, ((r, tol), e) in enumerate(zip(NOM, ERR)):
        a1.add_patch(plt.Rectangle((k - 0.38, -tol), 0.76, 2 * tol, color=c3, alpha=0.18, lw=0))
        a1.bar(k, e, width=0.42, color=c1 if abs(e) <= tol else sh)
        a1.text(k, e + (0.35 if e >= 0 else -0.35), f"{e:+.2f}%", color=fg, fontsize=fs - 1, ha="center", va="bottom" if e >= 0 else "top")
    a1.axhline(0, color=fg, lw=1)
    a1.set_xticks(x); a1.set_xticklabels([fmt_r(r) + (f"\n±{tol:g}%" ) for r, tol in NOM], color=fg, fontsize=fs - 1)
    a1.set_ylim(-6.5, 6.5); a1.set_ylabel("% error", color=fg, fontsize=fs + 1)
    a1.set_title("Measured vs colour code (green = tolerance)", color=fg, fontsize=fs + 1.5); _style(a1, fg, bg)
    # panel 2: P vs V for 470 Ω
    vv = np.linspace(0, 12.5, 200)
    a2.plot(vv, vv ** 2 / R_ACT * 1e3, color=c2, lw=2.4, label=f"P = V²/R  (R = {R_ACT:g} Ω)")
    a2.plot(V_PTS, P_VI, "o", color=c2, ms=6)
    a2.axhline(250, color=sh, lw=2, ls="--", label="¼ W limit (250 mW)")
    a2.axhline(500, color=c3, lw=2, ls="--", label="½ W limit (500 mW)")
    a2.axvline(V_QW, color=sh, lw=1, alpha=0.6)
    a2.text(V_QW - 0.2, 380, f"{V_QW:g} V", color=sh, fontsize=fs, ha="right")
    a2.set_xlabel("V across R (V)", color=fg, fontsize=fs + 1); a2.set_ylabel("Power (mW)", color=fg, fontsize=fs + 1)
    a2.set_title("Power vs Voltage (470 Ω)", color=fg, fontsize=fs + 1.5)
    a2.set_xlim(0, 12.8); a2.set_ylim(0, 560); _style(a2, fg, bg)
    a2.legend(loc="upper left", bbox_to_anchor=(0, 0.86), frameon=False, fontsize=fs, labelcolor=fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    for b, (r, t), m, e in zip(SAMPLES, NOM, MEAS, ERR): print(short_name(b), r, t, m, e)
    print("V", V_PTS, "I mA", I_MA, "P", P_VI, "Pform", P_FORM)
    print("Rcalc", R_CALC, "VQW", V_QW, "VHW", V_HW, "P12", P12, "safe", P_SAFE, "chosen", CHOSEN)
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c.png", bg=(15, 23, 36, 255)); graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
