from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import brentq

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

VT = 0.02585

# ---- 2N2222A (NPN, TO-92 PN2222A: 600 mA, 0.625 W) as a low-side switch
#  Ebers-Moll saturation model:  VCE = VT ln[(1 + (βf+1)/βR) / (1 − βf/βF)] + IC·rc,   βf = IC/IB (forced beta)
#  -> reduces to the active region (IC → βF·IB) when VCC − IC·RL is large, and to saturation when it is not.
BF, BR, RC_INT = 150.0, 2.0, 0.8           # forward β (hFE), reverse β, internal collector resistance (Ω)
HFE_MIN = 100                              # datasheet minimum hFE (use this for design)
NB, VBE_1MA = 1.3, 0.72                    # base-emitter: IB = 1 mA at 0.72 V (incl. bulk resistance)
ISB = 1e-3 / np.exp(VBE_1MA / (NB * VT))
def vbe(ib): return NB * VT * np.log(ib / ISB + 1)

VCC, RL, RB = 12.0, 120.0, 1000.0           # 12 V load supply, 120 Ω (≈ 12 V / 100 mA load), base resistor 1 kΩ

def vce_model(ic, ib):
    bf = ic / ib
    return VT * np.log((1 + (bf + 1) / BR) / (1 - bf / BF)) + ic * RC_INT

def operate(vin, rb=RB):
    """returns IB (A), VBE, IC (A), VCE for input voltage vin applied through rb"""
    if vin <= 0.3:   # below ~0.5 V the junction is off: IB in nA
        ib = 0.0
    else:
        ib = brentq(lambda i: vin - i * rb - vbe(i), 1e-15, vin / rb)
    if ib < 1e-9:
        return 0.0, vin, 0.0, VCC
    f = lambda i: VCC - i * RL - vce_model(i, ib)
    hi = BF * ib * (1 - 1e-12)
    ic = hi if f(hi) > 0 else brentq(f, 1e-15, hi)      # f(hi) > 0: deep active, IC = βF·IB
    return ib, float(vbe(ib)), ic, VCC - ic * RL

def region(ib, ic, vce):
    if ic < 1e-3: return "Cutoff (OFF)"
    if vce < 0.4: return "Saturation (ON)"
    return "Active (aadha ON)"

# ---- sample readings: Vin through RB = 1 kΩ (DMM: V 0.01, mA 0.01 / 0.1)
VIN = [0.0, 0.5, 0.6, 0.7, 0.8, 1.0, 1.2, 1.5, 2.0, 3.0, 5.0]
_rng = np.random.default_rng(205)
ROWS = []
for v in VIN:
    ib, vb, ic, vce = operate(v)
    j = 1 + _rng.uniform(-0.003, 0.003)
    ROWS.append(dict(vin=v, ib=round(ib * 1e3 * j, 3), vbe=round(vb, 2), ic=round(ic * 1e3, 1), vce=round(vce, 2),
                     p=round(ic * vce * 1e3), reg=region(ib, ic, vce)))
IB_T = [r["ib"] for r in ROWS]; IC_T = [r["ic"] for r in ROWS]; VCE_T = [r["vce"] for r in ROWS]

# ---- design calculation (what the student does on paper)
VCE_SAT_DS = 0.2                                   # assume VCE(sat) ≈ 0.2 V
IC_SAT = (VCC - VCE_SAT_DS) / RL                   # A
IB_MIN = IC_SAT / HFE_MIN
OD = 4                                             # overdrive factor (forced beta = hFE_min / 4 = 25)
IB_DES = OD * IB_MIN
VIN_HI, VBE_ON = 5.0, 0.75
RB_CALC = (VIN_HI - VBE_ON) / IB_DES
E12 = [100, 120, 150, 180, 220, 270, 330, 390, 470, 560, 680, 820, 1000, 1200, 1500, 1800, 2200, 2700, 3300, 3900, 4700, 5600, 6800, 8200, 10000]
RB_STD = max(x for x in E12 if x <= RB_CALC)       # round DOWN -> a bit more base current (safer saturation)
ON = ROWS[-1]                                      # Vin = 5 V row
P_ON = ON["ic"] * 1e-3 * ON["vce"]                 # W in transistor when fully ON
P_MAX = VCC ** 2 / (4 * RL)                        # worst-case in active region, at VCE = VCC/2
P_LOAD = ON["ic"] * 1e-3 * (VCC - ON["vce"])
FORCED_B = ON["ic"] / ON["ib"]

