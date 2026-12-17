from PIL import Image, ImageDraw, ImageFont
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- news facts (each in >= 2 sources; links in upload-text)
#  Business Standard 16 Dec 2026, BW Businessworld 15 Dec 2026, Communications Today 10 Dec 2026, Inc42 17 Dec 2026
Q3_DROP_IDC = 23.3          # % YoY, India smartphone shipments Jul-Sep 2026 (IDC); industry range 20-23 %
Q3_DROP_RANGE = (20, 23)
SUB20K_DROP = 47            # % drop, phones under Rs 20,000, Q3 2026 (Counterpoint)
TV_PRICE_UP = 6.7           # % smart-TV price rise Oct 2025 -> Oct 2026 (Techarc, 1,097 products)
HBM_WAFER_X = 3             # Micron (Hot Chips 2026): HBM3E needs ~3x the wafer area of DDR5 for the same capacity
HBM4_STACK_GB, HBM4_HIGH = 36, 12   # Micron 36 GB, 12-high HBM4

# ---- memory physics / spec numbers (JEDEC)
LP5X_MTS, LP5X_BITS = 8533, 64      # phone LPDDR5X: 8533 MT/s, 64-bit total bus
HBM4_GBPS_PIN, HBM4_BITS = 8.0, 2048  # JEDEC HBM4 baseline: 8 Gb/s per pin, 2048-bit interface
BW_PHONE = LP5X_MTS * 1e6 * LP5X_BITS / 8 / 1e9      # GB/s
BW_HBM4 = HBM4_GBPS_PIN * 1e9 * HBM4_BITS / 8 / 1e9   # GB/s per stack
BW_RATIO = BW_HBM4 / BW_PHONE
DIE_GB = HBM4_STACK_GB / HBM4_HIGH                    # GB per DRAM die in the stack
REFRESH_MS = 64                                       # every DRAM cell re-charged within 64 ms
RAM_GB = 8
CELLS = RAM_GB * 2 ** 30 * 8                          # 1 bit = 1 transistor + 1 capacitor
REFRESH_PER_S = CELLS / (REFRESH_MS / 1000)
TLC_LEVELS, QLC_LEVELS = 2 ** 3, 2 ** 4               # NAND: 3 bits/cell -> 8 charge levels, 4 -> 16

# ---- toy wafer example (illustration, not market data): 100 wafers, each makes 1 "unit" of normal DRAM bits
WAFERS = 100
def bits_after_shift(n_hbm, wafers=WAFERS, x=HBM_WAFER_X):
    normal = wafers - n_hbm
    hbm = n_hbm / x
    return normal, hbm, normal + hbm
TOY_SHIFT = 30
TOY_NORMAL, TOY_HBM, TOY_TOTAL = bits_after_shift(TOY_SHIFT)
TOY_NORMAL_DROP = (WAFERS - TOY_NORMAL) / WAFERS * 100
TOY_TOTAL_DROP = (WAFERS - TOY_TOTAL) / WAFERS * 100


def _selfcheck():
    assert abs(BW_PHONE - 68.26) < 0.01 and BW_HBM4 == 2048.0 and 29 < BW_RATIO < 31
    assert DIE_GB == 3.0
    assert CELLS == 68719476736 and 1.07e12 < REFRESH_PER_S < 1.08e12
    assert (TLC_LEVELS, QLC_LEVELS) == (8, 16)
    assert TOY_NORMAL == 70 and abs(TOY_HBM - 10) < 1e-9 and abs(TOY_TOTAL - 80) < 1e-9
    assert TOY_NORMAL_DROP == 30 and abs(TOY_TOTAL_DROP - 20) < 1e-9
    assert Q3_DROP_RANGE[0] <= Q3_DROP_IDC <= Q3_DROP_RANGE[1] + 0.5
_selfcheck()


