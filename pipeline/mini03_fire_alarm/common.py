from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import math

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- Fire (heat) alarm: NTC 10k divider vs a 4.5 V reference -> LM358 comparator -> BC547 -> buzzer + red LED
VCC = 9.0
R25, BETA_NTC, T25 = 10e3, 3950.0, 298.15     # common 10 kΩ NTC (e.g. MF52 type), B(25/50) = 3950 K
R1 = 2.7e3                 # fixed resistor under the NTC (sets the trip point)
RREF = 10e3                # two equal 10 kΩ -> V- = 4.5 V
VOH = VCC - 1.5            # LM358 output HIGH (about Vcc - 1.5 V)
VOL = 0.02                 # LM358 output LOW (light load)
RB = 4.7e3                 # base resistor
VBE, VCE_SAT = 0.7, 0.2
R_LED, VF_LED = 470.0, 2.0  # red LED
I_BUZ = 20e-3              # 9 V active buzzer (typical)
BETA_MIN = 110             # BC547 A grade minimum hFE
I_Q = 0.7e-3               # LM358 supply current (typical)
BATT_MAH = 500


def r_ntc(t_c):
    return R25 * np.exp(BETA_NTC * (1.0 / (np.asarray(t_c) + 273.15) - 1.0 / T25))


def v_plus(t_c):
    rn = r_ntc(t_c); return VCC * R1 / (R1 + rn)


V_REF = VCC * RREF / (RREF + RREF)
T_TRIP = 1.0 / (math.log(R1 / R25) / BETA_NTC + 1.0 / T25) - 273.15          # where R_ntc = R1  (V+ = V-)
R_TRIP = float(r_ntc(T_TRIP))
# slope of V+ at the trip point (numerical derivative, V per °C)
SLOPE = float((v_plus(T_TRIP + 0.01) - v_plus(T_TRIP - 0.01)) / 0.02)
DR_DT = float((r_ntc(T_TRIP + 0.01) - r_ntc(T_TRIP - 0.01)) / 0.02)           # Ω per °C (negative)
ALPHA = DR_DT / R_TRIP * 100                                                   # % per °C

IB = (VOH - VBE) / RB
I_LED = (VCC - VCE_SAT - VF_LED) / R_LED
IC = I_LED + I_BUZ
BETA_F = IC / IB
IB_NEED = IC / BETA_MIN
I_REF = VCC / (2 * RREF)


def i_div(t_c): return VCC / (R1 + float(r_ntc(t_c)))


def state(t_c):
    on = t_c > T_TRIP
    vp = float(v_plus(t_c))
    i = i_div(t_c) + I_REF + I_Q + ((IB + IC) if on else 0.0)
    return dict(t=t_c, r=float(r_ntc(t_c)), vp=vp, vm=V_REF, on=on, vout=VOH if on else VOL, i=i)


TEMPS = [30, 40, 50, 55, 57, 58, 60, 70, 80]
OBS = [state(t) for t in TEMPS]
I_IDLE = state(25)["i"]; I_ALARM = state(60)["i"]
BATT_IDLE_H = BATT_MAH / (I_IDLE * 1e3); BATT_IDLE_D = BATT_IDLE_H / 24
BATT_ALARM_H = BATT_MAH / (I_ALARM * 1e3)
P_NTC_TRIP = (VCC / (R1 + R_TRIP)) ** 2 * R_TRIP
V_PLUS_100 = float(v_plus(100))


def _selfcheck():
    assert abs(float(r_ntc(25)) - 10e3) < 1
    assert 57.5 < T_TRIP < 57.9 and abs(R_TRIP - R1) < 1
    assert abs(V_REF - 4.5) < 1e-9
    assert 0.07 < SLOPE < 0.09                      # about 80 mV per °C at the trip point
    assert -4.6 < ALPHA < -3.0                       # NTC: about -3.6 %/°C near 58 °C
    assert abs(IB - 1.447e-3) < 0.005e-3 and abs(I_LED - 14.47e-3) < 0.02e-3
    assert BETA_F < BETA_MIN and IB > IB_NEED         # BC547 saturates
    assert V_PLUS_100 < VCC - 1.5                     # inputs stay inside LM358 common-mode range up to 100 °C
    assert [q["on"] for q in OBS] == [False] * 5 + [True] * 4
    for q in OBS: assert abs(q["t"] - T_TRIP) >= 0.3  # no sample sits on the trip point
