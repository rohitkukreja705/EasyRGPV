from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import math

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- Automatic street light: LDR divider -> LM358 comparator with hysteresis -> BC547 -> 12 V relay -> 12 V LED lamp
VCC = 12.0
# LDR (GL5528-type CdS): R = R10 * (E / 10 lux) ** (-GAMMA)   (datasheet: 8-20 k at 10 lux, gamma ~0.6, dark >= 1 M)
R10, GAMMA, R_DARK = 15e3, 0.6, 1e6
R1 = 10e3                         # fixed resistor under the LDR: node A = VCC * R1 / (R1 + R_LDR)  -> A falls in the dark
RA, RB, RF = 10e3, 6.8e3, 47e3    # reference divider (+12 V - RA - B - RB - GND) with feedback RF from output to B
VOH, VOL = 10.5, 0.02             # LM358 output high (about VCC - 1.5 V) / low at light load
R4 = 4.7e3                        # base resistor
VBE, VCE_SAT = 0.7, 0.2
R_COIL = 400.0                    # 12 V relay coil
LAMP_W = 5.0                      # 12 V LED lamp on the relay's NO contact
BETA_MIN = 110                    # BC547 hFE (A grade minimum)


def r_ldr(lux):
    return np.minimum(R10 * (np.asarray(lux, float) / 10.0) ** (-GAMMA), R_DARK)


def v_a(lux): return VCC * R1 / (R1 + r_ldr(lux))


def v_b(vout):  # node B by nodal analysis
    return (VCC / RA + vout / RF) / (1 / RA + 1 / RB + 1 / RF)


VL = v_b(VOL)          # threshold while lamp is OFF: lamp turns ON when A falls below this
VU = v_b(VOH)          # threshold while lamp is ON: lamp turns OFF when A rises above this
HYST = VU - VL
R_ON = R1 * (VCC / VL - 1)      # LDR resistance where the lamp switches ON (getting dark)
R_OFF = R1 * (VCC / VU - 1)     # LDR resistance where it switches OFF (getting bright)
LUX_ON = 10 * (R_ON / R10) ** (-1 / GAMMA)
LUX_OFF = 10 * (R_OFF / R10) ** (-1 / GAMMA)
IB = (VOH - VBE) / R4
IC = (VCC - VCE_SAT) / R_COIL
BETA_F = IC / IB
I_LAMP = LAMP_W / VCC
I_REF = VCC / (RA + RB)          # approx. divider current

# sample readings: evening (getting darker) then morning (getting brighter). State follows the hysteresis.
EVENING = [300, 100, 30, 15, 10, 7, 3, 1]
MORNING = [3, 7, 10, 11, 16, 30, 100]
OBS = []
_on = False
for phase, seq in (("Evening", EVENING), ("Morning", MORNING)):
    for lux in seq:
        a = float(v_a(lux)); thr = VU if _on else VL
        if not _on and a < VL: _on = True
        elif _on and a > VU: _on = False
        OBS.append(dict(phase=phase, lux=lux, r=float(r_ldr(lux)), va=a, vb=VU if _on else VL,
                        vout=VOH if _on else VOL, on=_on))


def _selfcheck():
    assert 4.4 < VL < 4.55 and 5.25 < VU < 5.35 and 0.7 < HYST < 0.9
    assert 16e3 < R_ON < 17.5e3 and 12e3 < R_OFF < 13e3
    assert 7.5 < LUX_ON < 9 and 12.5 < LUX_OFF < 14
    assert 2.0e-3 < IB < 2.2e-3 and 0.029 < IC < 0.030 and BETA_F < BETA_MIN / 5   # driven hard into saturation
    for q in OBS:  # no reading sits within 10 % of a threshold (clear demo)
        assert abs(q["lux"] - LUX_ON) / LUX_ON > 0.1 and abs(q["lux"] - LUX_OFF) / LUX_OFF > 0.1
    s10 = [q["on"] for q in OBS if q["lux"] == 10]
    assert s10 == [False, True]          # same 10 lux: OFF in the evening, ON in the morning
