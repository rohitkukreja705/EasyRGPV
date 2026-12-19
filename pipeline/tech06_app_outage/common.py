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
#  14 Dec 2026 (Mon): YourStory, Gizbot, Telangana Today, Open Magazine (citing Times of India)
D_OUTAGE = dt.date(2026, 12, 14)
T_START = "9:11 AM IST"                 # first WhatsApp complaint spike (YourStory; Open/TOI)
WA_REPORTS = 12000                      # India Downdetector: ">12,000" (YourStory 10:50 AM), "nearly 13,000" peak (Gizbot)
IG_REPORTS = 4000                       # ">4,000" (Telangana Today), "at least 5,000" (YourStory) -> say 4,000+
#  cause: not disclosed by Meta (Gizbot, Telangana Today, Open). Azure incident same morning, link unclear (YourStory, Open).
#  4 Oct 2021 case (Meta engineering blog, Cloudflare blog, ThousandEyes): backbone command during maintenance,
#  audit-tool bug, DNS servers withdrew BGP routes, engineers had to go on-site; ~6-7 hours.
H_2021_LO = (21 + 28 / 60) - (15 + 40 / 60)   # Cloudflare: routes gone ~15:40, reconnected 21:28 UTC -> 5.8 h
H_2021_HI = (22 + 45 / 60) - (15 + 40 / 60)   # ThousandEyes: 15:40-22:45 UTC for users -> 7.1 h
assert 5.7 < H_2021_LO < 5.9 and 7.0 < H_2021_HI < 7.2        # -> "lagbhag 6-7 ghante"

# ---- the technology: availability maths
HOURS_YEAR = 365 * 24
NINES = [(99.0, "99%"), (99.9, "99.9%"), (99.99, "99.99%"), (99.999, "99.999%")]
DOWN = [(lbl, (1 - a / 100) * HOURS_YEAR) for a, lbl in NINES]          # hours per year
DOWN_999_H = DOWN[1][1]                                                   # 8.76 h
DOWN_9999_MIN = DOWN[2][1] * 60                                           # 52.6 min
DOWN_99999_MIN = DOWN[3][1] * 60                                          # 5.26 min
def avail_after(hours): return (1 - hours / HOURS_YEAR) * 100
A_3H = avail_after(3)                                                     # one 3 h outage in a year -> 99.966 %
# series vs parallel
LAYERS = ["DNS", "Network (BGP)", "Load balancer", "App servers", "Database"]
A_LAYER = 0.9999
A_SERIES = A_LAYER ** len(LAYERS)                                         # 99.95 %
A_SERVER = 0.99
A_PAR2 = 1 - (1 - A_SERVER) ** 2                                          # 99.99 %
A_PAR3 = 1 - (1 - A_SERVER) ** 3                                          # 99.9999 %
# retry storm vs exponential backoff (one user, first 60 s)
T_WIN = 60
FIXED_EVERY = 1
N_FIXED = T_WIN // FIXED_EVERY                                            # 60 tries
BACKOFF = []; t, w = 0, 1
while t + w <= T_WIN: t += w; BACKOFF.append(t); w *= 2                   # 1, 3, 7, 15, 31 s
N_BACK = len(BACKOFF)                                                     # 5 tries
USERS = 10_000_000                                                        # 1 crore phones (example)
REQ_FIXED = USERS * N_FIXED; REQ_BACK = USERS * N_BACK
RATIO = N_FIXED / N_BACK                                                  # 12x


def _selfcheck():
    assert abs(DOWN_999_H - 8.76) < 1e-9 and abs(DOWN_9999_MIN - 52.56) < 1e-6 and abs(DOWN_99999_MIN - 5.256) < 1e-6
    assert abs(A_3H - 99.9658) < 1e-3
    assert abs(A_SERIES * 100 - 99.95) < 0.001 and abs(A_PAR2 - 0.9999) < 1e-12 and abs(A_PAR3 - 0.999999) < 1e-12
    assert BACKOFF == [1, 3, 7, 15, 31] and N_FIXED == 60 and RATIO == 12
    assert REQ_FIXED == 600_000_000 and REQ_BACK == 50_000_000
    assert D_OUTAGE.weekday() == 0                                         # Monday
_selfcheck()


# ---------------- drawings
def arr(d, s, a, b, color, lw, head=18):
    d.line([a, b], fill=color, width=lw)
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); L = s(head)
    d.polygon([b, (b[0] - L * math.cos(ang - 0.45), b[1] - L * math.sin(ang - 0.45)),
               (b[0] - L * math.cos(ang + 0.45), b[1] - L * math.sin(ang + 0.45))], fill=color)


