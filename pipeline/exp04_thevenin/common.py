from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- network: Vs -- R1 -- node X ; R2 from X to ground ; R3 from X to terminal A ; load RL across A-B
VS = 12.0                                         # V
R1, R2, R3 = 1000, 2200, 470                      # ohm
RLS = [1000, 2200, 3300]                          # load resistors (ohm)
N = len(RLS)

P12 = R1 * R2 / (R1 + R2)                         # 687.5 ohm
VTH = VS * R2 / (R1 + R2)                         # open-circuit voltage at A-B
RTH = P12 + R3                                    # looking back from A-B with Vs shorted


def direct(rl):
    """load current (mA) by nodal analysis of the full network — independent of Thevenin"""
    # node X: (Vx - Vs)/R1 + Vx/R2 + Vx/(R3 + RL) = 0
    vx = (VS / R1) / (1 / R1 + 1 / R2 + 1 / (R3 + rl))
    return vx / (R3 + rl) * 1000

IL_TH_IDEAL = [VTH / (RTH + rl) * 1000 for rl in RLS]
for rl, it in zip(RLS, IL_TH_IDEAL):
    assert abs(direct(rl) - it) < 1e-9

# ---- sample "measured" readings
VTH_M = round(VTH * (1 - 0.0024), 2)              # voltmeter across open A-B
RTH_M = round(RTH * (1 + 0.0022) / 1000, 3)       # multimeter (kΩ) across A-B, Vs replaced by short
_dev = [0.006, -0.008, 0.009]
IL_M = [round(direct(rl) * (1 + e), 2) for rl, e in zip(RLS, _dev)]           # ammeter, direct (mA)
IL_TH = [round(VTH_M / (RTH_M + rl / 1000), 2) for rl in RLS]                 # from measured Vth, Rth (mA)
ERR = [round(abs(m - t) / t * 100, 2) for m, t in zip(IL_M, IL_TH)]

# worked example (RL = 2.2 kΩ)
K = 1
TH_VTH = round(VTH, 2); TH_P12 = round(P12 / 1000, 4); TH_RTH = round(RTH / 1000, 4)
TH_IL = round(IL_TH_IDEAL[K], 2)


def _selfcheck():
    assert abs(VTH_M - VTH) / VTH < 0.01 and abs(RTH_M * 1000 - RTH) / RTH < 0.01
    for k in range(N):
        assert abs(IL_M[k] - IL_TH_IDEAL[k]) / IL_TH_IDEAL[k] < 0.02
        assert ERR[k] < 2 and IL_M[k] < 10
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


def _battery(d, s, x, top, bot, fg, accent, lw, label):
    by = (top + bot) // 2
    d.line([(x, top), (x, by - s(40))], fill=fg, width=lw); d.line([(x, by + s(40)), (x, bot)], fill=fg, width=lw)
    d.line([(x - s(45), by - s(40)), (x + s(45), by - s(40))], fill=fg, width=lw)
    d.line([(x - s(22), by - s(15)), (x + s(22), by - s(15))], fill=fg, width=lw * 2)
    d.line([(x - s(45), by + s(10)), (x + s(45), by + s(10))], fill=fg, width=lw)
    d.line([(x - s(22), by + s(35)), (x + s(22), by + s(35))], fill=fg, width=lw * 2)
    d.line([(x, by + s(35)), (x, by + s(40))], fill=fg, width=lw)
    d.text((x + s(32), by - s(78)), "+", font=font(s(34)), fill=accent)
    d.multiline_text((x - s(18), by + s(70)), label, font=font(s(24)), fill=fg, anchor="ra", align="right")


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255)):
    W, H = int(1060 * scale), int(640 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(5))
    L, T, B = s(110), s(200), s(560)
    X, A = s(470), s(720)                          # node X, terminal column A
    LX = s(930)                                    # load column

    def line(a, b, c=fg): d.line([a, b], fill=c, width=lw)
    def dot(x, y): d.ellipse([x - s(9), y - s(9), x + s(9), y + s(9)], fill=fg)
    def term(x, y, name, anchor):
        d.ellipse([x - s(13), y - s(13), x + s(13), y + s(13)], fill=bg or (0, 0, 0, 0), outline=fg, width=lw)
        d.text((x, y + (-s(22) if name == "A" else s(22))), name, font=font(s(30), "Bold"), fill=fg, anchor=anchor)

    _battery(d, s, L, T, B, fg, accent, lw, "Vs\n12 V")
    # R1 on top
    line((L, T), (s(220), T))
    _zig(d, (s(220), T), (s(360), T), fill=accent, width=lw, amp=s(18))
    d.text((s(290), T - s(32)), "R1 = 1 kΩ", font=font(s(24), "Bold"), fill=accent, anchor="mb")
    line((s(360), T), (X, T)); dot(X, T)
    d.text((X, T - s(30)), "X", font=font(s(26), "Bold"), fill=fg, anchor="mb")
    # R2 shunt
    line((X, T), (X, s(320)))
    _zig(d, (X, s(320)), (X, s(440)), fill=accent, width=lw, amp=s(18), vertical=True)
    d.text((X + s(30), s(380)), "R2 = 2.2 kΩ", font=font(s(24), "Bold"), fill=accent, anchor="lm")
    line((X, s(440)), (X, B)); dot(X, B)
    # R3 series to A
    line((X, T), (s(500), T))
    _zig(d, (s(500), T), (s(640), T), fill=accent, width=lw, amp=s(18))
    d.text((s(570), T - s(32)), "R3 = 470 Ω", font=font(s(24), "Bold"), fill=accent, anchor="mb")
    line((s(640), T), (A - s(13), T))
    line((L, B), (A - s(13), B))
    # load side: A -> ammeter -> RL -> B
    line((A + s(13), T), (LX, T))
    ay = s(300); r = s(40)
    line((LX, T), (LX, ay - r))
    d.ellipse([LX - r, ay - r, LX + r, ay + r], outline=meter, width=lw)
    d.text((LX, ay), "A", font=font(s(34), "Bold"), fill=meter, anchor="mm")
    d.text((LX - s(52), ay), "IL ↓", font=font(s(26), "Bold"), fill=accent, anchor="rm")
    line((LX, ay + r), (LX, s(390)))
    _zig(d, (LX, s(390)), (LX, s(500)), fill=accent, width=lw, amp=s(18), vertical=True)
    d.text((LX + s(28), s(445)), "RL", font=font(s(30), "Bold"), fill=accent, anchor="lm")
    line((LX, s(500)), (LX, B)); line((LX, B), (A + s(13), B))
    term(A, T, "A", "mb"); term(A, B, "B", "mt")
    # dashed box around the network to be replaced
    for x0, y0, x1, y1 in [(s(30), s(120), A - s(40), s(120)), (s(30), s(615), A - s(40), s(615)),
                           (s(30), s(120), s(30), s(615)), (A - s(40), s(120), A - s(40), s(615))]:
        n = int(max(abs(x1 - x0), abs(y1 - y0)) / s(24))
        for k in range(0, n, 2):
            d.line([(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n), (x0 + (x1 - x0) * (k + 1) / n, y0 + (y1 - y0) * (k + 1) / n)], fill=meter, width=max(2, lw - 2))
    d.text((s(40), s(80)), "Network → Thevenin equivalent banega", font=font(s(24), "Medium"), fill=meter)
    img.save(path)
    return img


