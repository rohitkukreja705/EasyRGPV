from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- uA741 (typical datasheet values) on ±12 V supply
VCC = 12.0
A_OL = 200_000            # open-loop gain, typical 200 V/mV
RIN = 2e6                 # input resistance, typical 2 MΩ
IBIAS = 80e-9             # input bias current, typical 80 nA
SLEW = 0.5                # V/µs
GBW = 1e6                 # unity-gain bandwidth, Hz
VOS = 1e-3                # input offset voltage, typical 1 mV (sample chip)
VSAT_P, VSAT_N = 10.8, -10.5   # sample output swing with DMM load (±12 V supply)
PINS = [(1, "Offset null"), (2, "Inverting input (−)"), (3, "Non-inverting input (+)"), (4, "−VCC (−12 V)"),
        (5, "Offset null"), (6, "Output"), (7, "+VCC (+12 V)"), (8, "NC (no connection)")]

# ---- Part A: open-loop comparator, V− = Vref
VREF = 2.0
def opamp_out(vp, vn):
    v = A_OL * (vp - vn + VOS)
    return float(min(VSAT_P, max(VSAT_N, v)))
CMP_IN = [0.0, 1.0, 1.9, 1.99, 2.01, 2.1, 3.0, 4.0]
CMP = [dict(vin=v, vout=round(opamp_out(v, VREF), 2)) for v in CMP_IN]
SWING = VSAT_P - VSAT_N
VD_FULL = SWING / A_OL                    # input difference for full output swing
T_SLEW = SWING / SLEW                     # µs

# ---- Part B: non-inverting amplifier, Rf = 10k, R1 = 1k
RF, R1 = 10_000, 1_000
BETA = R1 / (R1 + RF)
G_IDEAL = 1 + RF / R1
G_REAL = A_OL / (1 + A_OL * BETA)
BW = GBW / G_IDEAL
def amp(vin):
    vo = (vin + VOS) * G_REAL
    return min(VSAT_P, max(VSAT_N, vo))
AMP_IN = [0.0, 0.1, 0.2, 0.4, 0.6, 0.8, 0.9, 1.0, 1.1]
AMP = []
for v in AMP_IN:
    vo = amp(v)
    AMP.append(dict(vin=v, vout=round(vo, 2), vneg=round(vo * BETA, 3), sat=vo >= VSAT_P - 1e-9,
                    gain=(round(vo / v, 2) if v else None)))
VIN_MAX = VSAT_P / G_IDEAL - VOS
G_MEAS = (AMP[5]["vout"] - AMP[2]["vout"]) / (AMP[5]["vin"] - AMP[2]["vin"])   # slope 0.2 → 0.8 V
VD_AT = AMP[5]["vout"] / A_OL                                                    # V+ − V− at Vin 0.8 (after offset)
I_RF = AMP[5]["vout"] / (RF + R1)                                               # feedback current at Vin 0.8
I_IN = IBIAS                                                                     # input bias current (typ)


def _selfcheck():
    assert G_IDEAL == 11 and abs(G_REAL - 10.9994) < 1e-4
    assert abs(BW - 90909) < 1
    for r in CMP: assert r["vout"] == (VSAT_P if r["vin"] > VREF - VOS else VSAT_N)
    assert abs(VD_FULL * 1e6 - 106.5) < 0.1 and abs(T_SLEW - 42.6) < 0.01
    assert abs(VIN_MAX - 0.981) < 0.001
    for r in AMP:
        if r["vin"] <= 0.9: assert not r["sat"] and abs(r["vout"] - 11 * (r["vin"] + VOS)) < 0.01 and abs(r["vneg"] - r["vin"]) <= 0.0015
        else: assert r["sat"] and r["vneg"] < r["vin"]       # golden rule fails in saturation
    assert abs(G_MEAS - 11.0) < 0.02 and VD_AT < 50e-6
    assert I_IN < 1e-6 < I_RF                                 # input current tiny vs feedback current
_selfcheck()


