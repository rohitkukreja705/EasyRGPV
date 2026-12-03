from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- network: Vs -- R1 -- node X ; R2 from X to ground ; R3 from X to terminal A ; load RL across A-B
VS = 10.0                                         # V
R1, R2, R3 = 470, 1000, 680                       # ohm
RLS = [470, 1000, 2200]                           # load resistors (ohm)
N = len(RLS)

P12 = R1 * R2 / (R1 + R2)                         # R1 || R2 (ohm)
RN = P12 + R3                                     # looking back from A-B with Vs shorted (ohm)
# short-circuit current A-B: Vs drives R1 in series with (R2 || R3); R3 branch takes its divider share
I_TOT_SC = VS / (R1 + R2 * R3 / (R2 + R3))        # A
IN = I_TOT_SC * R2 / (R2 + R3) * 1000             # mA


def direct(rl):
    """load current (mA) by nodal analysis of the full network — independent of Norton"""
    vx = (VS / R1) / (1 / R1 + 1 / R2 + 1 / (R3 + rl))
    return vx / (R3 + rl) * 1000

IL_N_IDEAL = [IN * RN / (RN + rl) for rl in RLS]
for rl, it in zip(RLS, IL_N_IDEAL):
    assert abs(direct(rl) - it) < 1e-9
assert abs(direct(1e-9) - IN) < 1e-6              # short-circuit check

# ---- sample "measured" readings
IN_M = round(IN * (1 - 0.0029), 2)                # ammeter directly across A-B (short-circuit current, mA)
RN_M = round(RN * (1 + 0.0031) / 1000, 3)         # multimeter (kΩ) across A-B, Vs replaced by short
_dev = [-0.007, 0.006, 0.008]
IL_M = [round(direct(rl) * (1 + e), 2) for rl, e in zip(RLS, _dev)]                       # ammeter, direct (mA)
IL_N = [round(IN_M * RN_M / (RN_M + rl / 1000), 2) for rl in RLS]                         # current divider (mA)
ERR = [round(abs(m - t) / t * 100, 2) for m, t in zip(IL_M, IL_N)]

# worked example (RL = 1 kΩ)
K = 1
W_RTOT = round((R1 + R2 * R3 / (R2 + R3)) / 1000, 4)      # kΩ seen by source with A-B shorted
W_ITOT = round(I_TOT_SC * 1000, 2)                         # mA
W_IN = round(IN, 2); W_P12 = round(P12 / 1000, 4); W_RN = round(RN / 1000, 4)
W_IL = round(IL_N_IDEAL[K], 2)
VTH_EQ = IN * RN / 1000                                     # V, Norton -> Thevenin


