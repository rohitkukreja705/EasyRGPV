from PIL import Image, ImageDraw, ImageFont
import math, datetime as dt
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- news facts (each in >= 2 sources; links in upload-text)
#  Inc42 12 Dec 2026, Fonearena 12 Dec 2026, Business Today 13 Dec 2026, YourStory 11 Dec 2026,
#  Outlook Business (PTI) 2 Apr 2026, Deccan Herald 23 Oct 2026
D_RULES = dt.date(2025, 11, 28)        # DoT directions under Telecom Cyber Security rules
D_OLD_DEADLINE = dt.date(2026, 2, 26)  # original "continuously linked" date (90-day window)
D_EXTENDED = dt.date(2026, 12, 31)     # deadline moved to 31 Dec 2026 (PTI, Apr 2026)
D_DETAILS = dt.date(2026, 12, 12)      # Ministry of Communications: new accounts only with SIM binding from 1 Jan 2027
D_EFFECT = dt.date(2027, 1, 1)
D_TODAY = dt.date(2026, 12, 19)
DAYS_LEFT = (D_EFFECT - D_TODAY).days
FRAUD_CR = 22000                       # "over Rs 22,000 crore" lost to cyber fraud in 2025 (Inc42: 22,495 cr MHA; DH: >22,800 cr)

# ---- the technology (3GPP / standard numbers)
OTP_DIGITS = 6
OTP_SPACE = 10 ** OTP_DIGITS
OTP_TRIES = 3
P_GUESS = OTP_TRIES / OTP_SPACE                       # chance to guess a 6-digit OTP in 3 tries
KI_BITS = 128                                         # SIM secret key K/Ki (128 bit), never leaves the SIM
RAND_BITS = 128                                       # network challenge
KI_SPACE = 2 ** KI_BITS
LOG_KI = KI_BITS * math.log10(2)                      # 38.5 -> 3.4 x 10^38
ICCID_DIGITS = (19, 20)                               # SIM card serial printed on the card
IMSI_DIGITS = 15                                      # subscriber identity: MCC (3) + MNC (2-3) + MSIN
MCC_INDIA = (404, 405)


def _selfcheck():
    assert (D_OLD_DEADLINE - D_RULES).days == 90
    assert DAYS_LEFT == 13 and D_DETAILS < D_TODAY < D_EXTENDED < D_EFFECT
    assert OTP_SPACE == 1_000_000 and abs(P_GUESS - 3e-6) < 1e-15
    assert abs(LOG_KI - 38.53) < 0.01 and 3.4e38 < KI_SPACE < 3.41e38
_selfcheck()


# ---------------- drawings
def arr(d, s, a, b, color, lw, head=18):
    d.line([a, b], fill=color, width=lw)
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); L = s(head)
    d.polygon([b, (b[0] - L * math.cos(ang - 0.45), b[1] - L * math.sin(ang - 0.45)),
               (b[0] - L * math.cos(ang + 0.45), b[1] - L * math.sin(ang + 0.45))], fill=color)


def sim_card(d, s, x, y, w, h, color, fill, lw, text=None, tf=None, tc=None):
    c = int(w * 0.28)
    d.polygon([(x, y + c), (x + c, y), (x + w, y), (x + w, y + h), (x, y + h)], fill=fill, outline=color)
    d.line([(x, y + c), (x + c, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y + c)], fill=color, width=lw)
    cx0, cy0 = x + w * 0.22, y + h * 0.38
    d.rounded_rectangle([cx0, cy0, cx0 + w * 0.56, cy0 + h * 0.34], s(4), outline=color, width=max(2, lw - 2))
    d.line([(cx0 + w * 0.28, cy0), (cx0 + w * 0.28, cy0 + h * 0.34)], fill=color, width=max(1, lw - 3))
    if text: d.text((x + w / 2, y + h * 0.86), text, font=tf, fill=tc or color, anchor="mm")


