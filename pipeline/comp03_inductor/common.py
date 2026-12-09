from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- Part A: reading small inductor markings (value in µH)
CC = {"black": 0, "brown": 1, "red": 2, "orange": 3, "yellow": 4, "green": 5, "blue": 6, "violet": 7, "grey": 8, "white": 9}
CTOL = {"gold": 5, "silver": 10}
RGB = {"black": (25, 25, 25), "brown": (125, 72, 32), "red": (214, 34, 34), "orange": (245, 132, 20), "yellow": (248, 222, 30),
       "violet": (145, 65, 205), "gold": (212, 175, 55), "silver": (195, 195, 200)}

def colour_uh(bands):
    """colour-coded (axial) inductor: digit digit multiplier tolerance -> (µH, tol %)"""
    return (CC[bands[0]] * 10 + CC[bands[1]]) * 10 ** CC[bands[2]], CTOL[bands[3]]

def smd_uh(code):
    """SMD: '101' -> 100 µH ; '4R7' -> 4.7 µH (R = decimal point)"""
    if "R" in code: return float(code.replace("R", "."))
    return int(code[:2]) * 10 ** int(code[2])

def fmt_l(uh):
    if uh >= 1e6: return f"{uh / 1e6:g} H"
    if uh >= 1e3: return f"{uh / 1e3:g} mH"
    return f"{uh:g} µH"

MARKS = [("colour", ["brown", "black", "black", "silver"]), ("colour", ["red", "red", "brown", "gold"]),
         ("smd", "101"), ("smd", "4R7"), ("smd", "472")]
def mark_val(mk):
    kind, v = mk
    if kind == "colour":
        uh, t = colour_uh(v); return fmt_l(uh), f"±{t}%"
    return fmt_l(smd_uh(v)), "—"
MARK_VAL = [mark_val(mk) for mk in MARKS]
def mark_txt(mk):
    return "-".join(b.capitalize() for b in mk[1]) if mk[0] == "colour" else f'SMD "{mk[1]}"'

# ---- Part B: iron-core choke, V-I method.  True values (unknown to the student): L = 1.2 H, r = 38 Ω
L_TRUE, R_TRUE, FREQ = 1.2, 38.0, 50.0
XL_TRUE = 2 * np.pi * FREQ * L_TRUE
Z_TRUE = float(np.hypot(R_TRUE, XL_TRUE))
_rng = np.random.default_rng(203)
# DC test (6 V DC supply)
V_DC = 6.0
I_DC = round(V_DC / R_TRUE * 1e3 * (1 + _rng.uniform(-0.003, 0.003)), 1)        # mA
R_MEAS = round(V_DC / (I_DC * 1e-3), 1)                                         # Ω
# AC test via variac, 50 Hz
V_AC = [20.0, 30.0, 40.0, 50.0, 60.0]
I_AC = [round(v / Z_TRUE * 1e3 * (1 + _rng.uniform(-0.004, 0.004)), 1) for v in V_AC]   # mA (rms)
Z_EACH = [round(v / (i * 1e-3), 1) for v, i in zip(V_AC, I_AC)]
Z_AVG = round(float(np.mean(Z_EACH)), 1)
XL = round(float(np.sqrt(Z_AVG ** 2 - R_MEAS ** 2)), 1)
L_MEAS = round(XL / (2 * np.pi * FREQ), 3)
L_WRONG = round(Z_AVG / (2 * np.pi * FREQ), 3)          # mistake: r ignore karke
PHI = round(float(np.degrees(np.arctan(XL / R_MEAS))), 1)
PF = round(R_MEAS / Z_AVG, 3)
QF = round(XL / R_MEAS, 1)
E_DC = 0.5 * L_MEAS * (I_DC * 1e-3) ** 2                 # J stored at DC test current
XL100 = 2 * np.pi * 100 * L_MEAS


def _selfcheck():
    assert colour_uh(["brown", "black", "black", "silver"]) == (10, 10)
    assert colour_uh(["red", "red", "brown", "gold"]) == (220, 5)
    assert smd_uh("101") == 100 and smd_uh("4R7") == 4.7 and smd_uh("472") == 4700
    assert abs(R_MEAS - R_TRUE) < 0.5
    assert abs(Z_AVG - Z_TRUE) / Z_TRUE < 0.005
    assert abs(L_MEAS - L_TRUE) / L_TRUE < 0.01
    assert 155 < I_DC < 160 and 155 < I_AC[-1] < 161            # 6 V DC ~ 60 V AC current
    assert 83 < PHI < 86 and 9 < QF < 11
_selfcheck()


def _meter(d, s, c, r, letter, color, lw, fs=28):
    x, y = c
    d.ellipse([x - r, y - r, x + r, y + r], outline=color, width=lw)
    d.text((x, y), letter, font=font(s(fs), "Bold"), fill=color, anchor="mm")


