from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import math

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- RC filter: function generator (sine, 10 Vpp) -> R -> C -> GND.  LPF: Vout across C.  HPF: swap, Vout across R.
R, C = 1e3, 0.1e-6                 # nominal: 1 kΩ, 0.1 µF (104 ceramic)
RM, CM = 0.99e3, 0.102e-6          # sample DMM / LCR readings of the same parts (inside tolerance)
FC = 1 / (2 * math.pi * R * C)     # nominal cut-off
FCM = 1 / (2 * math.pi * RM * CM)  # cut-off of the measured parts
TAU = R * C
VIN = 10.0                         # Vpp on CRO CH1

def lp(f, fc=FC): return 1 / math.sqrt(1 + (f / fc) ** 2)
def hp(f, fc=FC): return (f / fc) / math.sqrt(1 + (f / fc) ** 2)
def ph_lp(f, fc=FC): return -math.degrees(math.atan(f / fc))
def ph_hp(f, fc=FC): return 90 - math.degrees(math.atan(f / fc))
def db(g): return 20 * math.log10(g)
def cro(v, step=0.05): return round(v / step) * step   # CRO read to 0.05 V (fine div)

FREQS = [100, 200, 500, 1000, 1600, 2000, 5000, 10000, 20000]
def rows(kind):
    g = lp if kind == "lp" else hp; p = ph_lp if kind == "lp" else ph_hp
    out = []
    for f in FREQS:
        vt = VIN * g(f); vm = cro(VIN * g(f, FCM))
        out.append(dict(f=f, vth=vt, vout=vm, gain=vm / VIN, db=db(vm / VIN), dbth=db(g(f)), ph=p(f, FCM), phth=p(f)))
    return out
TLP, THP = rows("lp"), rows("hp")
XC_FC = 1 / (2 * math.pi * FC * C)          # = R at fc
V_FC = VIN / math.sqrt(2)                   # 7.07 Vpp at fc
# example: Arduino PWM 490 Hz -> 10 kΩ + 10 µF LPF
PWM_F, PR, PC = 490, 10e3, 10e-6
PWM_FC = 1 / (2 * math.pi * PR * PC)
PWM_G = lp(PWM_F, PWM_FC)
# fc formula slip: forgetting 2π gives 1/(RC)
FC_WRONG = 1 / (R * C)
FC_TABLE_HZ = [k for k in FREQS if abs(k - FC) < 20][0]   # 1600 Hz row is the nearest to fc


def _selfcheck():
    assert abs(FC - 1591.55) < 0.01 and abs(FCM - 1576.0) < 1
    assert abs(XC_FC - R) < 1e-6
    for f in FREQS:   # LP^2 + HP^2 = 1 and phase difference = 90°
        assert abs(lp(f) ** 2 + hp(f) ** 2 - 1) < 1e-12
        assert abs(ph_hp(f) - ph_lp(f) - 90) < 1e-9
    assert abs(db(lp(FC)) + 3.0103) < 1e-3
    assert all(TLP[k]["vout"] >= TLP[k + 1]["vout"] for k in range(len(FREQS) - 1))
    assert all(THP[k]["vout"] <= THP[k + 1]["vout"] for k in range(len(FREQS) - 1))
    assert all(abs(r["vout"] - r["vth"]) < 0.15 for r in TLP + THP)
    # decade above fc: ~ -20 dB/decade slope
    assert abs(db(lp(10 * FC * 10)) - db(lp(10 * FC)) + 20) < 0.1
    assert PWM_G < 0.0033
_selfcheck()


# ---------------- drawings
def resistor_h(d, s, x0, x1, y, color, lw):
    n = 6; w = (x1 - x0) / n
    pts = [(x0, y)] + [(x0 + w * (k + 0.5), y + (s(14) if k % 2 else -s(14))) for k in range(n)] + [(x1, y)]
    d.line(pts, fill=color, width=lw, joint="curve")

def resistor_v(d, s, x, y0, y1, color, lw):
    n = 6; h = (y1 - y0) / n
    pts = [(x, y0)] + [(x + (s(14) if k % 2 else -s(14)), y0 + h * (k + 0.5)) for k in range(n)] + [(x, y1)]
    d.line(pts, fill=color, width=lw, joint="curve")

def cap_v(d, s, x, y0, y1, color, lw):
    ym = (y0 + y1) // 2
    d.line([(x, y0), (x, ym - s(10))], fill=color, width=lw); d.line([(x, ym + s(10)), (x, y1)], fill=color, width=lw)
    d.line([(x - s(30), ym - s(10)), (x + s(30), ym - s(10))], fill=color, width=lw + 2)
    d.line([(x - s(30), ym + s(10)), (x + s(30), ym + s(10))], fill=color, width=lw + 2)

