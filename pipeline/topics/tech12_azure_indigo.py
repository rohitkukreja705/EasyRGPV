"""Trending Tech 12 (CSE): Microsoft Azure Storage outage → IndiGo cancels 287 flights (13–14 Dec 2026).
Facts used (each in ≥2 sources): Azure Storage issue from ~17:30 UTC 13 Dec, 'a subset of Azure Storage infrastructure
across multiple regions' (Microsoft statement via YourStory; Crypto Briefing); 287 cancelled, 812 delayed, ~51,000
(51,264) passengers, ~12% of 2,253 scheduled flights (IBTimes UK; The News citing MoCA; Khaleej Times; Newsgram);
IndiGo switched to an alternative system (American Bazaar; Newsgram); restored ~6 AM, stable by 6:30 AM IST (MoCA via
Travel Tomorrow); refund or free change offered (YourStory). Cause beyond 'storage issue' is NOT claimed.
"""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Tech12_Azure_IndiGo",
    tag="TRENDING TECH  •  CSE  •  WHEN THE CLOUD GOES DOWN",
    stag="TRENDING TECH • CSE",
    pdf_title="One Cloud Outage, 287 Flights Cancelled: How Cloud Storage Fails (and How to Survive It)",
    pdf_sub="EasyRGPV • Trending Tech (CSE) • Notes • Microsoft Azure outage, 13–14 Dec 2026",
)

CANCELLED, DELAYED, PAX, SCHEDULED = 287, 812, 51264, 2253
SHARE = CANCELLED / SCHEDULED
HOURS_YEAR = 365 * 24
NINES = [("99%", 0.99), ("99.9%", 0.999), ("99.99%", 0.9999), ("99.999%", 0.99999)]
DOWN = [(n, (1 - a) * HOURS_YEAR) for n, a in NINES]          # hours of downtime per year
TWO_INDEP = 1 - (1 - 0.999) ** 2                               # two independent 99.9% systems


def selfcheck():
    assert 0.12 < SHARE < 0.13
    assert abs(DOWN[1][1] - 8.76) < 0.01 and abs(DOWN[2][1] * 60 - 52.56) < 0.1
    assert abs(TWO_INDEP - 0.999999) < 1e-9


def fmt_down(h):
    return f"{h:.1f} h" if h >= 1 else f"{h * 60:.0f} min"


# ---------- block diagram (stage: normal | outage | failover)
SPOTS = {"app": (130, 200, 100), "sys": (440, 200, 120), "store": (825, 160, 140), "backup": (825, 430, 125)}


def draw(sc, stage="normal", label=True):
    bad = stage in ("outage", "failover")
    sc.box(30, 140, 200, 120, "Your phone", sub="IndiGo app")
    sc.box(300, 120, 280, 160, "IndiGo systems", sub="booking, check-in", color="red" if stage == "outage" else "fg")
    sc.box(660, 70, 330, 180, "Azure Storage", sub="many copies, regions", color="red" if bad else "meter")
    sc.box(660, 360, 330, 140, "Backup system", sub="other servers, manual", color="grn" if stage == "failover" else "mut")
    sc.arrow((230, 200), (300, 200)); sc.arrow((580, 165), (660, 160), "red" if bad else "fg")
    if bad:
        for a, b in (((785, 115), (865, 205)), ((865, 115), (785, 205))): sc.wire(a, b, color="red")
        sc.text(825, 280, "storage unavailable", 15, "red", "mm", "Bold")
    if stage == "failover":
        sc.arrow((580, 250), (660, 420), "grn"); sc.text(560, 380, "switch over", 15, "grn", "rm", "Bold")
    if label:
        msg = {"normal": "Every booking and check-in reads and writes data in cloud storage",
               "outage": f"13 Dec, ~11 PM IST: storage fails → {CANCELLED} flights cancelled next day",
               "failover": "IndiGo switched to an alternative system; restored ~6 AM IST, 14 Dec"}[stage]
        sc.text(40, 535, msg, 17, "red" if stage == "outage" else ("grn" if stage == "failover" else "meter"))


