from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---------------- 7805 (fixed +5 V, 1 A, TO-220: 1 IN, 2 GND, 3 OUT)
# Datasheet (LM7805 / L7805): Vout 4.8–5.2 V, Iq ≈ 5 mA, dropout ≈ 2 V @ 1 A, Vin max 35 V, Tj shutdown ~150 °C
VO_NL = 5.020            # sample chip, no-load output
LINE_K = 0.0005          # V per V of input (sample line regulation, typ. few mV over 7–25 V)
R_OUT = 0.03             # Ω, sample output resistance → load regulation
V_DROP = 1.8             # V, sample dropout at ~100 mA
IQ = 5e-3                # A, quiescent (ground-pin) current
CIN_78, COUT_78 = "0.33 µF", "0.1 µF"
THETA_JA = 65.0          # °C/W, TO-220 without heatsink
T_AMB = 25.0

def v7805(vin, rl):
    """sample output: regulated value or (in dropout) Vin − Vdrop"""
    reg = VO_NL + LINE_K * (vin - 7.0)
    if rl:                                    # load regulation: Vout = Vreg − I·Rout, I = Vout / RL
        reg = reg * rl / (rl + R_OUT)
    drop = vin - V_DROP
    return min(reg, drop)

RL_A = 47.0
VIN_LIST = [5.0, 6.0, 6.5, 7.0, 9.0, 12.0, 15.0, 20.0]
LINE = []
for vin in VIN_LIST:
    vo = round(v7805(vin, RL_A), 3)
    il = vo / RL_A
    pd = (vin - vo) * il + vin * IQ
    LINE.append(dict(vin=vin, vo=vo, il=il, pd=pd, reg="Haan" if vin - vo > V_DROP + 0.05 else "Nahi (dropout)"))

VIN_B = 12.0
RL_LIST = [None, 220.0, 100.0, 47.0, 22.0]
LOAD = []
for rl in RL_LIST:
    vo = round(v7805(VIN_B, rl), 3)
    il = vo / rl if rl else 0.0
    LOAD.append(dict(rl=rl, vo=vo, il=il))
V_NL, V_FL = LOAD[0]["vo"], LOAD[-1]["vo"]
LOAD_REG = (V_NL - V_FL) / V_FL * 100
V8, V20 = [r["vo"] for r in LINE if r["vin"] == 9.0][0], [r["vo"] for r in LINE if r["vin"] == 20.0][0]
LINE_REG_MV = (V20 - V8) * 1000

# efficiency & heat at 12 V, 47 Ω (row from LINE)
R12 = [r for r in LINE if r["vin"] == 12.0][0]
P_OUT12 = R12["vo"] * R12["il"]
P_IN12 = 12.0 * (R12["il"] + IQ)
EFF12 = P_OUT12 / P_IN12 * 100
R20 = [r for r in LINE if r["vin"] == 20.0][0]
TJ20 = T_AMB + R20["pd"] * THETA_JA
TJ12 = T_AMB + R12["pd"] * THETA_JA

# ---------------- LM317 (adjustable, TO-220: 1 ADJ, 2 OUT, 3 IN)
VREF, IADJ = 1.25, 50e-6
R1 = 240.0
VIN_C = 15.0
R2_LIST = [0.0, 240.0, 470.0, 720.0, 1000.0, 1500.0, 2000.0]
def v317(r2, iadj=True):
    return VREF * (1 + r2 / R1) + (IADJ * r2 if iadj else 0.0)
ADJ = [dict(r2=r2, ideal=v317(r2, False), vo=round(v317(r2), 2)) for r2 in R2_LIST]
I_R1 = VREF / R1
R2_FOR_5V = R1 * (5.0 / VREF - 1)
VO_MAX_C = ADJ[-1]["vo"]


def _selfcheck():
    for r in LINE:
        assert r["vo"] <= r["vin"] - V_DROP + 1e-9
        if r["vin"] >= 7.0: assert 4.8 <= r["vo"] <= 5.2 and r["reg"] == "Haan"
        else: assert r["reg"].startswith("Nahi")
    assert LINE[0]["vo"] == round(5.0 - V_DROP, 3)
    assert all(LOAD[k]["vo"] >= LOAD[k + 1]["vo"] for k in range(len(LOAD) - 1))
    assert max(r["il"] for r in LOAD) < 1.0
    assert abs(R2_FOR_5V - 720.0) < 1e-9 and abs(I_R1 * 1e3 - 5.208) < 0.001
    assert VIN_C - VO_MAX_C >= 3.0                         # LM317 headroom
    assert abs(ADJ[0]["vo"] - 1.25) < 1e-9 and abs(ADJ[1]["ideal"] - 2.5) < 1e-9
    assert I_R1 > 3.5e-3                                   # above LM317 min-load current
    assert TJ20 > 120 and TJ12 < 80