_selfcheck()

# drawing geometry (base 1100x560 units)
XN, XR = 150, 300                 # NTC column, reference column
YA, YB = 240, 385                 # node A (V+), node B (V-)
OPL, OPR, OPC = 420, 580, 280     # op-amp left x, tip x, centre y
XQ = 735                          # BC547 base bar x
SPOT = {"ntc": (XN, 145, 62), "r1": (XN, 330, 58), "ref": (XR, 385, 60), "plus": (395, 240, 42), "minus": (395, 320, 42),
        "opamp": (500, 280, 95), "rb": (655, 280, 52), "q": (770, 280, 62), "buzzer": (775, 118, 58), "led": (905, 125, 58),
        "battery": (1030, 300, 60)}


# ---------------- drawing helpers
def resistor_v(d, x, y0, y1, color, lw, s):
    a, b = y0 + (y1 - y0) * 0.25, y0 + (y1 - y0) * 0.75
    d.line([(x, y0), (x, a)], fill=color, width=lw); d.line([(x, b), (x, y1)], fill=color, width=lw)
    n = 6; h = (b - a) / n; pts = [(x, a)]
    for k in range(n): pts.append((x + (s(10) if k % 2 == 0 else -s(10)), a + h * (k + 0.5)))
    pts.append((x, b)); d.line(pts, fill=color, width=lw)


def resistor_h(d, x0, x1, y, color, lw, s):
    a, b = x0 + (x1 - x0) * 0.25, x0 + (x1 - x0) * 0.75
    d.line([(x0, y), (a, y)], fill=color, width=lw); d.line([(b, y), (x1, y)], fill=color, width=lw)
    n = 6; w = (b - a) / n; pts = [(a, y)]
    for k in range(n): pts.append((a + w * (k + 0.5), y + (s(10) if k % 2 == 0 else -s(10))))
    pts.append((b, y)); d.line(pts, fill=color, width=lw)


def thermistor(d, x, y0, y1, color, lw, s, tf):
    a, b = y0 + (y1 - y0) * 0.22, y0 + (y1 - y0) * 0.78
    d.line([(x, y0), (x, a)], fill=color, width=lw); d.line([(x, b), (x, y1)], fill=color, width=lw)
    d.rectangle([x - s(14), a, x + s(14), b], outline=color, width=lw)
    d.line([(x - s(26), b + s(8)), (x + s(22), a - s(4))], fill=color, width=max(2, lw - 1))
    d.line([(x - s(26), b + s(8)), (x - s(40), b + s(8))], fill=color, width=max(2, lw - 1))
    d.text((x - s(30), (a + b) / 2), "−t°", font=tf, fill=color, anchor="rm")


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


def gnd(d, x, y, color, s, lw):
    for k, w in enumerate((18, 11, 5)):
        d.line([(x - s(w), y + s(k * 7)), (x + s(w), y + s(k * 7))], fill=color, width=max(2, lw - 1))


