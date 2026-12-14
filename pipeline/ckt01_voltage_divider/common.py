from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- circuit: DC supply — mA — R1 — (Vout node) — R2 — GND ; voltmeter across R2 ; optional RL across R2
R1, R2 = 10e3, 4.7e3                 # nominal (colour code)
R1M, R2M = 9.96e3, 4.71e3            # sample multimeter readings of the same resistors (inside ±5 %)
K = R2 / (R1 + R2)                   # nominal divider ratio
KM = R2M / (R1M + R2M)
def vout(vin, r1=R1, r2=R2, rl=None):
    r2e = r2 if rl is None else r2 * rl / (r2 + rl)
    return vin * r2e / (r1 + r2e)

# Table 1: vary Vin, no load
VINS = [2, 4, 6, 8, 10, 12]
T1 = []
for v in VINS:
    vm = vout(v, R1M, R2M); vt = vout(v)
    T1.append(dict(vin=v, i=v / (R1M + R2M) * 1e3, v1=v * R1M / (R1M + R2M), vout=vm, vth=vt, err=(vm - vt) / vt * 100, ratio=vm / v))

RTH = R1 * R2 / (R1 + R2)
# Table 2: loading effect, Vin = 12 V
VL = 12.0
RLS = [None, 1e6, 100e3, 47e3, 10e3, 4.7e3, 1e3]
def rl_txt(r): return "Open" if r is None else (f"{r / 1e6:g} MΩ" if r >= 1e6 else f"{r / 1e3:g} kΩ")
V_NL = vout(VL)
T2 = []
for rl in RLS:
    v = vout(VL, rl=rl); vm = vout(VL, R1M, R2M, rl)
    T2.append(dict(rl=rl, name=rl_txt(rl), vout=v, vmeas=vm, drop=(V_NL - v) / V_NL * 100))

# Design example: 12.6 V battery → Arduino A0 (must stay < 5 V)
VBAT = 12.6
V_BAT_A0 = vout(VBAT)
ADC_BAT = round(V_BAT_A0 / 5 * 1023)
P_R1 = (VL * R1 / (R1 + R2)) ** 2 / R1          # power in R1 at 12 V
P_R2 = V_NL ** 2 / R2
I_NL = VL / (R1 + R2)
# 10x rule: RL = 10 × R2
V_10X = vout(VL, rl=10 * R2); DROP_10X = (V_NL - V_10X) / V_NL * 100


def _selfcheck():
    assert abs(K - 0.3197) < 1e-4
    assert abs(V_NL - 3.837) < 1e-3
    assert all(abs(r["err"]) < 1.0 for r in T1)
    assert all(T2[k]["vout"] > T2[k + 1]["vout"] for k in range(len(T2) - 1))
    v10 = [r for r in T2 if r["rl"] == 10e3][0]["vout"]
    assert abs(v10 - 12 * (R2 * 10e3 / (R2 + 10e3)) / (R1 + R2 * 10e3 / (R2 + 10e3))) < 1e-9
    assert V_BAT_A0 < 5.0 and 2.9 < v10 < 2.92
    # Thevenin cross-check: Vth × RL / (Rth + RL) must equal loaded divider
    for r in T2[1:]:
        assert abs(V_NL * r["rl"] / (RTH + r["rl"]) - r["vout"]) < 1e-9
        assert abs(r["drop"] - RTH / (RTH + r["rl"]) * 100) < 1e-9
_selfcheck()


# ---------------- drawings
def resistor_v(d, s, x, y0, y1, color, lw):
    n = 6; h = (y1 - y0) / n
    pts = [(x, y0)] + [(x + (s(14) if k % 2 else -s(14)), y0 + h * (k + 0.5)) for k in range(n)] + [(x, y1)]
    d.line(pts, fill=color, width=lw, joint="curve")


def battery(d, s, x, ytop, ybot, color, accent, lw):
    ym = (ytop + ybot) // 2
    d.line([(x, ytop), (x, ym - s(14))], fill=color, width=lw)
    d.line([(x, ym + s(14)), (x, ybot)], fill=color, width=lw)
    d.line([(x - s(32), ym - s(14)), (x + s(32), ym - s(14))], fill=accent, width=lw)
    d.line([(x - s(16), ym + s(14)), (x + s(16), ym + s(14))], fill=accent, width=lw + 3)
    d.text((x + s(38), ym - s(28)), "+", font=font(s(24), "Bold"), fill=accent, anchor="lm")