_selfcheck()

# positions (base 1100x560 drawing units) of key parts, used for zoom rings in the video and thumbnail
SPOT = {"ldr": (110, 200, 70), "ref": (250, 330, 70), "opamp": (500, 310, 95), "rf": (480, 175, 60),
        "q": (735, 310, 60), "relay": (790, 165, 70), "lamp": (980, 330, 70), "diode": (850, 165, 55)}


# ---------------- drawing helpers
def resistor_v(d, x, y0, y1, color, lw, s):
    a, b = y0 + (y1 - y0) * 0.25, y0 + (y1 - y0) * 0.75
    d.line([(x, y0), (x, a)], fill=color, width=lw); d.line([(x, b), (x, y1)], fill=color, width=lw)
    n = 6; h = (b - a) / n; pts = [(x, a)]
    for k in range(n): pts.append((x + (s(11) if k % 2 == 0 else -s(11)), a + h * (k + 0.5)))
    pts.append((x, b)); d.line(pts, fill=color, width=lw)


def resistor_h(d, x0, x1, y, color, lw, s):
    a, b = x0 + (x1 - x0) * 0.25, x0 + (x1 - x0) * 0.75
    d.line([(x0, y), (a, y)], fill=color, width=lw); d.line([(b, y), (x1, y)], fill=color, width=lw)
    n = 6; w = (b - a) / n; pts = [(a, y)]
    for k in range(n): pts.append((a + w * (k + 0.5), y + (s(11) if k % 2 == 0 else -s(11))))
    pts.append((b, y)); d.line(pts, fill=color, width=lw)


def diode(d, a, b, color, lw, s):
    ax, ay = a; bx, by = b
    L = math.hypot(bx - ax, by - ay); ux, uy = (bx - ax) / L, (by - ay) / L; px, py = -uy, ux
    mx, my = (ax + bx) / 2, (ay + by) / 2; t = s(14)
    tip = (mx + ux * t, my + uy * t); base = (mx - ux * t, my - uy * t)
    d.line([a, base], fill=color, width=lw); d.line([tip, b], fill=color, width=lw)
    d.polygon([tip, (base[0] + px * t, base[1] + py * t), (base[0] - px * t, base[1] - py * t)], fill=color)
    d.line([(tip[0] + px * t, tip[1] + py * t), (tip[0] - px * t, tip[1] - py * t)], fill=color, width=lw)


def arrow(d, a, b, color, lw, s):
    d.line([a, b], fill=color, width=lw)
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); L = s(11)
    d.polygon([b, (b[0] - L * math.cos(ang - 0.5), b[1] - L * math.sin(ang - 0.5)),
               (b[0] - L * math.cos(ang + 0.5), b[1] - L * math.sin(ang + 0.5))], fill=color)


