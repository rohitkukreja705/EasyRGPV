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

# ---- ESP32 GPIO (3.3 V logic) -> RB -> BC547 (low-side) -> 12 V relay coil.  Contacts COM/NO switch a 12 V fan.
VCC = 12.0                          # relay + load supply
V_GPIO = 3.3                        # ESP32 GPIO HIGH (no load)
VOH_MIN = 0.8 * V_GPIO              # ESP32 datasheet: VOH min = 0.8 x VDD = 2.64 V  (worst case)
# SRD-12VDC-SL-C type relay: coil 400 Ω ±10 %, 0.36 W, pull-in <= 75 % (9.0 V), drop-out >= 10 % (1.2 V), contacts 10 A 30 VDC
R_COIL_DS, R_TOL = 400.0, 0.10
R_COIL = 396.0                      # sample DMM reading of the coil
PULL_IN_MAX, DROP_OUT_MIN = 0.75 * VCC, 0.10 * VCC
V_PICK, V_DROP = 8.2, 2.6           # sample measured pick-up / drop-out coil voltages (inside datasheet limits)
FAN_I = 0.20                        # 12 V DC fan, 0.2 A through NO contact
CONTACT_A, CONTACT_VDC = 10, 30

# ---- BC547B model (same Ebers-Moll saturation model as Components 05/07, BC547 numbers)
#  BC547: VCEO 45 V, IC max 100 mA, 500 mW; hFE (B group) 200..450, typ ~290; design uses the family minimum 110.
BF, BR, RC_INT = 290.0, 5.0, 1.0
HFE_MIN, HFE_TYP = 110, 290
VCEO, IC_MAX = 45.0, 0.100
NB, VBE_1MA = 1.3, 0.75             # IB = 1 mA at 0.75 V
ISB = 1e-3 / np.exp(VBE_1MA / (NB * VT))
def vbe(ib): return NB * VT * np.log(ib / ISB + 1)
def vce_model(ic, ib, bf_max=BF):
    bf = ic / ib
    return VT * np.log((1 + (bf + 1) / BR) / (1 - bf / bf_max)) + ic * RC_INT

def drive(vin, rb, rcoil=R_COIL, beta=BF):
    """IB, VBE, IC, VCE for input vin through rb (A, V)."""
    if vin <= 0.3: return 0.0, vin, 0.0, VCC
    ib = brentq(lambda i: vin - i * rb - vbe(i), 1e-15, vin / rb)
    f = lambda i: VCC - i * rcoil - vce_model(i, ib, beta)
    hi = beta * ib * (1 - 1e-12)
    ic = hi if f(hi) > 0 else brentq(f, 1e-15, hi)
    return ib, float(vbe(ib)), ic, VCC - ic * rcoil

# ---- design on paper (worst case)
VCE_SAT_DS, VBE_ON, OD = 0.2, 0.75, 4
IC_NEED = (VCC - VCE_SAT_DS) / R_COIL_DS                  # 29.5 mA
IC_NEED_WC = (VCC - VCE_SAT_DS) / (R_COIL_DS * (1 - R_TOL))  # coil at -10 % -> 32.8 mA
P_COIL = VCC ** 2 / R_COIL_DS
IB_MIN = IC_NEED / HFE_MIN
IB_DES = OD * IB_MIN
RB_CALC = (V_GPIO - VBE_ON) / IB_DES
E12 = [1000, 1200, 1500, 1800, 2200, 2700, 3300, 3900, 4700]
RB = max(x for x in E12 if x <= RB_CALC)                # 2.2 kΩ
IB_ACT = (V_GPIO - VBE_ON) / RB
IB_WC = (VOH_MIN - VBE_ON) / RB                          # GPIO sagging to 2.64 V
IC_AVAIL_WC = HFE_MIN * IB_WC
OD_WC = IC_AVAIL_WC / IC_NEED_WC
V_EMITTER_COIL = V_GPIO - VBE_ON                        # galti: relay in emitter -> only ~2.55 V on coil
VCE_CLAMP = VCC + 0.75                                  # 1N4007 VF at ~30 mA

# ---- sample readings
# Table 1: ON / OFF state (DMM)
STATES = []
for vin in (0.0, V_GPIO):
    ib, vb, ic, vce = drive(vin, RB)
    vc = ic * R_COIL
    STATES.append(dict(vin=vin, vbe=round(vb, 2) if ic > 0 else 0.0, ib=round(ib * 1e3, 2), ic=round(ic * 1e3, 1),
                       vce=round(vce, 2), vcoil=round(vc, 2), relay="ON (NO band)" if vc >= V_PICK else "OFF (NC band)",
                       fan="Chal raha" if vc >= V_PICK else "Band"))
