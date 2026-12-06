from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import brentq

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- Half-wave rectifier: 230 V / 12 V, 50 Hz transformer, 1N4007, load RL, optional C filter
#  Diode: Shockley (same 1N4007 model as Exp 10). Transformer: ideal source + winding resistance RW.
#  Waveforms are simulated numerically; meter readings are computed from the waveforms:
#   DC voltmeter = average, true-RMS AC voltmeter (AC mode) = ripple RMS, CRO = peak.
FREQ = 50.0
VS_RMS = 12.0
VM = VS_RMS * np.sqrt(2)          # secondary peak (V)
RW = 2.0                          # ohm, transformer secondary resistance
IS, NVT = 2e-9, 1.75 * 0.02585
C_F = 470e-6                      # F, filter capacitor
RLS = [470, 1000, 2200, 4700]     # load resistors (ohm)

def vd(i): return NVT * np.log1p(i / IS)            # diode forward drop for current i >= 0

def vs(t): return VM * np.sin(2 * np.pi * FREQ * t)

def _wexp(z):
    """Lambert W of exp(z) (solves w + ln w = z), stable for large z."""
    w = z - np.log(z) if z > 1 else np.exp(z) / (1 + np.exp(z))
    for _ in range(50):
        f = w + np.log(w) - z; w_new = w - f / (1 + 1 / w)
        if w_new <= 0: w_new = w / 2
        if abs(w_new - w) < 1e-13 * max(1, w): w = w_new; break
        w = w_new
    return w

def i_diode_r(x, r):
    """current through diode + series resistance r for applied voltage x (exact Shockley solution)."""
    if x <= 0: return 0.0
    a = IS * r / NVT
    z = np.log(a) + (x + IS * r) / NVT
    return NVT / r * _wexp(z) - IS

def sim(rl, cap=None, cycles=12, n=2000):
    """returns t (last 3 cycles), vs(t), vo(t), i_d(t)"""
    T = 1 / FREQ; dt = T / n
    t = np.arange(cycles * n) * dt
    v = vs(t); vo = np.zeros_like(t); idd = np.zeros_like(t)
    if cap is None:
        for k, e in enumerate(v):
            i = i_diode_r(e, rl + RW); idd[k] = i; vo[k] = i * rl
    else:
        vc = VM - 0.8
        for k, e in enumerate(v):
            # implicit Euler on the capacitor: C (vn - vc)/dt = i_d(vn) - vn/rl
            f = lambda vn: cap * (vn - vc) / dt - i_diode_r(e - vn, RW) + vn / rl
            vn0 = vc / (1 + dt / (rl * cap))                       # pure discharge (diode OFF)
            vn = vn0 if f(vn0) >= -1e-12 else brentq(f, vn0, VM)
            vc = vn; vo[k] = vn; idd[k] = i_diode_r(e - vn, RW)
    keep = slice((cycles - 3) * n, cycles * n)
    return t[keep] - t[keep][0], v[keep], vo[keep], idd[keep]

