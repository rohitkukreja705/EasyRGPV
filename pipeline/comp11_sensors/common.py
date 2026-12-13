from PIL import Image, ImageDraw, ImageFont
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

VCC = 5.0
ADC_MAX = 1023              # Arduino UNO, 10-bit, 5 V reference
R_FIX = 10e3                # top resistor of every divider (5 V — 10k — A-pin — sensor — GND)
def adc(v): return round(v / VCC * ADC_MAX)
def divider(r): return VCC * r / (r + R_FIX)

# ---- LDR (GL5528): 10–20 kΩ at 10 lux, gamma ≈ 0.6, dark ≥ 1 MΩ
R10, GAMMA, R_DARK = 15e3, 0.6, 1.0e6
def r_ldr(lux): return R_DARK if lux == 0 else R10 * (lux / 10.0) ** (-GAMMA)
LUX = [0, 1, 10, 100, 1000]
LUX_NAME = {0: "Andhera (dark)", 1: "Raat, chaand", 10: "Kamre ki dim light", 100: "Tube light", 1000: "Khidki ke paas din"}
LDR = []
for lx in LUX:
    r = r_ldr(lx); v = divider(r)
    LDR.append(dict(lux=lx, name=LUX_NAME[lx], r=r, v=v, adc=adc(v)))

# ---- NTC thermistor 10 kΩ @ 25 °C, B = 3950
R25, BETA, T25 = 10e3, 3950.0, 298.15
def r_ntc(tc): return R25 * math.exp(BETA * (1 / (tc + 273.15) - 1 / T25))
def t_from_r(r): return 1 / (1 / T25 + math.log(r / R25) / BETA) - 273.15
TEMPS = [25.0, 40.0, 60.0, 80.0]
NTC = []
for tc in TEMPS:
    r = r_ntc(tc); v = divider(r); a = adc(v)
    va = a / ADC_MAX * VCC; ra = R_FIX * va / (VCC - va)          # back-calculate from ADC count
    NTC.append(dict(t=tc, r=r, v=v, adc=a, t_back=t_from_r(ra)))

# ---- HC-SR04 ultrasonic: 40 kHz, 2–400 cm, d = t × v / 2
V_SOUND = 343.0             # m/s at ~20 °C
CM_PER_US = V_SOUND * 100 / 1e6          # 0.0343 cm/µs
DIST = [10, 25, 50, 100, 200]
SONAR = []
for dcm in DIST:
    t = round(2 * dcm / CM_PER_US)                                # echo pulse width (µs)
    SONAR.append(dict(d=dcm, t=t, d_back=t * CM_PER_US / 2))
US_PER_CM = 2 / CM_PER_US                                         # ≈ 58.3 µs per cm

# ---- IR obstacle module (FC-51 type): OUT LOW = obstacle; range set by onboard pot
IR_RANGE = {"White": 15, "Black": 4}       # cm, sample with pot at mid position
IR_D = [3, 8, 12, 20]
IR = [dict(d=dd, white="LOW" if dd <= IR_RANGE["White"] else "HIGH", black="LOW" if dd <= IR_RANGE["Black"] else "HIGH") for dd in IR_D]

# ---- Capacitive soil moisture v1.2 (analog, LOWER = wetter); two-point calibration
ADC_DRY, ADC_WET = 600, 280                 # sample: in air / in water
SOIL_ADC = [("Hawa (calib. dry)", 600), ("Sookhi mitti", 560), ("Thodi nam", 430), ("Geeli mitti", 330), ("Paani (calib. wet)", 280)]
def moist(a): return (ADC_DRY - a) / (ADC_DRY - ADC_WET) * 100
SOIL = [dict(name=n, adc=a, v=a / ADC_MAX * VCC, pct=moist(a)) for n, a in SOIL_ADC]


def _selfcheck():
    assert all(LDR[k]["r"] > LDR[k + 1]["r"] for k in range(len(LDR) - 1))       # more light → less R
    assert all(LDR[k]["v"] > LDR[k + 1]["v"] for k in range(len(LDR) - 1))       # LDR at bottom → dark = high V
    l10 = [r for r in LDR if r["lux"] == 10][0]
    assert abs(l10["v"] - 3.0) < 1e-9 and l10["adc"] == 614
    assert abs(r_ntc(25) - 10e3) < 1e-6 and all(NTC[k]["r"] > NTC[k + 1]["r"] for k in range(len(NTC) - 1))
    for r in NTC: assert abs(r["t_back"] - r["t"]) < 0.6                          # ADC quantisation error small
    assert abs(US_PER_CM - 58.3) < 0.1
    for r in SONAR: assert abs(r["d_back"] - r["d"]) < 0.02
    assert abs(SOIL[0]["pct"]) < 1e-9 and abs(SOIL[-1]["pct"] - 100) < 1e-9
    assert IR[1]["white"] == "LOW" and IR[1]["black"] == "HIGH"
