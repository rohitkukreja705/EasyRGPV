from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import brentq

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- NPN transistor (BC547) in common-emitter configuration
#  Model: Ebers-Moll transport model + Early effect (SPICE Gummel-Poon with only VAF), room temperature.
#   IC = IS (e^(VBE/VT) - e^(VBC/VT)) (1 - VBC/VA) - IS/BR (e^(VBC/VT) - 1)
#   IB = IS/BF (e^(VBE/VT) - 1) + IS/BR (e^(VBC/VT) - 1)
#  Input circuit: VBB (0-12 V) -> RB 47 k -> uA meter -> base; voltmeter across B-E.
#  Output circuit: VCC (0-15 V) -> RC 470 ohm -> mA meter -> collector; voltmeter across C-E.
VT = 0.02585
IS, BF, BR, VA = 1.5e-14, 200.0, 10.0, 100.0
RB, RC = 47e3, 470.0
VBB_MAX, VCC_MAX, PMAX = 12.0, 15.0, 0.5          # supply ranges, BC547 Ptot = 500 mW

def ic_ib(vbe, vce):
    vbc = vbe - vce
    ef, er = np.expm1(vbe / VT), np.expm1(vbc / VT)
    ic = IS * (ef - er) * (1 - vbc / VA) - IS / BR * er
    ib = IS / BF * ef + IS / BR * er
    return ic, ib

def at_ib(ib, vce):
    """solve VBE for a set base current at a set VCE; returns (IC, VBE)"""
    vbe = brentq(lambda v: ic_ib(v, vce)[1] - ib, 0.0, 1.0, xtol=1e-12)
    return ic_ib(vbe, vce)[0], vbe

# ---- Input characteristics: IB vs VBE at VCE = 0 V and 5 V (sample readings)
VCE_IN = [0.0, 5.0]
VBE_PTS = [0.0, 0.3, 0.5, 0.55, 0.6, 0.62, 0.64, 0.66, 0.68, 0.70, 0.72]
IB_LIM = 150.0                                   # µA: stop taking readings above this
IB_IN = {}                                       # VCE -> list of IB (µA, 0.1 µA resolution) or None
for vce in VCE_IN:
    row = []
    for v in VBE_PTS:
        ib = ic_ib(v, vce)[1] * 1e6
        row.append(abs(round(ib, 1)) if ib <= IB_LIM else None)
    IB_IN[vce] = row

# ---- Output characteristics: IC vs VCE at IB = 10, 20, 30 µA (sample readings)
IB_OUT = [10, 20, 30]                            # µA
VCE_PTS = [0.05, 0.1, 0.2, 0.3, 0.5, 1, 2, 4, 6, 8, 10]
IC_OUT = {ib: [round(at_ib(ib * 1e-6, v)[0] * 1e3, 2) for v in VCE_PTS] for ib in IB_OUT}   # mA, 0.01 mA

# ---- Parameters from the readings (computed, never by hand)
i5 = VBE_PTS.index(0.68); j5 = VBE_PTS.index(0.70)
RI = round((VBE_PTS[j5] - VBE_PTS[i5]) / ((IB_IN[5.0][j5] - IB_IN[5.0][i5]) * 1e-6))          # ohm
a4, a10 = VCE_PTS.index(4), VCE_PTS.index(10)
RO = round((VCE_PTS[a10] - VCE_PTS[a4]) / ((IC_OUT[20][a10] - IC_OUT[20][a4]) * 1e-3) / 1e3, 1)  # kΩ at IB = 20 µA
k6 = VCE_PTS.index(6)
BDC = round(IC_OUT[20][k6] / (20e-3), 1)                                                       # IC/IB at VCE = 6 V
BAC = round((IC_OUT[30][k6] - IC_OUT[10][k6]) / (20e-3), 1)                                    # ΔIC/ΔIB at VCE = 6 V
ALPHA = round(BDC / (1 + BDC), 3)
VKNEE = 0.2                                                                                     # V, edge of saturation
VBB_NEED = max(v + (ib or 0) * 1e-6 * RB for vce in VCE_IN for v, ib in zip(VBE_PTS, IB_IN[vce]))
VCC_NEED = max(v + ic * 1e-3 * RC for ib in IB_OUT for v, ic in zip(VCE_PTS, IC_OUT[ib]))
PDMAX = max(v * ic * 1e-3 for ib in IB_OUT for v, ic in zip(VCE_PTS, IC_OUT[ib]))
SHIFT_MV = round((np.log(1 / BF + 1 / BR) - np.log(1 / BF)) * VT * 1e3)                       # left shift of VCE=0 curve