def _selfcheck():
    assert abs(IN_M - IN) / IN < 0.01 and abs(RN_M * 1000 - RN) / RN < 0.01
    for k in range(N):
        assert abs(IL_M[k] - IL_N_IDEAL[k]) / IL_N_IDEAL[k] < 0.02
        assert ERR[k] < 2 and IL_M[k] < 10
    assert IN_M < 10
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


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255), mode="load"):
    """mode='load': RL + ammeter across A-B.  mode='short': ammeter alone across A-B (reads IN)."""
    W, H = int(1060 * scale), int(640 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(5))
    L, T, B = s(110), s(200), s(560)
    X, A = s(470), s(720)
    LX = s(930)

    def line(a, b, c=fg): d.line([a, b], fill=c, width=lw)
    def dot(x, y): d.ellipse([x - s(9), y - s(9), x + s(9), y + s(9)], fill=fg)
    def term(x, y, name, anchor):
        d.ellipse([x - s(13), y - s(13), x + s(13), y + s(13)], fill=bg or (0, 0, 0, 0), outline=fg, width=lw)
        d.text((x, y + (-s(22) if name == "A" else s(22))), name, font=font(s(30), "Bold"), fill=fg, anchor=anchor)

    _battery(d, s, L, T, B, fg, accent, lw, "Vs\n10 V")
    line((L, T), (s(220), T))
    _zig(d, (s(220), T), (s(360), T), fill=accent, width=lw, amp=s(18))
    d.text((s(290), T - s(32)), "R1 = 470 Ω", font=font(s(24), "Bold"), fill=accent, anchor="mb")
    line((s(360), T), (X, T)); dot(X, T)
    d.text((X, T - s(30)), "X", font=font(s(26), "Bold"), fill=fg, anchor="mb")
    line((X, T), (X, s(320)))
    _zig(d, (X, s(320)), (X, s(440)), fill=accent, width=lw, amp=s(18), vertical=True)
    d.text((X + s(30), s(380)), "R2 = 1 kΩ", font=font(s(24), "Bold"), fill=accent, anchor="lm")
    line((X, s(440)), (X, B)); dot(X, B)
    line((X, T), (s(500), T))
    _zig(d, (s(500), T), (s(640), T), fill=accent, width=lw, amp=s(18))
    d.text((s(570), T - s(32)), "R3 = 680 Ω", font=font(s(24), "Bold"), fill=accent, anchor="mb")
    line((s(640), T), (A - s(13), T))
    line((L, B), (A - s(13), B))
    line((A + s(13), T), (LX, T))
    r = s(40)
    if mode == "load":
        ay = s(300)
        line((LX, T), (LX, ay - r))
        d.ellipse([LX - r, ay - r, LX + r, ay + r], outline=meter, width=lw)
        d.text((LX, ay), "A", font=font(s(34), "Bold"), fill=meter, anchor="mm")
        d.text((LX - s(52), ay), "IL ↓", font=font(s(26), "Bold"), fill=accent, anchor="rm")
        line((LX, ay + r), (LX, s(390)))
        _zig(d, (LX, s(390)), (LX, s(500)), fill=accent, width=lw, amp=s(18), vertical=True)
        d.text((LX + s(28), s(445)), "RL", font=font(s(30), "Bold"), fill=accent, anchor="lm")
        line((LX, s(500)), (LX, B))
    else:
        ay = s(380)
        line((LX, T), (LX, ay - r))
        d.ellipse([LX - r, ay - r, LX + r, ay + r], outline=meter, width=lw)
        d.text((LX, ay), "A", font=font(s(34), "Bold"), fill=meter, anchor="mm")
        d.text((LX - s(52), ay), "IN ↓", font=font(s(26), "Bold"), fill=accent, anchor="rm")
        d.text((LX - s(20), s(480)), "(RL hata diya)", font=font(s(22), "Medium"), fill=meter, anchor="rm")
        line((LX, ay + r), (LX, B))
    line((LX, B), (A + s(13), B))
    term(A, T, "A", "mb"); term(A, B, "B", "mt")
    for x0, y0, x1, y1 in [(s(30), s(120), A - s(40), s(120)), (s(30), s(615), A - s(40), s(615)),
                           (s(30), s(120), s(30), s(615)), (A - s(40), s(120), A - s(40), s(615))]:
        n = int(max(abs(x1 - x0), abs(y1 - y0)) / s(24))
        for k in range(0, n, 2):
            d.line([(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n), (x0 + (x1 - x0) * (k + 1) / n, y0 + (y1 - y0) * (k + 1) / n)], fill=meter, width=max(2, lw - 2))
    d.text((s(40), s(80)), "Network → Norton equivalent banega" if mode == "load" else "Short-circuit test: A–B ke beech sirf ammeter",
           font=font(s(24), "Medium"), fill=meter)
    img.save(path)
    return img


