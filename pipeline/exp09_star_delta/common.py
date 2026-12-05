from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- Balanced 3-phase resistive load: 3 identical rheostats, R = 300 ohm (2 A) per phase
#  Supply: 3-phase 400 V (line), 50 Hz, through a 3-phase variac. Line voltage set to 100..400 V.
#  Star  : V_L = sqrt(3) V_ph,  I_L = I_ph
#  Delta : V_L = V_ph,          I_L = sqrt(3) I_ph
#  Power (upf): P = sqrt(3) V_L I_L = 3 V_ph I_ph
R = 300.0
S3 = np.sqrt(3)
VL = [100, 200, 300, 400]
N = len(VL)

# small meter errors (fractions)
_e = {"sv": [0.004, -0.003, 0.002, -0.001], "si": [-0.006, 0.003, -0.002, 0.002],
      "dv": [0.0, 0.0, 0.0, 0.0], "dip": [0.005, -0.004, 0.002, -0.001], "dil": [-0.003, 0.004, -0.002, 0.002]}

# star (true values)
def star(vl): vph = vl / S3; iph = vph / R; return vph, iph, iph
def delta(vl): vph = vl; iph = vph / R; return vph, iph, S3 * iph

S_VPH = [round(star(v)[0] * (1 + e), 1) for v, e in zip(VL, _e["sv"])]
S_IL = [round(star(v)[2] * (1 + e), 3) for v, e in zip(VL, _e["si"])]
S_IPH = S_IL                                                  # same wire, same current
S_RV = [round(v / p, 3) for v, p in zip(VL, S_VPH)]           # V_L / V_ph
S_P = [round(S3 * v * i, 1) for v, i in zip(VL, S_IL)]        # W

D_VPH = [float(v) for v in VL]                                 # voltmeter across a phase = across two lines
D_IPH = [round(delta(v)[1] * (1 + e), 3) for v, e in zip(VL, _e["dip"])]
D_IL = [round(delta(v)[2] * (1 + e), 3) for v, e in zip(VL, _e["dil"])]
D_RI = [round(il / ip, 3) for il, ip in zip(D_IL, D_IPH)]     # I_L / I_ph
D_P = [round(S3 * v * i, 1) for v, i in zip(VL, D_IL)]

S_RV_AVG = round(sum(S_RV) / N, 3)
D_RI_AVG = round(sum(D_RI) / N, 3)
K = N - 1                                                      # worked example row (400 V)
P_STAR_T = 3 * (400 / S3) ** 2 / R                             # 533.3 W
P_DELTA_T = 3 * 400 ** 2 / R                                   # 1600 W


def _selfcheck():
    for k in range(N):
        assert abs(S_RV[k] - S3) < 0.015 and abs(D_RI[k] - S3) < 0.015, k
        assert abs(S_P[k] - 3 * S_VPH[k] * S_IPH[k]) / S_P[k] < 0.01
        assert abs(D_P[k] - 3 * D_VPH[k] * D_IPH[k]) / D_P[k] < 0.01
        assert D_IL[k] < 5 and D_IPH[k] < 2                   # meter / rheostat ratings
    assert abs(P_DELTA_T / P_STAR_T - 3) < 1e-9
    assert abs(S_P[K] - P_STAR_T) < 5 and abs(D_P[K] - P_DELTA_T) < 10
    assert abs(S_VPH[K] - 230.9) < 1
_selfcheck()


def _meter(d, s, c, r, letter, color, lw, fs=30):
    x, y = c
    d.ellipse([x - r, y - r, x + r, y + r], outline=color, width=lw)
    d.text((x, y), letter, font=font(s(fs), "Bold"), fill=color, anchor="mm")


def _res(d, a, b, color, lw, amp, vertical):
    (x0, y0), (x1, y1) = a, b
    n = 8; pts = [a]
    for k in range(1, n):
        t = k / n
        o = amp * (1 if k % 2 else -1)
        pts.append((x0 + o, y0 + (y1 - y0) * t) if vertical else (x0 + (x1 - x0) * t, y0 + o))
    pts.append(b)
    d.line(pts, fill=color, width=lw, joint="curve")


