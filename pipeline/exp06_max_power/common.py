from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- circuit: Vs with series source resistance Rs (dashed box = source / Thevenin equivalent),
#      load RL (decade resistance box) across A-B, ammeter in series, voltmeter across RL
VS = 10.0                                          # V
RS = 1000                                          # ohm
RLS = [200, 400, 600, 800, 1000, 1200, 1500, 2000, 3000]   # ohm
N = len(RLS)


def il(rl): return VS / (RS + rl) * 1000          # mA
def vl(rl): return VS * rl / (RS + rl)            # V
def p(rl): return vl(rl) * il(rl)                 # mW  (V × mA = mW)
def eta(rl): return rl / (RS + rl) * 100          # %

PMAX = VS ** 2 / (4 * RS) * 1000                  # mW at RL = RS
assert abs(p(RS) - PMAX) < 1e-9
# numerically confirm the peak is at RL = RS
_g = np.linspace(10, 10000, 200001)
assert abs(_g[np.argmax(VS ** 2 * _g / (RS + _g) ** 2)] - RS) < 1

# ---- sample "measured" readings: meter readings, power from measured V × I
_dv = [0.004, -0.003, 0.005, -0.002, 0.000, 0.003, -0.004, 0.002, -0.003]
_di = [-0.005, 0.004, -0.003, 0.003, -0.002, -0.004, 0.003, -0.002, 0.004]
VL_M = [round(vl(r) * (1 + e), 2) for r, e in zip(RLS, _dv)]
IL_M = [round(il(r) * (1 + e), 2) for r, e in zip(RLS, _di)]
P_M = [round(v * i, 2) for v, i in zip(VL_M, IL_M)]
P_T = [round(p(r), 2) for r in RLS]
ETA = [round(eta(r), 1) for r in RLS]
KMAX = int(np.argmax(P_M))
K = RLS.index(RS)

# worked example values
W_IL = round(il(RS), 2); W_VL = round(vl(RS), 2); W_P = round(p(RS), 2)
W_RL2 = 500; W_P2 = round(p(W_RL2), 2)            # compare: half of Rs
W_RL3 = 2000; W_P3 = round(p(W_RL3), 2)           # compare: double of Rs


def _selfcheck():
    assert KMAX == K, "measured peak must be at RL = Rs"
    for k in range(N):
        assert abs(P_M[k] - P_T[k]) / P_T[k] < 0.015
        assert IL_M[k] < 10 and VL_M[k] < 10
    assert ETA[K] == 50.0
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


def _meter(d, s, c, r, letter, color, lw):
    x, y = c
    d.ellipse([x - r, y - r, x + r, y + r], outline=color, width=lw)
    d.text((x, y), letter, font=font(s(34), "Bold"), fill=color, anchor="mm")


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255)):
    W, H = int(1060 * scale), int(640 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(5))
    L, T, B = s(130), s(200), s(560)
    A = s(470)                    # terminals
    AMX = s(610)                  # ammeter x on top wire
    LX = s(780)                   # RL column
    VX = s(960)                   # voltmeter column

    def line(a, b, c=fg): d.line([a, b], fill=c, width=lw)
    def dot(x, y): d.ellipse([x - s(9), y - s(9), x + s(9), y + s(9)], fill=fg)

    _battery(d, s, L, T, B, fg, accent, lw, "Vs\n10 V")
    line((L, T), (s(240), T))
    _zig(d, (s(240), T), (s(380), T), fill=accent, width=lw, amp=s(18))
    d.text((s(310), T - s(32)), "Rs = 1 kΩ", font=font(s(26), "Bold"), fill=accent, anchor="mb")
    line((s(380), T), (A - s(13), T)); line((L, B), (A - s(13), B))
    # ammeter in series on top wire
    r = s(40)
    line((A + s(13), T), (AMX - r, T))
    _meter(d, s, (AMX, T), r, "A", meter, lw)
    d.text((AMX, T - s(52)), "IL →", font=font(s(26), "Bold"), fill=accent, anchor="mb")
    line((AMX + r, T), (VX, T)); dot(LX, T); dot(LX, B)
    # RL (variable: decade box) with arrow
    line((LX, T), (LX, s(320)))
    _zig(d, (LX, s(320)), (LX, s(440)), fill=accent, width=lw, amp=s(18), vertical=True)
    line((LX, s(440)), (LX, B))
    d.line([(LX - s(50), s(450)), (LX + s(44), s(310))], fill=accent, width=max(2, lw - 1))
    d.polygon([(LX + s(52), s(298)), (LX + s(26), s(310)), (LX + s(44), s(330))], fill=accent)
    d.multiline_text((LX - s(40), s(380)), "RL\n(DRB)", font=font(s(26), "Bold"), fill=accent, anchor="rm", align="right")
    # voltmeter across RL
    line((VX, T), (VX, s(380) - r)); _meter(d, s, (VX, s(380)), r, "V", meter, lw); line((VX, s(380) + r), (VX, B))
    d.text((VX + s(50), s(380)), "VL", font=font(s(26), "Bold"), fill=accent, anchor="lm")
    line((A + s(13), B), (VX, B))
    for y, name, an in [(T, "A", "mb"), (B, "B", "mt")]:
        d.ellipse([A - s(13), y - s(13), A + s(13), y + s(13)], fill=bg or (0, 0, 0, 0), outline=fg, width=lw)
        d.text((A, y + (-s(22) if name == "A" else s(22))), name, font=font(s(30), "Bold"), fill=fg, anchor=an)
    for x0, y0, x1, y1 in [(s(30), s(120), A - s(40), s(120)), (s(30), s(615), A - s(40), s(615)),
                           (s(30), s(120), s(30), s(615)), (A - s(40), s(120), A - s(40), s(615))]:
        n = int(max(abs(x1 - x0), abs(y1 - y0)) / s(24))
        for k in range(0, n, 2):
            d.line([(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n), (x0 + (x1 - x0) * (k + 1) / n, y0 + (y1 - y0) * (k + 1) / n)], fill=meter, width=max(2, lw - 2))
    d.text((s(40), s(80)), "Source (ya Thevenin equivalent)", font=font(s(24), "Medium"), fill=meter)
    d.text((s(700), s(80)), "Load: decade box", font=font(s(24), "Medium"), fill=meter)
    img.save(path)
    return img


