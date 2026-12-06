from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import brentq

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- Zener diode 1N4733A (5.1 V nominal, ±5 %, 1 W), room temperature
#  Reverse (breakdown) side: smooth knee, I = (S/RZ) * ln(1 + exp((V - VZ0)/S))
#  -> far above the knee V ≈ VZ0 + I*RZ (RZ = dynamic resistance), near the knee rd is much larger.
#  Forward side: ordinary Si junction, Shockley equation.
VZ0 = 5.00           # V, knee-model breakdown voltage
RZ = 5.0             # ohm, dynamic resistance well above the knee
SK = 0.05            # V, knee softness
IS, NVT = 2e-9, 1.75 * 0.02585

def iz(v):            # A, reverse current at reverse voltage v (>= 0)
    x = (np.asarray(v, float) - VZ0) / SK
    return (SK / RZ) * np.logaddexp(0, x)

def i_f(v): return IS * (np.exp(v / NVT) - 1)

def v_of_iz(i):       # reverse voltage for a given zener current (A)
    return brentq(lambda v: iz(v) - i, 0, 10)

# ---------- Part A: reverse V-I, supply 0-15 V through RA = 1 kOhm
RA = 1000.0
VSA = [0, 1, 2, 3, 4, 4.5, 5, 5.5, 6, 7, 8, 10, 12, 15]          # supply settings (V)
_va = [brentq(lambda v: (vs - v) / RA - iz(v), 0, vs) if vs else 0.0 for vs in VSA]
VZ_M = [round(v, 2) for v in _va]                                # V (DMM 0.01 V)
IZ_M = [round(float(iz(v)) * 1e3, 2) for v in _va]                # mA (DMM 0.01 mA)
NA = len(VSA)

# forward side (short table)
VF = [0.0, 0.2, 0.4, 0.6, 0.65, 0.7]
IF_M = [round(float(i_f(v)) * 1e3, 2) for v in VF]

# derived from readings
KA = next(k for k, i in enumerate(IZ_M) if i >= 1.0)             # first reading with Iz >= 1 mA (knee crossed)
VZ_KNEE = VZ_M[KA]
P1, P2 = NA - 3, NA - 1                                         # 7 mA ... 10 mA region
RZ_M = round((VZ_M[P2] - VZ_M[P1]) / ((IZ_M[P2] - IZ_M[P1]) * 1e-3), 1)   # dynamic resistance (ohm)

# ---------- Part B: shunt regulator, RS = 220 ohm (1 W), zener || RL
RS = 220.0
def vout(vin, rl):     # rl = None -> no load
    g = (lambda v: (vin - v) / RS - iz(v)) if rl is None else (lambda v: (vin - v) / RS - iz(v) - v / rl)
    return brentq(g, 0, vin)

# line regulation: RL = 1 k fixed, Vin varied
RL_LINE = 1000.0
VIN = [6, 7, 8, 9, 10, 12, 14, 15]
_vl = [vout(v, RL_LINE) for v in VIN]
VO_L = [round(v, 2) for v in _vl]
IZ_L = [round(float(iz(v)) * 1e3, 1) for v in _vl]
LA, LB = VIN.index(8), VIN.index(15)
LINE_REG = round((VO_L[LB] - VO_L[LA]) / (VIN[LB] - VIN[LA]) * 1e3, 1)              # mV per V
LINE_PCT = round((VO_L[LB] - VO_L[LA]) / VO_L[LA] * 100, 2)                         # % change over 8-15 V

# load regulation: Vin = 12 V fixed, RL varied
VIN_LOAD = 12.0
RLS = [None, 2000, 1000, 680, 470, 330, 220, 120]
_vd = [vout(VIN_LOAD, r) for r in RLS]
VO_D = [round(v, 2) for v in _vd]
IL_D = [0.0 if r is None else round(v / r * 1e3, 1) for v, r in zip(_vd, RLS)]
IZ_D = [round(float(iz(v)) * 1e3, 1) for v in _vd]
FL = RLS.index(220)
V_NL, V_FL = VO_D[0], VO_D[FL]
LOAD_PCT = round((V_NL - V_FL) / V_FL * 100, 2)
IS_12 = (VIN_LOAD - V_NL) / RS * 1e3                                                # mA through RS
RL_MIN = round(V_FL / ((IS_12 - 1.0) * 1e-3))                                       # keep Iz >= 1 mA
PZ_MAX = max(float(iz(v)) * v for v in _vd + _vl)                                   # W
PRS_MAX = max((VIN[LB] - _vl[LB]) ** 2, (VIN_LOAD - _vd[0]) ** 2) / RS              # W in RS


