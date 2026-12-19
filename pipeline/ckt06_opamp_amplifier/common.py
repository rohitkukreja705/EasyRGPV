from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- uA741 on ±12 V, AC signal from function generator (1 kHz sine), output seen on CRO.
#  A: inverting   Rin = 10k (input -> pin 2), Rf = 47k (pin 6 -> pin 2), pin 3 -> GND      Av = -Rf/Rin
#  B: non-inverting  input -> pin 3, R1 = 10k (pin 2 -> GND), Rf = 47k (pin 6 -> pin 2)     Av = 1 + Rf/R1
VCC = 12.0
A0 = 200_000              # DC open-loop gain (typ.)
GBW = 1e6                 # unity-gain bandwidth (typ.)
FP = GBW / A0             # open-loop pole = 5 Hz
SLEW = 0.5e6              # V/s (0.5 V/µs)
VSAT = 10.5               # sample output swing with 10 k CRO/load, ±12 V supply
RIN, RF, R1 = 10e3, 47e3, 10e3            # nominal (5 % carbon film)
RIN_M, RF_M, R1_M = 9.96e3, 46.7e3, 9.93e3  # sample DMM readings
F_SIG = 1e3

G_INV_IDEAL = -RF / RIN                   # -4.7
G_NON_IDEAL = 1 + RF / R1                 # 5.7


def a_ol(f): return A0 / (1 + 1j * f / FP)


def g_inv(f=F_SIG, rin=RIN_M, rf=RF_M, rs=0.0):
    """closed-loop gain incl. finite A(f) and optional source resistance rs"""
    ri = rin + rs
    beta = ri / (ri + rf)
    return (-rf / ri) / (1 + 1 / (a_ol(f) * beta))


def g_non(f=F_SIG, r1=R1_M, rf=RF_M):
    beta = r1 / (r1 + rf)
    return (1 / beta) / (1 + 1 / (a_ol(f) * beta))


GI, GN = g_inv(), g_non()
GI_M, GN_M = abs(GI), abs(GN)             # 4.69, 5.70 at 1 kHz (DMM values; loop gain 175 -> error is only phase)
PH_I = np.degrees(np.angle(GI))           # ~ +179.7 (i.e. 180° phase shift)
PH_N = np.degrees(np.angle(GN))           # ~ -0.3
NOISE_GAIN = 1 + RF / RIN                 # same for both circuits = 5.7
BW = GBW / NOISE_GAIN                     # 175 kHz for BOTH circuits
VPP_MAX = 2 * VSAT                        # 21 Vpp clip level
VIN_CLIP_I = VPP_MAX / GI_M               # input pp where inverting starts clipping
VIN_CLIP_N = VPP_MAX / GN_M
FPBW_10 = SLEW / (2 * np.pi * 10.0)       # full-power bandwidth for 10 V peak ~ 7.96 kHz
I_IN_PK = 0.5 / RIN                       # 1 Vpp input -> 0.5 V peak -> 50 µA through Rin and Rf
VOUT_PK_IDEAL = -I_IN_PK * RF             # -2.35 V
G_RS10K = -RF / (RIN + 10e3)              # 10 k source resistance -> gain halves to -2.35
VDIFF_PK = 0.5 * GN_M / abs(a_ol(F_SIG))  # tiny V+ - V- at 1 kHz (mV level)

# ---- Observation table: Vin (pp) at 1 kHz, Vout (pp) on CRO
VIN_LIST = [0.5, 1.0, 2.0, 3.0, 4.0, 5.0]
def clip(v): return min(v, VPP_MAX)
TAB = []
for v in VIN_LIST:
    vi, vn = clip(GI_M * v), clip(GN_M * v)
    TAB.append(dict(vin=v, vi=round(vi, 2), vn=round(vn, 2), gi=round(vi / v, 2), gn=round(vn / v, 2),
                    ci=GI_M * v > VPP_MAX, cn=GN_M * v > VPP_MAX))
ROW1 = TAB[1]                              # 1 Vpp row used everywhere


