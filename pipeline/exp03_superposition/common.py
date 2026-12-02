from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- circuit: V1 -- R1 -- node N -- R2 -- V2,  R3 (with ammeter) from N to ground
R1, R2, R3 = 1000, 1500, 2200                     # ohm
SETS = [(10, 5), (12, 8), (15, 10)]               # (V1, V2) in volts
N = len(SETS)


def ideal(v1, v2):
    """returns (I' only V1, I'' only V2, I both) through R3 in mA"""
    p23 = R2 * R3 / (R2 + R3); p13 = R1 * R3 / (R1 + R3)
    ia = v1 / (R1 + p23) * R2 / (R2 + R3) * 1000      # current divider
    ib = v2 / (R2 + p13) * R1 / (R1 + R3) * 1000
    # direct nodal solution (independent check)
    vn = (v1 / R1 + v2 / R2) / (1 / R1 + 1 / R2 + 1 / R3)
    i = vn / R3 * 1000
    assert abs(ia + ib - i) < 1e-9
    return ia, ib, i, vn

# sample "measured" readings: ideal values with small meter / tolerance deviations, 0.01 mA resolution
_dev = [(-0.012, 0.010, 0.006), (0.008, -0.014, -0.004), (-0.006, 0.009, 0.011)]
IA, IB, IT = [], [], []
for (v1, v2), (da, db, dt) in zip(SETS, _dev):
    a, b, i, _ = ideal(v1, v2)
    IA.append(round(a * (1 + da), 2)); IB.append(round(b * (1 + db), 2)); IT.append(round(i * (1 + dt), 2))
ISUM = [round(a + b, 2) for a, b in zip(IA, IB)]
ERR = [round(abs(s - t) / t * 100, 2) for s, t in zip(ISUM, IT)]       # % difference

# theory values for the worked example (set 2: V1 = 12 V, V2 = 8 V)
K = 1
V1K, V2K = SETS[K]
P23 = R2 * R3 / (R2 + R3); P13 = R1 * R3 / (R1 + R3)
TH_A, TH_B, TH_I, TH_VN = [round(x, 2) for x in ideal(V1K, V2K)]
TH_RA = round((R1 + P23) / 1000, 3); TH_RB = round((R2 + P13) / 1000, 3)
TH_ISA = round(V1K / (R1 + P23) * 1000, 2); TH_ISB = round(V2K / (R2 + P13) * 1000, 2)


