from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- NE555 astable on 9 V: RA from +9 V to pin 7, RB from pin 7 to pins 2+6, C from pins 2+6 to GND.
#  Output pin 3 drives LED1 (red, to GND, ON when output HIGH) and LED2 (green, from +9 V, ON when output LOW) -> alternate flasher.
VCC = 9.0
RA, RB, C = 4.7e3, 68e3, 10e-6           # nominal parts (RA, RB 5 % carbon film; C 10 µF / 25 V electrolytic, ±20 %)
RA_M, RB_M, C_M = 4.66e3, 67.6e3, 10.6e-6  # sample DMM readings of the actual parts
C_TOL = 0.20
# same sample NE555 chip as Components 09: internal divider 5.03 k / 4.96 k / 5.01 k
R_INT = (5030.0, 4960.0, 5010.0)
UT = VCC * (R_INT[1] + R_INT[2]) / sum(R_INT)   # 5.98 V  (ideal 2/3 VCC = 6 V)
LT = VCC * R_INT[2] / sum(R_INT)                # 3.01 V  (ideal 1/3 VCC = 3 V)
LN2 = np.log(2)
VOH, VOL = 7.5, 0.1                      # NE555 output with ~12 mA source / ~15 mA sink (bipolar output stage drops ~1.5 V)
VF1, VF2, R_LED = 2.0, 2.1, 470.0        # red LED1, green LED2, series resistors
I_OUT_MAX = 0.200                        # NE555 output source/sink limit
F_TARGET = 1.0                           # design goal: ~1 blink per second


# ---- ideal formulas (thresholds exactly 1/3 and 2/3)
def times_ideal(ra, rb, c):
    th = LN2 * (ra + rb) * c
    tl = LN2 * rb * c
    return th, tl

# ---- "real" model used for sample readings (actual thresholds + actual part values)
def times_real(ra, rb, c, ut=UT, lt=LT):
    th = (ra + rb) * c * np.log((VCC - lt) / (VCC - ut))
    tl = rb * c * np.log(ut / lt)
    return th, tl

TH, TL = times_ideal(RA, RB, C)
T = TH + TL
FREQ = 1 / T
DUTY = TH / T
F_SHORTCUT = 1.44 / ((RA + 2 * RB) * C)
# design: pick C = 10 µF, RA = 4.7 k, solve RB for 1 Hz
RB_DESIGN = (1.44 / (F_TARGET * C) - RA) / 2
E12 = [10e3, 12e3, 15e3, 18e3, 22e3, 27e3, 33e3, 39e3, 47e3, 56e3, 68e3, 82e3, 100e3]
RB_STD = min(E12, key=lambda r: abs(r - RB_DESIGN))
T_FIRST = (RA + RB) * C * np.log(VCC / (VCC - 2 * VCC / 3))   # first HIGH: cap starts from 0 V -> 1.1 (RA+RB) C

# sample readings of the main circuit (CRO + stopwatch)
TH_M, TL_M = times_real(RA_M, RB_M, C_M)
T_M = TH_M + TL_M
F_M = 1 / T_M
DUTY_M = TH_M / T_M
T_FIRST_M = (RA_M + RB_M) * C_M * np.log(VCC / (VCC - UT))
BLINKS_60 = int(round(60 * F_M))
ERR = (F_M - FREQ) / FREQ * 100
I_LED1 = (VOH - VF1) / R_LED
I_LED2 = (VCC - VF2 - VOL) / R_LED
V_LED2_WHEN_HIGH = VCC - VOH             # only 1.5 V across LED2 + R while output is HIGH -> green LED stays OFF
I_DIS = VCC / RA                         # pin 7 current while discharging (RA straight to pin 7)
I_DIS_RA0 = VCC / 100                    # galti: RA = 100 Ω -> 90 mA into pin 7
VC_MIN, VC_MAX = LT, UT

