from PIL import Image, ImageDraw, ImageFont
import math, datetime as dt
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- news facts (each in >= 2 sources; links in upload-text / PDF)
#  Lok Sabha written reply by MoS Finance Pankaj Chaudhary, Mon 21 Dec 2026
#  (Inc42 21 Dec 2026; IANS via Free Press Journal 21 Dec 2026; The420.in; Aaj Tak 22 Dec 2026)
D_NEWS = dt.date(2026, 12, 21)
FY = {  # financial year: (cases in lakh, amount in ₹ crore)
    "FY25": (12.64, 980.92),            # FPJ/IANS, The420 (Inc42: 12.6 lakh, ₹980.9 Cr)
    "FY26": (17.25, 1300.43),           # FPJ/IANS, The420, Aaj Tak, Inc42
    "FY27\n(Apr–Nov)": (19.45, 1701.29),  # FPJ/IANS, The420, Aaj Tak, Inc42
}
DAYS = {"FY25": 365, "FY26": 365, "FY27\n(Apr–Nov)": (dt.date(2026, 11, 30) - dt.date(2026, 4, 1)).days + 1}   # 244
C27, A27 = FY["FY27\n(Apr–Nov)"]; C26, A26 = FY["FY26"]
AVG_CASE = A27 * 1e7 / (C27 * 1e5)               # ₹ per case
PER_DAY = {k: v[0] * 1e5 / DAYS[k] for k, v in FY.items()}
PER_DAY27 = PER_DAY["FY27\n(Apr–Nov)"]
MORE_CASES = (C27 / C26 - 1) * 100               # % more cases in 8 months than in all of FY26
MORE_AMT = (A27 / A26 - 1) * 100
# Safeguards named in the reply (Inc42, FPJ/IANS): device binding, 2-factor auth with PIN, daily limits,
#   NPCI AI/ML fraud monitoring that flags/declines suspicious transactions; awareness (SMS, radio, RBI e-BAAT)
# NPCI UPI Safety Shield: "Enter UPI PIN ONLY to deduct money from your account. UPI PIN is NOT required for receiving money"
# PhonePe blog: device binding by SMS to bind the device to the mobile number; redo on a new device; PIN = something you know

# Illustrative risk score (a TOY example to explain the idea; real models are learned from data and are not public)
RISK = [("New phone (just re-registered)", 30), ("First payment to this payee", 20), ("Amount 10× your usual", 25),
        ("2 AM", 10), ("Payee reported by other users", 40)]
RISK_LIMIT = 60
RISK_TOTAL = sum(p for _, p in RISK)
RISK_NORMAL = 0      # your usual ₹60 chai payment to a known shop


def _selfcheck():
    assert DAYS["FY27\n(Apr–Nov)"] == 244
    assert 8740 < AVG_CASE < 8755
    assert 7960 < PER_DAY27 < 7980 and 4720 < PER_DAY["FY26"] < 4730
    assert 12.7 < MORE_CASES < 12.8 and 30.8 < MORE_AMT < 30.9
    assert RISK_TOTAL == 125 > RISK_LIMIT
    assert dt.date(2026, 12, 25) - D_NEWS <= dt.timedelta(days=14)
_selfcheck()


# ---------------- drawings
def arr(d, s, a, b, color, lw, head=16):
    d.line([a, b], fill=color, width=lw)
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); L = s(head)
    d.polygon([b, (b[0] - L * math.cos(ang - 0.45), b[1] - L * math.sin(ang - 0.45)),
               (b[0] - L * math.cos(ang + 0.45), b[1] - L * math.sin(ang + 0.45))], fill=color)