_selfcheck()


# ---------------- drawings
def resistor_v(d, s, x, y0, y1, color, lw):
    n = 6; h = (y1 - y0) / n
    pts = [(x, y0)] + [(x + (s(12) if k % 2 else -s(12)), y0 + h * (k + 0.5)) for k in range(n)] + [(x, y1)]
    d.line(pts, fill=color, width=lw, joint="curve")


def hline_hop(d, s, x0, x1, y, xh, color, lw):
    r = s(12)
    d.line([(x0, y), (xh - r, y)], fill=color, width=lw)
    d.arc([xh - r, y - r, xh + r, y + r], 180, 360, fill=color, width=lw)
    d.line([(xh + r, y), (x1, y)], fill=color, width=lw)


def ldr_sym(d, s, x, y0, y1, color, accent, lw):
    resistor_v(d, s, x, y0, y1, color, lw)
    ym = (y0 + y1) // 2; r = s(34)
    d.ellipse([x - r, ym - r, x + r, ym + r], outline=color, width=max(2, lw - 1))
    for k in (0, 1):                      # two incoming light arrows
        ax, ay = x - s(70) + k * s(18), ym - s(60) + k * s(14)
        bx, by = x - s(36) + k * s(14), ym - s(26) + k * s(14)
        d.line([(ax, ay), (bx, by)], fill=accent, width=max(2, lw - 1))
        d.polygon([(bx, by), (bx - s(12), by - s(2)), (bx - s(2), by - s(12))], fill=accent)


def ntc_sym(d, s, x, y0, y1, color, accent, lw):
    d.rectangle([x - s(14), y0, x + s(14), y1], outline=color, width=lw)
    d.line([(x - s(28), y1 + s(10)), (x + s(28), y0 - s(10))], fill=accent, width=max(2, lw - 1))
    d.line([(x - s(28), y1 + s(10)), (x - s(42), y1 + s(10))], fill=accent, width=max(2, lw - 1))
    d.text((x + s(22), y1 - s(4)), "−t°", font=font(s(16), "Bold"), fill=accent, anchor="lb")


