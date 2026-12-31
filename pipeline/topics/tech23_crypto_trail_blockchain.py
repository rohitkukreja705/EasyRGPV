"""Trending Tech 23 [IT]: Delhi Police (IFSO) arrest 23 across 10 states/UTs over a suspected ≈ ₹8,000 crore USDT trail from cyber-fraud money (30 Dec 2026) —
how a blockchain records every transfer (public ledger, addresses & signatures, hash-linked blocks, SHA-256 avalanche), why crypto is traceable
(follow the address graph to a KYC exchange), mule accounts → layering → USDT, and how students stay safe (never rent your account)."""
import hashlib
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Tech23_Crypto_Trail_Blockchain",
    tag="TRENDING TECH  •  23  •  IT  •  BLOCKCHAIN",
    stag="TRENDING TECH • 23",
    pdf_title="Trending Tech 23: The ₹8,000 Crore Crypto Trail — How a Blockchain Records Every Transfer and Why Police Can Follow It",
    pdf_sub="EasyRGPV • Trending Tech (IT) • Explainer notes",
)

# ---------- facts (PTI via Free Press Journal 30 Dec 2026; Crypto Times 30 Dec 2026; Oneindia, Newsdrum 30 Dec 2026)
ARRESTS, STATES, TRAIL_CR = 23, 10, 8096       # suspected trail: "over ₹8,000 crore" (PTI: ₹8,096.56 crore, ≈ 88 crore USDT)
USDT_CR = 88
RATE = TRAIL_CR / USDT_CR                       # implied ₹ per USDT


# ---------- toy blockchain (real SHA-256)
def h(s): return hashlib.sha256(s.encode()).hexdigest()


TXS = ["Mule-A → W1: 5,000 USDT", "W1 → W2: 4,990 USDT", "W2 → Exchange-X: 4,980 USDT"]


def chain(txs):
    prev, out = "0" * 64, []
    for i, t in enumerate(txs):
        hh = h(f"{i}|{prev}|{t}"); out.append((i, prev, t, hh)); prev = hh
    return out


CH = chain(TXS)
NEW_TX = "W1 → W2: 1 USDT"
TAMPER = [CH[0], (1, CH[1][1], NEW_TX, h(f"1|{CH[1][1]}|{NEW_TX}")), CH[2]]   # edit block 1 only; block 2 still stores the old hash


def bits_diff(a, b): return bin(int(a, 16) ^ int(b, 16)).count("1")


AVAL = bits_diff(h("W1 → W2: 4,990 USDT"), h("W1 → W2: 4,991 USDT"))
HROWS = [[f"Block {i}", p[:8] + "…", t, x[:8] + "…"] for i, p, t, x in CH]


def selfcheck():
    assert 85 < RATE < 100                                  # ≈ ₹92 per USDT, consistent with ≈ $1 and the rupee rate
    for (i, p, t, x), (_, p2, _, x2) in zip(CH[1:], CH[:-1]): assert p == x2   # each block stores the previous hash
    assert TAMPER[1][3] != CH[1][3] and TAMPER[2][1] != TAMPER[1][3]                     # edited block no longer matches the next block's prev
    assert 100 < AVAL < 156                                 # ≈ half of 256 bits flip for a one-digit change
    assert len(CH[0][3]) == 64 and 2 ** 256 > 1e77


# ---------- diagrams
SPOTS = {"victim": (110, 140, 85), "mule": (330, 140, 90), "layer": (560, 140, 95), "usdt": (790, 140, 95), "abroad": (990, 140, 75),
         "b0": (190, 280, 135), "b1": (550, 280, 135), "b2": (910, 280, 135),
         "w1": (420, 300, 75), "w2": (640, 300, 75), "ex": (900, 300, 110), "kyc": (900, 450, 110)}


