"""Trending Tech 17 [IT]: RBI digital-fraud compensation from 1 Jan 2027 (85 % / ₹25,000, report in 5 days) → how a 1930 / NCRP report follows and freezes the money trail."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Tech17_Fraud_Compensation_1930",
    tag="TRENDING TECH  •  17  •  IT  •  FRAUD COMPENSATION",
    stag="TRENDING TECH • 17",
    pdf_title="Trending Tech 17: Up to ₹25,000 Back After Online Fraud — RBI's Rule from 1 Jan 2027 and How 1930 Freezes the Money Trail",
    pdf_sub="EasyRGPV • Trending Tech (IT) • Explainer notes",
)

# ---------- rule data (RBI framework, effective 1 Jan 2027; Business Today 23 Dec 2026, CIOL 22 Dec 2026, Inc42 25 Jun 2026)
PCT, CAP, MAX_LOSS, REPORT_DAYS, SETTLE_DAYS = 0.85, 25000, 50000, 5, 45
BREAK = CAP / PCT                                  # ₹29,412: above this you get the full ₹25,000
SAVED_CR, SAVED_CASES = 11158, 32.80e5             # CFCFRMS, as of 30 Jun 2026 (PIB 28 Jul 2026)
AVG_SAVED = SAVED_CR * 1e7 / SAVED_CASES           # ≈ ₹34,000 saved per complaint


def comp(loss):
    if loss > MAX_LOSS: return None
    return min(PCT * loss, CAP)


LOSSES = [5000, 20000, 29412, 40000, 60000]
ROWS = [[f"₹{l:,}", ("–" if l > MAX_LOSS else f"₹{PCT * l:,.0f}"), ("–" if comp(l) is None else f"₹{comp(l):,.0f}"),
         "outside this scheme" if comp(l) is None else ("capped" if PCT * l > CAP else "85 %")] for l in LOSSES]

# ---------- money-trail example (illustration, not real data): ₹40,000 stolen at minute 0
TRAIL = [(0, 40000), (10, 40000), (30, 20000), (60, 5000)]   # (minute, money still sitting in mule accounts)


def left_at(m):
    v = TRAIL[0][1]
    for t, x in TRAIL:
        if m >= t: v = x
    return v


def selfcheck():
    assert abs(BREAK - 29411.76) < 0.1
    assert comp(20000) == 17000 and comp(40000) == CAP and comp(60000) is None and round(comp(29412)) == 25000
    assert [r[3] for r in ROWS] == ["85 %", "85 %", "capped", "capped", "outside this scheme"]
    assert 33900 < AVG_SAVED < 34100
    assert left_at(15) == 40000 and left_at(45) == 20000 and left_at(90) == 5000
    net = 40000 - 10000; assert comp(net) == CAP                  # net loss after ₹10,000 is recovered


# ---------- block diagram
SPOTS = {"you": (95, 140, 90), "a": (380, 140, 90), "b": (680, 70, 85), "c": (680, 260, 85), "atm": (960, 260, 85),
         "call": (95, 430, 95), "sys": (430, 430, 110), "bank": (820, 430, 120)}


def draw(sc, stage="fraud", label=True):
    rep, hold = stage in ("report", "hold"), stage == "hold"
    sc.box(20, 90, 150, 100, "Your bank", sub="− ₹40,000", color="red")
    sc.box(300, 90, 160, 100, "Mule A", sub="layer 1", color="meter" if hold else "fg")
    sc.box(600, 20, 160, 100, "Mule B", sub="layer 2", color="meter" if hold else "fg")
    sc.box(600, 210, 160, 100, "Mule C", sub="layer 2", color="meter" if hold else "fg")
    sc.box(880, 210, 160, 100, "Cash / ATM", sub="gone", color="mut")
    sc.arrow((170, 140), (300, 140), "red"); sc.text(235, 120, "fraud", 12, "red", "mm")
    sc.arrow((460, 125), (600, 75), "red"); sc.arrow((460, 160), (600, 255), "red"); sc.arrow((760, 260), (880, 260), "red")
    if hold:
        for x, y in ((380, 140), (680, 70)): sc.text(x, y + 72, "HOLD", 15, "meter", "mm", "Bold")
    if rep:
        sc.box(20, 380, 150, 100, "1930", sub="or NCRP portal", color="acc")
        sc.box(320, 380, 220, 100, "CFCFRMS", sub="sends to every bank", color="acc")
        sc.box(690, 380, 260, 100, "Banks in the trail", sub="mark lien on balance", color="meter" if hold else "fg")
        sc.arrow((170, 430), (320, 430), "acc"); sc.arrow((540, 430), (690, 430), "acc")
        if hold:
            sc.arrow((760, 380), (680, 312), "meter"); sc.arrow((720, 380), (420, 192), "meter")
    if label:
        msg = {"fraud": "Money hops through mule accounts within minutes", "report": "Your report follows the trail to each bank",
               "hold": "Money still in mule accounts can be frozen"}[stage]
        sc.text(30, 535, msg, 17, "red" if stage == "fraud" else "acc")


def cimg(out, stage="fraud", hl=None, zoom=False, light=False, label=True):
    return schem.render(draw, f"{out}/blk_{stage}_{hl}_{int(zoom)}_{int(light)}_{int(label)}.png", SPOTS, hl=hl, zoom=zoom, light=light,
                        label=label, stage=stage)


def graph(out, light=False, size=(11, 5)):
    p = MPL_LIGHT if light else MPL_DARK
    m = np.arange(0, 121); y = [left_at(x) for x in m]
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    ax.step(m, y, where="post", color=p["line"], lw=3, label="Money still in mule accounts (example)")
    for t, c in ((15, p["grn"]), (45, p["acc"]), (90, p["red"])):
        ax.axvline(t, color=c, lw=1.5, ls="--"); ax.text(t + 1, left_at(t) + 1500, f"report at {t} min → ₹{left_at(t):,} can be held", color=c, fontsize=11)
    ax.set_xlabel("Minutes after the fraud"); ax.set_ylabel("₹ that can still be frozen"); ax.set_ylim(0, 46000)
    ax.legend(facecolor=p["bg"], labelcolor=p["fg"], edgecolor=p["fg"], loc="upper right")
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


# ---------- long video
def long(v, out):
    v.free("From the first of January, if you lose up to fifty thousand rupees in an online bank fraud, you can get up to twenty five thousand back. "
           "But only if you report within five days. By the end you will know the rule, the math, and how a report actually chases your money.", [
        Frame(texts=[T("Up to ₹25,000 back", 70, 200, 66, "acc"), T("from 1 Jan 2027", 70, 300, 50, "mut")], image=(cimg(out), 820, 320, 1060)),
        Frame(texts=[T("report in 5 days", 70, 200, 70, "red"), T("or lose it", 70, 310, 52, "fg")], image=(cimg(out, "report"), 820, 320, 1060), weight=1.2)])
    v.reveal("The rule. It covers digital banking fraud losses up to fifty thousand rupees. You get eighty five percent of the net loss, or twenty five thousand, whichever is lower. "
             "You must tell your bank and the cybercrime helpline or portal within five calendar days. It can be claimed only once in a lifetime.", "The New RBI Rule", [
        "!From 1 Jan 2027 • losses up to ₹50,000", "You get 85 % of net loss, max ₹25,000", "!Report to bank AND 1930 / cybercrime.gov.in within 5 days",
        "Once in a lifetime • complaint settled in 45 days", "After you report, further losses are the bank's"], size=34)
    v.focus("Now the technology. A scammer does not keep your money in one place. Within minutes it moves to a mule account, then splits into more accounts, "
            "and some of it is withdrawn as cash. Every hop makes it harder to catch.", "Where Stolen Money Goes", [
        (cimg(out, "fraud", "you"), "!₹40,000 leaves your account (example)"), (cimg(out, "fraud", "a"), "Layer 1: a mule account, often rented or bought"),
        (cimg(out, "fraud", "c"), "Layer 2: split into more accounts"), (cimg(out, "fraud", "atm"), "!Cash out → that part is gone")])
    v.focus("When you call nineteen thirty or file on the cybercrime portal, the complaint enters a system that connects police with banks and wallets. "
            "It is sent to the bank where the money landed, which reports where it went next, and so on down the trail.", "Your Report Follows the Trail", [
        (cimg(out, "report", "call"), "!Call 1930 or file on cybercrime.gov.in"), (cimg(out, "report", "sys"), "CFCFRMS: police + 1,586 banks & financial firms"),
        (cimg(out, "report", "bank"), "Each bank finds the next hop in its records")])
    v.focus("Each bank can mark a lien, a hold, on whatever is still sitting in those accounts. The money cannot be withdrawn, and later it can be returned to the victim. "
            "But a hold only works on money that has not left yet.", "Freezing the Money", [
        (cimg(out, "hold", "a"), "!Lien = HOLD on the balance still there"), (cimg(out, "hold", "b"), "Frozen money is returned later via restoration"),
        (cimg(out, "hold", "atm"), "!Cash already withdrawn cannot be frozen")])
    v.image("This is an example trail. Report in fifteen minutes and all forty thousand is still in the accounts. At forty five minutes only twenty thousand is left. "
            "After ninety minutes, just five thousand. That is why the first hour matters so much.", "Speed Matters (example)", graph(out), box=(140, 210, 1640))
    v.table("Now the compensation math. Twenty thousand lost gives seventeen thousand back. Above about twenty nine thousand four hundred, eighty five percent crosses the cap, so you get twenty five thousand. "
            "Above fifty thousand, this scheme does not apply.", "Compensation = min(85 % × loss, ₹25,000)", ["Net loss", "85 %", "You get", "Why"], ROWS,
            foot=f"Cap reached at ₹25,000 / 0.85 = ₹{BREAK:,.0f}  •  net loss = loss − money recovered")
    v.reveal(f"The calculation. Eighty five percent equals twenty five thousand when the loss is twenty five thousand divided by point eight five, about twenty nine thousand four hundred twelve. "
             f"Net loss means after recovery: lose forty thousand, get ten thousand back from a hold, and the net loss is thirty thousand, so you still get twenty five thousand. "
             f"And fast reports work: over eleven thousand crore rupees saved in about thirty three lakh complaints.", "Calculation", [
        f"!Break-even: 25,000 / 0.85 = ₹{BREAK:,.0f}", "Lose ₹40,000, hold recovers ₹10,000 → net ₹30,000 → 85 % = 25,500 → ₹25,000",
        f"1930 system: ₹{SAVED_CR:,} crore saved in {SAVED_CASES / 1e5:.1f} lakh complaints (to 30 Jun 2026)",
        f"!Average saved ≈ ₹{AVG_SAVED:,.0f} per complaint"], size=32)
    v.reveal("Myths and facts. Myth: the bank refunds everything. Fact: eighty five percent, up to twenty five thousand, once. Myth: I can complain next week. Fact: five days, and minutes matter. "
             "Myth: only the bank needs to know. Fact: report to both. And stay safe: never share an O T P or U P I PIN, and never rent out your bank account.", "Myths vs Facts", [
        "Myth: full refund  →  Fact: 85 %, max ₹25,000, once in a lifetime", "Myth: report later  →  Fact: 5 days, and the first hour matters",
        "Myth: tell only the bank  →  Fact: bank AND 1930 / cybercrime.gov.in", "!Never share OTP / UPI PIN • never rent out your account (it is a crime)"], size=32)
    v.reveal("Quick quiz. One: you lose ten thousand rupees, how much can you get? Eighty five hundred. Two: how many days to report? Five. "
             "Three: what is a lien? A hold on money still in an account.", "Quick Quiz", [
        f"Q1. Lose ₹10,000 → ? → ₹{comp(10000):,.0f}", "Q2. Report within? → 5 calendar days", "Q3. Lien = ? → a hold on the remaining balance",
        "!Q4. Helpline number? → 1930"], size=36)
    v.outro("If this could save your money one day, subscribe and share it with your family, there is a new explainer every day. Next up: can a nine volt battery charge your phone? "
            "The honest answer is in the next video, the link is on screen.", "9 V Battery Mobile Charger", "7805: 5 V, heat & the real limit")


# ---------- Short
def short(v, out):
    v.free("Lost money in an online bank fraud? From January first, you can get up to twenty five thousand rupees back.", [
        Frame(texts=[T("Online fraud?", 540, 330, 110, "fg", "mm"), T("₹25,000 back", 540, 480, 120, "acc", "mm")],
              image=(cimg(out, "hold", label=False), 20, 760, 1040))])
    v.free("Eighty five percent of your loss, capped at twenty five thousand, for losses up to fifty thousand. Report to your bank and nineteen thirty within five days.", [
        Frame(texts=[T("85 % of loss", 540, 600, 110, "acc", "mm"), T("max ₹25,000", 540, 780, 100, "fg", "mm")]),
        Frame(texts=[T("report in 5 days", 540, 600, 100, "red", "mm"), T("bank + 1930", 540, 780, 110, "acc", "mm")])])
    v.free("Call fast and banks can freeze money still in the scammer's accounts. Full video and free PDF on the channel. Lost money in a fraud?", [
        Frame(texts=[T("call 1930 fast", 540, 600, 110, "acc", "mm"), T("money can be frozen", 540, 780, 80, "fg", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "The News"), ("p", "From <b>1 January 2027</b>, RBI's revised customer protection framework for electronic banking applies. For digital banking fraud losses "
                                 "of up to ₹50,000, an eligible customer can get <b>85 % of the net loss or ₹25,000, whichever is lower</b>, once in a lifetime. The fraud must be "
                                 "reported to the bank and to the National Cyber Crime Reporting Portal (cybercrime.gov.in) or helpline <b>1930</b> within <b>five calendar days</b>. "
                                 "Banks must settle domestic complaints in 45 days (60 for cross-border), bear further losses after a report, and prove customer liability."),
        ("h", "How the Money Trail Is Frozen"), ("image", cimg(out, "hold", light=True), 170, None),
        ("bullets", ["Stolen money is moved within minutes into a <b>mule account</b> (layer 1), then split into more accounts (layer 2, 3…) or withdrawn as cash.",
                     "A complaint on 1930 or the portal enters the <b>Citizen Financial Cyber Fraud Reporting and Management System (CFCFRMS)</b>, launched in 2021, which links police with banks and wallets (1,586 entities as of 30 Jun 2026).",
                     "The complaint goes to the bank that received the money; it checks its records and reports the next hop, so the trail is followed account by account.",
                     "Each bank can mark a <b>lien (hold)</b> on the balance still in the account; it can later be restored to the victim through the restoration process.",
                     "Money already withdrawn cannot be frozen — so speed matters most."]),
        ("table", "Compensation examples", ["Net loss", "85 %", "You get", "Why"], ROWS, None,
         f"Compensation = min(0.85 × net loss, ₹25,000) for losses up to ₹50,000. Cap reached at ₹25,000 / 0.85 = ₹{BREAK:,.0f}."),
        ("h", "Graph (example trail)"), ("image", graph(out, light=True), 165),
        ("h", "Calculations"), ("bullets", [f"Break-even: 25,000 / 0.85 = ₹{BREAK:,.0f}",
                                           "Net loss example: ₹40,000 stolen, ₹10,000 recovered by a hold → net ₹30,000 → 0.85 × 30,000 = ₹25,500 → paid ₹25,000",
                                           f"CFCFRMS: ₹{SAVED_CR:,} crore saved in {SAVED_CASES / 1e5:.2f} lakh complaints (to 30 Jun 2026) → average ≈ ₹{AVG_SAVED:,.0f} per complaint",
                                           "The money-trail timings in the graph are an illustration, not real case data."]),
        ("h", "Stay Safe"), ("bullets", ["Never share OTP, UPI PIN or card CVV; receiving money never needs a PIN.",
                                        "Never 'rent' or sell your bank account or SIM — mule accounts are a crime.",
                                        "If defrauded: call 1930 / file on cybercrime.gov.in immediately, inform your bank, keep the acknowledgement number; do both within 5 days."]),
        ("h", "Quick Quiz"), ("qa", [("Maximum compensation under the new rule?", "₹25,000 (85 % of net loss, for losses up to ₹50,000)."),
                                    ("Reporting deadline?", "Five calendar days, to the bank and to 1930 / the cybercrime portal."),
                                    ("What is a lien?", "A hold on an account balance so it cannot be withdrawn."),
                                    ("Why report within minutes, not days?", "Only money still in the mule accounts can be frozen.")]),
        ("h", "Sources"), ("bullets", ["Business Today, 'RBI rules 2027: from ₹25,000 fraud compensation to FD rates…', 23 Dec 2026",
                                      "CIOL, 'UPI frauds cross ₹1,700 crore amid RBI's stop switch proposal', 22 Dec 2026",
                                      "Inc42, 'RBI's digital fraud compensation rules: victims to get up to ₹25,000', 25 Jun 2026",
                                      "PIB (Ministry of Home Affairs), 28 Jul 2026 — CFCFRMS figures; Outlook Money — ₹11,158 crore saved"]),
    ]