def _selfcheck():
    assert abs(G_INV_IDEAL + 4.7) < 1e-12 and abs(G_NON_IDEAL - 5.7) < 1e-12
    assert 4.65 < GI_M < 4.72 and 5.65 < GN_M < 5.75
    assert abs(abs(PH_I) - 180) < 1 and abs(PH_N) < 1
    assert abs(BW - 175.4e3) < 200 and abs(FPBW_10 - 7958) < 2
    assert abs(I_IN_PK - 50e-6) < 1e-12 and abs(VOUT_PK_IDEAL + 2.35) < 1e-9
    assert abs(G_RS10K + 2.35) < 1e-9
    assert 3 < VIN_CLIP_N < 4 < VIN_CLIP_I < 5      # 4 Vpp: non-inv clips, inverting doesn't; 5 Vpp: both clip
    assert TAB[4]["cn"] and not TAB[4]["ci"] and TAB[5]["ci"]
    assert VDIFF_PK < 3e-3
    for n, m in ((RIN, RIN_M), (RF, RF_M), (R1, R1_M)): assert abs(m - n) <= 0.05 * n
_selfcheck()


# ---------------- drawings
def opamp(d, s, L, y, color, lw, accent, top="+", bot="−", ptop="3", pbot="2"):
    h, w = s(90), s(170)
    d.polygon([(L, y - h), (L, y + h), (L + w, y)], outline=color, width=lw)
    f = font(s(30), "Bold")
    d.text((L + s(18), y - s(45)), top, font=f, fill=accent, anchor="lm")
    d.text((L + s(18), y + s(45)), bot, font=f, fill=accent, anchor="lm")
    fp = font(s(15), "Medium")
    d.text((L - s(8), y - s(52)), ptop, font=fp, fill=color, anchor="rb")
    d.text((L - s(8), y + s(38)), pbot, font=fp, fill=color, anchor="rb")
    d.text((L + w + s(6), y - s(10)), "6", font=fp, fill=color, anchor="lb")
    px = L + s(70); ey = h * (1 - 70 / 170)
    d.line([(px, y + ey), (px, y + s(112))], fill=color, width=lw)
    d.text((px + s(8), y + s(104)), "−12 V (4)", font=fp, fill=accent, anchor="lm")
    d.line([(px, y - ey), (px, y - s(70))], fill=color, width=lw)
    d.text((px + s(8), y - s(64)), "+12 V (7)", font=fp, fill=accent, anchor="lm")
    d.text((L + s(70), y), "741", font=font(s(20), "Bold"), fill=color, anchor="mm")


def resistor_h(d, s, x0, x1, y, color, lw):
    n = 6; w = (x1 - x0) / n
    pts = [(x0, y)] + [(x0 + w * (k + 0.5), y + (s(14) if k % 2 else -s(14))) for k in range(n)] + [(x1, y)]
    d.line(pts, fill=color, width=lw, joint="curve")


def resistor_v(d, s, x, y0, y1, color, lw):
    n = 6; h = (y1 - y0) / n
    pts = [(x, y0)] + [(x + (s(14) if k % 2 else -s(14)), y0 + h * (k + 0.5)) for k in range(n)] + [(x, y1)]
    d.line(pts, fill=color, width=lw, joint="curve")


def sine_src(d, s, x, y, color, lw):
    r = s(30)
    d.ellipse([x - r, y - r, x + r, y + r], outline=color, width=lw)
    pts = [(x - s(18) + k * s(36) / 20, y - s(12) * np.sin(2 * np.pi * k / 20)) for k in range(21)]
    d.line(pts, fill=color, width=max(2, lw - 2))