# ---------------- drawings
def opamp(d, s, L, y, color, lw, accent, top="+", bot="−", ptop="3", pbot="2"):
    """triangle pointing right; inputs at y∓45, output tip at L+170"""
    h, w = s(90), s(170)
    d.polygon([(L, y - h), (L, y + h), (L + w, y)], outline=color, width=lw)
    f = font(s(30), "Bold")
    d.text((L + s(18), y - s(45)), top, font=f, fill=accent, anchor="lm")
    d.text((L + s(18), y + s(45)), bot, font=f, fill=accent, anchor="lm")
    fp = font(s(15), "Medium")
    d.text((L - s(8), y - s(52)), ptop, font=fp, fill=color, anchor="rb")
    d.text((L - s(8), y + s(38)), pbot, font=fp, fill=color, anchor="rb")
    d.text((L + w + s(6), y - s(10)), "6", font=fp, fill=color, anchor="lb")
    # supply pins 7 / 4
    px = L + s(70); ey = h * (1 - 70 / 170)
    d.line([(px, y - ey), (px, y - s(118))], fill=color, width=lw)
    d.line([(px, y + ey), (px, y + s(118))], fill=color, width=lw)
    d.text((px + s(8), y - s(108)), "+12 V (7)", font=fp, fill=accent, anchor="lm")
    d.text((px + s(8), y + s(108)), "−12 V (4)", font=fp, fill=accent, anchor="lm")
    d.text((L + s(70), y), "741", font=font(s(20), "Bold"), fill=color, anchor="mm")


def resistor_h(d, s, x0, x1, y, color, lw):
    n = 6; w = (x1 - x0) / n
    pts = [(x0, y)] + [(x0 + w * (k + 0.5), y + (s(14) if k % 2 else -s(14))) for k in range(n)] + [(x1, y)]
    d.line(pts, fill=color, width=lw, joint="curve")


def resistor_v(d, s, x, y0, y1, color, lw):
    n = 6; h = (y1 - y0) / n
    pts = [(x, y0)] + [(x + (s(14) if k % 2 else -s(14)), y0 + h * (k + 0.5)) for k in range(n)] + [(x, y1)]
    d.line(pts, fill=color, width=lw, joint="curve")


def source_v(d, s, x, y, color, lw, lab, fg):
    r = s(30)
    d.ellipse([x - r, y - r, x + r, y + r], outline=color, width=lw)
    d.text((x, y - s(12)), "+", font=font(s(22), "Bold"), fill=color, anchor="mm")
    d.text((x, y + s(14)), "−", font=font(s(22), "Bold"), fill=color, anchor="mm")
    d.multiline_text((x + r + s(8), y), lab, font=font(s(16), "Bold"), fill=fg, anchor="lm")