def box(d, s, x0, y0, x1, y1, title, sub, color, fill, lw, tf, sf, fg):
    d.rounded_rectangle([x0, y0, x1, y1], s(14), outline=color, width=lw, fill=fill)
    d.text(((x0 + x1) // 2, y0 + s(28)), title, font=tf, fill=color, anchor="mm")
    if sub: d.multiline_text(((x0 + x1) // 2, y0 + s(52)), sub, font=sf, fill=fg, anchor="ma", align="center", spacing=s(4))


def padlock(d, s, cx, cy, color, lw, open_=False):
    w, h = s(34), s(28)
    d.rounded_rectangle([cx - w // 2, cy - h // 2 + s(10), cx + w // 2, cy + h // 2 + s(10)], s(5), fill=color)
    sh = s(12)
    box_ = [cx - s(11), cy - s(18) - (sh if open_ else 0), cx + s(11), cy + s(8) - (sh if open_ else 0)]
    d.arc(box_, 180, 360, fill=color, width=max(3, lw))
    d.line([(cx - s(11), cy - s(5) - (sh if open_ else 0)), (cx - s(11), cy + s(2))], fill=color, width=max(3, lw))
    if not open_: d.line([(cx + s(11), cy - s(5)), (cx + s(11), cy + s(2))], fill=color, width=max(3, lw))


LOCKS = [("Lock 1: Phone + SIM", "device binding:\nSMS from YOUR SIM\nties app to this phone", "have"),
         ("Lock 2: UPI PIN", "encrypted on phone,\nchecked only by\nYOUR bank", "know"),
         ("Lock 3: Risk check", "NPCI + bank AI/ML\nflags odd payments,\nholds or declines", "AI")]
XL = [235, 495, 755]          # lock box centres
SPOT = {"lock1": (235, 255, 120), "lock2": (495, 255, 120), "lock3": (755, 255, 120), "money": (985, 255, 95), "you": (65, 255, 60)}


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter_c=(88, 166, 255), label=True,
            red=(255, 107, 107), green=(80, 220, 140), fill=(24, 34, 52, 255), mode="locks", hl=None):
    """mode='locks': the 3 locks every UPI payment passes.  mode='trick': the scammer makes YOU open the locks. Canvas 1100x540."""
    W = int(1100 * scale); H = int(540 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale); lw = max(3, s(4))
    tf = font(s(20), "Bold"); sf = font(s(15), "Medium"); bf = font(s(17), "Bold")
    if label:
        t = "Every UPI payment passes 3 locks" if mode == "locks" else "Scammers don't break the locks. They make YOU open them."
        d.text((s(20), s(20)), t, font=font(s(30), "Bold"), fill=accent if mode == "locks" else red)
    # you
    d.ellipse([s(40), s(205), s(90), s(255)], outline=fg, width=lw); d.arc([s(25), s(255), s(105), s(335)], 180, 360, fill=fg, width=lw)
    d.text((s(65), s(350)), "YOU", font=bf, fill=fg, anchor="mm")
    cols = [accent, meter_c, green]
    for k, ((t, sub, tag), x) in enumerate(zip(LOCKS, XL)):
        c = cols[k]
        box(d, s, s(x - 110), s(150), s(x + 110), s(365), t, sub, c, fill, lw, tf, sf, fg)
        padlock(d, s, s(x), s(300), c, lw, open_=(mode == "trick" and k < 2))
        d.text((s(x), s(395)), {"have": "something you HAVE", "know": "something you KNOW", "AI": "checks the pattern"}[tag], font=sf, fill=c, anchor="mm")
    for x0, x1 in ((105, XL[0] - 112), (XL[0] + 112, XL[1] - 112), (XL[1] + 112, XL[2] - 112), (XL[2] + 112, 900)):
        arr(d, s, (s(x0), s(255)), (s(x1), s(255)), fg, lw)
    box(d, s, s(900), s(175), s(1075), s(340), "Money moves", "your bank DEBITS\n→ payee's bank\nCREDITS", green, fill, lw, tf, sf, fg)
    if mode == "trick":
        # scammer instructs the user, who opens lock 1 (fake app permissions) and lock 2 (types PIN)
        d.rounded_rectangle([s(140), s(440), s(620), s(520)], s(14), outline=red, width=lw, fill=fill)
        d.text((s(380), s(462)), "SCAMMER on call / chat", font=tf, fill=red, anchor="mm")
        d.text((s(380), s(494)), "\"type your PIN to RECEIVE\"  •  \"install this app\"", font=sf, fill=fg, anchor="mm")
        arr(d, s, (s(150), s(440)), (s(80), s(370)), red, lw)
        d.text((s(700), s(470)), "Lock 3 sees YOU, on YOUR phone,", font=bf, fill=fg, anchor="lm")
        d.text((s(700), s(500)), "typing YOUR PIN → looks normal", font=bf, fill=red, anchor="lm")
    else:
        d.text((s(20), s(470)), "Two factors: the registered phone (have) + the PIN (know). The AI check watches the pattern too.", font=font(s(17), "Bold"), fill=accent)
        d.text((s(20), s(500)), "NPCI: you enter the UPI PIN ONLY to send money. It is never needed to receive money.", font=font(s(16), "Medium"), fill=fg)
    if hl:
        x, y, r = SPOT[hl]
        for k, c in ((lw + 4, (0, 0, 0)), (lw + 1, (255, 80, 80))):
            d.ellipse([s(x - r), s(y - r), s(x + r), s(y + r)], outline=c, width=k)
    img.save(path)
    return img


def _style(ax, fg, bg):
    ax.set_facecolor(bg); ax.tick_params(colors=fg)
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
    for sp in ["left", "bottom"]: ax.spines[sp].set_color(fg)
    ax.grid(alpha=0.15, color=fg, axis="y")


def graph(path, dark=True, size=(12, 5.2)):
    fg, bg, c1, c2, c3, c4 = (("#E6ECF5", "#0F1724", "#FFC43D", "#58A6FF", "#FF6B6B", "#50DC8C") if dark
                              else ("#1A2233", "white", "#D9480F", "#1F6FD1", "#C92A2A", "#2B8A3E"))
    vert = size[1] > size[0]
    fig, (a1, a2) = plt.subplots(2 if vert else 1, 1 if vert else 2, figsize=size, dpi=150); fig.patch.set_facecolor(bg)
    fs = 9 if vert else 10.5
    keys = list(FY); amt = [FY[k][1] for k in keys]; cols = [c2, c2, c3]
    a1.bar(keys, amt, color=cols, width=0.55)
    for i, (k, v) in enumerate(zip(keys, amt)):
        a1.text(i, v + 30, f"₹{v:,.0f} cr\n{FY[k][0]} lakh cases", color=fg, ha="center", fontsize=fs)
    a1.set_ylim(0, 2200); a1.set_ylabel("Amount involved (₹ crore)", color=fg, fontsize=fs + 1)
    a1.set_title("UPI fraud: 8 months of FY27 > all of FY26", color=fg, fontsize=fs + 1.5, pad=10); _style(a1, fg, bg)
    a1.tick_params(axis="x", labelsize=fs + 1)
    pd = [PER_DAY[k] for k in keys]
    a2.bar(keys, pd, color=cols, width=0.55)
    for i, v in enumerate(pd): a2.text(i, v + 120, f"≈ {v:,.0f}/day", color=fg, ha="center", fontsize=fs + 1)
    a2.set_ylim(0, 10000); a2.set_ylabel("Fraud cases per day (calculated)", color=fg, fontsize=fs + 1)
    a2.set_title("Cases per day = cases ÷ days in the period", color=fg, fontsize=fs + 1.5, pad=10); _style(a2, fg, bg)
    a2.tick_params(axis="x", labelsize=fs + 1)
    fig.text(0.5, 0.005, "Source: Finance Ministry reply in Lok Sabha, 21 Dec 2026 (via Inc42, IANS, The420, Aaj Tak)", color=fg, ha="center", fontsize=fs - 2, alpha=0.7)
    fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print(f"avg ₹{AVG_CASE:.0f}/case  per day FY27 {PER_DAY27:.0f}  FY26 {PER_DAY['FY26']:.0f}  FY25 {PER_DAY['FY25']:.0f}  more cases {MORE_CASES:.1f} %  more amt {MORE_AMT:.1f} %")
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c_locks.png", bg=(15, 23, 36, 255)); circuit(f"{o}/c_trick.png", bg=(15, 23, 36, 255), mode="trick")
    graph(f"{o}/g.png")
