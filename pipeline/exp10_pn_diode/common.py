from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- Silicon PN junction diode 1N4007, room temperature
#  Forward: Shockley equation  I = Is (exp(V / (n VT)) - 1)
#  Reverse: tiny saturation current + surface leakage (V / R_LEAK); breakdown (1000 V) never reached
IS = 2e-9            # A, saturation current
NF = 1.75            # ideality factor
VT = 0.02585         # V, thermal voltage at ~27 C
NVT = NF * VT
RS = 1000.0          # ohm, series current-limiting resistor
VS_MAX = 30.0        # V, DC supply (0-30 V)
IR0 = 0.01e-6        # A, reverse saturation (incl. thermal generation)
R_LEAK = 100e6       # ohm, surface leakage

def i_f(v): return IS * (np.exp(v / NVT) - 1)              # A
def i_r(v): return IR0 + v / R_LEAK                          # A, v = reverse voltage magnitude

VF = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.55, 0.6, 0.65, 0.68, 0.70, 0.72, 0.74]
_ef = [0, 0, 0, 0, 0, 0.02, -0.015, 0.01, -0.008, 0.006, 0.004, -0.005, 0.003]
IF_M = [round(i_f(v) * 1e3 * (1 + e), 2) for v, e in zip(VF, _ef)]          # mA (DMM 0.01 mA resolution)
VSUP = [round(v + i_f(v) * RS, 1) for v in VF]                               # supply setting needed (V)
NF_ = len(VF)

VR = [0, 5, 10, 15, 20, 25, 30]
IR_M = [round(i_r(v) * 1e6 + 1e-9, 1) if v else 0.0 for v in VR]           # uA (DMM 0.1 uA resolution)

# derived values from the readings
KN = VF.index(0.6)
V_CUTIN = 0.6
A, B = VF.index(0.70), VF.index(0.74)
RD = round((VF[B] - VF[A]) / ((IF_M[B] - IF_M[A]) * 1e-3), 2)                # dynamic resistance, ohm
RD_T = NVT / i_f(0.72)                                                       # theory at mid point
KS = VF.index(0.72)
RSTAT = round(VF[KS] / (IF_M[KS] * 1e-3), 1)                                 # static resistance, ohm
RREV = round(VR[-1] / (IR_M[-1] * 1e-6) / 1e6, 0)                             # Mohm


def _selfcheck():
    assert all(a <= b for a, b in zip(IF_M, IF_M[1:]))          # monotonic forward current
    assert IF_M[VF.index(0.5)] < 0.5 and IF_M[KN] > 0.8        # knee around 0.6 V
    assert max(VSUP) <= VS_MAX and IF_M[-1] < 30               # supply and resistor limit
    assert abs(RD - RD_T) / RD_T < 0.25                        # chord ~ tangent
    assert all(i < 1 for i in IR_M)                            # reverse current sub-uA
    assert 1.5 < RD < 4 and 30 < RSTAT < 60
_selfcheck()


def _meter(d, s, c, r, letter, color, lw, fs=28):
    x, y = c
    d.ellipse([x - r, y - r, x + r, y + r], outline=color, width=lw)
    d.text((x, y), letter, font=font(s(fs), "Bold"), fill=color, anchor="mm")


def _diode(d, x, y0, y1, color, lw, s, up):
    """vertical diode between y0 (top) and y1 (bottom); up=False -> anode at top (current flows down)."""
    cy = (y0 + y1) // 2; h = s(26); w = s(30)
    if not up:   # triangle pointing down, bar at bottom
        d.polygon([(x - w, cy - h), (x + w, cy - h), (x, cy + h)], outline=color, fill=None, width=lw)
        d.line([(x - w, cy + h), (x + w, cy + h)], fill=color, width=lw)
        d.line([(x, y0), (x, cy - h)], fill=color, width=lw); d.line([(x, cy + h), (x, y1)], fill=color, width=lw)
    else:
        d.polygon([(x - w, cy + h), (x + w, cy + h), (x, cy - h)], outline=color, fill=None, width=lw)
        d.line([(x - w, cy - h), (x + w, cy - h)], fill=color, width=lw)
        d.line([(x, y0), (x, cy - h)], fill=color, width=lw); d.line([(x, cy + h), (x, y1)], fill=color, width=lw)