def cimg(out, stage="normal", hl=None, zoom=False, light=False, label=True):
    tag = f"{stage}_{hl}_{int(zoom)}_{int(light)}_{int(label)}"
    return schem.render(draw, f"{out}/diag_{tag}.png", SPOTS, hl=hl, zoom=zoom, light=light, label=label, stage=stage)


def graph(out, light=False, size=(11, 5)):
    p = MPL_LIGHT if light else MPL_DARK
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    names = [n for n, _ in DOWN]; hrs = [h for _, h in DOWN]
    bars = ax.bar(names, hrs, color=[p["red"], p["acc"], p["line"], p["grn"]])
    ax.set_yscale("log"); ax.set_ylabel("Downtime per year (hours, log scale)"); ax.set_xlabel("Availability promise")
    ax.set_title("Each extra '9' cuts downtime 10×")
    for b, h in zip(bars, hrs): ax.text(b.get_x() + b.get_width() / 2, h * 1.25, fmt_down(h), ha="center", color=p["fg"], fontsize=14)
    ax.set_ylim(0.05, 200)
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


# ---------- long video
def long(v, out):
    v.free(f"One storage problem inside Microsoft's cloud. The next morning, IndiGo cancelled two hundred eighty seven flights, "
           f"and more than fifty one thousand passengers were stuck. In this video: what cloud storage is, why it failed everywhere at once, "
           f"and how engineers design systems that survive it.", [
        Frame(texts=[T(f"{CANCELLED} flights cancelled", 70, 190, 92, "red"), T("because of a cloud storage problem", 70, 310, 54, "fg")],
              image=(cimg(out, "outage"), 860, 330, 1000)),
        Frame(texts=[T(f"{CANCELLED} flights cancelled", 70, 190, 92, "red"), T(f"{PAX:,} passengers  •  {DELAYED} flights delayed", 70, 310, 50, "fg"),
                     T("13–14 December 2026", 70, 390, 44, "mut")], image=(cimg(out, "outage"), 860, 330, 1000), weight=1.4)])
    v.focus("Here is the chain. Your phone talks to IndiGo's systems for booking, check in and boarding. "
            "Those systems keep their data in Microsoft Azure's cloud storage. Storage is the hard disk of the internet: "
            "if it can't be read, nothing above it works.", "The Chain", [
        (cimg(out, "normal", "app"), "Your app talks to IndiGo's servers"),
        (cimg(out, "normal", "sys"), "IndiGo's systems run booking, check-in, boarding"),
        (cimg(out, "normal", "store"), "!All of them read and write data in Azure Storage")])
    v.focus("Around eleven PM Indian time on thirteenth December, Microsoft reported an issue affecting part of Azure Storage "
            "across multiple regions. IndiGo's check in and reservation systems started failing. By the next day, "
            f"two hundred eighty seven flights were cancelled. That is about one in every eight flights it had planned.", "What Happened", [
        (cimg(out, "outage", "store"), "!~17:30 UTC (11 PM IST), 13 Dec: Azure Storage issue in multiple regions"),
        (cimg(out, "outage", "sys"), f"Booking and check-in fail → {CANCELLED} of {SCHEDULED:,} flights cancelled (≈{SHARE * 100:.1f}%)")])
    v.reveal("But doesn't the cloud keep many copies? Yes. Cloud storage normally keeps several copies of your data, often in different "
             "buildings or regions. Copies protect you when a disk or a building fails. They don't fully protect you when the same "
             "software or setting is shared everywhere. That's why one problem can hit many regions together.", "Many Copies… So Why?", [
        "Cloud storage keeps several copies of each file", "Copies save you when a disk, a server or a building fails",
        "!They don't save you when the SAME software or setting is used everywhere", "Shared problem → many regions fail together"], size=38)
    v.image("Companies measure reliability in nines. Ninety nine point nine percent sounds great, but it still allows almost nine hours "
            "of downtime a year. Ninety nine point nine nine allows about fifty three minutes. Every extra nine cuts downtime ten times.",
            "How Reliable Is 'Reliable'?", graph(out), box=(140, 210, 1640))
    v.free("Here is the engineering trick. If you have two systems that fail independently, each ninety nine point nine percent available, "
           "both are down together only one in a million times. That is ninety nine point nine nine nine nine percent. "
           "The key word is independent: a different provider, or a different design.", [
        Frame(texts=[T("One system: 99.9%", 70, 220, 70, "acc"), T("→ ~8.8 hours down / year", 70, 320, 56, "fg")]),
        Frame(texts=[T("One system: 99.9%", 70, 220, 70, "acc"), T("→ ~8.8 hours down / year", 70, 320, 56, "fg"),
                     T(f"Two INDEPENDENT systems: {TWO_INDEP * 100:.4f}%", 70, 470, 70, "grn"), T("→ ~32 seconds down / year", 70, 570, 56, "fg"),
                     T("1 − (0.001 × 0.001) = 0.999999", 70, 700, 48, "mut")], weight=1.8)])
    v.focus("IndiGo switched to an alternative system to keep helping passengers at airports, and cancelled some flights to contain the damage. "
            "Systems were restored around six in the morning. This is called failover: a backup path that takes over when the main one breaks.",
            "Failover", [(cimg(out, "failover", "backup"), "!Backup path takes over: other servers or manual check-in"),
                         (cimg(out, "failover"), "Restored ~6 AM IST, stable by 6:30 AM, 14 Dec")])
    v.reveal("Myths and facts. Myth: it was a hack. Microsoft described it as a storage issue, and nothing reported says it was an attack. "
             "Myth: the cloud never goes down. Every system fails sometimes. Myth: one cloud is enough for critical apps. "
             "Banks and airlines need a tested plan B. And if your flight is cancelled, IndiGo offered a full refund or a free change.",
             "Myths vs Facts", ["!Myth: 'It was a hack' → Fact: reported as a storage issue, not an attack",
                                "Myth: 'Cloud never goes down' → Fact: every system fails sometimes",
                                "Myth: 'One cloud is enough' → Fact: critical apps need a tested plan B",
                                "Passenger tip: cancelled flight → refund or free change was offered"], size=36)
    v.reveal("Quick quiz. Ninety nine point nine percent uptime allows how much downtime a year? About nine hours. "
             "Why did copies not help? The same problem hit many regions. What is failover? Switching to a backup system automatically.",
             "Quick Quiz", ["Q1. 99.9% uptime allows how much downtime a year? → ≈ 8.8 hours",
                            "Q2. Why didn't multiple copies help? → the same problem hit many regions",
                            "Q3. What is failover? → switching to a backup path when the main one fails",
                            "!Q4. Two independent 99.9% systems give? → 99.9999%"], size=36)
    v.outro("If you want to understand the tech behind the news, subscribe. There's a new trending tech explainer regularly. "
            "Next up: the next mini project, a rain alarm. The link is on screen.", "Rain Alarm (Mini Project)", "One transistor, one buzzer, zero code")


