from PIL import Image, ImageDraw, ImageFont
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- a typical 5 V / 2 A (10 W) phone charger, flyback SMPS (example design values)
VAC, FMAINS = 230.0, 50.0
VPK = VAC * math.sqrt(2)                       # 325.3 V
VOUT, IOUT = 5.0, 2.0
POUT = VOUT * IOUT                             # 10 W
ETA = 0.85                                     # typical SMPS efficiency at full load
PIN = POUT / ETA
C_BULK = 10e-6                                 # 10 µF / 400 V bulk capacitor
# worst-case ripple: cap supplies the whole half-cycle (10 ms) energy
E_HALF = PIN / (2 * FMAINS)
VMIN = math.sqrt(VPK ** 2 - 2 * E_HALF / C_BULK)
VAVG = (VPK + VMIN) / 2
FSW = 65e3                                     # switching frequency
TSW = 1 / FSW
F_RATIO = FSW / FMAINS                         # 1300
N = 16                                         # turns ratio Np:Ns
VF = 0.4                                       # Schottky drop
# flyback (CCM) volt-second balance: (Vout + Vf) = Vin × D / (1 − D) / N
DUTY = (VOUT + VF) * N / (VAVG + (VOUT + VF) * N)
T_ON = DUTY * TSW
V_REFL = N * (VOUT + VF)                       # reflected voltage on primary when OFF
V_DS_MAX = VPK + V_REFL                        # before leakage spike → 600–650 V MOSFET
IOUT_MAINS_EQ = PIN / VAC                      # real-power-equivalent current from the wall
# Linear charger comparison: 50 Hz transformer → bridge → ~10.5 V DC → 7805
V_LIN_DC = 10.5; ETA_TR = 0.85
ETA_LIN = VOUT / V_LIN_DC * ETA_TR
HEAT_LIN = POUT / ETA_LIN - POUT
HEAT_SMPS = POUT / ETA - POUT
# No-load (standby) power and yearly cost
P_NOLOAD = 0.1                                 # W, modern chargers ≤ 0.1 W
KWH_YEAR = P_NOLOAD * 24 * 365 / 1000
RATE = 8.0                                     # ₹ per kWh (sample)
COST_YEAR = KWH_YEAR * RATE

NUMBERS = [
    ("Wall socket", f"{VAC:.0f} V AC rms, {FMAINS:.0f} Hz"),
    ("Peak (230 × √2)", f"{VPK:.0f} V"),
    ("Bulk cap (10 µF) ripple", f"{VPK:.0f} → {VMIN:.0f} V DC"),
    ("Switching", f"{FSW / 1e3:.0f} kHz = {F_RATIO:.0f}× of 50 Hz"),
    ("MOSFET ON time", f"{T_ON * 1e6:.1f} of {TSW * 1e6:.1f} µs (D = {DUTY * 100:.0f} %)"),
    ("Transformer Np : Ns", f"{N} : 1"),
    ("MOSFET peak V_DS", f"≈ {V_DS_MAX:.0f} V (+ spike)"),
    ("Output", f"{VOUT:g} V × {IOUT:g} A = {POUT:g} W"),
]


def _selfcheck():
    assert abs(VPK - 325.27) < 0.01
    assert 280 < VMIN < 295
    assert abs(F_RATIO - 1300) < 1e-9
    # volt-second check: Vin·D = N·(Vout+Vf)·(1−D)
    assert abs(VAVG * DUTY - N * (VOUT + VF) * (1 - DUTY)) < 1e-9
    assert 0.15 < DUTY < 0.3 and V_DS_MAX < 450
    assert ETA_LIN < 0.45 and HEAT_LIN > 8 * HEAT_SMPS
    assert abs(KWH_YEAR - 0.876) < 1e-9
_selfcheck()


