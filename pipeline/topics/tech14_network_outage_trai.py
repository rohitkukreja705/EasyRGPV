"""Trending Tech 14 [IT]: TRAI outage compensation from 1 Jan 2027 → how a mobile network works (cell, base station, backhaul, core, NOC)."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Tech14_Network_Outage_TRAI",
    tag="TRENDING TECH  •  14  •  IT  •  NETWORK OUTAGE RULES",
    stag="TRENDING TECH • 14",
    pdf_title="Trending Tech 14: No Network for a Day? TRAI's Outage Rules and How a Mobile Network Works",
    pdf_sub="EasyRGPV • Trending Tech (IT) • Explainer notes",
)

# ---------- rule data (from TRAI's amended QoS rules as reported 2 & 14 Dec 2026; effective 1 Jan 2027)
SIG_PCT, SIG_HOURS = 10, 4          # >10 % of cells in a circle down for >4 h continuous = significant outage
COMP_HOURS, DAY_HOURS = 24, 12      # compensation if outage > 24 h; > 12 h in a calendar day counts as a full day


def counted_days(hours_per_day): return sum(1 for h in hours_per_day if h > DAY_HOURS)


def verdict(kind, pct, hours_per_day):
    total = sum(hours_per_day)
    sig = (kind == "district" and total > SIG_HOURS) or (kind == "cells" and pct > SIG_PCT and max(hours_per_day) > SIG_HOURS)
    days = counted_days(hours_per_day) if sig and total > COMP_HOURS else 0
    return sig, total, days


CASES = [("One tower down, 3 h", "cells", 0.5, [3]), ("12 % of circle's cells down, 5 h", "cells", 12, [5]),
         ("District down 20 h + 6 h", "district", 100, [20, 6]), ("District down 18 h + 13 h", "district", 100, [18, 13]),
         ("District down 3 full days", "district", 100, [24, 24, 24])]
ROWS = []
for name, kind, pct, hp in CASES:
    sig, tot, d = verdict(kind, pct, hp)
    ROWS.append([name, f"{tot} h", "Yes" if sig else "No", f"{d} day" + ("s" if d != 1 else "") if d else "—"])

# example money maths (illustrative plan prices)
PLAN_DAYS, OUT_DAYS = 28, 3
NEW_VALIDITY = PLAN_DAYS + OUT_DAYS                     # 31 days (example in Gizbot report)
POST_RENT, POST_DAYS, POST_OUT = 399, 30, 2
REBATE = POST_RENT * POST_OUT / POST_DAYS               # ₹26.60
EX_CELLS = 40_000; EX_LIMIT = EX_CELLS * SIG_PCT // 100  # example circle: 4,000 cells
EX_SITE_CELLS = 30 * 3                                  # one fibre ring feeding 30 towers × 3 sectors


def selfcheck():
    assert [r[2] for r in ROWS] == ["No", "Yes", "Yes", "Yes", "Yes"]
    assert [r[3] for r in ROWS] == ["—", "—", "1 day", "2 days", "3 days"]
    assert NEW_VALIDITY == 31 and abs(REBATE - 26.6) < 1e-9 and EX_LIMIT == 4000 and EX_SITE_CELLS == 90
    assert counted_days([12]) == 0 and counted_days([12.5]) == 1     # "more than 12 hours"


# ---------- block diagram
SPOTS = {"phone": (95, 255, 95), "tower": (325, 255, 115), "agg": (565, 255, 105), "core": (805, 255, 105),
         "net": (1005, 255, 85), "power": (325, 450, 105), "noc": (820, 450, 110), "nb": (325, 80, 105)}


def draw(sc, stage="normal", label=True):
    bad_t = stage in ("power", "handover", "fibre"); bad_a = stage == "fibre"
    sc.box(20, 200, 150, 110, "Phone", sub="4G / 5G")
    sc.box(230, 170, 190, 170, "Tower", sub="3 sectors = 3 cells", color="red" if bad_t else "fg")
    sc.box(480, 180, 170, 150, "Fibre hub", sub="many towers", color="red" if bad_a else "fg")
    sc.box(720, 180, 170, 150, "Core", sub="SIM check, routing", color="meter")
    sc.box(940, 195, 140, 120, "Internet", sub="other phones")
    sc.box(230, 400, 190, 100, "Power", sub="grid → battery → DG", color="red" if stage == "power" else "mut")
    sc.box(720, 400, 200, 100, "NOC", sub="counts cells down", color="acc" if stage != "normal" else "mut")
    sc.arrow((170, 255), (230, 255), "red" if bad_t and stage != "handover" else "fg")
    sc.arrow((420, 255), (480, 255), "red" if stage == "fibre" else "fg"); sc.text(450, 230, "fibre", 12, "mut", "mm")
    sc.arrow((650, 255), (720, 255), "red" if bad_a else "fg"); sc.arrow((890, 255), (940, 255))
    sc.arrow((325, 400), (325, 340), "red" if stage == "power" else "mut")
    for x in range(420, 720, 24): sc.wire((x, 450), (x + 12, 450), color="acc" if stage != "normal" else "mut")
    sc.text(570, 432, "alarms every few seconds", 12, "mut", "mm")
    if stage == "handover":
        sc.box(230, 30, 190, 100, "Neighbour", sub="overlapping cell", color="grn"); sc.arrow((150, 200), (230, 100), "grn")
        sc.wire((420, 80), (565, 80), (565, 180), color="grn")
    if stage == "fibre":
        sc.text(565, 150, "CUT", 18, "red", "mm", "Bold")
    if label:
        msg = {"normal": "Phone → cell → fibre → core → internet", "power": "Power cut + battery empty → tower goes dark",
               "handover": "One cell down → phone hands over to a neighbour", "fibre": f"One fibre cut → e.g. {EX_SITE_CELLS} cells dark at once"}[stage]
        sc.text(30, 535, msg, 17, "red" if stage in ("power", "fibre") else "acc")


def cimg(out, stage="normal", hl=None, zoom=False, light=False, label=True):
    return schem.render(draw, f"{out}/blk_{stage}_{hl}_{int(zoom)}_{int(light)}_{int(label)}.png", SPOTS, hl=hl, zoom=zoom, light=light,
                        label=label, stage=stage)


def graph(out, light=False, size=(11, 5)):
    """example: % of a circle's cells down during a bad day"""
    p = MPL_LIGHT if light else MPL_DARK
    t = np.linspace(0, 12, 600); pct = 2 + 14 * np.exp(-((t - 6) / 2.2) ** 4)
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    ax.plot(t, pct, color=p["line"], lw=3, label="Cells down in the circle (%)")
    ax.axhline(SIG_PCT, color=p["acc"], lw=2, ls="--", label="TRAI line: 10 %")
    above = t[pct > SIG_PCT]; ax.axvspan(above[0], above[-1], color=p["red"], alpha=0.15)
    ax.text(above[0] + 0.1, 17, f"above 10 % for {above[-1] - above[0]:.1f} h  > 4 h\n→ significant outage", color=p["red"], fontsize=12)
    ax.set_xlabel("Hours (example day)"); ax.set_ylabel("Cells down (%)"); ax.set_ylim(0, 20)
    ax.legend(facecolor=p["bg"], labelcolor=p["fg"], edgecolor=p["fg"], loc="upper right")
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