# ---------- Short
def short(v, out):
    v.free(f"One cloud storage glitch. Two hundred eighty seven flights cancelled.", [
        Frame(texts=[T(f"{CANCELLED} flights", 540, 360, 130, "red", "mm"), T("cancelled", 540, 500, 90, "fg", "mm")],
              image=(cimg(out, "outage", label=False), 20, 780, 1040))])
    v.free("IndiGo's check in ran on Microsoft's cloud storage. When storage failed in many regions together, everything above it failed.", [
        Frame(texts=[T("Phone → IndiGo → Azure Storage", 540, 380, 54, "fg", "mm")], image=(cimg(out, "normal", label=False), 20, 600, 1040)),
        Frame(texts=[T("Storage down = everything down", 540, 380, 60, "red", "mm")], image=(cimg(out, "outage", "store", label=False), 20, 600, 1040), weight=1.4)])
    v.free("The fix engineers use: two independent systems. Full video on the channel. One cloud storage glitch…", [
        Frame(texts=[T("99.9% → 8.8 h down/yr", 540, 600, 74, "acc", "mm"), T("2 independent:", 540, 800, 74, "fg", "mm"),
                     T("99.9999%", 540, 960, 130, "grn", "mm")])])


# ---------- PDF
def pdf(out):
    rows = [[n, fmt_down(h)] for n, h in DOWN]
    return [
        ("h", "What happened"), ("p", f"Around 17:30 UTC (about 11 PM IST) on 13 December 2026, Microsoft reported an issue affecting a subset of "
                                      f"Azure Storage infrastructure across multiple regions. IndiGo's reservation and check-in systems were disrupted. "
                                      f"On 14 December IndiGo cancelled {CANCELLED} of {SCHEDULED:,} scheduled flights (≈{SHARE * 100:.1f}%), delayed {DELAYED}, "
                                      f"and about {PAX:,} passengers were affected. IndiGo switched to an alternative system at airports; systems were restored "
                                      f"around 6 AM IST. Affected passengers were offered a refund or a free change."),
        ("h", "The chain of dependence"), ("image", cimg(out, "outage", light=True), 165, "App → airline systems → cloud storage. If storage can't be read, everything above it stops."),
        ("h", "What cloud storage is"), ("p", "Cloud storage is disk space rented from a provider (Azure, AWS, Google Cloud). Apps read and write files, "
                                              "records and logs there over the network instead of on their own disks. Providers keep several copies of "
                                              "each piece of data, often in different buildings or regions."),
        ("h", "Why copies did not prevent it"), ("bullets", ["Copies protect against hardware failure: a disk, a server, a building.",
                                                            "They protect less when the same software, configuration or control system is shared by every copy.",
                                                            "A problem in that shared layer can affect many regions together, which matches 'multiple regions' in this incident."]),
        ("table", "Availability ('nines') and allowed downtime per year", ["Availability", "Downtime / year"], rows, [87, 87],
         "Downtime = (1 − availability) × 8,760 hours."),
        ("h", "Independent redundancy"), ("p", f"Two systems that fail independently, each 99.9% available, are both down only 0.001 × 0.001 = one millionth "
                                               f"of the time: {TWO_INDEP * 100:.4f}% availability (≈ 32 seconds a year). The word <b>independent</b> matters: "
                                               "two copies that share the same software are not independent."),
        ("h", "Failover and graceful degradation"), ("bullets", ["Failover: switching to a backup system when the main one fails.",
                                                                "Graceful degradation: keep the most important service running in a reduced form (e.g. manual check-in).",
                                                                "Test the plan B regularly; an untested backup often fails when needed."]),
        ("h", "Myths vs facts"), ("bullets", ["'It was a hack' — reports describe a storage issue, not an attack.", "'The cloud never goes down' — every system fails sometimes.",
                                             "'One cloud is enough for critical apps' — airlines and banks need tested backups."]),
        ("h", "Quick quiz"), ("qa", [("How much downtime does 99.9% allow per year?", "About 8.8 hours."),
                                    ("Why didn't multiple copies prevent the outage?", "The problem affected many regions at once."),
                                    ("What is failover?", "Automatic switch to a backup path when the main one fails."),
                                    ("Availability of two independent 99.9% systems?", "99.9999%.")]),
        ("h", "Sources"), ("bullets", ["YourStory, 'Microsoft Azure outage disrupts 270 IndiGo flights', Dec 2026 (Microsoft statement)",
                                      "IBTimes UK, 'Microsoft Global Outage Forces India's Largest Airline To Cancel Nearly 300 Flights', 14 Dec 2026",
                                      "The News, 'Microsoft outage disrupts IndiGo flights in India, affecting over 51,000 passengers' (MoCA figures)",
                                      "Travel Tomorrow, 'Microsoft outage forces IndiGo to cancel nearly 300 flights in India', 14 Dec 2026",
                                      "Newsgram, 'IndiGo flights cancelled: Microsoft Azure global outage', 14 Dec 2026"]),
    ]
