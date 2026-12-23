from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import math

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- Water level indicator: 5 probes in a tank (COM at the bottom = +9 V), 4 × BC547 switches, 4 LEDs, buzzer at FULL
VCC = 9.0
VBE, VCE_SAT = 0.7, 0.2
RB = 1e3                  # base resistor in series with every probe (protects the base if two probes touch)
R_LED = 470.0             # LED series resistor
R_W = 15e3                # sample resistance of tap water between a probe tip and the COM probe (varies a lot!)
TANK_CM = 40              # tank height
PROBE_CM = [10, 20, 30, 36]          # probe tip heights for 25 %, 50 %, 75 %, FULL
LEVEL_NAME = ["25 %", "50 %", "75 %", "FULL"]
LED_COL = ["Red", "Yellow", "Green", "Blue"]
VF = [2.0, 2.1, 2.2, 3.0]            # typical LED forward voltages
I_BUZ = 20e-3             # 9 V active buzzer, typical current (parallel to the FULL LED branch)
BETA_MIN = 110            # BC547 hFE (A grade minimum)
BATT_MAH = 500            # typical 9 V alkaline battery capacity (less at high current)

IB = (VCC - VBE) / (R_W + RB)                         # base current through water + RB (each covered probe)
IB_SHORT = (VCC - VBE) / RB                           # if a probe touches COM directly
I_LED = [(VCC - VCE_SAT - v) / R_LED for v in VF]     # collector current of each LED branch
IC = I_LED[:3] + [I_LED[3] + I_BUZ]                   # Q4 also carries the buzzer
BETA_F = [ic / IB for ic in IC]                       # forced beta (must be < hFE for saturation)
RW_MAX = [(VCC - VBE) / (ic / BETA_MIN) - RB for ic in IC]   # largest water resistance that still saturates Q
I_FULL = sum(IC) + 4 * IB                             # battery current with a full tank
BATT_H = BATT_MAH / (I_FULL * 1e3)


def covered(level_cm): return [level_cm >= h for h in PROBE_CM]


def state(level_cm):
    c = covered(level_cm)
    i = sum(ic + IB for ic, on in zip(IC, c) if on)
    return dict(level=level_cm, pct=100 * level_cm / TANK_CM, n=sum(c), leds=c, buzzer=c[3], ib=IB if any(c) else 0.0, i=i)


LEVELS = [0, 6, 12, 17, 23, 27, 33, 39]
OBS = [state(l) for l in LEVELS]


def _selfcheck():
    assert abs(IB - 0.519e-3) < 0.002e-3
    assert abs(I_LED[0] - 14.47e-3) < 0.02e-3 and abs(I_LED[3] - 12.34e-3) < 0.02e-3
    assert all(b < BETA_MIN for b in BETA_F)                      # every stage saturates at R_W = 15 k
    assert 61e3 < RW_MAX[0] < 65e3 and 26e3 < RW_MAX[3] < 28e3   # buzzer stage is the weak one
    assert R_W < min(RW_MAX)
    assert 0.07 < I_FULL < 0.08 and 6 < BATT_H < 7.5
    assert [q["n"] for q in OBS] == [0, 0, 1, 1, 2, 2, 3, 4]
    for q in OBS:  # no sample level sits on a probe tip
        assert all(abs(q["level"] - h) >= 2 for h in PROBE_CM)
_selfcheck()

# drawing geometry (base 1100x560 units)
XQ = [420, 580, 740, 900]                 # transistor (base bar) x for Q1..Q4
XP = [245, 200, 155, 110]                 # probe x for P1..P4 (P1 = 25 % is the longest, rightmost)
YRUN = [105, 90, 75, 60]                  # horizontal wire height for P1..P4 (no crossings)
X_COM = 60
TT, TB = 130, 480                         # tank top / bottom (y)
def ytip(cm): return TB - cm / TANK_CM * (TB - TT)
SPOT = {"com": (X_COM, 330, 55), "tank": (150, 330, 130), "p1": (XP[0], ytip(PROBE_CM[0]) - 10, 45),
        "rb": (XQ[0] - 50, 300, 55), "q1": (XQ[0] + 5, 380, 58), "led": (XQ[0] + 25, 280, 55),
        "q4": (XQ[3] + 5, 380, 58), "buzzer": (985, 270, 55), "battery": (1060, 320, 50)}