def above_hours():
    t = np.linspace(0, 12, 600); pct = 2 + 14 * np.exp(-((t - 6) / 2.2) ** 4); a = t[pct > SIG_PCT]; return a[-1] - a[0]


# ---------- long video
def long(v, out):
    v.free("No network for a whole day? From the first of January, twenty twenty seven, TRAI's new rules say your prepaid plan gets those days back, "
           "and postpaid users get money off the bill. By the end you will know how a mobile network actually works, why it goes down, "
           "and exactly how the twelve hour rule counts your days.", [
        Frame(texts=[T("No network?", 70, 200, 80, "fg"), T("From 1 Jan 2027", 70, 320, 56, "acc")], image=(cimg(out, "power"), 820, 320, 1060)),
        Frame(texts=[T("you get the days back", 70, 200, 66, "acc"), T("TRAI's new outage rules", 70, 310, 48, "mut")],
              image=(cimg(out), 820, 320, 1060), weight=1.3)])
    v.focus("First, the path of a call. Your phone talks by radio to the nearest cell. A tower usually has three sectors, and each sector is one cell. "
            "The tower sends your data over fibre to a hub, then to the core network, which checks your SIM and routes the call or the web page.",
            "How a Mobile Network Works", [
        (cimg(out, hl="phone"), "!Phone ↔ cell: radio link (4G / 5G)"), (cimg(out, hl="tower"), "Tower = base station, usually 3 sectors = 3 cells"),
        (cimg(out, hl="agg"), "Fibre backhaul carries data from many towers"), (cimg(out, hl="core"), "!Core network: SIM check, routing, billing")])
    v.focus("Why does it break? The most common reason is power. When the grid fails, the tower runs on batteries, then a diesel generator. "
            "When both run out, the tower goes dark. The bigger failure is a fibre cut: one cut cable can switch off many towers together, "
            "for example thirty towers with three cells each, ninety cells at once.", "Why Networks Go Down", [
        (cimg(out, "power", hl="power"), "!Power cut → battery → generator → dark"),
        (cimg(out, "fibre", hl="agg"), f"!One fibre cut → e.g. 30 towers × 3 = {EX_SITE_CELLS} cells down")])
    v.focus("But one dead tower does not always mean no signal. Cells overlap, so your phone simply hands over to a neighbouring cell, maybe with lower speed. "
            "Meanwhile every base station sends alarms to the operator's network operations centre, the N O C, which knows exactly how many cells are down.",
            "Handover + the NOC", [
        (cimg(out, "handover", hl="nb"), "!Overlapping cells: phone hands over to a neighbour"),
        (cimg(out, "handover", hl="noc"), "NOC sees every cell's alarm → % of cells down")])
    v.reveal(f"Now the rule. Earlier, an outage counted as significant mainly when a whole district lost service for more than four hours. "
             f"The amended rules add a second test: more than ten percent of cells in a telecom circle down for more than four continuous hours. "
             f"If a significant outage lasts more than twenty four hours, users get compensated.", "TRAI's New Outage Rule", [
        "Old test: a whole district down > 4 h", f"!New test: > {SIG_PCT} % of cells in a circle down > {SIG_HOURS} h continuously",
        f"Compensation if the outage lasts > {COMP_HOURS} h", f"!> {DAY_HOURS} h of outage in a calendar day = 1 full day",
        "Starts 1 January 2027 (some parts 1 April 2027)"], size=36)
    v.image(f"Here is an example day in one circle. The blue line is the share of cells down. It crosses the ten percent line, and stays above it for about "
            f"{above_hours():.0f} hours, which is more than four. So this counts as a significant outage, and the operator must report it.",
            "Example: 10 % for more than 4 h", graph(out), box=(140, 210, 1640))
    v.table("Let us test some cases. One tower down for three hours: not significant. Twelve percent of cells down for five hours: significant, but under twenty four hours, "
            "so no compensation. Twenty hours plus six hours: only the first day is over twelve hours, so one day. Eighteen plus thirteen: two days.",
            "Does It Count? (12-hour rule)", ["Case", "Total", "Significant?", "Days back"], ROWS,
            foot=f"A day counts only if it has more than {DAY_HOURS} h of outage, and the outage must last more than {COMP_HOURS} h")
    v.reveal(f"What do you get? Prepaid: your validity is extended by the outage days, so a twenty eight day plan with three such days lasts thirty one days. "
             f"Postpaid: a proportional rebate. On an example three ninety nine rupee monthly plan, two days off is three ninety nine times two over thirty, "
             f"about twenty six rupees and sixty paise.", "The Money Maths", [
        f"Prepaid: validity + outage days → {PLAN_DAYS} + {OUT_DAYS} = {NEW_VALIDITY} days",
        "Postpaid: proportional rebate on the next bill",
        f"!Example: ₹{POST_RENT} × {POST_OUT} / {POST_DAYS} = ₹{REBATE:.2f} off", "Fixed broadband rules follow from 1 April 2027"], size=36)
    v.reveal("Two more changes help you choose a plan. Operators must publish coverage maps for two G to five G, graded excellent, good, fair or limited, "
             "and show typical four G and five G download and upload speeds for every tariff plan.", "Also Coming", [
        "Coverage maps for 2G / 3G / 4G / 5G: Excellent • Good • Fair • Limited", "Maps must be at least 95 % accurate",
        "!Every plan shows typical 4G and 5G upload + download speeds"], size=38)
    v.reveal("Myths. Full signal bars mean fast internet? No, bars show signal strength, while speed also depends on how many people share that cell. "
             "One tower down means no network? Not always, neighbour cells overlap. Compensation only if the whole district is down? "
             "Now ten percent of a circle's cells for four hours also counts as significant.", "Myths vs Facts", [
        "✗ Full bars = fast data  →  ✓ bars = signal; speed also = how crowded the cell is",
        "✗ One tower down = no signal  →  ✓ phone hands over to a neighbour cell",
        "!✗ Only district outages count  →  ✓ also > 10 % of a circle's cells for > 4 h"], size=33)
    v.reveal("Quick quiz. Your area has no network for thirteen hours on Monday and thirteen hours on Tuesday. That is twenty six hours in total. "
             "How many days do you get back? Both days have more than twelve hours, so the answer is two. Write yours in the comments.", "Quick Quiz", [
        "13 h on Monday + 13 h on Tuesday = 26 h", "Is it > 24 h?  Yes", f"!Days back = {counted_days([13, 13])}  (both days > 12 h)"], size=40)
    v.outro("If you want tech news explained like an engineer, subscribe, there is a new video every day. Next up: how a clap switch remembers on and off "
            "with one flip-flop chip. The link is on screen.", "Clap Switch", "Mic + transistor + flip-flop + relay")