def gnd(d, s, x, y, color, lw):
    for k, w in enumerate((22, 14, 6)):
        d.line([(x - s(w), y + s(k * 8)), (x + s(w), y + s(k * 8))], fill=color, width=max(2, lw - 1))


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255), label=True, mode="both"):
    W0, H0 = (1100, 620) if mode == "both" else (560, 620)
    W = int(W0 * scale); H = int(H0 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(5))
    red, green = (255, 90, 90), (80, 220, 140)
    def line(a, b, c=fg, w=lw): d.line([a, b], fill=c, width=w)
    def dot(x, y): d.ellipse([x - s(8), y - s(8), x + s(8), y + s(8)], fill=fg)
    Y, G = s(300), s(540)
    lab = font(s(18), "Bold")
    panels = ["inv", "non"] if mode == "both" else [mode]
    for i, p in enumerate(panels):
        ox = s(560) * i
        L = ox + s(200)
        VX = ox + s(50)
        sine_src(d, s, VX, s(440), accent, lw)
        d.multiline_text((VX + s(36), s(440)), "Vin\n1 Vpp\n1 kHz", font=font(s(15), "Bold"), fill=accent, anchor="lm")
        line((VX, s(470)), (VX, G))
        OX = ox + s(450)
        line((L + s(170), Y), (OX, Y)); dot(OX, Y)
        d.text((OX + s(10), Y - s(12)), "Vout", font=font(s(17), "Bold"), fill=fg, anchor="lb")
        d.text((OX + s(10), Y + s(12)), "→ CRO", font=font(s(15), "Bold"), fill=meter, anchor="lt")
        if p == "inv":
            opamp(d, s, L, Y, fg, lw, accent, top="−", bot="+", ptop="2", pbot="3")
            NX = ox + s(170)
            line((VX, s(410)), (VX, Y - s(45))); line((VX, Y - s(45)), (ox + s(68), Y - s(45)))
            resistor_h(d, s, ox + s(68), ox + s(150), Y - s(45), fg, lw)
            d.text((ox + s(109), Y - s(70)), "Rin 10k", font=lab, fill=fg, anchor="mb")
            line((ox + s(150), Y - s(45)), (L, Y - s(45))); dot(NX, Y - s(45))
            TY = s(115)
            line((NX, Y - s(45)), (NX, TY)); line((NX, TY), (ox + s(260), TY))
            resistor_h(d, s, ox + s(260), ox + s(360), TY, accent, lw)
            line((ox + s(360), TY), (OX, TY)); line((OX, TY), (OX, Y))
            d.text((ox + s(310), TY - s(22)), "Rf 47k", font=lab, fill=accent, anchor="mb")
            d.text((NX - s(10), Y - s(25)), "V− ≈ 0 V", font=font(s(14), "Bold"), fill=green, anchor="rt")
            line((L, Y + s(45)), (NX, Y + s(45))); line((NX, Y + s(45)), (NX, G)); dot(NX, G)
            line((VX, G), (OX + s(20), G))
            t = "A: Inverting  Av = −Rf/Rin = −4.7"
        else:
            opamp(d, s, L, Y, fg, lw, accent)
            line((VX, s(410)), (VX, Y - s(45))); line((VX, Y - s(45)), (L, Y - s(45)))
            NX = ox + s(150); NY = s(450)
            line((L, Y + s(45)), (NX, Y + s(45))); line((NX, Y + s(45)), (NX, NY)); dot(NX, NY)
            resistor_v(d, s, NX, NY + s(6), s(520), fg, lw); line((NX, s(520)), (NX, G)); dot(NX, G)
            d.text((NX + s(22), s(495)), "R1 10k", font=lab, fill=fg, anchor="lm")
            line((NX, NY), (ox + s(250), NY))
            resistor_h(d, s, ox + s(250), ox + s(360), NY, accent, lw)
            line((ox + s(360), NY), (OX, NY)); line((OX, NY), (OX, Y))
            d.text((ox + s(305), NY + s(22)), "Rf 47k", font=lab, fill=accent, anchor="mt")
            line((VX, G), (OX + s(20), G))
            t = "B: Non-inverting  Av = 1 + Rf/R1 = 5.7"
        gnd(d, s, OX + s(20), G, fg, lw)
        d.text((ox + s(260), G + s(36)), t, font=font(s(19), "Bold"), fill=accent, anchor="mt")
    if mode == "both":
        d.line([(s(548), s(90)), (s(548), s(600))], fill=meter, width=max(2, lw - 3))
    if label:
        d.text((s(20), s(16)), "741 AMPLIFIER: Inverting (−4.7)  vs  Non-inverting (5.7)", font=font(s(30), "Bold"), fill=accent)
    img.save(path)
    return img


