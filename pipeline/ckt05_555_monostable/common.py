from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- NE555 monostable on 9 V: R from +9 V to pins 6+7 (joined), C from pins 6/7 to GND.
#  Pin 2 (trigger) held HIGH by a 10 k pull-up; START push button pulls it to GND.
#  Output pin 3 -> 470 Ω -> LED -> GND : LED ON for one timed pulse T = 1.1 R C, then OFF by itself.
VCC = 9.0
R, C = 91e3, 100e-6                      # nominal parts (R 5 % carbon film E24; C 100 µF / 25 V electrolytic, ±20 %)
R_M, C_M = 90.4e3, 104.2e-6               # sample DMM readings of the actual parts
C_TOL = 0.20
R_PU = 10e3                               # trigger pull-up
# same sample NE555 chip as Components 09 / Ckt 04: internal divider 5.03 k / 4.96 k / 5.01 k
R_INT = (5030.0, 4960.0, 5010.0)
UT = VCC * (R_INT[1] + R_INT[2]) / sum(R_INT)   # 5.98 V  (ideal 2/3 VCC = 6 V)
LT = VCC * R_INT[2] / sum(R_INT)                # 3.01 V  (ideal 1/3 VCC = 3 V) -> trigger level
LN3 = np.log(3)                                  # 1.0986 -> the "1.1"
K_REAL = np.log(VCC / (VCC - UT))                # 1.0926 with the real threshold
VOH, VOL = 7.5, 0.1                       # NE555 output with ~12 mA source
VF, R_LED = 2.0, 470.0                    # red LED + series resistor
I_OUT_MAX = 0.200
T_TARGET = 10.0                           # design goal: LED ON for 10 s after one press

# ---- ideal / "1.1" formula and real model for sample readings
def t_ideal(r, c): return LN3 * r * c
def t_11(r, c): return 1.1 * r * c
def t_real(r, c): return K_REAL * r * c

T_EXACT = t_ideal(R, C)                   # 9.997 s
T_11 = t_11(R, C)                         # 10.01 s
# design: C = 100 µF, solve R for 10 s
R_DESIGN = T_TARGET / (1.1 * C)           # 90.9 k
E24 = [10e3, 22e3, 47e3, 68e3, 82e3, 91e3, 100e3, 150e3]
R_STD = min(E24, key=lambda r: abs(r - R_DESIGN))
T_IF_100K = t_11(100e3, C)                # 11 s if you grab the 100 k (E12) instead
T_M = t_real(R_M, C_M)                    # measured pulse (CRO)
ERR = (T_M - T_11) / T_11 * 100
I_LED = (VOH - VF) / R_LED
I_PU = VCC / R_PU                         # current while START is pressed
I_CH_START = VCC / R_M                    # charging current at the start
I_CH_END = (VCC - UT) / R_M               # charging current just before threshold
I_CH_END_1M = (VCC - UT) / 1e6            # with R = 1 MΩ -> only ~3 µA left
C_FOR_1S = 1.0 / (1.1 * 10e3)             # viva: 10 k and 1 s -> ~91 µF

# ---- Table: change R (C = 100 µF), measure T on the CRO / stopwatch
R_LIST = [10e3, 22e3, 47e3, 91e3, 150e3]
R_MEAS = {10e3: 9.92e3, 22e3: 21.8e3, 47e3: 46.6e3, 91e3: 90.4e3, 150e3: 149.1e3}   # sample DMM readings
SWEEP = []
for r in R_LIST:
    tm = round(t_real(R_MEAS[r], C_M), 2)
    SWEEP.append(dict(r=r, rm=R_MEAS[r], t=t_11(r, C), tm=tm, e=(tm - t_11(r, C)) / t_11(r, C) * 100))
MAIN = [s for s in SWEEP if s["r"] == R][0]