def phone(d, s, x0, y0, x1, y1, fg, fill, lw, accent, sim=True, sim_label="98xxx", app="App"):
    d.rounded_rectangle([x0, y0, x1, y1], s(26), outline=fg, width=lw, fill=fill)
    d.rounded_rectangle([x0 + s(14), y0 + s(40), x1 - s(14), y1 - s(130)], s(10), outline=(90, 100, 120), width=max(2, s(2)))
    d.rounded_rectangle([(x0 + x1) // 2 - s(40), y0 + s(70), (x0 + x1) // 2 + s(40), y0 + s(150)], s(18), fill=(37, 170, 100))
    d.text(((x0 + x1) // 2, y0 + s(110)), app, font=font(s(20), "Bold"), fill=(255, 255, 255), anchor="mm")
    if sim:
        sim_card(d, s, (x0 + x1) // 2 - s(42), y1 - s(118), s(84), s(104), accent, fill, max(3, lw - 1), sim_label, font(s(14), "Bold"), accent)


def tower(d, s, x, ytop, ybot, color, lw):
    d.line([(x, ytop), (x - s(40), ybot)], fill=color, width=lw); d.line([(x, ytop), (x + s(40), ybot)], fill=color, width=lw)
    for k in range(1, 4):
        yy = ytop + (ybot - ytop) * k / 4; dx = s(40) * k / 4
        d.line([(x - dx, yy), (x + dx, yy)], fill=color, width=max(2, lw - 2))
    for r in (s(22), s(40)):
        d.arc([x - r, ytop - r, x + r, ytop + r], 200, 340, fill=color, width=max(2, lw - 2))


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter_c=(88, 166, 255), label=True,
            red=(255, 107, 107), green=(80, 220, 140), fill=(24, 34, 52, 255), mode="bind"):
    """mode='otp': purana OTP registration;  mode='bind': SIM binding check. Canvas 1100x600."""
    W = int(1100 * scale); H = int(600 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(4))
    tf = font(s(19), "Bold"); sf = font(s(16), "Medium")
    # phone (left), tower (middle), server (right)
    PX0, PY0, PX1, PY1 = s(40), s(110), s(250), s(560)
    phone(d, s, PX0, PY0, PX1, PY1, fg, fill, lw, accent)
    d.text(((PX0 + PX1) // 2, PY0 - s(10)), "Aapka phone", font=tf, fill=fg, anchor="mb")
    TX = s(560); tower(d, s, TX, s(250), s(370), meter_c, lw)
    d.text((TX, s(385)), "Operator network", font=tf, fill=meter_c, anchor="mt")
    d.text((TX, s(410)), "(SMS delivery)" if mode == "otp" else "(SMS ka sender number)", font=sf, fill=meter_c, anchor="mt")
    SX0, SY0, SX1, SY1 = s(860), s(200), s(1070), s(420)
    d.rounded_rectangle([SX0, SY0, SX1, SY1], s(14), outline=fg, width=lw, fill=fill)
    for k in range(3):
        y = SY0 + s(30) + k * s(52)
        d.rounded_rectangle([SX0 + s(20), y, SX1 - s(20), y + s(36)], s(6), outline=(90, 100, 120), width=max(2, s(2)))
        d.ellipse([SX1 - s(48), y + s(12), SX1 - s(36), y + s(24)], fill=green)
    d.text(((SX0 + SX1) // 2, SY1 + s(14)), "Messaging app server", font=tf, fill=fg, anchor="mt")
    if mode == "otp":
        arr(d, s, (PX1 + s(10), s(150)), (SX0 - s(10), s(215)), fg, lw)
        d.text((s(555), s(150)), "1. \"Mera number 98xxx\" (internet)", font=tf, fill=fg, anchor="mm")
        arr(d, s, (SX0 - s(10), s(300)), (TX + s(50), s(300)), accent, lw); arr(d, s, (TX - s(50), s(300)), (PX1 + s(10), s(300)), accent, lw)
        d.text((s(715), s(282)), "2. OTP SMS", font=tf, fill=accent, anchor="mb")
        d.text((s(400), s(282)), "\"OTP: 4821\"", font=tf, fill=accent, anchor="mb")
        arr(d, s, (PX1 + s(10), s(490)), (SX0 - s(10), s(410)), green, lw)
        d.text((s(600), s(492)), "3. OTP sahi → account ON", font=tf, fill=green, anchor="mm")
        d.multiline_text((s(290), s(522)), "Check sirf EK baar. Baad me SIM nikal do,\nya OTP kisi aur ko mil jaaye → app phir bhi chalta rahe", font=sf, fill=red, spacing=s(4))
        if label: d.text((s(20), s(18)), "Aaj tak: OTP se registration (ek baar ka check)", font=font(s(30), "Bold"), fill=accent)
    else:
        arr(d, s, (PX1 + s(10), s(300)), (TX - s(50), s(300)), accent, lw); arr(d, s, (TX + s(50), s(300)), (SX0 - s(10), s(300)), accent, lw)
        d.text((s(400), s(282)), "1. SIM se SMS bhejo", font=tf, fill=accent, anchor="mb")
        d.text((s(715), s(282)), "sender = 98xxx", font=tf, fill=accent, anchor="mb")
        d.text((s(940), s(180)), "2. Registered = sender? ✓", font=tf, fill=green, anchor="mb")
        # loop arrow on phone: repeated background check
        cx, cy, r = PX1 + s(70), s(470), s(42)
        d.arc([cx - r, cy - r, cx + r, cy + r], 30, 320, fill=green, width=lw)
        ang = math.radians(320); bx, by = cx + r * math.cos(ang), cy + r * math.sin(ang)
        d.polygon([(bx + s(4), by - s(14)), (bx + s(16), by + s(6)), (bx - s(8), by + s(4))], fill=green)
        d.multiline_text((cx + r + s(16), cy - s(30)), "3. App baar baar dekhe:\nwahi SIM isi phone me hai?", font=tf, fill=green, spacing=s(4))
        d.multiline_text((s(290), s(522)), "SIM nikla / badla → notice, phir restriction, phir logout\n(common tareeka, jaise UPI apps; har app ka exact tareeka alag)", font=sf, fill=red, spacing=s(4))
        if label: d.text((s(20), s(18)), "1 Jan 2027 se: SIM binding (SIM phone me hona zaroori)", font=font(s(30), "Bold"), fill=accent)
    img.save(path)
    return img


def auth(path, fg=(230, 236, 245), accent=(255, 196, 61), scale=1.0, blue=(88, 166, 255), green=(80, 220, 140),
         red=(255, 107, 107), fill=(24, 34, 52, 255)):
    """SIM challenge-response (AKA idea). Canvas 760x440."""
    W = int(760 * scale); H = int(440 * scale)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale); lw = max(3, s(4))
    tf = font(s(20), "Bold"); sf = font(s(16), "Medium")
    d.text((s(20), s(10)), "SIM ki asli pehchaan: secret key Ki", font=font(s(26), "Bold"), fill=accent)
    d.rounded_rectangle([s(20), s(80), s(260), s(330)], s(14), outline=blue, width=lw, fill=fill)
    d.text((s(140), s(115)), "Operator (AuC)", font=tf, fill=blue, anchor="mm")
    d.text((s(140), s(165)), f"Ki ki copy ({KI_BITS} bit)", font=sf, fill=fg, anchor="mm")
    d.text((s(140), s(215)), "XRES = f(Ki, RAND)", font=sf, fill=fg, anchor="mm")
    d.text((s(140), s(280)), "RES = XRES ?  ✓", font=tf, fill=green, anchor="mm")
    sim_card(d, s, s(540), s(90), s(170), s(210), accent, fill, lw, None)
    d.text((s(625), s(120)), "SIM chip", font=tf, fill=accent, anchor="mm")
    d.text((s(625), s(262)), "Ki andar band", font=sf, fill=fg, anchor="mm")
    d.text((s(625), s(284)), "RES = f(Ki, RAND)", font=sf, fill=fg, anchor="mm")
    arr(d, s, (s(270), s(150)), (s(530), s(150)), blue, lw)
    d.text((s(400), s(140)), f"1. RAND ({RAND_BITS}-bit random)", font=sf, fill=blue, anchor="mb")
    arr(d, s, (s(530), s(250)), (s(270), s(250)), green, lw)
    d.text((s(400), s(240)), "2. RES (jawab)", font=sf, fill=green, anchor="mb")
    d.multiline_text((s(20), s(350)), "Ki kabhi bahar nahi aati → SIM ki copy banana bahut mushkil.\nIsliye 'SIM phone me hai' = number ka asli malik wahi phone.", font=sf, fill=fg, spacing=s(6))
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
    ev = [(D_RULES, "28 Nov 2025\nDoT directions", c2, 1.0),
          (D_OLD_DEADLINE, "26 Feb 2026\npehli deadline\n(90 din)", sh, -1.0),
          (D_DETAILS, "12 Dec 2026\nnaye niyam ki\ndetails", c1, 1.0),
          (D_EFFECT, "1 Jan 2027\nnaye account sirf\nSIM binding se", c3, -1.0)]
    a1.axhline(0, color=fg, lw=2)
    for dd, t, c, up in ev:
        a1.plot([dd, dd], [0, 0.55 * up], color=c, lw=2); a1.plot(dd, 0, "o", color=c, ms=10)
        a1.text(dd, 0.62 * up, t, color=c, fontsize=fs - 1, ha="center", va="bottom" if up > 0 else "top")
    a1.axvspan(D_TODAY, D_EFFECT, color=c1, alpha=0.18)
    a1.annotate(f"aaj se {DAYS_LEFT} din", xy=(D_TODAY, -0.12), xytext=(dt.date(2026, 8, 1), -0.75), color=c1, fontsize=fs,
                arrowprops=dict(arrowstyle="->", color=c1, lw=1))
    a1.set_ylim(-1.7, 1.7); a1.set_yticks([])
    a1.set_xlim(dt.date(2025, 9, 15), dt.date(2027, 3, 15))
    a1.xaxis.set_major_formatter(mdates.DateFormatter("%b %y")); a1.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 4, 7, 10]))
    a1.tick_params(axis="x", labelsize=fs - 1)
    a1.set_title("SIM binding: timeline", color=fg, fontsize=fs + 1.5, pad=12); _style(a1, fg, bg)
    a1.spines["left"].set_visible(False)
    names = [f"{OTP_DIGITS}-digit OTP", f"SIM key Ki\n({KI_BITS} bit)"]
    vals = [math.log10(OTP_SPACE), LOG_KI]
    b = a2.bar(names, vals, color=[sh, c3], width=0.55)
    a2.text(0, vals[0] + 1, "10⁶ = 10 lakh", ha="center", color=fg, fontsize=fs + 1)
    a2.text(1, vals[1] + 1, "2¹²⁸ ≈ 3.4 × 10³⁸", ha="center", color=fg, fontsize=fs + 1)
    a2.set_ylim(0, 46); a2.set_ylabel("Kitne options? (zeros ki ginti, log₁₀)", color=fg, fontsize=fs + 1)
    a2.set_title("OTP chhota secret, SIM key bahut bada", color=fg, fontsize=fs + 1.5, pad=12); _style(a2, fg, bg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print(DAYS_LEFT, P_GUESS, LOG_KI, KI_SPACE)
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c_bind.png", bg=(15, 23, 36, 255)); circuit(f"{o}/c_otp.png", bg=(15, 23, 36, 255), mode="otp")
    auth(f"{o}/auth.png"); graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
