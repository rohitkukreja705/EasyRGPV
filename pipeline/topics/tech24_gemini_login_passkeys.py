"""Trending Tech 24 [CSE]: Google says a hacker copied code of two Gemini 4 models (Hydrogen, Carbon) on 24–25 Dec 2026 by exploiting a vulnerability
involving an employee credential to reach a standalone cloud testing environment. Explainer: what a credential is, factors, why passwords fall
(26^8 vs 94^12 at 10^10 guesses/s), why OTP can be phished in real time, how a passkey's challenge-response is bound to the site, blast radius."""
import math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Tech24_Gemini_Login_Passkeys",
    tag="TRENDING TECH  •  CSE  •  ONE LOGIN, GEMINI CODE COPIED",
    stag="TRENDING TECH • CSE",
    pdf_title="Trending Tech 24 [CSE]: One Employee Credential, Gemini 4 Code Copied — How Passwords, 2FA and Passkeys Work",
    pdf_sub="EasyRGPV • Interesting Tech: Electronics, IT & CSE • Explainer notes",
)

# ---------- data (news facts as reported 29 Dec 2026; maths computed below)
RATE = 1e10                                       # illustration: guesses per second offline on GPUs
YEAR = 365.25 * 24 * 3600
def keyspace(alpha, n): return alpha ** n


PW = [("6-digit PIN", 10, 6), ("8 lowercase", 26, 8), ("8 mixed (a-Z 0-9 !@)", 94, 8), ("12 mixed", 94, 12), ("16 mixed", 94, 16)]
PW_T = [(n, keyspace(a, k), keyspace(a, k) / RATE) for n, a, k in PW]
OTP_SPACE, OTP_TRIES = 10 ** 6, 5
OTP_P = OTP_TRIES / OTP_SPACE
OTP_WINDOW = 30
KEY_BITS = 128                                    # P-256 signature ≈ 128-bit security


def human(s):
    if s < 1: return f"{s * 1000:.2f} ms" if s >= 1e-3 else f"{s * 1e6:.0f} µs"
    if s < 120: return f"{s:.0f} s"
    if s < 2 * 86400: return f"{s / 3600:.1f} h"
    if s < 2 * YEAR: return f"{s / 86400:.0f} days"
    y = s / YEAR
    if y >= 1e12: return f"{y / 1e12:,.0f} trillion years"
    return f"{y / 1e6:.1f} million years" if y >= 1e6 else f"{y:,.0f} years"


T8L, T8M, T12 = PW_T[1][2], PW_T[2][2], PW_T[3][2]
ROWS = [["Password only", "password", "Yes", "weak"],
        ["Password + SMS OTP", "password + OTP (30 s)", "Yes (relayed live)", "better"],
        ["Password + app prompt", "password + your tap", "Yes (if you tap)", "better"],
        ["Passkey / security key", "your phone + fingerprint", "No (bound to site)", "strongest"]]


def selfcheck():
    assert PW_T[1][1] == 208_827_064_576 and abs(T8L - 20.88) < 0.01
    assert 6.0 < T8M / 86400 < 7.2 and 1.4e6 < T12 / YEAR < 1.6e6
    assert OTP_P == 5e-6 and human(T8L) == "21 s"
    assert all(PW_T[i][2] < PW_T[i + 1][2] for i in range(len(PW_T) - 1))


# ---------- diagrams
SPOTS = {"att": (110, 200, 90), "cred": (330, 200, 95), "env": (570, 200, 110), "code": (840, 200, 110), "safe": (700, 420, 140),
         "know": (190, 260, 120), "have": (550, 260, 120), "are": (910, 260, 120),
         "fake": (550, 160, 110), "relay": (550, 390, 120), "real": (930, 270, 100),
         "chal": (550, 160, 120), "sign": (200, 330, 110), "verify": (900, 330, 110), "domain": (550, 450, 140),
         "blast": (330, 270, 150), "rooms": (800, 270, 170)}