def coil_v(d, s, x, y0, y1, n, color, lw, core=None):
    """vertical coil (bumps to the right) from y0 to y1, optional iron core lines"""
    h = (y1 - y0) / n; bw = s(26)
    for k in range(n):
        d.arc([x - bw, y0 + k * h, x + bw, y0 + (k + 1) * h], 270, 90, fill=color, width=lw)
    if core:
        for dx in (s(40), s(52)):
            d.line([(x + dx, y0 + s(4)), (x + dx, y1 - s(4))], fill=core, width=max(2, lw - 1))


def draw_types(d, s, x, y, fg=(230, 236, 245), accent=(255, 196, 61), lab=(88, 166, 255)):
    """air-core coil, ferrite toroid, colour-coded axial, iron-core choke"""
    lw = max(2, s(4)); cu = (205, 120, 60)
    # air core
    ax = x + s(70)
    for k in range(6):
        d.ellipse([ax - s(40), y - s(70) + k * s(22), ax + s(40), y - s(50) + k * s(22)], outline=cu, width=lw)
    d.line([(ax - s(40), y - s(60)), (ax - s(40), y + s(100))], fill=cu, width=lw)
    d.line([(ax + s(40), y + s(50)), (ax + s(40), y + s(100))], fill=cu, width=lw)
    d.text((ax, y + s(130)), "Air core", font=font(s(25), "Bold"), fill=lab, anchor="mt")
    d.text((ax, y + s(162)), "nH–µH, RF", font=font(s(19), "Medium"), fill=fg, anchor="mt")
    # ferrite toroid
    tx = x + s(260)
    d.ellipse([tx - s(70), y - s(70), tx + s(70), y + s(70)], fill=(60, 60, 70), outline=(20, 20, 25), width=lw)
    d.ellipse([tx - s(30), y - s(30), tx + s(30), y + s(30)], fill=(15, 23, 36))
    for k in range(14):
        a = np.radians(k * 360 / 14)
        d.line([(tx + s(26) * np.cos(a), y + s(26) * np.sin(a)), (tx + s(74) * np.cos(a), y + s(74) * np.sin(a))], fill=cu, width=lw)
    d.text((tx, y + s(130)), "Ferrite toroid", font=font(s(25), "Bold"), fill=lab, anchor="mt")
    d.text((tx, y + s(162)), "µH–mH, SMPS", font=font(s(19), "Medium"), fill=fg, anchor="mt")
    # colour coded axial (10 µH)
    cx = x + s(470)
    d.line([(cx - s(100), y), (cx + s(100), y)], fill=fg, width=lw)
    d.rounded_rectangle([cx - s(62), y - s(30), cx + s(62), y + s(30)], s(30), fill=(70, 140, 110), outline=(25, 70, 50), width=lw)
    for b, xx in zip(["brown", "black", "black", "silver"], [-36, -16, 4, 38]):
        d.rectangle([cx + s(xx) - s(6), y - s(27), cx + s(xx) + s(6), y + s(27)], fill=RGB[b])
    d.text((cx, y + s(130)), "Colour coded", font=font(s(25), "Bold"), fill=lab, anchor="mt")
    d.text((cx, y + s(162)), "10 µH ±10%", font=font(s(19), "Medium"), fill=fg, anchor="mt")
    # iron core choke
    ix = x + s(690)
    d.rectangle([ix - s(70), y - s(80), ix + s(70), y + s(80)], fill=(95, 100, 110), outline=(30, 30, 35), width=lw)
    for k in range(7):
        d.line([(ix - s(70), y - s(80) + k * s(26)), (ix + s(70), y - s(80) + k * s(26))], fill=(60, 62, 70), width=max(1, lw // 2))
    d.rounded_rectangle([ix - s(42), y - s(55), ix + s(42), y + s(55)], s(10), fill=cu, outline=(120, 60, 20), width=lw)
    d.line([(ix - s(20), y + s(80)), (ix - s(20), y + s(108))], fill=fg, width=lw)
    d.line([(ix + s(20), y + s(80)), (ix + s(20), y + s(108))], fill=fg, width=lw)
    d.text((ix, y + s(130)), "Iron core choke", font=font(s(25), "Bold"), fill=lab, anchor="mt")
    d.text((ix, y + s(162)), "0.1–10 H, 50 Hz", font=font(s(19), "Medium"), fill=accent, anchor="mt")


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255), label=True):
    W0, H0 = 1100, 560
    W = int(W0 * scale); H = int(H0 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(5))
    def line(a, b, c=fg, w=lw): d.line([a, b], fill=c, width=w)
    def dot(x, y): d.ellipse([x - s(8), y - s(8), x + s(8), y + s(8)], fill=fg)
    TOP, GND, SX, LX, VX = s(150), s(470), s(200), s(700), s(880)
    mid = (TOP + GND) // 2
    # AC source (variac output)
    line((SX, TOP), (SX, mid - s(50))); line((SX, mid + s(50)), (SX, GND))
    d.ellipse([SX - s(50), mid - s(50), SX + s(50), mid + s(50)], outline=accent, width=lw)
    xs = np.linspace(-s(30), s(30), 40)
    d.line([(SX + v, mid - s(18) * np.sin(np.pi * v / s(30))) for v in xs], fill=accent, width=max(2, lw - 1))
    d.multiline_text((SX - s(66), mid), "Variac\n0–60 V\n50 Hz", font=font(s(21), "Bold"), fill=fg, anchor="rm", align="right")
    # ammeter series
    line((SX, TOP), (s(400), TOP)); _meter(d, s, (s(440), TOP), s(38), "A", meter, lw, 26); line((s(478), TOP), (LX, TOP))
    d.text((s(440), TOP - s(50)), "AC mA (series)", font=font(s(19), "Bold"), fill=meter, anchor="mb")
    # choke
    line((LX, TOP), (LX, s(220)))
    coil_v(d, s, LX, s(220), s(400), 6, accent, lw, core=fg)
    line((LX, s(400)), (LX, GND))
    d.multiline_text((LX - s(40), mid), "Choke\nL, r", font=font(s(22), "Bold"), fill=accent, anchor="rm", align="right")
    line((SX, GND), (LX, GND))
    # voltmeter across choke
    dot(LX, s(190)); dot(LX, s(430))
    line((LX, s(190)), (VX, s(190))); line((VX, s(190)), (VX, mid - s(38)))
    _meter(d, s, (VX, mid), s(38), "V", meter, lw, 26)
    line((VX, mid + s(38)), (VX, s(430))); line((VX, s(430)), (LX, s(430)))
    d.multiline_text((VX + s(50), mid), "AC V\n(parallel)", font=font(s(19), "Bold"), fill=meter, anchor="lm")
    if label:
        d.text((s(20), s(30)), "INDUCTOR: L BY V-I METHOD  (Z = V / I)", font=font(s(34), "Bold"), fill=accent)
        d.text((s(20), GND + s(36)), "Step 1: 6 V DC + DC meters → r   •   Step 2: variac AC + AC meters → Z   •   XL = √(Z² − r²)", font=font(s(20), "Medium"), fill=meter)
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
    vv = np.linspace(0, 65, 100)
    a1.plot(vv, vv / Z_AVG * 1e3, color=c1, lw=2.4, label=f"AC 50 Hz: slope → Z = {Z_AVG:g} Ω")
    a1.plot(V_AC, I_AC, "o", color=c1, ms=6)
    vd = np.linspace(0, 6.5, 20)
    a1.plot(vd, vd / R_MEAS * 1e3, color=c2, lw=2.4, label=f"DC: slope → r = {R_MEAS:g} Ω")
    a1.plot([V_DC], [I_DC], "o", color=c2, ms=7)
    a1.annotate(f"6 V DC → {I_DC:g} mA", (V_DC, I_DC), (14, 172), color=c2, fontsize=fs, arrowprops=dict(arrowstyle="->", color=c2))
    a1.annotate(f"60 V AC → {I_AC[-1]:g} mA", (V_AC[-1], I_AC[-1]), (10, 128), color=c1, fontsize=fs, arrowprops=dict(arrowstyle="->", color=c1))
    a1.set_xlabel("Voltage across choke (V)", color=fg, fontsize=fs + 1); a1.set_ylabel("Current (mA)", color=fg, fontsize=fs + 1)
    a1.set_title("Same coil: DC vs AC", color=fg, fontsize=fs + 1.5); a1.set_xlim(0, 65); a1.set_ylim(0, 200); _style(a1, fg, bg)
    a1.legend(loc="lower right", frameon=False, fontsize=fs, labelcolor=fg)
    ff = np.linspace(0, 200, 100)
    a2.plot(ff, 2 * np.pi * ff * L_MEAS, color=c3, lw=2.4, label=f"XL = 2πfL  (L = {L_MEAS:g} H)")
    a2.plot([FREQ], [XL], "o", color=sh, ms=8, label=f"measured: {XL:g} Ω @ 50 Hz")
    a2.axhline(R_MEAS, color=c2, lw=1.5, ls="--", label=f"r = {R_MEAS:g} Ω (frequency se nahi badalta)")
    a2.set_xlabel("Frequency f (Hz)", color=fg, fontsize=fs + 1); a2.set_ylabel("Ω", color=fg, fontsize=fs + 1)
    a2.set_title("Reactance badhta hai frequency ke saath", color=fg, fontsize=fs + 1.5); a2.set_xlim(0, 200); a2.set_ylim(0, 1600); _style(a2, fg, bg)
    a2.legend(loc="upper left", frameon=False, fontsize=fs, labelcolor=fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print("marks", [(mark_txt(m), v) for m, v in zip(MARKS, MARK_VAL)])
    print("DC", V_DC, I_DC, "r", R_MEAS)
    print("AC V", V_AC, "I", I_AC, "Z", Z_EACH, "Zavg", Z_AVG, "Ztrue", round(Z_TRUE, 1))
    print("XL", XL, "L", L_MEAS, "Lwrong", L_WRONG, "phi", PHI, "pf", PF, "Q", QF, "E mJ", round(E_DC * 1e3, 2), "XL100", round(XL100, 1))
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c.png", bg=(15, 23, 36, 255)); graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
    im = Image.new("RGB", (900, 420), (15, 23, 36)); draw_types(ImageDraw.Draw(im), lambda v: v, 40, 150); im.save(f"{o}/t.png")
