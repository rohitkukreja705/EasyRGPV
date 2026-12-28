"""Trending Tech 18 [CSE]: PyMilvus 3.0.6 (22 Dec 2026) — how one `pip install` + `import` can steal secrets: software supply-chain attacks, version resolution, import-time code, pins + hashes + release age."""
import hashlib
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from packaging.specifiers import SpecifierSet
from packaging.version import Version
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Tech18_PyMilvus_Supply_Chain",
    tag="TRENDING TECH  •  18  •  CSE  •  SUPPLY-CHAIN ATTACK",
    stag="TRENDING TECH • 18",
    pdf_title="Trending Tech 18: The PyMilvus Hack — How One pip install Can Steal Your Passwords (Software Supply-Chain Attacks)",
    pdf_sub="EasyRGPV • Trending Tech (CSE) • Explainer notes",
)

# ---------- facts (StepSecurity 22 Dec 2026; CSO Online 23 Dec 2026; Socket)
EVENTS = [("07:02", "test PR opened (closed 07:04)"), ("07:06", "bad commit pushed to master"), ("07:24", "release v3.0.6 → PyPI"),
          ("07:25", "commit reverted on GitHub (PyPI copy stays)"), ("07:50", "PyPI removal window starts"), ("07:59", "removed by 07:59"),
          ("08:02", "maintainer confirms removal")]
def mins(hm): h, m = map(int, hm.split(":")); return h * 60 + m
LIVE_MIN, LIVE_MAX = mins("07:50") - mins("07:24"), mins("07:59") - mins("07:24")      # 26 … 35 minutes
IST_RELEASE = mins("07:24") + 330                                                      # UTC + 5:30
WEEKLY, MONTHLY = 800_000, 3.3e6                                                       # all versions (PyPI stats via Socket / StepSecurity)
PER_MIN = WEEKLY / (7 * 24 * 60)
EST_LO, EST_HI = PER_MIN * LIVE_MIN, PER_MIN * LIVE_MAX                                 # illustration only: even spread

# ---------- tiny resolver: what each requirement installs during the window
AVAILABLE = ["3.0.4", "3.0.5", "3.0.6"]
def resolve(spec): return str(max((Version(v) for v in AVAILABLE if v in SpecifierSet(spec)), default=None))
REQS = [("pymilvus", ""), ("pymilvus>=3.0", ">=3.0"), ("pymilvus~=3.0.5", "~=3.0.5"), ("pymilvus==3.0.5", "==3.0.5")]
ROWS = [[r, resolve(s), "BAD (3.0.6)" if resolve(s) == "3.0.6" else "safe"] for r, s in REQS] + \
       [["==3.0.5 + --require-hashes", "3.0.5 (hash checked)", "safe"], ["lockfile made before 22 Dec", "locked version", "safe"]]

# hash demo: one changed byte → completely different SHA-256
H_GOOD = hashlib.sha256(b"pymilvus-3.0.5 wheel bytes").hexdigest()
H_BAD = hashlib.sha256(b"pymilvus-3.0.5 wheel byteS").hexdigest()
DIFF = sum(a != b for a, b in zip(H_GOOD, H_BAD))


def selfcheck():
    assert (LIVE_MIN, LIVE_MAX) == (26, 35) and IST_RELEASE == mins("12:54")
    assert [r[2] for r in ROWS] == ["BAD (3.0.6)"] * 3 + ["safe"] * 3
    assert 79 < PER_MIN < 80 and 2000 < EST_LO < EST_HI < 2800
    assert len(H_GOOD) == 64 and DIFF > 50                        # ≈ 60 of 64 hex digits change
    assert abs(MONTHLY / WEEKLY - 4.1) < 0.1


# ---------- block diagram
SPOTS = {"bot": (140, 90, 118), "gh": (410, 90, 118), "wf": (680, 90, 118), "pypi": (950, 90, 118), "pip": (950, 270, 118),
         "imp": (680, 270, 118), "thread": (410, 270, 118), "secrets": (140, 270, 118), "server": (410, 445, 118), "pin": (680, 445, 118), "age": (950, 445, 118)}
X0 = (20, 290, 560, 830); W = 240