def meter_v(d, s, x, y, color, lw):
    r = s(30)
    d.ellipse([x - r, y - r, x + r, y + r], outline=color, width=lw)
    d.text((x, y), "V", font=font(s(26), "Bold"), fill=color, anchor="mm")


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255), label=True):
    W0, H0 = 1100, 600
    W = int(W0 * scale); H = int(H0 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(5))
    def line(a, b, c=fg, w=lw): d.line([a, b], fill=c, width=w)
    def dot(x, y): d.ellipse([x - s(8), y - s(8), x + s(8), y + s(8)], fill=fg)
    Y, GND = s(250), s(540)
    # ---------- Part A: comparator
    L = s(200)
    opamp(d, s, L, Y, fg, lw, accent)
    VX, RX = s(50), s(130)
    source_v(d, s, VX, s(400), accent, lw, "", fg)
    d.multiline_text((VX - s(30), s(452)), "Vin\n0–4 V", font=font(s(16), "Bold"), fill=accent, anchor="la")
    line((VX, s(370)), (VX, Y - s(45))); line((VX, Y - s(45)), (L, Y - s(45)))
    source_v(d, s, RX, s(400), meter, lw, "", fg)
    d.multiline_text((RX + s(36), s(390)), "Vref\n2.0 V", font=font(s(16), "Bold"), fill=meter, anchor="la")
    line((RX, s(370)), (RX, Y + s(45))); line((RX, Y + s(45)), (L, Y + s(45)))
    line((VX, s(430)), (VX, GND)); line((RX, s(430)), (RX, GND))
    OX = s(440)
    line((L + s(170), Y), (OX, Y)); line((OX, Y), (OX, s(370)))
    meter_v(d, s, OX, s(400), meter, lw); line((OX, s(430)), (OX, GND))
    line((VX, GND), (OX, GND))
    d.text((OX + s(8), Y - s(8)), "Vout", font=font(s(17), "Bold"), fill=fg, anchor="lb")
    d.text((s(250), GND + s(14)), "A: Comparator (no feedback)", font=font(s(19), "Bold"), fill=accent, anchor="mt")
    d.line([(s(530), s(70)), (s(530), s(590))], fill=meter, width=max(2, lw - 3))
    # ---------- Part B: non-inverting amplifier
    ox = s(560)
    L = ox + s(170)
    opamp(d, s, L, Y, fg, lw, accent)
    SX = ox + s(50)
    source_v(d, s, SX, s(400), accent, lw, "", fg)
    d.multiline_text((SX - s(30), s(452)), "Vin\n0–1.1 V", font=font(s(16), "Bold"), fill=accent, anchor="la")
    line((SX, s(370)), (SX, Y - s(45))); line((SX, Y - s(45)), (L, Y - s(45)))
    line((SX, s(430)), (SX, GND))
    NX, NY = ox + s(130), s(430)
    line((L, Y + s(45)), (NX, Y + s(45))); line((NX, Y + s(45)), (NX, NY)); dot(NX, NY)
    resistor_v(d, s, NX, NY + s(10), s(510), fg, lw); line((NX, NY), (NX, NY + s(10))); line((NX, s(510)), (NX, GND))
    d.text((NX + s(24), s(470)), "R1 1 kΩ", font=font(s(18), "Bold"), fill=fg, anchor="lm")
    FX = ox + s(400)
    line((NX, NY), (ox + s(200), NY))
    resistor_h(d, s, ox + s(200), ox + s(330), NY, accent, lw)
    line((ox + s(330), NY), (FX, NY))
    d.text((ox + s(265), NY + s(22)), "Rf 10 kΩ", font=font(s(18), "Bold"), fill=accent, anchor="mt")
    line((L + s(170), Y), (FX, Y)); dot(FX, Y); line((FX, Y), (FX, NY))
    MX = ox + s(490)
    line((FX, Y), (MX, Y)); line((MX, Y), (MX, s(370)))
    meter_v(d, s, MX, s(400), meter, lw); line((MX, s(430)), (MX, GND))
    line((SX, GND), (MX, GND)); dot(NX, GND)
    d.text((MX - s(4), Y - s(8)), "Vout", font=font(s(17), "Bold"), fill=fg, anchor="rb")
    d.text((ox + s(270), GND + s(14)), "B: Non-inverting amp, gain 11", font=font(s(19), "Bold"), fill=accent, anchor="mt")
    if label:
        d.text((s(20), s(16)), "741 OP-AMP:  A = comparator,  B = feedback wala amplifier", font=font(s(30), "Bold"), fill=accent)
    img.save(path)
    return img