def _selfcheck():
    assert all(a <= b for a, b in zip(IZ_M, IZ_M[1:])) and all(a <= b for a, b in zip(VZ_M, VZ_M[1:]))
    assert IZ_M[VSA.index(4)] < 0.05 and 4.85 <= VZ_M[-1] <= 5.36           # within 5.1 V ±5 %
    assert 4 < RZ_M < 25
    assert all(abs(VSA[k] - VZ_M[k] - IZ_M[k] * 1e-3 * RA) < 0.02 for k in range(NA))   # KVL on each reading
    assert VO_L[0] < VO_L[LA] - 0.05                                       # 6 V: out of regulation
    assert LINE_REG < 40 and LOAD_PCT < 4
    assert VO_D[-1] < V_FL - 0.5                                           # 120 ohm: regulation lost
    assert PZ_MAX < 0.5 and PRS_MAX < 1.0                                   # 1 W zener, 1 W resistor
    for v, r in zip(_vd[1:], RLS[1:]):                                     # KCL at output node
        assert abs((VIN_LOAD - v) / RS - float(iz(v)) - v / r) < 1e-9
_selfcheck()


def _meter(d, s, c, r, letter, color, lw, fs=28):
    x, y = c
    d.ellipse([x - r, y - r, x + r, y + r], outline=color, width=lw)
    d.text((x, y), letter, font=font(s(fs), "Bold"), fill=color, anchor="mm")


def _zener(d, x, y0, y1, color, lw, s):
    """vertical zener, cathode (bent bar) at TOP, anode at bottom -> reverse biased when top is +."""
    cy = (y0 + y1) // 2; h = s(26); w = s(30)
    d.polygon([(x - w, cy + h), (x + w, cy + h), (x, cy - h)], outline=color, fill=None, width=lw)
    d.line([(x - w, cy - h), (x + w, cy - h)], fill=color, width=lw)
    d.line([(x - w, cy - h), (x - w - s(12), cy - h + s(14))], fill=color, width=lw)
    d.line([(x + w, cy - h), (x + w + s(12), cy - h - s(14))], fill=color, width=lw)
    d.line([(x, y0), (x, cy - h)], fill=color, width=lw); d.line([(x, cy + h), (x, y1)], fill=color, width=lw)


def _res_h(d, x0, x1, y, color, lw, s):
    pts = [(x0, y)] + [(x0 + (x1 - x0) * k / 8, y + (s(14) if k % 2 else -s(14))) for k in range(1, 8)] + [(x1, y)]
    d.line(pts, fill=color, width=lw, joint="curve")


def _res_v(d, x, y0, y1, color, lw, s):
    pts = [(x, y0)] + [(x + (s(14) if k % 2 else -s(14)), y0 + (y1 - y0) * k / 8) for k in range(1, 8)] + [(x, y1)]
    d.line(pts, fill=color, width=lw, joint="curve")


def _battery(d, s, BX, T, B, fg, accent, lw, label):
    cy = (T + B) // 2
    line = lambda a, b: d.line([a, b], fill=fg, width=lw)
    line((BX, T), (BX, cy - s(14))); line((BX, cy + s(14)), (BX, B))
    d.line([(BX - s(30), cy - s(14)), (BX + s(30), cy - s(14))], fill=fg, width=lw)
    d.line([(BX - s(16), cy + s(14)), (BX + s(16), cy + s(14))], fill=fg, width=lw + s(3))
    d.text((BX - s(40), cy - s(20)), "+", font=font(s(30), "Bold"), fill=accent, anchor="rm")
    d.multiline_text((BX + s(44), cy), label, font=font(s(20)), fill=fg, anchor="lm")
    d.line([(BX - s(36), cy + s(40)), (BX + s(36), cy - s(40))], fill=fg, width=max(2, lw - 2))