def flame(d, x, y, s):
    for sc, c in ((1.0, (255, 120, 30)), (0.55, (255, 214, 0))):
        pts = [(x, y - s(46 * sc)), (x + s(18 * sc), y - s(12 * sc)), (x + s(14 * sc), y + s(8 * sc)),
               (x, y + s(16 * sc)), (x - s(14 * sc), y + s(8 * sc)), (x - s(18 * sc), y - s(12 * sc))]
        d.polygon(pts, fill=c)


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255), label=True,
            temp=60, hl=None, hlc=(255, 80, 80)):
    W, H = int(1100 * scale), int(560 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    s = lambda v: v * scale; lw = max(3, int(s(4)))
    red = (255, 90, 90)
    lf = font(int(s(17)), "Bold"); sf = font(int(s(15)), "Medium"); tf = font(int(s(14)), "Medium")
    st = state(temp); on = st["on"]
    hot = temp >= 50
    # --- NTC column: +9 V -> NTC -> A -> R1 -> GND
    vcc(d, s(XN), s(62), red, s, tf)
    thermistor(d, s(XN), s(62), s(YA), accent if hot else fg, lw, s, tf)
    d.text((s(XN) + s(22), s(120)), "NTC", font=sf, fill=fg, anchor="lm"); d.text((s(XN) + s(22), s(142)), "10k @25°C", font=tf, fill=fg, anchor="lm")
    if hot: flame(d, s(XN - 90), s(175), s)
    dot(d, s(XN), s(YA), fg, s)
    resistor_v(d, s(XN), s(YA), s(430), fg, lw, s)
    d.text((s(XN) + s(16), s(335)), "R1\n2.7k", font=tf, fill=fg, anchor="lm")
    gnd(d, s(XN), s(430), fg, s, lw)
    d.text((s(XN) - s(10), s(YA) - s(10)), "A", font=lf, fill=meter, anchor="rb")
    # --- reference column: +9 V -> 10k -> B -> 10k -> GND
    vcc(d, s(XR), s(282), red, s, tf)
    resistor_v(d, s(XR), s(282), s(YB), fg, lw, s); d.text((s(XR) - s(16), s(335)), "10k", font=tf, fill=fg, anchor="rm")
    dot(d, s(XR), s(YB), fg, s)
    resistor_v(d, s(XR), s(YB), s(490), fg, lw, s); d.text((s(XR) - s(16), s(440)), "10k", font=tf, fill=fg, anchor="rm")
    gnd(d, s(XR), s(490), fg, s, lw)
    d.text((s(XR) - s(10), s(YB) - s(8)), "B", font=lf, fill=meter, anchor="rb")
    # --- wires to the op-amp
    d.line([(s(XN), s(YA)), (s(OPL), s(YA))], fill=meter, width=lw)
    d.line([(s(XR), s(YB)), (s(370), s(YB)), (s(370), s(320)), (s(OPL), s(320))], fill=meter, width=lw)
    # --- LM358
    d.polygon([(s(OPL), s(180)), (s(OPL), s(380)), (s(OPR), s(OPC))], outline=fg, width=lw)
    d.text((s(OPL) + s(12), s(YA)), "+", font=lf, fill=fg, anchor="lm"); d.text((s(OPL) + s(12), s(320)), "−", font=lf, fill=fg, anchor="lm")
    d.text((s(OPL) - s(6), s(YA) - s(4)), "3", font=tf, fill=MUTED, anchor="rb"); d.text((s(OPL) - s(6), s(320) - s(4)), "2", font=tf, fill=MUTED, anchor="rb")
    d.text((s(472), s(OPC)), "LM358", font=tf, fill=fg, anchor="mm")
    xt = s(490); ytop = s(180 + (490 - OPL) * 100 / (OPR - OPL)); ybot = s(380 - (490 - OPL) * 100 / (OPR - OPL))
    d.line([(xt, ytop), (xt, s(150))], fill=fg, width=lw); vcc(d, xt, s(150), red, s, tf); d.text((xt + s(6), s(175)), "8", font=tf, fill=MUTED, anchor="lm")
    d.line([(xt, ybot), (xt, s(420))], fill=fg, width=lw); gnd(d, xt, s(420), fg, s, lw); d.text((xt + s(6), s(392)), "4", font=tf, fill=MUTED, anchor="lm")
    oc = accent if on else fg
    d.text((s(OPR) + s(4), s(OPC) - s(8)), "1", font=tf, fill=MUTED, anchor="lb")
    # --- output -> 4.7k -> BC547
    resistor_h(d, s(OPR), s(XQ), s(OPC), oc, lw, s)
    d.text((s(655), s(OPC) + s(18)), "RB 4.7k", font=tf, fill=fg, anchor="mt")
    bx = s(XQ); xc = s(XQ + 35)
    d.line([(bx, s(250)), (bx, s(310))], fill=fg, width=lw + 1)
    d.line([(bx, s(266)), (xc, s(238))], fill=fg, width=lw); d.line([(xc, s(238)), (xc, s(200))], fill=fg, width=lw)
    arrow(d, (bx, s(294)), (xc, s(322)), fg, lw, s); d.line([(xc, s(322)), (xc, s(430))], fill=fg, width=lw); gnd(d, xc, s(430), fg, s, lw)
    d.ellipse([bx - s(18), s(222), xc + s(12), s(338)], outline=fg, width=max(2, lw - 2))
    d.text((xc + s(16), s(300)), "BC547", font=sf, fill=fg, anchor="lm")
    # --- collector loads: buzzer (x = xc) and LED + 470 (x = 905), both from +9 V
    dot(d, xc, s(200), fg, s)
    XL = s(905)
    d.line([(xc, s(200)), (XL, s(200))], fill=fg, width=lw)
    bc = accent if on else fg
    vcc(d, xc, s(62), red, s, tf); d.line([(xc, s(62)), (xc, s(92))], fill=fg, width=lw)
    d.rectangle([xc - s(22), s(92), xc + s(22), s(146)], outline=bc, width=lw)
    d.pieslice([xc - s(15), s(103), xc + s(15), s(135)], 90, 270, fill=bc)
    d.line([(xc, s(146)), (xc, s(200))], fill=fg, width=lw)
    d.text((xc - s(30), s(119)), "Buzzer", font=tf, fill=bc, anchor="rm")
    if on:
        for j in range(2):
            d.arc([xc + s(22 + j * 9), s(102 - j * 6), xc + s(44 + j * 12), s(136 + j * 6)], -60, 60, fill=bc, width=max(2, lw - 2))
    vcc(d, XL, s(62), red, s, tf)
    resistor_v(d, XL, s(62), s(118), fg, lw, s); d.text((XL + s(16), s(90)), "470", font=tf, fill=fg, anchor="lm")
    lc = (255, 80, 80)
    diode(d, (XL, s(118)), (XL, s(200)), lc, lw, s, fillc=lc if on else (60, 66, 80))
    for j in (0, 1):
        arrow(d, (XL + s(16), s(150) + j * s(14)), (XL + s(36), s(138) + j * s(14)), lc, max(2, lw - 2), s)
    if on: d.ellipse([XL - s(26), s(133), XL + s(26), s(185)], outline=lc, width=max(2, lw - 2))
    d.text((XL + s(18), s(185)), "red LED", font=tf, fill=lc, anchor="lm")
    # --- battery
    XBT = s(1030)
    vcc(d, XBT, s(230), red, s, tf)
    d.line([(XBT, s(230)), (XBT, s(275))], fill=red, width=lw)
    d.line([(XBT - s(24), s(275)), (XBT + s(24), s(275))], fill=red, width=lw)
    d.line([(XBT - s(13), s(290)), (XBT + s(13), s(290))], fill=fg, width=lw + 2)
    d.line([(XBT - s(24), s(305)), (XBT + s(24), s(305))], fill=red, width=lw)
    d.line([(XBT - s(13), s(320)), (XBT + s(13), s(320))], fill=fg, width=lw + 2)
    d.text((XBT - s(30), s(298)), "9 V", font=sf, fill=fg, anchor="rm")
    d.line([(XBT, s(320)), (XBT, s(430))], fill=fg, width=lw); gnd(d, XBT, s(430), fg, s, lw)
    if label:
        d.text((s(30), s(530)), f"{temp} °C:  R_NTC = {st['r'] / 1e3:.2f} kΩ   V+ = {st['vp']:.2f} V   V− = {V_REF:.2f} V   →  "
               + ("ALARM ON" if on else "quiet"), font=sf, fill=(accent if on else meter), anchor="lm")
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
    t = np.linspace(20, 100, 401)
    a1.semilogy(t, r_ntc(t) / 1e3, color=c2, lw=2.6, label="NTC resistance (B = 3950)")
    a1.plot(TEMPS, [q["r"] / 1e3 for q in OBS], "o", color=c1, ms=7, label="sample readings")
    a1.axhline(R1 / 1e3, color=c3, lw=1.3, ls="--"); a1.axvline(T_TRIP, color=c3, lw=1, ls=":")
    a1.text(22, R1 / 1e3 * 0.80, "R1 = 2.7 kΩ", color=c3, fontsize=fs - 1)
    a1.text(T_TRIP + 1, 7, f"trip ≈ {T_TRIP:.1f} °C", color=c3, fontsize=fs - 1)
    a1.set_xlim(20, 100); a1.set_ylim(0.5, 15)
    a1.set_xlabel("Temperature (°C)", color=fg, fontsize=fs + 1); a1.set_ylabel("R_NTC (kΩ, log)", color=fg, fontsize=fs + 1)
    a1.set_title("Hotter → lower resistance", color=fg, fontsize=fs + 1.5, pad=10); _style(a1, fg, bg)
    from matplotlib.ticker import FuncFormatter
    a1.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    a1.legend(loc="upper right", frameon=False, fontsize=fs - 1.5, labelcolor=fg)
    a2.axvspan(T_TRIP, 100, color=c3, alpha=0.10)
    a2.plot(t, v_plus(t), color=c2, lw=2.6, label="V+ (pin 3, from NTC)")
    a2.axhline(V_REF, color=c3, lw=1.6, ls="--", label="V− = 4.5 V (pin 2)")
    a2.step(t, np.where(t > T_TRIP, VOH, VOL), where="post", color=c1, lw=2.2, label="LM358 output (pin 1)")
    a2.plot(TEMPS, [q["vp"] for q in OBS], "o", color=c4, ms=6)
    a2.text(T_TRIP + 1.5, 0.6, "ALARM", color=c3, fontsize=fs + 1, fontweight="bold")
    a2.set_xlim(20, 100); a2.set_ylim(0, 9)
    a2.set_xlabel("Temperature (°C)", color=fg, fontsize=fs + 1); a2.set_ylabel("Voltage (V)", color=fg, fontsize=fs + 1)
    a2.set_title("V+ crosses 4.5 V → output jumps HIGH", color=fg, fontsize=fs + 1.5, pad=10); _style(a2, fg, bg)
    a2.legend(loc="upper left", frameon=False, fontsize=fs - 1.5, labelcolor=fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print(f"trip {T_TRIP:.2f} °C  Rtrip {R_TRIP:.0f}  slope {SLOPE*1e3:.1f} mV/°C  dR/dT {DR_DT:.1f} Ω/°C  alpha {ALPHA:.2f} %/°C")
    print(f"IB {IB*1e3:.3f} mA  ILED {I_LED*1e3:.2f}  IC {IC*1e3:.2f}  betaF {BETA_F:.1f}  IBneed {IB_NEED*1e3:.3f}")
    print(f"Iidle {I_IDLE*1e3:.2f} mA ({BATT_IDLE_H:.0f} h = {BATT_IDLE_D:.1f} d)  Ialarm {I_ALARM*1e3:.1f} mA ({BATT_ALARM_H:.1f} h)  P_ntc {P_NTC_TRIP*1e3:.1f} mW  V+@100 {V_PLUS_100:.2f}")
    for q in OBS: print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in q.items()})
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c.png", bg=(15, 23, 36, 255)); circuit(f"{o}/c2.png", bg=(15, 23, 36, 255), temp=30, hl="ntc")
    graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