OFF, ON = STATES
P_Q = ON["ic"] * ON["vce"]                              # mW
# Table 2: slowly raise Vin (variable supply instead of GPIO), then lower it -> pick-up / release input voltage
SW_V = [0.0, 0.5, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 1.0, 1.5, 2.0, 3.3]
SWEEP = []
for v in SW_V:
    ib, vb, ic, vce = drive(v, RB)
    SWEEP.append(dict(vin=v, ib=round(ib * 1e3, 3), ic=round(ic * 1e3, 1), vce=round(vce, 2), vcoil=round(ic * R_COIL, 2)))
def vin_for_vcoil(target):
    return brentq(lambda v: drive(v, RB)[2] * R_COIL - target, 0.4, 3.3)
VIN_PICK = vin_for_vcoil(V_PICK)                        # relay clicks ON
VIN_DROP = vin_for_vcoil(V_DROP)                        # relay releases (coming down)
VIN_SAT = brentq(lambda v: drive(v, RB)[3] - 0.3, 0.6, 3.3)  # VCE drops below 0.3 V
SH_ROWS = [r for r in SWEEP if r["vin"] in (0.0, 0.6, 0.7, 0.8, 0.9, 1.0, 1.5, 3.3)]
for r in SWEEP:
    r["st"] = "ON" if r["vcoil"] >= V_PICK else "OFF"


def _selfcheck():
    assert abs(IC_NEED * 1e3 - 29.5) < 0.05 and abs(IC_NEED_WC * 1e3 - 32.78) < 0.05
    assert abs(P_COIL - 0.36) < 1e-9
    assert RB == 2200 and 2200 <= RB_CALC < 2700
    assert V_DROP >= DROP_OUT_MIN and V_PICK <= PULL_IN_MAX and V_DROP < V_PICK
    assert abs(R_COIL - R_COIL_DS) <= R_TOL * R_COIL_DS
    assert ON["vce"] < 0.2 and ON["relay"].startswith("ON") and OFF["ic"] == 0 and OFF["vce"] == VCC
    assert IC_AVAIL_WC > 2.5 * IC_NEED_WC                 # worst case still saturates hard
    assert ON["ic"] * 1e-3 < IC_MAX and VCE_CLAMP < VCEO and P_Q < 10
    assert ON["ib"] < 2.0                                # tiny load on the GPIO
    assert V_EMITTER_COIL < V_DROP < V_PICK              # emitter-relay never even holds
    assert 0.6 < VIN_DROP < VIN_PICK < 1.0 < VOH_MIN
    assert FAN_I < CONTACT_A and VCC <= CONTACT_VDC
    assert all(SWEEP[k]["ic"] <= SWEEP[k + 1]["ic"] for k in range(len(SWEEP) - 1))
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
    d.rectangle([x - s(26), y0, x + s(26), y1], outline=color, width=lw)
    d.line([(x - s(26), y1), (x + s(26), y0)], fill=color, width=max(2, lw - 2))


def diode_v(d, s, x, y0, y1, color, lw):
    """diode pointing UP (cathode at top, y0)"""
    m = (y0 + y1) // 2
    d.line([(x, y0), (x, m - s(14))], fill=color, width=lw); d.line([(x, m + s(14)), (x, y1)], fill=color, width=lw)
    d.polygon([(x - s(16), m + s(14)), (x + s(16), m + s(14)), (x, m - s(12))], fill=color)
    d.line([(x - s(16), m - s(14)), (x + s(16), m - s(14))], fill=color, width=lw)


def resistor_h(d, s, x0, x1, y, color, lw):
    n = 6; w = (x1 - x0) / n
    pts = [(x0, y)] + [(x0 + w * (k + 0.5), y + (s(16) if k % 2 else -s(16))) for k in range(n)] + [(x1, y)]
    d.line(pts, fill=color, width=lw, joint="curve")


