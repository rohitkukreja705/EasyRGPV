from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- NE555 (bipolar) on 9 V. Internal divider 3 × 5 kΩ (sample chip: resistors matched within ~0.5 %)
VCC = 9.0
R_INT = (5000.0, 5000.0, 5000.0)         # top, middle, bottom
R_SAMPLE = (5030.0, 4960.0, 5010.0)      # sample chip (small mismatch)
def thresholds(r):
    tot = sum(r)
    return VCC * (r[1] + r[2]) / tot, VCC * r[2] / tot
UT_TH, LT_TH = thresholds(R_INT)          # 6.00 / 3.00 V
UT, LT = (round(v, 2) for v in thresholds(R_SAMPLE))   # sample measured thresholds
I_DIV = VCC / sum(R_INT)
VOH, VOL = 7.6, 0.05                      # sample: output HIGH with LED + 1 kΩ load, LOW (no sink load)
VLED, R_LED = 2.0, 1000.0
I_LED = (VOH - VLED) / R_LED
VCC_MIN, VCC_MAX, I_OUT_MAX = 4.5, 16.0, 200   # NE555 datasheet
PINS = [(1, "GND"), (2, "Trigger (TRIG)"), (3, "Output (OUT)"), (4, "Reset (active LOW)"),
        (5, "Control voltage (CV)"), (6, "Threshold (THR)"), (7, "Discharge (DIS)"), (8, "+VCC (4.5–16 V)")]

# ---- Part A: static pin voltages (pins 2+6 at 4.5 V, output had been HIGH)
PIN_V = [("8 (VCC)", f"{VCC:.2f}"), ("1 (GND)", "0.00"), ("4 (Reset)", f"{VCC:.2f}"), ("5 (CV)", f"{UT:.2f}")]

# ---- Part B: pins 2 + 6 tied together, input swept up then down (inverting Schmitt trigger)
def schmitt(seq):
    out, state = [], "HIGH"            # start: input 0 V → trigger < 1/3 → HIGH
    for v in seq:
        if v >= UT: state = "LOW"
        elif v <= LT: state = "HIGH"
        out.append(state)
    return out
UP = [0.0, 2.0, 3.5, 5.0, 5.9, 6.0, 7.0, 9.0]
DOWN = [9.0, 6.0, 4.5, 3.5, 3.1, 3.0, 2.0, 0.0]
SWEEP = []
st = schmitt(UP + DOWN)
for k, v in enumerate(UP + DOWN):
    SWEEP.append(dict(dir="Up" if k < len(UP) else "Down", v=v, st=st[k], vout=VOH if st[k] == "HIGH" else VOL,
                      led="ON" if st[k] == "HIGH" else "OFF"))
HYST = UT - LT

# ---- Part C: external voltage forced on pin 5 → thresholds move (UT = Vc, LT = Vc / 2)
VC_LIST = [4.0, 5.0, 6.0, 7.0]
CV = [dict(vc=v, ut=v, lt=v / 2, hyst=v / 2) for v in VC_LIST]

# ---- timing preview (next videos): monostable T = 1.1 R C, astable f = 1.44 / ((Ra + 2 Rb) C)
R_M, C_M = 100e3, 10e-6
T_MONO = 1.1 * R_M * C_M
RA, RB, C_A = 10e3, 68e3, 10e-6
F_AST = 1.44 / ((RA + 2 * RB) * C_A)


def _selfcheck():
    assert abs(UT_TH - 6.0) < 1e-9 and abs(LT_TH - 3.0) < 1e-9
    assert abs(UT - UT_TH) < 0.05 and abs(LT - LT_TH) < 0.05 and LT < UT
    assert abs(I_DIV * 1e3 - 0.6) < 1e-9
    assert VCC_MIN <= VCC <= VCC_MAX and I_LED * 1e3 < I_OUT_MAX
    s = {(r["dir"], r["v"]): r["st"] for r in SWEEP}
    assert s[("Up", 5.9)] == "HIGH" and s[("Up", 6.0)] == "LOW" and s[("Down", 3.1)] == "LOW" and s[("Down", 3.0)] == "HIGH"
    assert s[("Down", 4.5)] == "LOW"                    # memory between thresholds
    for r in CV: assert abs(r["ut"] - 2 * r["lt"]) < 1e-9
    assert abs(T_MONO - 1.1) < 1e-9 and abs(F_AST - 0.986) < 0.001