# ---- Table 2: change RB (RA = 4.7 k, C = 10 µF), measure f on the CRO
RB_LIST = [22e3, 33e3, 47e3, 68e3, 100e3]
RB_MEAS = {22e3: 21.8e3, 33e3: 32.7e3, 47e3: 46.5e3, 68e3: 67.6e3, 100e3: 99.1e3}   # sample DMM readings
SWEEP = []
for rb in RB_LIST:
    th, tl = times_ideal(RA, rb, C)
    thm, tlm = times_real(RA_M, RB_MEAS[rb], C_M)
    SWEEP.append(dict(rb=rb, th=th, tl=tl, f=1 / (th + tl), d=th / (th + tl) * 100,
                      thm=round(thm, 3), tlm=round(tlm, 3), fm=round(1 / (thm + tlm), 2), dm=round(thm / (thm + tlm) * 100, 1)))
MAIN = [r for r in SWEEP if r["rb"] == RB][0]

# 50 % trick (viva): diode across RB -> charge only through RA, discharge through RB; RA = RB gives ~50 %
TH_D, TL_D = LN2 * RB * C, LN2 * RB * C


def _selfcheck():
    assert abs(UT - 5.982) < 0.002 and abs(LT - 3.006) < 0.002
    assert abs(TH - 0.5038) < 0.001 and abs(TL - 0.4712) < 0.001
    assert abs(FREQ - 1.026) < 0.002 and abs(F_SHORTCUT - FREQ) / FREQ < 0.002    # 1.44 shortcut == 1/(0.693 ...)
    assert 0.51 < DUTY < 0.52 and TH > TL                                         # basic astable: duty always > 50 %
    assert RB_STD == 68e3 and 68e3 < RB_DESIGN < 72e3
    assert abs(C_M - C) <= C_TOL * C and abs(RA_M - RA) <= 0.05 * RA and abs(RB_M - RB) <= 0.05 * RB
    assert 0.9 < F_M < FREQ and abs(ERR) < 8                                     # bigger C -> slower
    assert 55 <= BLINKS_60 <= 60
    assert T_FIRST_M > TH_M * 1.4                                                # first blink visibly longer
    assert I_LED1 < 0.02 and I_LED2 < 0.02 and max(I_LED1, I_LED2) < I_OUT_MAX
    assert V_LED2_WHEN_HIGH < VF2                                               # alternate flasher really alternates
    assert I_DIS < 0.002 and I_DIS_RA0 > 0.05
    assert all(SWEEP[k]["fm"] > SWEEP[k + 1]["fm"] for k in range(len(SWEEP) - 1))
    assert all(r["dm"] > 50 for r in SWEEP)
    for rb, m in RB_MEAS.items(): assert abs(m - rb) <= 0.05 * rb
_selfcheck()


def waveform(t, ra=RA_M, rb=RB_M, c=C_M):
    """capacitor voltage and output for an astable starting with C at 0 V"""
    vc = np.zeros_like(t); vo = np.zeros_like(t)
    v, state, t0 = 0.0, 1, 0.0
    dt = t[1] - t[0]
    for i, _ in enumerate(t):
        if state:  # charging toward VCC through RA + RB
            v = VCC - (VCC - v) * np.exp(-dt / ((ra + rb) * c))
            if v >= UT: state = 0
        else:      # discharging through RB into pin 7
            v = v * np.exp(-dt / (rb * c))
            if v <= LT: state = 1
        vc[i] = v; vo[i] = VOH if state else VOL
    return vc, vo


# ---------------- drawings
def resistor_v(d, s, x, y0, y1, color, lw):
    n = 6; h = (y1 - y0) / n
    pts = [(x, y0)] + [(x + (s(16) if k % 2 else -s(16)), y0 + h * (k + 0.5)) for k in range(n)] + [(x, y1)]
    d.line(pts, fill=color, width=lw, joint="curve")


