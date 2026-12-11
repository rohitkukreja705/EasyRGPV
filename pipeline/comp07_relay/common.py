from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import brentq

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

VT = 0.02585

# ---- 5 V sugar-cube relay (SRD-05VDC-SL-C type): coil 70 Ω ±10 %, 0.36 W; pull-in ≤ 75 % (3.75 V), drop-out ≥ 10 % (0.5 V);
#      contacts SPDT (COM / NO / NC) 10 A 250 VAC, 10 A 30 VDC
VCC = 5.0
R_COIL_DS = 70.0
R_COIL = 69.8                     # sample DMM reading of the coil
PULL_IN_MAX, DROP_OUT_MIN = 0.75 * VCC, 0.10 * VCC
V_PICK, V_DROP = 3.40, 1.30       # sample measured pick-up and drop-out voltages
I_ARD_ABS, I_ARD_REC = 40.0, 20.0 # ATmega328P pin: absolute max / recommended (mA)
CONTACT_A, CONTACT_VAC, CONTACT_VDC = 10, 250, 30
LAMP_V, LAMP_W = 12.0, 5.0        # demo load through NO contact (12 V 5 W lamp)
MAINS_V, MAINS_W = 230.0, 60.0    # rating example: 230 V 60 W bulb

# ---- 2N2222A driver (same Ebers-Moll model as Components 05)
BF, BR, RC_INT, HFE_MIN = 150.0, 2.0, 0.8, 100
NB, VBE_1MA = 1.3, 0.72
ISB = 1e-3 / np.exp(VBE_1MA / (NB * VT))
def vbe(ib): return NB * VT * np.log(ib / ISB + 1)
def vce_model(ic, ib):
    bf = ic / ib
    return VT * np.log((1 + (bf + 1) / BR) / (1 - bf / BF)) + ic * RC_INT


def drive(vin, rb):
    if vin <= 0.3: return 0.0, vin, 0.0, VCC
    ib = brentq(lambda i: vin - i * rb - vbe(i), 1e-15, vin / rb)
    f = lambda i: VCC - i * R_COIL - vce_model(i, ib)
    hi = BF * ib * (1 - 1e-12)
    ic = hi if f(hi) > 0 else brentq(f, 1e-15, hi)
    return ib, float(vbe(ib)), ic, VCC - ic * R_COIL


# ---- design (on paper)
VCE_SAT_DS, VBE_ON, OD = 0.2, 0.75, 4
I_COIL = VCC / R_COIL_DS                          # direct from 5 V (datasheet)
P_COIL = VCC ** 2 / R_COIL_DS
IC_SAT = (VCC - VCE_SAT_DS) / R_COIL_DS
IB_MIN = IC_SAT / HFE_MIN
IB_DES = OD * IB_MIN
RB_CALC = (VCC - VBE_ON) / IB_DES
E12 = [100, 120, 150, 180, 220, 270, 330, 390, 470, 560, 680, 820, 1000, 1200, 1500, 1800, 2200, 2700, 3300, 3900, 4700]
RB_STD = max(x for x in E12 if x <= RB_CALC)
I_LAMP = LAMP_W / LAMP_V
I_MAINS = MAINS_W / MAINS_V
GAIN = MAINS_W / P_COIL                           # power controlled / coil power
VCE_CLAMP = VCC + 0.8                             # with 1N4007 flyback at ~70 mA (VF ≈ 0.8 V)

# ---- sample readings
# Table 1: pins with DMM
PIN_ROWS = [("Coil 1 – Coil 2", "Ω", f"{R_COIL:.1f} Ω"), ("COM – NC", "Ω / beep", "0.2 Ω (beep)"), ("COM – NO", "Ω / beep", "OL"), ("Coil – COM", "Ω", "OL")]
# Table 2: coil voltage sweep, up then down (contact state from measured pick-up / drop-out)
UP = [0.0, 1.0, 2.0, 3.0, 3.2, 3.4, 4.0, 5.0]
DOWN = [5.0, 3.0, 2.0, 1.5, 1.3, 1.0, 0.0]
SWEEP = []
for v in UP:
    SWEEP.append(dict(dir="Up", v=v, i=round(v / R_COIL * 1e3, 1), st="NO closed" if v >= V_PICK else "NC closed"))
for v in DOWN:
    SWEEP.append(dict(dir="Down", v=v, i=round(v / R_COIL * 1e3, 1), st="NO closed" if v > V_DROP else "NC closed"))