# wrong design: 10 kΩ base resistor (common mistake)
_ibw, _, _icw, _vcew = operate(5.0, 10000.0)
WRONG = dict(ib=_ibw * 1e3, ic=_icw * 1e3, vce=_vcew, p=_icw * _vcew)

# ---- DMM diode-mode test of an NPN (1 mA test current)
D_BE = float(vbe(1e-3)) - 0.06         # small-signal reading (bulk drop removed, ~0.66 V)
D_BC = D_BE - 0.015                    # BC junction is larger area -> slightly lower reading
DMM_ROWS = [("Base", "Emitter", f"{D_BE:.3f}"), ("Base", "Collector", f"{D_BC:.3f}"),
            ("Emitter", "Base", "OL"), ("Collector", "Base", "OL"), ("Collector", "Emitter", "OL"), ("Emitter", "Collector", "OL")]


def _selfcheck():
    r0 = ROWS[0]; assert r0["ic"] == 0 and r0["vce"] == 12.0
    assert ON["reg"].startswith("Saturation") and ON["vce"] < 0.25 and 96 < ON["ic"] < 99
    assert any(r["reg"].startswith("Active") for r in ROWS)
    for r in ROWS: assert abs(r["vce"] - (VCC - r["ic"] * 1e-3 * RL)) < 0.02          # KVL on collector side
    for r in ROWS:
        if r["reg"].startswith("Active"): assert abs(r["ic"] / r["ib"] - BF) / BF < 0.03   # IC = β IB in active
    assert abs(IC_SAT * 1e3 - 98.3) < 0.1 and RB_STD == 1000
    assert P_MAX < 0.625 and max(r["p"] for r in ROWS) <= P_MAX * 1e3 + 1
    assert WRONG["vce"] > 3        # 10 kΩ -> transistor NOT saturated
    assert 0.6 < D_BE < 0.7 and D_BC < D_BE
_selfcheck()


# ---------------- drawings
def npn(d, s, x, y, color, lw, pnp=False, label=True):
    """transistor symbol: base lead enters from left at (x - 60, y); collector up at (x+40, y-70); emitter down (x+40, y+70)"""
    d.ellipse([x - s(48), y - s(58), x + s(68), y + s(58)], outline=color, width=max(2, lw - 2))
    d.line([(x - s(60), y), (x - s(8), y)], fill=color, width=lw)
    d.line([(x - s(8), y - s(32)), (x - s(8), y + s(32))], fill=color, width=lw + 2)
    d.line([(x - s(8), y - s(14)), (x + s(40), y - s(46))], fill=color, width=lw)
    d.line([(x + s(40), y - s(46)), (x + s(40), y - s(80))], fill=color, width=lw)
    d.line([(x - s(8), y + s(14)), (x + s(40), y + s(46))], fill=color, width=lw)
    d.line([(x + s(40), y + s(46)), (x + s(40), y + s(80))], fill=color, width=lw)
    if not pnp:   # arrow on emitter, pointing out
        tip = (x + s(40), y + s(46)); d.polygon([tip, (x + s(16), y + s(42)), (x + s(30), y + s(26))], fill=color)
    else:         # arrow pointing in
        tip = (x + s(2), y + s(18)); d.polygon([tip, (x + s(26), y + s(22)), (x + s(14), y + s(38))], fill=color)
    if label:
        f = font(s(19), "Bold")
        d.text((x + s(52), y - s(66)), "C", font=f, fill=color, anchor="lm")
        d.text((x - s(40), y - s(14)), "B", font=f, fill=color, anchor="mb")
        d.text((x + s(52), y + s(66)), "E", font=f, fill=color, anchor="lm")