def _style(ax, fg, bg):
    ax.set_facecolor(bg); ax.tick_params(colors=fg)
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
    for sp in ["left", "bottom"]: ax.spines[sp].set_color(fg)
    ax.grid(alpha=0.15, color=fg)


def graph(path, dark=True, size=(12, 5.2)):
    fg, bg, c1, c2, c3 = (("#E6ECF5", "#0F1724", "#FFC43D", "#58A6FF", "#FF6B6B") if dark
                          else ("#1A2233", "white", "#D9480F", "#1F6FD1", "#C92A2A"))
    vert = size[1] > size[0]
    fig, (a1, a2) = plt.subplots(2 if vert else 1, 1 if vert else 2, figsize=size, dpi=150); fig.patch.set_facecolor(bg)
    fs = 9 if vert else 10.5
    t = np.linspace(0, 2e-3, 2001)
    vin = 0.5 * np.sin(2 * np.pi * F_SIG * t)
    vi = GI_M * 0.5 * np.sin(2 * np.pi * F_SIG * t + np.radians(PH_I))
    vn = GN_M * 0.5 * np.sin(2 * np.pi * F_SIG * t + np.radians(PH_N))
    a1.plot(t * 1e3, vn, color=c2, lw=2.2, label=f"Non-inv out {ROW1['vn']:.2f} Vpp (same phase)")
    a1.plot(t * 1e3, vi, color=c3, lw=2.2, label=f"Inverting out {ROW1['vi']:.2f} Vpp (180°)")
    a1.plot(t * 1e3, vin, color=c1, lw=2.4, label="Input 1 Vpp")
    a1.set_xlim(0, 2); a1.set_ylim(-4.2, 5.2)
    a1.set_xlabel("Time (ms)   [1 kHz]", color=fg, fontsize=fs + 1); a1.set_ylabel("Voltage (V)", color=fg, fontsize=fs + 1)
    a1.set_title("CRO: input vs dono outputs", color=fg, fontsize=fs + 1.5, pad=12); _style(a1, fg, bg)
    a1.legend(loc="upper right", frameon=False, fontsize=fs - 2, labelcolor=fg, ncol=1)
    x = np.linspace(0, 5.5, 300)
    a2.plot(x, np.minimum(GN_M * x, VPP_MAX), color=c2, lw=2.2, label="Non-inverting (5.7×)")
    a2.plot(x, np.minimum(GI_M * x, VPP_MAX), color=c3, lw=2.2, label="Inverting (4.7×)")
    a2.plot([q["vin"] for q in TAB], [q["vn"] for q in TAB], "o", color=c2, ms=7)
    a2.plot([q["vin"] for q in TAB], [q["vi"] for q in TAB], "s", color=c3, ms=7, label="Sample readings")
    a2.axhline(VPP_MAX, color=c1, ls=":", lw=1.3)
    a2.text(0.2, VPP_MAX + 0.6, f"Clipping {VPP_MAX:.0f} Vpp (±{VSAT} V)", color=c1, fontsize=fs - 1)
    a2.set_xlim(0, 5.5); a2.set_ylim(0, 25)
    a2.set_xlabel("Vin (Vpp)", color=fg, fontsize=fs + 1); a2.set_ylabel("Vout (Vpp)", color=fg, fontsize=fs + 1)
    a2.set_title("Seedhi line, phir 21 Vpp pe flat", color=fg, fontsize=fs + 1.5, pad=12); _style(a2, fg, bg)
    a2.legend(loc="lower right", frameon=False, fontsize=fs - 1, labelcolor=fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print("GI", GI, GI_M, PH_I, "GN", GN, GN_M, PH_N)
    print("BW", BW, "FPBW", FPBW_10, "clip in", VIN_CLIP_I, VIN_CLIP_N, "Ipk", I_IN_PK, VOUT_PK_IDEAL, "Rs10k", G_RS10K, "vd", VDIFF_PK)
    for q in TAB: print(q)
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c.png", bg=(15, 23, 36, 255)); graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
