from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- H-bridge with L293D (one channel: pins 1,2,3,6,7), 9 V motor supply on pin 8, 5 V logic on pin 16.
#  Sample small DC motor: armature resistance Ra (DMM), back-EMF constant KE, no-load (friction) current I0.
VS = 9.0                  # motor supply (pin 8, VCC2)
VLOGIC = 5.0              # pin 16, VCC1
V_HI_DROP = 1.3           # sample: high-side (source) drop at ~0.1-0.2 A (datasheet typ VCC2-1.4 V at 1 A)
V_LO_DROP = 1.1           # sample: low-side (sink) drop (datasheet typ 1.2 V at 1 A)
V_DROP = V_HI_DROP + V_LO_DROP          # 2.4 V lost inside the IC
RA = 8.0                  # ohm
KE = 0.0016               # V per rpm
I0 = 0.12                 # A, no-load current
I_CONT = 0.6              # L293D continuous output current per channel
I_PEAK = 1.2              # non-repetitive peak


def vmotor(vs=VS): return max(vs - V_DROP, 0.0)
def rpm(vm): return max((vm - I0 * RA) / KE, 0.0)

VM = vmotor()                             # 6.6 V across motor
RPM = rpm(VM)                             # no-load speed
OUT_H = VS - V_HI_DROP                    # 7.7 V on the high output
OUT_L = V_LO_DROP                         # 1.1 V on the low output
P_IC = V_DROP * I0                        # power lost in the IC while running
P_MOT = VM * I0
I_STALL = VM / RA                         # if shaft is held (estimate, same drop)
EFF = VM / VS
SUPPLIES = [5.0, 9.0, 12.0]
SUP = [dict(vs=v, vm=round(vmotor(v), 2), rpm=round(rpm(vmotor(v))), pct=round(100 * vmotor(v) / v)) for v in SUPPLIES]

# Truth table (EN, IN1, IN2) -> state, motor voltage (OUT1 - OUT2), current, direction
TT = [
    dict(en=1, a=1, b=0, o1="H", o2="L", vm=+VM, i=I0, st="Forward (CW)"),
    dict(en=1, a=0, b=1, o1="L", o2="H", vm=-VM, i=I0, st="Reverse (CCW)"),
    dict(en=1, a=0, b=0, o1="L", o2="L", vm=0.0, i=0.0, st="Brake (fast stop)"),
    dict(en=1, a=1, b=1, o1="H", o2="H", vm=0.0, i=0.0, st="Brake (fast stop)"),
    dict(en=0, a="X", b="X", o1="Z", o2="Z", vm=None, i=0.0, st="Coast (free stop)"),
]


def _selfcheck():
    assert abs(V_DROP - 2.4) < 1e-12 and abs(VM - 6.6) < 1e-12
    assert abs(OUT_H - 7.7) < 1e-12 and abs(OUT_H - OUT_L - VM) < 1e-12
    assert abs(RPM - 3525) < 1e-6
    assert abs(P_IC - 0.288) < 1e-9 and abs(P_MOT - 0.792) < 1e-9
    assert abs(I_STALL - 0.825) < 1e-9 and I_CONT < I_STALL < I_PEAK
    assert SUP[0]["vm"] == 2.6 and SUP[2]["vm"] == 9.6 and SUP[0]["pct"] == 52
    assert 4.5 <= VS <= 36
_selfcheck()


# ---------------- drawings
def switch_v(d, s, x, y0, y1, closed, color, on, lw, name):
    """vertical switch between y0 (top) and y1 (bottom)"""
    a, b = y0 + (y1 - y0) * 0.3, y0 + (y1 - y0) * 0.7
    d.line([(x, y0), (x, a)], fill=color, width=lw); d.line([(x, b), (x, y1)], fill=color, width=lw)
    r = s(7)
    for yy in (a, b): d.ellipse([x - r, yy - r, x + r, yy + r], fill=color)
    if closed:
        d.line([(x, a), (x, b)], fill=on, width=lw + 2)
    else:
        d.line([(x, b), (x - s(32), a + s(6))], fill=color, width=lw)
    d.text((x - s(42) if closed else x - s(46), (a + b) / 2), name, font=font(s(22), "Bold"),
           fill=on if closed else color, anchor="rm")


