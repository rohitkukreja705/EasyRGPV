from PIL import Image, ImageDraw, ImageFont
import math, itertools, datetime as dt
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- news facts (each in >= 2 sources; links in upload-text)
#  Business Today 18 Dec 2026, All India Radio (newsonair) 18 Dec 2026, ANI via NewKerala 18 Dec 2026,
#  Indian Masterminds 19 Dec 2026, IndianWeb2 20 Dec 2026
D_LAUNCH = dt.date(2026, 12, 18)       # "Design pillar ... launched today" (BT 18 Dec; AIR 18 Dec; ANI 18 Dec)
TARGET_COS = 200                       # at least 200 companies & startups in chip design (BT, ANI, IM)
SHARE_NOW, SHARE_2032 = 20, 40         # % of global chip-design workforce (ANI: "40 % by 2032, up from 20 %"; IM; AIR 40 %)
TOP5_YEARS = 10                        # Indian fabless co. in global top 5 within a decade (AIR, ANI, IM: by 2037)
TRAINED = 100_000                      # >1 lakh trained in ~4 yrs vs 85,000 target (AIR, ANI, IM)
TRAIN_TARGET = 85_000
CHIPS_SHOWN = 10                       # 10 DLI-supported chips unveiled (IM, IndianWeb2)
TAPEOUTS = 440; TAPE_SCL = 260         # Semicon 1.0 design results (IM, IndianWeb2)
EDA_HOURS_CR = 5.5; EDA_ORGS = 510
CHIPS = [  # (company, what, node) — same in IM and IndianWeb2
    ("Netrasemi", "Edge-AI video chip (face recog., driver monitoring)", "12 nm"),
    ("MOSart", "EV battery-management chip, 36 cells", "—"),
    ("IndieSemic", "Secure 64-bit microcontroller (IoT, drones)", "55 nm"),
    ("Vervesemi", "Motor-driver + sensing mixed-signal chips", "—"),
    ("Fermionic", "X-band (8–12 GHz) beamformer: radar, satcom", "—"),
]
assert dt.date(2026, 12, 21) - D_LAUNCH <= dt.timedelta(days=14)

# ---- the technology (example values, computed)
# 1) RTL -> gates: y = (a & b) | c
def f_rtl(a, b, c): return (a & b) | c
def f_naive(a, b, c):  # AND2 = NAND2+INV, OR2 = NOR2+INV
    return (a & b) | c
def f_aoi(a, b, c):    # AOI21 gives ~((a&b)|c), then an inverter
    aoi = 1 - ((a & b) | c); return 1 - aoi
COMBOS = list(itertools.product((0, 1), repeat=3))
EQUIV = all(f_rtl(*x) == f_aoi(*x) == f_naive(*x) for x in COMBOS)
T_NAND2, T_NOR2, T_INV, T_AOI21 = 4, 4, 2, 6
T_NAIVE = (T_NAND2 + T_INV) + (T_NOR2 + T_INV)        # 12
T_OPT = T_AOI21 + T_INV                               # 8
SAVE = 1 - T_OPT / T_NAIVE                            # 33 %
# 2) timing: max clock from the longest path
GATE_PS = 40                                          # example gate delay
DEPTH = 20
T_PATH_NS = DEPTH * GATE_PS / 1000                    # 0.8 ns
F_MAX_GHZ = 1 / T_PATH_NS                             # 1.25 GHz
# 3) verification: exhaustive test of a 32-bit adder (two 32-bit inputs)
TESTS_PER_S = 1e9
YEAR_S = 365.25 * 24 * 3600
YRS_32 = 2 ** 64 / TESTS_PER_S / YEAR_S               # ~585 years
SEC_8 = 2 ** 16 / TESTS_PER_S                         # 8-bit adder: 65 µs
# 4) wafer: dies per 300 mm wafer and yield (Poisson, D0 defects / cm^2)
WAFER_MM = 300; D0 = 0.1
def dpw(area_mm2, d=WAFER_MM): return math.pi * (d / 2) ** 2 / area_mm2 - math.pi * d / math.sqrt(2 * area_mm2)
def yld(area_mm2, d0=D0): return math.exp(-d0 * area_mm2 / 100)
A_EX = 100
DPW_EX = dpw(A_EX); Y_EX = yld(A_EX); GOOD_EX = DPW_EX * Y_EX
A_BIG = 400; DPW_BIG = dpw(A_BIG); Y_BIG = yld(A_BIG); GOOD_BIG = DPW_BIG * Y_BIG