def draw_parts(d, s, x, y, fg=(230, 236, 245), accent=(255, 196, 61), lab=(88, 166, 255)):
    """two TO-92 packages with different pinouts + NPN / PNP symbols"""
    lw = max(2, s(4))
    def to92(cx, pins, name, note):
        d.chord([cx - s(55), y - s(70), cx + s(55), y + s(40)], 180, 360, fill=(30, 30, 34), outline=(110, 110, 115), width=max(1, lw // 2))
        d.rectangle([cx - s(55), y - s(16), cx + s(55), y + s(26)], fill=(30, 30, 34), outline=(110, 110, 115), width=max(1, lw // 2))
        d.text((cx, y - s(2)), name.split()[0], font=font(s(16), "Bold"), fill=(200, 200, 205), anchor="mm")
        for k, p in enumerate(pins):
            px = cx + s(-34 + 34 * k)
            d.line([(px, y + s(26)), (px, y + s(80))], fill=(200, 200, 205), width=lw)
            d.text((px, y + s(98)), p, font=font(s(24), "Bold"), fill=accent, anchor="mm")
        d.text((cx, y + s(128)), name, font=font(s(22), "Bold"), fill=lab, anchor="mt")
        d.text((cx, y + s(158)), note, font=font(s(17), "Medium"), fill=fg, anchor="mt")
    to92(x + s(80), "CBE", "BC547 (NPN)", "flat side saamne")
    to92(x + s(300), "EBC", "2N2222A (NPN)", "pins ULTE!")
    npn(d, s, x + s(520), y + s(10), fg, lw)
    d.text((x + s(540), y + s(128)), "NPN", font=font(s(22), "Bold"), fill=lab, anchor="mt")
    d.text((x + s(540), y + s(158)), "arrow bahar", font=font(s(17), "Medium"), fill=fg, anchor="mt")
    npn(d, s, x + s(710), y + s(10), fg, lw, pnp=True)
    d.text((x + s(730), y + s(128)), "PNP", font=font(s(22), "Bold"), fill=lab, anchor="mt")
    d.text((x + s(730), y + s(158)), "arrow andar", font=font(s(17), "Medium"), fill=fg, anchor="mt")


def _meter(d, s, c, r, letter, color, lw, fs=28):
    x, y = c
    d.ellipse([x - r, y - r, x + r, y + r], outline=color, width=lw)
    d.text((x, y), letter, font=font(s(fs), "Bold"), fill=color, anchor="mm")


def resistor_h(d, s, x0, x1, y, color, lw):
    n = 6; w = (x1 - x0) / n
    pts = [(x0, y)] + [(x0 + w * (k + 0.5), y + (s(16) if k % 2 else -s(16))) for k in range(n)] + [(x1, y)]
    d.line(pts, fill=color, width=lw, joint="curve")


def resistor_v(d, s, x, y0, y1, color, lw):
    n = 6; h = (y1 - y0) / n
    pts = [(x, y0)] + [(x + (s(16) if k % 2 else -s(16)), y0 + h * (k + 0.5)) for k in range(n)] + [(x, y1)]
    d.line(pts, fill=color, width=lw, joint="curve")


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255), label=True):
    W0, H0 = 1100, 600
    W = int(W0 * scale); H = int(H0 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(5))
    def line(a, b, c=fg, w=lw): d.line([a, b], fill=c, width=w)
    def dot(x, y): d.ellipse([x - s(8), y - s(8), x + s(8), y + s(8)], fill=fg)
    TOP, GND = s(110), s(520)
    QX, QY = s(640), s(370)              # transistor centre
    CX = QX + s(40)                      # collector / emitter x
    # input source Vin
    IX = s(140)
    line((IX, QY - s(40)), (IX, QY - s(80))); line((IX, QY + s(40)), (IX, GND))
    d.ellipse([IX - s(40), QY - s(40), IX + s(40), QY + s(40)], outline=accent, width=lw)
    d.text((IX, QY - s(14)), "+", font=font(s(26), "Bold"), fill=accent, anchor="mm")
    d.text((IX, QY + s(16)), "−", font=font(s(26), "Bold"), fill=accent, anchor="mm")
    d.multiline_text((IX - s(52), QY), "Vin\n0–5 V", font=font(s(21), "Bold"), fill=fg, anchor="rm", align="right")
    line((IX, QY - s(80)), (IX, s(250))); line((IX, s(250)), (s(240), s(250)))
    _meter(d, s, (s(275), s(250)), s(34), "A", meter, lw, 24)
    d.text((s(275), s(250) - s(44)), "IB (µA/mA)", font=font(s(18), "Bold"), fill=meter, anchor="mb")
    line((s(309), s(250)), (s(360), s(250)))
    resistor_h(d, s, s(360), s(500), s(250), accent, lw)
    d.text((s(430), s(250) - s(28)), "RB = 1 kΩ", font=font(s(21), "Bold"), fill=accent, anchor="mb")
    line((s(500), s(250)), (s(540), s(250))); line((s(540), s(250)), (s(540), QY)); line((s(540), QY), (QX - s(60), QY))
    npn(d, s, QX, QY, fg, lw)
    d.text((QX - s(10), QY + s(110)), "2N2222A", font=font(s(20), "Bold"), fill=fg, anchor="mm")
    # collector side: +12 V → IC meter → RL → C
    line((CX, QY + s(80)), (CX, GND))
    line((CX, QY - s(80)), (CX, s(270)))
    resistor_v(d, s, CX, s(270), s(200) + s(10), accent, lw) if False else resistor_v(d, s, CX, s(200), s(270), accent, lw)
    d.multiline_text((CX - s(30), s(235)), "RL = 120 Ω\n(12 V / 100 mA\nload)", font=font(s(18), "Bold"), fill=accent, anchor="rm", align="right")
    line((CX, s(200)), (CX, s(178)))
    _meter(d, s, (CX, s(144)), s(34), "A", meter, lw, 24)
    d.text((CX + s(44), s(144)), "IC (mA)", font=font(s(18), "Bold"), fill=meter, anchor="lm")
    line((CX, s(110)), (CX, TOP))
    # 12 V supply on the right
    SX = s(980)
    line((CX, TOP), (SX, TOP)); line((SX, TOP), (SX, s(290)))
    mid = s(320)
    for k, (w, off) in enumerate([(s(44), -s(30)), (s(22), -s(10)), (s(44), s(10)), (s(22), s(30))]):
        line((SX - w, mid + off), (SX + w, mid + off), accent if k % 2 == 0 else fg, max(3, lw - (0 if k % 2 == 0 else 1)))
    d.text((SX + s(58), mid - s(30)), "+", font=font(s(28), "Bold"), fill=accent, anchor="mm")
    d.multiline_text((SX + s(56), mid + s(18)), "12 V\nDC", font=font(s(22), "Bold"), fill=fg, anchor="lm")
    line((SX, mid + s(30)), (SX, GND))
    line((IX, GND), (SX, GND))
    dot(CX, GND)
    # VCE meter between C and E
    VX = s(820)
    dot(CX, QY - s(80)); line((CX, QY - s(80)), (VX, QY - s(80))); line((VX, QY - s(80)), (VX, QY - s(34)))
    _meter(d, s, (VX, QY), s(34), "V", meter, lw, 24)
    line((VX, QY + s(34)), (VX, QY + s(80))); line((VX, QY + s(80)), (CX, QY + s(80))); dot(CX, QY + s(80))
    d.text((VX + s(42), QY), "VCE", font=font(s(18), "Bold"), fill=meter, anchor="lm")
    d.text((s(560), GND + s(10)), "GND (common)", font=font(s(18), "Bold"), fill=fg, anchor="mt")
    if label:
        d.text((s(20), s(20)), "NPN LOW-SIDE SWITCH:  5 V signal → 100 mA load", font=font(s(32), "Bold"), fill=accent)
        d.text((s(20), GND + s(46)), "Vin 0 → 5 V badhao  •  IB, IC, VCE note karo  •  emitter seedha GND pe", font=font(s(20), "Medium"), fill=meter)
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
    vv = np.linspace(0, 5, 400)
    op = [operate(v) for v in vv]
    ic = np.array([o[2] for o in op]) * 1e3; vce = np.array([o[3] for o in op]); p = ic * vce
    on_start = vv[np.argmax(vce < 0.4)]; off_end = vv[np.argmax(ic > 0.1)]
    for a in (a1, a2):
        a.axvspan(0, off_end, color=c2, alpha=0.10); a.axvspan(off_end, on_start, color=sh, alpha=0.10); a.axvspan(on_start, 5, color=c3, alpha=0.10)
    a1.plot(vv, ic, color=c1, lw=2.4, label="IC (mA)")
    a1.plot(VIN, IC_T, "o", color=c1, ms=5)
    a1b = a1.twinx(); a1b.plot(vv, vce, color=c2, lw=2.4, label="VCE (V)"); a1b.plot(VIN, VCE_T, "s", color=c2, ms=4)
    a1b.set_ylim(0, 13); a1b.tick_params(colors=c2); a1b.spines["right"].set_color(c2)
    for sp in ["top", "left", "bottom"]: a1b.spines[sp].set_visible(False)
    a1b.set_ylabel("VCE (V)", color=c2, fontsize=fs + 1)
    a1.set_ylim(0, 110); a1.set_xlim(0, 5)
    a1.text(off_end / 2, 104, "OFF", color=c2, fontsize=fs + 1, ha="center", weight="bold")
    a1.text((off_end + on_start) / 2, 104, "Active", color=sh, fontsize=fs + 1, ha="center", weight="bold")
    a1.text((on_start + 5) / 2, 104, "ON (saturation)", color=c3, fontsize=fs + 1, ha="center", weight="bold")
    a1.set_xlabel("Vin (V), RB = 1 kΩ", color=fg, fontsize=fs + 1); a1.set_ylabel("IC (mA)", color=c1, fontsize=fs + 1)
    a1.set_title("Switch: IC upar, VCE neeche", color=fg, fontsize=fs + 1.5, pad=18); _style(a1, fg, bg)
    h1, l1 = a1.get_legend_handles_labels(); h2, l2 = a1b.get_legend_handles_labels()
    a1.legend(h1 + h2, l1 + l2, loc="center right", frameon=False, fontsize=fs, labelcolor=fg)
    a2.plot(vv, p, color=sh, lw=2.4, label="P = VCE × IC")
    a2.plot(VIN, [r["p"] for r in ROWS], "o", color=sh, ms=5)
    a2.axhline(625, color=fg, lw=1.2, ls="--"); a2.text(3.0, 600, "2N2222A max 625 mW", color=fg, fontsize=fs, va="top")
    k = int(np.argmax(p))
    a2.annotate(f"Aadha ON: {p[k]:.0f} mW (garam!)", (vv[k], p[k]), (1.9, 470), color=sh, fontsize=fs, arrowprops=dict(arrowstyle="->", color=sh))
    a2.annotate(f"Full ON: sirf {ON['p']} mW", (5, ON["p"]), (2.9, 120), color=c3, fontsize=fs, arrowprops=dict(arrowstyle="->", color=c3))
    a2.set_xlabel("Vin (V)", color=fg, fontsize=fs + 1); a2.set_ylabel("Transistor me power (mW)", color=fg, fontsize=fs + 1)
    a2.set_title("Heat: switch ko poora ON / OFF rakho", color=fg, fontsize=fs + 1.5, pad=18); a2.set_xlim(0, 5); a2.set_ylim(0, 700); _style(a2, fg, bg)
    a2.legend(loc="upper right", frameon=False, fontsize=fs, labelcolor=fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    for r in ROWS: print(r)
    print("ICsat", round(IC_SAT * 1e3, 1), "IBmin", round(IB_MIN * 1e3, 3), "IBdes", round(IB_DES * 1e3, 2), "RB", round(RB_CALC), RB_STD)
    print("P_on mW", round(P_ON * 1e3, 1), "Pmax", P_MAX, "Pload", round(P_LOAD, 3), "forcedB", round(FORCED_B, 1), "wrong", WRONG)
    print("DMM", DMM_ROWS)
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c.png", bg=(15, 23, 36, 255)); graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
    im = Image.new("RGB", (900, 380), (15, 23, 36)); draw_parts(ImageDraw.Draw(im), lambda v: v, 40, 150); im.save(f"{o}/t.png")