def _panel(d, ox, mode, s, fg, accent, meter, lw):
    X = lambda v: ox + s(v)
    T, B = s(150), s(500)
    r = s(30)
    def line(a, b, c=fg): d.line([a, b], fill=c, width=lw)
    def dot(x, y): d.ellipse([x - s(8), y - s(8), x + s(8), y + s(8)], fill=fg)
    fw = mode == "forward"
    d.text((X(20), s(30)), "FORWARD BIAS" if fw else "REVERSE BIAS", font=font(s(34), "Bold"), fill=accent)
    # battery (variable DC 0-30 V)
    BX = X(70); cy = (T + B) // 2
    line((BX, T), (BX, cy - s(14))); line((BX, cy + s(14)), (BX, B))
    d.line([(BX - s(30), cy - s(14)), (BX + s(30), cy - s(14))], fill=fg, width=lw)
    d.line([(BX - s(16), cy + s(14)), (BX + s(16), cy + s(14))], fill=fg, width=lw + s(3))
    d.text((BX - s(40), cy - s(20)), "+", font=font(s(30), "Bold"), fill=accent, anchor="rm")
    d.multiline_text((BX + s(44), cy), "DC\n0–30 V", font=font(s(20)), fill=fg, anchor="lm")
    d.line([(BX - s(36), cy + s(40)), (BX + s(36), cy - s(40))], fill=fg, width=max(2, lw - 2))   # variable arrow
    # series resistor on top line
    RX0, RX1 = X(160), X(270)
    line((BX, T), (RX0, T))
    pts = [(RX0, T)] + [(RX0 + (RX1 - RX0) * k / 8, T + (s(14) if k % 2 else -s(14))) for k in range(1, 8)] + [(RX1, T)]
    d.line(pts, fill=accent, width=lw, joint="curve")
    d.text(((RX0 + RX1) // 2, T - s(24)), "1 kΩ", font=font(s(22), "Bold"), fill=fg, anchor="mb")
    DX = X(500)
    if fw:
        # mA meter in series, voltmeter directly across diode
        line((RX1, T), (X(360) - r, T)); _meter(d, s, (X(360), T), r, "mA", meter, lw, 24); line((X(360) + r, T), (DX, T))
        _diode(d, DX, T, B, accent, lw, s, up=False)
        VX = X(610)
        dot(DX, T); dot(DX, B); line((DX, T), (VX, T)); line((DX, B), (VX, B))
        line((VX, T), (VX, cy - r)); _meter(d, s, (VX, cy), r, "V", meter, lw); line((VX, cy + r), (VX, B))
        d.text((VX + r + s(6), cy), "VF", font=font(s(22), "Bold"), fill=accent, anchor="lm")
        d.text((X(360), T - r - s(6)), "IF", font=font(s(22), "Bold"), fill=accent, anchor="mb")
        note = "V seedha diode ke across"
    else:
        # voltmeter across (uA meter + diode); uA meter directly in series with diode
        VX = X(330)
        line((RX1, T), (DX, T)); dot(VX, T)
        line((VX, T), (VX, cy - r)); _meter(d, s, (VX, cy), r, "V", meter, lw); line((VX, cy + r), (VX, B)); dot(VX, B)
        d.text((VX + r + s(6), cy), "VR", font=font(s(22), "Bold"), fill=accent, anchor="lm")
        line((DX, T), (DX, s(225) - r)); _meter(d, s, (DX, s(225)), r, "µA", meter, lw, 24)
        d.text((DX + r + s(6), s(225)), "IR", font=font(s(22), "Bold"), fill=accent, anchor="lm")
        _diode(d, DX, s(225) + r, B, accent, lw, s, up=True)
        note = "V across (µA + diode)"
    if fw: d.text((DX - s(42), cy), "1N4007", font=font(s(20), "Bold"), fill=fg, anchor="rm")
    else: d.text((DX + s(40), (s(225) + r + B) // 2), "1N4007", font=font(s(20), "Bold"), fill=fg, anchor="lm")
    line((BX, B), (DX, B))
    d.text((X(20), B + s(30)), note, font=font(s(22), "Medium"), fill=meter)


def circuit(path, mode="both", fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255)):
    pw, H = 700, 580
    W = int((2 * pw + 20 if mode == "both" else pw) * scale); H = int(H * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(5))
    if mode in ("both", "forward"): _panel(d, 0, "forward", s, fg, accent, meter, lw)
    if mode == "both":
        d.line([(s(pw + 10), s(20)), (s(pw + 10), H - s(20))], fill=meter, width=max(2, s(2)))
        _panel(d, s(pw + 20), "reverse", s, fg, accent, meter, lw)
    if mode == "reverse": _panel(d, 0, "reverse", s, fg, accent, meter, lw)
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
                                 gridspec_kw={"width_ratios": [1.5, 1]} if not vert else None)
    fig.patch.set_facecolor(bg)
    xx = np.linspace(0, 0.745, 300)
    a1.plot(xx, i_f(xx) * 1e3, color=c2, lw=2.2, alpha=0.75, label="Theory (Shockley)")
    a1.plot(VF, IF_M, "o", color=c1, ms=8, label="Measured", zorder=3)
    a1.axvline(V_CUTIN, color=c3, ls="--", lw=1.6)
    a1.text(V_CUTIN - 0.02, 18, "Knee / cut-in\n≈ 0.6 V", color=c3, fontsize=11, fontweight="bold", ha="right")
    a1.set_xlabel("Forward voltage VF (V)", color=fg, fontsize=12); a1.set_ylabel("Forward current IF (mA)", color=fg, fontsize=12)
    a1.set_title("Forward bias (mA scale)", color=fg, fontsize=13)
    a1.set_xlim(0, 0.8); a1.set_ylim(0, 28)
    vr = np.linspace(0, 31, 50)
    a2.plot(vr, i_r(vr) * 1e6, color=c2, lw=2.2, alpha=0.75, label="Leakage (theory)")
    a2.plot(VR, IR_M, "o", color=c1, ms=8, label="Measured (0.1 µA DMM)", zorder=3)
    a2.set_xlabel("Reverse voltage VR (V)", color=fg, fontsize=12); a2.set_ylabel("Reverse current IR (µA)", color=fg, fontsize=12)
    a2.set_title("Reverse bias (µA scale!)", color=fg, fontsize=13)
    a2.set_xlim(0, 32); a2.set_ylim(0, 1.0)
    for ax in (a1, a2):
        ax.set_facecolor(bg); ax.tick_params(colors=fg)
        for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
        for sp in ["left", "bottom"]: ax.spines[sp].set_color(fg)
        ax.grid(alpha=0.15, color=fg)
        lg = ax.legend(loc="upper left", frameon=False, fontsize=10.5)
        for t in lg.get_texts(): t.set_color(fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print("VF", VF); print("IF", IF_M); print("VSUP", VSUP)
    print("VR", VR); print("IR", IR_M)
    print("RD", RD, "RD_T", RD_T, "RSTAT", RSTAT, "RREV", RREV)
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c10.png", bg=(15, 23, 36, 255)); graph(f"{o}/g10.png"); graph(f"{o}/g10v.png", size=(6.6, 7.4))
