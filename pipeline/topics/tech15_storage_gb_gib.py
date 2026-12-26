"""Trending Tech 15 [CSE] (evergreen backup): why a 64 GB phone shows only ~52 GB — GB vs GiB, system partition, 4 KB blocks."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Tech15_Storage_GB_GiB",
    tag="TRENDING TECH  •  15  •  CSE  •  WHERE DID MY GB GO?",
    stag="TRENDING TECH • 15",
    pdf_title="Trending Tech 15: Why Does a 64 GB Phone Show Only ~52 GB? (GB vs GiB, System Space, Blocks)",
    pdf_sub="EasyRGPV • Trending Tech (CSE) • Explainer notes",
)

# ---------- data (all exact arithmetic; the system size is an example — it differs by phone)
DEC, BIN = 1000 ** 3, 1024 ** 3


def shown(gb): return gb * DEC / BIN                       # marketed GB → what a 1024-based OS shows


def gap(n): return 1 - (1000 / 1024) ** n                  # missing fraction for prefix power n (K=1, M=2, G=3, T=4)


SIZES = [("16 GB pen drive", 16), ("32 GB", 32), ("64 GB", 64), ("128 GB", 128), ("256 GB", 256), ("1 TB SSD", 1000)]
ROWS = [[n, f"{g * DEC:,}", f"{shown(g):.1f} GB", f"{g - shown(g):.1f} GB"] for n, g in SIZES]
PHONE, SYS_EX = 64, 12                                     # example: system (OS + built-in apps) ≈ 12 GB
USER_EX = PHONE - SYS_EX                                    # 52 GB
BLOCK, NFILES, FSIZE = 4096, 1000, 100
DATA_B, DISK_B = NFILES * FSIZE, NFILES * BLOCK             # 100,000 B vs 4,096,000 B
LINES10, LINES30, LINES32 = 2 ** 10, 2 ** 30, 2 ** 32


def selfcheck():
    assert abs(shown(64) - 59.6046) < 1e-3 and abs(shown(1000) - 931.32) < 0.01
    assert abs(gap(1) - 0.0234) < 1e-3 and abs(gap(3) - 0.0687) < 1e-3 and abs(gap(4) - 0.0905) < 1e-3
    assert USER_EX == 52 and DATA_B == 100_000 and DISK_B == 4_096_000
    assert LINES10 == 1024 and LINES30 == BIN and LINES32 == 4 * BIN


# ---------- diagrams
SPOTS = {"box": (190, 250, 120), "div": (560, 250, 120), "win": (920, 250, 120),
         "sys": (130, 250, 110), "user": (640, 250, 150), "blk": (130, 250, 80), "row": (550, 250, 200)}


def draw(sc, view="units", label=True):
    d = sc.d
    if view == "units":
        sc.box(40, 180, 300, 140, "64 GB on the box", sub="64 × 1000 × 1000 × 1000 bytes")
        sc.box(420, 180, 280, 140, "÷ 1024^3", sub="= ÷ 1,073,741,824", color="acc")
        sc.box(780, 180, 280, 140, f"{shown(64):.1f} GB", sub="what Windows shows", color="meter")
        sc.arrow((340, 250), (420, 250)); sc.arrow((700, 250), (780, 250))
        sc.text(550, 410, "Seller counts in 1000s (decimal)   •   Windows counts in 1024s (binary)", 16, "fg", "mm")
        sc.text(550, 450, "Nothing is lost: same bytes, different unit", 15, "mut", "mm")
        if label: sc.text(30, 535, f"64,000,000,000 bytes = {shown(64):.1f} GiB  (~{gap(3) * 100:.0f} % 'missing')", 17, "acc")
    elif view == "bar":
        x0, x1, y0, y1 = 60, 1040, 190, 310; xs = x0 + (x1 - x0) * SYS_EX / PHONE
        d.rectangle([*sc.P(x0, y0), *sc.P(xs, y1)], fill=sc.c("red")); d.rectangle([*sc.P(xs, y0), *sc.P(x1, y1)], fill=sc.c("meter"))
        d.rectangle([*sc.P(x0, y0), *sc.P(x1, y1)], outline=sc.c("fg"), width=sc.lw)
        sc.text((x0 + xs) / 2, 250, f"System ≈ {SYS_EX}", 16, (20, 20, 20), "mm", "Bold")
        sc.text((xs + x1) / 2, 250, f"Space for you ≈ {USER_EX} GB", 20, (255, 255, 255), "mm", "Bold")
        sc.text(x0, 160, f"{PHONE} GB phone (example)", 16, "fg"); sc.text(x0, 350, "Android / iOS + built-in apps + recovery copy", 14, "red")
        sc.text(x0, 380, "Size differs by phone: check Settings → Storage → System", 14, "mut")
        if label: sc.text(30, 535, f"{PHONE} GB − ≈{SYS_EX} GB system = ≈{USER_EX} GB for photos and apps", 17, "acc")
    else:  # blocks
        for i in range(8):
            x = 70 + i * 120; d.rectangle([*sc.P(x, 190), *sc.P(x + 100, 310)], outline=sc.c("fg"), width=sc.lw)
            sc.text(x + 50, 330, "4 KB", 12, "mut", "mm")
        d.rectangle([*sc.P(70, 190), *sc.P(78, 310)], fill=sc.c("acc"))
        sc.text(70, 160, "1-byte file", 16, "acc"); sc.text(190, 160, "→ still takes one whole 4 KB block", 16, "fg")
        sc.text(70, 400, f"{NFILES:,} files × {FSIZE} bytes = {DATA_B / 1e3:.0f} KB of data", 16, "fg")
        sc.text(70, 440, f"on disk: {NFILES:,} × 4,096 = {DISK_B / 1e6:.1f} MB", 16, "red")
        if label: sc.text(30, 535, "'Size' vs 'Size on disk': storage is handed out in blocks", 17, "acc")


def cimg(out, view="units", hl=None, zoom=False, light=False, label=True):
    return schem.render(draw, f"{out}/d_{view}_{hl}_{int(zoom)}_{int(light)}_{int(label)}.png", SPOTS, hl=hl, zoom=zoom, light=light,
                        label=label, view=view)


def graph(out, light=False, size=(11, 5)):
    p = MPL_LIGHT if light else MPL_DARK
    names = ["KB", "MB", "GB", "TB", "PB"]; g = [gap(n) * 100 for n in range(1, 6)]
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    bars = ax.bar(names, g, color=[p["line"]] * 2 + [p["acc"]] + [p["line"]] * 2)
    for b, val in zip(bars, g): ax.text(b.get_x() + b.get_width() / 2, val + 0.3, f"{val:.1f} %", ha="center", color=p["fg"], fontsize=13)
    ax.set_ylabel("'Missing' when shown in 1024s (%)"); ax.set_ylim(0, 14); ax.set_xlabel("Unit")
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


# ---------- long video
def long(v, out):
    v.free(f"You buy a sixty four gigabyte phone, and only about fifty two is free for you. A sixty four gigabyte pen drive shows fifty nine point six on Windows. "
           f"Nobody stole your storage. By the end you will know the three reasons, with the exact maths, and how to check your own phone.", [
        Frame(texts=[T("64 GB phone", 70, 200, 80, "fg"), T("→ ≈ 52 GB for you?", 70, 320, 60, "acc")], image=(cimg(out, "bar"), 820, 320, 1060)),
        Frame(texts=[T("3 reasons", 70, 200, 84, "acc"), T("+ the exact maths", 70, 320, 56, "mut")], image=(cimg(out), 820, 320, 1060), weight=1.3)])
    v.focus("Reason one is the unit. The seller counts in thousands: one gigabyte is a thousand times a thousand times a thousand bytes. "
            "Windows counts in ten twenty fours. Divide sixty four billion bytes by about one point zero seven billion, and you get fifty nine point six.",
            "Reason 1: 1000 vs 1024", [
        (cimg(out, hl="box"), "!Box: 64 × 1000³ = 64,000,000,000 bytes".replace("³", " × 1000 × 1000")),
        (cimg(out, hl="div"), "Windows divides by 1024 × 1024 × 1024"), (cimg(out, hl="win"), f"!Shows {shown(64):.1f} GB: same bytes, different unit")])
    v.reveal("Why ten twenty four at all? Memory is addressed with binary wires. Ten address lines can pick two to the power ten locations, which is ten twenty four, "
             "so engineers called it a kilo. Thirty lines give exactly one gibibyte. In nineteen ninety eight the I E C gave the binary units their own names: "
             "kibibyte, mebibyte, gibibyte.", "Why Computers Like 1024", [
        f"10 address lines → 2¹⁰ = {LINES10:,} locations → 'kilo'".replace("¹⁰", "^10"),
        f"30 lines → 2^30 = {LINES30:,} bytes = 1 GiB", f"32-bit address → 2^32 bytes = 4 GiB (the old 32-bit RAM limit)",
        "!1998: IEC names KiB, MiB, GiB for the 1024-based units", "RAM is sold in binary: 8 GB RAM = 8 GiB"], size=34)
    v.table("Here is the gap for common sizes. The bigger the drive, the more it looks like you lost. A one terabyte S S D shows nine hundred thirty one on Windows. "
            "That is sixty nine gigabytes of 'missing' space that was never there in the first place.", "Box vs Windows (binary)", ["Drive", "Bytes", "Windows shows", "'Missing'"],
            ROWS, foot="Shown = bytes ÷ 1,073,741,824.  macOS, iPhone and most new Android phones count in 1000s instead")
    v.image("The gap grows with every prefix. Kilo is only two point three percent, giga is about seven percent, tera is about nine percent. "
            "So with bigger drives, the confusion gets bigger.", "The Gap Grows", graph(out), box=(140, 210, 1640))
    v.focus(f"Reason two is the biggest on phones: the system. The operating system, built-in apps and a recovery copy live on the same storage. "
            f"On this example phone that takes about twelve gigabytes, leaving about fifty two for you. The real size differs by phone, so open Settings, Storage, and look at System.",
            "Reason 2: The System", [
        (cimg(out, "bar", hl="sys"), f"!System (OS + built-in apps) ≈ {SYS_EX} GB (example)"),
        (cimg(out, "bar", hl="user"), f"Left for photos and apps ≈ {USER_EX} GB"),
        (cimg(out, "bar"), "!Check yours: Settings → Storage → System")])
    v.focus(f"Reason three is small but sneaky: blocks. Storage is handed out in fixed blocks, usually four kilobytes. A one byte file still takes one whole block. "
            f"A thousand tiny files of a hundred bytes hold a hundred kilobytes of data, but take four point one megabytes on disk.", "Reason 3: 4 KB Blocks", [
        (cimg(out, "blocks", hl="blk"), "!1 byte file → one full 4 KB block"),
        (cimg(out, "blocks", hl="row"), f"{NFILES:,} × 100 B = 100 KB data → {DISK_B / 1e6:.1f} MB on disk")])
    v.reveal(f"The calculation. Sixty four billion divided by two to the power thirty is fifty nine point six. "
             f"The gap at the giga level is one minus point nine seven six six cubed, about six point nine percent. And a thousand files times four zero nine six bytes "
             f"is four point zero nine six megabytes.", "Calculation", [
        f"64,000,000,000 ÷ 1,073,741,824 = {shown(64):.2f}", f"Gap at giga = 1 − (1000/1024)^3 = {gap(3) * 100:.1f} %",
        f"1 TB: 10^12 ÷ 2^30 = {shown(1000):.1f}", f"!Blocks: {NFILES:,} × 4,096 B = {DISK_B:,} B ≈ {DISK_B / 1e6:.1f} MB"], size=36)
    v.reveal("Myths. My phone is fake because it shows less? No, the bytes are all there. Deleting the system frees space? No, it is protected, and you should not try. "
             "Clearing cache gives back system space? It frees app data, not the system itself.", "Myths vs Facts", [
        "✗ Shows less = fake storage  →  ✓ same bytes, different unit + system space",
        "✗ Delete system files to get space  →  ✓ protected, needed to boot",
        "!✗ Cache = system  →  ✓ cache is app data; clearing it frees some space"], size=34)
    v.reveal("Quick quiz. A five hundred twelve gigabyte S S D: what does Windows show? Five hundred twelve billion divided by two to the power thirty. "
             "The answer is about four hundred seventy seven gigabytes. Did you get it? Tell me in the comments.", "Quick Quiz", [
        "512 GB SSD → Windows shows ?", "512,000,000,000 ÷ 1,073,741,824", f"!= {shown(512):.1f} GB"], size=42)
    v.outro("If you like knowing what really happens inside your phone, subscribe, a new explainer comes out every day. Next up: a touch-free hand sanitizer "
            "that gives one fixed spray using a five five five timer. The link is on screen.", "Touch-Free Sanitizer", "IR + 555 one-shot + relay pump")


# ---------- Short
def short(v, out):
    v.free("Sixty four gigabyte pen drive. Windows says fifty nine point six. Where did four gigabytes go?", [
        Frame(texts=[T("64 GB → 59.6?", 540, 330, 110, "acc", "mm"), T("where did 4.4 GB go?", 540, 480, 70, "fg", "mm")],
              image=(cimg(out, label=False), 20, 760, 1040))])
    v.free("Nowhere. The box counts a gigabyte as a thousand cubed bytes. Windows counts ten twenty four cubed.", [
        Frame(texts=[T("box: 1000^3", 540, 600, 120, "fg", "mm"), T("Windows: 1024^3", 540, 780, 110, "acc", "mm")]),
        Frame(texts=[T("same bytes", 540, 600, 120, "acc", "mm"), T("different unit", 540, 780, 100, "fg", "mm")])])
    v.free("On phones, the system takes the rest. Full video and free PDF on the channel. Sixty four gigabytes…", [
        Frame(texts=[T("phone: − system", 540, 600, 100, "fg", "mm"), T("≈ 52 GB for you", 540, 780, 100, "acc", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "The question"), ("p", f"A 64 GB phone usually leaves only around 52 GB for the user, and a 64 GB pen drive shows {shown(64):.1f} GB on Windows. "
                                     "Three things explain it: decimal vs binary units, the system partition, and block allocation."),
        ("h", "Reason 1: 1000 vs 1024"), ("image", cimg(out, light=True), 140, None),
        ("p", "Storage makers use SI (decimal) prefixes: 1 GB = 10<super>9</super> bytes. Windows divides by 2<super>30</super> = 1,073,741,824 "
              "but still writes 'GB'. The correct names for binary units are KiB, MiB, GiB, TiB (IEC, 1998). Binary units come from addressing: "
              "n address lines select 2<super>n</super> locations, so 10 lines give 1,024 and 30 lines give exactly 1 GiB. "
              "macOS, iPhone and most new Android phones count storage in 1000s."),
        ("table", "Box vs Windows", ["Drive", "Bytes", "Windows shows", "'Missing'"], ROWS, None, "Shown = bytes ÷ 1,073,741,824."),
        ("h", "The gap grows with each prefix"), ("image", graph(out, light=True), 140),
        ("h", "Reason 2: the system"), ("image", cimg(out, "bar", light=True), 140, None),
        ("p", "The operating system, built-in apps and recovery data occupy part of the same storage. The size depends on the phone and OS version; "
              "see Settings → Storage → System. In the example above, 12 GB of a 64 GB phone leaves about 52 GB."),
        ("h", "Reason 3: blocks"), ("image", cimg(out, "blocks", light=True), 140, None),
        ("p", f"File systems allocate space in blocks (clusters), commonly 4 KB. A 1-byte file uses a full block. {NFILES:,} files of {FSIZE} bytes "
              f"hold {DATA_B:,} bytes of data but occupy {DISK_B:,} bytes on disk. Windows shows this as 'Size' vs 'Size on disk'."),
        ("h", "Calculations"), ("bullets", [f"64 × 10^9 ÷ 2^30 = {shown(64):.2f}", f"Gap: K {gap(1) * 100:.1f} %, M {gap(2) * 100:.1f} %, "
                                           f"G {gap(3) * 100:.1f} %, T {gap(4) * 100:.1f} %", f"1 TB → {shown(1000):.1f} (Windows)",
                                           f"512 GB → {shown(512):.1f} (quiz answer)", f"32-bit addresses → 2^32 = {LINES32:,} bytes = 4 GiB"]),
        ("h", "Myths vs facts"), ("bullets", ["Showing less does not mean fake storage: the bytes are all there.",
                                             "System files are protected and needed to boot; don't try to delete them.",
                                             "Clearing cache frees app data, not the system partition."]),
        ("h", "Viva / interview questions"), ("qa", [("What is 1 GiB?", "2^30 = 1,073,741,824 bytes."),
                                                    ("Why does Windows show less than the box?", "It divides by 1024^3 while the box uses 1000^3."),
                                                    ("Why are binary units natural for memory?", "n address lines select 2^n locations."),
                                                    ("What is 'size on disk'?", "Space actually allocated, rounded up to whole blocks (e.g. 4 KB)."),
                                                    ("Is RAM decimal or binary?", "Binary: 8 GB of RAM is 8 GiB.")]),
    ]