def _selfcheck():
    assert EQUIV and T_NAIVE == 12 and T_OPT == 8 and abs(SAVE - 1 / 3) < 1e-12
    assert abs(T_PATH_NS - 0.8) < 1e-12 and abs(F_MAX_GHZ - 1.25) < 1e-12
    assert 584 < YRS_32 < 585 and abs(SEC_8 - 65.536e-6) < 1e-12
    assert 640 < DPW_EX < 641 and abs(Y_EX - 0.9048) < 1e-4 and 579 < GOOD_EX < 580
    assert 143 < DPW_BIG < 144 and 96 < GOOD_BIG < 97
    assert SHARE_2032 == 2 * SHARE_NOW and TRAINED > TRAIN_TARGET and TAPE_SCL < TAPEOUTS
_selfcheck()


# ---------------- drawings
def arr(d, s, a, b, color, lw, head=18):
    d.line([a, b], fill=color, width=lw)
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); L = s(head)
    d.polygon([b, (b[0] - L * math.cos(ang - 0.45), b[1] - L * math.sin(ang - 0.45)),
               (b[0] - L * math.cos(ang + 0.45), b[1] - L * math.sin(ang + 0.45))], fill=color)


def box(d, s, x0, y0, x1, y1, title, sub, color, fill, lw, tf, sf, fg):
    d.rounded_rectangle([x0, y0, x1, y1], s(14), outline=color, width=lw, fill=fill)
    d.text(((x0 + x1) // 2, y0 + s(28)), title, font=tf, fill=color, anchor="mm")
    if sub: d.multiline_text(((x0 + x1) // 2, y0 + s(54)), sub, font=sf, fill=fg, anchor="ma", align="center", spacing=s(3))


def flow(d, s, fg, accent, blue, green, red, fill, lw):
    tf = font(s(19), "Bold"); sf = font(s(14), "Medium")
    top = [("1. Spec", "kya karna hai,\nkitni power, speed"), ("2. RTL code", "Verilog me\nlogic likho"),
           ("3. Verification", "crore tests se\nbug dhoondo"), ("4. Synthesis", "code → gates\n(netlist)")]
    bot = [("5. Place & Route", "gates ko chip pe\nrakho, taar jodo"), ("6. Signoff", "timing, power,\nrules check"),
           ("7. Tape-out", "GDSII file\nfoundry ko"), ("8. Fab + Test", "wafer → die →\npackage → test")]
    xs = [s(30 + k * 265) for k in range(4)]
    for k, (t, sub) in enumerate(top):
        box(d, s, xs[k], s(85), xs[k] + s(225), s(200), t, sub, accent if k < 3 else blue, fill, lw, tf, sf, fg)
        if k: arr(d, s, (xs[k] - s(38), s(142)), (xs[k] - s(4), s(142)), fg, lw)
    for k, (t, sub) in enumerate(bot):
        x = xs[3 - k]
        c = blue if k < 2 else (green if k == 2 else red)
        box(d, s, x, s(270), x + s(225), s(385), t, sub, c, fill, lw, tf, sf, fg)
        if k: arr(d, s, (x + s(263), s(327)), (x + s(229), s(327)), fg, lw)
    arr(d, s, (xs[3] + s(112), s(200)), (xs[3] + s(112), s(266)), fg, lw)
    # fabless bracket
    d.line([(s(30), s(410)), (s(30) + s(3 * 265 + 225) - s(265), s(410))], fill=accent, width=lw)
    d.text((s(30), s(425)), "Fabless company (India ke 10 chips yahin tak): steps 1–7 = design, IP, product", font=font(s(17), "Bold"), fill=accent)
    d.text((s(30), s(455)), "Foundry (TSMC, GlobalFoundries, SCL Mohali): step 8 = asli manufacturing", font=font(s(17), "Bold"), fill=red)
    d.text((s(30), s(495)), "Ulta order nahi: har step ka output agle ka input. Galti tape-out ke baad mile to naya mask set + mahino ka delay.", font=font(s(15), "Medium"), fill=fg)


def gates(d, s, fg, accent, blue, green, red, fill, lw):
    tf = font(s(19), "Bold"); sf = font(s(15), "Medium"); mono = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", s(18))
    d.rounded_rectangle([s(30), s(80), s(440), s(170)], s(12), outline=accent, width=lw, fill=fill)
    d.text((s(45), s(95)), "RTL (Verilog):", font=tf, fill=accent)
    d.text((s(45), s(130)), "assign y = (a & b) | c;", font=mono, fill=fg)
    arr(d, s, (s(440), s(125)), (s(520), s(125)), fg, lw)
    d.text((s(480), s(95)), "synthesis", font=sf, fill=fg, anchor="mm")
    # option A
    box(d, s, s(530), s(70), s(1070), s(215), "Seedha: AND + OR", f"NAND2+INV (6T)  +  NOR2+INV (6T)\n= {T_NAIVE} transistors, 4 stages (slow)", red, fill, lw, tf, sf, fg)
    box(d, s, s(530), s(240), s(1070), s(385), "Smart: AOI21 + INV", f"ek hi complex gate (6T) + inverter (2T)\n= {T_OPT} transistors, 2 stages → {SAVE * 100:.0f} % kam", green, fill, lw, tf, sf, fg)
    # truth table
    d.text((s(30), s(200)), "Truth table check (tool khud karta hai):", font=sf, fill=blue)
    hdr = "a b c | y"
    d.text((s(45), s(230)), hdr, font=mono, fill=accent)
    for k, (a, b, c) in enumerate(COMBOS):
        d.text((s(45) + (k // 4) * s(190), s(262) + (k % 4) * s(30)), f"{a} {b} {c} | {f_aoi(a, b, c)}", font=mono, fill=fg)
    d.text((s(30), s(400)), "Dono ka output har 8 combination me same → function wahi, chip chhoti, power kam.", font=font(s(17), "Bold"), fill=accent)
    d.text((s(30), s(435)), "Asli chip me yahi kaam crore gates pe hota hai — isliye EDA tools + engineers dono chahiye.", font=font(s(15), "Medium"), fill=fg)
    d.text((s(30), s(470)), "(T = transistor; CMOS: NAND2/NOR2 = 4T, INV = 2T, AOI21 = 6T)", font=font(s(14), "Medium"), fill=fg)


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter_c=(88, 166, 255), label=True,
            red=(255, 107, 107), green=(80, 220, 140), fill=(24, 34, 52, 255), mode="flow"):
    """mode='flow': chip design ke 8 steps;  mode='gates': RTL -> gates example. Canvas 1100x540."""
    W = int(1100 * scale); H = int(540 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(4))
    if mode == "flow":
        flow(d, s, fg, accent, meter_c, green, red, fill, lw)
        if label: d.text((s(20), s(18)), "Chip design: idea se silicon tak (8 steps)", font=font(s(30), "Bold"), fill=accent)
    else:
        gates(d, s, fg, accent, meter_c, green, red, fill, lw)
        if label: d.text((s(20), s(18)), "Code se gates: synthesis kya karta hai", font=font(s(30), "Bold"), fill=accent)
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
    dep = np.arange(5, 61)
    a1.plot(dep, 1000 / (dep * GATE_PS), color=c1, lw=2.4)
    a1.plot(DEPTH, F_MAX_GHZ, "o", color=c3, ms=8)
    a1.annotate(f"{DEPTH} gates × {GATE_PS} ps = {T_PATH_NS} ns\n→ max {F_MAX_GHZ} GHz", (DEPTH, F_MAX_GHZ), textcoords="offset points", xytext=(14, 10), color=fg, fontsize=fs - 0.5)
    a1.set_xlim(5, 60); a1.set_ylim(0, 5.2)
    a1.set_xlabel("Longest path me gates (logic depth)", color=fg, fontsize=fs + 1); a1.set_ylabel("Max clock (GHz)", color=fg, fontsize=fs + 1)
    a1.set_title(f"Timing: lamba raasta = slow clock ({GATE_PS} ps/gate, example)", color=fg, fontsize=fs + 1.2, pad=12); _style(a1, fg, bg)
    A = np.linspace(20, 600, 300)
    a2.plot(A, [dpw(x) for x in A], color=c2, lw=2.2, label="Dies per 300 mm wafer")
    a2.plot(A, [dpw(x) * yld(x) for x in A], color=c3, lw=2.4, label=f"Good dies (D0 = {D0}/cm²)")
    for ar, g, off in ((A_EX, GOOD_EX, (8, 10)), (A_BIG, GOOD_BIG, (-10, -22))):
        a2.plot(ar, g, "o", color=c3, ms=7)
        a2.annotate(f"{ar} mm² → {g:.0f} achhe", (ar, g), textcoords="offset points", xytext=off, color=fg, fontsize=fs - 0.5)
    a2.set_yscale("log"); a2.set_xlim(20, 600); a2.set_ylim(20, 4000)
    a2.set_xlabel("Die area (mm²)", color=fg, fontsize=fs + 1); a2.set_ylabel("Dies (log scale)", color=fg, fontsize=fs + 1)
    a2.set_title("Badi chip = kam dies + kam yield (example)", color=fg, fontsize=fs + 1.2, pad=12); _style(a2, fg, bg)
    a2.legend(loc="upper right", frameon=False, fontsize=fs - 1, labelcolor=fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print("T", T_NAIVE, T_OPT, SAVE, "f", F_MAX_GHZ, "yrs", YRS_32, "s8", SEC_8)
    print("dpw", DPW_EX, Y_EX, GOOD_EX, DPW_BIG, Y_BIG, GOOD_BIG)
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c_flow.png", bg=(15, 23, 36, 255)); circuit(f"{o}/c_gates.png", bg=(15, 23, 36, 255), mode="gates")
    graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