def draw(sc, stage="news", label=True):
    if stage == "news":
        for x, (t, sub, c) in zip((30, 240, 460, 730), [("Attacker", "unknown", "red"), ("Employee", "credential flaw", "red"),
                                                       ("Cloud test env", "standalone", "acc"), ("Gemini 4 code", "Hydrogen + Carbon", "red")]):
            sc.box(x, 150, 180 if x < 460 else 220, 100, t, sub=sub, color=c)
        for a, b in ((210, 240), (420, 460), (680, 730)): sc.arrow((a, 200), (b, 200), "red")
        sc.text(550, 80, "24–25 Dec 2026: code copied (Google, 29 Dec)", 22, "acc", "mm", "Bold")
        sc.box(400, 360, 600, 120, "Google: no sign of access to", color="grn")
        sc.text(700, 445, "customer, user or training data • other models", 15, "fg", "mm")
        if label: sc.text(30, 545, "Google has not said what kind of credential, or whether model weights were taken", 17, "mut")
    elif stage == "factors":
        for x, (t, sub, c) in zip((60, 420, 780), [("Know", "password, PIN", "fg"), ("Have", "phone, security key", "acc"), ("Are", "fingerprint, face", "grn")]):
            sc.box(x, 200, 260, 120, t, sub=sub, color=c)
        sc.text(550, 110, "A credential = proof that you are you", 24, "acc", "mm", "Bold")
        sc.text(550, 420, "2FA = two DIFFERENT kinds  (password + OTP = know + have)", 19, "fg", "mm")
        if label: sc.text(30, 545, "Two passwords are still one factor: a thief who reads one can read both", 17, "acc")
    elif stage == "phish":
        sc.box(40, 220, 200, 100, "You", sub="type password + OTP", color="fg")
        sc.box(440, 110, 220, 100, "Fake page", sub="g00gle-login.site", color="red")
        sc.box(440, 340, 220, 100, "Attacker relay", sub="replays in < 30 s", color="red")
        sc.box(830, 220, 200, 100, "Real site", sub="sees right OTP", color="acc")
        sc.arrow((240, 250), (440, 170), "red"); sc.arrow((550, 210), (550, 340), "red"); sc.arrow((660, 390), (830, 290), "red")
        if label: sc.text(30, 545, f"An OTP proves you typed a code, not WHERE you typed it → it can be relayed within {OTP_WINDOW} s", 17, "red")
    elif stage == "passkey":
        sc.box(380, 90, 340, 120, "Site sends challenge", sub="random number + 'google.com'", color="acc")
        sc.box(60, 280, 290, 110, "Phone signs it", sub="private key never leaves", color="grn")
        sc.box(760, 280, 290, 110, "Site verifies", sub="with your public key", color="grn")
        sc.arrow((420, 210), (260, 280), "acc"); sc.arrow((350, 340), (760, 340), "grn")
        sc.box(300, 430, 500, 80, "Fake domain → no key for it → nothing to steal", color="red")
        if label: sc.text(30, 545, "Passkey: fingerprint unlocks the key on YOUR phone; nothing reusable is typed", 17, "grn")
    else:
        sc.box(60, 140, 540, 270, "", color="red"); sc.text(330, 170, "Flat network", 20, "red", "mm", "Bold")
        for i, t in enumerate(("test", "prod", "data", "models")): sc.box(90 + i * 125, 250, 110, 80, t, color="red")
        sc.text(330, 380, "one login → every room", 16, "red", "mm")
        sc.box(640, 140, 420, 270, "", color="grn"); sc.text(850, 170, "Separated + least privilege", 20, "grn", "mm", "Bold")
        for i, t in enumerate(("test", "prod", "data")): sc.box(670 + i * 130, 250, 110, 80, t, color="acc" if i == 0 else "grn")
        sc.text(850, 380, "one login → one room", 16, "grn", "mm")
        if label: sc.text(30, 545, "Blast radius: how far one stolen credential can reach", 17, "acc")


def cimg(out, stage, hl=None, zoom=False, light=False, label=True):
    return schem.render(draw, f"{out}/d_{stage}_{hl}_{int(zoom)}_{int(light)}_{int(label)}.png", SPOTS, hl=hl, zoom=zoom, light=light, label=label, stage=stage)


