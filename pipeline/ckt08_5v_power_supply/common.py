from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import math

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- 5 V regulated supply: 230 V / 9 V transformer -> bridge (4 x 1N4007) -> C1 -> 7805 -> 5 V
V_MAINS = 230.0
V_SEC = 9.0                    # secondary RMS under load (sample)
FREQ = 50.0                    # mains frequency, ripple is 2 x 50 = 100 Hz
V_D = 0.9                      # per-diode drop at the high charging pulses (textbook value 0.7 V)
C1 = 2200e-6                   # main filter capacitor
C_SMALL = 1000e-6              # the "mistake" value
V_OUT_NL = 5.03                # 7805 output at light load (sample, datasheet 4.8-5.2 V)
R_OUT = 0.04                   # ohm, models the small 7805 load regulation
V_DROPOUT = 2.0                # 7805 needs Vin >= Vout + 2 V
RR_DB = 70.0                   # 7805 ripple rejection (datasheet typ ~ 70-80 dB)
V_LED, R_LED = 2.0, 330.0

TURNS = V_MAINS / V_SEC                       # 25.6 : 1
V_PK = V_SEC * math.sqrt(2)                   # 12.73 V
V_PK_DC = V_PK - 2 * V_D                      # two diodes conduct at a time -> 10.93 V
V_IN_MIN_NEED = 5.0 + V_DROPOUT               # 7.0 V
PIV = V_PK                                    # each diode blocks about Vpk
I_LED = (5.0 - V_LED) / R_LED                 # 9.1 mA


def ripple(i, c=C1): return i / (2 * FREQ * c)          # peak-to-peak, full-wave
def vout(i): return V_OUT_NL - R_OUT * i


# sample load sweep (C1 = 2200 uF). Load current = RL current + LED current.
LOADS = [None, 100.0, 47.0, 22.0, 10.0]
OBS = []
for rl in LOADS:
    i = I_LED + (0 if rl is None else 5.0 / rl)
    for _ in range(4):                       # Vout depends a little on current: solve self-consistently
        i = (vout(i) - V_LED) / R_LED + (0 if rl is None else vout(i) / rl)
    vr = ripple(i)
    vo = vout(i)
    vavg = V_PK_DC - vr / 2
    OBS.append(dict(rl=rl, i=i, vr=vr, vmin=V_PK_DC - vr, vavg=vavg, vo=vo,
                    vr_out_mv=vr * 10 ** (-RR_DB / 20) * 1000, p_reg=(vavg - vo) * i))
FULL = OBS[-1]
I_FULL = FULL["i"]
VR_SMALL = ripple(I_FULL, C_SMALL)
VMIN_SMALL = V_PK_DC - VR_SMALL
C_NEED = I_FULL / (2 * FREQ * (V_PK_DC - V_IN_MIN_NEED))
LOAD_REG = (OBS[0]["vo"] - FULL["vo"]) / FULL["vo"] * 100
EFF = FULL["vo"] / FULL["vavg"] * 100


def _selfcheck():
    assert abs(TURNS - 25.56) < 0.01 and abs(V_PK - 12.728) < 0.001 and abs(V_PK_DC - 10.928) < 0.001
    assert abs(I_LED - 0.00909) < 1e-5 and 0.50 < I_FULL < 0.52
    assert 2.2 < FULL["vr"] < 2.4 and FULL["vmin"] > V_IN_MIN_NEED       # 2200 uF works
    assert VMIN_SMALL < V_IN_MIN_NEED                                                 # 1000 uF drops out
    assert 1200e-6 < C_NEED < 1400e-6 < C1
    assert 2.3 < FULL["p_reg"] < 2.5 and 45 < EFF < 55
    assert 0.3 < LOAD_REG < 0.5
_selfcheck()


# ---------------- drawing helpers
def coil(d, x, y0, y1, n, side, color, lw):
    """vertical coil of n bumps; side=+1 bumps to the right, -1 to the left"""
    h = (y1 - y0) / n
    for k in range(n):
        yy = y0 + k * h
        box = [x - h / 2, yy, x + h / 2, yy + h]
        d.arc(box, -90 if side > 0 else 90, 90 if side > 0 else 270, fill=color, width=lw)


def diode(d, a, b, color, lw, s):
    """diode from a (anode) to b (cathode) along the line, drawn at the middle"""
    ax, ay = a; bx, by = b
    L = math.hypot(bx - ax, by - ay); ux, uy = (bx - ax) / L, (by - ay) / L; px, py = -uy, ux
    mx, my = (ax + bx) / 2, (ay + by) / 2; t = s(16)
    tip = (mx + ux * t, my + uy * t); base = (mx - ux * t, my - uy * t)
    d.line([a, base], fill=color, width=lw); d.line([tip, b], fill=color, width=lw)
    d.polygon([tip, (base[0] + px * t, base[1] + py * t), (base[0] - px * t, base[1] - py * t)], fill=color)
    d.line([(tip[0] + px * t, tip[1] + py * t), (tip[0] - px * t, tip[1] - py * t)], fill=color, width=lw)