def led_v(d, s, x, y0, y1, color, lw, glow):
    """LED pointing DOWN (anode top, cathode bottom)"""
    m = (y0 + y1) // 2
    d.line([(x, y0), (x, m - s(14))], fill=color, width=lw); d.line([(x, m + s(14)), (x, y1)], fill=color, width=lw)
    d.polygon([(x - s(18), m - s(14)), (x + s(18), m - s(14)), (x, m + s(14))], fill=glow)
    d.line([(x - s(18), m + s(14)), (x + s(18), m + s(14))], fill=color, width=lw)
    for k in (0, 1):
        ax, ay = x + s(24), m - s(6) + k * s(16)
        d.line([(ax, ay), (ax + s(22), ay - s(14))], fill=glow, width=max(2, lw - 2))
        d.polygon([(ax + s(22), ay - s(14)), (ax + s(12), ay - s(13)), (ax + s(19), ay - s(5))], fill=glow)


def ecap_v(d, s, x, y0, y1, color, lw, accent):
    m = (y0 + y1) // 2
    d.line([(x, y0), (x, m - s(8))], fill=color, width=lw); d.line([(x, m + s(8)), (x, y1)], fill=color, width=lw)
    d.line([(x - s(28), m - s(8)), (x + s(28), m - s(8))], fill=color, width=lw)
    d.arc([x - s(34), m + s(6), x + s(34), m + s(40)], 200, 340, fill=color, width=lw)
    d.text((x - s(30), m - s(26)), "+", font=font(s(22), "Bold"), fill=accent, anchor="mm")


