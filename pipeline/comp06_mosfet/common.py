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

# ---- IRLZ44N (logic-level N-channel, TO-220: 55 V, 47 A, RDS(on) ≤ 22 mΩ @10 V, ≤ 25 mΩ @5 V, ≤ 35 mΩ @4 V,
#      VGS(th) 1–2 V @ ID = 250 µA, IGSS ≤ 100 nA, Ciss ≈ 1700 pF, RθJA = 62 °C/W, TJ(max) 175 °C)
#  Model:  VGS < Vth : ID = 250 µA · exp((VGS − Vth)/(n VT))        (sub-threshold; Vth defined at 250 µA like the datasheet)
#          VGS ≥ Vth : saturation  ID = 250 µA + K (VGS − Vth)²   (VDS ≥ Vov)
#                      triode      ID = K [2 Vov VDS − VDS²]       (VDS < Vov)  → RDS(on) ≈ 1 / (2 K Vov)
VTH, K, NSUB, I_TH = 1.6, 6.1, 1.5, 250e-6
VDD, RL = 12.0, 12.0            # 12 V supply, 12 Ω load (= 12 V / 1 A, 12 W)
RG, RPD = 220.0, 10000.0        # gate resistor, gate pull-down
RDS_DS = {4.0: 0.035, 5.0: 0.025, 10.0: 0.022}   # datasheet max RDS(on)
RTHJA, TJMAX, TAMB = 62.0, 175.0, 25.0
CISS = 1700e-12


def id_dev(vgs, vds):
    if vds <= 0: return 0.0
    if vgs < VTH:
        return I_TH * np.exp((vgs - VTH) / (NSUB * VT)) * (1 - np.exp(-vds / VT))
    vov = vgs - VTH
    if vds >= vov: return I_TH + K * vov ** 2
    return K * (2 * vov * vds - vds ** 2) + I_TH * vds / vov


def operate(vgs, rl=RL):
    """returns ID (A), VDS (V) for the low-side switch at gate voltage vgs"""
    f = lambda i: id_dev(vgs, VDD - i * rl) - i
    hi = VDD / rl * (1 - 1e-12)
    if f(hi) >= 0: return hi, VDD - hi * rl
    i = brentq(f, 0.0, hi, xtol=1e-15)
    return i, VDD - i * rl


def rds_on(vgs):
    return 1 / (2 * K * (vgs - VTH))


def region(i, vds, vgs):
    if i < 1e-3: return "Cutoff (OFF)"
    if vds < (vgs - VTH): return "Ohmic (ON)"
    return "Linear (aadha ON)"


# ---- sample readings: Vin through RG = 220 Ω with 10 kΩ pull-down → VGS read on DMM (V 0.01, A 0.001)
VIN = [0.0, 1.0, 1.5, 1.6, 1.7, 1.8, 1.9, 2.0, 2.2, 2.5, 3.0, 4.0, 5.0]
DIV = RPD / (RPD + RG)
_rng = np.random.default_rng(206)
ROWS = []
for v in VIN:
    vg = round(v * DIV, 2)
    i, vds = operate(vg)
    ROWS.append(dict(vin=v, vgs=vg, id=round(i, 3), vds=round(vds, 3), p=round(i * vds * 1e3), reg=region(i, vds, vg)))
ID_T = [r["id"] for r in ROWS]; VDS_T = [r["vds"] for r in ROWS]

# ---- calculations
ON = ROWS[-1]
VGS_ON = ON["vgs"]
RDS_ON = rds_on(VGS_ON)                         # model value at VGS_ON
ID_ON = VDD / (RL + RDS_ON)
VDS_ON = ID_ON * RDS_ON
P_ON = ID_ON ** 2 * RDS_ON
P_LOAD = ID_ON ** 2 * RL
P_MAX = VDD ** 2 / (4 * RL)                     # linear region worst case: VDS = VDD/2, ID = 0.5 A
TRISE_ON = P_ON * RTHJA
TRISE_MAX = P_MAX * RTHJA
TJ_MAX_HALF = TAMB + TRISE_MAX
IG_PEAK = 5.0 / RG                              # charging current at the switching edge (A)
I_PD = 5.0 / (RG + RPD)                         # steady current taken from the pin (goes into pull-down, not gate)
TAU = RG * CISS                                 # gate RC time constant (input capacitance only)
DS_WORST_ON = 0.025                             # datasheet max at 5 V
P_ON_WORST = ID_ON ** 2 * DS_WORST_ON
# BJT comparison (previous video, 2N2222A): rated 600 mA max — 1 A load out of range
BJT_IMAX = 0.6