_selfcheck()


# ---------------- drawings
def comparator(d, s, L, y, color, lw, accent, top="+", bot="−", name=""):
    h, w = s(68), s(120)
    d.polygon([(L, y - h), (L, y + h), (L + w, y)], outline=color, width=lw)
    f = font(s(26), "Bold")
    d.text((L + s(14), y - s(45)), top, font=f, fill=accent, anchor="lm")
    d.text((L + s(14), y + s(45)), bot, font=f, fill=accent, anchor="lm")
    d.text((L + s(48), y), name, font=font(s(18), "Bold"), fill=color, anchor="mm")


def resistor_v(d, s, x, y0, y1, color, lw):
    n = 6; h = (y1 - y0) / n
    pts = [(x, y0)] + [(x + (s(12) if k % 2 else -s(12)), y0 + h * (k + 0.5)) for k in range(n)] + [(x, y1)]
    d.line(pts, fill=color, width=lw, joint="curve")


def hline_hop(d, s, x0, x1, y, xh, color, lw):
    """horizontal wire x0→x1 that hops over a vertical wire at xh"""
    r = s(12)
    d.line([(x0, y), (xh - r, y)], fill=color, width=lw)
    d.arc([xh - r, y - r, xh + r, y + r], 180, 360, fill=color, width=lw)
    d.line([(xh + r, y), (x1, y)], fill=color, width=lw)