def graph(path, dark=True, size=(12, 5.4)):
    fg = "#E6ECF5" if dark else "#1A2233"
    bg = "#0F1724" if dark else "white"
    c1 = "#FFC43D" if dark else "#D9480F"
    c2 = "#58A6FF" if dark else "#1F6FD1"
    c3 = "#50DC8C" if dark else "#1E8E4E"
    fig, ax = plt.subplots(figsize=size, dpi=150)
    fig.patch.set_facecolor(bg); ax.set_facecolor(bg)
    rl = np.linspace(0.05, 3.2, 400)
    ax.plot(rl, VS ** 2 * rl / (RS / 1000 + rl) ** 2, color=c2, lw=2.5, label="Theory: P = Vs²·RL / (Rs + RL)²")
    xs = [r / 1000 for r in RLS]
    ax.plot(xs, P_M, "o", color=c1, ms=10, label="Measured P = VL × IL", zorder=3)
    ax.axvline(RS / 1000, color=c3, ls="--", lw=1.6)
    ax.annotate(f"Pmax = {P_M[K]:.2f} mW\nRL = Rs = 1 kΩ", (1.0, P_M[K]), textcoords="data", xytext=(1.08, 9),
                color=c3, fontsize=12, fontweight="bold")
    ax.set_xlabel("Load resistance RL (kΩ)", color=fg, fontsize=13)
    ax.set_ylabel("Power in load P (mW)", color=fg, fontsize=13)
    ax.set_title("Maximum Power Transfer: P vs RL", color=fg, fontsize=15)
    ax.set_xlim(0, 3.2); ax.set_ylim(0, 30)
    ax.tick_params(colors=fg)
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
    for sp in ["left", "bottom"]: ax.spines[sp].set_color(fg)
    ax.grid(alpha=0.15, color=fg)
    lg = ax.legend(loc="lower right", frameon=False, fontsize=12)
    for t in lg.get_texts(): t.set_color(fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print("PMAX", PMAX, "K", K, "KMAX", KMAX)
    for k in range(N):
        print(RLS[k], round(il(RLS[k]), 3), round(vl(RLS[k]), 3), P_T[k], "|", IL_M[k], VL_M[k], P_M[k], ETA[k])
    print(W_IL, W_VL, W_P, W_P2, W_P3)
    o = "/tmp/claude-0/-home-claude-easyrgpv/3ca1f1e2-66ef-5b52-9e27-d120592cb1bb/scratchpad"
    circuit(f"{o}/c6.png", bg=(15, 23, 36, 255)); graph(f"{o}/g6.png"); graph(f"{o}/g6v.png", size=(6.6, 7.4))