def draw(sc, stage="flow", label=True, tamper=False):
    if stage == "flow":
        for x, (t, sub, c) in zip((30, 240, 460, 690, 910), [("Victim", "scam / fake job", "fg"), ("Mule account", "rented bank a/c", "red"),
                                                              ("Layering", "many accounts", "red"), ("→ USDT", "cash to crypto", "red"), ("Abroad", "masterminds", "red")]):
            sc.box(x, 90, 180 if x < 910 else 160, 100, t, sub=sub, color=c)
        for a, b in ((210, 240), (420, 460), (640, 690), (870, 910)): sc.arrow((a, 140), (b, 140), "red")
        sc.text(550, 290, f"Delhi Police IFSO: {ARRESTS} arrested in {STATES} states/UTs", 24, "acc", "mm", "Bold")
        sc.text(550, 350, f"Suspected trail ≈ ₹{TRAIL_CR:,} crore in USDT (≈ {USDT_CR} crore USDT)", 20, "fg", "mm")
        sc.text(550, 400, "Police: suspected transaction value, not money proven lost", 15, "mut", "mm")
    elif stage == "chain":
        data = TAMPER if tamper else CH
        for k, (i, p, t, x) in enumerate(data):
            bx = 40 + k * 360; bad = tamper and k >= 1
            sc.box(bx, 190, 300, 180, "", color="red" if bad else "acc")
            sc.text(bx + 150, 215, f"Block {i}", 20, "red" if bad else "acc", "mm", "Bold")
            sc.text(bx + 15, 260, f"prev: {p[:10]}…", 14, "mut", "lm"); sc.text(bx + 15, 300, t, 12, "fg", "lm")
            sc.text(bx + 15, 340, f"hash: {x[:10]}…", 14, "red" if bad else "grn", "lm", "Bold")
            if k: sc.arrow((bx - 60, 280), (bx, 280), "red" if bad else "acc")
        if tamper:
            sc.text(550, 440, "Block 1 edited → its hash changed →", 16, "red", "mm")
            sc.text(550, 470, "block 2's 'prev' no longer matches → everyone sees the edit", 16, "red", "mm")
        else:
            sc.text(550, 440, "Each block stores the previous block's SHA-256 hash → a chain", 17, "fg", "mm")
    elif stage == "trace":
        nodes = [(170, "Mule-A", "bank → P2P", "red"), (420, "W1", "wallet", "fg"), (640, "W2", "wallet", "fg"), (900, "Exchange", "KYC", "acc")]
        for x, t, sub, c in nodes: sc.box(x - 90, 250, 180 if t != "Exchange" else 220, 100, t, sub=sub, color=c)
        for a, b in ((260, 330), (510, 550), (730, 790)): sc.arrow((a, 300), (b, 300), "acc")
        sc.text(550, 150, "Public ledger: anyone can follow address → address", 22, "acc", "mm", "Bold")
        sc.box(790, 410, 220, 90, "KYC record", sub="PAN • Aadhaar • bank", color="grn"); sc.arrow((900, 350), (900, 410), "grn")
        sc.text(80, 440, "Addresses are names-free,", 18, "fg", "lm"); sc.text(80, 475, "but the exits are not", 18, "acc", "lm", "Bold")
    else:
        for x, (t, sub) in zip((60, 435, 810), [("Never rent", "your bank / UPI account"), ("Never sell", "your KYC / exchange login"), ("Report", "1930 • cybercrime.gov.in")]):
            sc.box(x, 230, 230, 100, t, sub=sub, color="grn" if x == 810 else "acc")
        sc.text(550, 430, "'Earn ₹5,000 for lending your account' = becoming a money mule", 19, "red", "mm", "Bold")
    if label:
        msg = {"flow": "Fraud money hops: victim → mule accounts → many accounts → cash → USDT → abroad",
               "chain": "Change one old record and every hash after it breaks" if tamper else "A blockchain is a shared notebook where every page locks the page before it",
               "trace": "Crypto is pseudonymous, not anonymous: the trail is public forever",
               "safe": "The weakest link is a student who lends an account for a small commission"}[stage]
        sc.text(30, 545, msg, 17, "red" if (stage == "chain" and tamper) else "acc")


def cimg(out, hl=None, zoom=False, light=False, label=True, stage="flow", tamper=False):
    tag = f"{hl}_{int(zoom)}_{int(light)}_{int(label)}_{stage}_{int(tamper)}"
    return schem.render(draw, f"{out}/circ_{tag}.png", SPOTS, hl=hl, zoom=zoom, light=light, label=label, stage=stage, tamper=tamper)


