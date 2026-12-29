"""Trending Tech 21 [CSE]: Rajasthan takes 100+ government websites offline over a suspected ransomware attack (24 Dec 2026) — how ransomware works (foothold → spread → encrypt with AES + RSA key wrap), why shutting down fast helps, and 3-2-1 backups."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Tech21_Ransomware_Rajasthan",
    tag="TRENDING TECH  •  21  •  CSE  •  RANSOMWARE",
    stag="TRENDING TECH • 21",
    pdf_title="Trending Tech 21: Why Rajasthan Switched Off 100+ Government Websites — How Ransomware Works and How Backups Beat It",
    pdf_sub="EasyRGPV • Trending Tech (CSE) • Explainer notes",
)

# ---------- facts (Outlook India/PTI 25 Dec 2026; YourStory 26 Dec 2026; The420 26 Dec 2026)
SITES, DEPTS = 100, 58                    # "more than 100" websites, 58 departments
# ---------- maths
YEAR = 365.25 * 24 * 3600
GUESS = 1e12                              # a very fast attacker: a trillion keys per second
YEARS_128 = 2 ** 128 / GUESS / YEAR
UNIVERSE = 13.8e9
TIMES_UNIVERSE = YEARS_128 / UNIVERSE
DOUBLE_MIN = 10                           # illustration: infected machines double every 10 min
def infected(t, stop=None):
    t = np.asarray(t, float); tt = np.minimum(t, stop) if stop is not None else t
    return 2 ** (tt / DOUBLE_MIN)
AT_60, AT_STOP30 = infected(60), infected(60, stop=30)
COPIES = [("Laptop (original)", "copy 1"), ("Pen drive / external disk, unplugged", "copy 2, other media"), ("Cloud folder with version history", "copy 3, off-site")]


def selfcheck():
    assert 1.0e19 < YEARS_128 < 1.1e19 and 7e8 < TIMES_UNIVERSE < 8e8
    assert AT_60 == 64 and AT_STOP30 == 8                     # 1 → 64 in an hour; stopped at 30 min → 8
    assert len(COPIES) == 3


# ---------- block diagram
SPOTS = {"b0": (110, 90, 105), "b1": (330, 90, 105), "b2": (550, 90, 105), "b3": (770, 90, 105), "b4": (990, 90, 105),
         "c0": (220, 280, 110), "c1": (550, 280, 110), "c2": (880, 280, 110), "key": (550, 450, 120)}
X0 = (10, 230, 450, 670, 890); W = 200


def draw(sc, stage="attack", label=True):
    r = "red"
    top = [("Way in", "phish / unpatched", r), ("Foothold", "one server", r), ("Spread", "to other servers", r),
           ("Encrypt", "files locked", r), ("Ransom note", "pay for the key", r)]
    for x, (t, sub, c) in zip(X0, top): sc.box(x, 40, W, 100, t, sub=sub, color=c if stage != "defend" else "mut")
    for x in X0[1:]: sc.arrow((x - 20, 90), (x, 90), r if stage != "defend" else "mut")
    if stage == "attack":
        sc.box(330, 230, 440, 100, "File key (AES)", sub="fast, locks each file", color="acc")
        sc.box(330, 400, 440, 100, "Attacker's public key (RSA)", sub="locks the file key", color="red")
        sc.arrow((550, 330), (550, 400), "acc")
        sc.text(790, 435, "only the attacker's", 15, "mut", "lm"); sc.text(790, 465, "private key unlocks it", 15, "mut", "lm")
    elif stage == "contain":
        for x, (t, sub) in zip((110, 440, 770), [("Spot it early", "data-centre team"), ("Pull the plug", "100+ sites offline"), ("Check + restore", "site by site")]):
            sc.box(x, 230, 220, 100, t, sub=sub, color="acc")
        sc.arrow((330, 280), (440, 280), "acc"); sc.arrow((660, 280), (770, 280), "acc")
        sc.text(550, 420, "Minister: 'No data was stolen' • e-Mitra kept working", 19, "grn", "mm", "Bold")
    else:
        for x, (t, sub) in zip((110, 440, 770), [("Patch fast", "close the way in"), ("Split networks", "stop the spread"), ("3-2-1 backups", "1 copy offline")]):
            sc.box(x, 230, 220, 100, t, sub=sub, color="acc")
        sc.box(440, 400, 220, 100, "MFA", sub="password not enough", color="acc")
    if label:
        msg = {"attack": "Ransomware: get in, spread, encrypt, then demand money for the key",
               "contain": "Switching off fast stops the spread: annoying for a few days, far better than losing data",
               "defend": "Patch + separate + back up offline: then a ransom note is just a restore job"}[stage]
        sc.text(30, 535, msg, 17, "red" if stage == "attack" else "acc")


def cimg(out, hl=None, zoom=False, light=False, label=True, stage="attack"):
    tag = f"{hl}_{int(zoom)}_{int(light)}_{int(label)}_{stage}"
    return schem.render(draw, f"{out}/circ_{tag}.png", SPOTS, hl=hl, zoom=zoom, light=light, label=label, stage=stage)


def graph(out, light=False, size=(11, 5)):
    p = MPL_LIGHT if light else MPL_DARK
    t = np.linspace(0, 60, 300)
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    ax.plot(t, infected(t), color=p["red"], lw=3, label="left running: doubles every 10 min")
    ax.plot(t, infected(t, stop=30), color=p["acc"], lw=3, label="systems shut down at 30 min")
    ax.axvline(30, color=p["fg"], lw=1.2, ls=":")
    ax.text(61, AT_60, f"{AT_60:.0f}", color=p["red"], fontsize=14, va="center"); ax.text(61, AT_STOP30, f"{AT_STOP30:.0f}", color=p["acc"], fontsize=14, va="center")
    ax.set_xlim(0, 66); ax.set_ylim(0, 70)
    ax.set_xlabel("Minutes after the first server is infected (illustration)"); ax.set_ylabel("Infected servers")
    ax.legend(facecolor=p["bg"], labelcolor=p["fg"], edgecolor=p["fg"], loc="upper left")
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


# ---------- long video
def long(v, out):
    v.free("On Christmas Eve, Rajasthan switched off more than a hundred of its own government websites, on purpose. "
           "By the end you will know why that was the smart move, how ransomware locks files so well that no one can guess the key, and the one backup habit that beats it.", [
        Frame(texts=[T("100+ govt websites", 70, 190, 64, "red"), T("switched OFF", 70, 290, 64, "fg")], image=(cimg(out, stage="contain"), 820, 320, 1060)),
        Frame(texts=[T("on purpose", 70, 190, 64, "acc"), T("…and that was smart", 70, 290, 52, "mut")], image=(cimg(out), 820, 320, 1060), weight=1.2)])
    v.reveal("The news. On twenty fourth December, the security team at Rajasthan's Bhamashah State Data Centre spotted signs of a suspected ransomware attack and shut systems down. "
             "More than a hundred websites across fifty eight departments went offline, including property registration. The minister said no data was stolen.",
             "What Happened (24 Dec 2026)", [
        "!Suspected ransomware → systems shut down at the state data centre", f"{SITES}+ websites offline • {DEPTS} departments",
        "Property registration (e-Panjiyan) hit • e-Mitra kept working", "Minister: an unsuccessful attempt, 'no data was stolen'",
        "!Linked to a global wave on Microsoft-based platforms • restored in phases"], size=32)
    v.focus("How ransomware works. First a way in, usually a phishing email or an unpatched server. Then a foothold on one machine. "
            "Then it spreads quietly to other servers. Only then does it encrypt the files and leave a note asking for money.", "The Ransomware Chain", [
        (cimg(out, "b0"), "!Way in: phishing email or an unpatched flaw"),
        (cimg(out, "b2"), "Spreads to other servers using stolen passwords"),
        (cimg(out, "b3"), "Encrypts files: they become random-looking bytes"),
        (cimg(out, "b4"), "!Ransom note: pay for the key")])
    v.focus("Why can't you just crack it? Each file is locked with a fast A E S key. That key is then locked with the attacker's R S A public key. "
            "Only the attacker's private key can open it, and it never touches your computer.", "Two Locks", [
        (cimg(out, "c1"), "!AES file key: fast enough to lock thousands of files"),
        (cimg(out, "key"), "RSA public key locks the AES key"),
        (cimg(out, "key"), "!Private key stays with the attacker")])
    v.reveal("Some maths. A one hundred and twenty eight bit key has two to the power one twenty eight possibilities. Even at a trillion guesses per second, "
             "trying them all takes about ten to the power nineteen years, around seven hundred and eighty million times the age of the universe.", "Why Guessing Fails", [
        "!AES-128: 2¹²⁸ ≈ 3.4 × 10³⁸ keys", "At 10¹² guesses per second…",
        f"!≈ {YEARS_128:.2e} years".replace("e+19", " × 10¹⁹"), f"≈ {TIMES_UNIVERSE / 1e6:.0f} million × the age of the universe"], size=36)
    v.image("Why pull the plug? Ransomware spreads before it strikes. In this illustration, infected servers double every ten minutes, so one becomes sixty four in an hour. "
            "Shutting down at thirty minutes stops it at eight. A few days offline is far cheaper than every file locked.", "Speed of Spread", graph(out), box=(140, 210, 1640))
    v.focus("That is exactly the containment playbook. Spot it early, switch systems off so it cannot spread, then check every site before bringing it back, one by one. "
            "That is why the portals came back in phases instead of all at once.", "Contain, Check, Restore", [
        (cimg(out, "c0", stage="contain"), "!Spot the warning signs early"),
        (cimg(out, "c1", stage="contain"), "Pull the plug: stop the spread"),
        (cimg(out, "c2", stage="contain"), "!Security-check each site, then restore")])
    v.focus("How to beat it. Patch quickly to close the way in. Separate networks so one infected server cannot reach the rest. "
            "Multi factor login so a stolen password is not enough. And keep backups, with one copy offline where ransomware cannot reach.", "The Defences", [
        (cimg(out, "c0", stage="defend"), "!Patch fast: most ransomware uses known flaws"),
        (cimg(out, "c1", stage="defend"), "Separate networks: contain the spread"),
        (cimg(out, "key", stage="defend"), "MFA: a password alone is not enough"),
        (cimg(out, "c2", stage="defend"), "!3-2-1 backups, one copy offline")])
    v.table("Your own three two one backup, for your project files. Three copies, on two kinds of media, with one away from your laptop. "
            "A pen drive you unplug after copying is the offline copy ransomware cannot touch.", "3-2-1 Backup for Students", ["Copy", "Where", "Why"],
            [[f"{i + 1}", w, why] for i, (w, why) in enumerate(COPIES)], foot="Unplug the backup drive after copying: ransomware encrypts every drive it can see", size=30)
    v.reveal("Myths versus facts. Myth: shutting websites down means the hackers won. Fact: it was containment. Myth: you can guess the key. Fact: ten to the nineteen years. "
             "Myth: paying gets your data back. Fact: there is no guarantee, and backups are the real fix.", "Myths vs Facts", [
        "Myth: sites offline = hackers won → Fact: planned containment", "Myth: crack the key → Fact: ≈ 10¹⁹ years",
        "!Myth: pay and you're safe → Fact: no guarantee; backups are the fix", "Myth: only big offices → Fact: laptops get hit too"], size=31)
    v.reveal("Quick quiz. What is ransomware? Malware that encrypts files and demands payment. Why A E S plus R S A? A E S is fast, R S A keeps the key with the attacker. "
             "What is three two one? Three copies, two media, one off site.", "Quick Quiz", [
        "Q1. Ransomware? → encrypts files, demands payment", "Q2. Why AES + RSA? → AES fast, RSA keeps the key",
        "Q3. Why shut down? → stop the spread", "!Q4. 3-2-1? → 3 copies, 2 media, 1 off-site"], size=34)
    v.outro("If you want to understand the cyber news before your friends do, subscribe, there is a new explainer every day. "
            "Next up: a smart doorbell with an L E D, a buzzer and a ten second timer using a five five five. The link is on screen.", "Smart Doorbell", "555 monostable • 10 s LED + buzzer")


# ---------- Short
def short(v, out):
    v.free("Rajasthan switched off more than a hundred of its own websites, on purpose.", [
        Frame(texts=[T("100+ websites", 540, 330, 120, "red", "mm"), T("switched OFF", 540, 480, 110, "fg", "mm")],
              image=(cimg(out, stage="contain", label=False), 20, 760, 1040))])
    v.focus("Suspected ransomware. It sneaks in, spreads server to server, then locks every file with a key only the attacker has. Pulling the plug stops the spread.",
            None, [(cimg(out, "b0", zoom=True, label=False), "!Gets in"),
                   (cimg(out, "b2", zoom=True, label=False), "!Spreads"),
                   (cimg(out, "b3", zoom=True, label=False), "!Locks files"),
                   (cimg(out, "c1", zoom=True, label=False, stage="contain"), "!Pull the plug")], size=52)
    v.free("Keep one backup unplugged. Full video and free PDF on the channel, subscribe! That is why Rajasthan switched off a hundred websites.", [
        Frame(texts=[T("Best defence:", 540, 600, 84, "fg", "mm"), T("1 backup", 540, 780, 140, "acc", "mm"),
                     T("UNPLUGGED", 540, 950, 110, "red", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "The news"), ("p", "On 24 December 2026, the cybersecurity team at Rajasthan's Bhamashah State Data Centre detected signs of a suspected ransomware attack and shut systems down. "
                                 f"More than {SITES} government websites across {DEPTS} departments went offline, including the e-Panjiyan property-registration portal; e-Mitra kept working. "
                                 "The minister called it an unsuccessful attempt and said no data was stolen. The IT department linked it to a wider wave of attacks on Microsoft-based platforms, "
                                 "and sites are being brought back in phases after security checks (Outlook India/PTI 25 Dec; YourStory 26 Dec; The420 26 Dec 2026)."),
        ("h", "How ransomware works"), ("steps", ["Way in: a phishing email, a stolen password, or an unpatched internet-facing server.",
                                                 "Foothold: the attacker runs code on one machine.",
                                                 "Spread (lateral movement): stolen admin passwords and network shares let it reach other servers; it often deletes backups it can see.",
                                                 "Encrypt: each file is encrypted with a fast symmetric key (AES); that key is encrypted with the attacker's RSA public key.",
                                                 "Ransom note: payment is demanded for the private key; many groups also threaten to leak copied data."]),
        ("image", cimg(out, light=True), 165, "Attack chain and the two locks"),
        ("h", "Why the key cannot be guessed"), ("bullets", ["AES-128 has 2<super>128</super> ≈ 3.4 × 10<super>38</super> keys.",
                                                            f"At 10<super>12</super> guesses per second: 2<super>128</super> / 10<super>12</super> s ≈ {YEARS_128:.2e} years.".replace("e+19", " × 10<super>19</super>"),
                                                            f"That is ≈ {TIMES_UNIVERSE / 1e6:.0f} million times the age of the universe (13.8 billion years).",
                                                            "The RSA private key that unlocks the AES keys never leaves the attacker's server."]),
        ("h", "Why shutting down fast helps"), ("p", f"Ransomware spreads before it encrypts. Illustration: if infected servers double every {DOUBLE_MIN} minutes, one becomes {AT_60:.0f} in an hour; "
                                                     f"shutting systems down at 30 minutes stops it at {AT_STOP30:.0f}. Containment (isolate, check, restore in phases) trades a few days of downtime for not losing data."),
        ("image", graph(out, light=True), 160),
        ("h", "Defences"), ("bullets", ["Patch quickly: most attacks use known, already-fixed flaws.", "Network segmentation: one infected server must not reach the rest.",
                                       "Multi-factor authentication for admin and remote access.", "Backups following 3-2-1 with one offline/immutable copy, and test restores regularly."]),
        ("table", "3-2-1 backup for your own project files", ["Copy", "Where", "Why"], [[f"{i + 1}", w, why] for i, (w, why) in enumerate(COPIES)], None,
         "Unplug the external drive after copying; ransomware encrypts every drive it can see. Cloud version history lets you roll files back."),
        ("h", "Stay safe (students)"), ("bullets", ["Install Windows/phone updates promptly.", "Do not open unexpected attachments or 'cracked' software; they are common ways in.",
                                                   "Use a password manager and turn on two-step login for email.", "If you are hit: disconnect from Wi-Fi, do not pay, restore from backup, report at cybercrime.gov.in."]),
        ("h", "Quick quiz"), ("qa", [("What is ransomware?", "Malware that encrypts files and demands payment for the key."),
                                    ("Why use both AES and RSA?", "AES is fast for bulk files; RSA keeps the unlocking key with the attacker."),
                                    ("Why were the websites switched off?", "To contain the suspected attack and stop it spreading before checking each system."),
                                    ("What is a 3-2-1 backup?", "Three copies, on two kinds of media, with one copy off-site/offline."),
                                    ("Can a 128-bit key be brute-forced?", f"No: ≈ {YEARS_128:.1e} years even at 10¹² guesses per second.")]),
    ]
