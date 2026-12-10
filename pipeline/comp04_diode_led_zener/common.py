from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import brentq

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

VT = 0.02585  # thermal voltage at room temperature (V)

# ---- Device models (Shockley + series resistance), typical datasheet-like values
#   name: (Is [A], n, Rs [Ω])   — Is chosen so the knee lands where real parts sit
def _is_for(v_at, i_at, n, rs):
    """saturation current so that the diode drops v_at volts at i_at amps (incl. series resistance)"""
    return i_at / np.exp((v_at - i_at * rs) / (n * VT))

DEV = {
    "1N4007 (Si)": (7e-9, 1.9, 0.05),
    "Red LED":     (_is_for(1.95, 0.010, 2.0, 8.0), 2.0, 8.0),
    "Green LED":   (_is_for(2.15, 0.010, 2.2, 10.0), 2.2, 10.0),
    "Blue LED":    (_is_for(3.05, 0.010, 2.6, 12.0), 2.6, 12.0),
}

def v_at(dev, i):
    """forward voltage (V) of a device at current i (A)"""
    Is, n, rs = DEV[dev]
    return n * VT * np.log(i / Is + 1) + i * rs

def i_series(dev, vs, r):
    """current (A) when the device is fed from vs volts through resistor r"""
    return brentq(lambda i: vs - i * r - v_at(dev, i), 1e-12, vs / r)

# Zener 1N4733A (5.1 V, 1 W): smooth-knee breakdown model (same as Exp11)
VZ0, RZ, SK = 5.00, 5.0, 0.05
def iz(v):
    x = (np.asarray(v, float) - VZ0) / SK
    return (SK / RZ) * np.logaddexp(0, x)

# ---- Part B: DMM diode-mode test (test current ≈ 1 mA, open-circuit ≈ 3 V)
I_DMM, V_DMM_OPEN = 1e-3, 3.0
def dmm(dev):
    v = v_at(dev, I_DMM)
    return f"{v:.3f}" if v < V_DMM_OPEN - 0.2 else "OL"
DMM_ROWS = [  # part, red probe on, reading, meaning
    ("1N4007", "Anode (+)", f"{v_at('1N4007 (Si)', I_DMM):.3f}", "Forward: OK"),
    ("1N4007", "Cathode (band)", "OL", "Reverse: block"),
    ("Red LED", "Long leg", f"{v_at('Red LED', I_DMM):.3f}", "Halki si jalti hai"),
    ("Red LED", "Short leg", "OL", "Reverse: block"),
    ("Zener 5V1", "Anode", f"{v_at('1N4007 (Si)', I_DMM):.3f}", "Forward: normal diode jaisa"),
    ("Zener 5V1", "Cathode (band)", "OL", "5.1 V > 3 V test voltage"),
]
V_DMM_SI = v_at("1N4007 (Si)", I_DMM)
V_DMM_RED = v_at("Red LED", I_DMM)
V_DMM_BLUE = v_at("Blue LED", I_DMM)

# ---- Part C: red LED with series resistor, 5 V DC supply
VS = 5.0
R_LIST = [1000, 470, 330, 220, 150, 100]
_rng = np.random.default_rng(204)
I_LED = [round(i_series("Red LED", VS, r) * 1e3 * (1 + _rng.uniform(-0.004, 0.004)), 2) for r in R_LIST]   # mA (DMM)
V_LED = [round(float(v_at("Red LED", i * 1e-3)), 2) for i in I_LED]                                        # V (DMM)
I_CHECK = [round((VS - v) / r * 1e3, 2) for v, r in zip(V_LED, R_LIST)]                                    # (Vs - Vf)/R
I_MAX = 20.0  # mA, typical 5 mm red LED continuous rating
SAFE = ["OK" if i <= 15 else ("Limit pe" if i <= I_MAX else "Zyada!") for i in I_LED]

# design: 15 mA from 5 V and from 12 V
I_DES = 0.015
VF_DES = round(float(v_at("Red LED", I_DES)), 2)
E12 = [100, 120, 150, 180, 220, 270, 330, 390, 470, 560, 680, 820, 1000, 1200]
def next_std(r): return next(x for x in E12 if x >= r)
R5 = round((5 - VF_DES) / I_DES, 1); R5S = next_std(R5); I5 = i_series("Red LED", 5, R5S); P5 = I5 ** 2 * R5S
R12 = round((12 - VF_DES) / I_DES, 1); R12S = next_std(R12); I12 = i_series("Red LED", 12, R12S); P12 = I12 ** 2 * R12S
I_NOR = i_series("Red LED", 5, 1.0)   # "no resistor": only ~1 Ω of wiring