def draw(sc, stage="attack", label=True):
    atk, dfd = stage in ("attack", "fail"), stage == "defend"
    r = "red" if atk else "fg"
    for x, (t, sub, c) in zip(X0, [("Bot account", "sre-ci-robot", r), ("GitHub release", "commit + v3.0.6", r),
                                   ("Release workflow", "trusted publishing", "fg"), ("PyPI", "3.0.6 live ≈ 30 min", r)]):
        sc.box(x, 40, W, 100, t, sub=sub, color=c)
    for x, (t, sub, c) in zip(X0, [("Your secrets", "env, cloud, Git, AI keys", "acc"), ("Hidden thread", "reads secrets", r),
                                   ("import pymilvus", "__init__.py runs", r), ("pip install", "picks the NEWEST match", "meter" if dfd else r)]):
        sc.box(x, 220, W, 100, t, sub=sub, color=c)
    for x in X0[1:]:
        sc.arrow((x - 30, 90), (x, 90), r if x < 560 else "fg"); sc.arrow((x, 270), (x - 30, 270), r)
    sc.arrow((950, 140), (950, 220), r)
    sc.box(290, 400, W, 90, "Attacker server", sub="HTTP POST /collect", color="mut" if stage == "fail" else r)
    sc.arrow((410, 320), (410, 400), r)
    if stage == "fail":
        sc.wire((375, 335), (445, 385), color="red"); sc.wire((375, 385), (445, 335), color="red")
        sc.text(560, 445, "2 bugs crashed it first", 18, "red")
    if dfd:
        sc.box(560, 400, W, 90, "Pin + hash", sub="==3.0.5 + SHA-256", color="acc")
        sc.box(830, 400, W, 90, "Wait a few days", sub="minimum release age", color="acc")
    if label:
        msg = {"attack": "Bot account → release → PyPI → your pip install → import runs the stealer",
               "fail": "This time two coding bugs stopped the upload — next time they may not",
               "defend": "Exact pins + hashes + waiting a few days block a bad new release"}[stage]
        sc.text(30, 535, msg, 17, "red" if stage == "attack" else "acc")


def cimg(out, hl=None, zoom=False, light=False, label=True, stage="attack"):
    tag = f"{hl}_{int(zoom)}_{int(light)}_{int(label)}_{stage}"
    return schem.render(draw, f"{out}/circ_{tag}.png", SPOTS, hl=hl, zoom=zoom, light=light, label=label, stage=stage)


def graph(out, light=False, size=(11, 5)):
    p = MPL_LIGHT if light else MPL_DARK
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    ax.axvspan(mins("07:24"), mins("07:59"), color=p["red"], alpha=0.15, label=f"3.0.6 downloadable ({LIVE_MIN}–{LIVE_MAX} min)")
    for i, (t, txt) in enumerate(EVENTS):
        y = 6.5 - i; x = mins(t)
        ax.plot([x, x], [0, y], color=p["mut"] if "mut" in p else p["fg"], lw=1, alpha=0.5)
        ax.plot(x, y, "o", color=p["acc"] if "PyPI" in txt else p["line"], ms=9)
        ax.text(x + 1, y, f"{t}  {txt}", color=p["fg"], fontsize=11, va="center")
    ax.set_xlim(mins("06:58"), mins("08:30")); ax.set_ylim(-0.3, 7.3); ax.set_yticks([])
    ax.set_xticks([mins(h) for h in ("07:00", "07:15", "07:30", "07:45", "08:00", "08:15")], ["07:00", "07:15", "07:30", "07:45", "08:00", "08:15"])
    ax.set_xlabel("22 December 2026, UTC   (07:24 UTC = 12:54 PM IST)")
    ax.legend(facecolor=p["bg"], labelcolor=p["fg"], edgecolor=p["fg"], loc="upper right")
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