# ---- Table 2: change C (R = 91 k): 10 µF, 47 µF, 100 µF
C_LIST = [10e-6, 47e-6, 100e-6]
C_MEAS = {10e-6: 10.4e-6, 47e-6: 48.9e-6, 100e-6: 104.2e-6}                         # sample DMM readings
CSWEEP = [dict(c=c, cm=C_MEAS[c], t=t_11(R, c), tm=round(t_real(R_M, C_MEAS[c]), 2)) for c in C_LIST]


def _selfcheck():
    assert abs(UT - 5.982) < 0.002 and abs(LT - 3.006) < 0.002
    assert abs(LN3 - 1.0986) < 1e-4 and abs(K_REAL - 1.0926) < 5e-4
    assert abs(T_EXACT - 9.997) < 0.005 and abs(T_11 - 10.01) < 0.005
    assert abs(R_DESIGN - 90.9e3) < 100 and R_STD == 91e3
    assert abs(T_IF_100K - 11.0) < 1e-9
    assert abs(C_M - C) <= C_TOL * C and abs(R_M - R) <= 0.05 * R
    assert 10.1 < T_M < 10.5 and 0 < ERR < 5                                    # bigger C -> longer
    assert I_LED < 0.02 and I_LED < I_OUT_MAX and abs(I_PU - 0.9e-3) < 1e-9
    assert I_CH_END_1M < 3.1e-6
    assert LT < VCC / 2                                                          # button pulls pin 2 to 0 V < 3 V
    assert all(SWEEP[k]["tm"] < SWEEP[k + 1]["tm"] for k in range(len(SWEEP) - 1))
    for r, m in R_MEAS.items(): assert abs(m - r) <= 0.05 * r
    for c, m in C_MEAS.items(): assert abs(m - c) <= C_TOL * c
    assert abs(MAIN["tm"] - T_M) < 0.01
_selfcheck()


T_PRESS, T_HOLD = 1.0, 0.3                 # graph: START pressed at t = 1 s for 0.3 s


def waveform(t, r=R_M, c=C_M, t0=T_PRESS):
    """trigger (pin 2), capacitor (pins 6/7) and output (pin 3) for one press at t0"""
    trig = np.where((t >= t0) & (t < t0 + T_HOLD), 0.0, VCC)
    tp = t_real(r, c)
    on = (t >= t0) & (t < t0 + tp)
    vc = np.where(on, VCC * (1 - np.exp(-(t - t0) / (r * c))), 0.0)
    vo = np.where(on, VOH, VOL)
    return trig, vc, vo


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