# ---- Part D: zener vs normal diode — reverse connected, 12 V through 1 kΩ
VD_S, RD = 12.0, 1000.0
VZ_REV = round(brentq(lambda v: (VD_S - v) / RD - iz(v), 0, VD_S), 2)
IZ_REV = round((VD_S - VZ_REV) / RD * 1e3, 2)
I_LEAK = 5e-9                                      # 1N4007 reverse leakage at 25 °C (nA level)
VN_REV = round(VD_S - I_LEAK * RD, 2)              # ≈ full supply


def _selfcheck():
    assert 0.55 < V_DMM_SI < 0.62
    assert 1.6 < V_DMM_RED < 1.85
    assert V_DMM_BLUE > 2.7                    # blue LED: many DMMs show OL / very dim
    assert abs(v_at("Red LED", 0.010) - 1.95) < 1e-6
    for i, c in zip(I_LED, I_CHECK): assert abs(i - c) / i < 0.02    # readings obey (Vs - Vf)/R
    assert I_LED[-1] > I_MAX and I_LED[3] < 15.0
    assert R5S == 220 and R12S == 680
    assert P12 < 0.25 and P5 < 0.25
    assert 4.85 < VZ_REV < 5.36 and VN_REV > 11.99
    assert I_NOR > 0.2                          # hundreds of mA -> LED dies
_selfcheck()