# ---------- long video
def long(v, out):
    v.free("On twenty second December, a popular Python library called Pie Milvus shipped a version that tried to steal passwords the moment you imported it. "
           "By the end you will know exactly how this attack works, and three habits that keep your laptop safe.", [
        Frame(texts=[T("pip install → stolen keys?", 70, 200, 60, "red")], image=(cimg(out), 820, 320, 1060)),
        Frame(texts=[T("22 Dec 2026 • live ≈ 30 min", 70, 200, 56, "fg"), T("3.3 million downloads a month", 70, 300, 46, "mut")],
              image=(cimg(out, stage="defend"), 820, 320, 1060), weight=1.3)])
    v.focus("Pie Milvus is the official Python kit for the Milvus vector database, used in many A I apps. At seven oh six U T C, the project's own automation account pushed a commit, "
            "and at seven twenty four it created release three point zero point six. The release workflow then uploaded it to Pie P I, the Python package store.",
            "What Happened", [
        (cimg(out, "bot"), "!The project's CI bot account made the change (how it was hijacked: not yet known)"),
        (cimg(out, "gh"), "07:06 UTC commit to master • 07:24 UTC release v3.0.6"),
        (cimg(out, "wf"), "Trusted publishing: a GitHub release is enough — no PyPI password stolen"),
        (cimg(out, "pypi"), "!Official package, official pipeline → looked 100 % genuine")])
    v.focus("Why did people get it? When you type pip install, or write greater than or equal to three point zero, pip picks the newest version that matches. "
            "During that half hour, the newest version was the poisoned one. So every fresh install, every new Docker image, every C I job pulled it in.",
            "How pip Picks a Version", [
        (cimg(out, "pip"), "!pip install pymilvus → newest matching version = 3.0.6"),
        (cimg(out, "pypi"), "Same for >=3.0 and ~=3.0.5: all allow 3.0.6"),
        (cimg(out, "pip"), "Fresh laptops, Docker builds and CI jobs install automatically")])
    v.focus("Here is the key idea. Importing a Python package runs its init file. Any code at the top of that file runs, with your permissions. "
            "This one started a hidden thread that looked for environment variables, cloud keys for A W S and Azure, Git logins, and A I tool keys.",
            "Import = Run Code", [
        (cimg(out, "imp"), "!import pymilvus → __init__.py runs top to bottom"),
        (cimg(out, "thread"), "It started a hidden background thread"),
        (cimg(out, "secrets"), "!Targets: env variables, AWS/Azure/Kubernetes, Git, AI tool keys"),
        (cimg(out, "server"), "Plan: gzip it all, send by HTTP POST to the attacker")])
    v.focus("The lucky part. The stealer had two small coding bugs, and it crashed before it could send anything. No stolen credentials have been confirmed. "
            "But researchers warn both bugs are easy to fix, so the next attacker may not make them.", "A Lucky Bug", [
        (cimg(out, "server", stage="fail"), "!Two bugs (ValueError, NameError) crashed it before sending"),
        (cimg(out, "thread", stage="fail"), "No credential theft confirmed so far"),
        (cimg(out, "server", stage="fail"), "Next attacker may fix those bugs → treat it as real")])
    v.table("So which installs were hit? Plain pip install, greater than or equal to, and even the compatible release operator all allow three point zero point six. "
            "An exact pin to three point zero point five stays safe, and so does a hash check or a lockfile made earlier.",
            "Which Installs Got 3.0.6?", ["Requirement", "Installs (during the window)", "Result"], ROWS,
            foot="~=3.0.5 means ≥ 3.0.5 and 3.0.* → it still allows 3.0.6", size=30)
    v.image("This is the timeline in U T C. The bad release went live at seven twenty four, that is twelve fifty four P M in India. "
            "The GitHub commit was reverted a minute later, but the Pie P I copy stayed until about seven fifty to seven fifty nine.",
            "Timeline: 22 December", graph(out), box=(140, 210, 1640))
    v.reveal("Some rough maths. Eight lakh downloads a week is about seventy nine a minute. If they were spread evenly, twenty six to thirty five minutes means roughly two thousand installs. "
             "That is only an estimate, the real number was not published. And a hash check works because changing even one byte changes the whole S H A two fifty six fingerprint.",
             "Rough Maths", [
        f"!800,000 / week ÷ 10,080 min = {PER_MIN:.1f} downloads per minute",
        f"× {LIVE_MIN}–{LIVE_MAX} min ≈ {EST_LO:,.0f}–{EST_HI:,.0f} installs (even-spread estimate)",
        "Real count not published • 3.3 M/month is for ALL versions",
        f"SHA-256: 1 changed byte → {DIFF} of 64 hex digits change",
        "!Hash pinned in requirements → pip refuses a swapped file"], size=31)
    v.reveal("Three habits. One, pin exact versions with hashes, using pip compile with generate hashes, or a lock file. Two, wait a few days before installing brand new releases, "
             "most bad versions are caught within hours. Three, keep secrets out of plain environment variables on your laptop. "
             "And if you installed three point zero point six, remove it, pin three point zero point five, rebuild, and change every key that machine could reach.",
             "How to Stay Safe", [
        "!1. Exact pins + hashes (pip-compile --generate-hashes, lockfiles)", "2. Let new releases age a few days before you install them",
        "3. Use a virtual env; keep long-lived keys off your laptop", "Got 3.0.6? → uninstall, pin 3.0.5, rebuild, clear caches",
        "!…and rotate every key that machine could read"], size=31)
    v.reveal("Myths versus facts. Myth: only install scripts are dangerous. Fact: this ran at import. Myth: the official package is always safe. Fact: this came through the official pipeline. "
             "Myth: it was removed in half an hour, so no risk. Fact: copies stay in caches and Docker images until you rebuild.", "Myths vs Facts", [
        "Myth: only setup/install scripts run code → Fact: import runs code too", "!Myth: official = safe → Fact: official pipeline shipped it",
        "Myth: PyPI was hacked → Fact: a release account was misused", "!Myth: removed fast = no risk → Fact: copies live on in caches/images"], size=32)
    v.reveal("Quick quiz for your viva. What is a software supply chain attack? Poisoning a trusted dependency instead of attacking you directly. "
             "When does Python run a package's code? At import. Why does an exact pin help? pip cannot silently upgrade. What does a hash add? It proves the file is the one you checked.",
             "Quick Quiz", [
        "Q1. Supply-chain attack? → poison a trusted dependency, not you directly", "Q2. When does package code run? → at import (and some at install)",
        "Q3. Why ==3.0.5 and not >=3.0? → no silent upgrade to a bad release", "Q4. Why hashes? → proves the exact file you reviewed",
        "!Q5. First step after exposure? → rotate the secrets, then rebuild"], size=32)
    v.outro("If you code in Python for your projects, subscribe, a new explainer drops here every day. "
            "Next up: why a nine watt L E D gives as much light as a sixty watt bulb. The link is on screen.", "9 W LED vs 60 W Bulb", "Same light, 85 % less power: how?")


