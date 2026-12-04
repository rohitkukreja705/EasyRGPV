from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- 1 kVA, 230/115 V, 50 Hz single-phase transformer
#  Part A: turns ratio (secondary open, variac raises V1)
#  Part B: direct load test with resistive (lamp) load at rated V1 = 230 V
S_RATED = 1000.0          # VA
V1R, V2R = 230.0, 115.0   # V
KR = V2R / V1R            # transformation ratio K = N2/N1 = 0.5
PI = 30.0                 # W, iron (core) loss at rated voltage
PCU_FL = 50.0             # W, full-load copper loss
I2FL = S_RATED / V2R      # A, rated secondary current
R02 = PCU_FL / I2FL ** 2  # ohm, equivalent resistance referred to secondary
I0 = 0.2                  # A, no-load current at 230 V
PHI0 = np.arccos(PI / (V1R * I0))

# Part A
V1A = [50, 100, 150, 200, 230]
_ea = [0.004, -0.002, 0.002, -0.001, 0.0]
V2A_M = [round(v * KR * (1 + e), 1) for v, e in zip(V1A, _ea)]
KA_M = [round(v2 / v1, 3) for v1, v2 in zip(V1A, V2A_M)]
K_AVG = round(sum(KA_M) / len(KA_M), 3)

# Part B (resistive load, upf): V2 = E2 - I2*R02 (leakage reactance drop is ~in quadrature, neglected)
I2S = [0.0, 1.5, 3.0, 4.5, 6.0, 7.5, 8.7]
N = len(I2S)


def v2(i2): return V2R - i2 * R02
def p2(i2): return v2(i2) * i2
def pcu(i2): return i2 ** 2 * R02
def p1(i2): return p2(i2) + PI + pcu(i2)
def eta(i2): return 100 * p2(i2) / p1(i2) if i2 else 0.0
def i1(i2):
    i1c = i2 * KR + I0 * complex(np.cos(PHI0), -np.sin(PHI0))   # referred load current + no-load current
    return abs(i1c)


I2_TEXT = I2FL * np.sqrt(PI / PCU_FL)            # textbook: Cu loss = iron loss (assumes constant V2)
_g = np.linspace(0.1, 10, 100001)
I2_MAXETA = float(_g[np.argmax([eta(x) for x in _g])])   # exact peak (V2 drops a little with load)
assert abs(I2_MAXETA - I2_TEXT) < 0.3 and abs(pcu(I2_MAXETA) - PI) < 3
# energy balance: input = output + losses
for i in I2S: assert abs(p1(i) - (v2(i) * i + PI + i * i * R02)) < 1e-9

_e = {"i1": [0.0, 0.004, -0.003, 0.002, -0.002, 0.001, 0.003],
      "w1": [0.0, 0.0005, -0.0004, 0.0003, -0.0002, 0.0002, 0.0004],
      "v2": [0.0, 0.0005, -0.0004, 0.0002, 0.0003, -0.0003, 0.0002],
      "i2": [0.0, 0.002, -0.001, 0.001, 0.0, 0.0, 0.001],
      "w2": [0.0, -0.0003, 0.0002, -0.0002, 0.0001, 0.0, -0.0004]}
V1_M = [230.0] * N
I1_M = [round(i1(i) * (1 + e), 2) for i, e in zip(I2S, _e["i1"])]
W1_M = [round(p1(i) * (1 + e), 1) for i, e in zip(I2S, _e["w1"])]
V2_M = [round(v2(i) * (1 + e), 1) for i, e in zip(I2S, _e["v2"])]
I2_M = [round(i * (1 + e), 2) for i, e in zip(I2S, _e["i2"])]
W2_M = [round(p2(i) * (1 + e), 1) for i, e in zip(I2S, _e["w2"])]
ETA_M = [round(100 * w2 / w1, 2) for w1, w2 in zip(W1_M, W2_M)]
LOSS_M = [round(w1 - w2, 1) for w1, w2 in zip(W1_M, W2_M)]
KMAX = int(np.argmax(ETA_M))
KFL = N - 1

# worked example: full load row
F_W1, F_W2, F_ETA, F_LOSS = W1_M[KFL], W2_M[KFL], ETA_M[KFL], LOSS_M[KFL]
F_PCU = round(F_LOSS - W1_M[0], 1)               # Cu loss = total loss - no-load input (≈ iron loss)
ETA_MAX_T = round(eta(I2_MAXETA), 2)
P2_MAXETA = round(p2(I2_MAXETA))
REG = round((V2R - V2_M[KFL]) / V2_M[KFL] * 100, 2)  # % regulation (upf, from readings)


def _selfcheck():
    assert all(abs(k - KR) < 0.003 for k in KA_M) and abs(K_AVG - 0.5) < 0.002
    assert W2_M[0] == 0 and abs(W1_M[0] - PI) < 0.5          # no-load input = iron loss
    for k in range(1, N):
        assert abs(ETA_M[k] - eta(I2S[k])) < 0.1, k
        assert I1_M[k] < 5 and I2_M[k] < 10                    # meter ranges
    assert I2S[KMAX] == 6.0 and 6.4 < I2_MAXETA < 6.6
    assert abs(F_PCU - pcu(8.7)) < 1.0
