from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- Part A: reading capacitor codes.  3-digit code = 2 digits x 10^n pF;  letter = tolerance
TOL = {"J": 5, "K": 10, "M": 20}

def code_pf(code):
    """'104' -> 100000 pF;  '473J' -> 47000 pF"""
    c = code[:3]
    return int(c[:2]) * 10 ** int(c[2])

def fmt_c(pf):
    if pf >= 1e6: return f"{pf / 1e6:g} µF"
    if pf >= 1e3: return f"{pf / 1e3:g} nF"
    return f"{pf:g} pF"

# (code printed on body, type, tolerance text)
CODES = [("104", "Ceramic disc", "—"), ("222", "Ceramic disc", "—"),
         ("473J", "Polyester film", "±5%"), ("105K", "Polyester film", "±10%")]
CODE_VAL = [fmt_c(code_pf(c)) for c, _, _ in CODES]
ELECTRO = ("470 µF", "25 V", "Electrolytic (polarised)")

# ---- Part B: RC charging / discharging.  DC 10 V -> 100 kΩ -> 470 µF (25 V electrolytic)
VS = 10.0          # V
R = 100e3          # Ω
C = 470e-6         # F
TAU = R * C        # s  (47 s)
T_PTS = [0, 20, 40, 60, 80, 100, 140, 180, 240]       # s, stopwatch
VC_CH = [round(float(VS * (1 - np.exp(-t / TAU))), 2) for t in T_PTS]       # charging Vc
VR_CH = [round(VS - v, 2) for v in VC_CH]                          # Vr = Vs - Vc
I_CH = [round((VS - v) / R * 1e6, 1) for v in VC_CH]               # µA
VC_DIS = [round(float(VS * np.exp(-t / TAU)), 2) for t in T_PTS]          # discharging Vc (from 10 V)
V63 = round(0.632 * VS, 2)
V37 = round(0.368 * VS, 2)

def _interp_time(ts, vs, target):
    for k in range(len(ts) - 1):
        a, b = vs[k], vs[k + 1]
        if (a - target) * (b - target) <= 0:
            return ts[k] + (target - a) * (ts[k + 1] - ts[k]) / (b - a)
    return None

# τ read from graph (linear interpolation between two sample points: what a student does)
TAU_G_CH = round(_interp_time(T_PTS, VC_CH, V63), 1)
TAU_G_DIS = round(_interp_time(T_PTS, VC_DIS, V37), 1)
# τ from slope of ln(V) vs t for discharge (all points except 0)
_sl = np.polyfit(T_PTS[1:], np.log(VC_DIS[1:]), 1)[0]
TAU_FIT = round(-1 / _sl, 1)
Q = C * VS                 # C
E = 0.5 * C * VS ** 2      # J
I0 = VS / R                # A
T5 = 5 * TAU
I_V60 = T_PTS.index(60)


def _selfcheck():
    assert abs(TAU - 47.0) < 1e-9
    assert code_pf("104") == 100000 and code_pf("473J") == 47000 and code_pf("222") == 2200 and code_pf("105K") == 1000000
    assert CODE_VAL == ["100 nF", "2.2 nF", "47 nF", "1 µF"]
    assert abs(TAU_G_CH - 47) < 2.5 and abs(TAU_G_DIS - 47) < 3.5 and abs(TAU_FIT - 47) < 0.5
    assert VC_CH[-1] > 9.9 and VC_DIS[-1] < 0.1
    for a, b in zip(VC_CH, VC_DIS): assert abs(a + b - VS) < 0.02     # mirror curves
    assert abs(Q - 4.7e-3) < 1e-9 and abs(E - 0.0235) < 1e-9 and abs(I0 - 1e-4) < 1e-12
_selfcheck()


def _meter(d, s, c, r, letter, color, lw, fs=28):
    x, y = c
    d.ellipse([x - r, y - r, x + r, y + r], outline=color, width=lw)
    d.text((x, y), letter, font=font(s(fs), "Bold"), fill=color, anchor="mm")