# ---------------- drawings
def arr(d, s, a, b, color, lw):
    d.line([a, b], fill=color, width=lw)
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); L = s(18)
    d.polygon([b, (b[0] - L * math.cos(ang - 0.45), b[1] - L * math.sin(ang - 0.45)),
               (b[0] - L * math.cos(ang + 0.45), b[1] - L * math.sin(ang + 0.45))], fill=color)


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter_c=(88, 166, 255), label=True,
            red=(255, 107, 107), green=(80, 220, 140), fill=(24, 34, 52, 255)):
    """Phone LPDDR5X vs AI accelerator + HBM stack, and the shared wafer. Canvas 1100x600."""
    W = int(1100 * scale); H = int(600 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(4))
    # ---- left: phone
    d.text((s(30), s(80)), "PHONE", font=font(s(24), "Bold"), fill=meter_c)
    d.rounded_rectangle([s(30), s(120), s(200), s(260)], s(14), outline=meter_c, width=lw, fill=fill)
    d.text((s(115), s(175)), "SoC", font=font(s(30), "Bold"), fill=meter_c, anchor="mm")
    d.text((s(115), s(215)), "CPU + GPU + NPU", font=font(s(14), "Medium"), fill=fg, anchor="mm")
    d.rounded_rectangle([s(330), s(140), s(460), s(240)], s(10), outline=fg, width=lw, fill=fill)
    d.text((s(395), s(178)), "LPDDR5X", font=font(s(20), "Bold"), fill=fg, anchor="mm")
    d.text((s(395), s(208)), "8–12 GB", font=font(s(16), "Medium"), fill=fg, anchor="mm")
    for k in range(4):
        y = s(160) + k * s(20)
        d.line([(s(200), y), (s(330), y)], fill=accent, width=max(2, s(3)))
    d.text((s(265), s(258)), "64 taar (bit)", font=font(s(16), "Bold"), fill=accent, anchor="mt")
    d.text((s(30), s(290)), f"8533 MT/s × 64 bit = {BW_PHONE:.0f} GB/s", font=font(s(18), "Bold"), fill=fg)
    # ---- right: AI accelerator on interposer with HBM stacks
    d.text((s(560), s(80)), "AI DATA-CENTRE CHIP", font=font(s(24), "Bold"), fill=red)
    IY = s(300)
    d.rectangle([s(560), IY, s(1070), IY + s(22)], fill=(70, 80, 100))
    d.text((s(815), IY + s(30)), "silicon interposer (hazaaron taar)", font=font(s(14), "Medium"), fill=fg, anchor="mt")
    d.rounded_rectangle([s(580), s(190), s(760), IY], s(10), outline=red, width=lw, fill=fill)
    d.text((s(670), s(235)), "GPU /", font=font(s(24), "Bold"), fill=red, anchor="mm")
    d.text((s(670), s(265)), "AI chip", font=font(s(24), "Bold"), fill=red, anchor="mm")
    HX0, HX1 = s(840), s(1000)
    d.rectangle([HX0, IY - s(22), HX1, IY], fill=(120, 90, 30), outline=accent, width=max(2, s(2)))
    d.text(((HX0 + HX1) // 2, IY - s(11)), "base die", font=font(s(12), "Bold"), fill=fg, anchor="mm")
    top = IY - s(22)
    for k in range(HBM4_HIGH):
        y1 = top - k * s(13); y0 = y1 - s(11)
        d.rectangle([HX0, y0, HX1, y1], fill=(40, 70, 120) if k % 2 else (52, 90, 150), outline=meter_c, width=1)
    ytop = top - HBM4_HIGH * s(13)
    for x in range(HX0 + s(18), HX1 - s(10), s(28)):
        d.line([(x, ytop), (x, IY)], fill=accent, width=max(1, s(2)))
    d.text((HX1 + s(10), ytop + s(10)), f"{HBM4_HIGH} DRAM\ndie upar-\nneeche", font=font(s(14), "Bold"), fill=meter_c)
    d.text(((HX0 + HX1) // 2, ytop - s(8)), "HBM stack", font=font(s(20), "Bold"), fill=meter_c, anchor="mb")
    d.text((s(1040), IY - s(30)), "TSV", font=font(s(13), "Bold"), fill=accent, anchor="lm")
    for k in range(5):
        y = s(210) + k * s(16)
        d.line([(s(760), y), (HX0, y + s(20))], fill=accent, width=max(2, s(3)))
    d.text((s(800), s(180)), "2048 bit", font=font(s(16), "Bold"), fill=accent, anchor="mm")
    d.text((s(560), s(360)), f"8 Gb/s × 2048 bit = {BW_HBM4:.0f} GB/s per stack  (~{BW_RATIO:.0f}× phone)", font=font(s(18), "Bold"), fill=fg)
    # ---- bottom: same wafer, two uses
    d.line([(s(30), s(405)), (s(1070), s(405))], fill=(90, 100, 120), width=max(2, s(2)))
    d.text((s(30), s(420)), "DONO EK HI DRAM FACTORY KE WAFER SE BANTE HAIN", font=font(s(20), "Bold"), fill=accent)
    WX, WY, WR = s(110), s(510), s(58)
    d.ellipse([WX - WR, WY - WR, WX + WR, WY + WR], outline=fg, width=lw)
    for k in range(-2, 3):
        d.line([(WX + k * s(22), WY - s(50)), (WX + k * s(22), WY + s(50))], fill=(90, 100, 120), width=1)
        d.line([(WX - s(50), WY + k * s(22)), (WX + s(50), WY + k * s(22))], fill=(90, 100, 120), width=1)
    d.text((WX, WY + WR + s(8)), "300 mm wafer", font=font(s(13), "Medium"), fill=fg, anchor="mt")
    arr(d, s, (s(180), s(490)), (s(330), s(470)), green, lw); arr(d, s, (s(180), s(530)), (s(330), s(550)), red, lw)
    d.text((s(345), s(470)), "Normal DRAM (phone, laptop)  →  1 GB = 1× wafer area", font=font(s(19), "Bold"), fill=green, anchor="lm")
    d.text((s(345), s(550)), f"HBM (AI)  →  same 1 GB = ~{HBM_WAFER_X}× wafer area (Micron)", font=font(s(19), "Bold"), fill=red, anchor="lm")
    if label:
        d.text((s(20), s(18)), "Phone ki RAM vs AI ki HBM — wafer ek hi", font=font(s(32), "Bold"), fill=accent)
    img.save(path)
    return img


def dram_cell(path, fg=(230, 236, 245), accent=(255, 196, 61), scale=1.0, blue=(88, 166, 255)):
    """1 DRAM cell: 1 transistor + 1 capacitor; and 1 NAND cell with trapped electrons. Canvas 620x420."""
    W = int(620 * scale); H = int(420 * scale)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale); lw = max(3, s(4))
    d.text((s(20), s(10)), "DRAM: 1 bit = 1T + 1C", font=font(s(24), "Bold"), fill=accent)
    BL = s(60); d.line([(BL, s(60)), (BL, s(330))], fill=fg, width=lw)
    d.text((BL, s(340)), "bit line", font=font(s(15), "Medium"), fill=fg, anchor="mt")
    y = s(180)
    d.line([(BL, y), (s(120), y)], fill=fg, width=lw)
    d.line([(s(120), y - s(30)), (s(120), y + s(30))], fill=fg, width=lw)
    d.line([(s(134), y - s(30)), (s(134), y + s(30))], fill=fg, width=lw + 1)
    d.line([(s(134), y - s(20)), (s(170), y - s(20))], fill=fg, width=lw); d.line([(s(134), y + s(20)), (s(170), y + s(20))], fill=fg, width=lw)
    d.line([(s(127), y - s(30)), (s(127), s(80))], fill=blue, width=lw)
    d.text((s(140), s(70)), "word line", font=font(s(15), "Medium"), fill=blue, anchor="lm")
    d.line([(s(170), y + s(20)), (s(240), y + s(20))], fill=fg, width=lw); d.line([(s(170), y - s(20)), (s(170), y + s(20))], fill=fg, width=lw)
    CX = s(240); d.line([(CX, y + s(20)), (CX, s(230))], fill=fg, width=lw)
    for yy in (s(230), s(246)): d.line([(CX - s(30), yy), (CX + s(30), yy)], fill=fg, width=lw)
    d.line([(CX, s(246)), (CX, s(290))], fill=fg, width=lw)
    d.line([(CX - s(24), s(290)), (CX + s(24), s(290))], fill=fg, width=lw)
    for k in range(4): d.ellipse([CX - s(26) + k * s(15), s(213), CX - s(16) + k * s(15), s(223)], fill=accent)
    d.text((CX + s(40), s(262)), "charge = 1,  khaali = 0", font=font(s(15), "Bold"), fill=accent)
    d.text((s(20), s(370)), f"charge leak hota hai → har {REFRESH_MS} ms refresh", font=font(s(17), "Bold"), fill=fg)
    # NAND cell
    NX = s(400)
    d.text((NX - s(20), s(10)), "NAND (storage)", font=font(s(22), "Bold"), fill=accent)
    d.rectangle([NX, s(70), NX + s(180), s(110)], outline=blue, width=lw); d.text((NX + s(90), s(90)), "gate", font=font(s(15), "Bold"), fill=blue, anchor="mm")
    d.rectangle([NX, s(125), NX + s(180), s(175)], outline=accent, width=lw)
    for k in range(6): d.ellipse([NX + s(16) + k * s(27), s(140), NX + s(34) + k * s(27), s(158)], fill=accent)
    d.text((NX + s(90), s(190)), "charge trap: electrons qaid", font=font(s(14), "Bold"), fill=accent, anchor="mt")
    d.rectangle([NX - s(10), s(220), NX + s(190), s(260)], fill=(60, 70, 90)); d.text((NX + s(90), s(240)), "channel", font=font(s(15), "Bold"), fill=fg, anchor="mm")
    d.multiline_text((NX - s(10), s(285)), f"Power off → bhi data safe\nTLC: 3 bit = {TLC_LEVELS} levels\nQLC: 4 bit = {QLC_LEVELS} levels", font=font(s(16), "Bold"), fill=fg, spacing=s(6))
    img.save(path); return img


def _style(ax, fg, bg):
    ax.set_facecolor(bg); ax.tick_params(colors=fg, which="both")
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
    for sp in ["left", "bottom"]: ax.spines[sp].set_color(fg)
    ax.grid(alpha=0.15, color=fg, axis="y")


def graph(path, dark=True, size=(12, 5.2)):
    fg, bg, c1, c2, c3, sh = (("#E6ECF5", "#0F1724", "#FFC43D", "#58A6FF", "#50DC8C", "#FF6B6B") if dark
                              else ("#1A2233", "white", "#D9480F", "#1F6FD1", "#1E8E4E", "#C92A2A"))
    vert = size[1] > size[0]
    fig, (a1, a2) = plt.subplots(2 if vert else 1, 1 if vert else 2, figsize=size, dpi=150); fig.patch.set_facecolor(bg)
    fs = 9 if vert else 10.5
    # toy wafer shift
    n = ["Pehle\n(100 wafer normal)", f"{TOY_SHIFT} wafer → HBM\n(normal DRAM)", f"{TOY_SHIFT} wafer → HBM\n(HBM ki GB)"]
    v = [WAFERS, TOY_NORMAL, TOY_HBM]
    b = a1.bar(n, v, color=[c3, sh, c2], width=0.6)
    for r, x in zip(b, v): a1.text(r.get_x() + r.get_width() / 2, x + 2, f"{x:.0f}", ha="center", color=fg, fontsize=fs + 1)
    a1.set_ylim(0, 118); a1.set_ylabel("Memory (units of GB) — example", color=fg, fontsize=fs + 1)
    a1.tick_params(axis="x", labelsize=fs - 1)
    a1.set_title(f"Example: HBM ko {HBM_WAFER_X}× wafer → phone wali RAM {TOY_NORMAL_DROP:.0f} % kam", color=fg, fontsize=fs + 1.5, pad=12); _style(a1, fg, bg)
    # India impact (2026)
    n2 = ["Phone shipments\nJul–Sep (IDC)", "₹20k se saste phone\nJul–Sep (Counterpoint)", "Smart TV daam\n(Techarc)"]
    v2 = [-Q3_DROP_IDC, -SUB20K_DROP, TV_PRICE_UP]
    b2 = a2.bar(n2, v2, color=[sh, sh, c1], width=0.6)
    for r, x in zip(b2, v2):
        a2.text(r.get_x() + r.get_width() / 2, x + (2 if x > 0 else -5), f"{x:+.1f} %", ha="center", color=fg, fontsize=fs + 1)
    a2.axhline(0, color=fg, lw=1)
    a2.set_ylim(-58, 18); a2.set_ylabel("Change vs 2025 (%)", color=fg, fontsize=fs + 1)
    a2.tick_params(axis="x", labelsize=fs - 1)
    a2.set_title("India 2026: phone kam bike, daam badhe", color=fg, fontsize=fs + 1.5, pad=12); _style(a2, fg, bg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print(BW_PHONE, BW_HBM4, BW_RATIO, DIE_GB, CELLS, REFRESH_PER_S, TOY_NORMAL, TOY_HBM, TOY_TOTAL)
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c.png", bg=(15, 23, 36, 255)); graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
    dram_cell(f"{o}/cell.png")
