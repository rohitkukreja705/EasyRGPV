from PIL import Image, ImageDraw, ImageFont
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- facts from the news (I4C / MHA, raids 1–3 Dec 2026, announced 10 Dec 2026). Sources in upload-text.
ARRESTS = {"Jharkhand": 17, "Rajasthan": 11, "Bihar": 10, "UP": 5, "Delhi": 3, "Karnataka": 1, "W. Bengal": 1, "Gujarat": 1}
N_ARREST = sum(ARRESTS.values())
N_STATES = len(ARRESTS)
N_LOC = 38
PHONES, LAPTOPS = 98, 10
APK_COMPLAINTS = 26268                 # NCRP complaints about malicious APKs in 2026
APK_LOSS = 133e7                       # ≈ ₹133 crore reported loss
AVG_LOSS = APK_LOSS / APK_COMPLAINTS   # ₹ per complaint (simple average)
SIDELOAD_PCT = 95                      # Google: >95 % of installs of major fraud-malware families came via internet sideloading
RISKY = ["RECEIVE_SMS", "READ_SMS", "Notification access", "Accessibility"]   # Google India pilot blocks sideloads asking these
# OTP maths (why fraudsters steal OTPs instead of guessing)
OTP_DIGITS = 6
OTP_SPACE = 10 ** OTP_DIGITS
TRIES = 3                              # assume the bank allows 3 tries
GUESS_P = TRIES / OTP_SPACE

NUMBERS = [
    ("Raids (1–3 Dec 2026)", f"{N_LOC} locations, {N_STATES} states/UTs"),
    ("Arrested", f"{N_ARREST} (Jharkhand {ARRESTS['Jharkhand']}, Rajasthan {ARRESTS['Rajasthan']}, Bihar {ARRESTS['Bihar']})"),
    ("Seized", f"{PHONES} phones, {LAPTOPS} laptops/computers, SIMs"),
    ("APK complaints on NCRP (2026)", f"{APK_COMPLAINTS:,}"),
    ("Reported loss (APK cases)", "≈ ₹133 crore"),
    ("Network ke layers", "developer → supplier → distributor → money mule"),
]


def _selfcheck():
    assert N_ARREST == 49 and N_STATES == 8
    assert 50000 < AVG_LOSS < 51000
    assert abs(GUESS_P * 100 - 0.0003) < 1e-12
_selfcheck()


# ---------------- drawings
def box(d, s, x0, y0, x1, y1, num, title, sub, color, fill, fg):
    d.rounded_rectangle([x0, y0, x1, y1], s(18), outline=color, width=max(3, s(4)), fill=fill)
    r = s(22)
    d.ellipse([x0 - r + s(6), y0 - r + s(6), x0 + r + s(6), y0 + r + s(6)], fill=color)
    d.text((x0 + s(6), y0 + s(6)), num, font=font(s(22), "Bold"), fill=(15, 23, 36), anchor="mm")
    cx = (x0 + x1) // 2
    d.text((cx, y0 + s(42)), title, font=font(s(24), "Bold"), fill=color, anchor="mm")
    for k, ln in enumerate(sub.split("\n")):
        d.text((cx, y0 + s(82) + k * s(28)), ln, font=font(s(19), "Medium"), fill=fg, anchor="mm")


def arr(d, s, a, b, color, lw):
    d.line([a, b], fill=color, width=lw)
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); L = s(18)
    d.polygon([b, (b[0] - L * math.cos(ang - 0.45), b[1] - L * math.sin(ang - 0.45)),
               (b[0] - L * math.cos(ang + 0.45), b[1] - L * math.sin(ang + 0.45))], fill=color)