def graph(out, light=False, size=(11, 5)):
    p = MPL_LIGHT if light else MPL_DARK
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    names = [n for n, _, _ in PW_T]; secs = [s for _, _, s in PW_T]
    ax.barh(names, [math.log10(s) for s in secs], left=0, color=[p["red"], p["red"], p["acc"], p["line"], p["line"]])
    for i, s in enumerate(secs): ax.text(max(math.log10(s), -4) + 0.3, i, human(s), va="center", color=p["fg"], fontsize=12)
    ax.set_xlim(-5, 27); ax.set_xticks([-4, 0, 5, 10, 15, 20])
    ax.set_xticklabels(["0.1 ms", "1 s", "1 day", "300 y", "30 My", "3 trillion y"])
    ax.set_xlabel("Time to try every combination at 10 billion guesses / s  (log scale)")
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


# ---------- long video
def long(v, out):
    v.free("Over Christmas, someone copied the code of two of Google's Gemini four A I models, and Google says the way in involved one employee's credential. "
           "By the end you'll know what a credential is, why passwords and even O T P codes get stolen, and why a passkey is the lock to switch on today.", [
        Frame(texts=[T("Gemini 4 code copied", 70, 210, 66, "red"), T("24–25 Dec 2026", 70, 310, 46, "fg")], image=(cimg(out, "news"), 840, 300, 1040)),
        Frame(texts=[T("Way in: one employee", 70, 210, 66, "acc"), T("credential", 70, 300, 66, "acc"), T("→ how logins really work", 70, 410, 44, "mut")],
              image=(cimg(out, "news"), 840, 300, 1040), weight=1.3)])
    v.focus("Here is what Google said on twenty ninth December. On the twenty fourth and twenty fifth, an attacker exploited a vulnerability involving an employee credential, "
            "reached a standalone cloud testing environment, and copied code of Gemini four Hydrogen and Carbon. Google says it saw no sign of access to customer, user or training data.",
            "What Happened", [
        (cimg(out, "news", "cred"), "!Way in: a vulnerability involving an employee credential"),
        (cimg(out, "news", "env"), "Reached: a standalone cloud testing environment"),
        (cimg(out, "news", "code"), "!Copied: code of Gemini 4 Hydrogen + Carbon"),
        (cimg(out, "news", "safe"), "Google: no sign of customer / user / training data access")])
    v.focus("So what is a credential? It's proof that you are you. There are three kinds: something you know, like a password, something you have, like your phone, "
            "and something you are, like a fingerprint. Two factor means two different kinds, not two passwords.",
            "What Is a Credential?", [
        (cimg(out, "factors", "know"), "Know: password, PIN → can be guessed or leaked"),
        (cimg(out, "factors", "have"), "!Have: phone, security key → must be stolen physically"),
        (cimg(out, "factors", "are"), "Are: fingerprint, face → unlocks a device")])
    v.image("Why passwords fall. Offline, attackers can test around ten billion guesses a second. Eight lowercase letters fall in about twenty one seconds. "
            "Eight mixed characters take about a week. Twelve mixed characters take about one and a half million years. Length wins.",
            "How Long to Crack?", graph(out), box=(140, 200, 1640))
    v.focus("But even a strong password plus an O T P can be phished. You open a fake login page and type both. The attacker's tool replays them on the real site within thirty seconds. "
            "The real site sees a correct code, because an O T P proves you typed it, not where you typed it.",
            "Why OTP Can Still Be Phished", [
        (cimg(out, "phish", "fake"), "!Fake page looks real: g00gle-login.site"),
        (cimg(out, "phish", "relay"), f"Tool relays password + OTP live (< {OTP_WINDOW} s)"),
        (cimg(out, "phish", "real"), "!Real site accepts → attacker is logged in")])
    v.focus("A passkey works differently. The site sends a random challenge along with its own name. Your phone signs it with a private key that never leaves the phone, after your fingerprint. "
            "The site checks the signature with your public key. On a fake domain, your phone has no key for it, so there is nothing to steal.",
            "How a Passkey Works", [
        (cimg(out, "passkey", "chal"), "Challenge = random number + the site's domain"),
        (cimg(out, "passkey", "sign"), "!Phone signs with the PRIVATE key (stays on the phone)"),
        (cimg(out, "passkey", "verify"), "Site verifies with your PUBLIC key"),
        (cimg(out, "passkey", "domain"), "!Fake domain → no matching key → phishing fails")])
    v.table("Compare the four ways to log in. Password only is the weakest. Adding an O T P or an app prompt helps, but both can be phished if you are tricked. "
            "A passkey or hardware security key is bound to the real site, so it resists phishing.",
            "Login Methods Compared", ["Method", "Attacker needs", "Phishable?", "Strength"], ROWS, size=30, steps=[1, 3, 4])
    v.focus("Companies also limit the blast radius, meaning how far one stolen login can reach. In a flat network, one login opens every room. "
            "With separated systems and least privilege, a login reaches only what that person needs. Google says it saw no sign the attacker reached its other models.",
            "Blast Radius", [
        (cimg(out, "blast", "blast"), "!Flat network: one login → everything"),
        (cimg(out, "blast", "rooms"), "Separated + least privilege: one login → one room")])
    v.reveal("Myths. Two factor makes me unhackable: no, codes can be relayed. Changing my password every month is best: guidance like N I S T's now says change it when it leaks, and make it long. "
             "Hackers only target big companies: no, student accounts get taken over every day, often to scam your contacts.", "Myths vs Facts", [
        "✗ “2FA = unhackable” → ✓ OTP can be relayed by a fake page",
        "✗ “Change it every month” → ✓ long + unique, change it when leaked",
        "✗ “Only big companies get hacked” → ✓ student accounts are used to scam contacts",
        "!✗ “Weights were stolen too” → ✓ Google said code; it hasn't said more"], size=31)
    v.reveal("Do this today. Turn on a passkey for your Google account. Use a password manager, so every site gets a long, different password. Never read an O T P to anyone. "
             "Check your signed in devices and remove the ones you don't know. And if you code, never put an A P I key inside a GitHub repo.", "Stay Safe: 5 Steps", [
        "!Turn on a passkey (Google Account → Security)", "Password manager → long + unique per site",
        "Never share an OTP — no bank or company asks", "Security → Your devices → sign out unknown ones",
        "!Coders: never commit API keys / tokens to GitHub"], size=33)
    v.outro("If you want the tech behind every big hack explained in plain words, subscribe, there's a new one every day. "
            "Next up: why does a ten thousand milliampere hour power bank charge your phone only about two times? The link is on screen.",
            "Why a Power Bank Charges Only 2×", "10,000 mAh ≠ 2 × 5,000 mAh")