# ---------------- block diagram
def block(d, s, x0, y0, x1, y1, title, sub, color, accent, lw, fill):
    d.rounded_rectangle([x0, y0, x1, y1], s(14), outline=accent, width=lw, fill=fill)
    d.multiline_text(((x0 + x1) // 2, y0 + s(42)), title, font=font(s(18 if "TRANSFORMER" not in title else 16), "Bold"), fill=accent, anchor="mm", align="center", spacing=s(4))
    d.multiline_text(((x0 + x1) // 2, y1 - s(30)), sub, font=font(s(15), "Medium"), fill=color, anchor="mm", align="center", spacing=s(3))


def arrow(d, a, b, color, lw, s):
    d.line([a, b], fill=color, width=lw)
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); L = s(14)
    d.polygon([b, (b[0] - L * math.cos(ang - 0.5), b[1] - L * math.sin(ang - 0.5)),
               (b[0] - L * math.cos(ang + 0.5), b[1] - L * math.sin(ang + 0.5))], fill=color)


def wave(d, s, kind, cx, cy, color, lw):
    w, h = s(56), s(18)
    pts = []
    for k in range(41):
        t = k / 40; x = cx - w + 2 * w * t
        if kind == "ac": yv = math.sin(2 * math.pi * 2 * t)
        elif kind == "dc_ripple": yv = 0.8 - 0.25 * ((2 * 3 * t) % 1)
        elif kind == "pwm": yv = 0.8 if ((t * 6) % 1) < 0.3 else -0.8
        else: yv = 0.6
        pts.append((x, cy - yv * h))
    if kind == "pwm":
        sq = []
        for i in range(len(pts) - 1):
            sq += [pts[i], (pts[i + 1][0], pts[i][1])]
        pts = sq
    d.line(pts, fill=color, width=max(2, lw - 1))


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter_c=(88, 166, 255), label=True):
    """block diagram of a flyback phone charger (named circuit() so thumbnail.py can use it)"""
    W0, H0 = 1100, 600
    W = int(W0 * scale); H = int(H0 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(4))
    dark = fg[0] > 128
    fill = (22, 34, 54) if dark else (236, 243, 252)
    red = (255, 107, 107) if dark else (200, 40, 40)
    grn = (80, 220, 140) if dark else (20, 130, 70)
    BW, GAP, X0, Y0, Y1 = s(150), s(30), s(24), s(110), s(300)
    names = [("AC IN", "230 V\n50 Hz"), ("FUSE +\nEMI FILTER", "safety"), ("BRIDGE +\n10 µF", "325 V DC"),
             ("MOSFET +\nPWM IC", "65 kHz\nON / OFF"), ("FERRITE\nTRANSFORMER", f"{N} : 1"), ("SCHOTTKY\n+ CAP", "5 V DC\n→ USB")]
    kinds = ["ac", None, "dc_ripple", "pwm", "pwm", "dc"]
    xs = []
    for i, (t, sb) in enumerate(names):
        x0 = X0 + i * (BW + GAP); x1 = x0 + BW; xs.append((x0, x1))
        col = red if i < 4 else grn
        block(d, s, x0, Y0, x1, Y1, t, sb, fg, col if i not in (1,) else accent, lw, fill)
        if kinds[i]: wave(d, s, kinds[i], (x0 + x1) // 2, s(345), meter_c, lw)
        if i: arrow(d, (xs[i - 1][1] + s(2), (Y0 + Y1) // 2), (x0 - s(2), (Y0 + Y1) // 2), fg, lw, s)
    # isolation barrier through the transformer
    bx = (xs[4][0] + xs[4][1]) // 2
    for yy in range(s(80), s(560), s(22)):
        if Y0 - s(8) < yy < Y1 + s(4) or s(320) < yy < s(368): continue
        d.line([(bx, yy), (bx, yy + s(12))], fill=accent, width=max(2, lw - 1))
    d.text((bx - s(10), s(392)), "HIGH VOLTAGE side", font=font(s(16), "Bold"), fill=red, anchor="rm")
    d.text((bx + s(10), s(392)), "SAFE 5 V side", font=font(s(16), "Bold"), fill=grn, anchor="lm")
    d.text((bx, s(574)), "ISOLATION", font=font(s(16), "Bold"), fill=accent, anchor="mm")
    # feedback: output → TL431 + optocoupler → PWM IC
    oy = s(480)
    ox0, ox1 = xs[4][0] - s(20), xs[4][1] + s(20)
    d.rounded_rectangle([ox0, oy - s(36), ox1, oy + s(36)], s(10), outline=meter_c, width=lw, fill=fill)
    d.text(((ox0 + ox1) // 2, oy), "TL431 + OPTO", font=font(s(17), "Bold"), fill=meter_c, anchor="mm")
    xo = (xs[5][0] + xs[5][1]) // 2; xm = (xs[3][0] + xs[3][1]) // 2
    d.line([(xo, s(370)), (xo, oy), (ox1, oy)], fill=meter_c, width=lw)
    arrow(d, (ox0, oy), (xm, oy), meter_c, lw, s)
    arrow(d, (xm, oy), (xm, s(372)), meter_c, lw, s)
    d.text((xm - s(10), oy + s(44)), "feedback: 5 V se upar? ON-time kam", font=font(s(15), "Medium"), fill=meter_c, anchor="la")
    if label:
        d.text((s(20), s(20)), "Phone charger (flyback SMPS) — andar ka block diagram", font=font(s(30), "Bold"), fill=accent)
    img.save(path)
    return img


def _style(ax, fg, bg):
    ax.set_facecolor(bg); ax.tick_params(colors=fg, which="both")
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
    for sp in ["left", "bottom"]: ax.spines[sp].set_color(fg)
    ax.grid(alpha=0.15, color=fg, which="both")


def bulk_wave(t):
    """approximate bulk-cap voltage: follows |sin| peaks, linear-ish decay to VMIN in between"""
    v = []
    for tt in t:
        ph = (tt * 2 * FMAINS) % 1                       # 0..1 within a half-cycle (10 ms), peak at 0.5
        rect = VPK * abs(math.sin(math.pi * ph))
        tsince = ((ph - 0.5) % 1) / (2 * FMAINS)         # time since last peak
        dec = math.sqrt(max(VPK ** 2 - 2 * PIN * tsince / C_BULK, 0))
        v.append(max(rect, dec))
    return np.array(v)


def graph(path, dark=True, size=(12, 5.2)):
    fg, bg, c1, c2, c3, sh = (("#E6ECF5", "#0F1724", "#FFC43D", "#58A6FF", "#50DC8C", "#FF6B6B") if dark
                              else ("#1A2233", "white", "#D9480F", "#1F6FD1", "#1E8E4E", "#C92A2A"))
    vert = size[1] > size[0]
    fig, axs = plt.subplots(4 if vert else 2, 1 if vert else 2, figsize=size, dpi=150); fig.patch.set_facecolor(bg)
    a1, a2, a3, a4 = np.array(axs).flatten()
    fs = 8.5 if vert else 10
    t = np.linspace(0, 0.04, 2000)
    a1.plot(t * 1e3, VPK * np.sin(2 * np.pi * FMAINS * t), color=sh, lw=2)
    a1.axhline(VPK, color=fg, ls=":", lw=1); a1.text(40.5, VPK, f"{VPK:.0f} V", color=fg, fontsize=fs, va="center")
    a1.set_title("1) Socket: 230 V rms AC (peak 325 V)", color=fg, fontsize=fs + 1); a1.set_xlabel("ms", color=fg, fontsize=fs)
    a2.plot(t * 1e3, bulk_wave(t), color=c1, lw=2)
    a2.plot(t * 1e3, np.abs(VPK * np.sin(2 * np.pi * FMAINS * t)), color=fg, lw=0.8, ls="--", alpha=0.5)
    a2.set_ylim(0, 360); a2.axhline(VMIN, color=fg, ls=":", lw=1); a2.text(40.5, VMIN - 18, f"{VMIN:.0f} V", color=fg, fontsize=fs)
    a2.set_title(f"2) Bridge + 10 µF: ~{VMIN:.0f}–{VPK:.0f} V DC", color=fg, fontsize=fs + 1); a2.set_xlabel("ms", color=fg, fontsize=fs)
    tu = np.linspace(0, 4 * TSW, 2000)
    on = ((tu / TSW) % 1) < DUTY
    a3.plot(tu * 1e6, np.where(on, 0, VAVG + V_REFL), color=c2, lw=1.8, drawstyle="steps-post")
    a3.set_ylim(-20, 460)
    a3.set_title(f"3) MOSFET drain: {FSW / 1e3:.0f} kHz, ON {T_ON * 1e6:.1f} µs", color=fg, fontsize=fs + 1); a3.set_xlabel("µs", color=fg, fontsize=fs)
    a3.text(TSW * 1e6 * DUTY / 2, 20, "ON", color=c2, fontsize=fs, ha="center")
    a4.plot(t * 1e3, VOUT + 0.03 * np.sin(2 * np.pi * 5000 * t), color=c3, lw=2)
    a4.set_ylim(0, 6.5); a4.set_title("4) Output: 5 V DC (USB)", color=fg, fontsize=fs + 1); a4.set_xlabel("ms", color=fg, fontsize=fs)
    for a in (a1, a2, a3, a4):
        _style(a, fg, bg); a.set_ylabel("V", color=fg, fontsize=fs)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    for k, v in NUMBERS: print(k, "|", v)
    print("VMIN", VMIN, "VAVG", VAVG, "D", DUTY, "Ton us", T_ON * 1e6, "Vds", V_DS_MAX, "Pin", PIN, "Iwall_eq mA", IOUT_MAINS_EQ * 1e3)
    print("lin eta", ETA_LIN, "heat lin", HEAT_LIN, "heat smps", HEAT_SMPS, "kWh", KWH_YEAR, "cost", COST_YEAR)
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c.png", bg=(15, 23, 36, 255)); graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