def motor(d, s, x, y, color, lw, accent):
    r = s(38)
    d.ellipse([x - r, y - r, x + r, y + r], outline=color, width=lw)
    d.text((x, y), "M", font=font(s(36), "Bold"), fill=accent, anchor="mm")


def arrow(d, a, b, c, w):
    import math
    d.line([a, b], fill=c, width=w)
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); L = w * 3.2
    d.polygon([b, (b[0] - L * math.cos(ang - 0.5), b[1] - L * math.sin(ang - 0.5)),
               (b[0] - L * math.cos(ang + 0.5), b[1] - L * math.sin(ang + 0.5))], fill=c)


def bridge(d, s, ox, fg, accent, lw, state="fwd"):
    green, red = (80, 220, 140), (255, 90, 90)
    XL, XR, YT, YB, YM = ox + s(120), ox + s(400), s(150), s(560), s(355)
    d.line([(XL - s(30), YT), (XR + s(30), YT)], fill=red, width=lw)
    d.text(((XL + XR) / 2, YT - s(14)), "+9 V", font=font(s(24), "Bold"), fill=red, anchor="mb")
    d.line([(XL - s(30), YB), (XR + s(30), YB)], fill=fg, width=lw)
    d.text(((XL + XR) / 2, YB + s(12)), "GND", font=font(s(22), "Bold"), fill=fg, anchor="mt")
    on = {"fwd": ("S1", "S4"), "rev": ("S3", "S2"), "off": ()}[state]
    for x, nm_t, nm_b in ((XL, "S1", "S2"), (XR, "S3", "S4")):
        switch_v(d, s, x, YT, YM - s(10), nm_t in on, fg, green, lw, nm_t)
        switch_v(d, s, x, YM + s(10), YB, nm_b in on, fg, green, lw, nm_b)
        d.line([(x, YM - s(10)), (x, YM + s(10))], fill=fg, width=lw)
        d.ellipse([x - s(8), YM - s(8), x + s(8), YM + s(8)], fill=fg)
    MX = (XL + XR) / 2
    d.line([(XL, YM), (MX - s(38), YM)], fill=fg, width=lw); d.line([(MX + s(38), YM), (XR, YM)], fill=fg, width=lw)
    motor(d, s, MX, YM, fg, lw, accent)
    d.text((XL + s(10), YM - s(14)), "A", font=font(s(22), "Bold"), fill=accent, anchor="lb")
    d.text((XR - s(10), YM - s(14)), "B", font=font(s(22), "Bold"), fill=accent, anchor="rb")
    if state != "off":
        aw = max(3, s(6)); c = (255, 196, 61)
        if state == "fwd":
            arrow(d, (MX - s(80), YM + s(40)), (MX + s(80), YM + s(40)), c, aw)
            t = "S1 + S4 ON → A se B → Forward"
        else:
            arrow(d, (MX + s(80), YM + s(40)), (MX - s(80), YM + s(40)), c, aw)
            t = "S3 + S2 ON → B se A → Reverse"
        d.text((MX, YB + s(46)), t, font=font(s(20), "Bold"), fill=accent, anchor="mt")