def graph(out, light=False, size=(11, 5)):
    p = MPL_LIGHT if light else MPL_DARK
    a, b = h("W1 → W2: 4,990 USDT"), h("W1 → W2: 4,991 USDT")
    ba = np.array([int(c) for c in bin(int(a, 16))[2:].zfill(256)]); bb = np.array([int(c) for c in bin(int(b, 16))[2:].zfill(256)])
    diff = (ba != bb).reshape(8, 32)
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    ax.imshow(diff, cmap=plt.matplotlib.colors.ListedColormap([p["bg"], p["acc"]]), aspect="auto")
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(f"'4,990' → '4,991': {AVAL} of 256 hash bits flipped (yellow) — about half, unpredictably", color=p["fg"], fontsize=14)
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


# ---------- long video
def long(v, out):
    v.free("Fraudsters turned cyber crime money into crypto, thinking it was untraceable. Delhi Police still followed a trail of about eight thousand crore rupees, and arrested twenty three people in ten states. "
           "The reason is the blockchain itself. By the end you will know how it records every transfer, and how to never get trapped as a money mule.", [
        Frame(texts=[T(f"≈ ₹{TRAIL_CR:,} crore", 70, 220, 92, "acc"), T("crypto trail followed", 70, 340, 52, "fg")], image=(cimg(out), 820, 320, 1060)),
        Frame(texts=[T(f"{ARRESTS} arrested • {STATES} states", 70, 220, 66, "fg"), T("Delhi Police • 30 Dec 2026", 70, 330, 46, "mut")],
              image=(cimg(out, stage="trace"), 820, 320, 1060), weight=1.3)])
    v.focus("According to police, it worked in three stages. Money from fraud victims first landed in mule accounts, bank accounts rented from ordinary people. "
            "Then it was layered across many accounts, withdrawn as cash, and converted into U S D T, a stable coin worth about one dollar, which moves between digital wallets without any bank.",
            "How the Money Moved", [
        (cimg(out, "mule"), "!Stage 1: mule accounts collect victims' money"),
        (cimg(out, "layer"), "Stage 2: layering across many accounts + cash"),
        (cimg(out, "usdt"), f"!Stage 3: cash → USDT (≈ ₹{RATE:.0f} per coin here) → wallets"),
        (cimg(out, "abroad"), "Then to masterminds, in India or abroad")])
    v.focus("So what is a blockchain? Think of a notebook copied on thousands of computers. Each page is a block of transactions. "
            "And every page carries a fingerprint of the page before it, called a hash. That link is what makes it a chain.",
            "Blockchain = Linked Pages", [
        (cimg(out, "b0", stage="chain"), "!Block = a page of transactions"),
        (cimg(out, "b1", stage="chain"), "Each block stores the previous block's hash"),
        (cimg(out, "b2", stage="chain"), "!Thousands of copies → no single owner")])
    v.image("A hash, here S H A two fifty six, turns any text into a two hundred fifty six bit fingerprint. Change just one digit, four nine nine zero to four nine nine one, "
            f"and {AVAL} of the two hundred fifty six bits flip. You can't predict which, so you can't fake it.", "The Fingerprint: SHA-256", graph(out), box=(140, 210, 1640))
    v.focus("Now try to cheat. Change an old transfer in block one, so it says one coin instead of four thousand nine hundred ninety. Block one's hash changes completely. "
            "Block two still points to the old hash, so the chain breaks, and every other copy disagrees with yours. Old records can't be quietly edited.",
            "Why You Can't Rewrite History", [
        (cimg(out, "b1", stage="chain", tamper=True), "!Edit block 1 → its hash changes"),
        (cimg(out, "b2", stage="chain", tamper=True), "Block 2's 'prev' no longer matches → broken"),
        (cimg(out, "b0", stage="chain", tamper=True), "!Other copies reject it → history is permanent")])
    v.reveal("And who signs a transfer? Your wallet holds a private key. A transfer is signed with it, and anyone can check the signature with the public address, without ever seeing the key. "
             "So the ledger proves which address sent what, to whom, and when. Forever.", "Addresses + Signatures", [
        "!Private key: secret, signs the transfer", "Public address: like an account number, visible to all",
        "Anyone can verify the signature, nobody can forge it", "!Ledger shows: from → to → amount → time, forever"], size=34)
    v.focus("This is why tracing works. Investigators follow the coins from address to address on the public ledger. Addresses have no names, but money must exit somewhere, usually an exchange. "
            "Indian exchanges do K Y C with PAN and bank details, and mule accounts are in real names. Those exits reveal the people.",
            "How Police Follow the Trail", [
        (cimg(out, "w1", stage="trace"), "Wallet → wallet hops are all public"),
        (cimg(out, "ex", stage="trace"), "!Exit to an exchange or a P2P seller"),
        (cimg(out, "kyc", stage="trace"), "!KYC: PAN + Aadhaar + bank → a real person")])
    v.table("Here is a toy chain you can show in a viva. Each block's previous hash equals the hash of the block before it. These are real S H A two fifty six values, shortened.",
            "Toy Chain (real SHA-256, first 8 hex digits)", ["Block", "Prev hash", "Transaction", "Its hash"], HROWS,
            foot="Change any transaction and its hash and every later 'prev' stop matching", size=28)
    v.reveal("Myths. Crypto is anonymous? No, it is pseudonymous, every transfer is public forever. Crypto is illegal in India? No, it is not banned, but gains are taxed at thirty percent with one percent T D S. "
             "And lending your account for a commission is harmless? No, that is exactly how a money mule is made, and mule account holders get arrested too.", "Myths vs Facts", [
        "!Myth: crypto is anonymous → Fact: pseudonymous, public forever", "Myth: crypto is banned → Fact: legal, taxed 30 % + 1 % TDS",
        "Myth: renting my account is harmless → Fact: that's a money mule", "!Fact: exits via KYC exchanges + real-name banks reveal people"], size=31)
    v.focus("So stay safe. Never rent out your bank or U P I account, never sell your exchange login, and if someone offers easy money for using your account, report it. "
            "If you are cheated, call nineteen thirty immediately, or report on cybercrime dot gov dot in.", "Stay Safe", [
        (cimg(out, stage="safe"), "!Never rent your account or sell your KYC"),
        (cimg(out, stage="safe"), "!Cheated? 1930 or cybercrime.gov.in, fast")])
    v.outro("If you want the tech behind every scam headline explained simply, subscribe, there is a new video every day. "
            "Next up: home automation with an E S P thirty two, control your room's lights from your phone. The link is on screen.",
            "ESP32 Home Automation", "Relay + phone app, build it yourself")