_selfcheck()


# ---------------- drawings
def resistor_v(d, s, x, y0, y1, color, lw):
    n = 6; h = (y1 - y0) / n
    pts = [(x, y0)] + [(x + (s(12) if k % 2 else -s(12)), y0 + h * (k + 0.5)) for k in range(n)] + [(x, y1)]
    d.line(pts, fill=color, width=lw, joint="curve")


def cap_v(d, s, x, ytop, ybot, color, lw, polar=False):
    ym = (ytop + ybot) // 2
    d.line([(x, ytop), (x, ym - s(8))], fill=color, width=lw)
    d.line([(x, ym + s(8)), (x, ybot)], fill=color, width=lw)
    d.line([(x - s(22), ym - s(8)), (x + s(22), ym - s(8))], fill=color, width=lw)
    d.line([(x - s(22), ym + s(8)), (x + s(22), ym + s(8))], fill=color, width=lw)


def battery(d, s, x, ytop, ybot, color, accent, lw):
    ym = (ytop + ybot) // 2
    d.line([(x, ytop), (x, ym - s(14))], fill=color, width=lw)
    d.line([(x, ym + s(14)), (x, ybot)], fill=color, width=lw)
    d.line([(x - s(28), ym - s(14)), (x + s(28), ym - s(14))], fill=accent, width=lw)
    d.line([(x - s(14), ym + s(14)), (x + s(14), ym + s(14))], fill=accent, width=lw + 3)
    d.text((x + s(32), ym - s(26)), "+", font=font(s(22), "Bold"), fill=accent, anchor="lm")


def meter(d, s, x, y, color, lw, txt="V"):
    r = s(26)
    d.ellipse([x - r, y - r, x + r, y + r], outline=color, width=lw, fill=None)
    d.text((x, y), txt, font=font(s(24), "Bold"), fill=color, anchor="mm")