def resistor_v(d, x, y0, y1, color, lw, s):
    a, b = y0 + (y1 - y0) * 0.2, y0 + (y1 - y0) * 0.8
    d.line([(x, y0), (x, a)], fill=color, width=lw); d.line([(x, b), (x, y1)], fill=color, width=lw)
    n = 6; h = (b - a) / n; pts = [(x, a)]
    for k in range(n): pts.append((x + (s(12) if k % 2 == 0 else -s(12)), a + h * (k + 0.5)))
    pts.append((x, b)); d.line(pts, fill=color, width=lw)


def cap_v(d, x, y0, y1, color, lw, s, polar=False):
    m = (y0 + y1) / 2; g = s(7); w = s(22)
    d.line([(x, y0), (x, m - g)], fill=color, width=lw); d.line([(x, m + g), (x, y1)], fill=color, width=lw)
    d.line([(x - w, m - g), (x + w, m - g)], fill=color, width=lw)
    if polar:
        d.arc([x - w, m + g, x + w, m + g + s(24)], 200, 340, fill=color, width=lw)
        d.text((x + w + s(4), m - g - s(16)), "+", font=font(s(20), "Bold"), fill=color)
    else:
        d.line([(x - w, m + g), (x + w, m + g)], fill=color, width=lw)


def dot(d, x, y, color, s): r = s(6); d.ellipse([x - r, y - r, x + r, y + r], fill=color)


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255), label=True, mode="full"):
    W, H = int(1100 * scale), int(560 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    s = lambda v: v * scale; lw = max(3, int(s(4)))
    red, green = (255, 90, 90), (80, 220, 140)
    lf = font(int(s(17)), "Bold"); sf = font(int(s(15)), "Medium")
    YT, YG = s(200), s(470)            # DC + rail, ground rail
    # mains + fuse
    d.text((s(20), s(255)), "230 V", font=lf, fill=red); d.text((s(20), s(278)), "AC 50 Hz", font=sf, fill=red)
    d.line([(s(40), s(180)), (s(160), s(180))], fill=red, width=lw); d.line([(s(40), s(380)), (s(160), s(380))], fill=red, width=lw)
    d.rectangle([s(70), s(170), s(120), s(190)], outline=red, width=max(2, lw - 1)); d.text((s(95), s(165)), "FUSE", font=sf, fill=red, anchor="mb")
    for y in (s(180), s(380)): dot(d, s(40), y, red, s)
    # transformer
    d.line([(s(160), s(180)), (s(160), s(200))], fill=red, width=lw); d.line([(s(160), s(360)), (s(160), s(380))], fill=red, width=lw)
    coil(d, s(160), s(200), s(360), 5, +1, red, lw)
    for xx in (s(188), s(198)): d.line([(xx, s(190)), (xx, s(370))], fill=fg, width=max(2, lw - 1))
    coil(d, s(226), s(200), s(360), 5, -1, accent, lw)
    d.text((s(193), s(400)), "T1  230 V / 9 V", font=lf, fill=fg, anchor="mt")
    # bridge (diamond): top=AC1, bottom=AC2, right=+, left=-
    cx, cy, r = s(400), s(280), s(85)
    T, R, B, L = (cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)
    d.line([(s(226), s(200)), (s(226), s(180)), (cx, s(180)), T], fill=accent, width=lw)
    # secondary bottom -> bottom vertex, with a hop where the (-) wire crosses at x = 300
    hx = s(300); hr = s(10)
    d.line([(s(226), s(360)), (s(226), s(390)), (hx - hr, s(390))], fill=accent, width=lw)
    d.arc([hx - hr, s(390) - hr, hx + hr, s(390) + hr], 180, 360, fill=accent, width=lw)
    d.line([(hx + hr, s(390)), (cx, s(390)), B], fill=accent, width=lw)
    diode(d, L, T, fg, lw, s); diode(d, T, R, fg, lw, s); diode(d, L, B, fg, lw, s); diode(d, B, R, fg, lw, s)
    d.text((cx, cy), "D1–D4\n1N4007", font=sf, fill=fg, anchor="mm", align="center")
    d.line([L, (hx, cy), (hx, YG)], fill=fg, width=lw); dot(d, hx, cy, fg, s)
    d.text((hx - s(8), cy - s(4)), "−", font=lf, fill=fg, anchor="rb")
    d.line([R, (s(530), cy), (s(530), YT)], fill=red, width=lw); d.text((R[0] + s(6), cy - s(4)), "+", font=lf, fill=red, anchor="lb")
    # rails
    d.line([(s(530), YT), (s(700), YT)], fill=red, width=lw)
    d.line([(hx, YG), (s(1060), YG)], fill=fg, width=lw)
    d.text((s(680), YG + s(10)), "GND (0 V)", font=sf, fill=fg, anchor="mt")
    # C1, C2
    cap_v(d, s(580), YT, YG, accent, lw, s, polar=True); dot(d, s(580), YT, red, s); dot(d, s(580), YG, fg, s)
    d.text((s(545), s(335)), "C1", font=lf, fill=accent, anchor="rm"); d.text((s(545), s(358)), "2200 µF", font=sf, fill=accent, anchor="rm")
    d.text((s(545), s(378)), "25 V", font=sf, fill=accent, anchor="rm")
    cap_v(d, s(650), YT, YG, fg, lw, s); dot(d, s(650), YT, red, s); dot(d, s(650), YG, fg, s)
    d.text((s(675), s(300)), "C2", font=lf, fill=fg, anchor="lm"); d.text((s(675), s(322)), "0.33 µF", font=sf, fill=fg, anchor="lm")
    # 7805
    bx0, bx1, by0, by1 = s(700), s(830), s(165), s(250)
    d.rounded_rectangle([bx0, by0, bx1, by1], int(s(8)), outline=accent, width=lw)
    d.text(((bx0 + bx1) / 2, s(195)), "7805", font=font(int(s(26)), "Bold"), fill=accent, anchor="mm")
    d.text((bx0 + s(6), s(232)), "IN", font=sf, fill=fg, anchor="lm"); d.text((bx1 - s(6), s(232)), "OUT", font=sf, fill=fg, anchor="rm")
    d.text(((bx0 + bx1) / 2, s(240)), "GND", font=sf, fill=fg, anchor="mm")
    d.line([((bx0 + bx1) / 2, by1), ((bx0 + bx1) / 2, YG)], fill=fg, width=lw); dot(d, (bx0 + bx1) / 2, YG, fg, s)
    d.text((s(700), s(160)), "pin 1 IN · 2 GND · 3 OUT", font=sf, fill=fg, anchor="lb")
    # output rail
    d.line([(bx1, YT), (s(1060), YT)], fill=green, width=lw)
    d.text((s(1060), YT - s(10)), "+5 V", font=lf, fill=green, anchor="rb")
    cap_v(d, s(880), YT, YG, fg, lw, s); dot(d, s(880), YT, green, s); dot(d, s(880), YG, fg, s)
    d.text((s(860), s(300)), "C3", font=lf, fill=fg, anchor="rm"); d.text((s(860), s(322)), "0.1 µF", font=sf, fill=fg, anchor="rm")
    # LED indicator
    resistor_v(d, s(950), YT, s(330), fg, lw, s); dot(d, s(950), YT, green, s)
    d.text((s(968), s(265)), "330 Ω", font=sf, fill=fg, anchor="lm")
    diode(d, (s(950), s(330)), (s(950), YG), green, lw, s); dot(d, s(950), YG, fg, s)
    d.text((s(972), s(400)), "LED", font=sf, fill=green, anchor="lm")
    # load with ammeter
    X = s(1040); dot(d, X, YT, green, s)
    d.line([(X, YT), (X, s(240))], fill=fg, width=lw)
    ar = s(22); d.ellipse([X - ar, s(240), X + ar, s(240) + 2 * ar], outline=meter, width=lw)
    d.text((X, s(240) + ar), "A", font=lf, fill=meter, anchor="mm")
    resistor_v(d, X, s(240) + 2 * ar, YG, fg, lw, s); d.text((X + s(18), s(390)), "RL", font=lf, fill=fg, anchor="lm")
    # voltmeter tags
    d.text((s(585), s(150)), "V1 (DC in)", font=lf, fill=meter, anchor="mb"); d.line([(s(580), s(155)), (s(580), YT)], fill=meter, width=max(2, lw - 2))
    d.text((s(995), s(150)), "V2 (DC out)", font=lf, fill=meter, anchor="mb"); d.line([(s(995), s(155)), (s(995), YT)], fill=meter, width=max(2, lw - 2))
    if label:
        d.text((s(20), s(20)), "5 V REGULATED SUPPLY: transformer → bridge → filter → 7805", font=font(int(s(28)), "Bold"), fill=accent)
        d.text((s(20), s(60)), "Stages:  step down  •  rectify  •  smooth  •  regulate", font=font(int(s(20)), "Medium"), fill=fg)
    img.save(path)
    return img


def _style(ax, fg, bg):
    ax.set_facecolor(bg); ax.tick_params(colors=fg)
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
    for sp in ["left", "bottom"]: ax.spines[sp].set_color(fg)
    ax.grid(alpha=0.15, color=fg)


def waves(i=None, c=C1, t_end=0.06, dt=2e-5):
    """capacitor-input bridge with a constant-current load (the regulator). Ideal diodes with drop 2*V_D."""
    i = I_FULL if i is None else i
    t = np.arange(0, t_end, dt)
    vac = V_PK * np.sin(2 * np.pi * FREQ * t)
    vrect = np.maximum(np.abs(vac) - 2 * V_D, 0)
    vc = np.zeros_like(t); vc[0] = V_PK_DC
    for k in range(1, len(t)):
        v = vc[k - 1] - i * dt / c
        vc[k] = max(v, vrect[k])
    vo = np.where(vc >= V_IN_MIN_NEED, vout(i), vc - V_DROPOUT)  # drops out below 7 V
    return t, vac, vrect, vc, vo


def graph(path, dark=True, size=(12, 5.2)):
    fg, bg, c1, c2, c3, c4 = (("#E6ECF5", "#0F1724", "#FFC43D", "#58A6FF", "#FF6B6B", "#50DC8C") if dark
                              else ("#1A2233", "white", "#D9480F", "#1F6FD1", "#C92A2A", "#2B8A3E"))
    vert = size[1] > size[0]
    fig, (a1, a2) = plt.subplots(2 if vert else 1, 1 if vert else 2, figsize=size, dpi=150); fig.patch.set_facecolor(bg)
    fs = 9 if vert else 10.5
    t, vac, vrect, vc, vo = waves()
    ms = t * 1000
    a1.plot(ms, vac, color=fg, lw=1.0, alpha=0.5, label="9 V AC (secondary)")
    a1.plot(ms, vrect, color=c2, lw=1.2, ls="--", label="after bridge")
    a1.plot(ms, vc, color=c1, lw=2.4, label="across C1 (2200 µF)")
    a1.plot(ms, vo, color=c4, lw=2.6, label="7805 output")
    a1.axhline(V_IN_MIN_NEED, color=c3, lw=1.2, ls=":", label="7 V minimum for 7805")
    a1.set_xlim(0, 60); a1.set_ylim(-14, 15)
    a1.set_xlabel("Time (ms)", color=fg, fontsize=fs + 1); a1.set_ylabel("Voltage (V)", color=fg, fontsize=fs + 1)
    a1.set_title(f"Waveforms at {I_FULL * 1000:.0f} mA load", color=fg, fontsize=fs + 1.5, pad=10); _style(a1, fg, bg)
    a1.legend(loc="lower right", frameon=False, fontsize=fs - 1.5, labelcolor=fg, ncol=2)
    ii = np.linspace(0, 0.6, 200)
    for c, col, nm in ((C1, c1, "2200 µF"), (C_SMALL, c3, "1000 µF")):
        a2.plot(ii * 1000, V_PK_DC - ripple(ii, c), color=col, lw=2.4, label=f"lowest V across C1, {nm}")
    a2.axhline(V_IN_MIN_NEED, color=fg, lw=1, ls=":"); a2.text(15, V_IN_MIN_NEED - 0.6, "7805 needs ≥ 7 V", color=fg, fontsize=fs - 1)
    a2.plot([q["i"] * 1000 for q in OBS], [q["vo"] for q in OBS], "o-", color=c4, lw=2.2, ms=6, label="Vout (sample readings)")
    a2.plot(I_FULL * 1000, VMIN_SMALL, "x", color=c3, ms=11, mew=3)
    a2.annotate(f"{VMIN_SMALL:.1f} V: drops out!", (I_FULL * 1000, VMIN_SMALL), textcoords="offset points", xytext=(-120, -4), color=c3, fontsize=fs - 1)
    a2.set_xlim(0, 600); a2.set_ylim(3, 12)
    a2.set_xlabel("Load current (mA)", color=fg, fontsize=fs + 1); a2.set_ylabel("Voltage (V)", color=fg, fontsize=fs + 1)
    a2.set_title("Load current vs voltage", color=fg, fontsize=fs + 1.5, pad=10); _style(a2, fg, bg)
    a2.legend(loc="upper right", frameon=False, fontsize=fs - 1.5, labelcolor=fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print("turns", TURNS, "Vpk", V_PK, "Vpkdc", V_PK_DC, "I_LED", I_LED, "Cneed", C_NEED, "VminSmall", VMIN_SMALL, "LR", LOAD_REG, "eff", EFF)
    for q in OBS: print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in q.items()})
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c.png", bg=(15, 23, 36, 255)); graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
