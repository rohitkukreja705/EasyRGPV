from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

V = [2, 4, 6, 8, 10]
I = [19.8, 40.1, 59.7, 80.3, 99.6]
R = [round(v / (i / 1000), 1) for v, i in zip(V, I)]
RAVG = round(sum(R) / len(R), 1)


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0):
    W, H = int(1000 * scale), int(600 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(5))
    L, T, Rx, B = s(120), s(110), s(700), s(490)

    def line(a, b, c=fg):
        d.line([a, b], fill=c, width=lw)

    # battery on left side (vertical)
    by = (T + B) // 2
    line((L, T), (L, by - s(40)))
    line((L, by + s(40)), (L, B))
    d.line([(L - s(50), by - s(40)), (L + s(50), by - s(40))], fill=fg, width=lw)
    d.line([(L - s(25), by - s(15)), (L + s(25), by - s(15))], fill=fg, width=lw * 2)
    d.line([(L - s(50), by + s(10)), (L + s(50), by + s(10))], fill=fg, width=lw)
    d.line([(L - s(25), by + s(35)), (L + s(25), by + s(35))], fill=fg, width=lw * 2)
    line((L, by + s(35)), (L, by + s(40)))
    d.text((L - s(70), by - s(70)), "+", font=font(s(36)), fill=accent)
    d.text((L - s(115), by + s(70)), "DC\n0-30V", font=font(s(26)), fill=fg)

    # top wire with ammeter and key
    ax = s(300)
    line((L, T), (ax - s(45), T))
    d.ellipse([ax - s(45), T - s(45), ax + s(45), T + s(45)], outline=accent, width=lw)
    d.text((ax, T), "A", font=font(s(44), "Bold"), fill=accent, anchor="mm")
    line((ax + s(45), T), (s(450), T))
    # rheostat zigzag
    zx0, zx1 = s(450), s(600)
    pts = [(zx0, T)]
    n = 6
    for k in range(1, n * 2):
        x = zx0 + (zx1 - zx0) * k / (n * 2)
        pts.append((x, T + (s(-20) if k % 2 else s(20))))
    pts.append((zx1, T))
    d.line(pts, fill=fg, width=lw, joint="curve")
    d.line([(s(470), T + s(40)), (s(585), T - s(40))], fill=fg, width=max(2, lw - 2))
    d.polygon([(s(585), T - s(40)), (s(565), T - s(36)), (s(578), T - s(22))], fill=fg)
    d.text(((zx0 + zx1) // 2, T - s(70)), "Rheostat", font=font(s(24)), fill=fg, anchor="mm")
    line((zx1, T), (Rx, T))

    # resistor R on right side (vertical zigzag)
    ry0, ry1 = s(220), s(380)
    line((Rx, T), (Rx, ry0))
    pts = [(Rx, ry0)]
    for k in range(1, n * 2):
        y = ry0 + (ry1 - ry0) * k / (n * 2)
        pts.append((Rx + (s(-22) if k % 2 else s(22)), y))
    pts.append((Rx, ry1))
    d.line(pts, fill=accent, width=lw, joint="curve")
    d.text((Rx - s(40), (ry0 + ry1) // 2), "R", font=font(s(40), "Bold"), fill=accent, anchor="rm")
    line((Rx, ry1), (Rx, B))
    line((Rx, B), (L, B))

    # voltmeter across R
    vx = s(860)
    line((Rx, ry0 - s(20)), (vx, ry0 - s(20)))
    line((vx, ry0 - s(20)), (vx, (ry0 + ry1) // 2 - s(45)))
    vy = (ry0 + ry1) // 2
    d.ellipse([vx - s(45), vy - s(45), vx + s(45), vy + s(45)], outline=accent, width=lw)
    d.text((vx, vy), "V", font=font(s(44), "Bold"), fill=accent, anchor="mm")
    line((vx, vy + s(45)), (vx, ry1 + s(20)))
    line((vx, ry1 + s(20)), (Rx, ry1 + s(20)))
    for p in [(Rx, ry0 - s(20)), (Rx, ry1 + s(20))]:
        d.ellipse([p[0] - s(9), p[1] - s(9), p[0] + s(9), p[1] + s(9)], fill=fg)
    img.save(path)
    return img


def graph(path, dark=True, size=(8, 5.4)):
    fg = "#E6ECF5" if dark else "#1A2233"
    bg = "#0F1724" if dark else "white"
    acc = "#FFC43D" if dark else "#D9480F"
    fig, ax = plt.subplots(figsize=size, dpi=150)
    fig.patch.set_facecolor(bg); ax.set_facecolor(bg)
    ax.plot([0] + I, [0] + V, color=acc, lw=3)
    ax.scatter(I, V, color=fg, s=60, zorder=3)
    ax.set_xlabel("Current I (mA)", color=fg, fontsize=14)
    ax.set_ylabel("Voltage V (volts)", color=fg, fontsize=14)
    ax.set_title("V vs I  ->  seedhi line (straight line)", color=fg, fontsize=15)
    ax.tick_params(colors=fg)
    for sp in ax.spines.values(): sp.set_color(fg)
    ax.grid(alpha=0.2, color=fg)
    ax.text(10, 8.5, f"Slope = V/I = R = {RAVG} ohm", color=acc, fontsize=14)
    ax.set_xlim(0, 110); ax.set_ylim(0, 11)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)