# ---------- Short
def short(v, out):
    v.free("No network for a day? From January first, your prepaid plan gets that day back.", [
        Frame(texts=[T("No network", 540, 330, 120, "fg", "mm"), T("= days back", 540, 480, 120, "acc", "mm")],
              image=(cimg(out, "power", label=False), 20, 760, 1040))])
    v.free("The catch is the twelve hour rule. A day counts only if it had more than twelve hours of outage, and the whole outage must cross twenty four hours.", [
        Frame(texts=[T("> 12 h in a day", 540, 600, 100, "acc", "mm"), T("= 1 full day", 540, 760, 100, "fg", "mm")]),
        Frame(texts=[T("total > 24 h", 540, 600, 110, "acc", "mm"), T("to qualify", 540, 760, 90, "fg", "mm")])])
    v.free("Twenty hours plus six hours? Only one day. Full video and free PDF on the channel. No network for a day…", [
        Frame(texts=[T("20 h + 6 h", 540, 600, 120, "fg", "mm"), T("= 1 day back", 540, 780, 110, "acc", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "The news"), ("p", "TRAI amended its Quality of Service rules for mobile and broadband services (reported 2 December 2026; explained again "
                                 "14 December 2026). Most changes start on <b>1 January 2027</b>, some on 1 April 2027. A <b>significant network outage</b> now "
                                 "also includes more than 10 % of cells in a telecom circle (licensed service area) being down for more than 4 continuous hours, "
                                 "besides a whole district losing service for more than 4 hours. If a significant outage lasts more than 24 hours, prepaid validity "
                                 "is extended by the outage days and postpaid users get a proportional rental rebate. More than 12 hours of outage in a calendar day "
                                 "counts as a full day."),
        ("h", "How a mobile network works"), ("image", cimg(out, light=True), 150, None),
        ("bullets", ["<b>Cell</b>: the area served by one antenna sector. A tower (base station: eNodeB for 4G, gNodeB for 5G) usually has 3 sectors.",
                     "<b>Backhaul</b>: fibre (or microwave) carrying data from towers to hubs; one hub serves many towers.",
                     "<b>Core network</b>: authenticates the SIM, routes calls and data, handles billing.",
                     "<b>Handover</b>: cells overlap, so a phone moves to a neighbouring cell if its own cell fails.",
                     "<b>NOC</b> (network operations centre): receives alarms from every base station and tracks the share of cells down."]),
        ("h", "Why networks go down"), ("bullets", ["Power failure longer than the battery and generator backup.",
                                                   f"Fibre cut: one cable can take many towers down together (e.g. 30 towers × 3 sectors = {EX_SITE_CELLS} cells).",
                                                   "Equipment or software faults in the base station or core."]),
        ("table", "Does it count? (rules as reported)", ["Case", "Total", "Significant?", "Days back"], ROWS, None,
         "Days back counted only for days with more than 12 h of outage, when the outage lasts more than 24 h in total."),
        ("h", "Example"), ("image", graph(out, light=True), 150),
        ("bullets", [f"Example circle with {EX_CELLS:,} cells: 10 % = {EX_LIMIT:,} cells down for more than 4 h → significant outage.",
                     f"Prepaid: a {PLAN_DAYS}-day plan with {OUT_DAYS} counted days → {NEW_VALIDITY} days.",
                     f"Postpaid (example ₹{POST_RENT}/month): ₹{POST_RENT} × {POST_OUT}/{POST_DAYS} = ₹{REBATE:.2f} rebate."]),
        ("h", "Also coming"), ("bullets", ["Coverage maps for 2G/3G/4G/5G graded Excellent, Good, Fair, Limited/No coverage; at least 95 % accurate.",
                                          "Typical 4G and 5G download and upload speeds shown for every tariff plan.",
                                          "Fixed broadband outage rebates from 1 April 2027."]),
        ("h", "Myths vs facts"), ("bullets", ["Full bars ≠ fast data: bars show signal strength; speed also depends on how many users share the cell.",
                                             "One tower down ≠ no signal: neighbouring cells usually overlap.",
                                             "Not only district outages: >10 % of a circle's cells for >4 h is also significant."]),
        ("h", "Viva / interview questions"), ("qa", [("What is a cell?", "The coverage area of one antenna sector of a base station."),
                                                    ("What is backhaul?", "The link (usually fibre) that carries traffic from towers to the core network."),
                                                    ("What is handover?", "Moving an active phone from one cell to another without dropping the connection."),
                                                    ("Why can one fibre cut cause a big outage?", "Many towers share the same fibre route to the hub."),
                                                    ("13 h + 13 h outage: days back?", "2 days: total > 24 h and both days have > 12 h.")]),
        ("h", "Sources"), ("bullets", ["Gizbot, 'No Network For A Day? TRAI's New Rules Mean More Outages Will Get You Free Validity From January', 14 Dec 2026",
                                      "Beebom, 'TRAI Introduces Stricter Network Outage Rules for Jio, Airtel and Vi', 2 Dec 2026",
                                      "The Hans India, 'Jio, Airtel, Vi to give users one day of free service for 24-hour outage from 2027', 2 Dec 2026"]),
    ]
