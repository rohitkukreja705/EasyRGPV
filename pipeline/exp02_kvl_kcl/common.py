from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- circuit values: R1 in series with (R2 || R3)
R1, R2, R3 = 1000, 2200, 3300                     # ohm
RP = R2 * R3 / (R2 + R3)                          # 1320 ohm
RT = R1 + RP                                      # 2320 ohm

# ---- sample "measured" readings (meter resolution 0.01 V / 0.01 mA)
VS = [4.00, 8.00, 12.00]                          # supply (V)
V1 = [1.71, 3.46, 5.15]                           # across R1 (V)
V2 = [2.27, 4.53, 6.82]                           # across R2||R3 (V)
I1 = [1.73, 3.44, 5.18]                           # main current (mA)
I2 = [1.03, 2.07, 3.10]                           # R2 branch (mA)
I3 = [0.69, 1.38, 2.06]                           # R3 branch (mA)

N = len(VS)
VSUM = [round(a + b, 2) for a, b in zip(V1, V2)]
ISUM = [round(a + b, 2) for a, b in zip(I2, I3)]
VERR = [round(s - v, 2) for s, v in zip(VSUM, VS)]          # V1+V2 - Vs
IERR = [round(s - i, 2) for s, i in zip(ISUM, I1)]          # I2+I3 - I1

# theoretical values at the 12 V reading (for the calculation scene)
TH_I1 = round(12 / RT * 1000, 2)                  # mA
TH_V1 = round(12 * R1 / RT, 2)
TH_V2 = round(12 * RP / RT, 2)
TH_I2 = round(12 * RP / RT / R2 * 1000, 2)
TH_I3 = round(12 * RP / RT / R3 * 1000, 2)