# ---- DMM diode-mode test of an N-MOSFET (1 mA test current)
DMM_ROWS = [("Source", "Drain", "0.512"), ("Drain", "Source", "OL"), ("Gate", "Source", "OL"),
            ("Gate", "Drain", "OL"), ("G → S charge, phir D–S", "", "≈ 0.05 (ON)"), ("G–S short, phir D–S", "", "OL (OFF)")]


def _selfcheck():
    r0 = ROWS[0]; assert r0["id"] == 0 and r0["vds"] == 12.0
    assert ON["reg"].startswith("Ohmic") and ON["vds"] < 0.05 and ON["id"] > 0.99
    lin = [r for r in ROWS if r["reg"].startswith("Linear")]
    assert len(lin) >= 2
    for r in ROWS: assert abs(r["vds"] - (VDD - r["id"] * RL)) < 0.015          # KVL on drain side
    assert abs(rds_on(4.0) - 0.0347) < 0.002 and rds_on(4.0) <= 0.035 and RDS_ON <= 0.025   # within datasheet max
    assert abs(rds_on(5.0) - 0.0241) < 0.001
    assert 1.0 <= VTH <= 2.0
    assert abs(P_MAX - 3.0) < 1e-9 and TJ_MAX_HALF > TJMAX   # half-on without heatsink would exceed TJ(max)
    assert TRISE_ON < 2
    assert IG_PEAK < 0.025                          # Arduino pin safe (< 40 mA abs max, 20 mA recommended-ish)
    assert max(r["p"] for r in ROWS) <= P_MAX * 1e3 + 1
_selfcheck()


# ---------------- drawings
def mosfet(d, s, x, y, color, lw, pch=False, label=True, diode=True):
    """enhancement MOSFET: gate lead from (x-60, y); drain up at (x+40, y-80); source down at (x+40, y+80)"""
    d.line([(x - s(60), y), (x - s(24), y)], fill=color, width=lw)
    d.line([(x - s(24), y - s(36)), (x - s(24), y + s(36))], fill=color, width=lw)            # gate plate
    for a, b in [(-42, -18), (-10, 10), (18, 42)]:                                             # broken channel
        d.line([(x - s(8), y + s(a)), (x - s(8), y + s(b))], fill=color, width=lw + 2)
    d.line([(x - s(8), y - s(30)), (x + s(40), y - s(30))], fill=color, width=lw)
    d.line([(x + s(40), y - s(30)), (x + s(40), y - s(80))], fill=color, width=lw)
    d.line([(x - s(8), y + s(30)), (x + s(40), y + s(30))], fill=color, width=lw)
    d.line([(x + s(40), y + s(30)), (x + s(40), y + s(80))], fill=color, width=lw)
    d.line([(x - s(8), y), (x + s(40), y)], fill=color, width=lw)
    d.line([(x + s(40), y), (x + s(40), y + s(30))], fill=color, width=lw)
    if not pch:   # arrow into channel
        tip = (x - s(4), y); d.polygon([tip, (x + s(18), y - s(10)), (x + s(18), y + s(10))], fill=color)
    else:         # arrow out of channel
        tip = (x + s(30), y); d.polygon([tip, (x + s(8), y - s(10)), (x + s(8), y + s(10))], fill=color)
    if diode:     # body diode between S and D
        bx = x + s(72)
        d.line([(x + s(40), y - s(56)), (bx, y - s(56)), (bx, y - s(14))], fill=color, width=max(2, lw - 2))
        d.line([(x + s(40), y + s(56)), (bx, y + s(56)), (bx, y + s(14))], fill=color, width=max(2, lw - 2))
        # body diode always points from source to drain for N-ch (S bottom) and drain to source for P-ch (S top): cathode on top
        d.polygon([(bx - s(12), y + s(14)), (bx + s(12), y + s(14)), (bx, y - s(8))], fill=color)
        d.line([(bx - s(12), y - s(10)), (bx + s(12), y - s(10))], fill=color, width=max(2, lw - 2))
    if label:
        f = font(s(19), "Bold")
        top, bot = ("S", "D") if pch else ("D", "S")
        d.text((x + s(52), y - s(78)), top, font=f, fill=color, anchor="lm")
        d.text((x - s(46), y - s(10)), "G", font=f, fill=color, anchor="mb")
        d.text((x + s(52), y + s(78)), bot, font=f, fill=color, anchor="lm")


