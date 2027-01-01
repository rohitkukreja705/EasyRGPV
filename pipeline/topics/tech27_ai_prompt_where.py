"""Trending Tech 27 [CSE]: Govt says no sensitive files on unapproved AI — where does your prompt actually go?
MeitY written reply in the Lok Sabha (MoS Jitin Prasada, reported 30 Dec 2026 by BW Businessworld & Elets eGov): confidential/sensitive information
can't be uploaded to unapproved external AI platforms (not a ban on all AI); departments may download Indian open-weight models (e.g. Sarvam AI,
BharatGen, Soket AI) from AIKosh and host them on government-owned infrastructure for drafting, summarising, translating; IndiaAI Mission ₹10,371 crore / 5 yr.
Tech: cloud path (HTTPS protects the road, server decrypts, stores history) vs local open-weight model (weights downloaded once, prompt stays inside);
memory = params × bytes per weight (7B: 14 / 7 / 3.5 GB at 16 / 8 / 4-bit; 70B 16-bit 140 GB)."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Tech27_Where_Your_AI_Prompt_Goes",
    tag="TRENDING TECH  •  27  •  WHERE DOES YOUR AI PROMPT GO?",
    stag="TRENDING TECH • CSE",
    pdf_title="Trending Tech 27: Govt Bars Sensitive Data on Unapproved AI — Where Your Prompt Goes: Cloud AI vs Self-Hosted Open-Weight Models",
    pdf_sub="EasyRGPV • Trending Tech (CSE) • Theory notes",
)

# ---------- data
BITS = (16, 8, 4)
def mem_gb(params_b, bits): return params_b * bits / 8          # billions of params × bytes per weight = GB (weights only)


MODELS = [(2, "phone / laptop"), (7, "laptop / 1 GPU"), (70, "server, 2+ GPUs")]
ROWS = [[f"{p} B", *[f"{mem_gb(p, b):g} GB" for b in BITS], where] for p, where in MODELS]
OUTLAY, YEARS = 10371, 5
PER_YEAR = OUTLAY / YEARS
GPU_GB = 80
GPUS_70B_16 = int(np.ceil(mem_gb(70, 16) / GPU_GB))


def selfcheck():
    assert mem_gb(7, 16) == 14 and mem_gb(7, 8) == 7 and mem_gb(7, 4) == 3.5
    assert mem_gb(70, 16) == 140 and GPUS_70B_16 == 2 and mem_gb(70, 4) == 35
    assert ROWS[0] == ["2 B", "4 GB", "2 GB", "1 GB", "phone / laptop"]
    assert abs(PER_YEAR - 2074.2) < 0.01


# ---------- diagrams
SPOTS = {"n_bar": (290, 240, 140), "n_ok": (820, 240, 150), "you": (120, 160, 90), "https": (330, 160, 90), "server": (600, 160, 110),
         "gpu": (600, 330, 90), "logs": (900, 330, 110), "l_dl": (230, 150, 120), "l_srv": (550, 310, 150), "l_wall": (550, 470, 250),
         "q_sens": (550, 130, 120), "q_local": (270, 380, 130), "q_tool": (830, 380, 130)}


def draw(sc, stage="cloud", label=True):
    if stage == "news":
        sc.text(550, 60, "MeitY, written reply in the Lok Sabha (reported 30 Dec 2026)", 21, "acc", "mm", "Bold")
        sc.box(60, 150, 460, 180, "Barred", color="red", sub="sensitive data → unapproved AI")
        sc.box(580, 150, 480, 180, "Allowed", color="grn", sub="Indian open-weight models, govt servers")
        sc.text(820, 380, "e.g. Sarvam AI • BharatGen • Soket AI (from AIKosh)", 15, "fg", "mm")
        sc.text(290, 380, "not a ban on all AI tools", 15, "fg", "mm")
        if label: sc.text(30, 545, "Reason given: data stored or processed outside government control", 17, "fg")
    elif stage == "cloud":
        sc.box(40, 110, 160, 100, "You", sub="type a prompt", color="fg")
        sc.box(250, 110, 160, 100, "HTTPS", sub="locked in transit", color="grn")
        sc.box(470, 100, 260, 120, "Provider's server", sub="decrypts your text", color="red")
        sc.box(500, 280, 200, 100, "GPUs run model", sub="answer generated", color="acc")
        sc.box(790, 280, 240, 100, "History / logs", sub="kept per policy", color="red")
        sc.arrow((200, 160), (250, 160)); sc.arrow((410, 160), (470, 160)); sc.arrow((600, 220), (600, 280)); sc.arrow((730, 200), (850, 280), "red")
        sc.text(880, 130, "often in another country", 16, "mut", "mm")
        if label: sc.text(30, 545, "HTTPS locks the ROAD, not the DESTINATION: the server reads your text", 17, "red")
    elif stage == "local":
        sc.box(60, 100, 340, 100, "Download weights once", sub="open-weight model file", color="acc")
        sc.box(380, 250, 340, 120, "Own server / laptop", sub="model runs here", color="grn")
        sc.box(60, 260, 220, 100, "Staff", sub="prompt", color="fg"); sc.arrow((280, 310), (380, 310), "grn")
        sc.arrow((230, 200), (460, 250), "acc")
        sc.d.rounded_rectangle([*sc.P(30, 230), *sc.P(1070, 420)], sc.s(18), outline=sc.c("grn"), width=sc.lw)
        sc.text(900, 310, "prompt never", 18, "grn", "mm", "Bold"); sc.text(900, 340, "leaves the network", 18, "grn", "mm", "Bold")
        if label: sc.text(30, 545, "Open-weight = downloadable trained numbers → run it on your own machine", 17, "acc")
    else:
        sc.box(360, 80, 380, 100, "Is the data sensitive?", sub="IDs, passwords, code, exam papers", color="acc")
        sc.box(60, 330, 420, 100, "YES → self-hosted model", sub="or don't paste it at all", color="grn")
        sc.box(620, 330, 420, 100, "NO → approved tool", sub="still check its data settings", color="fg")
        sc.arrow((480, 180), (300, 330), "grn"); sc.arrow((620, 180), (820, 330))
        if label: sc.text(30, 545, "Would you email it to a stranger's company? If not, don't paste it", 17, "acc")


def cimg(out, stage, hl=None, zoom=False, light=False, label=True):
    return schem.render(draw, f"{out}/circ_{stage}_{hl}_{int(zoom)}_{int(light)}_{int(label)}.png", SPOTS, hl=hl, zoom=zoom, light=light, label=label, stage=stage)


def graph(out, light=False, size=(11, 5)):
    p = MPL_LIGHT if light else MPL_DARK
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    x = np.arange(len(MODELS)); w = 0.26
    for j, (b, c) in enumerate(zip(BITS, (p["red"], p["acc"], p["line"]))):
        vals = [mem_gb(m, b) for m, _ in MODELS]
        bars = ax.bar(x + (j - 1) * w, vals, w, color=c, label=f"{b}-bit weights")
        for bb, v in zip(bars, vals): ax.text(bb.get_x() + w / 2, v * 1.15, f"{v:g}", ha="center", color=p["fg"], fontsize=11)
    ax.axhline(GPU_GB, color=p["fg"], ls="--", lw=1.2); ax.text(-0.45, GPU_GB * 1.15, "one 80 GB data-centre GPU", color=p["fg"], fontsize=11)
    ax.axhline(16, color=p["mut"] if "mut" in p else p["fg"], ls=":", lw=1.2); ax.text(-0.45, 18.5, "16 GB laptop", color=p["fg"], fontsize=11)
    ax.set_yscale("log"); ax.set_ylim(0.6, 400); ax.set_xticks(x); ax.set_xticklabels([f"{m} B parameters" for m, _ in MODELS])
    ax.set_ylabel("Memory for weights (GB, log scale)"); ax.legend(facecolor=p["bg"], labelcolor=p["fg"], edgecolor=p["fg"], loc="upper left")
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


# ---------- long video
def long(v, out):
    v.free("When you paste a file into a chatbot, it doesn't stay on your phone. It gets read on a server, often in another country. "
           "That's why the government just told officials to keep sensitive data off unapproved A I. By the end you'll know exactly where a prompt goes, and how a model you host yourself avoids it.", [
        Frame(texts=[T("Your prompt →", 70, 200, 76, "fg"), T("someone else's server", 70, 310, 56, "red")], image=(cimg(out, "cloud", label=False), 820, 300, 1060)),
        Frame(texts=[T("Govt: keep sensitive", 70, 200, 70, "acc"), T("data off unapproved AI", 70, 300, 70, "acc")], image=(cimg(out, "news", label=False), 820, 300, 1060), weight=1.2)])
    v.focus("The news. In a written reply in the Lok Sabha, reported on thirty December, the electronics ministry said confidential and sensitive information cannot be uploaded to unapproved external A I platforms. "
            "It is not a ban on all A I. Departments can download Indian open weight models and run them on government owned computers to draft, summarise and translate.", "The News: MeitY's Reply", [
        (cimg(out, "news", "n_bar"), "!Barred: sensitive data on unapproved external AI"),
        (cimg(out, "news", "n_ok"), "Allowed: Indian open-weight models on govt infrastructure (AIKosh)"),
        (cimg(out, "news"), f"!IndiaAI Mission: ₹{OUTLAY:,} crore over {YEARS} years (approved Mar 2024)")])
    v.focus("So where does a prompt go? Your phone sends it over H T T P S, which locks it on the road. But at the provider's server it is unlocked, because the model has to read it to answer. "
            "G P Us generate the reply, and the chat can be kept in history or logs, under that company's policy.", "Where a Cloud AI Prompt Goes", [
        (cimg(out, "cloud", "you"), "You type or paste → text leaves your device"),
        (cimg(out, "cloud", "https"), "HTTPS: encrypted in transit (no one on the Wi-Fi can read it)"),
        (cimg(out, "cloud", "server"), "!Provider's server decrypts it: it has to, to answer"),
        (cimg(out, "cloud", "gpu"), "GPUs run the model → reply"),
        (cimg(out, "cloud", "logs"), "!Chat history / logs kept per the provider's policy")])
    v.reveal("That's the key idea. Encryption protects data in transit, between you and the server. It does not hide your data from the server itself. "
             "Once sensitive text is stored outside your control, you can't pull it back, and you depend on someone else's security.", "The Key Idea", [
        "!Encryption in transit ≠ secret from the destination", "Server must see plain text to run the model on it",
        "Stored copies: history, logs, backups", "!Outside your control → you can't delete or audit it yourself"], size=36)
    v.focus("The alternative is an open weight model. A model is really a huge file of trained numbers, the weights. If they're downloadable, you copy them once to your own server, "
            "and every prompt is answered inside your own network. Nothing goes out.", "Self-Hosted Open-Weight Model", [
        (cimg(out, "local", "l_dl"), "!Download the weights once"),
        (cimg(out, "local", "l_srv"), "Run the model on your own server / laptop"),
        (cimg(out, "local", "l_wall"), "!Prompts and answers stay inside the network")])
    v.table("But how big a computer do you need? Memory is parameters times bytes per weight. A seven billion parameter model at sixteen bit needs fourteen gigabytes, "
            "at four bit only three and a half, which fits a laptop. Seventy billion at sixteen bit needs one hundred forty gigabytes, two data centre G P Us.",
            "How Much Memory? (weights only)", ["Model", "16-bit", "8-bit", "4-bit", "Runs on"], ROWS,
            foot="Memory (GB) ≈ parameters (billions) × bits ÷ 8 • plus extra for the conversation", size=31)
    v.image("On this log scale you can see it: each halving of bits halves the memory. Shrinking weights to four bits, called quantization, is why seven billion parameter models now run on laptops, "
            "with a small loss in quality.", "Memory vs Model Size", graph(out), box=(140, 200, 1640))
    v.reveal("The maths. Seven billion times two bytes is fourteen gigabytes. Times half a byte, three point five. Seventy billion times two bytes is one hundred forty, "
             "divided by eighty gigabytes per G P U, round up, two G P Us. And the IndiaAI budget is about two thousand seventy four crore a year.", "Calculation", [
        f"7 B × 2 bytes (16-bit) = {mem_gb(7, 16):g} GB", f"!7 B × 0.5 byte (4-bit) = {mem_gb(7, 4):g} GB → laptop",
        f"70 B × 2 bytes = {mem_gb(70, 16):g} GB ÷ {GPU_GB} GB = {mem_gb(70, 16) / GPU_GB:.2f} → {GPUS_70B_16} GPUs",
        f"!IndiaAI: ₹{OUTLAY:,} crore ÷ {YEARS} years ≈ ₹{PER_YEAR:,.0f} crore / year"], size=35)
    v.reveal("Myths and facts. Myth: the government banned A I. No, only sensitive data on unapproved platforms. Myth: open weight means open source. Not always, the licence can still limit use. "
             "Myth: a local model is automatically safe. It still needs access control and updates. Fact: H T T P S alone doesn't keep a secret from the server.", "Myths vs Facts", [
        "✗ 'AI is banned for officials' → only sensitive data on unapproved AI", "✗ 'Open-weight = open-source' → licence may still restrict",
        "✗ 'Local = automatically secure' → still needs access control + patches", "!✓ HTTPS hides data from the network, not from the server"], size=32)
    v.focus("For students, the same rule works. Before pasting, ask: is this sensitive? Aadhaar numbers, passwords, your internship company's code, unpublished exam papers. "
            "If yes, use a model you run yourself, or don't paste it. If no, an approved tool is fine, but check its data settings.", "What Students Should Do", [
        (cimg(out, "check", "q_sens"), "!Sensitive? IDs, passwords, company code, exam papers"),
        (cimg(out, "check", "q_local"), "Yes → self-hosted model, or don't paste"),
        (cimg(out, "check", "q_tool"), "No → approved tool, check data / history settings")])
    v.free("Quick quiz. Your chat app uses H T T P S. Can the A I company read your prompt? Think. Yes. H T T P S locks it only on the way. The server unlocks it to answer.", [
        Frame(texts=[T("Quiz", 70, 180, 60, "acc"), T("Chat uses HTTPS.", 70, 300, 70, "fg"), T("Can the AI company read it?", 70, 400, 70, "fg")]),
        Frame(texts=[T("Quiz", 70, 180, 60, "acc"), T("Chat uses HTTPS.", 70, 300, 70, "fg"), T("Yes → server decrypts to answer", 70, 420, 64, "red")], weight=1.3)])
    v.outro("If you want the tech behind each headline without the jargon, subscribe, a new video lands every day. "
            "Next up: a wrist band that measures heart rate and oxygen with light and sends a fall alert, a full major project. The link is on screen.",
            "IoT Health Monitoring Wearable", "heart rate + SpO₂ + fall alert")


# ---------- Short
def short(v, out):
    v.free("H T T P S doesn't hide your prompt from the A I company. Here's why.", [
        Frame(texts=[T("HTTPS ≠ private", 540, 330, 120, "red", "mm"), T("FROM THE SERVER", 540, 470, 76, "fg", "mm")],
              image=(cimg(out, "cloud", label=False), 20, 760, 1040))])
    v.focus("It locks your text on the road. But the server unlocks it, because the model must read it to answer. That's why officials were told to keep sensitive files off unapproved A I.",
            None, [(cimg(out, "cloud", "https", zoom=True, label=False), "!Locked on the road"),
                   (cimg(out, "cloud", "server", zoom=True, label=False), "!Unlocked at the server")], size=52)
    v.free("Self hosted models keep it inside. Full video and free PDF on the channel, subscribe. H T T P S doesn't hide your prompt…", [
        Frame(texts=[T("Run it yourself", 540, 620, 100, "grn", "mm"), T("prompt stays inside", 540, 800, 70, "fg", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "The News"), ("p", "In a written reply in the Lok Sabha by Minister of State Jitin Prasada (reported 30 Dec 2026), the Ministry of Electronics and IT said that "
                                 "confidential and sensitive information cannot be uploaded to unapproved external AI platforms. This is not a ban on all external AI tools. "
                                 "Government departments can download Indian open-weight models developed under the IndiaAI Mission (named models include Sarvam AI, BharatGen and Soket AI) "
                                 "from the AIKosh platform and host them on government-owned infrastructure to draft, summarise and translate official documents. "
                                 f"The reason given is the privacy and security risk of data being stored or processed beyond government control. The IndiaAI Mission was approved in March 2024 "
                                 f"with an outlay of ₹{OUTLAY:,} crore over {YEARS} years (BW Businessworld; Elets eGov, 30 Dec 2026)."),
        ("image", cimg(out, "news", light=True), 160, None),
        ("h", "Where a Cloud AI Prompt Goes"), ("p", "The prompt leaves the device over HTTPS (TLS), which encrypts it in transit so nobody on the network can read it. At the provider's server "
                                                    "it is decrypted, because the model needs the plain text to compute an answer. The model runs on the provider's GPUs and the reply is sent back, "
                                                    "again over HTTPS. The conversation may be kept as history, logs or backups under the provider's policy, often in another country."),
        ("image", cimg(out, "cloud", light=True), 165, None),
        ("h", "Self-Hosted Open-Weight Models"), ("p", "A trained model is a large file of numbers (weights). An open-weight model publishes these weights, so an organisation can download them once "
                                                      "and run the model on its own server or laptop. Prompts and answers then never leave its network. Open-weight does not always mean open-source: "
                                                      "the licence may still restrict use. A local model still needs access control, logging and updates."),
        ("image", cimg(out, "local", light=True), 165, None),
        ("table", "Memory needed for the weights", ["Model", "16-bit", "8-bit", "4-bit", "Runs on"], ROWS, None,
         "Memory (GB) ≈ parameters (billions) × bits ÷ 8; the conversation (context) needs extra memory on top."),
        ("image", graph(out, light=True), 160),
        ("h", "Calculations"), ("bullets", [f"7 B × 2 bytes = {mem_gb(7, 16):g} GB; × 1 byte = {mem_gb(7, 8):g} GB; × 0.5 byte = {mem_gb(7, 4):g} GB",
                                           f"70 B × 2 bytes = {mem_gb(70, 16):g} GB; {mem_gb(70, 16):g} / {GPU_GB} = {mem_gb(70, 16) / GPU_GB:.2f} → {GPUS_70B_16} GPUs of {GPU_GB} GB",
                                           f"70 B at 4-bit = {mem_gb(70, 4):g} GB (fits one {GPU_GB} GB GPU)",
                                           f"IndiaAI Mission: ₹{OUTLAY:,} crore / {YEARS} = ₹{PER_YEAR:,.1f} crore per year"]),
        ("h", "Myths vs Facts"), ("bullets", ["Myth: AI is banned for officials. Fact: only sensitive data on unapproved external platforms is barred.",
                                             "Myth: open-weight = open-source. Fact: the licence may still limit use.",
                                             "Myth: a local model is automatically secure. Fact: it still needs access control and patches.",
                                             "Fact: HTTPS hides data from the network, not from the server that answers."]),
        ("h", "What Students Should Do"), ("image", cimg(out, "check", light=True), 150, None),
        ("bullets", ["Never paste Aadhaar numbers, passwords, OTPs, internship/company code or unpublished exam papers into a chatbot.",
                     "Use a self-hosted model for sensitive work, or redact the sensitive parts first.", "Check the tool's data, history and training settings."]),
        ("h", "Quick Quiz"), ("qa", [("Does HTTPS hide your prompt from the AI company?", "No. It encrypts it in transit; the server decrypts it to answer."),
                                    ("What is an open-weight model?", "A model whose trained weights can be downloaded and run on your own machine."),
                                    ("Memory for a 7 B model at 4-bit?", f"About {mem_gb(7, 4):g} GB for the weights."),
                                    ("What did MeitY bar?", "Uploading confidential or sensitive information to unapproved external AI platforms.")]),
        ("h", "Sources"), ("bullets", ["BW Businessworld, \"Govt Bars Sensitive Data On Unapproved AI Platforms, Backs Local Models\", 30 Dec 2026",
                                      "Elets eGov, \"IndiaAI models on government networks\" (MeitY Lok Sabha reply), 30 Dec 2026"]),
    ]