def battery_v(d, s, x, mid, accent, fg, lw, lab):
    for k, (w, off) in enumerate([(s(40), -s(26)), (s(20), -s(9)), (s(40), s(9)), (s(20), s(26))]):
        d.line([(x - w, mid + off), (x + w, mid + off)], fill=accent if k % 2 == 0 else fg, width=max(3, lw - (0 if k % 2 == 0 else 1)))
    d.text((x + s(50), mid - s(30)), "+", font=font(s(26), "Bold"), fill=accent, anchor="mm")
    d.multiline_text((x + s(50), mid + s(8)), lab, font=font(s(20), "Bold"), fill=fg, anchor="lm")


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
    IX = s(70)
    # ESP32 GPIO
    d.rounded_rectangle([IX - s(56), QY - s(44), IX + s(56), QY + s(44)], s(8), outline=accent, width=lw)
    d.multiline_text((IX, QY), "ESP32\nGPIO\n0 / 3.3 V", font=font(s(16), "Bold"), fill=accent, anchor="mm", align="center")
    line((IX + s(56), QY), (s(150), QY))
    resistor_h(d, s, s(150), s(250), QY, accent, lw)
    d.text((s(200), QY - s(28)), "RB 2.2 kΩ", font=font(s(19), "Bold"), fill=accent, anchor="mb")
    line((s(250), QY), (QX - s(60), QY))
    line((IX, QY + s(44)), (IX, GND))
    npn(d, s, QX, QY, fg, lw)
    d.text((QX - s(100), QY + s(76)), "BC547", font=font(s(18), "Bold"), fill=fg, anchor="mm")
    line((CX, QY + s(80)), (CX, GND))
    # coil + flyback diode
    line((CX, QY - s(80)), (CX, s(310)))
    coil_v(d, s, CX, s(200), s(310), fg, lw)
    d.multiline_text((CX - s(36), s(255)), "Coil\n400 Ω", font=font(s(18), "Bold"), fill=fg, anchor="rm", align="right")
    line((CX, s(200)), (CX, TOP))
    DX = CX + s(90)
    dot(CX, s(170)); line((CX, s(170)), (DX, s(170)))
    dot(CX, s(330)); line((CX, s(330)), (DX, s(330)))
    diode_v(d, s, DX, s(170), s(330), accent, lw)
    d.multiline_text((DX + s(24), s(205)), "1N4007", font=font(s(17), "Bold"), fill=accent, anchor="lm")
    # 12 V supply (far right, so the coil -> contact link crosses nothing)
    BX = s(1060)
    line((CX, TOP), (BX, TOP)); line((BX, TOP), (BX, s(289)))
    for k, (w, off) in enumerate([(s(34), -s(26)), (s(17), -s(9)), (s(34), s(9)), (s(17), s(26))]):
        d.line([(BX - w, s(315) + off), (BX + w, s(315) + off)], fill=accent if k % 2 == 0 else fg, width=max(3, lw - (0 if k % 2 == 0 else 1)))
    d.text((BX + s(26), s(276)), "+", font=font(s(24), "Bold"), fill=accent, anchor="mm")
    d.multiline_text((BX - s(42), s(315)), "12 V\nDC", font=font(s(20), "Bold"), fill=fg, anchor="rm", align="right")
    line((BX, s(341)), (BX, GND))
    d.text((s(470), TOP - s(12)), "+12 V", font=font(s(22), "Bold"), fill=accent, anchor="mb")
    # mechanical link coil -> blade
    KX = s(790)
    for k in range(7):
        x0 = CX + s(36) + k * s(52)
        if x0 + s(26) < KX - s(24):
            d.line([(x0, s(262)), (x0 + s(26), s(262))], fill=meter, width=max(2, lw - 1))
    # contacts: COM from +12 V rail, blade resting on NC; NO -> fan -> GND
    line((KX, TOP), (KX, s(200)))
    dot(KX, TOP)
    d.line([(KX, s(200)), (KX - s(30), s(262))], fill=fg, width=lw)
    d.text((KX + s(12), s(160)), "COM", font=font(s(18), "Bold"), fill=accent, anchor="lm")
    NCX, NOX = KX - s(44), KX + s(44)
    line((NCX, s(266)), (NCX, s(330))); line((NCX, s(266)), (NCX + s(18), s(266)))
    line((NOX, s(272)), (NOX, s(330))); line((NOX, s(272)), (NOX - s(18), s(272)))
    d.text((NCX - s(8), s(300)), "NC", font=font(s(18), "Bold"), fill=accent, anchor="rm")
    d.text((NOX + s(10), s(300)), "NO", font=font(s(18), "Bold"), fill=accent, anchor="lm")
    d.text((NCX, s(338)), "(khaali)", font=font(s(15), "Medium"), fill=meter, anchor="mt")
    FX = s(930)
    line((NOX, s(330)), (NOX, s(360))); line((NOX, s(360)), (FX, s(360))); line((FX, s(360)), (FX, s(384)))
    d.ellipse([FX - s(36), s(384), FX + s(36), s(456)], outline=accent, width=lw)
    d.text((FX, s(420)), "M", font=font(s(30), "Bold"), fill=accent, anchor="mm")
    d.multiline_text((FX - s(46), s(420)), "12 V fan\n0.2 A", font=font(s(17), "Bold"), fill=accent, anchor="rm", align="right")
    line((FX, s(456)), (FX, GND))
    # ground rail = common ground
    line((IX, GND), (BX, GND), c=red)
    for x in (IX, CX, BX, FX): d.ellipse([x - s(8), GND - s(8), x + s(8), GND + s(8)], fill=red)
    d.text((s(450), GND + s(14)), "COMMON GND  (ESP32 GND + 12 V ka minus)", font=font(s(18), "Bold"), fill=red, anchor="mt")
    if label:
        d.text((s(20), s(16)), "ESP32 3.3 V → BC547 → 12 V relay → fan", font=font(s(30), "Bold"), fill=accent)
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
    v = np.linspace(0, 3.3, 400)
    vc = [drive(x, RB)[2] * R_COIL for x in v]
    a1.axvspan(0, 0.55, color=fg, alpha=0.06); a1.axvspan(VIN_SAT, 3.3, color=c3, alpha=0.10)
    a1.plot(v, vc, color=c2, lw=2.4, label="Coil voltage")
    a1.plot([r["vin"] for r in SWEEP], [r["vcoil"] for r in SWEEP], "o", color=c1, ms=6, label="Sample readings")
    a1.axhline(V_PICK, color=sh, ls="--", lw=1.3); a1.axhline(V_DROP, color=c2, ls=":", lw=1.3)
    a1.text(1.55, V_PICK + 0.25, f"Pick-up {V_PICK:.1f} V → click ON at Vin ≈ {VIN_PICK:.2f} V", color=sh, fontsize=fs - 0.5)
    a1.text(1.55, V_DROP + 0.25, f"Drop-out {V_DROP:.1f} V → OFF at Vin ≈ {VIN_DROP:.2f} V", color=c2, fontsize=fs - 0.5)
    a1.text(0.04, 6.2, "Cut-off", color=fg, fontsize=fs, rotation=90)
    a1.text(VIN_SAT + 0.05, 1.0, "Saturation (VCE < 0.3 V)", color=c3, fontsize=fs)
    a1.set_xlim(0, 3.4); a1.set_ylim(0, 13)
    a1.set_xlabel("Input voltage Vin (V)", color=fg, fontsize=fs + 1); a1.set_ylabel("Coil voltage (V)", color=fg, fontsize=fs + 1)
    a1.set_title("Relay 1 V se pehle hi ON — 3.3 V pe pura margin", color=fg, fontsize=fs + 1.5, pad=12); _style(a1, fg, bg)
    a1.legend(loc="center right", frameon=False, fontsize=fs - 0.5, labelcolor=fg)
    names = ["Coil ko chahiye\n(400 Ω)", "Coil ko chahiye\n(worst, 360 Ω)", "hFE(min) × IB\n@ 2.64 V (worst)"]
    vals = [IC_NEED * 1e3, IC_NEED_WC * 1e3, IC_AVAIL_WC * 1e3]
    b = a2.bar(names, vals, color=[c2, sh, c3], width=0.6)
    for r, x in zip(b, vals): a2.text(r.get_x() + r.get_width() / 2, x + 2.5, f"{x:.1f} mA", ha="center", color=fg, fontsize=fs)
    a2.set_ylim(0, 112); a2.set_ylabel("Collector current (mA)", color=fg, fontsize=fs + 1)
    a2.tick_params(axis="x", labelsize=fs - 0.5)
    a2.set_title(f"hFE × IB ≫ coil current → hard saturation ({OD_WC:.1f}× worst)", color=fg, fontsize=fs + 1.5, pad=12); _style(a2, fg, bg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    for r in STATES: print(r)
    for r in SWEEP: print(r)
    print("IC_NEED", IC_NEED * 1e3, "WC", IC_NEED_WC * 1e3, "IBmin", IB_MIN * 1e3, "IBdes", IB_DES * 1e3, "RBcalc", RB_CALC, "RB", RB,
          "IBact", IB_ACT * 1e3, "IBwc", IB_WC * 1e3, "ICwc", IC_AVAIL_WC * 1e3, "OD_WC", OD_WC, "PQ", P_Q,
          "Vpick", VIN_PICK, "Vdrop", VIN_DROP, "Vsat", VIN_SAT, "emit", V_EMITTER_COIL, "typ", HFE_TYP * IB_ACT * 1e3)
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c.png", bg=(15, 23, 36, 255)); graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
