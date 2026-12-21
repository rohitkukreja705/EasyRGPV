from PIL import Image, ImageDraw, ImageFont
import math, datetime as dt
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- news facts (each in >= 2 sources; links in upload-text)
#  Business Today 14 Dec 2026, Inc42 14 Dec 2026 (updated 19:44), Trak.in 15 Dec 2026, YourStory 14 Dec 2026, The Week 14 Dec 2026
D_OUTAGE = dt.date(2026, 12, 14)        # Monday; complaints began late Sunday night 13 Dec (The Week, Business Today)
RESTORED = "7:44 PM IST"                # "all affected services ... restored" (Inc42 update 19:44, Trak.in 19:44)
DD_MORNING = 600                        # > 600 Downdetector reports by ~8:30 AM (Inc42; YourStory: peak 627 at 8:27 AM)
DD_APP_PCT, DD_TRANSFER_PCT = 44, 27    # complaint split: app 44 % (Inc42) / ~45 % (YourStory), fund transfer 27 % (both)
SERVICES = ["UPI", "Net banking", "Kotak bank app", "Kotak811 app"]    # BT, Inc42, The Week, Trak.in
#  cause: precautionary suspension after "suspicious activity in parts of its cloud infrastructure" (BT, Inc42, Trak.in)
#  "no customer data compromise or financial loss has been identified" so far (BT, Inc42, Trak.in)
# UPI scale, November 2026 (NPCI data via Inc42 / Free Press Journal / Business Today / DD India, 1 Dec 2026)
UPI_NOV_TXN_BN = 24.72
UPI_NOV_LAKH_CR = 31.13
UPI_PEAK_DAY_M = 824                    # record 824 million in a day (BT, FPJ)
PER_SEC = UPI_PEAK_DAY_M * 1e6 / 86400  # ~9,537 per second ("about 9,500", BT)
AVG_TXN = UPI_NOV_LAKH_CR * 1e12 / (UPI_NOV_TXN_BN * 1e9)   # average payment size, rupees
# RBI TAT circular (20 Sep 2019) / NPCI OC-93: UPI debited but beneficiary not credited ->
#   auto-reversal latest T+1, else Rs 100 per day of delay beyond T+1 (RBI FAQ, NPCI circular, Zee News)
COMP_PER_DAY = 100
def compensation(reversal_day_offset, tat=1): return max(0, reversal_day_offset - tat) * COMP_PER_DAY
EX_T = dt.date(2026, 12, 14); EX_R = dt.date(2026, 12, 18)
EX_COMP = compensation((EX_R - EX_T).days)            # Rs 300
# backup bank (example, assumes the two banks fail independently)
HRS_YEAR = 365 * 24
EX_DOWN_H = 24                                        # example: one bad day a year
AVAIL_1 = 1 - EX_DOWN_H / HRS_YEAR
BOTH_DOWN_MIN = (EX_DOWN_H / HRS_YEAR) ** 2 * HRS_YEAR * 60
AVAIL_2 = 1 - (EX_DOWN_H / HRS_YEAR) ** 2
assert dt.date(2026, 12, 22) - D_OUTAGE <= dt.timedelta(days=14)


def _selfcheck():
    assert 9530 < PER_SEC < 9540
    assert 1250 < AVG_TXN < 1265
    assert EX_COMP == 300 and compensation(1) == 0 and compensation(3) == 200   # NPCI example: T+3 -> Rs 200
    assert abs(AVAIL_1 - 0.99726) < 1e-5 and 3.9 < BOTH_DOWN_MIN < 4.0 and AVAIL_2 > 0.99999
_selfcheck()


# ---------------- drawings
def arr(d, s, a, b, color, lw, head=16, both=False):
    d.line([a, b], fill=color, width=lw)
    for p, q in ((a, b), (b, a)) if both else ((a, b),):
        ang = math.atan2(q[1] - p[1], q[0] - p[0]); L = s(head)
        d.polygon([q, (q[0] - L * math.cos(ang - 0.45), q[1] - L * math.sin(ang - 0.45)),
                   (q[0] - L * math.cos(ang + 0.45), q[1] - L * math.sin(ang + 0.45))], fill=color)