def l293d(d, s, ox, fg, accent, meter, lw):
    green, red = (80, 220, 140), (255, 90, 90)
    X0, X1, Y0, P = ox + s(260), ox + s(400), s(150), s(50)
    d.rounded_rectangle([X0, Y0, X1, Y0 + 8 * P + s(10)], s(10), outline=fg, width=lw)
    d.arc([(X0 + X1) / 2 - s(16), Y0 - s(16), (X0 + X1) / 2 + s(16), Y0 + s(16)], 0, 180, fill=fg, width=max(2, lw - 2))
    d.text(((X0 + X1) / 2, Y0 + 4 * P + s(5)), "L293D", font=font(s(24), "Bold"), fill=accent, anchor="mm")
    lf = font(s(14), "Bold"); pf = font(s(13), "Medium")
    left = ["EN1", "IN1", "OUT1", "GND", "GND", "OUT2", "IN2", "VS"]
    right = ["VCC1", "IN4", "OUT4", "GND", "GND", "OUT3", "IN3", "EN2"]
    py = lambda k: Y0 + s(30) + k * P
    for k in range(8):
        y = py(k)
        d.line([(X0 - s(18), y), (X0, y)], fill=fg, width=max(2, lw - 2)); d.line([(X1, y), (X1 + s(18), y)], fill=fg, width=max(2, lw - 2))
        d.text((X0 + s(6), y), f"{k + 1} {left[k]}", font=pf, fill=fg, anchor="lm")
        d.text((X1 - s(6), y), f"{right[k]} {16 - k}", font=pf, fill=fg, anchor="rm")
    def tag(y, t, c, x_end=X0 - s(70)):
        d.line([(X0 - s(18), y), (x_end, y)], fill=c, width=lw)
        d.text((x_end - s(6), y), t, font=lf, fill=c, anchor="rm")
    tag(py(0), "D9 (PWM)", meter); tag(py(1), "D7", meter); tag(py(6), "D8", meter)
    tag(py(7), "+9 V motor", red, x_end=X0 - s(70))
    # GND 4,5 short stubs
    gx = X0 - s(40)
    d.line([(X0 - s(18), py(3)), (gx, py(3))], fill=fg, width=lw); d.line([(X0 - s(18), py(4)), (gx, py(4))], fill=fg, width=lw)
    d.line([(gx, py(3)), (gx, py(4))], fill=fg, width=lw)
    d.text((gx - s(6), (py(3) + py(4)) / 2), "GND", font=lf, fill=fg, anchor="rm")
    # motor on OUT1 (3) and OUT2 (6), routed far left
    MX = ox + s(60)
    for k in (2, 5):
        d.line([(X0 - s(18), py(k)), (MX, py(k))], fill=accent, width=lw)
    d.line([(MX, py(2)), (MX, (py(2) + py(5)) / 2 - s(34))], fill=accent, width=lw)
    d.line([(MX, (py(2) + py(5)) / 2 + s(34)), (MX, py(5))], fill=accent, width=lw)
    r = s(34); cy = (py(2) + py(5)) / 2
    d.ellipse([MX - r, cy - r, MX + r, cy + r], outline=accent, width=lw)
    d.text((MX, cy), "M", font=font(s(30), "Bold"), fill=accent, anchor="mm")
    # right side
    d.line([(X1 + s(18), py(0)), (X1 + s(70), py(0))], fill=red, width=lw)
    d.text((X1 + s(76), py(0)), "+5 V", font=lf, fill=red, anchor="lm")
    gx2 = X1 + s(40)
    for k in (3, 4): d.line([(X1 + s(18), py(k)), (gx2, py(k))], fill=fg, width=lw)
    d.line([(gx2, py(3)), (gx2, py(4))], fill=fg, width=lw)
    d.text((gx2 + s(6), (py(3) + py(4)) / 2), "GND", font=lf, fill=fg, anchor="lm")
    d.text(((X0 + X1) / 2, Y0 + 8 * P + s(30)), "Arduino GND = 9 V ka (−) = IC GND (common)", font=font(s(15), "Bold"), fill=green, anchor="mt")
    d.text(((X0 + X1) / 2 - s(60), Y0 + 8 * P + s(56)), "IN1=1, IN2=0 → Forward   •   IN1=0, IN2=1 → Reverse", font=font(s(15), "Bold"), fill=accent, anchor="mt")


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255), label=True, mode="both", state="fwd"):
    W0, H0 = (1100, 640) if mode == "both" else (540, 640)
    W = int(W0 * scale); H = int(H0 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(5))
    if mode in ("both", "bridge"): bridge(d, s, 0, fg, accent, lw, state)
    if mode in ("both", "ic"): l293d(d, s, s(560) if mode == "both" else 0, fg, accent, meter, lw)
    if mode == "both":
        d.line([(s(548), s(90)), (s(548), s(620))], fill=meter, width=max(2, lw - 3))
    if label:
        d.text((s(20), s(16)), "H-BRIDGE: 4 switch ka concept  +  L293D practical circuit", font=font(s(30), "Bold"), fill=accent)
    img.save(path)
    return img


def _style(ax, fg, bg):
    ax.set_facecolor(bg); ax.tick_params(colors=fg)
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
    for sp in ["left", "bottom"]: ax.spines[sp].set_color(fg)
    ax.grid(alpha=0.15, color=fg)


