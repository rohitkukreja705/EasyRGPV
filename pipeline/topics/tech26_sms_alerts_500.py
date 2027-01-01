"""Trending Tech 26 [IT]: No SMS for payments up to ₹500 from 1 Jan 2027 — how a bank transaction alert reaches your phone.
RBI (Commercial Banks – Responsible Business Conduct) Third Amendment Directions, 2026 (24 Jun 2026): SMS no longer required for electronic
transactions ≤ ₹500, still mandatory above; email continues if registered; UPI limits & charges unchanged (Business Today 22 Dec, Telangana Today 30 Dec 2026).
Tech: CBS debit → alert engine rule → SMS (aggregator → DLT-registered header/template → telecom SMSC) | push (FCM/APNs) | email.
Illustration: 20 × ₹499 = ₹9,980 with possibly no SMS; RBI compensation min(85 %, ₹25,000) needs reporting within 5 calendar days."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Tech26_No_SMS_Under_500",
    tag="TRENDING TECH  •  26  •  NO SMS UNDER ₹500: HOW BANK ALERTS WORK",
    stag="TRENDING TECH • IT",
    pdf_title="Trending Tech 26: No SMS for Payments up to ₹500 — How Bank Transaction Alerts Work & How to Still Catch Fraud",
    pdf_sub="EasyRGPV • Trending Tech (IT) • Theory notes",
)

# ---------- data (rule facts from the sources; the rest are worked illustrations)
LIMIT, REPORT_DAYS, COMP_CAP, COMP_PCT, COMP_MAX_LOSS = 500, 5, 25000, 0.85, 50000
def sms_required(amount): return amount > LIMIT
def compensation(loss): return min(COMP_PCT * loss, COMP_CAP) if loss <= COMP_MAX_LOSS else 0


N_DEBITS, DEBIT = 20, 499
DRAIN = N_DEBITS * DEBIT                         # ₹9,980 in small debits, none needing an SMS
COMP = compensation(DRAIN)                       # ₹8,483
DAILY_SMALL = 3                                  # e.g. chai, auto, snacks
MONTH_SMALL = DAILY_SMALL * 30
PAYMENTS = [("Chai", 20), ("Auto", 60), ("Mess bill", 500), ("Recharge", 349), ("Hostel fee", 12000), ("Unknown debit", 499)]
ROWS = [[n, f"₹{a:,}", "Yes" if sms_required(a) else "Bank's choice", "Yes (if registered)", "Yes"] for n, a in PAYMENTS]


def selfcheck():
    assert not sms_required(500) and sms_required(501) and not sms_required(499)      # "₹500 or less" → optional
    assert DRAIN == 9980 and not any(sms_required(DEBIT) for _ in range(N_DEBITS))
    assert abs(COMP - 8483) < 0.01 and compensation(40000) == 25000 and compensation(60000) == 0
    assert MONTH_SMALL == 90
    assert [r[2] for r in ROWS] == ["Bank's choice", "Bank's choice", "Bank's choice", "Bank's choice", "Yes", "Bank's choice"]


# ---------- diagrams
SPOTS = {"n_rule": (550, 190, 150), "n_email": (880, 400, 130), "pay": (120, 130, 90), "cbs": (360, 130, 90), "engine": (620, 130, 100),
         "sms": (900, 80, 110), "push": (900, 250, 110), "mail": (900, 420, 110), "dlt": (560, 400, 160),
         "d_no": (300, 330, 140), "d_yes": (820, 330, 140), "k_app": (190, 250, 110), "k_mail": (550, 250, 110), "k_1930": (910, 250, 110)}


def draw(sc, stage="path", label=True):
    if stage == "news":
        sc.text(550, 60, "RBI directions (24 Jun 2026) • in force from 1 Jan 2027", 22, "acc", "mm", "Bold")
        sc.box(300, 120, 500, 140, "SMS for ≤ ₹500: not required", color="red", sub="bank can still choose to send")
        sc.box(60, 330, 440, 130, "SMS for > ₹500: still mandatory", color="grn")
        sc.box(640, 330, 440, 130, "Email alerts continue", color="grn", sub="if your email is registered")
        if label: sc.text(30, 545, "UPI limits and charges are NOT changed • every payment still needs your UPI PIN", 17, "fg")
    elif stage == "path":
        for x, (t, s, c) in zip((40, 280, 530), [("You pay ₹60", "UPI app + PIN", "fg"), ("Bank core", "debits account", "acc"), ("Alert engine", "rule: > ₹500?", "acc")]):
            sc.box(x, 90, 180 if x < 530 else 190, 90, t, sub=s, color=c)
        sc.arrow((220, 135), (280, 135)); sc.arrow((460, 135), (530, 135))
        for y, (t, s, c) in zip((40, 210, 380), [("SMS", "telecom network", "red"), ("Push", "FCM / APNs → app", "grn"), ("Email", "mail server", "grn")]):
            sc.box(800, y, 200, 80, t, sub=s, color=c)
        sc.arrow((720, 120), (800, 80), "red"); sc.arrow((720, 150), (800, 250), "grn"); sc.arrow((680, 180), (800, 420), "grn")
        sc.box(300, 350, 460, 100, "SMS route", sub="aggregator → DLT check → SMSC → SIM", color="mut")
        if label: sc.text(30, 545, "The alert is sent AFTER the debit: switching SMS off never stops a payment", 17, "acc")
    elif stage == "rule":
        sc.box(380, 60, 340, 100, "Debit amount", sub="any electronic payment", color="acc")
        sc.box(80, 280, 440, 110, "≤ ₹500", sub="SMS: bank's choice", color="red")
        sc.box(580, 280, 440, 110, "> ₹500", sub="SMS mandatory", color="grn")
        sc.arrow((480, 160), (300, 280), "red"); sc.arrow((620, 160), (800, 280), "grn")
        if label: sc.text(30, 545, "₹500 itself counts as small: 'up to ₹500' → SMS not required", 17, "fg")
    else:
        for x, (t, s, c) in zip((60, 420, 780), [("App alerts ON", "bank + UPI app push", "grn"), ("Email registered", "alerts for every amount", "grn"),
                                                 ("Report fast: 1930", f"report in ≤ {REPORT_DAYS} days", "red")]):
            sc.box(x, 200, 260, 110, t, sub=s, color=c)
        sc.text(550, 110, "Three habits that replace the small-payment SMS", 22, "acc", "mm", "Bold")
        sc.text(550, 400, "Check UPI history every night • never enter your PIN to 'receive' money", 18, "fg", "mm")
        if label: sc.text(30, 545, "You can't report what you never noticed: the 5-day window starts with noticing", 17, "acc")


def cimg(out, stage, hl=None, zoom=False, light=False, label=True):
    return schem.render(draw, f"{out}/circ_{stage}_{hl}_{int(zoom)}_{int(light)}_{int(label)}.png", SPOTS, hl=hl, zoom=zoom, light=light, label=label, stage=stage)


def graph(out, light=False, size=(11, 5)):
    p = MPL_LIGHT if light else MPL_DARK
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    n = np.arange(0, N_DEBITS + 1)
    ax.step(n, n * DEBIT, where="post", color=p["red"], lw=2.6, label=f"Money gone (₹{DEBIT} each)")
    ax.plot(n, np.zeros_like(n), color=p["line"], lw=2.6, label="SMS alerts required by the rule")
    ax.axhline(COMP_CAP, color=p["acc"], ls="--", lw=1.3); ax.text(0.5, COMP_CAP - 1800, "RBI relief cap ₹25,000", color=p["acc"], fontsize=12)
    ax.text(N_DEBITS - 0.2, DRAIN + 600, f"₹{DRAIN:,}", color=p["red"], fontsize=14, ha="right", weight="bold")
    ax.set_xlabel("Number of small unauthorised debits (illustration)"); ax.set_ylabel("₹"); ax.set_ylim(-1000, 27000)
    ax.legend(facecolor=p["bg"], labelcolor=p["fg"], edgecolor=p["fg"], loc="center left")
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


# ---------- long video
def long(v, out):
    v.free("Pay four ninety nine rupees from the first of January and your bank may not send an S M S at all. "
           "By the end you'll know how a bank alert actually reaches your phone, why this small change matters for fraud, and three habits that keep you safe.", [
        Frame(texts=[T("₹499 paid", 70, 200, 76, "fg"), T("SMS: maybe none", 70, 320, 60, "red")], image=(cimg(out, "news", label=False), 820, 300, 1060)),
        Frame(texts=[T("From 1 Jan 2027", 70, 200, 76, "acc"), T("RBI rule on bank alerts", 70, 320, 44, "mut")], image=(cimg(out, "news", "n_rule", label=False), 820, 300, 1060), weight=1.2)])
    v.focus("The news. Under R B I directions issued in June, from the first of January 2027 banks no longer have to send an S M S for electronic transactions of five hundred rupees or less. "
            "Above five hundred, S M S stays mandatory. Email alerts continue if you have registered an email.", "The News: RBI's ₹500 SMS Rule", [
        (cimg(out, "news", "n_rule"), "!≤ ₹500: SMS not required (bank's choice)"),
        (cimg(out, "news", "n_email"), "> ₹500: SMS mandatory • email continues if registered"),
        (cimg(out, "news"), "!UPI limits and charges: unchanged")])
    v.focus("So how does an alert reach you? You pay with your U P I PIN, your bank's core system debits the account, and only then an alert engine decides which messages to send. "
            "S M S goes through a telecom network, push notifications through Google or Apple servers to your app, and email through a mail server.", "How a Bank Alert Travels", [
        (cimg(out, "path", "pay"), "Payment first: UPI app + your PIN"),
        (cimg(out, "path", "cbs"), "Core banking system debits the account"),
        (cimg(out, "path", "engine"), "!Alert engine applies rules (amount > ₹500?)"),
        (cimg(out, "path", "sms"), "SMS → telecom network → your SIM"),
        (cimg(out, "path", "push"), "!Push → Firebase / Apple push → bank app")])
    v.focus("The S M S route has extra steps. The bank hands the message to an S M S aggregator, the telecom system checks that the sender header and message template are registered, "
            "and then the operator's message centre delivers it to your SIM. Every step costs money for every message, which is why small payments were an easy place to cut.", "Inside the SMS Route", [
        (cimg(out, "path", "dlt"), "!Aggregator → registered header + template check → SMSC → SIM"),
        (cimg(out, "path", "sms"), "Real bank SMS use registered sender headers, not a 10-digit number")])
    v.focus("Here is the rule as a decision. Is the debit more than five hundred rupees? Then S M S is mandatory. Five hundred or less, including exactly five hundred, "
            "and it is the bank's choice. Either way, the payment still needs your PIN and still shows in your app history.", "The Rule as a Decision", [
        (cimg(out, "rule", "d_no"), "!≤ ₹500 → SMS optional, email + app history stay"),
        (cimg(out, "rule", "d_yes"), "> ₹500 → SMS mandatory")])
    v.table("Let's sort a student's week. Chai, auto, even a five hundred rupee mess bill and a three forty nine rupee recharge may come with no S M S. "
            "A twelve thousand rupee hostel fee always gets one. And a four ninety nine rupee debit you never made? Also no S M S guaranteed.",
            "Which Payments Still Get an SMS?", ["Payment", "Amount", "SMS", "Email", "App history"], ROWS,
            foot="Rule: SMS required only above ₹500 • banks may still send SMS for smaller amounts", size=30)
    v.image("Why does this matter? Imagine a thief with access to your account making twenty debits of four ninety nine. That's nine thousand nine hundred eighty rupees, "
            "and the rule requires zero S M S. This is an illustration, not a reported case, but small debits are exactly the ones nobody notices.", "The Risk: Small Debits, No SMS (illustration)", graph(out), box=(140, 200, 1640))
    v.reveal("Noticing fast is also money. Under R B I's new fraud relief, losses up to fifty thousand rupees can get eighty five percent back, at most twenty five thousand, "
             "but only if you report to your bank and to nineteen thirty within five calendar days. For our nine nine eight zero example, that is eight thousand four hundred eighty three rupees.",
             "Why Noticing Fast Matters", [
        f"Relief = min(85 % × loss, ₹25,000) for losses ≤ ₹50,000", f"!Report to bank + 1930 within {REPORT_DAYS} calendar days",
        f"Example: 85 % × ₹{DRAIN:,} = ₹{COMP:,.0f}", "Once in a lifetime • applies even if an OTP was shared",
        "!No alert → late noticing → window can close"], size=33)
    v.reveal("Myths and facts. Myth: payments under five hundred no longer need a PIN. False, nothing about authentication changed. Myth: U P I limits changed. Also false. "
             "Myth: all banks stop S M S on day one. False, each bank sets its own policy and dates. Fact: email and app history still record every rupee.", "Myths vs Facts", [
        "✗ 'Small payments skip the UPI PIN' → PIN still required", "✗ 'UPI limits / charges changed' → unchanged",
        "✗ 'Every bank stops SMS on 1 Jan' → each bank decides", "!✓ Email (if registered) + app history record every payment"], size=33)
    v.focus("Three habits replace that missing S M S. Turn on app notifications in your bank and U P I apps. Register your email with the bank. "
            "And if you see a debit you didn't make, call nineteen thirty and your bank the same day.", "Stay Safe: 3 Habits", [
        (cimg(out, "safety", "k_app"), "!Bank + UPI app push alerts ON"),
        (cimg(out, "safety", "k_mail"), "Email registered → alerts for every amount"),
        (cimg(out, "safety", "k_1930"), "!Unknown debit → 1930 + bank, same day")])
    v.free("Quick quiz. You pay exactly five hundred rupees. Is an S M S mandatory? Think for a second. No. The rule covers five hundred or less, so it's the bank's choice.", [
        Frame(texts=[T("Quiz", 70, 180, 60, "acc"), T("Pay exactly ₹500.", 70, 300, 70, "fg"), T("Is an SMS mandatory?", 70, 400, 70, "fg")]),
        Frame(texts=[T("Quiz", 70, 180, 60, "acc"), T("Pay exactly ₹500.", 70, 300, 70, "fg"), T("No → '₹500 or less' = bank's choice", 70, 420, 62, "grn")], weight=1.3)])
    v.outro("If you want every money rule explained before it hits your account, subscribe, there's a new one every day. "
            "Next up: the government told officials not to put sensitive files into unapproved AI, so where does your prompt actually go? The link is on screen.",
            "Where Does Your AI Prompt Go?", "cloud AI vs a model you host yourself")


# ---------- Short
def short(v, out):
    v.free("Four ninety nine rupees gone, and no S M S. From January, that's allowed.", [
        Frame(texts=[T("₹499", 540, 330, 170, "red", "mm"), T("NO SMS", 540, 480, 90, "fg", "mm")],
              image=(cimg(out, "news", label=False), 20, 760, 1040))])
    v.focus("R B I says banks don't have to send an S M S for payments up to five hundred rupees. Above that, they still must. Email continues if you registered one.",
            None, [(cimg(out, "rule", "d_no", zoom=True, label=False), "!≤ ₹500 → SMS optional"),
                   (cimg(out, "rule", "d_yes", zoom=True, label=False), "!> ₹500 → SMS must")], size=52)
    v.free("Turn on app alerts and check your U P I history. Full video and free PDF on the channel, subscribe. Four ninety nine gone, no S M S…", [
        Frame(texts=[T("App alerts ON", 540, 620, 100, "grn", "mm"), T("check history daily", 540, 800, 70, "fg", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "The News"), ("p", "Under the Reserve Bank of India (Commercial Banks – Responsible Business Conduct) Third Amendment Directions, 2026, issued on 24 June 2026, "
                                 f"banks are no longer required, from 1 January 2027, to send SMS alerts for electronic transactions of ₹{LIMIT} or less. SMS alerts remain mandatory above ₹{LIMIT}, "
                                 "and email alerts must continue for customers who have registered an email address. UPI limits and charges are unchanged. "
                                 "Banks set their own policy and dates for smaller amounts (Business Today, 22 Dec 2026; Telangana Today, 30 Dec 2026)."),
        ("image", cimg(out, "news", light=True), 160, None),
        ("h", "How a Transaction Alert Works"), ("p", "A payment and its alert are separate events. The customer authorises a UPI payment with the UPI PIN; the bank's core banking system (CBS) "
                                                     "debits the account. An alert engine then reads the transaction and applies rules (channel, amount, customer preferences) to decide which "
                                                     "messages to generate. SMS goes from the bank to an SMS aggregator, through the telecom operators' registration check of the sender header and "
                                                     "message template (TRAI's DLT system), to the operator's SMS centre (SMSC) and the customer's SIM. Push notifications travel via Google's "
                                                     "Firebase Cloud Messaging or Apple's Push Notification service to the bank or UPI app. Email goes through the bank's mail servers. "
                                                     "Each SMS is a paid message per transaction, so small, frequent payments generate most of the volume."),
        ("image", cimg(out, "path", light=True), 165, None),
        ("h", "The Rule"), ("image", cimg(out, "rule", light=True), 150, None),
        ("table", "Which payments still get an SMS?", ["Payment", "Amount", "SMS", "Email", "App history"], ROWS, None,
         "SMS is required only above ₹500; a bank may still choose to send SMS for smaller amounts. Email applies if registered."),
        ("h", "Why It Matters: Small Debits (illustration)"), ("p", f"An illustration, not a reported case: {N_DEBITS} unauthorised debits of ₹{DEBIT} each = ₹{DRAIN:,}, and the rule requires no SMS for any of them. "
                                                                  f"Under RBI's digital-fraud relief (from 1 Jan 2027), gross losses up to ₹{COMP_MAX_LOSS:,} can get min(85 % of net loss, ₹{COMP_CAP:,}), "
                                                                  f"once in a lifetime, if reported to the bank and via 1930 / cybercrime.gov.in within {REPORT_DAYS} calendar days. "
                                                                  f"For ₹{DRAIN:,}: 0.85 × {DRAIN:,} = ₹{COMP:,.0f}. Late noticing can cost the whole amount."),
        ("image", graph(out, light=True), 160),
        ("h", "Calculations"), ("bullets", [f"SMS required ⇔ amount &gt; ₹{LIMIT}: ₹500 → not required, ₹501 → required",
                                           f"{N_DEBITS} × ₹{DEBIT} = ₹{DRAIN:,}", f"Relief = min(0.85 × {DRAIN:,}, 25,000) = ₹{COMP:,.0f}",
                                           f"Loss ₹40,000 → min(34,000, 25,000) = ₹25,000; loss &gt; ₹50,000 → not covered by this relief",
                                           f"{DAILY_SMALL} small payments a day ≈ {MONTH_SMALL} a month that may arrive without SMS"]),
        ("h", "Myths vs Facts"), ("bullets", ["Myth: small payments no longer need the UPI PIN. Fact: authentication is unchanged.",
                                             "Myth: UPI limits or charges changed. Fact: unchanged.", "Myth: every bank stopped SMS on 1 Jan. Fact: each bank sets its own policy and dates.",
                                             "Fact: email (if registered) and app history still record every payment."]),
        ("h", "How to Stay Safe"), ("bullets", ["Turn on push notifications in your bank and UPI apps.", "Register and verify your email with the bank.",
                                               "Check UPI history every night; look for small debits you did not make.",
                                               "Report any unauthorised debit to your bank and 1930 the same day.", "Never enter your UPI PIN to 'receive' money."]),
        ("h", "Quick Quiz"), ("qa", [("You pay exactly ₹500. Is an SMS mandatory?", "No. The rule covers ₹500 or less, so it is the bank's choice."),
                                    ("Does turning off SMS stop a payment?", "No. The alert is a separate message generated after the debit."),
                                    ("Which channel must continue for every amount if registered?", "Email."),
                                    ("Within how many days must fraud be reported for RBI relief?", f"{REPORT_DAYS} calendar days, to the bank and via 1930.")]),
        ("h", "Sources"), ("bullets", ["Business Today, \"Making small UPI payments? Your bank may stop sending SMS alerts from January, here's why\", 22 Dec 2026",
                                      "Telangana Today, \"From Rs 25,000 fraud compensation to WhatsApp SIM rule: What changes from Jan 1\", 30 Dec 2026"]),
    ]
