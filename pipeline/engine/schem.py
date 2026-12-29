"""Tiny schematic-drawing kit. A topic writes ONE function draw(sc, **state) using these
primitives on a fixed 1100x560 design grid; the same function makes the dark video image,
the light PDF image, zoomed crops and red highlight rings.

    def draw(sc, temp=60):
        sc.vcc(100, 60); sc.resistor_v(100, 60, 250, "R1 2.7k"); sc.gnd(100, 250)
    SPOTS = {"r1": (100, 155, 60)}            # x, y, radius of each highlight ring
    path = schem.render(draw, "out.png", hl="r1", temp=60)
"""
import math
from PIL import Image, ImageDraw
from theme import font, DARK, LIGHT

GRID_W, GRID_H = 1100, 560


class Sch:
    def __init__(self, scale=1.0, pal=DARK, w=GRID_W, h=GRID_H):
        self.k, self.p = scale, pal
        self.img = Image.new("RGBA", (int(w * scale), int(h * scale)), pal["bg"] or (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)
        self.lw = max(3, int(4 * scale))

    # --- helpers
    def s(self, v): return v * self.k
    def P(self, x, y): return (self.s(x), self.s(y))
    def c(self, name): return self.p.get(name, name) if isinstance(name, str) else name

    TEXT_BOOST = 1.4   # labels must stay readable when the 1100-wide drawing is shown at ~1000 px or on a phone

    def text(self, x, y, t, size=15, color="fg", anchor="lm", weight="Medium"):
        self.d.text(self.P(x, y), t, font=font(self.s(size * self.TEXT_BOOST), weight), fill=self.c(color), anchor=anchor)

    def wire(self, *pts, color="fg"):
        self.d.line([self.P(*p) for p in pts], fill=self.c(color), width=self.lw)

    def hop(self, x0, x1, y, xc, color="fg"):
        """horizontal wire from x0 to x1 at y that jumps over a vertical wire at xc (not connected)"""
        r = 14; self.wire((x0, y), (xc - r, y), color=color); self.wire((xc + r, y), (x1, y), color=color)
        self.d.arc([*self.P(xc - r, y - r), *self.P(xc + r, y + r)], 180, 360, fill=self.c(color), width=self.lw)

    def dot(self, x, y, color="fg"):
        r = self.s(6); X, Y = self.P(x, y); self.d.ellipse([X - r, Y - r, X + r, Y + r], fill=self.c(color))

    # --- parts (vertical parts run from y0 to y1 at x; horizontal from x0 to x1 at y)
    def _zig(self, a, b, horiz, color, n=6, amp=11):
        (x0, y0), (x1, y1) = a, b
        L = (x1 - x0) if horiz else (y1 - y0); lead = L * 0.22
        pts = [a]
        for i in range(n * 2 + 1):
            t = lead + (L - 2 * lead) * i / (n * 2)
            off = 0 if i in (0, n * 2) else (amp if i % 2 else -amp)
            pts.append((x0 + t, y0 + off) if horiz else (x0 + off, y0 + t))
        pts.append(b)
        self.wire(*pts, color=color)

    def resistor_v(self, x, y0, y1, label=None, color="fg", side="r"):
        self._zig((x, y0), (x, y1), False, color)
        if label: self.text(x + (18 if side == "r" else -18), (y0 + y1) / 2, label, 14, "fg", "lm" if side == "r" else "rm")

    def resistor_h(self, x0, x1, y, label=None, color="fg"):
        self._zig((x0, y), (x1, y), True, color)
        if label: self.text((x0 + x1) / 2, y + 18, label, 14, "fg", "mt")

    def thermistor_v(self, x, y0, y1, label=None, color="fg"):
        self.resistor_v(x, y0, y1, label, color)
        m = (y0 + y1) / 2; self.wire((x - 22, m + 22), (x + 22, m - 22), (x + 32, m - 22), color=color)

    def ldr_v(self, x, y0, y1, label=None, color="fg"):
        self.resistor_v(x, y0, y1, label, color)
        m = (y0 + y1) / 2; X, Y = self.P(x, m); r = self.s(24)
        self.d.ellipse([X - r, Y - r * 1.5, X + r, Y + r * 1.5], outline=self.c(color), width=max(2, self.lw - 2))
        for j in (0, 1): self.arrow((x - 60, m - 30 + j * 16), (x - 30, m - 14 + j * 16), "acc")

    def capacitor_v(self, x, y0, y1, label=None, color="fg"):
        m = (y0 + y1) / 2; self.wire((x, y0), (x, m - 6), color=color); self.wire((x, m + 6), (x, y1), color=color)
        self.wire((x - 20, m - 6), (x + 20, m - 6), color=color); self.wire((x - 20, m + 6), (x + 20, m + 6), color=color)
        if label: self.text(x + 26, m, label, 14)

    def capacitor_h(self, x0, x1, y, label=None, color="fg"):
        m = (x0 + x1) / 2; self.wire((x0, y), (m - 6, y), color=color); self.wire((m + 6, y), (x1, y), color=color)
        self.wire((m - 6, y - 20), (m - 6, y + 20), color=color); self.wire((m + 6, y - 20), (m + 6, y + 20), color=color)
        if label: self.text(m, y - 28, label, 14, "fg", "mb")

    def mic_v(self, x, y0, y1, label="Mic", color="fg"):
        """electret microphone: circle with a bar on its left, leads at top/bottom"""
        m = (y0 + y1) / 2; r = 26; self.wire((x, y0), (x, m - r), color=color); self.wire((x, m + r), (x, y1), color=color)
        X, Y = self.P(x, m); R = self.s(r)
        self.d.ellipse([X - R, Y - R, X + R, Y + R], outline=self.c(color), width=self.lw)
        self.wire((x - r, m - r), (x - r, m + r), color=color)
        if label: self.text(x - r - 10, m, label, 14, color, "rm")

    def relay(self, x, y0, y1, xs, on=False, label="Relay"):
        """coil from (x, y0) to (x, y1); its switch contact is drawn by switch_v at xs (dashed link shows the coupling)"""
        m = (y0 + y1) / 2; c = "acc" if on else "fg"
        self.wire((x, y0), (x, m - 30)); self.wire((x, m + 30), (x, y1))
        self.d.rectangle([*self.P(x - 20, m - 30), *self.P(x + 20, m + 30)], outline=self.c(c), width=self.lw)
        self.wire((x - 20, m + 30), (x + 20, m - 30), color=c)
        for xx in range(int(x + 30), int(xs - 20), 18): self.wire((xx, m), (xx + 9, m), color="mut")
        self.text(x, m - 42, label, 14, c, "mb")

    def switch_v(self, x, y0, y1, closed=False, color="fg"):
        m = (y0 + y1) / 2; c = "acc" if closed else color
        self.wire((x, y0), (x, m - 25), color=c); self.wire((x, m + 25), (x, y1), color=c)
        self.dot(x, m - 25, c); self.dot(x, m + 25, c)
        self.wire((x, m + 25), (x, m - 25) if closed else (x - 28, m - 18), color=c)

    def reed_v(self, x, y0, y1, closed=False, label="Reed switch", magnet=None):
        """reed switch: switch_v inside a glass capsule; magnet='near' / 'far' draws the N-S bar magnet beside it"""
        m = (y0 + y1) / 2; self.switch_v(x, y0, y1, closed)
        self.d.rounded_rectangle([*self.P(x - 40, m - 42), *self.P(x + 16, m + 42)], self.s(20), outline=self.c("mut"), width=max(2, self.lw - 2))
        if label: self.text(x + 26, m, label, 14, "acc" if closed else "fg")
        if magnet:
            mx = x - 70 if magnet == "near" else x - 150
            self.d.rectangle([*self.P(mx - 12, m - 40), *self.P(mx + 12, m)], fill=self.c("red"))
            self.d.rectangle([*self.P(mx - 12, m), *self.P(mx + 12, m + 40)], fill=self.c("blue"))
            self.text(mx, m - 20, "N", 13, (255, 255, 255), "mm", "Bold"); self.text(mx, m + 20, "S", 13, (255, 255, 255), "mm", "Bold")
            self.text(mx, m + 58, "magnet", 12, "mut", "mm")

    def probe_v(self, x, y0, y1, wet=False, label="Soil probe"):
        """two-plate soil/water probe in a soil box; wet=True tints the soil blue (low resistance)"""
        m = (y0 + y1) / 2
        self.wire((x, y0), (x, m - 22)); self.wire((x, m + 22), (x, y1))
        self.d.rectangle([*self.P(x - 42, m - 34), *self.P(x + 42, m + 34)], fill=(40, 70, 120) if wet else (92, 64, 40))
        for yy in (m - 22, m + 22): self.d.line([self.P(x - 28, yy), self.P(x + 28, yy)], fill=self.c("fg"), width=self.lw + 2)
        for i in range(7): self.dot(x - 24 + i * 8, m + (4 if i % 2 else -4), "mut")
        if label: self.text(x + 50, m, label, 14, "fg")

    def gas_v(self, x, y0, y1, gas=False, label="MQ-2"):
        """gas sensor (MQ-x sensing element): variable resistor in a circle; gas=True draws a gas cloud beside it"""
        m = (y0 + y1) / 2; r = 36; c = "acc" if gas else "fg"
        self.wire((x, y0), (x, m - r)); self.wire((x, m + r), (x, y1))
        self._zig((x, m - r), (x, m + r), False, c, n=4, amp=9)
        X, Y = self.P(x, m); R = self.s(r)
        self.d.ellipse([X - R, Y - R, X + R, Y + R], outline=self.c(c), width=max(2, self.lw - 1))
        self.arrow((x - 26, m + 26), (x + 26, m - 26), c)
        if gas:
            for dx, dy, rr in ((58, -20, 12), (74, 4, 15), (60, 26, 10), (88, -14, 9)):
                Xg, Yg = self.P(x + dx, m + dy); Rg = self.s(rr); self.d.ellipse([Xg - Rg, Yg - Rg, Xg + Rg, Yg + Rg], fill=(120, 170, 90))
        if label: self.text(x + r + 8, m + r + 10, label, 14, c)

    def motor_v(self, x, y0, y1, on=False, label="Pump"):
        """DC motor / pump: circle with M"""
        m = (y0 + y1) / 2; r = 28; c = "acc" if on else "fg"
        self.wire((x, y0), (x, m - r)); self.wire((x, m + r), (x, y1))
        X, Y = self.P(x, m); R = self.s(r)
        self.d.ellipse([X - R, Y - R, X + R, Y + R], outline=self.c(c), width=self.lw)
        self.text(x, m, "M", 22, c, "mm", "Bold")
        if label: self.text(x - r - 10, m, label, 14, c, "rm")

    def lamp_v(self, x, y0, y1, on=False, label="Lamp"):
        m = (y0 + y1) / 2; r = 26; c = "acc" if on else "fg"
        self.wire((x, y0), (x, m - r)); self.wire((x, m + r), (x, y1))
        X, Y = self.P(x, m); R = self.s(r)
        self.d.ellipse([X - R, Y - R, X + R, Y + R], outline=self.c(c), width=self.lw, fill=self.c(c) if on else None)
        k = r * 0.7; self.wire((x - k, m - k), (x + k, m + k), color="fg" if not on else (20, 20, 20))
        self.wire((x - k, m + k), (x + k, m - k), color="fg" if not on else (20, 20, 20))
        if label: self.text(x + r + 10, m, label, 14, c)

    def diode(self, a, b, color="fg", fill=None):
        """anode a -> cathode b (any direction)"""
        (x0, y0), (x1, y1) = a, b; ang = math.atan2(y1 - y0, x1 - x0); L = math.hypot(x1 - x0, y1 - y0)
        ux, uy = math.cos(ang), math.sin(ang); px, py = -uy, ux; m = L / 2; h = 16
        tri = [(x0 + ux * (m - h) + px * h, y0 + uy * (m - h) + py * h), (x0 + ux * (m - h) - px * h, y0 + uy * (m - h) - py * h),
               (x0 + ux * (m + h), y0 + uy * (m + h))]
        self.wire(a, (x0 + ux * (m - h), y0 + uy * (m - h)), color=color)
        self.wire((x0 + ux * (m + h), y0 + uy * (m + h)), b, color=color)
        self.d.polygon([self.P(*t) for t in tri], outline=self.c(color), fill=self.c(fill) if fill else None)
        cx, cy = x0 + ux * (m + h), y0 + uy * (m + h)
        self.wire((cx + px * h, cy + py * h), (cx - px * h, cy - py * h), color=color)

    def led(self, a, b, color="red", on=False):
        self.diode(a, b, color, fill=color if on else (60, 66, 80))
        (x0, y0), (x1, y1) = a, b; mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        for j in (0, 1): self.arrow((mx + 16, my + 4 + j * 14), (mx + 36, my - 8 + j * 14), color)

    def arrow(self, a, b, color="fg"):
        self.wire(a, b, color=color)
        ang = math.atan2(b[1] - a[1], b[0] - a[0]); L = 10
        tip = [b, (b[0] - L * math.cos(ang - 0.5), b[1] - L * math.sin(ang - 0.5)), (b[0] - L * math.cos(ang + 0.5), b[1] - L * math.sin(ang + 0.5))]
        self.d.polygon([self.P(*t) for t in tip], fill=self.c(color))

    def vcc(self, x, y, label="+9 V"):
        self.wire((x - 14, y), (x + 14, y), color="red"); self.text(x, y - 6, label, 13, "red", "mb")

    def gnd(self, x, y):
        for i, w in enumerate((18, 11, 5)): self.wire((x - w, y + i * 6), (x + w, y + i * 6))

    def battery_v(self, x, y0, y1, label="9 V"):
        m = (y0 + y1) / 2; self.wire((x, y0), (x, m - 22), color="red")
        for i, (w, lw) in enumerate(((24, 0), (13, 2), (24, 0), (13, 2))):
            yy = m - 22 + i * 15; self.d.line([self.P(x - w, yy), self.P(x + w, yy)], fill=self.c("red" if lw == 0 else "fg"), width=self.lw + lw)
        self.wire((x, m + 23), (x, y1)); self.text(x - 32, m, label, 15, "fg", "rm")

    def npn(self, bx, by, label="BC547"):
        """base lead ends at (bx, by); collector up at (bx+35, by-70), emitter down at (bx+35, by+70)"""
        xc = bx + 35
        self.wire((bx, by - 30), (bx, by + 30))
        self.wire((bx, by - 14), (xc, by - 42), (xc, by - 70)); self.arrow((bx, by + 14), (xc, by + 42)); self.wire((xc, by + 42), (xc, by + 70))
        X0, Y0 = self.P(bx - 18, by - 58); X1, Y1 = self.P(xc + 12, by + 58)
        self.d.ellipse([X0, Y0, X1, Y1], outline=self.c("fg"), width=max(2, self.lw - 2))
        self.text(xc + 16, by + 20, label, 15)
        return (xc, by - 70), (xc, by + 70)

    def opamp(self, x, ytop, ybot, label="LM358", plus_top=True):
        """triangle from x (inputs) to x+150 (output); returns (in_top_y, in_bot_y, out_xy)"""
        h = ybot - ytop; xo = x + 150; yc = (ytop + ybot) / 2
        self.d.polygon([self.P(x, ytop), self.P(x, ybot), self.P(xo, yc)], outline=self.c("fg"), width=self.lw)
        yt, yb = ytop + h * 0.25, ytop + h * 0.75
        self.text(x + 12, yt, "+" if plus_top else "−", 17, "fg", "lm", "Bold"); self.text(x + 12, yb, "−" if plus_top else "+", 17, "fg", "lm", "Bold")
        self.text(x + 62, yc, label, 13, "fg", "mm")
        return yt, yb, (xo, yc)

    def ic(self, x, y, w, h, label, pins_l=(), pins_r=()):
        """box IC; pins_* = [(name, y_offset)]; returns dict name -> (x, y) pin end"""
        self.d.rectangle([*self.P(x, y), *self.P(x + w, y + h)], outline=self.c("fg"), width=self.lw)
        self.text(x + w / 2, y + h / 2, label, 15, "fg", "mm", "Bold")
        pins = {}
        for n, oy in pins_l: self.wire((x - 30, y + oy), (x, y + oy)); self.text(x + 6, y + oy, n, 11, "mut"); pins[n] = (x - 30, y + oy)
        for n, oy in pins_r: self.wire((x + w, y + oy), (x + w + 30, y + oy)); self.text(x + w - 6, y + oy, n, 11, "mut", "rm"); pins[n] = (x + w + 30, y + oy)
        return pins

    def buzzer(self, x, y0, y1, on=False):
        m = (y0 + y1) / 2; c = "acc" if on else "fg"
        self.wire((x, y0), (x, m - 27)); self.wire((x, m + 27), (x, y1))
        self.d.rectangle([*self.P(x - 22, m - 27), *self.P(x + 22, m + 27)], outline=self.c(c), width=self.lw)
        X, Y = self.P(x, m); r = self.s(15); self.d.pieslice([X - r, Y - r, X + r, Y + r], 90, 270, fill=self.c(c))
        self.text(x - 30, m, "Buzzer", 14, c, "rm")
        if on:
            for j in range(2):
                self.d.arc([*self.P(x + 22 + j * 9, m - 17 - j * 6), *self.P(x + 44 + j * 12, m + 17 + j * 6)], -60, 60, fill=self.c(c), width=max(2, self.lw - 2))

    def meter(self, x, y, letter):
        X, Y = self.P(x, y); r = self.s(30)
        self.d.ellipse([X - r, Y - r, X + r, Y + r], outline=self.c("meter"), width=self.lw)
        self.text(x, y, letter, 26, "meter", "mm", "Bold")

    def box(self, x, y, w, h, label, color="fg", sub=None):
        """block for block diagrams (IT/CSE topics)"""
        self.d.rounded_rectangle([*self.P(x, y), *self.P(x + w, y + h)], self.s(14), outline=self.c(color), width=self.lw)
        self.text(x + w / 2, y + h / 2 - (10 if sub else 0), label, 18, color, "mm", "Bold")
        if sub: self.text(x + w / 2, y + h / 2 + 16, sub, 13, "mut", "mm")

    def ring(self, x, y, r):
        X, Y, R = *self.P(x, y), self.s(r)
        for w, c in ((max(6, self.lw + 3), (0, 0, 0)), (max(4, self.lw), self.c("ring"))):
            self.d.ellipse([X - R, Y - R, X + R, Y + R], outline=c, width=w)


_cache = {}


def render(draw, path, spots=None, hl=None, zoom=False, light=False, scale=1.0, size=(GRID_W, GRID_H), **state):
    """Run draw(sc, **state) and save a PNG. zoom=True: 2x crop (560x400 grid units) around spot `hl`."""
    key = (path, hl, zoom, light, scale, tuple(sorted(state.items())))
    if key in _cache: return _cache[key]
    k = 2.0 if zoom else scale
    sc = Sch(k, LIGHT if light else DARK, *size)
    draw(sc, **state)
    if hl: sc.ring(*spots[hl])
    img = sc.img
    if zoom and hl:
        x, y, _ = spots[hl]; cw, ch = 560, 400
        x0 = max(0, min(size[0] - cw, x - cw / 2)); y0 = max(0, min(size[1] - ch, y - ch / 2))
        img = img.crop((int(k * x0), int(k * y0), int(k * (x0 + cw)), int(k * (y0 + ch))))
    img.save(path); _cache[key] = path
    return path