def equiv(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255)):
    W, H = int(760 * scale), int(520 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(5))
    L, T, B, A, LX = s(120), s(130), s(450), s(470), s(640)
    def line(a, b): d.line([a, b], fill=fg, width=lw)
    _battery(d, s, L, T, B, fg, accent, lw, f"Vth\n{VTH:.2f} V")
    line((L, T), (s(230), T))
    _zig(d, (s(230), T), (s(380), T), fill=accent, width=lw, amp=s(18))
    d.text((s(305), T - s(32)), f"Rth = {RTH:.1f} Ω", font=font(s(24), "Bold"), fill=accent, anchor="mb")
    line((s(380), T), (A - s(13), T)); line((L, B), (A - s(13), B))
    line((A + s(13), T), (LX, T)); line((LX, T), (LX, s(240)))
    _zig(d, (LX, s(240)), (LX, s(350)), fill=accent, width=lw, amp=s(18), vertical=True)
    d.text((LX + s(28), s(295)), "RL", font=font(s(30), "Bold"), fill=accent, anchor="lm")
    line((LX, s(350)), (LX, B)); line((LX, B), (A + s(13), B))
    for y, n, an in [(T, "A", "mb"), (B, "B", "mt")]:
        d.ellipse([A - s(13), y - s(13), A + s(13), y + s(13)], outline=fg, width=lw)
        d.text((A, y + (-s(22) if n == "A" else s(22))), n, font=font(s(30), "Bold"), fill=fg, anchor=an)
    d.text((W // 2, s(30)), "IL = Vth / (Rth + RL)", font=font(s(32), "Bold"), fill=meter, anchor="mt")
    img.save(path)
    return img


def graph(path, dark=True, size=(12, 5.4)):
    fg = "#E6ECF5" if dark else "#1A2233"
    bg = "#0F1724" if dark else "white"
    c1 = "#FFC43D" if dark else "#D9480F"
    c2 = "#58A6FF" if dark else "#1F6FD1"
    fig, ax = plt.subplots(figsize=size, dpi=150)
    fig.patch.set_facecolor(bg); ax.set_facecolor(bg)
    rl = np.linspace(0.5, 4.0, 200)
    ax.plot(rl, VTH_M / (RTH_M + rl), color=c2, lw=2.5, label=f"Thevenin: IL = {VTH_M:.2f} / ({RTH_M:.3f} + RL)")
    xs = [r / 1000 for r in RLS]
    ax.plot(xs, IL_M, "o", color=c1, ms=11, label="Measured IL (direct)", zorder=3)
    for x, y in zip(xs, IL_M):
        ax.annotate(f"{y:.2f} mA", (x, y), textcoords="offset points", xytext=(10, 10), color=fg, fontsize=12)
    ax.set_xlabel("Load resistance RL (kΩ)", color=fg, fontsize=13)
    ax.set_ylabel("Load current IL (mA)", color=fg, fontsize=13)
    ax.set_title("Thevenin: measured IL vs equivalent-circuit IL", color=fg, fontsize=15)
    ax.set_xlim(0.5, 4.0); ax.set_ylim(0, 6)
    ax.tick_params(colors=fg)
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
    for sp in ["left", "bottom"]: ax.spines[sp].set_color(fg)
    ax.grid(alpha=0.15, color=fg)
    lg = ax.legend(loc="upper right", frameon=False, fontsize=12)
    for t in lg.get_texts(): t.set_color(fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print("VTH", VTH, "RTH", RTH, "P12", P12, "VTH_M", VTH_M, "RTH_M", RTH_M)
    print("ideal", [round(x, 3) for x in IL_TH_IDEAL], "meas", IL_M, "th", IL_TH, "err", ERR, TH_IL)
    circuit("/tmp/c4.png", bg=(15, 23, 36, 255)); equiv("/tmp/e4.png", bg=(15, 23, 36, 255)); graph("/tmp/g4.png")