LEDRGB = [(255, 80, 80), (255, 214, 0), (80, 220, 140), (90, 160, 255)]


# ---------------- drawing helpers
def resistor_v(d, x, y0, y1, color, lw, s):
    a, b = y0 + (y1 - y0) * 0.25, y0 + (y1 - y0) * 0.75
    d.line([(x, y0), (x, a)], fill=color, width=lw); d.line([(x, b), (x, y1)], fill=color, width=lw)
    n = 6; h = (b - a) / n; pts = [(x, a)]
    for k in range(n): pts.append((x + (s(10) if k % 2 == 0 else -s(10)), a + h * (k + 0.5)))
    pts.append((x, b)); d.line(pts, fill=color, width=lw)


def diode(d, a, b, color, lw, s, fillc=None):
    ax, ay = a; bx, by = b
    L = math.hypot(bx - ax, by - ay); ux, uy = (bx - ax) / L, (by - ay) / L; px, py = -uy, ux
    mx, my = (ax + bx) / 2, (ay + by) / 2; t = s(13)
    tip = (mx + ux * t, my + uy * t); base = (mx - ux * t, my - uy * t)
    d.line([a, base], fill=color, width=lw); d.line([tip, b], fill=color, width=lw)
    d.polygon([tip, (base[0] + px * t, base[1] + py * t), (base[0] - px * t, base[1] - py * t)], fill=fillc or color)
    d.line([(tip[0] + px * t, tip[1] + py * t), (tip[0] - px * t, tip[1] - py * t)], fill=color, width=lw)


def arrow(d, a, b, color, lw, s):
    d.line([a, b], fill=color, width=lw)
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); L = s(10)
    d.polygon([b, (b[0] - L * math.cos(ang - 0.5), b[1] - L * math.sin(ang - 0.5)),
               (b[0] - L * math.cos(ang + 0.5), b[1] - L * math.sin(ang + 0.5))], fill=color)


def dot(d, x, y, color, s): r = s(6); d.ellipse([x - r, y - r, x + r, y + r], fill=color)