def draw_types(d, s, x, y, fg=(230, 236, 245), accent=(255, 196, 61), lab=(88, 166, 255)):
    """ceramic disc '104', film box '473J', electrolytic can (stripe = negative)."""
    lw = max(2, s(4))
    # ceramic disc
    cx = x + s(90)
    d.line([(cx - s(22), y + s(60)), (cx - s(22), y + s(150))], fill=fg, width=lw)
    d.line([(cx + s(22), y + s(60)), (cx + s(22), y + s(150))], fill=fg, width=lw)
    d.ellipse([cx - s(70), y - s(70), cx + s(70), y + s(70)], fill=(214, 128, 40), outline=(110, 60, 15), width=lw)
    d.text((cx, y), "104", font=font(s(40), "Bold"), fill=(30, 20, 10), anchor="mm")
    d.text((cx, y + s(175)), "Ceramic", font=font(s(26), "Bold"), fill=lab, anchor="mt")
    d.text((cx, y + s(208)), "pF–nF, no polarity", font=font(s(20), "Medium"), fill=fg, anchor="mt")
    # film box
    fx = x + s(320)
    d.line([(fx - s(26), y + s(55)), (fx - s(26), y + s(150))], fill=fg, width=lw)
    d.line([(fx + s(26), y + s(55)), (fx + s(26), y + s(150))], fill=fg, width=lw)
    d.rounded_rectangle([fx - s(75), y - s(60), fx + s(75), y + s(58)], s(14), fill=(200, 60, 60), outline=(110, 20, 20), width=lw)
    d.text((fx, y), "473J", font=font(s(36), "Bold"), fill=(255, 240, 230), anchor="mm")
    d.text((fx, y + s(175)), "Film", font=font(s(26), "Bold"), fill=lab, anchor="mt")
    d.text((fx, y + s(208)), "nF–µF, stable", font=font(s(20), "Medium"), fill=fg, anchor="mt")
    # electrolytic can
    ex = x + s(560)
    d.line([(ex - s(22), y + s(80)), (ex - s(22), y + s(150))], fill=fg, width=lw)      # long + leg
    d.line([(ex + s(22), y + s(80)), (ex + s(22), y + s(125))], fill=fg, width=lw)      # short - leg
    d.rounded_rectangle([ex - s(62), y - s(100), ex + s(62), y + s(80)], s(16), fill=(35, 70, 150), outline=(15, 30, 70), width=lw)
    d.rectangle([ex + s(22), y - s(96), ex + s(56), y + s(76)], fill=(200, 210, 225))
    for k in range(4):
        d.text((ex + s(39), y - s(70) + k * s(44)), "–", font=font(s(30), "Bold"), fill=(15, 30, 70), anchor="mm")
    d.multiline_text((ex - s(18), y - s(10)), "470µF\n25V", font=font(s(20), "Bold"), fill=(255, 255, 255), anchor="mm", align="center")
    d.text((ex - s(22), y + s(156)), "+", font=font(s(26), "Bold"), fill=accent, anchor="mt")
    d.text((ex + s(22), y + s(131)), "–", font=font(s(26), "Bold"), fill=accent, anchor="mt")
    d.text((ex, y + s(185)), "Electrolytic", font=font(s(26), "Bold"), fill=lab, anchor="mt")
    d.text((ex, y + s(218)), "µF–mF, POLARISED", font=font(s(20), "Medium"), fill=accent, anchor="mt")


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255), label=True, pos=1):
    W0, H0 = 1100, 560
    W = int(W0 * scale); H = int(H0 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(5))
    def line(a, b, c=fg, w=lw): d.line([a, b], fill=c, width=w)
    def dot(x, y, c=fg): d.ellipse([x - s(8), y - s(8), x + s(8), y + s(8)], fill=c)
    TOP, GND, BX = s(150), s(470), s(140)
    mid = (TOP + GND) // 2
    # battery / DC supply
    line((BX, TOP), (BX, mid - s(10))); line((BX, mid + s(10)), (BX, GND))
    line((BX - s(34), mid - s(10)), (BX + s(34), mid - s(10)), accent)
    line((BX - s(18), mid + s(10)), (BX + s(18), mid + s(10)), accent, lw + s(3))
    d.text((BX - s(40), mid - s(16)), "+", font=font(s(28), "Bold"), fill=accent, anchor="rb")
    d.multiline_text((BX - s(44), mid + s(30)), "DC\n10 V", font=font(s(22), "Bold"), fill=fg, anchor="ra", align="right")
    # SPDT switch: 1 = charge (to +), 2 = discharge (to ground)
    T1, T2, PV = (s(330), TOP), (s(330), TOP + s(110)), (s(470), TOP + s(40))
    line((BX, TOP), T1)
    line(T2, (T2[0], GND))
    for t in (T1, T2): d.ellipse([t[0] - s(9), t[1] - s(9), t[0] + s(9), t[1] + s(9)], outline=fg, width=max(2, lw - 1))
    dot(*PV)
    tgt = T1 if pos == 1 else T2
    d.line([PV, (tgt[0] + s(10), tgt[1] + (s(3) if pos == 1 else -s(3)))], fill=accent, width=lw)
    d.text((T1[0] - s(4), T1[1] - s(16)), "1 charge", font=font(s(20), "Bold"), fill=meter, anchor="mb")
    d.text((T2[0] - s(18), T2[1]), "2 discharge", font=font(s(20), "Bold"), fill=meter, anchor="rm")
    # R on top wire
    RX0, RX1 = s(590), s(760)
    line(PV, (s(540), PV[1])); line((s(540), PV[1]), (s(540), TOP)); line((s(540), TOP), (RX0, TOP))
    n = 8; pts = [(RX0, TOP)] + [(RX0 + (RX1 - RX0) * k / n, TOP + (s(16) if k % 2 else -s(16))) for k in range(1, n)] + [(RX1, TOP)]
    d.line(pts, fill=accent, width=lw, joint="curve")
    d.text(((RX0 + RX1) // 2, TOP - s(28)), "R = 100 kΩ", font=font(s(22), "Bold"), fill=fg, anchor="mb")
    # capacitor (vertical) at CX
    CX = s(860)
    line((RX1, TOP), (CX, TOP)); line((CX, TOP), (CX, mid - s(12)))
    line((CX - s(40), mid - s(12)), (CX + s(40), mid - s(12)), accent)          # + plate (straight)
    d.arc([CX - s(44), mid + s(8), CX + s(44), mid + s(60)], 200, 340, fill=accent, width=lw)   # - plate (curved)
    line((CX, mid + s(12)), (CX, GND))
    d.text((CX - s(48), mid - s(26)), "+", font=font(s(28), "Bold"), fill=accent, anchor="rb")
    d.multiline_text((CX - s(52), mid + s(20)), "C = 470 µF\n25 V", font=font(s(21), "Bold"), fill=fg, anchor="ra", align="right")
    line((BX, GND), (s(1000), GND))
    # voltmeter across C
    dot(CX, s(205)); dot(CX, GND)
    line((CX, s(205)), (s(1000), s(205))); line((s(1000), s(205)), (s(1000), mid - s(36)))
    _meter(d, s, (s(1000), mid), s(36), "V", meter, lw, 26)
    line((s(1000), mid + s(36)), (s(1000), GND)); dot(s(1000), GND)
    d.text((s(1000) + s(44), mid), "Vc", font=font(s(20), "Bold"), fill=meter, anchor="lm")
    if label:
        d.text((s(20), s(30)), "RC CHARGING / DISCHARGING  (τ = R × C)", font=font(s(34), "Bold"), fill=accent)
        d.text((s(20), GND + s(36)), "Switch 1: C charge hota hai   •   Switch 2: C, R ke through discharge   •   stopwatch se t", font=font(s(21), "Medium"), fill=meter)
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
    tt = np.linspace(0, 250, 300)
    for ax, ys, curve, tgt, ttl, col in [(a1, VC_CH, VS * (1 - np.exp(-tt / TAU)), V63, "Charging: Vc = V(1 − e^(−t/RC))", c1),
                                         (a2, VC_DIS, VS * np.exp(-tt / TAU), V37, "Discharging: Vc = V·e^(−t/RC)", c2)]:
        ax.plot(tt, curve, color=col, lw=2.4)
        ax.plot(T_PTS, ys, "o", color=col, ms=6)
        ax.axhline(tgt, color=sh, lw=1.2, ls="--"); ax.axvline(TAU, color=sh, lw=1.2, ls="--")
        ax.text(TAU + 6, tgt + (-0.75 if tgt > 5 else 0.3), f"{tgt:g} V at t = τ = {TAU:g} s", color=sh, fontsize=fs)
        ax.axvline(T5, color=c3, lw=1, ls=":"); ax.text(T5 - 3, 5, "5τ", color=c3, fontsize=fs + 1, ha="right")
        ax.set_xlabel("time t (s)", color=fg, fontsize=fs + 1); ax.set_ylabel("Vc (V)", color=fg, fontsize=fs + 1)
        ax.set_title(ttl, color=fg, fontsize=fs + 1.5); ax.set_xlim(0, 250); ax.set_ylim(0, 10.8); _style(ax, fg, bg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print("codes", CODE_VAL)
    print("t", T_PTS); print("Vc ch", VC_CH); print("I uA", I_CH); print("Vc dis", VC_DIS)
    print("tau", TAU, "graph ch", TAU_G_CH, "graph dis", TAU_G_DIS, "fit", TAU_FIT, "Q", Q, "E", E, "I0", I0)
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c.png", bg=(15, 23, 36, 255)); graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
    im = Image.new("RGB", (900, 420), (15, 23, 36)); draw_types(ImageDraw.Draw(im), lambda v: v, 60, 150); im.save(f"{o}/t.png")