def box(d, s, x0, y0, x1, y1, title, sub, color, fill, lw, tf, sf, fg):
    d.rounded_rectangle([x0, y0, x1, y1], s(14), outline=color, width=lw, fill=fill)
    d.text(((x0 + x1) // 2, y0 + s(30)), title, font=tf, fill=color, anchor="mm")
    if sub: d.multiline_text(((x0 + x1) // 2, y0 + s(62)), sub, font=sf, fill=fg, anchor="ma", align="center", spacing=s(3))


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter_c=(88, 166, 255), label=True,
            red=(255, 107, 107), green=(80, 220, 140), fill=(24, 34, 52, 255), mode="path"):
    """mode='path': ek message ka safar;  mode='shared': common layer gire to sab apps gire. Canvas 1100x600."""
    W = int(1100 * scale); H = int(600 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(4))
    tf = font(s(20), "Bold"); sf = font(s(15), "Medium")
    # phone (left)
    d.rounded_rectangle([s(30), s(150), s(150), s(390)], s(20), outline=fg, width=lw, fill=fill)
    d.rounded_rectangle([s(60), s(200), s(120), s(260)], s(14), fill=(37, 170, 100))
    d.text((s(90), s(230)), "App", font=font(s(17), "Bold"), fill=(255, 255, 255), anchor="mm")
    d.multiline_text((s(90), s(290)), "Aapka\nphone", font=sf, fill=fg, anchor="ma", align="center")
    if mode == "path":
        # 1 DNS (top), then chain to the right
        box(d, s, s(200), s(80), s(400), s(190), "1. DNS", "naam → IP address\n(phone book jaisa)", meter_c, fill, lw, tf, sf, fg)
        arr(d, s, (s(150), s(200)), (s(200), s(150)), meter_c, lw)
        steps = [(s(200), "2. Internet (BGP)", "routers ko raasta\nkaun batata hai"),
                 (s(420), "3. Load balancer", "lakhon requests ko\nservers me baanto"),
                 (s(640), "4. App servers", "hazaron copies,\nkai data centre"),
                 (s(860), "5. Database", "messages, photos,\nlogin store")]
        for k, (x, t, sub) in enumerate(steps):
            c = accent if k < 3 else green
            box(d, s, x, s(300), x + s(200), s(430), t, sub, c, fill, lw, tf, sf, fg)
            if k: arr(d, s, (x - s(20), s(365)), (x, s(365)), fg, lw)
        arr(d, s, (s(150), s(330)), (s(200), s(345)), fg, lw)
        d.multiline_text((s(30), s(470)), "Ek message bhejne me ye 5 kadam. Har kadam ki apni backup copies hoti hain —\npar koi ek layer poori gir jaaye, to message aage jaa hi nahi sakta.", font=font(s(18), "Medium"), fill=fg, spacing=s(6))
        if label: d.text((s(20), s(18)), "Message ka safar: phone se server tak", font=font(s(30), "Bold"), fill=accent)
    else:
        apps = [("WhatsApp", (37, 170, 100)), ("Instagram", (214, 41, 118)), ("Facebook", (24, 119, 242))]
        for k, (n, c) in enumerate(apps):
            y = s(95) + k * s(120)
            d.rounded_rectangle([s(260), y, s(500), y + s(80)], s(14), fill=c)
            d.text((s(380), y + s(40)), n, font=tf, fill=(255, 255, 255), anchor="mm")
            arr(d, s, (s(500), y + s(40)), (s(640), s(250)), fg, lw)
        arr(d, s, (s(150), s(270)), (s(255), s(255)), fg, lw)
        d.rounded_rectangle([s(650), s(120), s(1070), s(390)], s(16), outline=red, width=lw + 2, fill=fill)
        d.text((s(860), s(150)), "Shared infrastructure", font=tf, fill=red, anchor="mm")
        for k, t in enumerate(["DNS + network backbone", "config / deploy system", "login, storage, data centres"]):
            d.text((s(680), s(200) + k * s(55)), "• " + t, font=font(s(18), "Medium"), fill=fg, anchor="lm")
        d.line([(s(1000), s(320)), (s(1050), s(370))], fill=red, width=lw + 2); d.line([(s(1050), s(320)), (s(1000), s(370))], fill=red, width=lw + 2)
        d.multiline_text((s(30), s(450)), "Teeno apps ek hi company ki common layers pe chalte hain.\nWoh layer gire → teeno ek saath down. Khud app ka code theek ho, tab bhi.", font=font(s(18), "Medium"), fill=fg, spacing=s(6))
        d.text((s(30), s(540)), "14 Dec 2026 ki wajah Meta ne nahi batayi — ye common pattern hai, confirmed cause nahi.", font=font(s(16), "Bold"), fill=accent)
        if label: d.text((s(20), s(18)), "Teen apps, ek saath down: kyun?", font=font(s(30), "Bold"), fill=accent)
    img.save(path)
    return img


def bgp(path, fg=(230, 236, 245), accent=(255, 196, 61), scale=1.0, blue=(88, 166, 255), green=(80, 220, 140),
        red=(255, 107, 107), fill=(24, 34, 52, 255)):
    """2021 case: DNS server withdraws BGP route. Canvas 760x440."""
    W = int(760 * scale); H = int(440 * scale)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale); lw = max(3, s(4))
    tf = font(s(19), "Bold"); sf = font(s(15), "Medium")
    d.text((s(20), s(8)), "4 Oct 2021: ek command, 6–7 ghante band", font=font(s(26), "Bold"), fill=accent)
    box(d, s, s(20), s(70), s(220), s(190), "Data centres", "backbone se\njude", green, fill, lw, tf, sf, fg)
    box(d, s, s(280), s(70), s(480), s(190), "DNS servers", "\"main hoon\" ka\nBGP announce", blue, fill, lw, tf, sf, fg)
    box(d, s, s(540), s(70), s(740), s(190), "Baaki internet", "raasta seekhta\nhai BGP se", fg, fill, lw, tf, sf, fg)
    d.line([(s(220), s(130)), (s(280), s(130))], fill=red, width=lw)
    d.line([(s(238), s(115)), (s(262), s(145))], fill=red, width=lw); d.line([(s(262), s(115)), (s(238), s(145))], fill=red, width=lw)
    arr(d, s, (s(480), s(130)), (s(540), s(130)), red, lw)
    steps = ["1. Maintenance command ne galti se backbone ke saare link kaat diye (audit tool me bug)",
             "2. DNS servers ne dekha: data centre se baat nahi → khud ka BGP route wapas le liya",
             "3. Internet ko DNS ka raasta hi nahi mila → facebook.com ka IP koi nahi bata saka",
             "4. Remote tools bhi isi network pe the → engineers ko khud data centre jaana pada"]
    y = s(215)
    for t in steps:
        d.text((s(20), y), t, font=sf, fill=fg); y += s(44)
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
    labels = [l for l, _ in DOWN]; mins = [h * 60 for _, h in DOWN]
    a1.bar(labels, mins, color=[sh, c1, c2, c3], width=0.6)
    a1.set_yscale("log")
    txt = ["3.65 din", f"{DOWN_999_H:.2f} ghante", f"{DOWN_9999_MIN:.1f} min", f"{DOWN_99999_MIN:.2f} min"]
    for k, (v, t) in enumerate(zip(mins, txt)):
        a1.text(k, v * 1.25, t, ha="center", color=fg, fontsize=fs)
    a1.set_ylim(1, 2e4); a1.set_ylabel("Saal me kitna downtime (minute, log scale)", color=fg, fontsize=fs)
    a1.set_xlabel("Availability", color=fg, fontsize=fs + 1)
    a1.set_title("Har extra '9' = downtime 10 guna kam", color=fg, fontsize=fs + 1.5, pad=12); _style(a1, fg, bg)
    tt = np.arange(0, T_WIN + 1)
    a2.step(tt, np.minimum(tt // FIXED_EVERY, N_FIXED), where="post", color=sh, lw=2.4, label=f"Har 1 s retry → {N_FIXED} requests")
    cum = [sum(1 for b in BACKOFF if b <= x) for x in tt]
    a2.step(tt, cum, where="post", color=c3, lw=2.6, label=f"Backoff 1,2,4,8,16 s → {N_BACK} requests")
    for b in BACKOFF: a2.plot(b, sum(1 for q in BACKOFF if q <= b), "o", color=c3, ms=6)
    a2.set_xlim(0, 62); a2.set_ylim(0, 66)
    a2.set_xlabel("Server down hone ke baad time (s)", color=fg, fontsize=fs + 1); a2.set_ylabel("Ek phone ki requests (total)", color=fg, fontsize=fs + 1)
    a2.set_title(f"Retry storm vs exponential backoff ({RATIO:.0f}× kam load)", color=fg, fontsize=fs + 1.5, pad=12); _style(a2, fg, bg)
    a2.legend(loc="upper left", frameon=False, fontsize=fs - 1, labelcolor=fg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print(DOWN, A_3H, A_SERIES, A_PAR2, A_PAR3, BACKOFF, RATIO, REQ_FIXED, REQ_BACK)
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c_path.png", bg=(15, 23, 36, 255)); circuit(f"{o}/c_shared.png", bg=(15, 23, 36, 255), mode="shared")
    bgp(f"{o}/bgp.png"); graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