def draw_parts(d, s, x, y, fg=(230, 236, 245), accent=(255, 196, 61), lab=(88, 166, 255)):
    """741 DIP-8 pinout (top view)"""
    bx, by = x, y - s(150)
    bw, bh = s(200), s(300)
    d.rounded_rectangle([bx, by, bx + bw, by + bh], s(12), fill=(28, 30, 36), outline=(150, 160, 180), width=max(2, s(3)))
    d.pieslice([bx + bw // 2 - s(22), by - s(22), bx + bw // 2 + s(22), by + s(22)], 0, 180, fill=(70, 74, 84))
    d.ellipse([bx + s(22), by + s(30), bx + s(40), by + s(48)], fill=(90, 94, 104))
    d.text((bx + bw // 2, by + bh // 2 - s(16)), "UA741", font=font(s(26), "Bold"), fill=(225, 228, 235), anchor="mm")
    d.text((bx + bw // 2, by + bh // 2 + s(18)), "op-amp", font=font(s(18), "Medium"), fill=(170, 175, 190), anchor="mm")
    nm = {1: "Offset", 2: "IN −", 3: "IN +", 4: "−VCC", 5: "Offset", 6: "OUT", 7: "+VCC", 8: "NC"}
    f = font(s(18), "Bold")
    for k in range(4):
        py = by + s(48) + k * s(68)
        d.rectangle([bx - s(30), py - s(8), bx, py + s(8)], fill=(200, 200, 205))
        d.text((bx - s(38), py), f"{k + 1}  {nm[k + 1]}", font=f, fill=accent if k + 1 in (2, 3, 4) else fg, anchor="rm")
        p2 = 8 - k
        d.rectangle([bx + bw, py - s(8), bx + bw + s(30), py + s(8)], fill=(200, 200, 205))
        d.text((bx + bw + s(38), py), f"{nm[p2]}  {p2}", font=f, fill=accent if p2 in (6, 7) else fg, anchor="lm")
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
    x = np.linspace(0, 4, 4001)
    a1.plot(x, [opamp_out(v, VREF) for v in x], color=c1, lw=2.6)
    a1.plot([r["vin"] for r in CMP], [r["vout"] for r in CMP], "o", color=c2, ms=6, label="Sample readings")
    a1.axvline(VREF, color=fg, lw=1, ls=":"); a1.text(VREF + 0.08, -3, f"Vref = {VREF:.1f} V", color=fg, fontsize=fs)
    a1.axhline(0, color=fg, lw=0.8)
    a1.text(0.1, VSAT_P - 1.6, f"+Vsat = {VSAT_P:+.1f} V", color=c1, fontsize=fs)
    a1.text(2.15, VSAT_N + 0.9, f"−Vsat = {VSAT_N:.1f} V", color=c1, fontsize=fs)
    a1.set_xlim(0, 4.1); a1.set_ylim(-12.5, 12.5)
    a1.set_xlabel("Vin at (+) pin (V)", color=fg, fontsize=fs + 1); a1.set_ylabel("Vout (V)", color=fg, fontsize=fs + 1)
    a1.set_title("A: Comparator — beech ka raasta nahi", color=fg, fontsize=fs + 1.5, pad=12); _style(a1, fg, bg)
    a1.legend(loc="upper left", frameon=False, fontsize=fs, labelcolor=fg, bbox_to_anchor=(0, 0.88))
    x = np.linspace(0, 1.15, 500)
    a2.plot(x, 11 * x, color=fg, lw=1.2, ls="--", label="Ideal: 11 × Vin")
    a2.plot(x, [amp(v) for v in x], color=c3, lw=2.6, label="741 output")
    a2.plot([r["vin"] for r in AMP], [r["vout"] for r in AMP], "o", color=c2, ms=6, label="Sample readings")
    a2.axhline(VSAT_P, color=sh, lw=1, ls=":"); a2.text(0.02, VSAT_P + 0.35, f"Saturation {VSAT_P:.1f} V", color=sh, fontsize=fs)
    a2.axvline(VIN_MAX, color=sh, lw=1, ls=":"); a2.text(VIN_MAX - 0.02, 2, f"Vin max\n≈ {VIN_MAX:.2f} V", color=sh, fontsize=fs, ha="right")
    a2.set_xlim(0, 1.15); a2.set_ylim(0, 13.5)
    a2.set_xlabel("Vin (V)", color=fg, fontsize=fs + 1); a2.set_ylabel("Vout (V)", color=fg, fontsize=fs + 1)
    a2.set_title("B: Non-inverting — slope = gain 11", color=fg, fontsize=fs + 1.5, pad=12); _style(a2, fg, bg)
    a2.legend(loc="upper left", bbox_to_anchor=(0, 0.80), frameon=False, fontsize=fs, labelcolor=fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    for r in CMP: print(r)
    for r in AMP: print(r)
    print("G", G_IDEAL, round(G_REAL, 4), "BW", round(BW), "VDfull uV", round(VD_FULL * 1e6, 1), "Tslew us", round(T_SLEW, 1),
          "Vinmax", round(VIN_MAX, 3), "Gmeas", round(G_MEAS, 3), "VD uV", round(VD_AT * 1e6, 1), "Irf uA", round(I_RF * 1e6), "Iin uA", I_IN * 1e6)
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c.png", bg=(15, 23, 36, 255)); graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
    im = Image.new("RGB", (700, 460), (15, 23, 36)); draw_parts(ImageDraw.Draw(im), lambda v: v, 250, 200); im.save(f"{o}/t.png")
