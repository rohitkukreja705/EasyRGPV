from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- circuit: 1-phase AC mains -> variac (set 100 V) -> wattmeter CC + ammeter -> R (rheostat)
#      -> choke coil (L with its own resistance r) -> C (capacitor bank) ; voltmeters across V, R, coil, C
V = 100.0                          # V rms (variac output)
FREQ = 50.0                        # Hz
R = 100.0                          # ohm, rheostat
L = 0.4                            # H, choke coil
RC = 20.0                          # ohm, coil's own resistance r
CS = [10, 15, 20, 25, 30, 40, 50]  # uF, capacitor bank steps
N = len(CS)
W0 = 2 * np.pi * FREQ
XL = W0 * L


def xc(c): return 1 / (W0 * c * 1e-6)
def zc(c): return complex(R + RC, XL - xc(c))       # total impedance (complex)
def cur(c): return V / abs(zc(c))
def vr(c): return cur(c) * R
def vcoil(c): return cur(c) * abs(complex(RC, XL))
def vcap(c): return cur(c) * xc(c)
def pw(c): return cur(c) ** 2 * (R + RC)
def pf(c): return (R + RC) / abs(zc(c))
def kind(c): return "lag" if XL > xc(c) else "lead"

C_RES = 1 / (W0 ** 2 * L) * 1e6                    # uF, resonance
# phasor check: V = I*Z exactly, and wattmeter = V I cos(phi)
for c in CS:
    I = V / zc(c)
    assert abs(abs(I * (R + RC) + I * 1j * XL - I * 1j * xc(c)) - V) < 1e-9
    assert abs(pw(c) - V * cur(c) * pf(c)) < 1e-9

# ---- sample "measured" readings (small meter errors), derived values computed from them
_e = {"v": [0.002, -0.001, 0.0, 0.001, -0.002, 0.001, 0.0],
      "i": [-0.002, 0.001, 0.002, -0.001, 0.0, 0.002, -0.001],
      "r": [0.003, -0.002, 0.001, 0.0, 0.002, -0.001, 0.002],
      "l": [-0.002, 0.002, -0.001, 0.001, 0.0, 0.0, 0.001],
      "c": [0.001, 0.0, -0.002, 0.002, 0.001, -0.001, 0.0],
      "w": [-0.003, 0.002, 0.001, -0.002, 0.002, 0.0, -0.001]}
V_M = [round(V * (1 + e), 1) for e in _e["v"]]
I_M = [round(cur(c) * (1 + e), 3) for c, e in zip(CS, _e["i"])]
VR_M = [round(vr(c) * (1 + e), 1) for c, e in zip(CS, _e["r"])]
VL_M = [round(vcoil(c) * (1 + e), 1) for c, e in zip(CS, _e["l"])]
VC_M = [round(vcap(c) * (1 + e), 1) for c, e in zip(CS, _e["c"])]
W_M = [round(pw(c) * (1 + e), 1) for c, e in zip(CS, _e["w"])]
Z_M = [round(v / i, 1) for v, i in zip(V_M, I_M)]
PF_M = [round(w / (v * i), 3) for w, v, i in zip(W_M, V_M, I_M)]
KIND = [kind(c) for c in CS]
Z_T = [abs(zc(c)) for c in CS]
PF_T = [pf(c) for c in CS]

# ---- worked example: C = 40 uF (lagging), everything from measured readings
K = CS.index(40)
E_V, E_I, E_VR, E_VL, E_VC, E_W = V_M[K], I_M[K], VR_M[K], VL_M[K], VC_M[K], W_M[K]
E_Z = round(E_V / E_I, 1)
E_PF = round(E_W / (E_V * E_I), 3)
E_PHI = round(np.degrees(np.arccos(E_W / (E_V * E_I))), 1)
E_R = round(E_VR / E_I, 1)                          # rheostat R from VR / I
E_RT = round(E_W / E_I ** 2, 1)                     # total R = W / I^2
E_r = round(E_W / E_I ** 2 - E_VR / E_I, 1)         # coil resistance
E_ZCOIL = round(E_VL / E_I, 1)
E_XL = round(np.sqrt((E_VL / E_I) ** 2 - (E_W / E_I ** 2 - E_VR / E_I) ** 2), 1)
E_L = round(np.sqrt((E_VL / E_I) ** 2 - (E_W / E_I ** 2 - E_VR / E_I) ** 2) / W0, 3)
E_XC = round(E_VC / E_I, 1)
E_C = round(1 / (W0 * E_VC / E_I) * 1e6, 1)
E_SUM = round(E_VR + E_VL + E_VC, 1)                 # arithmetic sum (wrong way)
# theory for the same C
T_Z = round(abs(zc(40)), 1); T_I = round(cur(40), 3); T_PF = round(pf(40), 3); T_XC = round(xc(40), 1); T_XL = round(XL, 1)
KR = CS.index(25)                                    # nearest resonance