def _panel(d, ox, mode, s, fg, accent, meter, lw):
    """One 640x600 panel at x offset ox. mode: 'star' or 'delta'."""
    X = lambda v: ox + s(v)
    YR, YY, YB = s(175), s(345), s(515)
    r = s(30)
    def line(a, b, c=fg): d.line([a, b], fill=c, width=lw)
    def dot(x, y): d.ellipse([x - s(8), y - s(8), x + s(8), y + s(8)], fill=fg)
    for y, t in [(YR, "R"), (YY, "Y"), (YB, "B")]:
        d.text((X(22), y), t, font=font(s(30), "Bold"), fill=accent, anchor="mm")
    title = "STAR (Y)" if mode == "star" else "DELTA (Δ)"
    d.text((X(20), s(30)), title, font=font(s(34), "Bold"), fill=accent)
    d.text((X(20), s(74)), "3-φ, 400 V, 50 Hz (variac se)", font=font(s(20), "Medium"), fill=meter)
    # line ammeter in R line
    AX = s(130)
    line((X(45), YR), (X(130) - r, YR)); _meter(d, s, (X(130), YR), r, "A", meter, lw)
    d.text((X(130), YR - r - s(6)), "AL", font=font(s(22), "Bold"), fill=accent, anchor="mb")
    VX = 225  # line voltmeter between R and Y
    if mode == "star":
        RS, RE, NX = 360, 480, 560
        line((X(130) + r, YR), (X(RS), YR)); line((X(45), YY), (X(RS), YY)); line((X(45), YB), (X(RS), YB))
        for y, t in [(YR, "R1"), (YY, "R2"), (YB, "R3")]:
            _res(d, (X(RS), y), (X(RE), y), accent, lw, s(14), False)
            line((X(RE), y), (X(NX), y))
            d.text((X((RS + RE) // 2), y + s(22)), t, font=font(s(20), "Bold"), fill=fg, anchor="mt")
        line((X(NX), YR), (X(NX), YB))
        for y in (YR, YY, YB): dot(X(NX), y)
        d.text((X(NX) + s(14), YY), "N", font=font(s(28), "Bold"), fill=accent, anchor="lm")
        d.text((X(NX) - s(6), YB + s(30)), "star point", font=font(s(18), "Medium"), fill=fg, anchor="mt")
        # phase voltmeter across R1 (R node -> star point), drawn above
        PX = 330; TOP = s(110)
        dot(X(PX), YR); line((X(PX), YR), (X(PX), TOP)); line((X(PX), TOP), (X(445) - r, TOP))
        _meter(d, s, (X(445), TOP), r, "V", meter, lw); line((X(445) + r, TOP), (X(NX), TOP)); line((X(NX), TOP), (X(NX), YR))
        d.text((X(445) + r + s(4), TOP - r), "Vph", font=font(s(22), "Bold"), fill=accent, anchor="lb")
    else:
        A, Bx, C = 360, 470, 580
        line((X(130) + r, YR), (X(C), YR)); line((X(45), YY), (X(Bx), YY)); line((X(45), YB), (X(C), YB))
        # R-Y phase: phase ammeter + resistor
        dot(X(A), YR); line((X(A), YR), (X(A), s(228) - r)); _meter(d, s, (X(A), s(228)), r, "A", meter, lw)
        d.text((X(A) - r - s(6), s(228)), "Aph", font=font(s(22), "Bold"), fill=accent, anchor="rm")
        _res(d, (X(A), s(228) + r), (X(A), YY - s(8)), accent, lw, s(14), True); dot(X(A), YY)
        d.text((X(A) + s(20), s(298)), "R1", font=font(s(20), "Bold"), fill=fg, anchor="lm")
        # Y-B phase
        dot(X(Bx), YY); _res(d, (X(Bx), YY), (X(Bx), YB), accent, lw, s(14), True); dot(X(Bx), YB)
        d.text((X(Bx) + s(20), (YY + YB) // 2), "R2", font=font(s(20), "Bold"), fill=fg, anchor="lm")
        # B-R phase
        _res(d, (X(C), YR), (X(C), YB), accent, lw, s(14), True)
        d.text((X(C) + s(20), (YR + YB) // 2), "R3", font=font(s(20), "Bold"), fill=fg, anchor="lm")
    # line voltmeter R-Y
    dot(X(VX), YR); line((X(VX), YR), (X(VX), (YR + YY) // 2 - r))
    _meter(d, s, (X(VX), (YR + YY) // 2), r, "V", meter, lw)
    line((X(VX), (YR + YY) // 2 + r), (X(VX), YY)); dot(X(VX), YY)
    lab = "VL" if mode == "star" else "VL = Vph"
    d.text((X(VX) - r - s(6), (YR + YY) // 2), lab, font=font(s(22), "Bold"), fill=accent, anchor="rm")
    d.text((X(20), YB + s(34)), "R1 = R2 = R3 = 300 Ω (rheostat)", font=font(s(20), "Medium"), fill=meter)


def circuit(path, mode="both", fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255)):
    pw, H = 660, 600
    W = int((2 * pw + 20 if mode == "both" else pw) * scale); H = int(H * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(5))
    if mode in ("both", "star"): _panel(d, 0, "star", s, fg, accent, meter, lw)
    if mode == "both":
        d.line([(s(pw + 10), s(20)), (s(pw + 10), H - s(20))], fill=meter, width=max(2, s(2)))
        _panel(d, s(pw + 20), "delta", s, fg, accent, meter, lw)
    if mode == "delta": _panel(d, 0, "delta", s, fg, accent, meter, lw)
    img.save(path)
    return img


def graph(path, dark=True, size=(12, 5.4)):
    fg = "#E6ECF5" if dark else "#1A2233"
    bg = "#0F1724" if dark else "white"
    c1 = "#FFC43D" if dark else "#D9480F"
    c2 = "#58A6FF" if dark else "#1F6FD1"
    vert = size[1] > size[0]
    fig, (a1, a2) = plt.subplots(2 if vert else 1, 1 if vert else 2, figsize=size, dpi=150)
    fig.patch.set_facecolor(bg)
    x = np.array([0, 420])
    a1.plot(x, x, color=c2, lw=2, alpha=0.7)
    a1.plot(VL, D_VPH, "s", color=c2, ms=9, label="Delta: Vph = VL")
    a1.plot(x, x / S3, color=c1, lw=2, alpha=0.7)
    a1.plot(VL, S_VPH, "o", color=c1, ms=9, label="Star: Vph = VL / √3")
    a1.set_xlabel("Line voltage VL (V)", color=fg, fontsize=12); a1.set_ylabel("Phase voltage Vph (V)", color=fg, fontsize=12)
    a1.set_title("Voltage: line vs phase", color=fg, fontsize=13)
    a1.set_xlim(0, 420); a1.set_ylim(0, 430)
    xi = np.array([0, 1.45])
    a2.plot(xi, xi * S3, color=c2, lw=2, alpha=0.7)
    a2.plot(D_IPH, D_IL, "s", color=c2, ms=9, label="Delta: IL = √3 Iph")
    a2.plot(xi, xi, color=c1, lw=2, alpha=0.7)
    a2.plot(S_IPH, S_IL, "o", color=c1, ms=9, label="Star: IL = Iph")
    a2.set_xlabel("Phase current Iph (A)", color=fg, fontsize=12); a2.set_ylabel("Line current IL (A)", color=fg, fontsize=12)
    a2.set_title("Current: line vs phase", color=fg, fontsize=13)
    a2.set_xlim(0, 1.45); a2.set_ylim(0, 2.5)
    for ax in (a1, a2):
        ax.set_facecolor(bg); ax.tick_params(colors=fg)
        for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
        for sp in ["left", "bottom"]: ax.spines[sp].set_color(fg)
        ax.grid(alpha=0.15, color=fg)
        lg = ax.legend(loc="upper left", frameon=False, fontsize=11)
        for t in lg.get_texts(): t.set_color(fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print("STAR", VL, S_VPH, S_IL, S_RV, S_P, S_RV_AVG)
    print("DELTA", VL, D_VPH, D_IPH, D_IL, D_RI, D_P, D_RI_AVG)
    print("P", P_STAR_T, P_DELTA_T)
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c9.png", bg=(15, 23, 36, 255)); circuit(f"{o}/c9s.png", mode="star", bg=(15, 23, 36, 255))
    graph(f"{o}/g9.png"); graph(f"{o}/g9v.png", size=(6.6, 7.4))