# ---------- Short
def short(v, out):
    v.free("A normal pip install. One import. And your passwords start packing their bags.", [
        Frame(texts=[T("import pymilvus", 540, 330, 100, "fg", "mm"), T("= stolen keys?", 540, 480, 110, "red", "mm")],
              image=(cimg(out, label=False), 20, 760, 1040))])
    v.focus("On twenty second December, the official Pie Milvus release three point zero point six had hidden code in its init file. "
            "Importing it started a thread that hunted for cloud keys and Git logins. It was live about half an hour.",
            None, [(cimg(out, "pypi", zoom=True, label=False), "!Official v3.0.6"), (cimg(out, "imp", zoom=True, label=False), "!import = run code"),
                   (cimg(out, "secrets", zoom=True, label=False), "!Cloud + Git keys")], size=52)
    v.free("Pin exact versions with hashes. Full video and free PDF on the channel. Because one import is all it takes.", [
        Frame(texts=[T("pymilvus==3.0.5", 540, 600, 92, "acc", "mm"), T("+ hashes", 540, 760, 110, "fg", "mm"),
                     T("not  >=3.0", 540, 920, 84, "red", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "The news"), ("p", "On 22 December 2026 the official PyPI release <b>pymilvus 3.0.6</b> (the Python SDK of the Milvus vector database) contained a credential stealer. "
                                 "The project's automation account <i>sre-ci-robot</i> pushed a commit to master at 07:06 UTC and created release v3.0.6 at 07:24 UTC (12:54 PM IST); "
                                 "the release workflow published it to PyPI through trusted publishing, so no PyPI token was stolen. The GitHub commit was reverted at 07:25, but the PyPI copy "
                                 f"stayed until about 07:50–07:59 UTC, i.e. roughly {LIVE_MIN}–{LIVE_MAX} minutes. How the bot account was compromised has not been disclosed. "
                                 "pymilvus has about 3.3 million downloads a month (all versions). Two coding bugs crashed the stealer before it could send data, and no credential theft has been confirmed."),
        ("h", "What a software supply-chain attack is"), ("p", "Instead of attacking you, the attacker poisons something you already trust and install automatically: a package, a build tool, "
                                 "a CI workflow or an update server. Every project that depends on it then runs the attacker's code with its own permissions."),
        ("h", "How it worked"), ("image", cimg(out, light=True), 170, None),
        ("bullets", ["<b>Version resolution:</b> pip installs the newest version allowed by the requirement. pymilvus, >=3.0 and ~=3.0.5 all allowed 3.0.6.",
                     "<b>Import runs code:</b> import pymilvus executes pymilvus/__init__.py. Top-level code there started a background daemon thread.",
                     "<b>What it searched:</b> environment variables (including /proc/1/environ in containers), shell history, AWS/Azure/Kubernetes/Vault configs, Git credentials, AI coding-tool keys.",
                     "<b>Exfiltration plan:</b> gzipped JSON by plain HTTP POST to a fixed IP on port 8080 — blocked by two bugs (ValueError, NameError)."]),
        ("table", "Which requirement installed the bad version during the window", ["Requirement", "Installs", "Result"], ROWS, None,
         "Computed with the packaging library's SpecifierSet over versions 3.0.4, 3.0.5, 3.0.6."),
        ("h", "Timeline (UTC)"), ("image", graph(out, light=True), 165),
        ("h", "Calculations"), ("bullets", [f"800,000 downloads/week ÷ 10,080 minutes = {PER_MIN:.1f} per minute",
                                           f"Even-spread estimate for {LIVE_MIN}–{LIVE_MAX} minutes: ≈ {EST_LO:,.0f}–{EST_HI:,.0f} installs (illustration; the real figure was not published)",
                                           f"SHA-256 demo: changing one byte of the input changed {DIFF} of the 64 hex digits of the hash",
                                           "07:24 UTC + 5 h 30 min = 12:54 PM IST"]),
        ("h", "How to protect your projects"), ("bullets", ["Pin exact versions and hashes (pip-compile --generate-hashes, pip install --require-hashes, or a lockfile).",
                                                            "Hold brand-new releases for a few days (minimum release age / cooldown) before using them.",
                                                            "Work inside virtual environments; keep long-lived cloud keys off developer laptops and CI runners; prefer short-lived tokens.",
                                                            "Review dependency updates (diff, changelog) instead of upgrading blindly.",
                                                            "If 3.0.6 was installed: uninstall, pin 3.0.5, rebuild images, clear pip caches and mirrors, rotate every credential the host could read, check logs."]),
        ("h", "Myths vs facts"), ("bullets", ["Only install scripts are dangerous → import-time code runs too.", "Official package = safe → this came through the official release pipeline.",
                                             "PyPI itself was hacked → a project release account was misused.", "Removed in 30 minutes = no risk → copies remain in caches and images."]),
        ("h", "Viva / quiz"), ("qa", [("What is a software supply-chain attack?", "Compromising a trusted dependency or build step so that its users run the attacker's code."),
                                     ("When does a Python package's code execute?", "At import (top-level code in __init__.py), and some packages also at install/build time."),
                                     ("Why does ~=3.0.5 not protect you?", "It means ≥ 3.0.5 and == 3.0.*, so 3.0.6 is allowed."),
                                     ("What does a hash pin add over a version pin?", "It verifies the exact file bytes, so a re-uploaded or swapped file is rejected."),
                                     ("What is trusted publishing?", "PyPI accepts uploads from a configured CI workflow without a stored token; anyone able to trigger that workflow can publish."),
                                     ("First response after installing a bad package?", "Treat secrets as exposed: rotate them, then rebuild from a clean, pinned state.")]),
        ("h", "Sources"), ("bullets", ["StepSecurity, 'pymilvus compromised: PyPI 3.0.6 credential stealer', 22 Dec 2026 — stepsecurity.io/blog/pymilvus-compromised-pypi-3-0-6-credential-stealer",
                                      "CSO Online (Gyana Swain), 'pymilvus release hijacked to target cloud and AI developer credentials', 23 Dec 2026",
                                      "Socket, 'PyMilvus Supply Chain Attack Targets Cloud and AI Developer Credentials' — socket.dev/blog/pymilvus-compromise"]),
    ]