def box(d, s, x0, y0, x1, y1, title, sub, color, fill, lw, tf, sf, fg):
    d.rounded_rectangle([x0, y0, x1, y1], s(14), outline=color, width=lw, fill=fill)
    d.text(((x0 + x1) // 2, y0 + s(26)), title, font=tf, fill=color, anchor="mm")
    if sub: d.multiline_text(((x0 + x1) // 2, y0 + s(48)), sub, font=sf, fill=fg, anchor="ma", align="center", spacing=s(3))


def num(d, s, x, y, n, color):
    r = s(15); d.ellipse([x - r, y - r, x + r, y + r], fill=color)
    d.text((x, y), str(n), font=font(s(17), "Bold"), fill=(15, 23, 36), anchor="mm")


def players(d, s, fg, accent, blue, green, red, fill, lw, down=False):
    tf = font(s(20), "Bold"); sf = font(s(14), "Medium")
    box(d, s, s(20), s(200), s(215), s(320), "Your UPI app", "PSP app: reads QR,\nmakes the request,\nencrypts your PIN", accent, fill, lw, tf, sf, fg)
    box(d, s, s(265), s(200), s(470), s(320), "App's bank", "PSP bank: carries\nthe request\nto NPCI", accent, fill, lw, tf, sf, fg)
    box(d, s, s(530), s(150), s(770), s(370), "NPCI switch", "the central hub\n\nMapper: VPA →\nbank + account\n\nwaits for debit OK\nand credit OK", blue, fill, lw, tf, sf, fg)
    rc = red if down else green
    box(d, s, s(840), s(70), s(1080), s(205), "Your bank", "remitter bank:\nchecks PIN, balance,\nDEBITS you (CBS)", rc, fill, lw, tf, sf, fg)
    box(d, s, s(840), s(315), s(1080), s(450), "Payee's bank", "beneficiary bank:\nCREDITS the shop\n(its CBS)", green, fill, lw, tf, sf, fg)
    arr(d, s, (s(215), s(260)), (s(262), s(260)), fg, lw); num(d, s, s(238), s(232), 1, accent)
    arr(d, s, (s(470), s(260)), (s(527), s(260)), fg, lw); num(d, s, s(498), s(232), 2, accent)
    arr(d, s, (s(770), s(200)), (s(837), s(150)), fg, lw, both=True); num(d, s, s(800), s(150), 3, blue)
    arr(d, s, (s(770), s(320)), (s(837), s(370)), fg, lw, both=True); num(d, s, s(800), s(372), 4, blue)
    arr(d, s, (s(530), s(345)), (s(130), s(345)), green, max(2, lw - 1)); d.line([(s(130), s(345)), (s(130), s(322))], fill=green, width=max(2, lw - 1))
    num(d, s, s(330), s(345), 5, green)
    d.text((s(330), s(372)), "result back to both apps", font=sf, fill=green, anchor="mm")
    if down:
        cx, cy = s(960), s(138)
        for k in (-1, 1): d.line([(cx - s(95), cy - k * s(55)), (cx + s(95), cy + k * s(55))], fill=red, width=lw + 3)
        d.text((s(960), s(222)), "OFFLINE → no debit possible", font=font(s(17), "Bold"), fill=red, anchor="mm")
        d.text((s(20), s(480)), "The issue was inside one bank (its cloud setup), so step 3 could not happen for its customers.", font=font(s(17), "Bold"), fill=red)
        d.text((s(20), s(510)), "A payment between two other banks never needs Kotak's systems, so it can still go through.", font=font(s(16), "Medium"), fill=fg)
    else:
        d.text((s(20), s(480)), "Money moves between the two banks. The app and NPCI never hold your balance.", font=font(s(17), "Bold"), fill=accent)
        d.text((s(20), s(510)), "Every request carries a unique reference ID, so a retry cannot pay twice.", font=font(s(16), "Medium"), fill=fg)


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter_c=(88, 166, 255), label=True,
            red=(255, 107, 107), green=(80, 220, 140), fill=(24, 34, 52, 255), mode="flow"):
    """mode='flow': the 5 players of a UPI payment;  mode='down': same with the payer's bank offline. Canvas 1100x540."""
    W = int(1100 * scale); H = int(540 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(4))
    players(d, s, fg, accent, meter_c, green, red, fill, lw, down=(mode == "down"))
    if label:
        t = "A UPI payment: 5 players, a few seconds" if mode == "flow" else "Why one bank's outage stops only its customers"
        d.text((s(20), s(18)), t, font=font(s(30), "Bold"), fill=accent)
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
    days = np.arange(1, 7)
    comp = [compensation(k) for k in days]
    cols = [c4 if c == 0 else c3 for c in comp]
    a1.bar([f"T+{k}" for k in days], comp, color=cols, width=0.6)
    for k, c in zip(days, comp):
        a1.text(k - 1, c + 12, "on time" if c == 0 else f"₹{c}", color=fg, ha="center", fontsize=fs)
    a1.set_ylim(0, 600)
    a1.set_xlabel("Day the money comes back (T = day of payment)", color=fg, fontsize=fs + 1)
    a1.set_ylabel("Compensation you are owed (₹)", color=fg, fontsize=fs + 1)
    a1.set_title("Failed UPI payment, money debited: RBI rule", color=fg, fontsize=fs + 1.5, pad=10); _style(a1, fg, bg)
    labels = ["1 bank linked", "2 banks linked"]
    mins = [EX_DOWN_H * 60, BOTH_DOWN_MIN]
    a2.bar(labels, mins, color=[c3, c4], width=0.55); a2.set_yscale("log"); a2.set_ylim(1, 5000)
    a2.text(0, mins[0] * 1.25, f"{EX_DOWN_H} h a year\n({AVAIL_1 * 100:.2f} % up)", color=fg, ha="center", fontsize=fs)
    a2.text(1, mins[1] * 1.25, f"≈ {BOTH_DOWN_MIN:.0f} min a year\n({AVAIL_2 * 100:.4f} % up)", color=fg, ha="center", fontsize=fs)
    a2.set_ylabel("Minutes a year you can't pay (log scale)", color=fg, fontsize=fs + 1)
    a2.set_title("Example: each bank has 1 bad day a year", color=fg, fontsize=fs + 1.5, pad=10); _style(a2, fg, bg)
    a2.tick_params(axis="x", labelsize=fs + 1)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print("per_sec", PER_SEC, "avg", AVG_TXN, "comp", EX_COMP, "avail", AVAIL_1, AVAIL_2, "both_min", BOTH_DOWN_MIN)
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c_flow.png", bg=(15, 23, 36, 255)); circuit(f"{o}/c_down.png", bg=(15, 23, 36, 255), mode="down")
    graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