def cap_v(d, s, x, y0, y1, color, lw):
    m = (y0 + y1) // 2
    d.line([(x, y0), (x, m - s(7))], fill=color, width=lw); d.line([(x, m + s(7)), (x, y1)], fill=color, width=lw)
    for yy in (m - s(7), m + s(7)): d.line([(x - s(22), yy), (x + s(22), yy)], fill=color, width=lw)


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255), label=True):
    W0, H0 = 1100, 600
    W = int(W0 * scale); H = int(H0 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(5))
    red, green = (255, 90, 90), (80, 220, 140)
    def line(a, b, c=fg, w=lw): d.line([a, b], fill=c, width=w)
    def dot(x, y): d.ellipse([x - s(8), y - s(8), x + s(8), y + s(8)], fill=fg)
    TOP, GND = s(95), s(545)
    # supply
    BX = s(90)
    line((BX, TOP), (BX, s(290)))
    for k, (w, off) in enumerate([(s(36), -s(26)), (s(18), -s(9)), (s(36), s(9)), (s(18), s(26))]):
        d.line([(BX - w, s(316) + off), (BX + w, s(316) + off)], fill=accent if k % 2 == 0 else fg, width=max(3, lw - (0 if k % 2 == 0 else 1)))
    d.text((BX + s(28), s(278)), "+", font=font(s(24), "Bold"), fill=accent, anchor="mm")
    d.multiline_text((BX + s(46), s(316)), "9 V", font=font(s(22), "Bold"), fill=fg, anchor="lm")
    line((BX, s(342)), (BX, GND))
    line((BX, TOP), (s(920), TOP)); line((BX, GND), (s(800), GND))
    d.text((s(200), TOP - s(12)), "+9 V", font=font(s(22), "Bold"), fill=accent, anchor="mb")
    # 555 box
    X0, X1, Y0, Y1 = s(470), s(690), s(195), s(450)
    d.rounded_rectangle([X0, Y0, X1, Y1], s(10), outline=accent, width=lw)
    d.text(((X0 + X1) // 2, s(322)), "NE555", font=font(s(30), "Bold"), fill=accent, anchor="mm")
    pf = font(s(17), "Bold")
    # RC network
    NX = s(320)
    line((NX, TOP), (NX, s(115))); resistor_v(d, s, NX, s(115), s(215), fg, lw); line((NX, s(215)), (NX, s(250)))
    d.multiline_text((NX - s(30), s(165)), "RA\n4.7 kΩ", font=font(s(18), "Bold"), fill=fg, anchor="rm", align="right")
    dot(NX, TOP)
    dot(NX, s(250)); line((NX, s(250)), (X0, s(250)))
    d.text((X0 + s(12), s(250)), "7", font=pf, fill=meter, anchor="lm"); d.text((X0 - s(10), s(242)), "DIS", font=font(s(14), "Bold"), fill=meter, anchor="rb")
    line((NX, s(250)), (NX, s(270))); resistor_v(d, s, NX, s(270), s(370), fg, lw); line((NX, s(370)), (NX, s(405)))
    d.multiline_text((NX - s(30), s(320)), "RB\n68 kΩ", font=font(s(18), "Bold"), fill=fg, anchor="rm", align="right")
    dot(NX, s(405)); line((NX, s(405)), (X0, s(405)))
    d.text((X0 + s(12), s(405)), "2", font=pf, fill=meter, anchor="lm"); d.text((X0 - s(10), s(397)), "TRIG", font=font(s(14), "Bold"), fill=meter, anchor="rb")
    JX = s(420); dot(JX, s(405)); line((JX, s(405)), (JX, s(330))); line((JX, s(330)), (X0, s(330)))
    d.text((X0 + s(12), s(330)), "6", font=pf, fill=meter, anchor="lm"); d.text((X0 - s(10), s(322)), "THR", font=font(s(14), "Bold"), fill=meter, anchor="rb")
    line((NX, s(405)), (NX, s(440))); ecap_v(d, s, NX, s(440), s(500), fg, lw, accent); line((NX, s(500)), (NX, GND))
    d.multiline_text((NX - s(44), s(468)), "C\n10 µF", font=font(s(18), "Bold"), fill=fg, anchor="rm", align="right")
    dot(NX, GND)
    # pins 8, 4 to +9 V ; 1 to GND ; 5 -> 10 nF -> GND
    for px, n in ((s(530), "8"), (s(630), "4")):
        line((px, TOP), (px, Y0)); dot(px, TOP)
        d.text((px + s(8), Y0 + s(14)), n, font=pf, fill=meter, anchor="lt")
    d.text((s(640), s(150)), "RESET", font=font(s(14), "Bold"), fill=meter, anchor="lm")
    line((s(530), Y1), (s(530), GND)); dot(s(530), GND); d.text((s(538), Y1 - s(14)), "1", font=pf, fill=meter, anchor="lb")
    line((s(630), Y1), (s(630), s(480))); cap_v(d, s, s(630), s(480), s(520), fg, lw); line((s(630), s(520)), (s(630), GND)); dot(s(630), GND)
    d.text((s(638), Y1 - s(14)), "5", font=pf, fill=meter, anchor="lb")
    d.text((s(660), s(500)), "10 nF", font=font(s(16), "Bold"), fill=fg, anchor="lm")
    # output pin 3 -> LED1 (to GND) and LED2 (from +9 V)
    OY = s(322)
    line((X1, OY), (s(920), OY)); d.text((X1 - s(12), OY), "3", font=pf, fill=meter, anchor="rm")
    d.text((X1 + s(10), OY - s(8)), "OUT", font=font(s(14), "Bold"), fill=meter, anchor="lb")
    L1 = s(800); dot(L1, OY)
    resistor_v(d, s, L1, s(345), s(420), fg, lw); led_v(d, s, L1, s(430), s(510), fg, lw, red)
    line((L1, s(420)), (L1, s(430))); line((L1, s(510)), (L1, GND)); dot(L1, GND)
    d.multiline_text((L1 - s(26), s(382)), "470 Ω", font=font(s(16), "Bold"), fill=fg, anchor="rm")
    d.multiline_text((L1 - s(30), s(470)), "LED1\nred", font=font(s(16), "Bold"), fill=red, anchor="rm", align="right")
    L2 = s(920)
    resistor_v(d, s, L2, s(115), s(190), fg, lw); led_v(d, s, L2, s(205), s(290), fg, lw, green)
    line((L2, TOP), (L2, s(115))); line((L2, s(190)), (L2, s(205))); line((L2, s(290)), (L2, OY))
    d.multiline_text((L2 - s(26), s(152)), "470 Ω", font=font(s(16), "Bold"), fill=fg, anchor="rm")
    d.multiline_text((L2 + s(52), s(248)), "LED2\ngreen", font=font(s(16), "Bold"), fill=green, anchor="lm")
    d.multiline_text((s(985), s(400)), "OUT HIGH →\nred ON\n\nOUT LOW →\ngreen ON", font=font(s(16), "Bold"), fill=meter, anchor="lm")
    if label:
        d.text((s(20), s(14)), "555 ASTABLE: RA + RB + C  →  LEDs khud blink", font=font(s(30), "Bold"), fill=accent)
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
    t = np.linspace(0, 3.2, 6401)
    vc, vo = waveform(t)
    a1.plot(t, vo, color=sh, lw=1.6, label="Output pin 3")
    a1.plot(t, vc, color=c2, lw=2.4, label="Capacitor (pins 2+6)")
    a1.axhline(UT, color=c1, ls="--", lw=1.2); a1.axhline(LT, color=c1, ls="--", lw=1.2)
    a1.text(3.22, UT, f"2/3 VCC\n{UT:.2f} V", color=c1, fontsize=fs - 1, va="center")
    a1.text(3.22, LT, f"1/3 VCC\n{LT:.2f} V", color=c1, fontsize=fs - 1, va="center")
    k = np.argmax(vc >= UT)
    a1.annotate(f"pehla HIGH lamba\n{T_FIRST_M:.2f} s", xy=(t[k] / 2, VOH), xytext=(0.15, 9.1), color=fg, fontsize=fs - 1,
                arrowprops=dict(arrowstyle="->", color=fg, lw=1))
    a1.set_xlim(0, 3.2); a1.set_ylim(-0.3, 10.4)
    a1.set_xlabel("Time (s)", color=fg, fontsize=fs + 1); a1.set_ylabel("Voltage (V)", color=fg, fontsize=fs + 1)
    a1.set_title(f"C 3 V ↔ 6 V ke beech: tH {TH_M:.2f} s, tL {TL_M:.2f} s", color=fg, fontsize=fs + 1.5, pad=12); _style(a1, fg, bg)
    a1.legend(loc="upper right", frameon=False, fontsize=fs - 1, labelcolor=fg, ncol=2)
    rb = np.linspace(15e3, 110e3, 300)
    a2.plot(rb / 1e3, 1.44 / ((RA + 2 * rb) * C), color=c2, lw=2.4, label="Theory 1.44/((RA+2RB)C)")
    a2.plot([r["rb"] / 1e3 for r in SWEEP], [r["fm"] for r in SWEEP], "o", color=c1, ms=7, label="Sample readings (CRO)")
    for r in SWEEP:
        a2.text(r["rb"] / 1e3 + 2, r["fm"] + 0.08, f"{r['fm']:.2f} Hz", color=fg, fontsize=fs - 1.5)
    a2.set_xlim(10, 112); a2.set_ylim(0, 3.6)
    a2.set_xlabel("RB (kΩ)   [RA = 4.7 kΩ, C = 10 µF]", color=fg, fontsize=fs + 1); a2.set_ylabel("Frequency (Hz)", color=fg, fontsize=fs + 1)
    a2.set_title("RB badha → blink dheemi", color=fg, fontsize=fs + 1.5, pad=12); _style(a2, fg, bg)
    a2.legend(loc="upper right", frameon=False, fontsize=fs - 1, labelcolor=fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print("UT LT", UT, LT, "TH TL T F D", TH, TL, T, FREQ, DUTY, "short", F_SHORTCUT)
    print("design RB", RB_DESIGN, RB_STD, "first", T_FIRST, T_FIRST_M)
    print("meas", TH_M, TL_M, T_M, F_M, DUTY_M, BLINKS_60, ERR)
    print("I", I_LED1, I_LED2, V_LED2_WHEN_HIGH, I_DIS, I_DIS_RA0)
    for r in SWEEP: print(r)
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c.png", bg=(15, 23, 36, 255)); graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