def _selfcheck():
    for k in range(N):
        assert abs(Z_M[k] - Z_T[k]) / Z_T[k] < 0.01, k
        assert abs(PF_M[k] - PF_T[k]) < 0.01 and PF_M[k] <= 1.0, k
        assert I_M[k] < 1.0                           # 0-1 A ammeter
        assert VL_M[k] < 300 and VC_M[k] < 300       # 0-300 V voltmeters
    assert abs(E_L - L) < 0.01 and abs(E_C - 40) < 0.5 and abs(E_r - RC) < 2 and abs(E_R - R) < 1
    assert int(np.argmax(I_M)) == KR and abs(C_RES - 25) < 1
    assert VL_M[KR] > V_M[KR] and VC_M[KR] > V_M[KR]  # coil & cap voltage above supply near resonance
_selfcheck()


def _zig(d, a, b, n=6, amp=18, fill=None, width=5, vertical=False):
    (x0, y0), (x1, y1) = a, b
    pts = [a]
    for k in range(1, n * 2):
        if vertical:
            y = y0 + (y1 - y0) * k / (n * 2); pts.append((x0 + (-amp if k % 2 else amp), y))
        else:
            x = x0 + (x1 - x0) * k / (n * 2); pts.append((x, y0 + (-amp if k % 2 else amp)))
    pts.append(b)
    d.line(pts, fill=fill, width=width, joint="curve")


