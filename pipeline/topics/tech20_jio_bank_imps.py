"""Trending Tech 20 [IT]: ₹3.6 crore out of Jio Payments Bank in 110 IMPS transfers (19 Dec 2026) — how IMPS works, why a hacked vendor system is so dangerous, mule accounts, and the defences (least privilege, velocity limits, anomaly checks)."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Tech20_Jio_Bank_IMPS",
    tag="TRENDING TECH  •  20  •  IT  •  BANK VENDOR HACK",
    stag="TRENDING TECH • 20",
    pdf_title="Trending Tech 20: ₹3.6 Crore Gone in 110 IMPS Transfers — How IMPS Works and Why a Hacked Vendor Is So Dangerous",
    pdf_sub="EasyRGPV • Trending Tech (IT) • Explainer notes",
)

# ---------- facts (Digit 26 Dec 2026 / The420; Inc42 27 Dec 2026 citing Times of India)
STOLEN, N_TX, FROZEN = 3.63e7, 110, 6.8e6        # ₹, transfers, ₹ frozen by Navi Mumbai cyber police
IMPS_LIMIT = 5e5                                 # NPCI per-transaction IMPS limit (₹5 lakh)
AVG = STOLEN / N_TX
FROZEN_PCT = FROZEN / STOLEN * 100
CAP = 2e6                                        # illustration: a ₹20 lakh/day cap on the vendor's channel
CAP_PCT = CAP / STOLEN * 100
LAKH, CR = 1e5, 1e7

# toy velocity check: flag when the channel sends more than K transfers or ₹X within a window
def velocity_flags(n, amt, k_max=10, x_max=CAP):
    sent, flagged_at = 0.0, None
    for i in range(1, n + 1):
        sent += amt
        if (i > k_max or sent > x_max) and flagged_at is None: flagged_at = i
    return flagged_at, (flagged_at - 1) * amt if flagged_at else n * amt

FLAG_AT, LOSS_CAPPED = velocity_flags(N_TX, AVG)


def selfcheck():
    assert abs(AVG - 3.3e5) < 1e2 and AVG < IMPS_LIMIT          # every transfer was under the ₹5 lakh IMPS limit
    assert 18.5 < FROZEN_PCT < 19 and abs((STOLEN - FROZEN) / CR - 2.95) < 0.01
    assert FLAG_AT == 7 and abs(LOSS_CAPPED - 6 * AVG) < 1     # ₹20 lakh cap trips on the 7th transfer
    assert 5.4 < CAP_PCT < 5.6


# ---------- block diagram
SPOTS = {"b0": (110, 90, 105), "b1": (330, 90, 105), "b2": (550, 90, 105), "b3": (770, 90, 105), "b4": (990, 90, 105),
         "c0": (220, 280, 110), "c1": (550, 280, 110), "c2": (880, 280, 110), "d1": (550, 450, 110)}
X0 = (10, 230, 450, 670, 890); W = 200


def draw(sc, stage="imps", label=True):
    if stage == "imps":
        top = [("Your app", "PIN / MPIN", "fg"), ("Your bank", "debits you", "fg"), ("NPCI IMPS", "switch, 24×7", "acc"),
               ("Their bank", "credits", "fg"), ("Receiver", "money in seconds", "grn")]
        col = "fg"
    else:
        r = "red"
        top = [("Agent portal", "BC agents", "fg"), ("Vendor PC", "HACKED", r), ("Bank system", "trusts vendor", r),
               ("NPCI IMPS", "carries orders", "fg"), ("Mule a/cs", "cash out fast", r)]
        col = r
    for x, (t, sub, c) in zip(X0, top): sc.box(x, 40, W, 100, t, sub=sub, color=c)
    for x in X0[1:]: sc.arrow((x - 20, 90), (x, 90), col)
    if stage == "imps":
        sc.text(550, 200, "Each transfer: unique reference number • limit ₹5 lakh • credited in seconds", 16, "meter", "mm")
        sc.text(550, 240, "Once credited, the bank cannot simply pull it back", 16, "mut", "mm")
    elif stage == "attack":
        for x, (t, sub) in zip((110, 440, 770), [("Fraud team", "spots odd transfers"), ("Vendor PC", "shut down"), ("Police", "freeze ₹68 lakh")]):
            sc.box(x, 230, 220, 100, t, sub=sub, color="acc")
        sc.arrow((330, 280), (440, 280), "acc"); sc.arrow((660, 280), (770, 280), "acc")
        sc.text(550, 400, f"110 transfers • ≈ ₹{AVG / LAKH:.1f} lakh each • ₹3.63 crore", 20, "red", "mm", "Bold")
    else:
        for x, (t, sub) in zip((110, 440, 770), [("Least privilege", "only what it needs"), ("Velocity limit", "₹ / hour cap"),
                                                  ("Kill switch", "stop in seconds")]):
            sc.box(x, 230, 220, 100, t, sub=sub, color="acc")
        sc.box(440, 400, 220, 100, "Extra check", sub="2nd approval", color="acc")
    if label:
        msg = {"imps": "IMPS = instant interbank transfer run by NPCI: your bank → switch → receiver's bank",
               "attack": "Entry point: a third-party vendor's system that could send transfers for the bank",
               "defend": "Assume any vendor can be hacked: limit what it can do, how fast, and how much"}[stage]
        sc.text(30, 535, msg, 17, "red" if stage == "attack" else "acc")


def cimg(out, hl=None, zoom=False, light=False, label=True, stage="imps"):
    tag = f"{hl}_{int(zoom)}_{int(light)}_{int(label)}_{stage}"
    return schem.render(draw, f"{out}/circ_{tag}.png", SPOTS, hl=hl, zoom=zoom, light=light, label=label, stage=stage)


def graph(out, light=False, size=(11, 5)):
    p = MPL_LIGHT if light else MPL_DARK
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    labels = ["Taken out\n(110 IMPS)", "Frozen by police\n(so far)", "Not yet recovered", "If capped at\n₹20 lakh/day*"]
    vals = [STOLEN / LAKH, FROZEN / LAKH, (STOLEN - FROZEN) / LAKH, LOSS_CAPPED / LAKH]
    bars = ax.bar(labels, vals, color=[p["red"], p["acc"], p["red"], p["line"]])
    for b, vv in zip(bars, vals): ax.text(b.get_x() + b.get_width() / 2, vv + 6, f"₹{vv:.0f} lakh", ha="center", color=p["fg"], fontsize=13)
    ax.set_ylabel("₹ lakh"); ax.set_ylim(0, 420)
    ax.set_title("*illustration: a ₹20 lakh cap trips on transfer 7 → loss ≈ ₹20 lakh", color=p["fg"], fontsize=11)
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


# ---------- long video
def long(v, out):
    v.free("One hundred and ten bank transfers, three point six three crore rupees, and nobody guessed a customer's password. "
           "By the end you will know how I M P S really moves money, how a hacked vendor did this, and how to make sure your account never becomes part of it.", [
        Frame(texts=[T("₹3.63 crore", 70, 190, 72, "red"), T("110 IMPS transfers", 70, 290, 52, "fg")], image=(cimg(out, stage="attack"), 820, 320, 1060)),
        Frame(texts=[T("No customer password", 70, 190, 56, "acc"), T("was guessed", 70, 270, 56, "acc")], image=(cimg(out, stage="attack"), 820, 320, 1060), weight=1.2)])
    v.reveal("The news. On nineteenth December, Jio Payments Bank saw one hundred and ten unauthorised I M P S transfers worth about three point six crore rupees. "
             "Reports say hackers got into the system of a third party software company that handled transactions for the bank's agents. Police have frozen about sixty eight lakh.",
             "What Happened (19 Dec 2026)", [
        "!110 unauthorised IMPS transfers • ≈ ₹3.63 crore", "Entry: a third-party software vendor's system", "Vendor handled transactions for the bank's agents (BCs)",
        "Fraud team tried to stop it; transfers ran until the vendor system was shut", "!Complaint 24 Dec, Navi Mumbai cyber police • ≈ ₹68 lakh frozen"], size=32)
    v.focus("First, how I M P S works. Your app sends the order to your bank, which checks your PIN and debits you. The N P C I switch passes it to the receiver's bank, "
            "which credits the money within seconds, any time of day. Each transfer gets a unique reference number, and the limit is five lakh per transfer.",
            "How IMPS Moves Money", [
        (cimg(out, "b1"), "!Your bank checks you and debits your account"),
        (cimg(out, "b2"), "NPCI switch routes it to the right bank, 24×7"),
        (cimg(out, "b3"), "Receiver's bank credits in seconds"),
        (cimg(out, "b4"), "!Fast is great… and also fast for a thief")])
    v.focus("Now the attack. The bank's system trusts orders that come from the vendor's computer, because that is its job. Once hackers control that computer, "
            "their orders look legitimate. I M P S was not broken, it simply carried the instructions it was given, straight into mule accounts.",
            "Hack the Vendor, Not the Bank", [
        (cimg(out, "b1", stage="attack"), "!Hackers take over the vendor's system"),
        (cimg(out, "b2", stage="attack"), "Bank sees orders from a TRUSTED machine"),
        (cimg(out, "b4", stage="attack"), "!Money lands in mule accounts → withdrawn fast"),
        (cimg(out, "c1", stage="attack"), "Fix: shut the vendor channel → transfers stop")])
    v.reveal("Some maths. Three point six three crore divided by one hundred and ten is about three point three lakh per transfer, under the five lakh limit, so no single transfer broke a rule. "
             "And sixty eight lakh frozen is under nineteen percent. Speed decides how much comes back.", "The Numbers", [
        f"!₹3.63 crore ÷ 110 = ≈ ₹{AVG / LAKH:.1f} lakh per transfer", "Under the ₹5 lakh IMPS limit → each one looked 'normal'",
        f"Frozen: ₹68 lakh ÷ ₹363 lakh = {FROZEN_PCT:.1f} %", f"!Not yet recovered: ≈ ₹{(STOLEN - FROZEN) / CR:.2f} crore"], size=34)
    v.image("Why the limit per transfer is not enough. A cap on the whole channel works better. If the vendor could send only twenty lakh a day, "
            "the seventh transfer would trip the alarm, and the loss would stop near twenty lakh instead of three point six crore. That is an illustration, not what the bank used.",
            "Per-Transfer vs Per-Channel Limits", graph(out), box=(140, 210, 1640))
    v.focus("How banks defend against this. Least privilege: the vendor can do only what it must. Velocity limits: cap money and count per hour on each channel. "
            "Anomaly checks with a kill switch, so the channel stops in seconds, not minutes. And a second approval for bulk transfers.", "The Defences", [
        (cimg(out, "c0", stage="defend"), "!Least privilege for every vendor"),
        (cimg(out, "c1", stage="defend"), "Velocity limit per channel (₹ and count)"),
        (cimg(out, "c2", stage="defend"), "Anomaly detection + instant kill switch"),
        (cimg(out, "d1", stage="defend"), "!Second approval for bulk payouts")])
    v.reveal("Now the part about you. Mule accounts are real people's accounts. If anyone offers you money to use your bank account or U P I for their transfers, say no. "
             "That account gets frozen and police come to you. If you lose money, call one nine three zero at once.", "Don't Become a Mule", [
        "!'Rent your account for ₹5,000' = mule account", "Frozen accounts, police case — the holder is answerable",
        "Never share net-banking, UPI PIN or SIM with anyone", "!Lost money? Call 1930 / cybercrime.gov.in immediately"], size=34)
    v.reveal("Myths versus facts. Myth: I M P S or U P I was hacked. Fact: the reported entry point was a vendor's system. Myth: frozen means fully refunded. Fact: about nineteen percent so far. "
             "Myth: limits per transfer stop big thefts. Fact: you need limits per channel.", "Myths vs Facts", [
        "Myth: IMPS itself was hacked → Fact: a vendor system was the entry point", f"Myth: police froze it all → Fact: ≈ {FROZEN_PCT:.0f} % frozen so far",
        "!Myth: ₹5 lakh limit is enough → Fact: 110 × ₹3.3 lakh still adds up"], size=31)
    v.reveal("Quick quiz. Who runs I M P S? N P C I. What is a third party risk? When a trusted vendor's weakness becomes yours. Average transfer here? About three point three lakh. "
             "What is a mule account? An account used to receive and move stolen money.", "Quick Quiz", [
        "Q1. Who runs IMPS? → NPCI", "Q2. Third-party risk? → a vendor's weakness becomes the bank's",
        "Q3. Average transfer? → ≈ ₹3.3 lakh", "!Q4. Mule account? → receives and moves stolen money"], size=34)
    v.outro("If you want to understand the tech behind the headlines that touch your money, subscribe, there is a new explainer every day. "
            "Next up: why Rajasthan switched off more than a hundred government websites, and how ransomware actually works. The link is on screen.",
            "Ransomware Explained", "Why Rajasthan pulled 100+ websites offline")


# ---------- Short
def short(v, out):
    v.free("Three point six three crore rupees left a bank in one hundred and ten transfers, without anyone guessing a password.", [
        Frame(texts=[T("₹3.63 crore", 540, 330, 130, "red", "mm"), T("110 transfers", 540, 480, 100, "fg", "mm")],
              image=(cimg(out, stage="attack", label=False), 20, 760, 1040))])
    v.focus("Hackers took over a vendor's computer that the bank trusted. Its orders looked real, I M P S moved the money in seconds, and mule accounts cashed out.",
            None, [(cimg(out, "b1", zoom=True, label=False, stage="attack"), "!Vendor hacked"),
                   (cimg(out, "b2", zoom=True, label=False, stage="attack"), "!Bank trusts it"),
                   (cimg(out, "b4", zoom=True, label=False, stage="attack"), "!Mule accounts")], size=52)
    v.free("About three point three lakh each, all under the limit. Never rent out your account. Full video and free PDF on the channel. Three point six three crore.", [
        Frame(texts=[T("≈ ₹3.3 lakh each", 540, 600, 96, "acc", "mm"), T("all under the", 540, 760, 80, "fg", "mm"),
                     T("₹5 lakh limit", 540, 900, 110, "red", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "The news"), ("p", "On 19 December 2026, Jio Payments Bank recorded 110 unauthorised IMPS transfers worth about ₹3.63 crore. "
                                 "Reports (Times of India via Inc42; The420 via Digit) say hackers compromised the computer system of a third-party software company that handled transactions "
                                 "for the bank's business-correspondent agents, and moved money from the bank's virtual accounts to several beneficiary accounts, including suspected mule accounts. "
                                 "The bank's fraud-risk team tried to stop the transfers, which continued until the compromised system was shut down. "
                                 "The bank's nodal officer complained to the Navi Mumbai cyber police on 24 December; about ₹68 lakh has been frozen. Reports do not mention losses from customers' own accounts."),
        ("h", "How IMPS works"), ("bullets", ["IMPS (Immediate Payment Service) is NPCI's 24×7 instant interbank transfer system.",
                                             "Sender's bank authenticates the order and debits the account; the NPCI switch routes it; the beneficiary bank credits it within seconds.",
                                             "Every transfer has a unique reference number; the per-transaction limit is ₹5 lakh.",
                                             "Once credited, money cannot simply be pulled back: recovery depends on freezing it before it is withdrawn."]),
        ("image", cimg(out, light=True), 165, "Normal IMPS flow"),
        ("h", "How the attack worked"), ("p", "The bank's systems accept transfer orders from the vendor's system because that is the vendor's job. "
                                              "Once attackers controlled that system, their orders arrived through a trusted channel and looked legitimate. IMPS was not broken; it carried the orders it received. "
                                              "This is third-party (supply-chain) risk: a trusted partner's weakness becomes yours."),
        ("image", cimg(out, light=True, stage="attack"), 165, "Attack path and response"),
        ("h", "The numbers"), ("bullets", [f"Average transfer: ₹3.63 crore ÷ 110 ≈ ₹{AVG / LAKH:.2f} lakh, below the ₹5 lakh IMPS limit, so no single transfer broke a limit.",
                                          f"Frozen so far: ₹68 lakh ÷ ₹363 lakh = {FROZEN_PCT:.1f} %; not yet recovered ≈ ₹{(STOLEN - FROZEN) / CR:.2f} crore.",
                                          f"Illustration: a ₹20 lakh per-day cap on the vendor's channel would trip on transfer {FLAG_AT}, limiting the loss to ≈ ₹{LOSS_CAPPED / LAKH:.0f} lakh ({CAP_PCT:.1f} % of the actual amount)."]),
        ("image", graph(out, light=True), 160),
        ("h", "Defences"), ("bullets", ["Least privilege: each vendor account can do only what its job needs (no bulk outward transfers it never makes).",
                                       "Velocity limits per channel: caps on amount and number of transfers per hour/day, not just per transfer.",
                                       "Real-time anomaly detection with a kill switch that stops a channel in seconds.",
                                       "Maker-checker (second approval) for bulk or unusual payouts; strong authentication and monitoring of vendor machines."]),
        ("h", "For students: never become a money mule"), ("bullets", ["An offer of money to 'use' or 'rent' your bank account or UPI is a mule-account offer: refuse it.",
                                                                    "Mule accounts get frozen and the account holder has to answer to the police.",
                                                                    "Never share net-banking passwords, UPI PIN, OTPs or your SIM.",
                                                                    "If you lose money to fraud, call 1930 or report at cybercrime.gov.in immediately: speed decides what can be frozen."]),
        ("h", "Quick quiz"), ("qa", [("Who operates IMPS?", "NPCI (National Payments Corporation of India)."),
                                    ("What is third-party risk?", "Risk that a trusted vendor's weakness lets attackers into your systems."),
                                    ("Why did per-transfer limits not stop this?", f"Each transfer averaged ≈ ₹{AVG / LAKH:.1f} lakh, below the ₹5 lakh limit."),
                                    ("What is a mule account?", "An account used to receive and move stolen money, often rented from someone else."),
                                    ("Which control limits total loss from one channel?", "A velocity limit (amount/count per time window) with a kill switch.")]),
    ]