def dot(d, x, y, color, s): r = s(6); d.ellipse([x - r, y - r, x + r, y + r], fill=color)


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255), label=True, lamp_on=True, hl=None, hlc=(255, 80, 80)):
    W, H = int(1100 * scale), int(560 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    s = lambda v: v * scale; lw = max(3, int(s(4)))
    red, green = (255, 90, 90), (80, 220, 140)
    lf = font(int(s(17)), "Bold"); sf = font(int(s(15)), "Medium")
    YT, YG = s(100), s(500)
    d.line([(s(60), YT), (s(1060), YT)], fill=red, width=lw); d.text((s(20), YT + s(8)), "+12 V", font=lf, fill=red, anchor="lt")
    d.line([(s(60), YG), (s(1060), YG)], fill=fg, width=lw); d.text((s(20), YG + s(10)), "GND", font=lf, fill=fg, anchor="lt")
    # --- LDR (top) + R1 (bottom): node A
    X1, YA = s(110), s(335)
    m = (YT + YA) / 2
    d.line([(X1, YT), (X1, m - s(40))], fill=accent, width=lw); d.line([(X1, m + s(40)), (X1, YA)], fill=accent, width=lw)
    d.ellipse([X1 - s(30), m - s(40), X1 + s(30), m + s(40)], outline=accent, width=max(2, lw - 1))
    d.rectangle([X1 - s(9), m - s(26), X1 + s(9), m + s(26)], outline=accent, width=max(2, lw - 1))
    for k in (-1, 1):
        arrow(d, (X1 - s(75), m - s(45) + k * s(14)), (X1 - s(35), m - s(15) + k * s(14)), accent, max(2, lw - 1), s)
    d.text((X1 + s(38), m - s(12)), "LDR", font=lf, fill=accent, anchor="lm"); d.text((X1 + s(38), m + s(10)), "light", font=sf, fill=accent, anchor="lm")
    dot(d, X1, YT, red, s)
    resistor_v(d, X1, YA, YG, fg, lw, s); dot(d, X1, YG, fg, s)
    d.text((X1 + s(20), s(420)), "R1", font=lf, fill=fg, anchor="lm"); d.text((X1 + s(20), s(442)), "10 kΩ", font=sf, fill=fg, anchor="lm")
    dot(d, X1, YA, accent, s); d.text((X1 - s(12), YA), "A", font=lf, fill=accent, anchor="rm")
    # --- reference divider RA / RB : node B, with a hop where A's wire crosses RB
    X2, YB = s(250), s(285)
    resistor_v(d, X2, YT, YB, fg, lw, s); dot(d, X2, YT, red, s)
    d.text((X2 + s(18), s(175)), "RA", font=lf, fill=fg, anchor="lm"); d.text((X2 + s(18), s(197)), "10 kΩ", font=sf, fill=fg, anchor="lm")
    hr = s(10)
    d.line([(X2, YB), (X2, YA - hr)], fill=fg, width=lw)
    d.line([(X2, YA + hr), (X2, s(370))], fill=fg, width=lw)
    resistor_v(d, X2, s(370), YG, fg, lw, s); dot(d, X2, YG, fg, s)
    d.text((X2 + s(18), s(440)), "RB", font=lf, fill=fg, anchor="lm"); d.text((X2 + s(18), s(462)), "6.8 kΩ", font=sf, fill=fg, anchor="lm")
    # A wire to (-) input with a hop over RB
    d.line([(X1, YA), (X2 - hr, YA)], fill=accent, width=lw)
    d.arc([X2 - hr, YA - hr, X2 + hr, YA + hr], 180, 360, fill=accent, width=lw)
    d.line([(X2 + hr, YA), (s(430), YA)], fill=accent, width=lw)
    dot(d, X2, YB, fg, s); d.text((X2 - s(12), YB), "B", font=lf, fill=meter, anchor="rm")
    # --- op-amp LM358 : + at top (y=285), - at bottom (y=335)
    ox0, ox1, oy0, oy1 = s(430), s(570), s(240), s(380); oyc = (oy0 + oy1) / 2
    d.polygon([(ox0, oy0), (ox0, oy1), (ox1, oyc)], outline=fg, width=lw)
    d.line([(X2, YB), (ox0, YB)], fill=meter, width=lw)
    d.text((ox0 + s(10), YB), "+", font=lf, fill=fg, anchor="lm"); d.text((ox0 + s(10), YA), "−", font=lf, fill=fg, anchor="lm")
    d.text((ox0 + s(48), oyc), "LM358", font=sf, fill=fg, anchor="lm")
    d.text((ox0 - s(4), YB - s(6)), "3", font=sf, fill=meter, anchor="rb"); d.text((ox0 - s(4), YA - s(6)), "2", font=sf, fill=accent, anchor="rb")
    xs = s(495); yt_ = oy0 + (xs - ox0) / (ox1 - ox0) * (oyc - oy0)
    d.line([(xs, yt_), (xs, yt_ - s(18))], fill=red, width=max(2, lw - 1)); d.text((xs + s(8), yt_ - s(14)), "8: +12 V", font=sf, fill=red, anchor="lm")
    d.line([(xs, oy1 - (yt_ - oy0)), (xs, YG)], fill=fg, width=max(2, lw - 1)); dot(d, xs, YG, fg, s); d.text((xs + s(6), s(440)), "4: GND", font=sf, fill=fg)
    # --- feedback RF from output to B (drawn above the op-amp)
    XO = s(610)
    d.line([(ox1, oyc), (XO, oyc)], fill=fg, width=lw); dot(d, XO, oyc, fg, s); d.text((ox1 + s(4), oyc - s(6)), "1", font=sf, fill=fg, anchor="lb")
    YF = s(185)
    d.line([(XO, oyc), (XO, YF)], fill=fg, width=lw)
    resistor_h(d, s(370), XO, YF, meter, lw, s)
    d.line([(s(370), YF), (s(370), YB)], fill=meter, width=lw); dot(d, s(370), YB, meter, s)
    d.text((s(490), YF - s(16)), "RF 47 kΩ (hysteresis)", font=sf, fill=meter, anchor="mb")
    # --- base resistor + BC547
    XB = s(720)
    resistor_h(d, XO, XB - s(15), oyc, fg, lw, s); d.text((s(658), oyc + s(18)), "R4 4.7 kΩ", font=sf, fill=fg, anchor="mt")
    d.line([(XB - s(15), oyc), (XB, oyc)], fill=fg, width=lw)
    d.line([(XB, oyc - s(28)), (XB, oyc + s(28))], fill=fg, width=lw + 1)
    XC = s(770)
    d.line([(XB, oyc - s(12)), (XC, oyc - s(45))], fill=fg, width=lw); d.line([(XC, oyc - s(45)), (XC, s(250))], fill=fg, width=lw)
    arrow(d, (XB, oyc + s(12)), (XC, oyc + s(45)), fg, lw, s); d.line([(XC, oyc + s(45)), (XC, YG)], fill=fg, width=lw); dot(d, XC, YG, fg, s)
    d.ellipse([XB - s(20), oyc - s(55), XC + s(12), oyc + s(55)], outline=fg, width=max(2, lw - 2))
    d.text((XC + s(14), oyc + s(12)), "Q1", font=lf, fill=fg, anchor="lm"); d.text((XC + s(14), oyc + s(34)), "BC547", font=sf, fill=fg, anchor="lm")
    # --- relay coil + flyback diode
    cy0, cy1 = s(130), s(220)
    d.line([(XC, YT), (XC, cy0)], fill=fg, width=lw); d.line([(XC, cy1), (XC, s(250))], fill=fg, width=lw)
    d.rectangle([XC - s(22), cy0, XC + s(22), cy1], outline=accent, width=lw)
    d.line([(XC - s(22), cy0 + s(15)), (XC + s(22), cy1 - s(15))], fill=accent, width=max(2, lw - 2))
    d.text((XC - s(30), s(175)), "Relay\n12 V\n400 Ω", font=sf, fill=accent, anchor="rm", align="right")
    dot(d, XC, YT, red, s); dot(d, XC, s(250), fg, s)
    XD = s(850)
    d.line([(XC, s(250)), (XD, s(250))], fill=fg, width=lw)
    diode(d, (XD, s(250)), (XD, YT), fg, lw, s); dot(d, XD, YT, red, s)
    d.text((XD + s(16), s(178)), "D1", font=lf, fill=fg, anchor="lm"); d.text((XD + s(16), s(200)), "1N4007", font=sf, fill=fg, anchor="lm")
    # --- relay NO contact + lamp
    XL = s(980)
    dot(d, XL, YT, red, s); d.line([(XL, YT), (XL, s(205))], fill=fg, width=lw)
    dot(d, XL, s(205), fg, s); dot(d, XL, s(265), fg, s)
    if lamp_on: d.line([(XL, s(205)), (XL, s(265))], fill=green, width=lw)
    else: d.line([(XL, s(265)), (XL - s(32), s(213))], fill=fg, width=lw)
    d.text((XL + s(14), s(235)), "NO", font=sf, fill=fg, anchor="lm")
    d.text((XL - s(40), s(235)), "relay\ncontact", font=sf, fill=MUTED, anchor="rm", align="right")
    d.line([(XL, s(265)), (XL, s(300))], fill=fg, width=lw)
    lr = s(32); lc = (255, 214, 0) if lamp_on else fg
    if lamp_on:
        for k in range(8):
            ang = k * math.pi / 4
            d.line([(XL + math.cos(ang) * (lr + s(8)), s(332) + math.sin(ang) * (lr + s(8))),
                    (XL + math.cos(ang) * (lr + s(20)), s(332) + math.sin(ang) * (lr + s(20)))], fill=lc, width=max(2, lw - 1))
    d.ellipse([XL - lr, s(300), XL + lr, s(364)], outline=lc, width=lw)
    d.line([(XL - lr * 0.7, s(332) - lr * 0.7), (XL + lr * 0.7, s(332) + lr * 0.7)], fill=lc, width=max(2, lw - 1))
    d.line([(XL - lr * 0.7, s(332) + lr * 0.7), (XL + lr * 0.7, s(332) - lr * 0.7)], fill=lc, width=max(2, lw - 1))
    d.text((XL - s(62), s(322)), "LAMP", font=lf, fill=lc, anchor="rm"); d.text((XL - s(62), s(344)), "12 V 5 W", font=sf, fill=lc, anchor="rm")
    d.line([(XL, s(364)), (XL, YG)], fill=fg, width=lw); dot(d, XL, YG, fg, s)
    if label:
        d.text((s(20), s(18)), "AUTOMATIC STREET LIGHT: LDR → LM358 comparator → BC547 → relay → lamp", font=font(int(s(25)), "Bold"), fill=accent)
        d.text((s(20), s(52)), "Dark: LDR resistance rises, A falls below B, output goes HIGH, lamp ON", font=font(int(s(18)), "Medium"), fill=fg)
    if hl:
        x, y, r = SPOT[hl]
        for k, c in ((max(6, lw + 3), (0, 0, 0)), (max(4, lw), hlc)):
            d.ellipse([s(x - r), s(y - r), s(x + r), s(y + r)], outline=c, width=k)
    img.save(path)
    return img


MUTED = (140, 155, 180)


def _style(ax, fg, bg):
    ax.set_facecolor(bg); ax.tick_params(colors=fg)
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
    for sp in ["left", "bottom"]: ax.spines[sp].set_color(fg)
    ax.grid(alpha=0.15, color=fg, which="both")


def graph(path, dark=True, size=(12, 5.2)):
    fg, bg, c1, c2, c3, c4 = (("#E6ECF5", "#0F1724", "#FFC43D", "#58A6FF", "#FF6B6B", "#50DC8C") if dark
                              else ("#1A2233", "white", "#D9480F", "#1F6FD1", "#C92A2A", "#2B8A3E"))
    vert = size[1] > size[0]
    fig, (a1, a2) = plt.subplots(2 if vert else 1, 1 if vert else 2, figsize=size, dpi=150); fig.patch.set_facecolor(bg)
    fs = 9 if vert else 10.5
    lux = np.logspace(-0.3, 3, 300)
    a1.loglog(lux, r_ldr(lux) / 1e3, color=c1, lw=2.6, label="LDR resistance (GL5528 type)")
    a1.axhline(R_ON / 1e3, color=c4, lw=1.2, ls="--"); a1.axhline(R_OFF / 1e3, color=c3, lw=1.2, ls="--")
    a1.text(150, R_ON / 1e3 * 1.12, f"ON above {R_ON / 1e3:.1f} kΩ", color=c4, fontsize=fs - 1, ha="center")
    a1.text(150, R_OFF / 1e3 * 0.74, f"OFF below {R_OFF / 1e3:.1f} kΩ", color=c3, fontsize=fs - 1, ha="center")
    a1.plot([q["lux"] for q in OBS], [q["r"] / 1e3 for q in OBS], "o", color=c2, ms=6, label="sample readings")
    a1.set_xlabel("Light (lux, log scale)", color=fg, fontsize=fs + 1); a1.set_ylabel("LDR resistance (kΩ)", color=fg, fontsize=fs + 1)
    a1.set_title("Darker → higher LDR resistance", color=fg, fontsize=fs + 1.5, pad=10); _style(a1, fg, bg)
    a1.legend(loc="lower left", frameon=False, fontsize=fs - 1.5, labelcolor=fg)
    # hysteresis loop: lamp state vs lux
    lo, hi = 0.6, 400
    a2.set_xscale("log")
    a2.plot([hi, LUX_ON, LUX_ON, lo], [0, 0, 1, 1], color=c2, lw=2.6, label="evening (getting darker)")
    a2.plot([lo, LUX_OFF, LUX_OFF, hi], [1.03, 1.03, 0.03, 0.03], color=c1, lw=2.6, ls="--", label="morning (getting brighter)")
    a2.annotate("", (LUX_ON, 0.55), (LUX_ON, 0.35), arrowprops=dict(arrowstyle="->", color=c2, lw=2))
    a2.annotate("", (LUX_OFF, 0.45), (LUX_OFF, 0.65), arrowprops=dict(arrowstyle="->", color=c1, lw=2))
    a2.text(LUX_ON / 1.08, 0.5, f"ON at\n{LUX_ON:.1f} lux", color=c2, fontsize=fs - 1, ha="right", va="center")
    a2.text(LUX_OFF * 1.08, 0.5, f"OFF at\n{LUX_OFF:.1f} lux", color=c1, fontsize=fs - 1, ha="left", va="center")
    a2.axvspan(LUX_ON, LUX_OFF, color=c4, alpha=0.12)
    a2.set_xlim(lo, hi); a2.set_ylim(-0.25, 1.35); a2.set_yticks([0, 1]); a2.set_yticklabels(["OFF", "ON"])
    a2.set_xlabel("Light (lux, log scale)", color=fg, fontsize=fs + 1); a2.set_ylabel("Lamp", color=fg, fontsize=fs + 1)
    a2.set_title("Two thresholds = no flicker (hysteresis)", color=fg, fontsize=fs + 1.5, pad=10); _style(a2, fg, bg)
    a2.legend(loc="upper right", frameon=False, fontsize=fs - 1.5, labelcolor=fg)
    from matplotlib.ticker import FuncFormatter
    for ax in (a1.xaxis, a1.yaxis, a2.xaxis): ax.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print(f"VL {VL:.3f} VU {VU:.3f} H {HYST:.3f} Ron {R_ON:.0f} Roff {R_OFF:.0f} luxON {LUX_ON:.2f} luxOFF {LUX_OFF:.2f}")
    print(f"IB {IB*1e3:.2f} mA IC {IC*1e3:.1f} mA betaF {BETA_F:.1f} Ilamp {I_LAMP:.3f} Iref {I_REF*1e3:.2f} mA")
    for q in OBS: print(q["phase"], q["lux"], f"{q['r']/1e3:.1f}k", f"{q['va']:.2f}", f"{q['vb']:.2f}", q["on"])
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c.png", bg=(15, 23, 36, 255)); circuit(f"{o}/c2.png", bg=(15, 23, 36, 255), lamp_on=False, label=False, hl="ldr")
    graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