def cap_h(d, s, x0, x1, y, color, lw):
    xm = (x0 + x1) // 2
    d.line([(x0, y), (xm - s(10), y)], fill=color, width=lw); d.line([(xm + s(10), y), (x1, y)], fill=color, width=lw)
    d.line([(xm - s(10), y - s(30)), (xm - s(10), y + s(30))], fill=color, width=lw + 2)
    d.line([(xm + s(10), y - s(30)), (xm + s(10), y + s(30))], fill=color, width=lw + 2)

def source(d, s, x, y, color, accent, lw):
    r = s(34)
    d.ellipse([x - r, y - r, x + r, y + r], outline=accent, width=lw)
    pts = [(x - s(20) + k, y - s(14) * math.sin(k / s(20) * math.pi)) for k in range(0, s(40) + 1, 2)]
    d.line(pts, fill=accent, width=max(2, lw - 1))

def probe(d, s, x, y, color, txt):
    d.polygon([(x, y), (x - s(12), y - s(22)), (x + s(12), y - s(22))], fill=color)
    d.text((x, y - s(30)), txt, font=font(s(18), "Bold"), fill=color, anchor="md")


def one(d, s, ox, kind, fg, accent, meter_c, lw):
    """draw one filter with its origin at x=ox (width ~520)."""
    TOP, BOT = s(200), s(500)
    XS, XA, XB, XO = ox + s(70), ox + s(170), ox + s(330), ox + s(450)
    def line(a, b, c=fg): d.line([a, b], fill=c, width=lw)
    def dot(x, y): d.ellipse([x - s(8), y - s(8), x + s(8), y + s(8)], fill=fg)
    fl = font(s(22), "Bold")
    line((XS, TOP), (XS, s(316))); source(d, s, XS, s(350), fg, accent, lw); line((XS, s(384)), (XS, BOT))
    d.text((XS, s(420)), "", font=fl, fill=accent)
    if kind == "lp":
        line((XS, TOP), (XA, TOP)); resistor_h(d, s, XA, XB - s(10), TOP, fg, lw); line((XB - s(10), TOP), (XO, TOP))
        d.text(((XA + XB) // 2, TOP - s(32)), "R 1 kΩ", font=fl, fill=fg, anchor="md")
        line((XB + s(30), TOP), (XB + s(30), s(310))); cap_v(d, s, XB + s(30), s(310), s(390), accent, lw); line((XB + s(30), s(390)), (XB + s(30), BOT))
        d.text((XB - s(22), s(350)), "C\n0.1 µF", font=fl, fill=accent, anchor="rm", align="right")
        dot(XB + s(30), TOP); dot(XB + s(30), BOT)
    else:
        line((XS, TOP), (XA, TOP)); cap_h(d, s, XA, XB - s(10), TOP, accent, lw); line((XB - s(10), TOP), (XO, TOP))
        d.text(((XA + XB) // 2, TOP - s(42)), "C 0.1 µF", font=fl, fill=accent, anchor="md")
        line((XB + s(30), TOP), (XB + s(30), s(290))); resistor_v(d, s, XB + s(30), s(290), s(410), fg, lw); line((XB + s(30), s(410)), (XB + s(30), BOT))
        d.text((XB + s(5), s(350)), "R\n1 kΩ", font=fl, fill=fg, anchor="rm", align="right")
        dot(XB + s(30), TOP); dot(XB + s(30), BOT)
    line((XS, BOT), (XO, BOT))
    d.ellipse([XO - s(7), TOP - s(7), XO + s(7), TOP + s(7)], outline=fg, width=3)
    d.ellipse([XO - s(7), BOT - s(7), XO + s(7), BOT + s(7)], outline=fg, width=3)
    d.text((XO + s(12), (TOP + BOT) // 2), "Vout", font=fl, fill=accent, anchor="lm")
    probe(d, s, XS + s(50), TOP, meter_c, "CH1"); probe(d, s, XO - s(30), TOP, meter_c, "CH2")
    d.text((XS - s(10), s(540)), "Func. gen 10 Vpp", font=font(s(18), "Medium"), fill=meter_c, anchor="lm")
    ttl = "LOW-PASS (Vout across C)" if kind == "lp" else "HIGH-PASS (Vout across R)"
    d.text((ox + s(260), s(110)), ttl, font=font(s(24), "Bold"), fill=accent, anchor="mm")


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter_c=(88, 166, 255), label=True, mode="both"):
    W0 = 1100 if mode == "both" else 560
    W = int(W0 * scale); H = int(600 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(4))
    if mode in ("both", "lp"): one(d, s, s(20), "lp", fg, accent, meter_c, lw)
    if mode in ("both", "hp"): one(d, s, s(560) if mode == "both" else s(20), "hp", fg, accent, meter_c, lw)
    if mode == "both":
        d.line([(s(550), s(90)), (s(550), s(560))], fill=(90, 100, 120), width=2)
    if label:
        d.text((s(20), s(20)), "fc = 1 / (2π R C) = 1.59 kHz", font=font(s(32), "Bold"), fill=accent)
    img.save(path)
    return img


def _style(ax, fg, bg):
    ax.set_facecolor(bg); ax.tick_params(colors=fg, which="both")
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
    for sp in ["left", "bottom"]: ax.spines[sp].set_color(fg)
    ax.grid(alpha=0.15, color=fg, which="both")


def graph(path, dark=True, size=(12, 5.2)):
    fg, bg, c1, c2, c3, sh = (("#E6ECF5", "#0F1724", "#FFC43D", "#58A6FF", "#50DC8C", "#FF6B6B") if dark
                              else ("#1A2233", "white", "#D9480F", "#1F6FD1", "#1E8E4E", "#C92A2A"))
    vert = size[1] > size[0]
    fig, (a1, a2) = plt.subplots(2 if vert else 1, 1 if vert else 2, figsize=size, dpi=150); fig.patch.set_facecolor(bg)
    fs = 9 if vert else 10.5
    f = np.logspace(1.5, 4.6, 300)
    a1.semilogx(f, [db(lp(x)) for x in f], color=c2, lw=2, label="Low-pass (theory)")
    a1.semilogx(f, [db(hp(x)) for x in f], color=sh, lw=2, label="High-pass (theory)")
    a1.semilogx(FREQS, [r["db"] for r in TLP], "o", color=c2, ms=6)
    a1.semilogx(FREQS, [r["db"] for r in THP], "s", color=sh, ms=6, label="Sample readings")
    a1.axhline(-3, color=c1, ls="--", lw=1.4); a1.axvline(FC, color=c1, ls=":", lw=1.4)
    a1.text(FC * 1.08, -27, f"fc = {FC:.0f} Hz", color=c1, fontsize=fs)
    a1.text(40, -2.4, "−3 dB", color=c1, fontsize=fs)
    a1.set_ylim(-30, 3); a1.set_xlim(30, 4e4)
    a1.set_xlabel("Frequency (Hz, log)", color=fg, fontsize=fs + 1); a1.set_ylabel("Gain (dB)", color=fg, fontsize=fs + 1)
    a1.set_title("Bode plot: gain vs frequency", color=fg, fontsize=fs + 1.5, pad=12); _style(a1, fg, bg)
    a1.legend(loc="upper left", bbox_to_anchor=(0.0, 0.84), frameon=False, fontsize=fs - 0.5, labelcolor=fg)
    a2.semilogx(f, [ph_lp(x) for x in f], color=c2, lw=2, label="Low-pass")
    a2.semilogx(f, [ph_hp(x) for x in f], color=sh, lw=2, label="High-pass")
    a2.semilogx(FREQS, [r["ph"] for r in TLP], "o", color=c2, ms=6)
    a2.semilogx(FREQS, [r["ph"] for r in THP], "s", color=sh, ms=6)
    a2.axvline(FC, color=c1, ls=":", lw=1.4); a2.axhline(45, color=c3, ls="--", lw=1); a2.axhline(-45, color=c3, ls="--", lw=1)
    a2.text(40, 49, "+45°", color=c3, fontsize=fs); a2.text(40, -41, "−45°", color=c3, fontsize=fs)
    a2.set_ylim(-95, 95); a2.set_xlim(30, 4e4); a2.set_yticks([-90, -45, 0, 45, 90])
    a2.set_xlabel("Frequency (Hz, log)", color=fg, fontsize=fs + 1); a2.set_ylabel("Phase (°)", color=fg, fontsize=fs + 1)
    a2.set_title("Phase: fc pe ±45°", color=fg, fontsize=fs + 1.5, pad=12); _style(a2, fg, bg)
    a2.legend(loc="lower left", frameon=False, fontsize=fs, labelcolor=fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    for t in (TLP, THP):
        for r in t: print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
    print("FC", FC, "FCM", FCM, "TAU", TAU, "V_FC", V_FC, "PWM", PWM_FC, PWM_G, 20*math.log10(PWM_G), "wrong", FC_WRONG)
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c.png", bg=(15, 23, 36, 255)); graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