def _meter(d, s, c, r, letter, color, lw, fs=34):
    x, y = c
    d.ellipse([x - r, y - r, x + r, y + r], outline=color, width=lw)
    d.text((x, y), letter, font=font(s(fs), "Bold"), fill=color, anchor="mm")


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255)):
    W, H = int(1060 * scale), int(640 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(5))
    T, B = s(330), s(590)
    SX = s(130)                   # AC source column
    r = s(36)

    def line(a, b, c=fg): d.line([a, b], fill=c, width=lw)
    def dot(x, y): d.ellipse([x - s(8), y - s(8), x + s(8), y + s(8)], fill=fg)

    # AC source (variac output)
    cy = (T + B) // 2
    d.ellipse([SX - s(44), cy - s(44), SX + s(44), cy + s(44)], outline=fg, width=lw)
    xs = np.linspace(-s(26), s(26), 40)
    d.line([(SX + x, cy - s(16) * np.sin(x / s(26) * np.pi)) for x in xs], fill=accent, width=max(2, lw - 1))
    line((SX, T), (SX, cy - s(44))); line((SX, cy + s(44)), (SX, B))
    d.multiline_text((SX - s(54), cy), "Variac\n100 V\n50 Hz", font=font(s(21)), fill=fg, anchor="rm", align="right")
    # wattmeter (CC in series), ammeter
    WX, AX = s(300), s(395)
    line((SX, T), (WX - r, T)); _meter(d, s, (WX, T), r, "W", meter, lw); line((WX + r, T), (AX - r, T))
    _meter(d, s, (AX, T), r, "A", meter, lw)
    d.text((AX, T + s(48)), "I →", font=font(s(24), "Bold"), fill=accent, anchor="mt")
    # wattmeter pressure coil across supply (dashed)
    for k in range(0, 14, 2):
        y0 = T + r + (B - T - r) * k / 14; y1 = T + r + (B - T - r) * (k + 1) / 14
        d.line([(WX, y0), (WX, y1)], fill=meter, width=max(2, lw - 2))
    dot(WX, B)
    # supply voltmeter at x=150 across top/bottom
    VX = s(215)
    dot(VX, T); line((VX, T), (VX, cy - r)); _meter(d, s, (VX, cy), r, "V", meter, lw); line((VX, cy + r), (VX, B)); dot(VX, B)
    # R (rheostat), coil, C on the top wire
    R0, R1 = s(465), s(575); L0, L1 = s(635), s(785); C0 = s(875)
    line((AX + r, T), (R0, T))
    _zig(d, (R0, T), (R1, T), fill=accent, width=lw, amp=s(16))
    d.line([(R0 + s(5), T + s(38)), (R1 - s(10), T - s(36))], fill=accent, width=max(2, lw - 1))
    d.polygon([(R1, T - s(46)), (R1 - s(26), T - s(38)), (R1 - s(10), T - s(20))], fill=accent)
    line((R1, T), (L0, T))
    n = 4; bw = (L1 - L0) / n
    for k in range(n):
        d.arc([L0 + k * bw, T - bw / 2 - s(4), L0 + (k + 1) * bw, T + bw / 2 - s(4)], 180, 360, fill=accent, width=lw)
    line((L1, T), (C0 - s(12), T))
    d.line([(C0 - s(12), T - s(38)), (C0 - s(12), T + s(38))], fill=accent, width=lw + 1)
    d.line([(C0 + s(12), T - s(38)), (C0 + s(12), T + s(38))], fill=accent, width=lw + 1)
    RX = s(1010)
    line((C0 + s(12), T), (RX, T)); line((RX, T), (RX, B)); line((SX, B), (RX, B))
    d.text(((R0 + R1) // 2, T + s(44)), "R = 100 Ω", font=font(s(22), "Bold"), fill=accent, anchor="mt")
    d.multiline_text(((L0 + L1) // 2, T + s(30)), "Choke coil\nL, r", font=font(s(22), "Bold"), fill=accent, anchor="ma", align="center")
    d.multiline_text((C0, T + s(48)), "C\n(bank)", font=font(s(22), "Bold"), fill=accent, anchor="ma", align="center")
    # element voltmeters above
    TOPY = s(170)
    for (a, b, nm) in [(R0 - s(20), R1 + s(20), "VR"), (L0 - s(20), L1 + s(20), "VL"), (C0 - s(45), C0 + s(45), "VC")]:
        mx = (a + b) // 2
        dot(a, T); dot(b, T)
        line((a, T), (a, TOPY)); line((b, T), (b, TOPY))
        line((a, TOPY), (mx - r, TOPY)); line((mx + r, TOPY), (b, TOPY))
        _meter(d, s, (mx, TOPY), r, "V", meter, lw)
        d.text((mx, TOPY - s(46)), nm, font=font(s(26), "Bold"), fill=accent, anchor="mb")
    d.text((s(30), s(40)), "1-φ AC mains → Variac", font=font(s(24), "Medium"), fill=meter)
    d.text((s(30), s(76)), "W: CC series, PC across supply", font=font(s(22), "Medium"), fill=meter)
    img.save(path)
    return img


def graph(path, dark=True, size=(12, 5.4)):
    fg = "#E6ECF5" if dark else "#1A2233"
    bg = "#0F1724" if dark else "white"
    c1 = "#FFC43D" if dark else "#D9480F"
    c2 = "#58A6FF" if dark else "#1F6FD1"
    c3 = "#50DC8C" if dark else "#1E8E4E"
    fig, ax = plt.subplots(figsize=size, dpi=150)
    fig.patch.set_facecolor(bg); ax.set_facecolor(bg)
    cc = np.linspace(8, 52, 400)
    ax.plot(cc, [cur(c) for c in cc], color=c1, lw=2.2, alpha=0.7, label="Theory I")
    ax.plot(CS, I_M, "o", color=c1, ms=9, label="Measured I (A)", zorder=3)
    ax2 = ax.twinx()
    ax2.plot(cc, [pf(c) for c in cc], color=c2, lw=2.2, alpha=0.7, label="Theory pf")
    ax2.plot(CS, PF_M, "s", color=c2, ms=8, label="Measured pf = W/VI", zorder=3)
    ax.axvline(C_RES, color=c3, ls="--", lw=1.6)
    ax.text(C_RES + 0.6, 0.45, f"XL = XC\n(C ≈ {C_RES:.1f} µF)", color=c3, fontsize=11, fontweight="bold")
    ax.text(10.5, 0.93, "leading\n(XC > XL)", color=fg, fontsize=11)
    ax.text(42, 0.93, "lagging\n(XL > XC)", color=fg, fontsize=11)
    ax.set_xlabel("Capacitance C (µF)", color=fg, fontsize=13)
    ax.set_ylabel("Current I (A)", color=c1, fontsize=13)
    ax2.set_ylabel("Power factor", color=c2, fontsize=13)
    ax.set_title("R-L-C series: I and pf vs C  (V = 100 V)", color=fg, fontsize=15)
    ax.set_xlim(8, 52); ax.set_ylim(0, 1.05); ax2.set_ylim(0, 1.05)
    for a in (ax, ax2):
        a.tick_params(colors=fg)
        for sp in a.spines.values(): sp.set_color(fg)
    ax.spines["top"].set_visible(False); ax2.spines["top"].set_visible(False)
    ax.grid(alpha=0.15, color=fg)
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
    lg = ax.legend(h1 + h2, l1 + l2, loc="lower center", frameon=False, fontsize=10.5, ncol=2)
    for t in lg.get_texts(): t.set_color(fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


def phasor(path, dark=True, size=(6.4, 5.4)):
    """Phasor diagram for C = 40 uF (theory values), I as reference."""
    fg = "#E6ECF5" if dark else "#1A2233"
    bg = "#0F1724" if dark else "white"
    c1 = "#FFC43D" if dark else "#D9480F"
    c2 = "#58A6FF" if dark else "#1F6FD1"
    c3 = "#50DC8C" if dark else "#1E8E4E"
    c4 = "#FF7B72" if dark else "#C92A2A"
    I = cur(40)
    vR, vr_, vL, vC = I * R, I * RC, I * XL, I * xc(40)
    fig, ax = plt.subplots(figsize=size, dpi=150)
    fig.patch.set_facecolor(bg); ax.set_facecolor(bg)
    def arr(x0, y0, x1, y1, c, lab, off=(0, 0), ls="-"):
        ax.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="-|>", color=c, lw=2.6, ls=ls, mutation_scale=18))
        ax.text((x0 + x1) / 2 + off[0], (y0 + y1) / 2 + off[1], lab, color=c, fontsize=12, fontweight="bold")
    x2 = vR + vr_
    arr(0, -9, 30, -9, fg, "I (reference)", (-12, -7))
    arr(0, 0, vR, 0, c1, "VR", (2, 2.5))
    arr(vR, 0, x2, 0, c1, "Ir", (-3, -7))
    arr(x2, 0, x2, vL, c4, "I·XL", (2.5, -8))
    ax.plot([x2, x2 + 15], [vL, vL], color=c2, lw=1, ls=":")
    arr(x2 + 15, vL, x2 + 15, vL - vC, c2, "I·XC", (2.5, 4))
    arr(0, 0, x2, vL - vC, c3, "V = 100 V", (-26, 9))
    arr(vR, 0, x2, vL, "#C9A6FF" if dark else "#7048E8", "V coil", (-30, 18), ls="--")
    phi = np.degrees(np.arctan2(vL - vC, vR + vr_))
    ax.text(13, 1.2, f"φ = {phi:.1f}°", color=c3, fontsize=12)
    ax.set_xlim(-6, 130); ax.set_ylim(-20, 104); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Phasor diagram (C = 40 µF)", color=fg, fontsize=14)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print("XL", XL, "C_res", C_RES)
    for k in range(N):
        c = CS[k]
        print(c, round(xc(c), 2), round(cur(c), 4), round(Z_T[k], 2), round(PF_T[k], 4), KIND[k], "|",
              V_M[k], I_M[k], VR_M[k], VL_M[k], VC_M[k], W_M[k], Z_M[k], PF_M[k])
    print("example", E_Z, E_PF, E_PHI, E_R, E_RT, E_r, E_ZCOIL, E_XL, E_L, E_XC, E_C, E_SUM, T_Z, T_I, T_PF, T_XC, T_XL)
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c7.png", bg=(15, 23, 36, 255)); graph(f"{o}/g7.png"); graph(f"{o}/g7v.png", size=(6.6, 7.4)); phasor(f"{o}/p7.png")