def gnd_sym(d, s, x, y, color, lw):
    for k, w in enumerate((24, 15, 6)):
        d.line([(x - s(w), y + s(k * 8)), (x + s(w), y + s(k * 8))], fill=color, width=max(2, lw - 1))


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
    d.text((BX - s(44), s(316)), "9 V", font=font(s(22), "Bold"), fill=fg, anchor="rm")
    line((BX, s(342)), (BX, GND))
    line((BX, TOP), (s(820), TOP)); line((BX, GND), (s(820), GND))
    d.text((s(150), TOP - s(12)), "+9 V", font=font(s(22), "Bold"), fill=accent, anchor="mb")
    # 555 box
    X0, X1, Y0, Y1 = s(470), s(690), s(195), s(450)
    d.rounded_rectangle([X0, Y0, X1, Y1], s(10), outline=accent, width=lw)
    d.text(((X0 + X1) // 2, s(322)), "NE555", font=font(s(30), "Bold"), fill=accent, anchor="mm")
    pf = font(s(17), "Bold"); tf = font(s(14), "Bold")
    # timing R + C column
    NX = s(235)
    dot(NX, TOP); line((NX, TOP), (NX, s(120))); resistor_v(d, s, NX, s(120), s(240), fg, lw); line((NX, s(240)), (NX, s(420)))
    d.multiline_text((NX + s(28), s(180)), "R\n91 kΩ", font=font(s(18), "Bold"), fill=fg, anchor="lm")
    dot(NX, s(370)); line((NX, s(370)), (s(430), s(370)))
    ecap_v(d, s, NX, s(420), s(480), fg, lw, accent); line((NX, s(480)), (NX, GND)); dot(NX, GND)
    d.multiline_text((NX + s(44), s(462)), "C\n100 µF", font=font(s(18), "Bold"), fill=fg, anchor="lm")
    JX = s(430); dot(JX, s(370)); line((JX, s(330)), (JX, s(405)))
    line((JX, s(330)), (X0, s(330))); line((JX, s(405)), (X0, s(405)))
    d.text((X0 + s(12), s(330)), "7", font=pf, fill=meter, anchor="lm"); d.text((X0 - s(6), s(322)), "DIS", font=tf, fill=meter, anchor="rb")
    d.text((X0 + s(12), s(405)), "6", font=pf, fill=meter, anchor="lm"); d.text((X0 - s(6), s(397)), "THR", font=tf, fill=meter, anchor="rb")
    # trigger: 10 k pull-up + START button to a local ground
    PX = s(400)
    dot(PX, TOP); line((PX, TOP), (PX, s(120))); resistor_v(d, s, PX, s(120), s(205), fg, lw); line((PX, s(205)), (PX, s(250)))
    d.text((PX + s(24), s(160)), "10 kΩ", font=font(s(16), "Bold"), fill=fg, anchor="lm")
    dot(PX, s(250)); line((PX, s(250)), (X0, s(250)))
    d.text((X0 + s(12), s(250)), "2", font=pf, fill=meter, anchor="lm"); d.text((X0 - s(6), s(242)), "TRIG", font=tf, fill=meter, anchor="rb")
    line((PX, s(250)), (s(368), s(250)))
    for cx in (s(362), s(312)): d.ellipse([cx - s(6), s(250) - s(6), cx + s(6), s(250) + s(6)], outline=fg, width=max(2, lw - 2))
    d.line([(s(306), s(232)), (s(368), s(232))], fill=fg, width=lw)
    d.line([(s(337), s(232)), (s(337), s(214))], fill=fg, width=max(2, lw - 2)); d.line([(s(325), s(214)), (s(349), s(214))], fill=fg, width=max(2, lw - 2))
    d.text((s(337), s(206)), "START", font=tf, fill=green, anchor="mb")
    line((s(306), s(250)), (s(288), s(250))); line((s(288), s(250)), (s(288), s(282))); gnd_sym(d, s, s(288), s(282), fg, lw)
    # pins 8, 4 to +9 V ; 1 to GND ; 5 -> 10 nF -> GND
    for px, n in ((s(530), "8"), (s(630), "4")):
        line((px, TOP), (px, Y0)); dot(px, TOP)
        d.text((px + s(8), Y0 + s(14)), n, font=pf, fill=meter, anchor="lt")
    d.text((s(640), s(150)), "RESET", font=tf, fill=meter, anchor="lm")
    line((s(530), Y1), (s(530), GND)); dot(s(530), GND); d.text((s(538), Y1 - s(14)), "1", font=pf, fill=meter, anchor="lb")
    line((s(630), Y1), (s(630), s(480))); cap_v(d, s, s(630), s(480), s(520), fg, lw); line((s(630), s(520)), (s(630), GND)); dot(s(630), GND)
    d.text((s(638), Y1 - s(14)), "5", font=pf, fill=meter, anchor="lb")
    d.text((s(660), s(500)), "10 nF", font=font(s(16), "Bold"), fill=fg, anchor="lm")
    # output pin 3 -> 470 Ω -> LED -> GND
    OY = s(322)
    line((X1, OY), (s(820), OY)); d.text((X1 - s(12), OY), "3", font=pf, fill=meter, anchor="rm")
    d.text((X1 + s(10), OY - s(8)), "OUT", font=tf, fill=meter, anchor="lb")
    L1 = s(820)
    line((L1, OY), (L1, s(345))); resistor_v(d, s, L1, s(345), s(420), fg, lw); led_v(d, s, L1, s(430), s(510), fg, lw, red)
    line((L1, s(420)), (L1, s(430))); line((L1, s(510)), (L1, GND)); dot(L1, GND)
    d.text((L1 - s(26), s(382)), "470 Ω", font=font(s(16), "Bold"), fill=fg, anchor="rm")
    d.text((L1 - s(30), s(470)), "LED", font=font(s(16), "Bold"), fill=red, anchor="rm")
    d.multiline_text((s(900), s(330)), "START dabao →\nLED ON\nT = 1.1 R C\n≈ 10 s\nphir khud OFF", font=font(s(17), "Bold"), fill=meter, anchor="lm")
    if label:
        d.text((s(20), s(14)), "555 MONOSTABLE: ek press  →  ek fixed time pulse", font=font(s(30), "Bold"), fill=accent)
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
    t = np.linspace(0, 14, 14001)
    trig, vc, vo = waveform(t)
    a1.plot(t, trig + 0.0, color=c3, lw=1.6, ls="--", label="Trigger pin 2")
    a1.plot(t, vo, color=sh, lw=2.0, label="Output pin 3")
    a1.plot(t, vc, color=c2, lw=2.4, label="Capacitor (pins 6/7)")
    a1.axhline(UT, color=c1, ls=":", lw=1.2)
    a1.text(11.6, UT - 0.35, f"2/3 VCC\n{UT:.2f} V", color=c1, fontsize=fs - 1, ha="left", va="top")
    a1.annotate("START press", xy=(T_PRESS + 0.15, 0.2), xytext=(1.6, 1.6), color=c3, fontsize=fs - 1,
                arrowprops=dict(arrowstyle="->", color=c3, lw=1))
    a1.annotate("", xy=(T_PRESS, 8.3), xytext=(T_PRESS + T_M, 8.3), arrowprops=dict(arrowstyle="<->", color=fg, lw=1.2))
    a1.text(T_PRESS + T_M / 2, 8.55, f"T = {T_M:.2f} s", color=fg, fontsize=fs, ha="center")
    a1.set_xlim(0, 14); a1.set_ylim(-0.3, 11.2)
    a1.set_xlabel("Time (s)", color=fg, fontsize=fs + 1); a1.set_ylabel("Voltage (V)", color=fg, fontsize=fs + 1)
    a1.set_title("Ek press → C 0 se 6 V tak → output ek baar HIGH", color=fg, fontsize=fs + 1.5, pad=12); _style(a1, fg, bg)
    a1.legend(loc="upper right", frameon=False, fontsize=fs - 1.5, labelcolor=fg, ncol=3 if not vert else 2)
    r = np.linspace(0, 160e3, 300)
    a2.plot(r / 1e3, 1.1 * r * C, color=c2, lw=2.4, label="Theory T = 1.1 R C")
    a2.plot([q["r"] / 1e3 for q in SWEEP], [q["tm"] for q in SWEEP], "o", color=c1, ms=7, label="Sample readings (CRO)")
    for q in SWEEP:
        a2.text(q["r"] / 1e3 + 4, q["tm"] - 0.9, f"{q['tm']:.2f} s", color=fg, fontsize=fs - 1.5, ha="left")
    a2.set_xlim(0, 165); a2.set_ylim(0, 19)
    a2.set_xlabel("R (kΩ)   [C = 100 µF]", color=fg, fontsize=fs + 1); a2.set_ylabel("Pulse time T (s)", color=fg, fontsize=fs + 1)
    a2.set_title("R double → time double (seedhi line)", color=fg, fontsize=fs + 1.5, pad=12); _style(a2, fg, bg)
    a2.legend(loc="upper left", frameon=False, fontsize=fs - 1, labelcolor=fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print("UT LT", UT, LT, "ln3", LN3, "K", K_REAL, "T exact/1.1", T_EXACT, T_11)
    print("design R", R_DESIGN, R_STD, "100k->", T_IF_100K, "meas", T_M, ERR)
    print("I", I_LED, I_PU, I_CH_START, I_CH_END, I_CH_END_1M, "C for 1s", C_FOR_1S)
    for q in SWEEP: print(q)
    for q in CSWEEP: print(q)
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c.png", bg=(15, 23, 36, 255)); graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