def npn(d, s, x, y, color, lw):
    d.line([(x - s(40), y), (x, y)], fill=color, width=lw)
    d.line([(x, y - s(26)), (x, y + s(26))], fill=color, width=lw + 2)
    d.line([(x, y - s(10)), (x + s(32), y - s(36))], fill=color, width=lw)
    d.line([(x, y + s(10)), (x + s(32), y + s(36))], fill=color, width=lw)
    tip = (x + s(32), y + s(36)); d.polygon([tip, (x + s(14), y + s(32)), (x + s(24), y + s(20))], fill=color)


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255), label=True):
    W0, H0 = 1100, 600
    W = int(W0 * scale); H = int(H0 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(4))
    red = (255, 107, 107)
    def line(a, b, c=fg, w=lw): d.line([a, b], fill=c, width=w)
    def dot(x, y, c=fg): d.ellipse([x - s(7), y - s(7), x + s(7), y + s(7)], fill=c)
    fp = font(s(17), "Bold")
    BX0, BY0, BX1, BY1 = s(200), s(70), s(990), s(540)
    d.rounded_rectangle([BX0, BY0, BX1, BY1], s(18), outline=meter, width=max(2, lw - 1))
    d.text((s(985), s(78)), "NE555 (andar se)", font=font(s(18), "Bold"), fill=meter, anchor="ra")
    # divider
    DX = s(300)
    line((DX, BY0), (DX, s(110))); resistor_v(d, s, DX, s(110), s(190), fg, lw); line((DX, s(190)), (DX, s(250)))
    resistor_v(d, s, DX, s(250), s(320), fg, lw); line((DX, s(320)), (DX, s(370)))
    resistor_v(d, s, DX, s(370), s(450), fg, lw); line((DX, s(450)), (DX, BY1))
    for yy in (150, 285, 410): d.text((DX + s(18), s(yy)), "5k", font=font(s(16), "Medium"), fill=fg, anchor="lm")
    UY, LY = s(220), s(345)
    dot(DX, UY); dot(DX, LY)
    d.text((DX + s(12), UY + s(5)), "2/3 VCC", font=font(s(15), "Bold"), fill=accent, anchor="lt")
    d.text((DX + s(12), LY + s(5)), "1/3 VCC", font=font(s(15), "Bold"), fill=accent, anchor="lt")
    line((BX0, UY), (DX, UY))                                  # pin 5
    # comparators
    CL = s(450)
    C1Y, C2Y = s(195), s(390)
    comparator(d, s, CL, C1Y, fg, lw, accent, name="C1")
    comparator(d, s, CL, C2Y, fg, lw, accent, name="C2")
    hline_hop(d, s, BX0, CL, C1Y - s(45), DX, fg, lw)          # pin 6 → C1 +
    line((DX, UY), (s(400), UY)); line((s(400), UY), (s(400), C1Y + s(45))); line((s(400), C1Y + s(45)), (CL, C1Y + s(45)))
    line((DX, LY), (s(400), LY)); line((s(400), LY), (s(400), C2Y - s(45))); line((s(400), C2Y - s(45)), (CL, C2Y - s(45)))
    hline_hop(d, s, BX0, CL, C2Y + s(45), DX, fg, lw)          # pin 2 → C2 −
    d.text((s(460), C1Y - s(80)), "Threshold", font=font(s(15), "Medium"), fill=meter, anchor="lb")
    d.text((s(460), C2Y + s(80)), "Trigger", font=font(s(15), "Medium"), fill=meter, anchor="lt")
    # flip-flop
    FX0, FX1 = s(640), s(770)
    d.rectangle([FX0, s(150), FX1, s(430)], outline=accent, width=lw)
    d.multiline_text(((FX0 + FX1) // 2, s(290)), "S-R\nFlip\nFlop", font=font(s(20), "Bold"), fill=accent, anchor="mm", align="center")
    line((CL + s(120), C1Y), (FX0, C1Y)); d.text((FX0 + s(10), C1Y), "R", font=fp, fill=fg, anchor="lm")
    line((CL + s(120), C2Y), (FX0, C2Y)); d.text((FX0 + s(10), C2Y), "S", font=fp, fill=fg, anchor="lm")
    # output buffer → pin 3
    OY = s(195)
    line((FX1, OY), (s(820), OY))
    d.polygon([(s(820), OY - s(30)), (s(820), OY + s(30)), (s(870), OY)], outline=fg, width=lw)
    line((s(870), OY), (BX1, OY))
    # discharge transistor → pin 7
    QX, QY = s(870), s(400)
    line((FX1, QY), (QX - s(40), QY)); npn(d, s, QX, QY, fg, lw)
    line((QX + s(32), QY - s(36)), (QX + s(32), s(330))); line((QX + s(32), s(330)), (BX1, s(330)))
    line((QX + s(32), QY + s(36)), (QX + s(32), s(500)))
    hline_hop(d, s, DX, QX + s(32), s(500), s(705), fg, lw)
    # reset pin 4
    line((s(705), s(430)), (s(705), BY1))
    # pin numbers / names on the box edge
    def pin(x, y, n, nm, side):
        d.rectangle([x - s(9), y - s(9), x + s(9), y + s(9)], fill=(200, 200, 205))
        if side == "l": d.text((x + s(14), y + s(5)), f"{n} {nm}", font=font(s(15), "Bold"), fill=accent, anchor="lt")
        if side == "r": d.text((x + s(14), y - s(6)), f"{n} {nm}", font=fp, fill=accent, anchor="lb")
        if side == "t": d.text((x + s(14), y - s(6)), f"{n} {nm}", font=fp, fill=accent, anchor="lb")
        if side == "b": d.text((x + s(14), y + s(8)), f"{n} {nm}", font=fp, fill=accent, anchor="lt")
    pin(BX0, C1Y - s(45), 6, "THR", "l"); pin(BX0, UY, 5, "CV", "l"); pin(BX0, C2Y + s(45), 2, "TRIG", "l")
    pin(DX, BY0, 8, "+9 V", "t"); pin(DX, BY1, 1, "GND", "b"); pin(s(705), BY1, 4, "RESET → +9 V", "b")
    pin(BX1, OY, 3, "OUT", "r"); pin(BX1, s(330), 7, "DIS", "r")
    # external: pot on pins 2 + 6 tied
    SX = s(70)
    d.ellipse([SX - s(28), s(272), SX + s(28), s(328)], outline=accent, width=lw)
    d.text((SX, s(288)), "+", font=font(s(20), "Bold"), fill=accent, anchor="mm"); d.text((SX, s(313)), "−", font=font(s(20), "Bold"), fill=accent, anchor="mm")
    d.multiline_text((SX - s(40), s(345)), "Vin 0–9 V\n(pot)", font=font(s(15), "Bold"), fill=accent, anchor="la")
    JX = s(140)
    line((SX, s(272)), (SX, C1Y - s(45))); line((SX, C1Y - s(45)), (BX0, C1Y - s(45)))
    line((JX, C1Y - s(45)), (JX, C2Y + s(45))); line((JX, C2Y + s(45)), (BX0, C2Y + s(45))); dot(JX, C1Y - s(45))
    line((SX, s(328)), (SX, s(395))); line((SX, s(395)), (SX, s(575))); line((SX, s(575)), (DX, s(575))); line((DX, BY1), (DX, s(575)))
    d.text((s(150), s(565)), "2 + 6 jode", font=font(s(15), "Medium"), fill=meter, anchor="lb")
    # output load: 1 kΩ + LED
    LX = s(1050)
    line((BX1, OY), (LX, OY)); resistor_v(d, s, LX, s(230), s(310), fg, lw); line((LX, OY), (LX, s(230))); line((LX, s(310)), (LX, s(380)))
    d.polygon([(LX - s(18), s(380)), (LX + s(18), s(380)), (LX, s(412))], fill=red); line((LX - s(18), s(414)), (LX + s(18), s(414)), red)
    line((LX, s(414)), (LX, s(575))); line((DX, s(575)), (LX, s(575)))
    d.text((LX - s(16), s(270)), "1k", font=font(s(15), "Bold"), fill=fg, anchor="rm")
    d.text((LX - s(24), s(398)), "LED", font=font(s(15), "Bold"), fill=red, anchor="rm")
    if label:
        d.text((s(20), s(14)), "555 ANDAR SE:  2 comparators + flip-flop  (pins 2 & 6 jode = test)", font=font(s(28), "Bold"), fill=accent)
    img.save(path)
    return img


def draw_parts(d, s, x, y, fg=(230, 236, 245), accent=(255, 196, 61), lab=(88, 166, 255)):
    """NE555 DIP-8 pinout (top view)"""
    bx, by = x, y - s(150)
    bw, bh = s(200), s(300)
    d.rounded_rectangle([bx, by, bx + bw, by + bh], s(12), fill=(28, 30, 36), outline=(150, 160, 180), width=max(2, s(3)))
    d.pieslice([bx + bw // 2 - s(22), by - s(22), bx + bw // 2 + s(22), by + s(22)], 0, 180, fill=(70, 74, 84))
    d.ellipse([bx + s(22), by + s(30), bx + s(40), by + s(48)], fill=(90, 94, 104))
    d.text((bx + bw // 2, by + bh // 2 - s(16)), "NE555", font=font(s(26), "Bold"), fill=(225, 228, 235), anchor="mm")
    d.text((bx + bw // 2, by + bh // 2 + s(18)), "timer", font=font(s(18), "Medium"), fill=(170, 175, 190), anchor="mm")
    nm = {1: "GND", 2: "TRIG", 3: "OUT", 4: "RESET", 5: "CV", 6: "THR", 7: "DIS", 8: "VCC"}
    f = font(s(18), "Bold")
    for k in range(4):
        py = by + s(48) + k * s(68)
        d.rectangle([bx - s(30), py - s(8), bx, py + s(8)], fill=(200, 200, 205))
        d.text((bx - s(38), py), f"{k + 1}  {nm[k + 1]}", font=f, fill=accent if k + 1 in (2, 3) else fg, anchor="rm")
        p2 = 8 - k
        d.rectangle([bx + bw, py - s(8), bx + bw + s(30), py + s(8)], fill=(200, 200, 205))
        d.text((bx + bw + s(38), py), f"{nm[p2]}  {p2}", font=f, fill=accent if p2 in (5, 6) else fg, anchor="lm")
    d.text((bx + bw // 2, by + bh + s(20)), "Top view, notch upar", font=font(s(18), "Medium"), fill=lab, anchor="mt")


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
    a1.plot([0, UT, UT, 9], [VOH, VOH, VOL, VOL], color=c1, lw=2.6, label="Vin badhate hue")
    a1.plot([9, LT, LT, 0], [VOL + 0.25, VOL + 0.25, VOH + 0.25, VOH + 0.25], color=c2, lw=2.6, ls="--", label="Vin ghatate hue")
    a1.annotate("", (UT, 1.6), (UT, 5.6), arrowprops=dict(arrowstyle="->", color=c1, lw=2))
    a1.annotate("", (LT, 5.6), (LT, 1.6), arrowprops=dict(arrowstyle="->", color=c2, lw=2))
    a1.text(UT + 0.12, 3.6, f"{UT:.2f} V\n(2/3 VCC)", color=c1, fontsize=fs, va="center")
    a1.text(LT - 0.12, 3.6, f"{LT:.2f} V\n(1/3 VCC)", color=c2, fontsize=fs, va="center", ha="right")
    a1.set_xlim(0, 9.3); a1.set_ylim(-0.6, 10.5)
    a1.set_xlabel("Pins 2 + 6 ka voltage (V)", color=fg, fontsize=fs + 1); a1.set_ylabel("Output pin 3 (V)", color=fg, fontsize=fs + 1)
    a1.set_title("6 V pe LOW, 3 V pe wapas HIGH", color=fg, fontsize=fs + 1.5, pad=12); _style(a1, fg, bg)
    a1.legend(loc="upper right", frameon=False, fontsize=fs, labelcolor=fg)
    x = np.linspace(3, 8, 50)
    a2.plot(x, x, color=c1, lw=2.4, label="Upper (pin 6) = Vc")
    a2.plot(x, x / 2, color=c2, lw=2.4, label="Lower (pin 2) = Vc / 2")
    a2.plot([r["vc"] for r in CV], [r["ut"] for r in CV], "o", color=c1, ms=7)
    a2.plot([r["vc"] for r in CV], [r["lt"] for r in CV], "o", color=c2, ms=7)
    a2.axvline(UT_TH, color=fg, lw=1, ls=":"); a2.text(UT_TH + 0.08, 0.6, "pin 5 khula\n(6 V)", color=fg, fontsize=fs)
    a2.set_xlim(3, 8); a2.set_ylim(0, 9)
    a2.set_xlabel("Pin 5 pe lagaya voltage Vc (V)", color=fg, fontsize=fs + 1); a2.set_ylabel("Threshold (V)", color=fg, fontsize=fs + 1)
    a2.set_title("Pin 5 se thresholds shift", color=fg, fontsize=fs + 1.5, pad=12); _style(a2, fg, bg)
    a2.legend(loc="upper left", frameon=False, fontsize=fs, labelcolor=fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    for r in SWEEP: print(r)
    for r in CV: print(r)
    print("UT", UT, "LT", LT, "hyst", round(HYST, 2), "Idiv mA", I_DIV * 1e3, "Iled mA", round(I_LED * 1e3, 1), "Tmono", T_MONO, "Fast", round(F_AST, 3))
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c.png", bg=(15, 23, 36, 255)); graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
    im = Image.new("RGB", (700, 460), (15, 23, 36)); draw_parts(ImageDraw.Draw(im), lambda v: v, 250, 200); im.save(f"{o}/t.png")