def meter(d, s, x, y, color, lw, txt="V"):
    r = s(30)
    d.ellipse([x - r, y - r, x + r, y + r], outline=color, width=lw)
    d.text((x, y), txt, font=font(s(24), "Bold"), fill=color, anchor="mm")


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter_c=(88, 166, 255), label=True):
    W0, H0 = 1100, 600
    W = int(W0 * scale); H = int(H0 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(4))
    def line(a, b, c=fg, w=lw): d.line([a, b], fill=c, width=w)
    def dot(x, y, c=fg): d.ellipse([x - s(8), y - s(8), x + s(8), y + s(8)], fill=c)
    fl = font(s(22), "Bold"); fm = font(s(18), "Medium")
    TOP, BOT, XS, XR, XV, XL = s(120), s(540), s(130), s(480), s(700), s(930)
    NODE = s(330)
    # supply
    line((XS, TOP), (XS, s(270))); battery(d, s, XS, s(270), s(390), fg, accent, lw); line((XS, s(390)), (XS, BOT))
    d.text((XS - s(50), s(330)), "Vin\n0–12 V", font=fl, fill=accent, anchor="rm", align="right")
    # top wire with ammeter
    line((XS, TOP), (s(270), TOP)); meter(d, s, s(300), TOP, meter_c, lw, "mA"); line((s(330), TOP), (XR, TOP))
    # R1, node, R2
    line((XR, TOP), (XR, s(150))); resistor_v(d, s, XR, s(150), s(300), fg, lw); line((XR, s(300)), (XR, NODE))
    d.text((XR + s(30), s(225)), "R1\n10 kΩ", font=fl, fill=fg, anchor="lm")
    line((XR, NODE), (XR, s(360))); resistor_v(d, s, XR, s(360), s(510), fg, lw); line((XR, s(510)), (XR, BOT))
    d.text((XR + s(30), s(435)), "R2\n4.7 kΩ", font=fl, fill=fg, anchor="lm")
    dot(XR, NODE)
    d.text((XR - s(22), NODE), "Vout", font=fl, fill=accent, anchor="rm")
    line((XS, BOT), (XL, BOT))
    # voltmeter across R2
    line((XR, NODE), (XL, NODE)); dot(XV, NODE); dot(XV, BOT)
    line((XV, NODE), (XV, s(405))); meter(d, s, XV, s(435), meter_c, lw, "V"); line((XV, s(465)), (XV, BOT))
    d.text((XV + s(40), s(435)), "DMM\n10 MΩ", font=fm, fill=meter_c, anchor="lm")
    # optional load with switch
    d.line([(XL, NODE), (XL, s(360))], fill=fg, width=lw)
    d.ellipse([XL - s(6), s(360) - s(6), XL + s(6), s(360) + s(6)], outline=fg, width=3)
    d.line([(XL, s(360)), (XL + s(34), s(392))], fill=fg, width=lw)
    d.ellipse([XL - s(6), s(400) - s(6), XL + s(6), s(400) + s(6)], outline=fg, width=3)
    d.text((XL + s(44), s(380)), "S", font=fl, fill=fg, anchor="lm")
    line((XL, s(406)), (XL, s(420))); resistor_v(d, s, XL, s(420), s(510), accent, lw); line((XL, s(510)), (XL, BOT))
    d.text((XL + s(30), s(465)), "RL\n(load)", font=fl, fill=accent, anchor="lm")
    if label:
        d.text((s(20), s(20)), "Vout = Vin × R2 / (R1 + R2)", font=font(s(32), "Bold"), fill=accent)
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
    x = np.linspace(0, 12.5, 50)
    a1.plot(x, x * K, "--", color=c2, lw=1.8, label=f"Theory: slope {K:.3f}")
    a1.plot([r["vin"] for r in T1], [r["vout"] for r in T1], "o", color=c1, ms=8, label="Sample readings")
    for r in T1[1::2]:
        a1.annotate(f"{r['vout']:.2f} V", (r["vin"], r["vout"]), textcoords="offset points", xytext=(-14, 10), color=fg, fontsize=fs)
    a1.set_xlim(0, 13); a1.set_ylim(0, 4.6)
    a1.set_xlabel("Vin (V)", color=fg, fontsize=fs + 1); a1.set_ylabel("Vout (V)", color=fg, fontsize=fs + 1)
    a1.set_title("Bina load: Vout ∝ Vin (seedhi line)", color=fg, fontsize=fs + 1.5, pad=12); _style(a1, fg, bg)
    a1.legend(loc="upper left", frameon=False, fontsize=fs, labelcolor=fg)
    rl = np.logspace(2.7, 6.3, 200)
    a2.semilogx(rl, [vout(VL, rl=v) for v in rl], color=sh, lw=2.4, label="Load ke saath")
    a2.axhline(V_NL, color=c3, ls="--", lw=1.6, label=f"Bina load {V_NL:.2f} V")
    pts = [r for r in T2 if r["rl"]]
    a2.semilogx([r["rl"] for r in pts], [r["vout"] for r in pts], "o", color=sh, ms=7)
    for r in pts:
        a2.annotate(f"{r['vout']:.2f}", (r["rl"], r["vout"]), textcoords="offset points", xytext=(6, -14), color=fg, fontsize=fs)
    a2.axvline(10 * R2, color=c1, ls=":", lw=1.5); a2.text(10 * R2 * 1.08, 0.6, "RL = 10 × R2", color=c1, fontsize=fs)
    from matplotlib.ticker import FuncFormatter
    a2.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v / 1e3:g}k" if v < 1e6 else f"{v / 1e6:g}M"))
    a2.set_ylim(0, 4.6)
    a2.set_xlabel("Load RL (Ω, log)", color=fg, fontsize=fs + 1); a2.set_ylabel("Vout (V) @ Vin = 12 V", color=fg, fontsize=fs + 1)
    a2.set_title("Load chhota → Vout girta hai (loading)", color=fg, fontsize=fs + 1.5, pad=12); _style(a2, fg, bg)
    a2.legend(loc="lower right", frameon=False, fontsize=fs, labelcolor=fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    for t in (T1, T2):
        for r in t: print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
    print("K", K, "KM", KM, "V_NL", V_NL, "bat", V_BAT_A0, ADC_BAT, "P", P_R1, P_R2, "I", I_NL, "10x", V_10X, DROP_10X, "Rth", RTH)
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c.png", bg=(15, 23, 36, 255)); graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