def vcc(d, x, y, color, s, lf):
    d.line([(x - s(14), y), (x + s(14), y)], fill=color, width=max(3, int(s(4))))
    d.text((x, y - s(6)), "+9 V", font=lf, fill=color, anchor="mb")


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255), label=True,
            level=33, hl=None, hlc=(255, 80, 80), water=(28, 92, 170)):
    W, H = int(1100 * scale), int(560 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    s = lambda v: v * scale; lw = max(3, int(s(4)))
    red = (255, 90, 90)
    lf = font(int(s(17)), "Bold"); sf = font(int(s(15)), "Medium"); tf = font(int(s(13)), "Medium")
    YG = s(500)
    on = covered(level)
    # --- tank + water
    wy = s(ytip(level))
    if level > 0:
        d.rectangle([s(35), wy, s(285), s(TB)], fill=water)
        for k in range(6):
            x0 = s(35 + k * 42); d.arc([x0, wy - s(6), x0 + s(42), wy + s(6)], 0, 180, fill=(140, 200, 255), width=max(2, lw - 2))
    d.line([(s(35), s(TT)), (s(35), s(TB)), (s(285), s(TB)), (s(285), s(TT))], fill=fg, width=lw)
    d.text((s(160), s(TB) + s(8)), "TANK (40 cm)", font=sf, fill=fg, anchor="mt")
    if label:
        d.text((s(282), wy - s(10)), f"water {level} cm", font=tf, fill=(140, 200, 255), anchor="rb")
    # --- COM probe (bottom) to +9 V
    d.line([(s(X_COM), s(ytip(1))), (s(X_COM), s(45))], fill=red, width=lw); vcc(d, s(X_COM), s(45), red, s, lf)
    d.text((s(X_COM) + s(6), s(TB) - s(14)), "COM", font=tf, fill=red, anchor="lm")
    # --- probes P1..P4 -> horizontal runs -> base resistors -> BC547 (no wire crossings)
    for k in range(4):
        xp, yr, X = s(XP[k]), s(YRUN[k]), s(XQ[k])
        c = accent if on[k] else fg
        d.line([(xp, s(ytip(PROBE_CM[k]))), (xp, yr)], fill=c, width=lw)
        d.text((xp + s(5), s(ytip(PROBE_CM[k])) + s(2)), f"P{k + 1}", font=tf, fill=c, anchor="lt")
        xd = X - s(50)
        d.line([(xp, yr), (xd, yr)], fill=c, width=lw)
        d.line([(xd, yr), (xd, s(255))], fill=c, width=lw)
        resistor_v(d, xd, s(255), s(355), fg, lw, s)
        d.text((xd - s(14), s(305)), f"R{k + 1}\n1k", font=tf, fill=fg, anchor="rm", align="right")
        d.line([(xd, s(355)), (xd, s(380)), (X - s(15), s(380))], fill=fg, width=lw)
        # transistor
        bx = X - s(15); xc = X + s(25)
        d.line([(bx, s(352)), (bx, s(408))], fill=fg, width=lw + 1)
        d.line([(bx, s(368)), (xc, s(340))], fill=fg, width=lw); d.line([(xc, s(340)), (xc, s(325))], fill=fg, width=lw)
        arrow(d, (bx, s(392)), (xc, s(420)), fg, lw, s); d.line([(xc, s(420)), (xc, YG)], fill=fg, width=lw); dot(d, xc, YG, fg, s)
        d.ellipse([bx - s(18), s(325), xc + s(10), s(435)], outline=fg, width=max(2, lw - 2))
        d.text((xc + s(8), s(446)), f"Q{k + 1}", font=tf, fill=fg, anchor="lm")
        d.text((xc + s(8), s(468)), LEVEL_NAME[k], font=sf, fill=LEDRGB[k], anchor="lm")
        # LED branch
        vcc(d, xc, s(190), red, s, tf)
        resistor_v(d, xc, s(190), s(250), fg, lw, s)
        d.text((xc + s(14), s(220)), "470", font=tf, fill=fg, anchor="lm")
        lc = LEDRGB[k]
        diode(d, (xc, s(250)), (xc, s(325)), lc, lw, s, fillc=lc if on[k] else (60, 66, 80))
        for j in (0, 1):
            arrow(d, (xc + s(16), s(278) + j * s(14)), (xc + s(36), s(266) + j * s(14)), lc, max(2, lw - 2), s)
        if on[k]:
            d.ellipse([xc - s(26), s(262), xc + s(26), s(314)], outline=lc, width=max(2, lw - 2))
    # --- buzzer across the Q4 LED branch
    XBZ, xc4 = s(990), s(XQ[3] + 25)
    vcc(d, XBZ, s(190), red, s, tf)
    d.line([(XBZ, s(190)), (XBZ, s(240))], fill=fg, width=lw)
    bc = accent if on[3] else fg
    d.rectangle([XBZ - s(20), s(240), XBZ + s(20), s(290)], outline=bc, width=lw)
    d.pieslice([XBZ - s(14), s(250), XBZ + s(14), s(280)], 90, 270, fill=bc)
    d.text((XBZ + s(26), s(256)), "Buzzer", font=tf, fill=bc, anchor="lm")
    if on[3]:
        for j in range(2):
            d.arc([XBZ + s(20 + j * 9), s(250 - j * 6), XBZ + s(42 + j * 12), s(282 + j * 6)], -60, 60, fill=bc, width=max(2, lw - 2))
    d.line([(XBZ, s(290)), (XBZ, s(332)), (xc4, s(332))], fill=fg, width=lw); dot(d, xc4, s(332), fg, s)
    # --- 9 V battery + ground rail
    XBT = s(1065)
    vcc(d, XBT, s(190), red, s, tf)
    d.line([(XBT, s(190)), (XBT, s(305))], fill=red, width=lw)
    d.line([(XBT - s(24), s(305)), (XBT + s(24), s(305))], fill=red, width=lw)
    d.line([(XBT - s(13), s(320)), (XBT + s(13), s(320))], fill=fg, width=lw + 2)
    d.line([(XBT - s(24), s(335)), (XBT + s(24), s(335))], fill=red, width=lw)
    d.line([(XBT - s(13), s(350)), (XBT + s(13), s(350))], fill=fg, width=lw + 2)
    d.text((XBT - s(30), s(328)), "9 V", font=sf, fill=fg, anchor="rm")
    d.line([(XBT, s(350)), (XBT, YG)], fill=fg, width=lw)
    d.line([(s(XQ[0] + 25), YG), (XBT, YG)], fill=fg, width=lw); dot(d, XBT, YG, fg, s)
    d.text((s(XQ[0] + 25), YG + s(10)), "GND (battery −)", font=sf, fill=fg, anchor="lt")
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
    lv = np.linspace(0, TANK_CM, 401); n = [sum(covered(x)) for x in lv]
    a1.step(lv, n, where="post", color=c2, lw=2.6, label="LEDs ON")
    a1.plot([q["level"] for q in OBS], [q["n"] for q in OBS], "o", color=c1, ms=7, label="sample readings")
    for h, nm in zip(PROBE_CM, LEVEL_NAME):
        a1.axvline(h, color=fg, lw=0.8, ls=":", alpha=0.6); a1.text(h, 4.35, f"{nm}\n{h} cm", color=fg, fontsize=fs - 2, ha="center")
    a1.set_xlim(0, TANK_CM); a1.set_ylim(-0.3, 4.9); a1.set_yticks(range(5))
    a1.set_xlabel("Water level (cm)", color=fg, fontsize=fs + 1); a1.set_ylabel("Number of LEDs ON", color=fg, fontsize=fs + 1)
    a1.set_title("Each probe covered = one more LED", color=fg, fontsize=fs + 1.5, pad=24); _style(a1, fg, bg)
    a1.legend(loc="upper left", frameon=False, fontsize=fs - 1.5, labelcolor=fg)
    rw = np.logspace(3, np.log10(3e5), 300)
    a2.loglog(rw / 1e3, (VCC - VBE) / (rw + RB) * 1e3, color=c1, lw=2.6, label="base current I_B")
    need_led, need_buz = IC[0] / BETA_MIN * 1e3, IC[3] / BETA_MIN * 1e3
    a2.axhline(need_led, color=c4, lw=1.3, ls="--"); a2.axhline(need_buz, color=c3, lw=1.3, ls="--")
    a2.text(1.15, need_led * 0.80, f"LED stage needs {need_led:.3f} mA", color=c4, fontsize=fs - 1.5)
    a2.text(1.15, need_buz * 1.10, f"LED + buzzer stage needs {need_buz:.3f} mA", color=c3, fontsize=fs - 1.5)
    a2.axvline(RW_MAX[0] / 1e3, color=c4, lw=1, ls=":"); a2.axvline(RW_MAX[3] / 1e3, color=c3, lw=1, ls=":")
    a2.text(RW_MAX[0] / 1e3 * 1.06, 3, f"{RW_MAX[0] / 1e3:.0f} kΩ", color=c4, fontsize=fs - 1)
    a2.text(RW_MAX[3] / 1e3 * 0.94, 3, f"{RW_MAX[3] / 1e3:.1f} kΩ", color=c3, fontsize=fs - 1, ha="right")
    a2.plot([R_W / 1e3], [IB * 1e3], "o", color=c2, ms=8, label=f"sample tap water {R_W / 1e3:.0f} kΩ → {IB * 1e3:.2f} mA")
    a2.set_xlabel("Water resistance between probe and COM (kΩ, log)", color=fg, fontsize=fs + 1); a2.set_ylabel("Base current (mA, log)", color=fg, fontsize=fs + 1)
    a2.set_title("Water must conduct enough (works left of each line)", color=fg, fontsize=fs + 1.5, pad=10); _style(a2, fg, bg)
    a2.legend(loc="lower left", frameon=False, fontsize=fs - 1.5, labelcolor=fg)
    from matplotlib.ticker import FuncFormatter
    for ax in (a2.xaxis, a2.yaxis): ax.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print(f"IB {IB*1e3:.3f} mA  ILED {[round(i*1e3,2) for i in I_LED]}  IC {[round(i*1e3,2) for i in IC]}")
    print(f"betaF {[round(b,1) for b in BETA_F]}  RWmax {[round(r/1e3,1) for r in RW_MAX]} kΩ  Ifull {I_FULL*1e3:.1f} mA  batt {BATT_H:.1f} h  Ishort {IB_SHORT*1e3:.1f} mA")
    for q in OBS: print(q)
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c.png", bg=(15, 23, 36, 255)); circuit(f"{o}/c2.png", bg=(15, 23, 36, 255), level=39, label=False, hl="buzzer")
    graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