def module(d, s, x0, y0, x1, y1, name, pins, color, accent, lab):
    d.rounded_rectangle([x0, y0, x1, y1], s(10), outline=lab, width=max(2, s(3)), fill=(20, 40, 70) if color[0] > 128 else (225, 236, 250))
    d.text((x0 + s(14), y0 + s(10)), name, font=font(s(18), "Bold"), fill=accent, anchor="la")
    d.text((x0 + s(14), y1 - s(10)), pins, font=font(s(14), "Medium"), fill=color, anchor="lb")


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter_c=(88, 166, 255), label=True):
    W0, H0 = 1100, 600
    W = int(W0 * scale); H = int(H0 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(4))
    def line(a, b, c=fg, w=lw): d.line([a, b], fill=c, width=w)
    def dot(x, y, c=fg): d.ellipse([x - s(7), y - s(7), x + s(7), y + s(7)], fill=c)
    fl = font(s(17), "Bold"); fm = font(s(15), "Medium")
    # Arduino block
    AX0, AX1, AY0, AY1 = s(440), s(620), s(110), s(550)
    d.rounded_rectangle([AX0, AY0, AX1, AY1], s(14), outline=meter_c, width=lw)
    d.multiline_text(((AX0 + AX1) // 2, s(330)), "Arduino\nUNO\n5 V\nADC\n0–1023", font=font(s(19), "Bold"), fill=meter_c, anchor="mm", align="center")
    def pin(x, y, nm, side):
        d.rectangle([x - s(8), y - s(8), x + s(8), y + s(8)], fill=(200, 200, 205))
        if side == "l": d.text((x + s(14), y), nm, font=fl, fill=accent, anchor="lm")
        else: d.text((x - s(14), y), nm, font=fl, fill=accent, anchor="rm")
    TOP, BOT = s(150), s(520)
    Y_A0, Y_A1 = s(300), s(420)
    # left: two dividers
    line((s(60), TOP), (AX0, TOP)); line((s(60), BOT), (AX0, BOT))
    d.text((s(60), TOP - s(12)), "+5 V", font=fl, fill=accent, anchor="lb")
    d.text((s(60), BOT + s(12)), "GND", font=fl, fill=fg, anchor="lt")
    LX, NX = s(150), s(300)
    for X, ynode, sym in ((LX, Y_A0, "ldr"), (NX, Y_A1, "ntc")):
        dot(X, TOP); resistor_v(d, s, X, TOP + s(30), ynode - s(40), fg, lw)
        line((X, TOP), (X, TOP + s(30))); line((X, ynode - s(40)), (X, ynode)); dot(X, ynode)
        d.text((X + s(18), (TOP + ynode) // 2 - s(5)), "10k", font=fl, fill=fg, anchor="lm")
        if sym == "ldr":
            line((X, ynode), (X, ynode + s(30))); ldr_sym(d, s, X, ynode + s(30), ynode + s(130), fg, accent, lw); line((X, ynode + s(130)), (X, BOT))
            d.text((X + s(40), ynode + s(80)), "LDR", font=fl, fill=accent, anchor="lm")
        else:
            line((X, ynode), (X, ynode + s(25))); ntc_sym(d, s, X, ynode + s(25), ynode + s(80), fg, accent, lw); line((X, ynode + s(80)), (X, BOT))
            d.text((X - s(48), ynode + s(52)), "NTC 10k", font=fl, fill=accent, anchor="rm")
        dot(X, BOT)
    hline_hop(d, s, LX, AX0, Y_A0, NX, fg, lw)
    line((NX, Y_A1), (AX0, Y_A1))
    pin(AX0, TOP, "5V", "l"); pin(AX0, Y_A0, "A0", "l"); pin(AX0, Y_A1, "A1", "l"); pin(AX0, BOT, "GND", "l")
    # right: modules
    MX0, MX1 = s(720), s(1085)
    Y_D2, Y_D9, Y_D10, Y_A2 = s(165), s(285), s(335), s(475)
    module(d, s, MX0, s(115), MX1, s(215), "IR obstacle (FC-51)", "VCC→5V  GND→GND  OUT (LOW = cheez)", fg, accent, meter_c)
    module(d, s, MX0, s(245), MX1, s(395), "Ultrasonic HC-SR04", "VCC→5V  TRIG  ECHO  GND", fg, accent, meter_c)
    for cx in (s(960), s(1035)):
        d.ellipse([cx - s(30), s(275), cx + s(30), s(335)], outline=fg, width=max(2, lw - 1))
        d.ellipse([cx - s(14), s(291), cx + s(14), s(319)], outline=fg, width=2)
    module(d, s, MX0, s(425), MX1, s(540), "Soil moisture (capacitive)", "VCC→5V  GND→GND  AOUT", fg, accent, meter_c)
    for (yy, nm, mn) in ((Y_D2, "D2", "OUT"), (Y_D9, "D9", "TRIG"), (Y_D10, "D10", "ECHO"), (Y_A2, "A2", "AOUT")):
        line((AX1, yy), (MX0, yy)); pin(AX1, yy, nm, "r")
        d.text((MX0 - s(8), yy - s(6)), mn, font=fm, fill=meter_c, anchor="rb")
    if label:
        d.text((s(20), s(14)), "5 sensors, 1 Arduino:  divider (LDR, NTC) + modules", font=font(s(28), "Bold"), fill=accent)
    img.save(path)
    return img


def draw_parts(d, s, x, y, fg=(230, 236, 245), accent=(255, 196, 61), lab=(88, 166, 255)):
    """pictorial row: LDR, NTC bead, HC-SR04 eyes"""
    # LDR disc
    cx = x - s(260)
    d.ellipse([cx - s(55), y - s(55), cx + s(55), y + s(55)], fill=(214, 120, 60), outline=(240, 240, 240), width=3)
    for k in range(5):
        yy = y - s(36) + k * s(18)
        d.arc([cx - s(40), yy - s(9), cx + s(40), yy + s(9)], 0, 180 if k % 2 else 360, fill=(250, 220, 120), width=3)
    d.line([(cx - s(16), y + s(55)), (cx - s(16), y + s(150))], fill=(200, 200, 205), width=4)
    d.line([(cx + s(16), y + s(55)), (cx + s(16), y + s(150))], fill=(200, 200, 205), width=4)
    d.text((cx, y + s(170)), "LDR", font=font(s(22), "Bold"), fill=accent, anchor="mt")
    # NTC bead
    nx = x - s(70)
    d.ellipse([nx - s(30), y - s(20), nx + s(30), y + s(40)], fill=(30, 60, 160), outline=(240, 240, 240), width=3)
    d.text((nx, y + s(10)), "103", font=font(s(16), "Bold"), fill=(240, 240, 240), anchor="mm")
    d.line([(nx - s(10), y + s(40)), (nx - s(10), y + s(150))], fill=(200, 200, 205), width=4)
    d.line([(nx + s(10), y + s(40)), (nx + s(10), y + s(150))], fill=(200, 200, 205), width=4)
    d.text((nx, y + s(170)), "NTC", font=font(s(22), "Bold"), fill=accent, anchor="mt")
    # HC-SR04
    hx = x + s(40)
    d.rounded_rectangle([hx, y - s(60), hx + s(260), y + s(70)], s(8), fill=(20, 80, 160), outline=(240, 240, 240), width=3)
    for cxx in (hx + s(60), hx + s(200)):
        d.ellipse([cxx - s(48), y - s(45), cxx + s(48), y + s(51)], fill=(180, 185, 195), outline=(60, 60, 60), width=3)
        d.ellipse([cxx - s(30), y - s(27), cxx + s(30), y + s(33)], fill=(50, 52, 58))
    for k in range(4):
        px = hx + s(85) + k * s(30)
        d.rectangle([px - s(4), y + s(70), px + s(4), y + s(130)], fill=(200, 200, 205))
    d.text((hx + s(130), y + s(170)), "HC-SR04", font=font(s(22), "Bold"), fill=accent, anchor="mt")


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
    lx = np.logspace(0, 3, 100)
    a1.loglog(lx, [r_ldr(v) / 1e3 for v in lx], color=c1, lw=2.4, label="LDR resistance")
    pts = [r for r in LDR if r["lux"] > 0]
    a1.loglog([r["lux"] for r in pts], [r["r"] / 1e3 for r in pts], "o", color=c1, ms=7)
    for r in pts:
        a1.annotate(f"A0 {r['v']:.2f} V", (r["lux"], r["r"] / 1e3), textcoords="offset points", xytext=(8, 6), color=c2, fontsize=fs)
    from matplotlib.ticker import FuncFormatter
    fmt = FuncFormatter(lambda v, _: f"{v:g}")
    a1.xaxis.set_major_formatter(fmt); a1.yaxis.set_major_formatter(fmt)
    a1.set_xlim(0.7, 2500)
    a1.set_xlabel("Light (lux, log)", color=fg, fontsize=fs + 1); a1.set_ylabel("R (kΩ, log)", color=fg, fontsize=fs + 1)
    a1.set_title("LDR: roshni 10× → R ~4× kam", color=fg, fontsize=fs + 1.5, pad=12); _style(a1, fg, bg)
    a1.legend(loc="lower left", frameon=False, fontsize=fs, labelcolor=fg)
    tx = np.linspace(0, 100, 200)
    a2.plot(tx, [r_ntc(t) / 1e3 for t in tx], color=sh, lw=2.4, label="NTC 10k, B 3950")
    a2.plot([r["t"] for r in NTC], [r["r"] / 1e3 for r in NTC], "o", color=sh, ms=7)
    for r in NTC:
        a2.annotate(f"{r['r'] / 1e3:.2f}k", (r["t"], r["r"] / 1e3), textcoords="offset points", xytext=(8, 6), color=fg, fontsize=fs)
    a2.set_xlim(0, 100); a2.set_ylim(0, 35)
    a2.set_xlabel("Temperature (°C)", color=fg, fontsize=fs + 1); a2.set_ylabel("R (kΩ)", color=fg, fontsize=fs + 1)
    a2.set_title("NTC: garam → R kam (non-linear)", color=fg, fontsize=fs + 1.5, pad=12); _style(a2, fg, bg)
    a2.legend(loc="upper right", frameon=False, fontsize=fs, labelcolor=fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    for t in (LDR, NTC, SONAR, IR, SOIL):
        for r in t: print(r)
    print("us/cm", round(US_PER_CM, 2))
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c.png", bg=(15, 23, 36, 255)); graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
    im = Image.new("RGB", (800, 460), (15, 23, 36)); draw_parts(ImageDraw.Draw(im), lambda v: v, 400, 160); im.save(f"{o}/t.png")