def reg_box(d, s, x0, y0, x1, y1, name, pins, color, accent, lw):
    d.rounded_rectangle([x0, y0, x1, y1], s(10), outline=accent, width=lw)
    d.text(((x0 + x1) // 2, (y0 + y1) // 2 - s(4)), name, font=font(s(24), "Bold"), fill=accent, anchor="mm")
    f = font(s(14), "Bold")
    d.text((x0 + s(6), y0 + s(6)), pins[0], font=f, fill=color, anchor="la")
    d.text((x1 - s(6), y0 + s(6)), pins[1], font=f, fill=color, anchor="ra")
    d.text(((x0 + x1) // 2, y1 - s(5)), pins[2], font=f, fill=color, anchor="mb")


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter_c=(88, 166, 255), label=True):
    W0, H0 = 1100, 600
    W = int(W0 * scale); H = int(H0 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(4))
    def line(a, b, c=fg, w=lw): d.line([a, b], fill=c, width=w)
    def dot(x, y, c=fg): d.ellipse([x - s(7), y - s(7), x + s(7), y + s(7)], fill=c)
    fl = font(s(17), "Bold"); fm = font(s(16), "Medium")
    TOP, BOT = s(200), s(500)
    # ---- left: 7805
    d.text((s(275), s(100)), "Fixed: 7805", font=font(s(24), "Bold"), fill=meter_c, anchor="mm")
    BX = s(60)
    battery(d, s, BX, TOP, BOT, fg, accent, lw)
    d.multiline_text((BX - s(8), BOT + s(14)), "Vin\n5–20 V", font=fm, fill=accent, anchor="la")
    line((BX, TOP), (s(200), TOP)); line((BX, BOT), (s(510), BOT))
    reg_box(d, s, s(200), s(160), s(320), s(250), "7805", ("1 IN", "3 OUT", "2 GND"), fg, accent, lw)
    line((s(260), s(250)), (s(260), BOT)); dot(s(260), BOT)
    CI = s(150); cap_v(d, s, CI, TOP, BOT, fg, lw); dot(CI, TOP); dot(CI, BOT)
    d.text((CI + s(28), s(350)), "0.33µ", font=fm, fill=fg, anchor="lm")
    line((s(320), TOP), (s(510), TOP))
    CO = s(370); cap_v(d, s, CO, TOP, BOT, fg, lw); dot(CO, TOP); dot(CO, BOT)
    d.text((CO + s(28), s(350)), "0.1µ", font=fm, fill=fg, anchor="lm")
    RX = s(440); resistor_v(d, s, RX, s(300), s(400), fg, lw); line((RX, TOP), (RX, s(300))); line((RX, s(400)), (RX, BOT)); dot(RX, TOP); dot(RX, BOT)
    d.multiline_text((RX + s(18), s(325)), "RL\n47Ω", font=fl, fill=fg, anchor="la")
    MX = s(510); line((MX, TOP), (MX, s(414))); meter(d, s, MX, s(440), meter_c, lw); line((MX, s(466)), (MX, BOT))
    d.text((s(400), TOP - s(14)), "Vout = 5 V", font=fl, fill=accent, anchor="mb")
    # ---- right: LM317
    d.text((s(830), s(100)), "Adjustable: LM317", font=font(s(24), "Bold"), fill=meter_c, anchor="mm")
    BX2 = s(600)
    battery(d, s, BX2, TOP, BOT, fg, accent, lw)
    d.multiline_text((BX2 - s(8), BOT + s(14)), "Vin\n15 V", font=fm, fill=accent, anchor="la")
    line((BX2, TOP), (s(720), TOP)); line((BX2, BOT), (s(1070), BOT))
    reg_box(d, s, s(720), s(160), s(840), s(250), "LM317", ("3 IN", "2 OUT", "1 ADJ"), fg, accent, lw)
    CI2 = s(665); cap_v(d, s, CI2, TOP, BOT, fg, lw); dot(CI2, TOP); dot(CI2, BOT)
    d.text((CI2 + s(26), s(350)), "0.1µ", font=fm, fill=fg, anchor="lm")
    line((s(840), TOP), (s(1070), TOP))
    NX = s(900)
    resistor_v(d, s, NX, s(225), s(305), fg, lw); line((NX, TOP), (NX, s(225))); dot(NX, TOP)
    d.multiline_text((NX + s(18), s(240)), "R1\n240Ω", font=fl, fill=accent, anchor="la")
    AY = s(330)
    line((NX, s(305)), (NX, AY)); dot(NX, AY)
    line((s(780), s(250)), (s(780), AY)); line((s(780), AY), (NX, AY))
    d.text((s(790), AY + s(6)), "ADJ", font=fm, fill=meter_c, anchor="la")
    resistor_v(d, s, NX, s(370), s(460), fg, lw); line((NX, AY), (NX, s(370))); line((NX, s(460)), (NX, BOT)); dot(NX, BOT)
    d.line([(NX - s(30), s(455)), (NX + s(28), s(375))], fill=accent, width=lw)
    d.polygon([(NX + s(28), s(375)), (NX + s(12), s(384)), (NX + s(24), s(394))], fill=accent)
    d.multiline_text((NX - s(36), s(400)), "R2\n0–2k", font=fl, fill=accent, anchor="ra")
    CO2 = s(980); cap_v(d, s, CO2, TOP, BOT, fg, lw); dot(CO2, TOP); dot(CO2, BOT)
    d.text((CO2 + s(26), s(290)), "1µ", font=fm, fill=fg, anchor="lm")
    MX2 = s(1060); line((MX2, TOP), (MX2, s(374))); meter(d, s, MX2, s(400), meter_c, lw); line((MX2, s(426)), (MX2, BOT))
    d.text((s(960), TOP - s(14)), "Vout = 1.25(1 + R2/R1)", font=fl, fill=accent, anchor="mb")
    if label:
        d.text((s(20), s(14)), "7805 (fixed 5 V)  vs  LM317 (adjustable)", font=font(s(28), "Bold"), fill=accent)
    img.save(path)
    return img


def draw_parts(d, s, x, y, fg=(230, 236, 245), accent=(255, 196, 61), lab=(88, 166, 255)):
    """two TO-220 packages, front view (text side), pins down"""
    def to220(x0, name, pins, tab):
        bw, bh = s(150), s(150)
        d.rounded_rectangle([x0, y - s(240), x0 + bw, y - s(150)], s(8), fill=(170, 175, 185), outline=(120, 125, 135), width=2)
        d.ellipse([x0 + bw // 2 - s(18), y - s(215), x0 + bw // 2 + s(18), y - s(179)], fill=(28, 30, 36))
        d.rectangle([x0, y - s(150), x0 + bw, y], fill=(28, 30, 36), outline=(150, 160, 180), width=max(2, s(3)))
        d.text((x0 + bw // 2, y - s(85)), name, font=font(s(26), "Bold"), fill=(225, 228, 235), anchor="mm")
        d.text((x0 + bw // 2, y - s(50)), f"tab = {tab}", font=font(s(15), "Medium"), fill=(170, 175, 190), anchor="mm")
        for k in range(3):
            px = x0 + s(30) + k * s(45)
            d.rectangle([px - s(7), y, px + s(7), y + s(90)], fill=(200, 200, 205))
            d.text((px, y + s(100)), str(k + 1), font=font(s(18), "Bold"), fill=fg, anchor="mt")
            d.text((px, y + s(126)), pins[k], font=font(s(17), "Bold"), fill=accent, anchor="mt")
    to220(x - s(190), "7805", ["IN", "GND", "OUT"], "GND")
    to220(x + s(40), "LM317", ["ADJ", "OUT", "IN"], "OUT")
    d.text((x - s(15), y + s(165)), "Front view (likhawat saamne)", font=font(s(18), "Medium"), fill=lab, anchor="mt")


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
    vx = np.linspace(4, 21, 300)
    a1.plot(vx, [v7805(v, RL_A) for v in vx], color=c1, lw=2.4, label="7805 Vout (RL 47 Ω)")
    a1.plot([r["vin"] for r in LINE], [r["vo"] for r in LINE], "o", color=c1, ms=7)
    a1.plot(vx, vx, color=fg, lw=1, ls=":", label="Vout = Vin")
    a1.axvspan(4, 5.0 + V_DROP, color=sh, alpha=0.15)
    a1.text(4.2, 7.6, "dropout\n(Vin < ~7 V)", color=sh, fontsize=fs)
    a1.set_xlim(4, 21); a1.set_ylim(0, 10)
    a1.set_xlabel("Input Vin (V)", color=fg, fontsize=fs + 1); a1.set_ylabel("Output Vout (V)", color=fg, fontsize=fs + 1)
    a1.set_title("7805: 7 V ke baad 5 V fix", color=fg, fontsize=fs + 1.5, pad=12); _style(a1, fg, bg)
    a1.legend(loc="upper right", frameon=False, fontsize=fs, labelcolor=fg)
    rx = np.linspace(0, 2100, 100)
    a2.plot(rx, [v317(r) for r in rx], color=c2, lw=2.4, label="LM317: 1.25(1 + R2/240)")
    a2.plot([r["r2"] for r in ADJ], [r["vo"] for r in ADJ], "o", color=c2, ms=7)
    a2.axhline(5.0, color=c3, lw=1, ls="--"); a2.axvline(R2_FOR_5V, color=c3, lw=1, ls="--")
    a2.text(R2_FOR_5V + 40, 1.0, "R2 = 720 Ω\n→ 5 V", color=c3, fontsize=fs)
    a2.set_xlim(0, 2100); a2.set_ylim(0, 13)
    a2.set_xlabel("R2 (Ω)", color=fg, fontsize=fs + 1); a2.set_ylabel("Vout (V)", color=fg, fontsize=fs + 1)
    a2.set_title("LM317: R2 badhao, Vout badhe", color=fg, fontsize=fs + 1.5, pad=12); _style(a2, fg, bg)
    a2.legend(loc="upper left", frameon=False, fontsize=fs, labelcolor=fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    for r in LINE: print(r)
    for r in LOAD: print(r)
    for r in ADJ: print(r)
    print("load reg %", round(LOAD_REG, 3), "line mV", round(LINE_REG_MV, 1), "eff12", round(EFF12, 1), "Pd12", round(R12["pd"], 3),
          "Tj12", round(TJ12), "Pd20", round(R20["pd"], 3), "Tj20", round(TJ20), "I_R1 mA", round(I_R1 * 1e3, 2))
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c.png", bg=(15, 23, 36, 255)); graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
    im = Image.new("RGB", (700, 520), (15, 23, 36)); draw_parts(ImageDraw.Draw(im), lambda v: v, 330, 280); im.save(f"{o}/t.png")