def _selfcheck():
    for k in range(N):
        # ideal values at this supply
        i1 = VS[k] / RT * 1000; v1 = i1 * R1 / 1000; v2 = i1 * RP / 1000
        i2 = v2 / R2 * 1000; i3 = v2 / R3 * 1000
        for meas, ideal in [(V1[k], v1), (V2[k], v2), (I1[k], i1), (I2[k], i2), (I3[k], i3)]:
            assert abs(meas - ideal) / ideal < 0.02, (k, meas, ideal)   # within 2 %
        assert abs(VERR[k]) <= 0.05 and abs(IERR[k]) <= 0.05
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
    L, T, B = s(120), s(190), s(570)
    NX, BX = s(600), s(800)          # node / branch x
    VX = s(950)

    def line(a, b, c=fg): d.line([a, b], fill=c, width=lw)

    def meterc(x, y, txt, c=meter):
        r = s(40)
        d.ellipse([x - r, y - r, x + r, y + r], outline=c, width=lw)
        d.text((x, y), txt, font=font(s(34), "Bold"), fill=c, anchor="mm")

    def dot(x, y): d.ellipse([x - s(9), y - s(9), x + s(9), y + s(9)], fill=fg)

    # battery (vertical, + on top)
    by = (T + B) // 2
    line((L, T), (L, by - s(40))); line((L, by + s(40)), (L, B))
    d.line([(L - s(50), by - s(40)), (L + s(50), by - s(40))], fill=fg, width=lw)
    d.line([(L - s(25), by - s(15)), (L + s(25), by - s(15))], fill=fg, width=lw * 2)
    d.line([(L - s(50), by + s(10)), (L + s(50), by + s(10))], fill=fg, width=lw)
    d.line([(L - s(25), by + s(35)), (L + s(25), by + s(35))], fill=fg, width=lw * 2)
    line((L, by + s(35)), (L, by + s(40)))
    d.text((L - s(70), by - s(75)), "+", font=font(s(36)), fill=accent)
    d.text((L - s(115), by + s(65)), "Vs\nDC\n0-30V", font=font(s(24)), fill=fg)

    # top wire: A1 then R1
    a1 = s(250)
    line((L, T), (a1 - s(40), T)); meterc(a1, T, "A1")
    d.text((a1, T + s(55)), "I1 →", font=font(s(26), "Bold"), fill=accent, anchor="mt")
    r0, r1 = s(380), s(500)
    line((a1 + s(40), T), (r0, T))
    _zig(d, (r0, T), (r1, T), fill=accent, width=lw, amp=s(18))
    d.text(((r0 + r1) // 2, T + s(32)), "R1 = 1 kΩ", font=font(s(24), "Bold"), fill=accent, anchor="mt")
    line((r1, T), (BX, T))
    # V1 across R1 (above)
    vt = s(70)
    line((r0 - s(20), T), (r0 - s(20), vt)); line((r0 - s(20), vt), ((r0 + r1) // 2 - s(40), vt))
    meterc((r0 + r1) // 2, vt, "V1")
    line(((r0 + r1) // 2 + s(40), vt), (r1 + s(20), vt)); line((r1 + s(20), vt), (r1 + s(20), T))
    dot(r0 - s(20), T); dot(r1 + s(20), T)

    # two parallel branches: A2+R2 at NX, A3+R3 at BX
    for x, an, rn, il in [(NX, "A2", "R2 = 2.2 kΩ", "I2 ↓"), (BX, "A3", "R3 = 3.3 kΩ", "I3 ↓")]:
        ay = s(285)
        line((x, T), (x, ay - s(40))); meterc(x, ay, an)
        d.text((x - s(52), ay), il, font=font(s(26), "Bold"), fill=accent, anchor="rm")
        z0, z1 = s(370), s(490)
        line((x, ay + s(40)), (x, z0))
        _zig(d, (x, z0), (x, z1), fill=accent, width=lw, amp=s(18), vertical=True)
        d.text((x + s(28), (z0 + z1) // 2), rn.split(" = ")[0], font=font(s(28), "Bold"), fill=accent, anchor="lm")
        line((x, z1), (x, B))
    d.text((NX - s(70), s(430)), "2.2k", font=font(s(22)), fill=fg, anchor="rm")
    d.text((BX - s(30), s(430)), "3.3k", font=font(s(22)), fill=fg, anchor="rm")
    dot(NX, T); dot(NX, B)
    d.text((NX, T - s(14)), "P", font=font(s(26), "Bold"), fill=fg, anchor="mb")
    d.text((NX, B + s(14)), "Q", font=font(s(26), "Bold"), fill=fg, anchor="mt")
    line((BX, B), (L, B))

    # V2 across the parallel combination
    line((BX, T), (VX, T)); line((VX, T), (VX, by - s(40)))
    meterc(VX, by, "V2")
    line((VX, by + s(40)), (VX, B)); line((VX, B), (BX, B))
    dot(BX, T); dot(BX, B)
    img.save(path)
    return img


def graph(path, dark=True, size=(12, 5.4), vertical=False):
    fg = "#E6ECF5" if dark else "#1A2233"
    bg = "#0F1724" if dark else "white"
    c1 = "#FFC43D" if dark else "#D9480F"      # V1 / I2
    c2 = "#58A6FF" if dark else "#1F6FD1"      # V2 / I3
    ref = "#5B6B85" if dark else "#9AA5B8"      # reference bar (Vs / I1), neutral
    fig, axes = plt.subplots(2 if vertical else 1, 1 if vertical else 2, figsize=size, dpi=150)
    fig.patch.set_facecolor(bg)
    x = np.arange(N); w = 0.36
    panels = [(axes[0], VS, V1, V2, "Vs", "V1", "V2", "Voltage (V)", "KVL:  Vs  vs  V1 + V2"),
              (axes[1], I1, I2, I3, "I1", "I2", "I3", "Current (mA)", "KCL:  I1  vs  I2 + I3")]
    for ax, ref_v, a, b, rl, al, bl, yl, tt in panels:
        ax.set_facecolor(bg)
        ax.bar(x - w / 2 - 0.01, ref_v, w, color=ref, label=rl, edgecolor=bg, linewidth=2)
        ax.bar(x + w / 2 + 0.01, a, w, color=c1, label=al, edgecolor=bg, linewidth=2)
        ax.bar(x + w / 2 + 0.01, b, w, bottom=a, color=c2, label=bl, edgecolor=bg, linewidth=2)
        top = max(ref_v) * 1.22
        for k in range(N):
            ax.text(x[k] - w / 2, ref_v[k] + top * 0.015, f"{ref_v[k]:.2f}", color=fg, ha="center", va="bottom", fontsize=11)
            ax.text(x[k] + w / 2, a[k] + b[k] + top * 0.015, f"{a[k] + b[k]:.2f}", color=fg, ha="center", va="bottom", fontsize=11, weight="bold")
        ax.set_xticks(x); ax.set_xticklabels([f"Vs = {v:g} V" for v in VS], color=fg, fontsize=12)
        ax.set_ylabel(yl, color=fg, fontsize=13); ax.set_title(tt, color=fg, fontsize=15)
        ax.set_ylim(0, top)
        ax.tick_params(colors=fg)
        for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
        for sp in ["left", "bottom"]: ax.spines[sp].set_color(fg)
        ax.grid(axis="y", alpha=0.15, color=fg)
        lg = ax.legend(loc="upper left", frameon=False, fontsize=12, ncol=3)
        for t in lg.get_texts(): t.set_color(fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)