def meters(rl, cap=None):
    t, v, vo, i = sim(rl, cap)
    one = slice(len(t) - len(t) // 3, len(t))           # last full cycle
    vdc = vo[one].mean(); vrms = np.sqrt((vo[one] ** 2).mean()); vac = np.sqrt(max(vrms ** 2 - vdc ** 2, 0))
    return dict(vm_out=vo[one].max(), vmin=vo[one].min(), vdc=vdc, vrms=vrms, vac=vac, idc=vdc / rl,
                ipk=i[one].max(), pin=(v[one] * i[one]).mean(), pdc=vdc ** 2 / rl)

_NF = [meters(r) for r in RLS]
_WF = [meters(r, C_F) for r in RLS]

# ---- "measured" readings (instrument resolution)
VM_CRO = round(VM, 1)                                        # secondary peak on CRO
VMO = [round(m["vm_out"], 1) for m in _NF]                   # output peak on CRO (no filter)
VDC = [round(m["vdc"], 2) for m in _NF]                      # DC voltmeter
VAC = [round(m["vac"], 2) for m in _NF]                      # true-RMS AC voltmeter
RIP = [round(a / d, 2) for a, d in zip(VAC, VDC)]            # ripple factor from readings
VDC_F = [round(m["vdc"], 2) for m in _WF]
VAC_F = [round(m["vac"], 3) for m in _WF]
VMO_F = [round(m["vm_out"], 1) for m in _WF]                 # output peak with filter
VPP_F = [round(m["vm_out"] - m["vmin"], 2) for m in _WF]     # ripple p-p on CRO
RIP_F = [round(a / d, 4) for a, d in zip(VAC_F, VDC_F)]

K = RLS.index(1000)
VDC_TH = round(VMO[K] / np.pi, 2)                            # Vm/pi using measured output peak
VRMS_K = round(np.sqrt(VDC[K] ** 2 + VAC[K] ** 2), 2)        # output RMS from the two meters
ETA = round((VDC[K] / VRMS_K) ** 2 * 100, 1)                 # Pdc / Pac(load), diode loss neglected
ETA_IN = round(_NF[K]["pdc"] / _NF[K]["pin"] * 100, 1)       # vs power from secondary (incl. diode)
RIP_TH_F = round(1 / (2 * np.sqrt(3) * FREQ * RLS[K] * C_F), 4)   # 1/(2√3 f RL C)
VPP_TH_F = round(_WF[K]["idc"] / (FREQ * C_F), 2)            # Idc/(f C)
IPK_F = _WF[K]["ipk"] * 1e3; IPK_NF = _NF[K]["ipk"] * 1e3     # mA


def _selfcheck():
    assert abs(VM - 16.97) < 0.01
    for m in _NF:
        assert 0.5 < VM - m["vm_out"] < 1.0                   # one diode drop + RW
        assert 0 < m["vac"] / m["vdc"] - 1.21 < 0.05          # a bit above textbook 1.21 (diode cut-in)
        assert 0 < m["vm_out"] / np.pi - m["vdc"] < 0.15       # Vdc slightly below Vm/pi
    assert 38 < ETA < 40.6 and 37 < ETA_IN < ETA
    for m, r in zip(_WF, RLS):
        assert m["vdc"] > 13 and m["vac"] / m["vdc"] < 0.1
    w = _WF[K]
    assert abs(w["vm_out"] - w["vmin"] - VPP_TH_F) / VPP_TH_F < 0.15      # sim vs formula
    assert abs(RIP_F[K] - RIP_TH_F) / RIP_TH_F < 0.15
    assert all(a > b for a, b in zip(RIP_F, RIP_F[1:]))                   # ripple falls with larger RL
_selfcheck()


def _meter(d, s, c, r, letter, color, lw, fs=28):
    x, y = c
    d.ellipse([x - r, y - r, x + r, y + r], outline=color, width=lw)
    d.text((x, y), letter, font=font(s(fs), "Bold"), fill=color, anchor="mm")


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255), cap=True, label=True):
    W0, H0 = 1100, 560
    W = int(W0 * scale); H = int(H0 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(5))
    def line(a, b, c=fg, w=lw): d.line([a, b], fill=c, width=w)
    def dot(x, y): d.ellipse([x - s(8), y - s(8), x + s(8), y + s(8)], fill=fg)
    T, B = s(140), s(460); cy = (T + B) // 2
    # AC mains source
    AX = s(70); r = s(36)
    line((AX, T + s(40)), (AX, cy - r)); line((AX, cy + r), (AX, B - s(40)))
    d.ellipse([AX - r, cy - r, AX + r, cy + r], outline=fg, width=lw)
    xs = np.linspace(-r * 0.6, r * 0.6, 30)
    d.line([(AX + x, cy - r * 0.35 * np.sin(np.pi * x / (r * 0.6))) for x in xs], fill=fg, width=max(2, lw - 2))
    d.multiline_text((AX + r + s(10), cy), "230 V\n50 Hz", font=font(s(20)), fill=fg, anchor="lm")
    # transformer: primary coil at PX, secondary at SX
    PX, SX = s(210), s(290)
    line((AX, T + s(40)), (PX, T + s(40))); line((AX, B - s(40)), (PX, B - s(40)))
    for X, sgn in ((PX, 1), (SX, -1)):
        top, bot = T + s(40), B - s(40); n = 5; h = (bot - top) / n
        for k in range(n):
            y0 = top + k * h
            d.arc([X - h / 2, y0, X + h / 2, y0 + h], 270 if sgn > 0 else 90, 90 if sgn > 0 else 270, fill=accent, width=lw)
    for dx in (s(242), s(258)): line((dx, T + s(30)), (dx, B - s(30)), fg, max(2, lw - 1))
    d.text(((PX + SX) // 2, B + s(12)), "230 / 12 V", font=font(s(22), "Bold"), fill=fg, anchor="mt")
    # secondary to diode
    DX0, DX1 = s(420), s(520)
    line((SX, T + s(40)), (SX, T)); line((SX, T), (DX0, T))
    h2, w2 = s(30), s(28); mid = (DX0 + DX1) // 2
    d.polygon([(mid - w2, T - h2), (mid - w2, T + h2), (mid + w2, T)], outline=accent, width=lw)
    line((mid + w2, T - h2), (mid + w2, T + h2), accent)
    line((DX0, T), (mid - w2, T), accent); line((mid + w2, T), (DX1, T), accent)
    d.text((mid, T - h2 - s(10)), "1N4007", font=font(s(22), "Bold"), fill=fg, anchor="mb")
    d.text((SX + s(30), cy), "Vs\n12 V rms", font=font(s(20)), fill=fg, anchor="lm")
    # output nodes
    OX = s(680) if cap else s(620)
    line((DX1, T), (s(1000), T)); line((SX, B - s(40)), (SX, B)); line((SX, B), (s(1000), B))
    # optional filter capacitor
    if cap:
        CX = s(620); dot(CX, T); dot(CX, B)
        line((CX, T), (CX, cy - s(10)), fg)
        d.line([(CX - s(34), cy - s(10)), (CX + s(34), cy - s(10))], fill=meter, width=lw)
        d.arc([CX - s(34), cy + s(4), CX + s(34), cy + s(40)], 200, 340, fill=meter, width=lw)
        line((CX, cy + s(10)), (CX, B))
        d.text((CX - s(44), cy - s(4)), "C\n470 µF", font=font(s(20), "Bold"), fill=meter, anchor="rm")
        d.text((CX - s(44), cy + s(52)), "(filter)", font=font(s(18)), fill=meter, anchor="rm")
    # load resistor
    LX = s(780); dot(LX, T); dot(LX, B)
    line((LX, T), (LX, cy - s(70)))
    pts = [(LX, cy - s(70))] + [(LX + (s(14) if k % 2 else -s(14)), cy - s(70) + s(140) * k / 8) for k in range(1, 8)] + [(LX, cy + s(70))]
    d.line(pts, fill=accent, width=lw, joint="curve"); line((LX, cy + s(70)), (LX, B))
    d.text((LX + s(24), cy), "RL\n1 kΩ", font=font(s(20), "Bold"), fill=fg, anchor="lm")
    # output meters: CRO / DC V / AC V
    MX = s(940); dot(s(1000), T)
    line((s(1000), T), (s(1000), s(200))); line((s(1000), B), (s(1000), s(400)))
    _meter(d, s, (s(1000), s(230)), s(30), "V", meter, lw, 24)
    d.text((s(1000) - s(38), s(230)), "DC", font=font(s(18), "Bold"), fill=meter, anchor="rm")
    _meter(d, s, (s(1000), s(370)), s(30), "V", meter, lw, 24)
    d.text((s(1000) - s(38), s(370)), "AC", font=font(s(18), "Bold"), fill=meter, anchor="rm")
    line((s(1000), s(260)), (s(1000), s(340)))
    d.text((s(1050), cy), "CRO\n+ Vo", font=font(s(20), "Bold"), fill=accent, anchor="lm")
    d.text((s(1030), T - s(6)), "+", font=font(s(28), "Bold"), fill=accent, anchor="lb")
    if label:
        d.text((s(20), s(30)), "HALF-WAVE RECTIFIER" + ("  (C: with-filter test)" if cap else ""), font=font(s(34), "Bold"), fill=accent)
        d.text((s(20), B + s(66)), "Diode ka band (cathode) LOAD ki taraf", font=font(s(22), "Medium"), fill=meter)
    img.save(path)
    return img


def _style(ax, fg, bg):
    ax.set_facecolor(bg); ax.tick_params(colors=fg)
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
    for sp in ["left", "bottom"]: ax.spines[sp].set_color(fg)
    ax.grid(alpha=0.15, color=fg)
    ax.legend(loc="upper right", frameon=False, fontsize=10.5, labelcolor=fg)


def graph(path, dark=True, size=(12, 5.6)):
    fg, bg, c1, c2, c3 = (("#E6ECF5", "#0F1724", "#FFC43D", "#58A6FF", "#50DC8C") if dark
                          else ("#1A2233", "white", "#D9480F", "#1F6FD1", "#1E8E4E"))
    vert = size[1] > size[0]
    fig, (a1, a2) = plt.subplots(2, 1, figsize=size, dpi=150, sharex=True); fig.patch.set_facecolor(bg)
    t, v, vo, _ = sim(1000)
    tf, vf, vof, _ = sim(1000, C_F)
    a1.plot(t * 1e3, v, color=c2, lw=1.6, alpha=0.8, label="Input Vs (secondary)")
    a1.plot(t * 1e3, vo, color=c1, lw=2.6, label="Output Vo (no filter)")
    a1.axhline(VDC[K], color=c3, ls="--", lw=1.6, label=f"Vdc = {VDC[K]} V")
    a1.set_title("Without filter: sirf positive half aata hai (RL = 1 kΩ)", color=fg, fontsize=12)
    a2.plot(tf * 1e3, vf, color=c2, lw=1.6, alpha=0.5, label="Input Vs")
    a2.plot(tf * 1e3, vof, color=c1, lw=2.6, label="Output Vo (C = 470 µF)")
    a2.axhline(VDC_F[K], color=c3, ls="--", lw=1.6, label=f"Vdc = {VDC_F[K]} V")
    a2.set_title(f"With filter: ripple sirf ~{VPP_F[K]} V p-p", color=fg, fontsize=12)
    a2.set_xlabel("Time (ms)", color=fg, fontsize=12)
    for ax in (a1, a2):
        ax.set_ylabel("Volts", color=fg, fontsize=12); ax.set_ylim(-19, 29 if not vert else 34); _style(ax, fg, bg)
        ax.legend(loc="upper center", ncol=3 if not vert else 2, frameon=False, fontsize=10.5 if not vert else 9, labelcolor=fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print("VM", VM, "RL", RLS)
    print("no filter: VMO", VMO, "VDC", VDC, "VAC", VAC, "RIP", RIP)
    print("filter:    VDC", VDC_F, "VAC", VAC_F, "VPP", VPP_F, "RIP", RIP_F)
    print("K", K, "Vdc_th", VDC_TH, "Vrms", VRMS_K, "eta", ETA, "eta_in", ETA_IN, "rip_th_f", RIP_TH_F, "vpp_th", VPP_TH_F,
          "Ipk", IPK_NF, IPK_F)
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c12.png", bg=(15, 23, 36, 255)); graph(f"{o}/g12.png"); graph(f"{o}/g12v.png", size=(6.6, 7.6))