_selfcheck()


def _meter(d, s, c, r, letter, color, lw, fs=32):
    x, y = c
    d.ellipse([x - r, y - r, x + r, y + r], outline=color, width=lw)
    d.text((x, y), letter, font=font(s(fs), "Bold"), fill=color, anchor="mm")


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255)):
    W, H = int(1060 * scale), int(640 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(5))
    T, B = s(250), s(560)
    r = s(32)

    def line(a, b, c=fg): d.line([a, b], fill=c, width=lw)
    def dot(x, y): d.ellipse([x - s(8), y - s(8), x + s(8), y + s(8)], fill=fg)
    def dashed(x, y0, y1, c=meter):
        n = 12
        for k in range(0, n, 2):
            d.line([(x, y0 + (y1 - y0) * k / n), (x, y0 + (y1 - y0) * (k + 1) / n)], fill=c, width=max(2, lw - 2))

    SX = s(85); cy = (T + B) // 2
    d.ellipse([SX - s(40), cy - s(40), SX + s(40), cy + s(40)], outline=fg, width=lw)
    xs = np.linspace(-s(24), s(24), 40)
    d.line([(SX + x, cy - s(14) * np.sin(x / s(24) * np.pi)) for x in xs], fill=accent, width=max(2, lw - 1))
    line((SX, T), (SX, cy - s(40))); line((SX, cy + s(40)), (SX, B))
    d.multiline_text((SX, B + s(16)), "Variac\n230 V, 50 Hz", font=font(s(20)), fill=fg, anchor="ma", align="center")
    # primary side meters
    W1X, A1X, V1X, P = s(180), s(270), s(355), s(450)
    line((SX, T), (W1X - r, T)); _meter(d, s, (W1X, T), r, "W", meter, lw); line((W1X + r, T), (A1X - r, T))
    _meter(d, s, (A1X, T), r, "A", meter, lw); line((A1X + r, T), (P, T))
    dashed(W1X, T + r, B); dot(W1X, B)
    dot(V1X, T); line((V1X, T), (V1X, cy - r)); _meter(d, s, (V1X, cy), r, "V", meter, lw); line((V1X, cy + r), (V1X, B)); dot(V1X, B)
    for x, t in [(W1X, "W1"), (A1X, "A1")]: d.text((x, T - r - s(8)), t, font=font(s(24), "Bold"), fill=accent, anchor="mb")
    d.text((V1X + r + s(8), cy), "V1", font=font(s(24), "Bold"), fill=accent, anchor="lm")
    # transformer
    S2 = s(610); C0, C1 = s(518), s(542)
    y0, y1 = cy - s(100), cy + s(100)
    line((P, T), (P, y0)); line((P, y1), (P, B)); line((SX, B), (P, B))
    n = 5; bh = (y1 - y0) / n
    for k in range(n):
        d.arc([P - bh / 2, y0 + k * bh, P + bh / 2, y0 + (k + 1) * bh], 270, 90, fill=accent, width=lw)
        d.arc([S2 - bh / 2, y0 + k * bh, S2 + bh / 2, y0 + (k + 1) * bh], 90, 270, fill=accent, width=lw)
    for x in (C0, C1): d.line([(x, y0 - s(10)), (x, y1 + s(10))], fill=fg, width=lw)
    d.text(((C0 + C1) // 2, y0 - s(24)), "1 kVA", font=font(s(22), "Bold"), fill=accent, anchor="mb")
    d.text(((C0 + C1) // 2, y1 + s(20)), "230 / 115 V", font=font(s(22), "Bold"), fill=accent, anchor="mt")
    d.text((P - s(20), y0 - s(8)), "N1", font=font(s(22), "Bold"), fill=accent, anchor="rb")
    d.text((S2 + s(20), y0 - s(8)), "N2", font=font(s(22), "Bold"), fill=accent, anchor="lb")
    # secondary side
    A2X, W2X, V2X, LX = s(700), s(790), s(875), s(985)
    line((S2, y0), (S2, T)); line((S2, y1), (S2, B))
    line((S2, T), (A2X - r, T)); _meter(d, s, (A2X, T), r, "A", meter, lw); line((A2X + r, T), (W2X - r, T))
    _meter(d, s, (W2X, T), r, "W", meter, lw); line((W2X + r, T), (LX, T))
    dashed(W2X, T + r, B); dot(W2X, B)
    for x, t in [(A2X, "A2"), (W2X, "W2")]: d.text((x, T - r - s(8)), t, font=font(s(24), "Bold"), fill=accent, anchor="mb")
    dot(V2X, T); line((V2X, T), (V2X, cy - r)); _meter(d, s, (V2X, cy), r, "V", meter, lw); line((V2X, cy + r), (V2X, B)); dot(V2X, B)
    d.text((V2X - r - s(8), cy), "V2", font=font(s(24), "Bold"), fill=accent, anchor="rm")
    # lamp load: box with lamps
    bx0, bx1 = LX - s(38), LX + s(38)
    line((LX, T), (LX, cy - s(80))); line((LX, cy + s(80)), (LX, B)); line((S2, B), (LX, B))
    d.rounded_rectangle([bx0, cy - s(80), bx1, cy + s(80)], s(10), outline=accent, width=lw)
    for yy in (cy - s(42), cy, cy + s(42)):
        rr = s(15)
        d.ellipse([LX - rr, yy - rr, LX + rr, yy + rr], outline=accent, width=max(2, lw - 2))
        d.line([(LX - rr * 0.7, yy - rr * 0.7), (LX + rr * 0.7, yy + rr * 0.7)], fill=accent, width=max(2, lw - 2))
        d.line([(LX - rr * 0.7, yy + rr * 0.7), (LX + rr * 0.7, yy - rr * 0.7)], fill=accent, width=max(2, lw - 2))
    d.multiline_text((LX, B + s(16)), "Lamp\nload", font=font(s(20)), fill=fg, anchor="ma", align="center")
    d.text((s(30), s(40)), "Primary (input) side", font=font(s(24), "Medium"), fill=meter)
    d.text((s(640), s(40)), "Secondary (output) side", font=font(s(24), "Medium"), fill=meter)
    d.text((s(30), s(76)), "W: CC series, PC across (dashed)", font=font(s(22), "Medium"), fill=meter)
    img.save(path)
    return img


def graph(path, dark=True, size=(12, 5.4)):
    fg = "#E6ECF5" if dark else "#1A2233"
    bg = "#0F1724" if dark else "white"
    c1 = "#FFC43D" if dark else "#D9480F"
    c2 = "#58A6FF" if dark else "#1F6FD1"
    c3 = "#50DC8C" if dark else "#1E8E4E"
    vert = size[1] > size[0]
    fig, (a1, a2) = plt.subplots(2 if vert else 1, 1 if vert else 2, figsize=size, dpi=150,
                                 gridspec_kw={"width_ratios": [1, 1.5]} if not vert else None)
    fig.patch.set_facecolor(bg)
    a1.plot([0, 240], [0, 120], color=c2, lw=2, alpha=0.7, label="Theory: V2 = 0.5 V1")
    a1.plot(V1A, V2A_M, "o", color=c1, ms=9, label="Measured", zorder=3)
    a1.set_xlabel("Primary voltage V1 (V)", color=fg, fontsize=12); a1.set_ylabel("Secondary V2 (V)", color=fg, fontsize=12)
    a1.set_title(f"Turns ratio: slope K = {K_AVG}", color=fg, fontsize=13)
    a1.set_xlim(0, 240); a1.set_ylim(0, 125)
    xx = np.linspace(0.05, 9.6, 400)
    a2.plot([p2(x) for x in xx], [eta(x) for x in xx], color=c2, lw=2.4, alpha=0.8, label="Theory η")
    a2.plot(W2_M[1:], ETA_M[1:], "o", color=c1, ms=9, label="Measured η = W2/W1", zorder=3)
    a2.axvline(p2(I2_MAXETA), color=c3, ls="--", lw=1.6)
    a2.text(p2(I2_MAXETA) - 15, 86.2, f"ηmax ≈ {ETA_MAX_T:.2f} %\nCu loss ≈ Iron loss\n(W2 ≈ {P2_MAXETA} W)", color=c3,
            fontsize=10.5, fontweight="bold", ha="right")
    a2.set_xlabel("Output power W2 (W)", color=fg, fontsize=12); a2.set_ylabel("Efficiency η (%)", color=fg, fontsize=12)
    a2.set_title("Direct load test: η vs output", color=fg, fontsize=13)
    a2.set_xlim(0, 1020); a2.set_ylim(80, 95)
    for ax in (a1, a2):
        ax.set_facecolor(bg); ax.tick_params(colors=fg)
        for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
        for sp in ["left", "bottom"]: ax.spines[sp].set_color(fg)
        ax.grid(alpha=0.15, color=fg)
        lg = ax.legend(loc="lower right", frameon=False, fontsize=10.5)
        for t in lg.get_texts(): t.set_color(fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print("I2_TEXT", I2_TEXT, "pcu@max", pcu(I2_MAXETA), "R02", R02, "I2FL", I2FL, "I2maxeta", I2_MAXETA, "etamax", ETA_MAX_T, P2_MAXETA, "phi0", np.degrees(PHI0))
    print("A", V1A, V2A_M, KA_M, K_AVG)
    for k in range(N):
        i = I2S[k]
        print(i, round(i1(i), 3), round(p1(i), 2), round(v2(i), 2), round(p2(i), 2), round(eta(i), 3), "|",
              I1_M[k], W1_M[k], V2_M[k], I2_M[k], W2_M[k], ETA_M[k], LOSS_M[k])
    print("FL", F_W1, F_W2, F_ETA, F_LOSS, F_PCU, "REG", REG, "KMAX", KMAX)
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c8.png", bg=(15, 23, 36, 255)); graph(f"{o}/g8.png"); graph(f"{o}/g8v.png", size=(6.6, 7.4))