def _selfcheck():
    for k in range(N):
        a, b, i, _ = ideal(*SETS[k])
        for m, t in [(IA[k], a), (IB[k], b), (IT[k], i)]:
            assert abs(m - t) / t < 0.02
        assert ERR[k] < 2.5
        assert IT[k] < 20                                       # 0-20 mA ammeter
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


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255)):
    W, H = int(1060 * scale), int(640 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(5))
    T, B = s(220), s(570)
    NX = s(530)

    def line(a, b, c=fg): d.line([a, b], fill=c, width=lw)
    def dot(x, y, c=fg): d.ellipse([x - s(9), y - s(9), x + s(9), y + s(9)], fill=c)

    def battery(x, top, bot, name):
        by = (top + bot) // 2
        line((x, top), (x, by - s(40))); line((x, by + s(40)), (x, bot))
        d.line([(x - s(45), by - s(40)), (x + s(45), by - s(40))], fill=fg, width=lw)
        d.line([(x - s(22), by - s(15)), (x + s(22), by - s(15))], fill=fg, width=lw * 2)
        d.line([(x - s(45), by + s(10)), (x + s(45), by + s(10))], fill=fg, width=lw)
        d.line([(x - s(22), by + s(35)), (x + s(22), by + s(35))], fill=fg, width=lw * 2)
        line((x, by + s(35)), (x, by + s(40)))
        d.text((x + s(32), by - s(78)), "+", font=font(s(34)), fill=accent)
        d.text((x, bot + s(16)), name, font=font(s(30), "Bold"), fill=accent, anchor="mt")

    def switch(src_x, short_x, piv_x, name, side):
        # SPDT: pivot on the top wire, contact 1 -> source, contact 2 -> short link to ground
        c1 = (short_x, T - s(42)); c2 = (short_x, T + s(42))
        line((src_x, T - s(42)), c1)                         # to source
        battery(src_x, T - s(42), B, name.replace("S", "V"))
        line(c2, (short_x, B))                               # short link
        d.text((short_x + side * s(14), (T + B) // 2), "short", font=font(s(22)), fill=fg,
               anchor="lm" if side > 0 else "rm")
        for c in (c1, c2): d.ellipse([c[0] - s(8), c[1] - s(8), c[0] + s(8), c[1] + s(8)], outline=fg, width=max(2, lw - 2))
        dot(piv_x, T)
        d.line([(piv_x, T), (c1[0] - side * s(4), c1[1] + s(4))], fill=fg, width=lw)   # blade on "source"
        d.text((piv_x, T + s(18)), name, font=font(s(28), "Bold"), fill=fg, anchor="mt")

    # left side: V1 at x=90, short at 230, pivot 320 ; right side mirrored
    switch(s(90), s(230), s(320), "S1", +1)
    switch(s(970), s(830), s(740), "S2", -1)
    line((s(90), B), (s(970), B))

    # R1 and R2 on the top wire
    for a, b, lab in [(s(345), s(480), "R1 = 1 kΩ"), (s(580), s(715), "R2 = 1.5 kΩ")]:
        _zig(d, (a, T), (b, T), fill=accent, width=lw, amp=s(18))
        d.text(((a + b) // 2, T - s(32)), lab, font=font(s(24), "Bold"), fill=accent, anchor="mb")
    line((s(320), T), (s(345), T)); line((s(480), T), (s(580), T)); line((s(715), T), (s(740), T))

    # middle branch: ammeter + R3
    dot(NX, T); d.text((NX, T - s(70)), "N", font=font(s(26), "Bold"), fill=fg, anchor="mb")
    ay = s(310)
    line((NX, T), (NX, ay - s(40)))
    r = s(40); d.ellipse([NX - r, ay - r, NX + r, ay + r], outline=meter, width=lw)
    d.text((NX, ay), "A", font=font(s(34), "Bold"), fill=meter, anchor="mm")
    d.text((NX + s(52), ay), "I ↓", font=font(s(26), "Bold"), fill=accent, anchor="lm")
    z0, z1 = s(395), s(510)
    line((NX, ay + s(40)), (NX, z0))
    _zig(d, (NX, z0), (NX, z1), fill=accent, width=lw, amp=s(18), vertical=True)
    d.text((NX + s(30), (z0 + z1) // 2), "R3 = 2.2 kΩ", font=font(s(24), "Bold"), fill=accent, anchor="lm")
    line((NX, z1), (NX, B)); dot(NX, B)
    img.save(path)
    return img


def graph(path, dark=True, size=(12, 5.4)):
    fg = "#E6ECF5" if dark else "#1A2233"
    bg = "#0F1724" if dark else "white"
    c1 = "#FFC43D" if dark else "#D9480F"      # I'
    c2 = "#58A6FF" if dark else "#1F6FD1"      # I''
    ref = "#5B6B85" if dark else "#9AA5B8"      # I (both sources)
    fig, ax = plt.subplots(figsize=size, dpi=150)
    fig.patch.set_facecolor(bg); ax.set_facecolor(bg)
    x = np.arange(N); w = 0.36
    ax.bar(x - w / 2 - 0.01, IT, w, color=ref, label="I (dono sources)", edgecolor=bg, linewidth=2)
    ax.bar(x + w / 2 + 0.01, IA, w, color=c1, label="I' (sirf V1)", edgecolor=bg, linewidth=2)
    ax.bar(x + w / 2 + 0.01, IB, w, bottom=IA, color=c2, label="I'' (sirf V2)", edgecolor=bg, linewidth=2)
    top = max(IT) * 1.25
    for k in range(N):
        ax.text(x[k] - w / 2, IT[k] + top * 0.015, f"{IT[k]:.2f}", color=fg, ha="center", va="bottom", fontsize=12)
        ax.text(x[k] + w / 2, ISUM[k] + top * 0.015, f"{ISUM[k]:.2f}", color=fg, ha="center", va="bottom", fontsize=12, weight="bold")
    ax.set_xticks(x); ax.set_xticklabels([f"V1 = {a} V, V2 = {b} V" for a, b in SETS], color=fg, fontsize=12)
    ax.set_ylabel("Current through R3 (mA)", color=fg, fontsize=13)
    ax.set_title("Superposition:  I  vs  I' + I''", color=fg, fontsize=15)
    ax.set_ylim(0, top); ax.tick_params(colors=fg)
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
    for sp in ["left", "bottom"]: ax.spines[sp].set_color(fg)
    ax.grid(axis="y", alpha=0.15, color=fg)
    lg = ax.legend(loc="upper left", frameon=False, fontsize=12, ncol=3)
    for t in lg.get_texts(): t.set_color(fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    for k in range(N):
        print(SETS[k], [round(v, 3) for v in ideal(*SETS[k])], IA[k], IB[k], IT[k], ISUM[k], ERR[k])
    print("P23", P23, "P13", P13, TH_RA, TH_RB, TH_ISA, TH_ISB, TH_A, TH_B, TH_I, TH_VN)
    circuit("/tmp/c3.png", bg=(15, 23, 36, 255))