def _selfcheck():
    assert VBB_NEED <= VBB_MAX and VCC_NEED <= VCC_MAX and PDMAX < PMAX / 2
    # VCE = 0 curve lies left of (above) the VCE = 5 V curve
    assert all(a is None or a >= b for a, b in zip(IB_IN[0.0], IB_IN[5.0]))
    # cut-in about 0.6 V at VCE = 5 V; 20 µA near 0.68 V (typical BC547)
    assert IB_IN[5.0][VBE_PTS.index(0.55)] < 1 and 15 < IB_IN[5.0][i5] < 25
    assert 500 < RI < 2000 and 15 < RO < 40 and 190 < BDC < 230 and abs(BAC - BDC) < 10
    for ib in IB_OUT:
        c = IC_OUT[ib]
        assert all(x < y for x, y in zip(c, c[1:]))                           # IC rises with VCE everywhere
        assert c[0] < 0.6 * c[VCE_PTS.index(1)]                               # steep saturation region
        assert (c[a10] - c[a4]) / c[a4] < 0.08                                # flat active region (Early only)
    # stored numbers vs. direct model
    assert abs(IC_OUT[20][k6] - at_ib(20e-6, 6)[0] * 1e3) < 0.006
_selfcheck()


def _meter(d, s, c, r, letter, color, lw, fs=28):
    x, y = c
    d.ellipse([x - r, y - r, x + r, y + r], outline=color, width=lw)
    d.text((x, y), letter, font=font(s(fs), "Bold"), fill=color, anchor="mm")


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255), label=True):
    W0, H0 = 1100, 560
    W = int(W0 * scale); H = int(H0 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(5))
    def line(a, b, c=fg, w=lw): d.line([a, b], fill=c, width=w)
    def dot(x, y): d.ellipse([x - s(8), y - s(8), x + s(8), y + s(8)], fill=fg)
    def battery(x, top, bot, name, left=False):
        mid = (top + bot) // 2
        line((x, top), (x, mid - s(8))); line((x, mid + s(8)), (x, bot))
        line((x - s(30), mid - s(8)), (x + s(30), mid - s(8)), accent)          # long plate = +
        line((x - s(16), mid + s(8)), (x + s(16), mid + s(8)), accent, lw + s(3))
        d.line([(x - s(34), mid + s(34)), (x + s(30), mid - s(30))], fill=accent, width=max(2, lw - 2))   # variable arrow
        d.polygon([(x + s(36), mid - s(36)), (x + s(16), mid - s(30)), (x + s(30), mid - s(16))], fill=accent)
        d.text((x - s(36), mid - s(14)), "+", font=font(s(26), "Bold"), fill=accent, anchor="rb")
        if left: d.multiline_text((x - s(40), mid + s(20)), name, font=font(s(20), "Bold"), fill=fg, anchor="ra", align="right")
        else: d.multiline_text((x + s(40), mid + s(10)), name, font=font(s(20), "Bold"), fill=fg, anchor="la")
    def resistor_h(x0, x1, y, name):
        n = 8; pts = [(x0, y)] + [(x0 + (x1 - x0) * k / n, y + (s(14) if k % 2 else -s(14))) for k in range(1, n)] + [(x1, y)]
        d.line(pts, fill=accent, width=lw, joint="curve")
        d.text(((x0 + x1) // 2, y - s(26)), name, font=font(s(20), "Bold"), fill=fg, anchor="mb")
    TOP, GND = s(150), s(470)
    # ground rail
    line((s(70), GND), (s(1010), GND))
    # ---- input loop
    BX = s(70); battery(BX, s(200), GND, "VBB\n0–12 V")
    line((BX, s(200)), (s(140), s(200)))
    resistor_h(s(140), s(250), s(200), "RB 47 kΩ")
    line((s(250), s(200)), (s(300), s(200)))
    _meter(d, s, (s(335), s(200)), s(34), "µA", meter, lw, 22)
    line((s(369), s(200)), (s(450), s(200))); line((s(450), s(200)), (s(450), s(300)))
    dot(s(450), s(300)); line((s(450), s(300)), (s(540), s(300)))
    line((s(450), s(300)), (s(450), s(350))); _meter(d, s, (s(450), s(385)), s(34), "V", meter, lw, 24)
    line((s(450), s(419)), (s(450), GND)); dot(s(450), GND)
    d.text((s(400), s(385)), "VBE", font=font(s(20), "Bold"), fill=meter, anchor="rm")
    # ---- transistor (NPN)
    cx, cy, r = s(590), s(300), s(62)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=fg, width=max(2, lw - 2))
    line((s(565), s(262)), (s(565), s(338)), accent, lw + s(3))
    line((s(540), s(300)), (s(565), s(300)), fg)
    line((s(565), s(282)), (s(612), s(244)), accent); line((s(612), s(244)), (s(612), TOP))
    line((s(565), s(318)), (s(612), s(356)), accent); line((s(612), s(356)), (s(612), GND)); dot(s(612), GND)
    # emitter arrow (pointing out, NPN)
    ex, ey = s(604), s(349); u = np.array([47, 38]) / np.hypot(47, 38); nrm = np.array([-u[1], u[0]])
    tip = np.array([ex, ey]) + u * s(8); bse = tip - u * s(24)
    d.polygon([tuple(tip), tuple(bse + nrm * s(11)), tuple(bse - nrm * s(11))], fill=accent)
    d.text((s(530), s(288)), "B", font=font(s(20), "Bold"), fill=fg, anchor="rb")
    d.text((s(626), s(220)), "C", font=font(s(20), "Bold"), fill=fg, anchor="la")
    d.text((s(626), s(380)), "E", font=font(s(20), "Bold"), fill=fg, anchor="la")
    d.text((cx - r + s(4), cy - r + s(2)), "BC547", font=font(s(20), "Bold"), fill=fg, anchor="rb")
    # ---- output loop
    dot(s(612), TOP); line((s(612), TOP), (s(740), TOP))
    _meter(d, s, (s(775), TOP), s(34), "mA", meter, lw, 22)
    line((s(809), TOP), (s(840), TOP)); resistor_h(s(840), s(950), TOP, "RC 470 Ω"); line((s(950), TOP), (s(1010), TOP))
    battery(s(1010), TOP, GND, "VCC\n0–15 V", left=True)
    line((s(612), s(200)), (s(700), s(200))); dot(s(612), s(200))
    line((s(700), s(200)), (s(700), s(350))); _meter(d, s, (s(700), s(385)), s(34), "V", meter, lw, 24)
    line((s(700), s(419)), (s(700), GND)); dot(s(700), GND)
    d.text((s(744), s(385)), "VCE", font=font(s(20), "Bold"), fill=meter, anchor="lm")
    if label:
        d.text((s(20), s(30)), "TRANSISTOR CE CHARACTERISTICS  (NPN BC547)", font=font(s(34), "Bold"), fill=accent)
        d.text((s(20), GND + s(30)), "Emitter dono circuits me COMMON (ground)  •  µA base me, mA collector me", font=font(s(22), "Medium"), fill=meter)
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
    # input characteristics: smooth model curves + sample points
    vv = np.linspace(0, 0.74, 400)
    for vce, col in ((0.0, c2), (5.0, c1)):
        ib = np.array([ic_ib(v, vce)[1] * 1e6 for v in vv]); m = ib <= IB_LIM * 1.05
        a1.plot(vv[m], ib[m], color=col, lw=2.4, label=f"VCE = {vce:.0f} V")
        pts = [(v, i) for v, i in zip(VBE_PTS, IB_IN[vce]) if i is not None]
        a1.plot([p[0] for p in pts], [p[1] for p in pts], "o", color=col, ms=5)
    a1.set_xlabel("VBE (V)", color=fg, fontsize=fs + 1); a1.set_ylabel("IB (µA)", color=fg, fontsize=fs + 1)
    a1.set_title("Input: IB vs VBE (VCE const)", color=fg, fontsize=fs + 1.5)
    a1.set_xlim(0, 0.76); a1.set_ylim(0, 160); _style(a1, fg, bg)
    a1.legend(loc="upper left", frameon=False, fontsize=fs, labelcolor=fg)
    # output characteristics
    vc = np.concatenate([np.linspace(0.0, 0.5, 120), np.linspace(0.5, 10, 120)])
    for ib, col in zip(IB_OUT, (c2, c3, c1)):
        ic = np.array([at_ib(ib * 1e-6, v)[0] * 1e3 for v in vc]); ic = np.maximum(ic, 0)
        a2.plot(vc, ic, color=col, lw=2.4, label=f"IB = {ib} µA")
        a2.plot(VCE_PTS, IC_OUT[ib], "o", color=col, ms=4)
    a2.plot([0, 10], [0, 0], color=sh, lw=2.4, label="IB = 0 (cut-off)")
    a2.axvspan(0, VKNEE, color=sh, alpha=0.15)
    a2.text(VKNEE + 0.1, 7.2, "← saturation", color=sh, fontsize=fs, va="center")
    a2.text(5, 6.95, "active region", color=fg, fontsize=fs, ha="center")
    a2.set_xlabel("VCE (V)", color=fg, fontsize=fs + 1); a2.set_ylabel("IC (mA)", color=fg, fontsize=fs + 1)
    a2.set_title("Output: IC vs VCE (IB const)", color=fg, fontsize=fs + 1.5)
    a2.set_xlim(0, 10.3); a2.set_ylim(-0.3, 7.8); _style(a2, fg, bg)
    a2.legend(loc="lower right", frameon=False, fontsize=fs, labelcolor=fg, ncol=2 if vert else 1)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print("VBE", VBE_PTS); [print(" VCE", k, v) for k, v in IB_IN.items()]
    print("VCE", VCE_PTS); [print(" IB", k, v) for k, v in IC_OUT.items()]
    print("ri", RI, "ro kΩ", RO, "βdc", BDC, "βac", BAC, "α", ALPHA, "VBB need", VBB_NEED, "VCC need", VCC_NEED, "Pmax", PDMAX, "shift mV", SHIFT_MV)
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c14.png", bg=(15, 23, 36, 255)); graph(f"{o}/g14.png"); graph(f"{o}/g14v.png", size=(6.6, 7.6))