def draw_parts(d, s, x, y, fg=(230, 236, 245), accent=(255, 196, 61), lab=(88, 166, 255)):
    """1N4007, 5 mm red LED, glass zener — real-looking with polarity marks"""
    lw = max(2, s(4))
    # 1N4007
    cx = x + s(110)
    d.line([(cx - s(110), y), (cx + s(110), y)], fill=(200, 200, 205), width=lw)
    d.rounded_rectangle([cx - s(55), y - s(24), cx + s(55), y + s(24)], s(8), fill=(30, 30, 34), outline=(90, 90, 95), width=max(1, lw // 2))
    d.rectangle([cx + s(30), y - s(24), cx + s(44), y + s(24)], fill=(200, 200, 205))
    d.text((cx - s(85), y - s(26)), "A +", font=font(s(22), "Bold"), fill=fg, anchor="mm")
    d.text((cx + s(85), y - s(26)), "K", font=font(s(22), "Bold"), fill=accent, anchor="mm")
    d.text((cx, y + s(60)), "1N4007", font=font(s(25), "Bold"), fill=lab, anchor="mt")
    d.text((cx, y + s(92)), "silver band = cathode", font=font(s(18), "Medium"), fill=fg, anchor="mt")
    # LED
    lx = x + s(370)
    d.line([(lx - s(16), y - s(4)), (lx - s(16), y + s(48))], fill=(200, 200, 205), width=lw)
    d.line([(lx + s(16), y - s(4)), (lx + s(16), y + s(28))], fill=(200, 200, 205), width=lw)
    d.pieslice([lx - s(34), y - s(120), lx + s(34), y - s(52)], 180, 360, fill=(225, 40, 40))
    d.rectangle([lx - s(34), y - s(86), lx + s(34), y - s(10)], fill=(225, 40, 40))
    d.rectangle([lx - s(40), y - s(14), lx + s(40), y - s(4)], fill=(190, 30, 30))
    d.line([(lx + s(40), y - s(16)), (lx + s(40), y - s(2))], fill=fg, width=max(1, lw // 2))
    d.text((lx - s(28), y + s(38)), "+ lamba", font=font(s(17), "Bold"), fill=fg, anchor="rm")
    d.text((lx + s(28), y + s(20)), "− chhota", font=font(s(17), "Bold"), fill=accent, anchor="lm")
    d.text((lx, y + s(60)), "Red LED", font=font(s(25), "Bold"), fill=lab, anchor="mt")
    d.text((lx, y + s(92)), "flat edge = cathode", font=font(s(18), "Medium"), fill=fg, anchor="mt")
    # zener (glass)
    zx = x + s(620)
    d.line([(zx - s(100), y), (zx + s(100), y)], fill=(200, 200, 205), width=lw)
    d.rounded_rectangle([zx - s(45), y - s(18), zx + s(45), y + s(18)], s(14), fill=(235, 130, 60), outline=(150, 70, 20), width=max(1, lw // 2))
    d.rectangle([zx + s(22), y - s(18), zx + s(34), y + s(18)], fill=(20, 20, 20))
    d.text((zx, y - s(40)), "5V1", font=font(s(20), "Bold"), fill=fg, anchor="mm")
    d.text((zx, y + s(60)), "Zener 1N4733A", font=font(s(25), "Bold"), fill=lab, anchor="mt")
    d.text((zx, y + s(92)), "black band = cathode", font=font(s(18), "Medium"), fill=fg, anchor="mt")


def _meter(d, s, c, r, letter, color, lw, fs=28):
    x, y = c
    d.ellipse([x - r, y - r, x + r, y + r], outline=color, width=lw)
    d.text((x, y), letter, font=font(s(fs), "Bold"), fill=color, anchor="mm")


def led_sym(d, s, x, y0, y1, color, lw, glow=(255, 90, 90)):
    """vertical LED symbol, anode at top (y0), cathode at bottom (y1)"""
    mid = (y0 + y1) // 2; h = s(34)
    d.line([(x, y0), (x, mid - h)], fill=color, width=lw)
    d.polygon([(x - s(32), mid - h), (x + s(32), mid - h), (x, mid + s(18))], outline=color, fill=None, width=lw)
    d.line([(x - s(34), mid + s(18)), (x + s(34), mid + s(18))], fill=color, width=lw)
    d.line([(x, mid + s(18)), (x, y1)], fill=color, width=lw)
    for k in (0, 1):
        ax, ay = x + s(40), mid - s(18) + k * s(26)
        d.line([(ax, ay), (ax + s(34), ay - s(22))], fill=glow, width=max(2, lw - 1))
        d.polygon([(ax + s(34), ay - s(22)), (ax + s(20), ay - s(20)), (ax + s(30), ay - s(10))], fill=glow)


def resistor_h(d, s, x0, x1, y, color, lw):
    n = 6; w = (x1 - x0) / n
    pts = [(x0, y)] + [(x0 + w * (k + 0.5), y + (s(18) if k % 2 else -s(18))) for k in range(n)] + [(x1, y)]
    d.line(pts, fill=color, width=lw, joint="curve")


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255), label=True):
    W0, H0 = 1100, 560
    W = int(W0 * scale); H = int(H0 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(5))
    def line(a, b, c=fg, w=lw): d.line([a, b], fill=c, width=w)
    def dot(x, y): d.ellipse([x - s(8), y - s(8), x + s(8), y + s(8)], fill=fg)
    TOP, GND, SX, LX, VX = s(150), s(470), s(200), s(760), s(930)
    mid = (TOP + GND) // 2
    # DC source (battery symbol)
    line((SX, TOP), (SX, mid - s(30))); line((SX, mid + s(30)), (SX, GND))
    for k, (w, off) in enumerate([(s(50), -s(30)), (s(26), -s(10)), (s(50), s(10)), (s(26), s(30))]):
        line((SX - w, mid + off), (SX + w, mid + off), accent if k % 2 == 0 else fg, max(3, lw - (0 if k % 2 == 0 else 1)))
    d.text((SX - s(66), mid - s(30)), "+", font=font(s(30), "Bold"), fill=accent, anchor="mm")
    d.multiline_text((SX - s(84), mid + s(20)), "5 V\nDC", font=font(s(24), "Bold"), fill=fg, anchor="rm", align="right")
    # ammeter series
    line((SX, TOP), (s(330), TOP)); _meter(d, s, (s(370), TOP), s(38), "A", meter, lw, 26); line((s(408), TOP), (s(470), TOP))
    d.text((s(370), TOP - s(50)), "DC mA (series)", font=font(s(19), "Bold"), fill=meter, anchor="mb")
    # resistor
    resistor_h(d, s, s(470), s(640), TOP, accent, lw)
    d.text((s(555), TOP - s(34)), "R = 220 Ω", font=font(s(22), "Bold"), fill=accent, anchor="mb")
    line((s(640), TOP), (LX, TOP))
    # LED
    led_sym(d, s, LX, TOP, GND, fg, lw)
    d.text((LX - s(46), mid - s(46)), "A (+)", font=font(s(19), "Bold"), fill=fg, anchor="rm")
    d.text((LX - s(46), mid + s(30)), "K (−)", font=font(s(19), "Bold"), fill=fg, anchor="rm")
    line((SX, GND), (LX, GND))
    # voltmeter across LED
    dot(LX, TOP); dot(LX, GND)
    line((LX, TOP), (VX, TOP)); line((VX, TOP), (VX, mid - s(38)))
    _meter(d, s, (VX, mid), s(38), "V", meter, lw, 26)
    line((VX, mid + s(38)), (VX, GND)); line((VX, GND), (LX, GND))
    d.multiline_text((VX + s(50), mid), "Vf\n(across\nLED)", font=font(s(19), "Bold"), fill=meter, anchor="lm")
    if label:
        d.text((s(20), s(30)), "LED + SERIES RESISTOR:  I = (Vs − Vf) / R", font=font(s(34), "Bold"), fill=accent)
        d.text((s(20), GND + s(36)), "R badlo: 1 kΩ → 100 Ω  •  har baar I aur Vf note karo  •  I ≤ 20 mA rakho", font=font(s(20), "Medium"), fill=meter)
    img.save(path)
    return img


def _style(ax, fg, bg):
    ax.set_facecolor(bg); ax.tick_params(colors=fg)
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
    for sp in ["left", "bottom"]: ax.spines[sp].set_color(fg)
    ax.grid(alpha=0.15, color=fg)


def graph(path, dark=True, size=(12, 5.2)):
    fg, bg, sh = (("#E6ECF5", "#0F1724", "#FF6B6B") if dark else ("#1A2233", "white", "#C92A2A"))
    cols = {"1N4007 (Si)": "#9AA5B8" if dark else "#555F70", "Red LED": "#FF5A5A" if dark else "#D11F1F",
            "Green LED": "#50DC8C" if dark else "#1E8E4E", "Blue LED": "#58A6FF" if dark else "#1F6FD1"}
    vert = size[1] > size[0]
    fig, (a1, a2) = plt.subplots(2 if vert else 1, 1 if vert else 2, figsize=size, dpi=150); fig.patch.set_facecolor(bg)
    fs = 9 if vert else 10.5
    ii = np.linspace(1e-5, 0.030, 300)
    for dev, c in cols.items():
        a1.plot([v_at(dev, i) for i in ii], ii * 1e3, color=c, lw=2.4, label=f"{dev.split()[0] if 'LED' in dev else 'Si'}: {v_at(dev, 0.01):.2f} V")
    a1.axhline(I_MAX, color=sh, lw=1.3, ls="--"); a1.text(0.05, I_MAX + 0.6, "LED max ~20 mA", color=sh, fontsize=fs)
    a1.set_xlabel("Forward voltage Vf (V)", color=fg, fontsize=fs + 1); a1.set_ylabel("Current (mA)", color=fg, fontsize=fs + 1)
    a1.set_title("Har diode ka 'ON' voltage alag", color=fg, fontsize=fs + 1.5); a1.set_xlim(0, 4.6); a1.set_ylim(0, 30); _style(a1, fg, bg)
    a1.legend(loc="lower right", title="Vf @ 10 mA", title_fontsize=fs, frameon=False, fontsize=fs, labelcolor=fg)
    a1.get_legend().get_title().set_color(fg)
    rr = np.linspace(80, 1050, 200)
    a2.plot(rr, [i_series("Red LED", VS, r) * 1e3 for r in rr], color=cols["Red LED"], lw=2.4, label="I = (5 − Vf) / R")
    a2.plot(R_LIST, I_LED, "o", color=fg, ms=6, label="sample readings")
    a2.axhline(I_MAX, color=sh, lw=1.3, ls="--")
    a2.fill_between(rr, I_MAX, 40, color=sh, alpha=0.12)
    a2.text(560, I_MAX + 1.5, "Danger zone: LED garam / fuse", color=sh, fontsize=fs)
    a2.annotate(f"220 Ω → {I_LED[3]:g} mA ✓", (220, I_LED[3]), (420, 17), color=fg, fontsize=fs, arrowprops=dict(arrowstyle="->", color=fg))
    a2.set_xlabel("Series resistor R (Ω)", color=fg, fontsize=fs + 1); a2.set_ylabel("LED current (mA)", color=fg, fontsize=fs + 1)
    a2.set_title("Red LED @ 5 V: resistor current set karta hai", color=fg, fontsize=fs + 1.5); a2.set_xlim(0, 1050); a2.set_ylim(0, 35); _style(a2, fg, bg)
    a2.legend(loc="upper right", frameon=False, fontsize=fs, labelcolor=fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print("DMM", DMM_ROWS, "blue", round(V_DMM_BLUE, 3))
    print("R", R_LIST, "I", I_LED, "V", V_LED, "check", I_CHECK, SAFE)
    print("design Vf", VF_DES, "R5", R5, R5S, round(I5 * 1e3, 2), round(P5, 4), "R12", R12, R12S, round(I12 * 1e3, 2), round(P12, 4))
    print("no R", round(I_NOR * 1e3), "mA; zener rev", VZ_REV, IZ_REV, "normal rev", VN_REV)
    for dvc in DEV: print(dvc, round(float(v_at(dvc, 0.01)), 3), round(float(v_at(dvc, 0.02)), 3))
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c.png", bg=(15, 23, 36, 255)); graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
    im = Image.new("RGB", (900, 360), (15, 23, 36)); draw_parts(ImageDraw.Draw(im), lambda v: v, 40, 180); im.save(f"{o}/t.png")