# Table 3: transistor driver, RB = RB_STD
DRV = []
for vin in (0.0, 5.0):
    ib, vb, ic, vce = drive(vin, RB_STD)
    DRV.append(dict(vin=vin, ib=round(ib * 1e3, 2), ic=round(ic * 1e3, 1), vce=round(vce, 2), vcoil=round(ic * R_COIL, 2),
                    st="ON (click)" if ic * R_COIL >= V_PICK else "OFF"))
ON = DRV[1]
P_Q = ON["ic"] * 1e-3 * ON["vce"]


def _selfcheck():
    assert abs(I_COIL * 1e3 - 71.4) < 0.1 and abs(P_COIL - 0.357) < 0.001
    assert V_PICK <= PULL_IN_MAX and V_DROP >= DROP_OUT_MIN and V_DROP < V_PICK
    assert abs(R_COIL - R_COIL_DS) <= 0.1 * R_COIL_DS
    assert abs(IC_SAT * 1e3 - 68.6) < 0.1 and RB_STD == 1500
    assert ON["vce"] < 0.2 and ON["st"].startswith("ON") and DRV[0]["ic"] == 0
    assert IC_SAT * 1e3 > I_ARD_ABS            # why the Arduino pin can't drive the coil
    assert ON["ib"] < I_ARD_REC                # but can drive the base
    assert I_MAINS < CONTACT_A and I_LAMP < CONTACT_A and LAMP_V <= CONTACT_VDC
    assert ON["ic"] * 1e-3 * 0.8 < 0.8 * 1.0   # 1N4007 easily handles the coil current
    for r in SWEEP: assert abs(r["i"] - r["v"] / R_COIL * 1e3) < 0.06
_selfcheck()


# ---------------- drawings
def npn(d, s, x, y, color, lw, label=True):
    d.ellipse([x - s(48), y - s(58), x + s(68), y + s(58)], outline=color, width=max(2, lw - 2))
    d.line([(x - s(60), y), (x - s(8), y)], fill=color, width=lw)
    d.line([(x - s(8), y - s(32)), (x - s(8), y + s(32))], fill=color, width=lw + 2)
    d.line([(x - s(8), y - s(14)), (x + s(40), y - s(46))], fill=color, width=lw)
    d.line([(x + s(40), y - s(46)), (x + s(40), y - s(80))], fill=color, width=lw)
    d.line([(x - s(8), y + s(14)), (x + s(40), y + s(46))], fill=color, width=lw)
    d.line([(x + s(40), y + s(46)), (x + s(40), y + s(80))], fill=color, width=lw)
    tip = (x + s(40), y + s(46)); d.polygon([tip, (x + s(16), y + s(42)), (x + s(30), y + s(26))], fill=color)
    if label:
        f = font(s(19), "Bold")
        d.text((x + s(52), y - s(66)), "C", font=f, fill=color, anchor="lm")
        d.text((x - s(40), y - s(14)), "B", font=f, fill=color, anchor="mb")
        d.text((x + s(52), y + s(66)), "E", font=f, fill=color, anchor="lm")


def coil_v(d, s, x, y0, y1, color, lw):
    """relay coil: rectangle with diagonal (IEC)"""
    d.rectangle([x - s(26), y0, x + s(26), y1], outline=color, width=lw)
    d.line([(x - s(26), y1), (x + s(26), y0)], fill=color, width=max(2, lw - 2))


def diode_v(d, s, x, y0, y1, color, lw):
    """diode pointing UP (cathode at y0 / top)"""
    m = (y0 + y1) // 2
    d.line([(x, y0), (x, m - s(14))], fill=color, width=lw); d.line([(x, m + s(14)), (x, y1)], fill=color, width=lw)
    d.polygon([(x - s(16), m + s(14)), (x + s(16), m + s(14)), (x, m - s(12))], fill=color)
    d.line([(x - s(16), m - s(14)), (x + s(16), m - s(14))], fill=color, width=lw)