def equiv(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255)):
    """Norton equivalent: current source IN || RN, feeding RL across A-B"""
    W, H = int(820 * scale), int(520 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(5))
    L, NX, T, B, A, LX = s(200), s(390), s(130), s(450), s(540), s(710)
    def line(a, b): d.line([a, b], fill=fg, width=lw)
    # current source
    cy, r = (T + B) // 2, s(48)
    line((L, T), (L, cy - r)); line((L, cy + r), (L, B))
    d.ellipse([L - r, cy - r, L + r, cy + r], outline=fg, width=lw)
    d.line([(L, cy + s(28)), (L, cy - s(22))], fill=accent, width=lw)
    d.polygon([(L, cy - s(34)), (L - s(14), cy - s(12)), (L + s(14), cy - s(12))], fill=accent)
    d.multiline_text((L - r - s(14), cy), f"IN\n{IN:.2f} mA", font=font(s(24)), fill=fg, anchor="rm", align="right")
    # RN in parallel
    line((L, T), (NX, T)); line((L, B), (NX, B))
    line((NX, T), (NX, s(235)))
    _zig(d, (NX, s(235)), (NX, s(345)), fill=accent, width=lw, amp=s(18), vertical=True)
    d.text((NX + s(28), s(290)), f"RN\n{RN:.1f} Ω", font=font(s(24), "Bold"), fill=accent, anchor="lm")
    line((NX, s(345)), (NX, B))
    for x in (L, NX):
        for y in (T, B):
            if x == NX: d.ellipse([x - s(8), y - s(8), x + s(8), y + s(8)], fill=fg)
    line((NX, T), (A - s(13), T)); line((NX, B), (A - s(13), B))
    line((A + s(13), T), (LX, T)); line((LX, T), (LX, s(240)))
    _zig(d, (LX, s(240)), (LX, s(350)), fill=accent, width=lw, amp=s(18), vertical=True)
    d.text((LX + s(28), s(295)), "RL", font=font(s(30), "Bold"), fill=accent, anchor="lm")
    line((LX, s(350)), (LX, B)); line((LX, B), (A + s(13), B))
    for y, n, an in [(T, "A", "mb"), (B, "B", "mt")]:
        d.ellipse([A - s(13), y - s(13), A + s(13), y + s(13)], outline=fg, width=lw)
        d.text((A, y + (-s(22) if n == "A" else s(22))), n, font=font(s(30), "Bold"), fill=fg, anchor=an)
    d.text((W // 2, s(30)), "IL = IN × RN / (RN + RL)", font=font(s(32), "Bold"), fill=meter, anchor="mt")
    img.save(path)
    return img


def graph(path, dark=True, size=(12, 5.4)):
    fg = "#E6ECF5" if dark else "#1A2233"
    bg = "#0F1724" if dark else "white"
    c1 = "#FFC43D" if dark else "#D9480F"
    c2 = "#58A6FF" if dark else "#1F6FD1"
    fig, ax = plt.subplots(figsize=size, dpi=150)
    fig.patch.set_facecolor(bg); ax.set_facecolor(bg)
    rl = np.linspace(0, 3.0, 300)
    ax.plot(rl, IN_M * RN_M / (RN_M + rl), color=c2, lw=2.5, label=f"Norton: IL = {IN_M:.2f} × {RN_M:.3f} / ({RN_M:.3f} + RL)")
    ax.plot([0], [IN_M], "s", color=c2, ms=10, zorder=3)
    ax.annotate(f"RL = 0 → IL = IN = {IN_M:.2f} mA", (0, IN_M), textcoords="offset points", xytext=(14, -22), color=c2, fontsize=12)
    xs = [r / 1000 for r in RLS]
    ax.plot(xs, IL_M, "o", color=c1, ms=11, label="Measured IL (direct)", zorder=3)
    for x, y in zip(xs, IL_M):
        ax.annotate(f"{y:.2f} mA", (x, y), textcoords="offset points", xytext=(10, 10), color=fg, fontsize=12)
    ax.set_xlabel("Load resistance RL (kΩ)", color=fg, fontsize=13)
    ax.set_ylabel("Load current IL (mA)", color=fg, fontsize=13)
    ax.set_title("Norton: measured IL vs current-divider IL", color=fg, fontsize=15)
    ax.set_xlim(0, 3.0); ax.set_ylim(0, 8)
    ax.tick_params(colors=fg)
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
    for sp in ["left", "bottom"]: ax.spines[sp].set_color(fg)
    ax.grid(alpha=0.15, color=fg)
    lg = ax.legend(loc="upper right", frameon=False, fontsize=12)
    for t in lg.get_texts(): t.set_color(fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print("IN", IN, "RN", RN, "P12", P12, "IN_M", IN_M, "RN_M", RN_M, "Itot", I_TOT_SC, "Vth", VTH_EQ)
    print("ideal", [round(x, 3) for x in IL_N_IDEAL], "meas", IL_M, "N", IL_N, "err", ERR, W_IL, W_RTOT, W_ITOT)
    o = "/tmp/claude-0/-home-claude-easyrgpv/3ca1f1e2-66ef-5b52-9e27-d120592cb1bb/scratchpad"
    circuit(f"{o}/c5.png", bg=(15, 23, 36, 255)); circuit(f"{o}/c5s.png", bg=(15, 23, 36, 255), mode="short")
    equiv(f"{o}/e5.png", bg=(15, 23, 36, 255)); graph(f"{o}/g5.png")