def shield(d, s, x, y, txt, color):
    w = d.textlength(txt, font=font(s(17), "Bold")) + s(22)
    d.rounded_rectangle([x - w / 2, y - s(16), x + w / 2, y + s(16)], s(10), fill=color)
    d.text((x, y), txt, font=font(s(17), "Bold"), fill=(15, 23, 36), anchor="mm")


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter_c=(88, 166, 255), label=True,
            red=(255, 107, 107), green=(80, 220, 140), fill=(24, 34, 52, 255)):
    """Fake-APK OTP fraud flow (6 steps) + where each defence breaks the chain. Canvas 1100x600."""
    W = int(1100 * scale); H = int(600 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(4))
    bw, bh = s(300), s(150)
    xs = [s(30), s(400), s(770)]
    y1, y2 = s(110), s(370)
    steps = [("1", "Link / message", "WhatsApp, SMS, Telegram\n'Yojana.apk', 'Bill update'", accent),
             ("2", "Sideload install", "Play Store ke bahar se\n(unknown sources ON)", accent),
             ("3", "Permissions", "SMS, Notifications,\nAccessibility = Allow", red),
             ("4", "Bank OTP aaya", "Fraudster login karta hai,\nbank OTP bhejta hai", accent),
             ("5", "OTP chori", "App SMS padh ke chupke se\ninternet se server ko bhejti", red),
             ("6", "Paisa gaya", "Transfer → money mule\naccounts → cash out", red)]
    pos = [(xs[0], y1), (xs[1], y1), (xs[2], y1), (xs[2], y2), (xs[1], y2), (xs[0], y2)]
    for (n, t, sub, c), (x, y) in zip(steps, pos):
        box(d, s, x, y, x + bw, y + bh, n, t, sub, c, fill, fg)
    my1, my2 = y1 + bh // 2, y2 + bh // 2
    arr(d, s, (xs[0] + bw + s(6), my1), (xs[1] - s(8), my1), fg, lw)
    arr(d, s, (xs[1] + bw + s(6), my1), (xs[2] - s(8), my1), fg, lw)
    arr(d, s, (xs[2] + bw // 2, y1 + bh + s(6)), (xs[2] + bw // 2, y2 - s(8)), fg, lw)
    arr(d, s, (xs[2] - s(6), my2), (xs[1] + bw + s(8), my2), fg, lw)
    arr(d, s, (xs[1] - s(6), my2), (xs[0] + bw + s(8), my2), fg, lw)
    # defences (green tags) where the chain breaks
    shield(d, s, (xs[0] + bw + xs[1]) // 2, y1 - s(38), "Link ignore", green)
    shield(d, s, (xs[1] + bw + xs[2]) // 2, y1 - s(38), "Play Protect", green)
    shield(d, s, xs[2] + bw // 2 + s(105), (y1 + bh + y2) // 2, "Deny!", green)
    shield(d, s, (xs[1] + bw + xs[2]) // 2, y2 + bh + s(36), "OTP kabhi share nahi", green)
    shield(d, s, (xs[0] + bw + xs[1]) // 2, y2 + bh + s(36), "1930 turant", green)
    if label:
        d.text((s(20), s(20)), "Fake APK → OTP chori: 6 steps", font=font(s(32), "Bold"), fill=accent)
    img.save(path)
    return img


def _style(ax, fg, bg):
    ax.set_facecolor(bg); ax.tick_params(colors=fg, which="both")
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
    for sp in ["left", "bottom"]: ax.spines[sp].set_color(fg)
    ax.grid(alpha=0.15, color=fg, axis="x")


def graph(path, dark=True, size=(12, 5.2)):
    fg, bg, c1, c2, c3, sh = (("#E6ECF5", "#0F1724", "#FFC43D", "#58A6FF", "#50DC8C", "#FF6B6B") if dark
                              else ("#1A2233", "white", "#D9480F", "#1F6FD1", "#1E8E4E", "#C92A2A"))
    vert = size[1] > size[0]
    fig, (a1, a2) = plt.subplots(2 if vert else 1, 1 if vert else 2, figsize=size, dpi=150,
                                 gridspec_kw={("height_ratios" if vert else "width_ratios"): [1.35, 1]})
    fig.patch.set_facecolor(bg)
    fs = 9 if vert else 10.5
    names = list(ARRESTS)[::-1]; vals = [ARRESTS[k] for k in names]
    a1.barh(names, vals, color=[sh if v >= 10 else c2 for v in vals])
    for k, v in enumerate(vals):
        a1.text(v + 0.3, k, str(v), va="center", color=fg, fontsize=fs)
    a1.set_xlim(0, 20); a1.set_xticks(range(0, 21, 5)); a1.set_xlabel("Arrests", color=fg, fontsize=fs + 1)
    a1.set_title(f"{N_ARREST} arrests, {N_STATES} states (raids 1–3 Dec 2026)", color=fg, fontsize=fs + 1.5, pad=12); _style(a1, fg, bg)
    a2.set_facecolor(bg)
    a2.pie([SIDELOAD_PCT, 100 - SIDELOAD_PCT], colors=[sh, "#3A475E" if dark else "#CCD3DD"], startangle=90, counterclock=False,
           wedgeprops=dict(width=0.32, edgecolor=bg))
    a2.text(0, 0.08, f">{SIDELOAD_PCT}%", ha="center", va="center", color=fg, fontsize=fs + 12, fontweight="bold")
    a2.text(0, -0.25, "sideload se", ha="center", va="center", color=fg, fontsize=fs + 1)
    a2.set_title("Fraud-malware installs ka source (Google)", color=fg, fontsize=fs + 1.5, pad=12)
    a2.text(0, -1.32, "Browser / messaging app / file manager se APK", ha="center", color=fg, fontsize=fs - 0.5)
    a2.set_aspect("equal")
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print(N_ARREST, N_STATES, AVG_LOSS, GUESS_P)
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c.png", bg=(15, 23, 36, 255)); graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