def draw_parts(d, s, x, y, fg=(230, 236, 245), accent=(255, 196, 61), lab=(88, 166, 255)):
    """relay package (bottom view of pins) + symbol"""
    lw = max(2, s(4))
    bx, by = x + s(40), y - s(120)
    d.rounded_rectangle([bx, by, bx + s(240), by + s(170)], s(10), fill=(30, 80, 170), outline=(150, 180, 230), width=max(1, lw // 2))
    d.text((bx + s(120), by + s(40)), "SRD-05VDC-SL-C", font=font(s(17), "Bold"), fill=(235, 240, 250), anchor="mm")
    d.text((bx + s(120), by + s(75)), "10A 250VAC", font=font(s(16), "Medium"), fill=(235, 240, 250), anchor="mm")
    d.text((bx + s(120), by + s(100)), "10A 30VDC", font=font(s(16), "Medium"), fill=(235, 240, 250), anchor="mm")
    d.text((bx + s(120), by + s(140)), "coil 5 V DC", font=font(s(16), "Bold"), fill=accent, anchor="mm")
    pins = [("COIL", 30, 210), ("COM", 120, 210), ("COIL", 210, 210), ("NC", 70, 250), ("NO", 170, 250)]
    for k, (nm, px, py) in enumerate(pins):
        X, Y = bx + s(px), by + s(py)
        d.ellipse([X - s(9), Y - s(9), X + s(9), Y + s(9)], fill=(200, 200, 205))
        d.text((X, Y + s(14)), nm, font=font(s(16), "Bold"), fill=accent, anchor="mt")
    d.text((bx + s(120), by + s(300)), "Pins (neeche se)", font=font(s(18), "Medium"), fill=fg, anchor="mt")
    # symbol
    sx = x + s(420)
    coil_v(d, s, sx, y - s(60), y + s(20), fg, lw)
    d.line([(sx, y - s(100)), (sx, y - s(60))], fill=fg, width=lw); d.line([(sx, y + s(20)), (sx, y + s(60))], fill=fg, width=lw)
    cx = sx + s(130)
    d.line([(cx, y + s(60)), (cx, y + s(20))], fill=fg, width=lw)                 # COM
    d.line([(cx, y + s(20)), (cx - s(28), y - s(40))], fill=fg, width=lw)         # blade resting on NC
    d.line([(cx - s(40), y - s(40)), (cx - s(40), y - s(100))], fill=fg, width=lw); d.text((cx - s(52), y - s(90)), "NC", font=font(s(18), "Bold"), fill=accent, anchor="rm")
    d.line([(cx + s(40), y - s(46)), (cx + s(40), y - s(100))], fill=fg, width=lw); d.text((cx + s(52), y - s(90)), "NO", font=font(s(18), "Bold"), fill=accent, anchor="lm")
    d.line([(cx - s(40), y - s(40)), (cx - s(20), y - s(40))], fill=fg, width=lw)
    d.line([(cx + s(40), y - s(46)), (cx + s(20), y - s(46))], fill=fg, width=lw)
    for k in range(5): d.line([(sx + s(30) + k * s(18), y - s(20)), (sx + s(40) + k * s(18), y - s(20))], fill=lab, width=max(2, lw - 1))
    d.text((cx + s(10), y + s(70)), "COM", font=font(s(18), "Bold"), fill=accent, anchor="mt")
    d.text((sx + s(60), y + s(130)), "Relay symbol", font=font(s(22), "Bold"), fill=lab, anchor="mt")
    d.text((sx + s(60), y + s(160)), "coil + SPDT contact", font=font(s(17), "Medium"), fill=fg, anchor="mt")


def resistor_h(d, s, x0, x1, y, color, lw):
    n = 6; w = (x1 - x0) / n
    pts = [(x0, y)] + [(x0 + w * (k + 0.5), y + (s(16) if k % 2 else -s(16))) for k in range(n)] + [(x1, y)]
    d.line(pts, fill=color, width=lw, joint="curve")


def lamp(d, s, x, y, r, color, lw):
    d.ellipse([x - r, y - r, x + r, y + r], outline=color, width=lw)
    k = int(r * 0.7)
    d.line([(x - k, y - k), (x + k, y + k)], fill=color, width=max(2, lw - 1)); d.line([(x - k, y + k), (x + k, y - k)], fill=color, width=max(2, lw - 1))


def battery_v(d, s, x, mid, accent, fg, lw, lab):
    for k, (w, off) in enumerate([(s(40), -s(26)), (s(20), -s(9)), (s(40), s(9)), (s(20), s(26))]):
        d.line([(x - w, mid + off), (x + w, mid + off)], fill=accent if k % 2 == 0 else fg, width=max(3, lw - (0 if k % 2 == 0 else 1)))
    d.text((x + s(50), mid - s(26)), "+", font=font(s(26), "Bold"), fill=accent, anchor="mm")
    d.multiline_text((x + s(50), mid + s(10)), lab, font=font(s(20), "Bold"), fill=fg, anchor="lm")


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255), label=True):
    W0, H0 = 1100, 600
    W = int(W0 * scale); H = int(H0 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(5))
    red = (255, 107, 107)
    def line(a, b, c=fg, w=lw): d.line([a, b], fill=c, width=w)
    def dot(x, y): d.ellipse([x - s(8), y - s(8), x + s(8), y + s(8)], fill=fg)
    TOP, GND = s(110), s(520)
    QX, QY = s(330), s(420)
    CX = QX + s(40)
    # Arduino pin
    IX = s(70)
    d.rounded_rectangle([IX - s(50), QY - s(40), IX + s(50), QY + s(40)], s(8), outline=accent, width=lw)
    d.multiline_text((IX, QY), "Arduino\npin 0/5 V", font=font(s(16), "Bold"), fill=accent, anchor="mm", align="center")
    line((IX + s(50), QY), (s(150), QY))
    resistor_h(d, s, s(150), s(250), QY, accent, lw)
    d.text((s(200), QY - s(28)), "RB = 1.5 kΩ", font=font(s(19), "Bold"), fill=accent, anchor="mb")
    line((s(250), QY), (QX - s(60), QY))
    line((IX, QY + s(40)), (IX, GND))
    npn(d, s, QX, QY, fg, lw)
    d.text((QX - s(90), QY + s(80)), "2N2222A", font=font(s(18), "Bold"), fill=fg, anchor="mm")
    line((CX, QY + s(80)), (CX, GND))
    # coil + diode
    line((CX, QY - s(80)), (CX, s(310)))
    coil_v(d, s, CX, s(200), s(310), fg, lw)
    d.text((CX - s(36), s(255)), "Coil 70 Ω", font=font(s(18), "Bold"), fill=fg, anchor="rm")
    line((CX, s(200)), (CX, TOP))
    DX = CX + s(90)
    dot(CX, s(170)); line((CX, s(170)), (DX, s(170)))
    dot(CX, s(330)); line((CX, s(330)), (DX, s(330)))
    diode_v(d, s, DX, s(170), s(330), accent, lw)
    d.multiline_text((DX + s(26), s(215)), "1N4007\nflyback", font=font(s(17), "Bold"), fill=accent, anchor="lm")
    # 5 V supply
    SX = s(40)
    line((CX, TOP), (SX + s(110), TOP))
    d.text((SX + s(100), TOP), "+5 V", font=font(s(22), "Bold"), fill=accent, anchor="rm")
    line((IX, GND), (CX, GND))
    d.text((s(300), GND + s(10)), "GND (5 V side)", font=font(s(17), "Bold"), fill=fg, anchor="mt")
    # mechanical link
    for k in range(6):
        x0 = CX + s(36) + k * s(52)
        d.line([(x0, s(290)), (x0 + s(26), s(290))], fill=meter, width=max(2, lw - 1))
    # contacts
    KX = s(700)
    line((KX, s(330)), (KX, s(300)))                       # COM up to pivot
    d.line([(KX, s(300)), (KX - s(30), s(235))], fill=fg, width=lw)
    d.text((KX + s(14), s(330)), "COM", font=font(s(18), "Bold"), fill=accent, anchor="lm")
    NCX, NOX = KX - s(44), KX + s(44)
    line((NCX, s(232)), (NCX, s(170))); line((NCX, s(232)), (NCX + s(18), s(232)))
    line((NOX, s(225)), (NOX, s(170))); line((NOX, s(225)), (NOX - s(18), s(225)))
    d.text((NCX - s(10), s(200)), "NC", font=font(s(18), "Bold"), fill=accent, anchor="rm")
    d.text((NOX + s(10), s(200)), "NO", font=font(s(18), "Bold"), fill=accent, anchor="lm")
    d.text((NCX, s(162)), "(khaali)", font=font(s(15), "Medium"), fill=meter, anchor="mb")
    # load side: 12 V → COM, NO → lamp → back
    LX = s(985)
    line((NOX, s(170)), (NOX, TOP)); line((NOX, TOP), (s(880), TOP))
    lamp(d, s, s(920), TOP, s(36), accent, lw)
    line((s(956), TOP), (LX, TOP)); line((LX, TOP), (LX, s(300)))
    d.text((s(920), TOP + s(46)), "Lamp 12 V / 5 W", font=font(s(18), "Bold"), fill=accent, anchor="mt")
    battery_v(d, s, LX, s(340), accent, fg, lw, "12 V\nDC")
    line((LX, s(366)), (LX, s(460))); line((LX, s(460)), (KX, s(460))); line((KX, s(460)), (KX, s(330)))
    d.text((s(855), s(470)), "Load side (alag, isolated)", font=font(s(17), "Bold"), fill=meter, anchor="mt")
    d.rounded_rectangle([s(600), s(70), s(1095), s(505)], s(16), outline=meter, width=max(2, lw - 3))
    if label:
        d.text((s(20), s(16)), "RELAY DRIVER:  Arduino pin → transistor → coil → contacts", font=font(s(30), "Bold"), fill=accent)
        d.text((s(20), GND + s(46)), "Coil aur contacts ka electrical connection nahi — sirf magnet se switch", font=font(s(20), "Medium"), fill=meter)
    img.save(path)
    return img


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
    # hysteresis: contact state (0 = NC, 1 = NO)
    a1.plot([0, V_PICK, V_PICK, 5], [0, 0, 1, 1], color=c1, lw=2.6, label="Voltage badhate hue")
    a1.plot([5, V_DROP, V_DROP, 0], [1.03, 1.03, 0.03, 0.03], color=c2, lw=2.6, ls="--", label="Voltage ghatate hue")
    a1.annotate("", (V_PICK, 0.75), (V_PICK, 0.25), arrowprops=dict(arrowstyle="->", color=c1, lw=2))
    a1.annotate("", (V_DROP, 0.25), (V_DROP, 0.75), arrowprops=dict(arrowstyle="->", color=c2, lw=2))
    a1.text(V_PICK + 0.08, 0.5, f"Pick-up\n{V_PICK:.2f} V", color=c1, fontsize=fs, va="center")
    a1.text(V_DROP - 0.08, 0.5, f"Drop-out\n{V_DROP:.2f} V", color=c2, fontsize=fs, va="center", ha="right")
    a1.axvline(PULL_IN_MAX, color=fg, lw=1, ls=":"); a1.text(PULL_IN_MAX + 0.05, 0.15, "datasheet\nmax 3.75 V", color=fg, fontsize=fs - 1)
    a1.set_yticks([0, 1]); a1.set_yticklabels(["NC band\n(OFF)", "NO band\n(ON)"])
    a1.set_xlim(0, 5.2); a1.set_ylim(-0.25, 1.35)
    a1.set_xlabel("Coil voltage (V)", color=fg, fontsize=fs + 1)
    a1.set_title("Hysteresis: ON 3.4 V pe, OFF 1.3 V pe", color=fg, fontsize=fs + 1.5, pad=14); _style(a1, fg, bg)
    a1.legend(loc="upper left", frameon=False, fontsize=fs, labelcolor=fg)
    names = ["Coil current\n(5 V pe)", "Arduino pin\nabs. max", "Arduino pin\nrecommended", "Base current\n(RB 1.5 kΩ)"]
    vals = [I_COIL * 1e3, I_ARD_ABS, I_ARD_REC, ON["ib"]]
    cols = [sh, fg, c3, c1]
    b = a2.bar(names, vals, color=cols, width=0.6)
    for r, v in zip(b, vals): a2.text(r.get_x() + r.get_width() / 2, v + 1.5, f"{v:.1f} mA", ha="center", color=fg, fontsize=fs)
    a2.set_ylim(0, 82); a2.set_ylabel("Current (mA)", color=fg, fontsize=fs + 1)
    a2.tick_params(axis="x", labelsize=fs - 0.5)
    a2.set_title("Pin seedha coil nahi chala sakta", color=fg, fontsize=fs + 1.5, pad=14); _style(a2, fg, bg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    for r in SWEEP: print(r)
    for r in DRV: print(r)
    print("Icoil", round(I_COIL * 1e3, 1), "Pcoil", round(P_COIL, 3), "ICsat", round(IC_SAT * 1e3, 1), "IBmin", round(IB_MIN * 1e3, 3),
          "IBdes", round(IB_DES * 1e3, 2), "RB", round(RB_CALC), RB_STD, "Ilamp", round(I_LAMP, 3), "Imains", round(I_MAINS, 3),
          "gain", round(GAIN), "PQ mW", round(P_Q * 1e3, 1), "clamp", VCE_CLAMP)
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c.png", bg=(15, 23, 36, 255)); graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
    im = Image.new("RGB", (900, 420), (15, 23, 36)); draw_parts(ImageDraw.Draw(im), lambda v: v, 20, 160); im.save(f"{o}/t.png")