def draw_parts(d, s, x, y, fg=(230, 236, 245), accent=(255, 196, 61), lab=(88, 166, 255)):
    """two TO-220 packages + N / P channel symbols"""
    lw = max(2, s(4))
    def to220(cx, name, note):
        d.rectangle([cx - s(52), y - s(120), cx + s(52), y - s(70)], fill=(170, 172, 178), outline=(110, 110, 115), width=max(1, lw // 2))
        d.ellipse([cx - s(14), y - s(109), cx + s(14), y - s(81)], fill=(15, 23, 36))
        d.rectangle([cx - s(52), y - s(70), cx + s(52), y + s(26)], fill=(30, 30, 34), outline=(110, 110, 115), width=max(1, lw // 2))
        d.text((cx, y - s(24)), name.split()[0], font=font(s(15), "Bold"), fill=(200, 200, 205), anchor="mm")
        for k, p in enumerate("GDS"):
            px = cx + s(-32 + 32 * k)
            d.line([(px, y + s(26)), (px, y + s(80))], fill=(200, 200, 205), width=lw)
            d.text((px, y + s(98)), p, font=font(s(24), "Bold"), fill=accent, anchor="mm")
        d.text((cx, y + s(128)), name, font=font(s(22), "Bold"), fill=lab, anchor="mt")
        d.text((cx, y + s(158)), note, font=font(s(17), "Medium"), fill=fg, anchor="mt")
    to220(x + s(80), "IRLZ44N (logic)", "5 V gate pe ON")
    to220(x + s(300), "IRF540N (std)", "RDS(on) @ 10 V")
    mosfet(d, s, x + s(500), y + s(10), fg, lw)
    d.text((x + s(530), y + s(128)), "N-channel", font=font(s(22), "Bold"), fill=lab, anchor="mt")
    d.text((x + s(530), y + s(158)), "arrow andar", font=font(s(17), "Medium"), fill=fg, anchor="mt")
    mosfet(d, s, x + s(720), y + s(10), fg, lw, pch=True)
    d.text((x + s(750), y + s(128)), "P-channel", font=font(s(22), "Bold"), fill=lab, anchor="mt")
    d.text((x + s(750), y + s(158)), "arrow bahar", font=font(s(17), "Medium"), fill=fg, anchor="mt")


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
    QX, QY = s(640), s(370)              # MOSFET centre
    CX = QX + s(40)                      # drain / source x
    # input source Vin
    IX = s(120)
    line((IX, QY - s(40)), (IX, s(250))); line((IX, QY + s(40)), (IX, GND))
    d.ellipse([IX - s(40), QY - s(40), IX + s(40), QY + s(40)], outline=accent, width=lw)
    d.text((IX, QY - s(14)), "+", font=font(s(26), "Bold"), fill=accent, anchor="mm")
    d.text((IX, QY + s(16)), "−", font=font(s(26), "Bold"), fill=accent, anchor="mm")
    d.multiline_text((IX - s(50), QY), "Vin\n0–5 V", font=font(s(20), "Bold"), fill=fg, anchor="rm", align="right")
    line((IX, s(250)), (s(240), s(250)))
    resistor_h(d, s, s(240), s(370), s(250), accent, lw)
    d.text((s(305), s(250) - s(28)), "RG = 220 Ω", font=font(s(21), "Bold"), fill=accent, anchor="mb")
    line((s(370), s(250)), (s(470), s(250))); dot(s(470), s(250))
    line((s(470), s(250)), (s(540), s(250))); line((s(540), s(250)), (s(540), QY)); line((s(540), QY), (QX - s(60), QY))
    # pull-down
    line((s(470), s(250)), (s(470), s(300)))
    resistor_v(d, s, s(470), s(300), s(430), accent, lw)
    line((s(470), s(430)), (s(470), GND)); dot(s(470), GND)
    d.multiline_text((s(450), s(365)), "10 kΩ\npull-\ndown", font=font(s(17), "Bold"), fill=accent, anchor="rm", align="right")
    # VGS meter
    VG = s(300)
    d.text((s(560), QY + s(40)), "VGS", font=font(s(18), "Bold"), fill=meter, anchor="lm")
    _meter(d, s, (s(580), QY + s(100)), s(26), "V", meter, max(2, lw - 2), 20)
    d.line([(s(540), QY), (s(540), QY + s(100)), (s(554), QY + s(100))], fill=meter, width=max(2, lw - 2))
    d.line([(s(606), QY + s(100)), (CX, QY + s(100))], fill=meter, width=max(2, lw - 2))
    mosfet(d, s, QX, QY, fg, lw)
    d.text((CX + s(80), QY + s(128)), "IRLZ44N", font=font(s(20), "Bold"), fill=fg, anchor="lm")
    # drain side: +12 V → ID meter → RL → D
    line((CX, QY + s(80)), (CX, GND))
    line((CX, QY - s(80)), (CX, s(270)))
    resistor_v(d, s, CX, s(200), s(270), accent, lw)
    d.multiline_text((CX - s(30), s(235)), "RL = 12 Ω\n(12 V / 1 A\nload)", font=font(s(18), "Bold"), fill=accent, anchor="rm", align="right")
    line((CX, s(200)), (CX, s(178)))
    _meter(d, s, (CX, s(144)), s(34), "A", meter, lw, 24)
    d.text((CX + s(44), s(144)), "ID (A)", font=font(s(18), "Bold"), fill=meter, anchor="lm")
    line((CX, s(110)), (CX, TOP))
    SX = s(1000)
    line((CX, TOP), (SX, TOP)); line((SX, TOP), (SX, s(290)))
    mid = s(320)
    for k, (w, off) in enumerate([(s(44), -s(30)), (s(22), -s(10)), (s(44), s(10)), (s(22), s(30))]):
        line((SX - w, mid + off), (SX + w, mid + off), accent if k % 2 == 0 else fg, max(3, lw - (0 if k % 2 == 0 else 1)))
    d.text((SX + s(58), mid - s(30)), "+", font=font(s(28), "Bold"), fill=accent, anchor="mm")
    d.multiline_text((SX + s(56), mid + s(18)), "12 V\nDC", font=font(s(22), "Bold"), fill=fg, anchor="lm")
    line((SX, mid + s(30)), (SX, GND))
    line((IX, GND), (SX, GND))
    dot(CX, GND)
    # VDS meter between D and S
    VX = s(870)
    dot(CX, QY - s(80)); line((CX, QY - s(80)), (VX, QY - s(80))); line((VX, QY - s(80)), (VX, QY - s(34)))
    _meter(d, s, (VX, QY), s(34), "V", meter, lw, 24)
    line((VX, QY + s(34)), (VX, QY + s(80))); line((VX, QY + s(80)), (CX, QY + s(80))); dot(CX, QY + s(80))
    d.text((VX + s(42), QY), "VDS", font=font(s(18), "Bold"), fill=meter, anchor="lm")
    d.text((s(300), GND + s(10)), "GND (common)", font=font(s(18), "Bold"), fill=fg, anchor="mt")
    if label:
        d.text((s(20), s(20)), "N-MOSFET LOW-SIDE SWITCH:  5 V signal → 1 A load", font=font(s(32), "Bold"), fill=accent)
        d.text((s(20), GND + s(46)), "Vin 0 → 5 V badhao  •  VGS, ID, VDS note karo  •  source seedha GND pe", font=font(s(20), "Medium"), fill=meter)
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
    vv = np.linspace(0, 5, 1200)
    op = [operate(v) for v in vv]
    idd = np.array([o[0] for o in op]); vds = np.array([o[1] for o in op]); p = idd * vds
    off_end = vv[np.argmax(idd > 1e-3)]; on_start = vv[np.argmax(vds < (vv - VTH))]
    VG_T = [r["vgs"] for r in ROWS]
    for a in (a1, a2):
        a.axvspan(0, off_end, color=c2, alpha=0.10); a.axvspan(off_end, on_start, color=sh, alpha=0.14); a.axvspan(on_start, 5, color=c3, alpha=0.10)
    a1.plot(vv, idd, color=c1, lw=2.4, label="ID (A)")
    a1.plot(VG_T, ID_T, "o", color=c1, ms=5)
    a1b = a1.twinx(); a1b.plot(vv, vds, color=c2, lw=2.4, label="VDS (V)"); a1b.plot(VG_T, VDS_T, "s", color=c2, ms=4)
    a1b.set_ylim(0, 13); a1b.tick_params(colors=c2); a1b.spines["right"].set_color(c2)
    for sp in ["top", "left", "bottom"]: a1b.spines[sp].set_visible(False)
    a1b.set_ylabel("VDS (V)", color=c2, fontsize=fs + 1)
    a1.set_ylim(0, 1.15); a1.set_xlim(0, 5)
    a1.text(off_end / 2, 1.08, "OFF", color=c2, fontsize=fs + 1, ha="center", weight="bold")
    a1.annotate("Linear", ((off_end + on_start) / 2, 1.0), (2.4, 0.62), color=sh, fontsize=fs + 1, weight="bold",
                arrowprops=dict(arrowstyle="->", color=sh))
    a1.text((on_start + 5) / 2, 1.08, "ON (ohmic)", color=c3, fontsize=fs + 1, ha="center", weight="bold")
    a1.set_xlabel("VGS (V)", color=fg, fontsize=fs + 1); a1.set_ylabel("ID (A)", color=c1, fontsize=fs + 1)
    a1.set_title("Gate voltage se 1 A ON / OFF", color=fg, fontsize=fs + 1.5, pad=18); _style(a1, fg, bg)
    h1, l1 = a1.get_legend_handles_labels(); h2, l2 = a1b.get_legend_handles_labels()
    a1.legend(h1 + h2, l1 + l2, loc="center right", frameon=False, fontsize=fs, labelcolor=fg)
    a2.plot(vv, p, color=sh, lw=2.4, label="P = VDS × ID")
    a2.plot(VG_T, [r["p"] / 1e3 for r in ROWS], "o", color=sh, ms=5)
    k = int(np.argmax(p))
    a2.annotate(f"Aadha ON: {p[k]:.1f} W (bina heatsink {TJ_MAX_HALF:.0f} °C!)", (vv[k], p[k]), (2.05, 2.55), color=sh, fontsize=fs,
                arrowprops=dict(arrowstyle="->", color=sh))
    a2.annotate(f"Full ON: sirf {P_ON * 1e3:.0f} mW", (5, P_ON), (3.0, 0.7), color=c3, fontsize=fs, arrowprops=dict(arrowstyle="->", color=c3))
    a2.set_xlabel("VGS (V)", color=fg, fontsize=fs + 1); a2.set_ylabel("MOSFET me power (W)", color=fg, fontsize=fs + 1)
    a2.set_title("Heat: linear region se jaldi nikal jao", color=fg, fontsize=fs + 1.5, pad=18); a2.set_xlim(0, 5); a2.set_ylim(0, 3.4); _style(a2, fg, bg)
    a2.legend(loc="upper right", frameon=False, fontsize=fs, labelcolor=fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    for r in ROWS: print(r)
    print("RDS_ON mΩ", round(RDS_ON * 1e3, 1), "ID_ON", round(ID_ON, 4), "VDS_ON mV", round(VDS_ON * 1e3, 1), "P_ON mW", round(P_ON * 1e3, 1),
          "P_LOAD", round(P_LOAD, 2), "Pmax", P_MAX, "Trise_on", round(TRISE_ON, 2), "Tj half", TJ_MAX_HALF,
          "IGpk mA", round(IG_PEAK * 1e3, 1), "Ipd mA", round(I_PD * 1e3, 3), "tau ns", round(TAU * 1e9, 1), "P_worst", round(P_ON_WORST * 1e3, 1))
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c.png", bg=(15, 23, 36, 255)); graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
    im = Image.new("RGB", (950, 380), (15, 23, 36)); draw_parts(ImageDraw.Draw(im), lambda v: v, 40, 180); im.save(f"{o}/t.png")