# ---------- Short
def short(v, out):
    v.free("Crypto is not anonymous. Police just followed an eight thousand crore rupee trail.", [
        Frame(texts=[T("CRYPTO =", 540, 330, 110, "fg", "mm"), T("NOT ANONYMOUS", 540, 480, 100, "acc", "mm")],
              image=(cimg(out, stage="trace", label=False), 20, 760, 1040))])
    v.free("Every transfer is written on a public ledger, and every block locks the one before it with a hash. Edit one old record, and the whole chain breaks.", [
        Frame(texts=[T("Public ledger", 540, 520, 110, "acc", "mm"), T("every transfer, forever", 540, 680, 70, "fg", "mm")]),
        Frame(texts=[T("Edit 1 record", 540, 480, 110, "fg", "mm"), T("→ chain BREAKS", 540, 640, 110, "red", "mm")],
              image=(cimg(out, stage="chain", tamper=True, label=False), 20, 880, 1040))])
    v.free("The exit is an exchange with your PAN. Never rent your account. Full video and free PDF on the channel. And remember, crypto is not anonymous…", [
        Frame(texts=[T("Exit = KYC", 540, 640, 130, "acc", "mm"), T("Never rent", 540, 820, 100, "red", "mm"), T("your account", 540, 950, 80, "fg", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "The news"), ("p", f"On 30 December 2026 the IFSO unit of Delhi Police's Special Cell said it had arrested {ARRESTS} people after raids across {STATES} states and Union Territories, "
                                 f"in a probe into cyber-fraud money converted into the stablecoin USDT. Police described a suspected crypto transaction trail of over ₹8,000 crore "
                                 f"(PTI: ₹{TRAIL_CR:,}.56 crore, about {USDT_CR} crore USDT) — a suspected transaction value, not money proven lost. According to police, victims' money was collected in "
                                 "mule bank accounts, layered across several accounts and withdrawn, then converted into USDT and moved between digital wallets, allegedly to masterminds in India or abroad "
                                 "(PTI via Free Press Journal 30 Dec 2026; Crypto Times 30 Dec 2026)."),
        ("image", cimg(out, light=True), 170, None),
        ("h", "What a blockchain is"), ("bullets", ["A ledger (list of transactions) copied on thousands of independent computers (nodes).",
                                                    "Transactions are grouped into blocks; each block contains the hash of the previous block, forming a chain.",
                                                    "A hash function (SHA-256) maps any input to a fixed 256-bit value; a tiny input change changes about half the bits.",
                                                    "Changing an old transaction changes that block's hash, so every later block's 'previous hash' stops matching and honest nodes reject it.",
                                                    "Transfers are signed with the sender's private key; anyone can verify the signature with the public address."]),
        ("table", "Toy chain (real SHA-256, first 8 hex digits)", ["Block", "Prev hash", "Transaction", "Its hash"], HROWS, None,
         "Block i hash = SHA-256(\"i|prev|transaction\"). Block 0's 'prev' is 64 zeros."),
        ("image", cimg(out, light=True, stage="chain", tamper=True), 165, None),
        ("h", "Avalanche effect"), ("p", f"SHA-256('W1 → W2: 4,990 USDT') and SHA-256('W1 → W2: 4,991 USDT') differ in {AVAL} of 256 bits. "
                                         f"There are 2<super>256</super> ≈ 1.16 × 10<super>77</super> possible hashes, so finding a different record with the same hash is not practical."),
        ("image", graph(out, light=True), 160),
        ("h", "Why crypto can be traced"), ("p", "Addresses carry no names (pseudonymous), but every transfer between addresses is public and permanent. Investigators follow the address graph "
                                                 "until the coins reach an exit: an exchange or a peer-to-peer seller who pays rupees into a bank account. Indian exchanges perform KYC (PAN, Aadhaar, bank account), "
                                                 "and mule bank accounts are in real names, so the exits identify people."),
        ("image", cimg(out, light=True, stage="trace"), 160, None),
        ("h", "Myths vs facts"), ("bullets", ["Crypto is pseudonymous, not anonymous: the full history is public.",
                                             "Crypto is not banned in India; gains on virtual digital assets are taxed at 30 % with 1 % TDS on transfers.",
                                             "Renting your bank, UPI or exchange account for a commission makes you a money mule, which is a criminal offence.",
                                             "A blockchain record cannot be quietly edited, because every later hash would break."]),
        ("h", "Stay safe"), ("bullets", ["Never rent, sell or 'lend' your bank account, UPI ID, SIM or exchange login.",
                                        "Ignore 'part-time job: receive and forward money' offers.",
                                        "If cheated, call 1930 at once or report at cybercrime.gov.in; speed lets money be frozen."]),
        ("h", "Quiz"), ("qa", [("Why is a blockchain hard to rewrite?", "Each block stores the previous block's hash; editing one changes its hash and breaks all later links."),
                              ("What is a hash?", "A fixed-length fingerprint (256 bits for SHA-256) of any data; a tiny change gives a completely different value."),
                              ("Is crypto anonymous?", "No, pseudonymous: addresses have no names, but all transfers are public and exits usually require KYC."),
                              ("What is a money mule?", "A person whose bank or crypto account is used to receive and pass on fraud money."),
                              ("What is USDT?", "A stablecoin designed to stay at about 1 US dollar, moved between wallets on blockchains.")]),
        ("h", "Sources"), ("bullets", ["Free Press Journal (PTI), 'Delhi Cyber Fraud: Police Bust Major Cryptocurrency Network, Arrest 23 Across 10 States And UTs', 30 Dec 2026",
                                      "Crypto Times, 'India's Delhi Police Arrest 23 Over Suspected ₹8,000 Crore USDT Trail', 30 Dec 2026",
                                      "Oneindia, 'Rs 8,096 Crore Crypto-Hawala Trail Exposed: Delhi Police Arrests 23', 30 Dec 2026"]),
    ]