def _panel(d, ox, mode, s, fg, accent, meter, lw):
    X = lambda v: ox + s(v)
    T, B = s(150), s(500)
    r = s(30); cy = (T + B) // 2
    def line(a, b, c=fg): d.line([a, b], fill=c, width=lw)
    def dot(x, y): d.ellipse([x - s(8), y - s(8), x + s(8), y + s(8)], fill=fg)
    BX = X(70)
    if mode == "vi":
        d.text((X(20), s(30)), "(a) ZENER V-I (REVERSE)", font=font(s(34), "Bold"), fill=accent)
        _battery(d, s, BX, T, B, fg, accent, lw, "DC\n0–15 V")
        RX0, RX1 = X(160), X(270)
        line((BX, T), (RX0, T)); _res_h(d, RX0, RX1, T, accent, lw, s)
        d.text(((RX0 + RX1) // 2, T - s(24)), "1 kΩ", font=font(s(22), "Bold"), fill=fg, anchor="mb")
        line((RX1, T), (X(370) - r, T)); _meter(d, s, (X(370), T), r, "mA", meter, lw, 24)
        d.text((X(370), T - r - s(6)), "IZ", font=font(s(22), "Bold"), fill=accent, anchor="mb")
        DX = X(500); line((X(370) + r, T), (DX, T))
        _zener(d, DX, T, B, accent, lw, s)
        d.text((DX - s(48), cy + s(4)), "5.1 V", font=font(s(20), "Bold"), fill=fg, anchor="rm")
        VX = X(610); dot(DX, T); dot(DX, B); line((DX, T), (VX, T)); line((DX, B), (VX, B))
        line((VX, T), (VX, cy - r)); _meter(d, s, (VX, cy), r, "V", meter, lw); line((VX, cy + r), (VX, B))
        d.text((VX + r + s(6), cy), "VZ", font=font(s(22), "Bold"), fill=accent, anchor="lm")
        line((BX, B), (DX, B))
        d.text((X(20), B + s(30)), "Cathode (+) upar: zener REVERSE me", font=font(s(22), "Medium"), fill=meter)
    else:
        d.text((X(20), s(30)), "(b) VOLTAGE REGULATOR", font=font(s(34), "Bold"), fill=accent)
        _battery(d, s, BX, T, B, fg, accent, lw, "Vin\n6–15 V")
        RX0, RX1 = X(150), X(250)
        line((BX, T), (RX0, T)); _res_h(d, RX0, RX1, T, accent, lw, s)
        d.text(((RX0 + RX1) // 2, T - s(24)), "RS 220 Ω", font=font(s(22), "Bold"), fill=fg, anchor="mb")
        ZX = X(320); line((RX1, T), (ZX, T)); dot(ZX, T); dot(ZX, B)
        _zener(d, ZX, T, B, accent, lw, s)
        d.text((ZX - s(44), cy + s(4)), "IZ", font=font(s(22), "Bold"), fill=accent, anchor="rm")
        line((ZX, T), (X(430) - r, T)); _meter(d, s, (X(430), T), r, "mA", meter, lw, 24)
        d.text((X(430), T - r - s(6)), "IL", font=font(s(22), "Bold"), fill=accent, anchor="mb")
        LX = X(530); line((X(430) + r, T), (LX, T)); dot(LX, T); dot(LX, B)
        line((LX, T), (LX, cy - s(70))); _res_v(d, LX, cy - s(70), cy + s(70), accent, lw, s); line((LX, cy + s(70)), (LX, B))
        d.line([(LX - s(34), cy + s(50)), (LX + s(34), cy - s(50))], fill=fg, width=max(2, lw - 2))
        d.text((LX - s(24), cy + s(80)), "RL", font=font(s(22), "Bold"), fill=fg, anchor="rt")
        VX = X(640); line((LX, T), (VX, T)); line((LX, B), (VX, B))
        line((VX, T), (VX, cy - r)); _meter(d, s, (VX, cy), r, "V", meter, lw); line((VX, cy + r), (VX, B))
        d.text((VX - r - s(6), cy - r - s(10)), "Vo", font=font(s(22), "Bold"), fill=accent, anchor="rb")
        line((BX, B), (VX, B))
        d.text((X(20), B + s(30)), "Zener LOAD ke PARALLEL, RS series me", font=font(s(22), "Medium"), fill=meter)


def circuit(path, mode="both", fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255)):
    pw, H = 700, 580
    W = int((2 * pw + 20 if mode == "both" else pw) * scale); H = int(H * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(5))
    if mode in ("both", "vi"): _panel(d, 0, "vi", s, fg, accent, meter, lw)
    if mode == "both":
        d.line([(s(pw + 10), s(20)), (s(pw + 10), H - s(20))], fill=meter, width=max(2, s(2)))
        _panel(d, s(pw + 20), "reg", s, fg, accent, meter, lw)
    if mode == "reg": _panel(d, 0, "reg", s, fg, accent, meter, lw)
    img.save(path)
    return img


def _style(ax, fg, bg):
    ax.set_facecolor(bg); ax.tick_params(colors=fg)
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
    for sp in ["left", "bottom"]: ax.spines[sp].set_color(fg)
    ax.grid(alpha=0.15, color=fg)
    lg = ax.legend(loc="best", frameon=False, fontsize=10.5)
    for t in lg.get_texts(): t.set_color(fg)


def _cols(dark):
    return ("#E6ECF5", "#0F1724", "#FFC43D", "#58A6FF", "#50DC8C") if dark else ("#1A2233", "white", "#D9480F", "#1F6FD1", "#1E8E4E")


def graph(path, dark=True, size=(12, 5.4), which="vi"):
    fg, bg, c1, c2, c3 = _cols(dark)
    if which == "vi":
        fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(bg)
        vv = np.linspace(0, 5.35, 400)
        ax.plot(-vv, -iz(vv) * 1e3, color=c2, lw=2.2, alpha=0.75, label="Zener model")
        xf = np.linspace(0, 0.74, 200)
        ax.plot(xf, i_f(xf) * 1e3, color=c2, lw=2.2, alpha=0.75)
        ax.plot([-v for v in VZ_M], [-i for i in IZ_M], "o", color=c1, ms=8, label="Reverse (measured)", zorder=3)
        ax.plot(VF, IF_M, "s", color=c3, ms=7, label="Forward (measured)", zorder=3)
        ax.axhline(0, color=fg, lw=1); ax.axvline(0, color=fg, lw=1)
        ax.axvline(-VZ_KNEE, color=c3, ls="--", lw=1.4)
        ax.text(-VZ_KNEE + 0.15, -6, f"Breakdown starts\n≈ {VZ_KNEE:.1f} V", color=c3, fontsize=12, fontweight="bold")
        ax.text(0.1, 6, "Forward\n≈ 0.7 V", color=c3, fontsize=11, fontweight="bold")
        ax.set_xlabel("Voltage (V)   [reverse = negative]", color=fg, fontsize=12)
        ax.set_ylabel("Current (mA)", color=fg, fontsize=12)
        ax.set_title("Zener diode V-I characteristics (1N4733A, 5.1 V)", color=fg, fontsize=13)
        ax.set_xlim(-6, 1.2); ax.set_ylim(-11, 11)
        _style(ax, fg, bg); ax.legend(loc="upper left", frameon=False, fontsize=10.5, labelcolor=fg)
    else:
        vert = size[1] > size[0]
        fig, (a1, a2) = plt.subplots(2 if vert else 1, 1 if vert else 2, figsize=size, dpi=150); fig.patch.set_facecolor(bg)
        xx = np.linspace(5.2, 15.5, 200)
        a1.plot(xx, [vout(x, RL_LINE) for x in xx], color=c2, lw=2.2, alpha=0.75, label="Theory")
        a1.plot(VIN, VO_L, "o", color=c1, ms=8, label="Measured", zorder=3)
        a1.set_xlabel("Input Vin (V)", color=fg, fontsize=12); a1.set_ylabel("Output Vo (V)", color=fg, fontsize=12)
        a1.set_title("Line regulation (RL = 1 kΩ)", color=fg, fontsize=13); a1.set_ylim(3, 6)
        a2.plot(IL_D, VO_D, "o-", color=c1, ms=8, lw=1.6, label="Measured", zorder=3)
        a2.annotate("RL = 120 Ω:\nregulation lost", (IL_D[-1], VO_D[-1]), (IL_D[-1] - 17, VO_D[-1] - 0.3),
                    color=c3, fontsize=11, fontweight="bold", arrowprops=dict(arrowstyle="->", color=c3))
        a2.set_xlabel("Load current IL (mA)", color=fg, fontsize=12); a2.set_ylabel("Output Vo (V)", color=fg, fontsize=12)
        a2.set_title("Load regulation (Vin = 12 V)", color=fg, fontsize=13); a2.set_ylim(3, 6)
        for ax in (a1, a2): _style(ax, fg, bg)
        for ax in (a1, a2): ax.legend(loc="lower right" if ax is a1 else "lower left", frameon=False, fontsize=10.5, labelcolor=fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print("VSA", VSA); print("VZ", VZ_M); print("IZ", IZ_M)
    print("VF", VF, "IF", IF_M)
    print("knee idx", KA, VZ_KNEE, "rz", RZ_M, "points", VZ_M[P1], IZ_M[P1], VZ_M[P2], IZ_M[P2])
    print("VIN", VIN); print("VO_L", VO_L); print("IZ_L", IZ_L); print("line", LINE_REG, "mV/V", LINE_PCT, "%")
    print("RL", RLS); print("VO_D", VO_D); print("IL", IL_D); print("IZ_D", IZ_D)
    print("NL", V_NL, "FL", V_FL, "load%", LOAD_PCT, "Is", IS_12, "RLmin", RL_MIN, "Pz", PZ_MAX, "Prs", PRS_MAX)
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c11.png", bg=(15, 23, 36, 255)); graph(f"{o}/g11.png"); graph(f"{o}/g11r.png", which="reg")