# ---------- Short
def short(v, out):
    v.free("One login. That is what an attacker needed to copy the code of Google's Gemini four models.", [
        Frame(texts=[T("ONE LOGIN", 540, 330, 130, "red", "mm"), T("Gemini 4 code copied", 540, 470, 62, "fg", "mm")],
              image=(cimg(out, "news", label=False), 20, 760, 1040))])
    v.focus("Passwords leak, and even an O T P can be typed into a fake page and replayed in seconds. A passkey signs a challenge tied to the real site, so a fake page gets nothing.",
            None, [(cimg(out, "phish", "fake", zoom=True, label=False), "!Fake page grabs OTP"),
                   (cimg(out, "phish", "real", zoom=True, label=False), "!Replayed in < 30 s"),
                   (cimg(out, "passkey", "sign", zoom=True, label=False), "!Passkey: key stays on phone"),
                   (cimg(out, "passkey", "domain", zoom=True, label=False), "!Fake site → nothing")], size=52)
    v.free("Turn on a passkey today. Full video and free PDF on the channel, subscribe. Because all it takes is one login…", [
        Frame(texts=[T("TURN ON", 540, 640, 110, "fg", "mm"), T("PASSKEY", 540, 800, 130, "acc", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "The news (as reported on 29 December 2026)"), ("p", "Google said that on 24 and 25 December 2026 an attacker exploited a vulnerability involving an employee credential "
            "to reach a standalone cloud testing environment hosting Gemini models, and copied code of two of its models, Gemini 4 Hydrogen and Gemini 4 Carbon. "
            "Google said it saw no signs of model tampering, insider involvement, or unauthorised access to customer, user or training data, and no indication that "
            "other models were accessed. It blocked the access and is working with law enforcement. Google did not say what kind of credential was involved or whether model weights were taken."),
        ("image", cimg(out, "news", light=True), 165, None),
        ("h", "What is a credential?"), ("p", "A credential is evidence that proves identity to a system. Factors are of three kinds: something you know (password, PIN), "
            "something you have (phone, hardware key), something you are (fingerprint, face). Two-factor authentication (2FA) combines two different kinds."),
        ("h", "Why passwords fail"), ("p", f"If a password database leaks, attackers can test guesses offline at around 10 billion per second on GPUs (illustrative rate). "
            "Time to try every combination = (alphabet size)^length ÷ rate. Length raises this exponentially."),
        ("table", "Brute-force time at 10^10 guesses/s", ["Password", "Combinations", "Time"], [[n, f"{k:.2e}", human(s)] for n, k, s in PW_T], None,
         "Real attacks try common words first, so a human-chosen password falls much sooner."),
        ("image", graph(out, light=True), 160),
        ("h", "Why an OTP can be phished"), ("p", f"A 6-digit OTP has {OTP_SPACE:,} values; with {OTP_TRIES} tries allowed, a blind guess succeeds with probability {OTP_P:.4%}. "
            f"But a real-time phishing page asks you for the code and relays it to the real site within its ~{OTP_WINDOW} s life. The OTP proves the code was typed, not where."),
        ("image", cimg(out, "phish", light=True), 160, None),
        ("h", "How a passkey works"), ("p", "When you create a passkey your device makes a key pair: the private key stays in the phone's secure hardware, the public key goes to the site. "
            "At login the site sends a random challenge; the browser binds it to the site's domain, and after your fingerprint/face the phone signs it. The site verifies "
            f"with the public key. A look-alike domain has no matching key, so phishing gets nothing reusable. The signature scheme (e.g. P-256) gives about {KEY_BITS}-bit security."),
        ("image", cimg(out, "passkey", light=True), 160, None),
        ("table", "Login methods compared", ["Method", "Attacker needs", "Phishable?", "Strength"], ROWS, None, None),
        ("h", "Blast radius and least privilege"), ("p", "Organisations separate systems (test, production, data) and give each account only the access it needs. "
            "Then one stolen credential reaches one area instead of everything. Detection and fast blocking limit damage further."),
        ("h", "Stay safe"), ("bullets", ["Turn on a passkey for your Google account; add one for other sites that support it.",
                                        "Use a password manager: long, unique password for every site.", "Never share an OTP or approve a login prompt you did not start.",
                                        "Review signed-in devices and remove unknown ones.", "Developers: never commit API keys or tokens; rotate any key that leaks."]),
        ("h", "Quick quiz"), ("qa", [("Password + OTP is how many factors?", "Two: know + have."),
                                    ("Why can't a passkey be phished on a fake domain?", "The signature is bound to the real domain; the device has no key for the fake one."),
                                    ("Does the site store your private key?", "No, only the public key."),
                                    ("8 lowercase letters at 10^10 guesses/s?", f"About {human(T8L)}."),
                                    ("What is blast radius?", "How far one compromised credential can reach.")]),
        ("h", "Sources"), ("bullets", ["BleepingComputer — Google confirms hackers stole Gemini 4 AI model code in breach (29 Dec 2026)",
                                      "9to5Google — report on the Gemini model code intrusion (29 Dec 2026): 9to5google.com/2026/12/29/google-intrusion-gemini-copied"]),
    ]