def sequence(dt=1e-3):
    """sample run: forward 0-2 s, brake 2-3 s, reverse 3-5 s, coast 5-7 s. Speed: first-order with mech. time constants."""
    TAU_RUN, TAU_BRAKE, TAU_COAST = 0.15, 0.08, 0.6
    t = np.arange(0, 7 + dt, dt); v = np.zeros_like(t); w = np.zeros_like(t)
    for k in range(1, len(t)):
        tt = t[k]
        if tt < 2: v[k], tgt, tau = VM, RPM, TAU_RUN
        elif tt < 3: v[k], tgt, tau = 0.0, 0.0, TAU_BRAKE
        elif tt < 5: v[k], tgt, tau = -VM, -RPM, TAU_RUN
        else: v[k], tgt, tau = np.nan, 0.0, TAU_COAST
        w[k] = w[k - 1] + (tgt - w[k - 1]) * dt / tau
    return t, v, w


def graph(path, dark=True, size=(12, 5.2)):
    fg, bg, c1, c2, c3 = (("#E6ECF5", "#0F1724", "#FFC43D", "#58A6FF", "#FF6B6B") if dark
                          else ("#1A2233", "white", "#D9480F", "#1F6FD1", "#C92A2A"))
    vert = size[1] > size[0]
    fig, (a1, a2) = plt.subplots(2 if vert else 1, 1 if vert else 2, figsize=size, dpi=150); fig.patch.set_facecolor(bg)
    fs = 9 if vert else 10.5
    t, v, w = sequence()
    a1.plot(t, v, color=c1, lw=2.4, label="Motor voltage (V)")
    a1.set_ylim(-8.5, 8.5); a1.set_xlim(0, 7)
    a1.set_xlabel("Time (s)", color=fg, fontsize=fs + 1); a1.set_ylabel("Motor voltage (V)", color=c1, fontsize=fs + 1)
    b1 = a1.twinx(); b1.plot(t, w, color=c2, lw=2.2, label="Speed (rpm)"); b1.set_ylim(-4500, 4500)
    b1.tick_params(colors=fg); b1.set_ylabel("Speed (rpm, sample)", color=c2, fontsize=fs + 1)
    for sp in b1.spines.values(): sp.set_visible(False)
    for x0, x1, lab in ((0, 2, "Forward"), (2, 3, "Brake"), (3, 5, "Reverse"), (5, 7, "Coast")):
        a1.text((x0 + x1) / 2, 7.7, lab, color=fg, ha="center", fontsize=fs - 0.5)
        if x0: a1.axvline(x0, color=fg, lw=0.8, ls=":")
    a1.set_title("Ek sequence: +6.6 V, 0, −6.6 V, open", color=fg, fontsize=fs + 1.5, pad=12); _style(a1, fg, bg)
    vs = np.linspace(3, 13, 200)
    a2.plot(vs, vs, color=fg, lw=1.2, ls="--", label="Ideal switch (0 drop)")
    a2.plot(vs, [vmotor(x) for x in vs], color=c3, lw=2.4, label="L293D (2.4 V drop)")
    for q in SUP:
        a2.plot(q["vs"], q["vm"], "o", color=c3, ms=7)
        a2.annotate(f"{q['vm']:.1f} V ({q['pct']}%)", (q["vs"], q["vm"]), textcoords="offset points", xytext=(6, -16), color=fg, fontsize=fs - 1)
    a2.set_xlim(3, 13); a2.set_ylim(0, 13.5)
    a2.set_xlabel("Supply VS (V)", color=fg, fontsize=fs + 1); a2.set_ylabel("Motor ko mila (V)", color=fg, fontsize=fs + 1)
    a2.set_title("Supply vs motor voltage", color=fg, fontsize=fs + 1.5, pad=12); _style(a2, fg, bg)
    a2.legend(loc="upper left", frameon=False, fontsize=fs - 1, labelcolor=fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print("VM", VM, "RPM", RPM, "OUT", OUT_H, OUT_L, "P_IC", P_IC, "P_MOT", P_MOT, "Istall", I_STALL, "eff", EFF)
    print(SUP)
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c.png", bg=(15, 23, 36, 255)); circuit(f"{o}/cr.png", bg=(15, 23, 36, 255), mode="bridge", state="rev")
    graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
