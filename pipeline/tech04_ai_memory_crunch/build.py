import os, subprocess, sys
from PIL import Image, ImageDraw
from common import *

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "INTERESTING TECH  •  04  •  ECE  •  AI & MEMORY CHIPS"
STAG = "INTERESTING TECH • 04"
NAME = "Tech04_AI_Memory_Crunch"

circuit(f"{OUT}/circuit_dark.png")
circuit(f"{OUT}/circuit_short.png", label=False)
graph(f"{OUT}/graph_dark.png", dark=True)
graph(f"{OUT}/graph_dark_v.png", dark=True, size=(6.6, 8.4))

def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def base(W, H, title, vertical=False):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    m = 70 if not vertical else 60
    d.rectangle([0, 0, W, 8], fill=ACC)
    d.text((m, 40 if not vertical else 120), TAG if not vertical else STAG, font=font(26 if not vertical else 34), fill=MUT)
    y = 90 if not vertical else 175
    if title:
        tf = font(64 if not vertical else 72, "Bold")
        for ln in wrap(d, title, tf, W - 2 * m):
            d.text((m, y), ln, font=tf, fill=FG); y += (80 if not vertical else 90)
    return im, d, m, y + 20


def bullets(d, items, x, y, maxw, size=38, gap=22, color=FG):
    f = font(size, "Medium")
    for it in items:
        hl = it.startswith("!")
        it = it.lstrip("!")
        c = ACC if hl else color
        lines = wrap(d, it, f, maxw - 50)
        d.ellipse([x, y + size // 2 - 7, x + 14, y + size // 2 + 7], fill=c)
        for ln in lines:
            d.text((x + 40, y), ln, font=f, fill=c); y += int(size * 1.3)
        y += gap
    return y


def table(d, x, y, W, cols, rows, foot, size=36, rowh=70):
    cw = W / len(cols)
    f, fb = font(size, "Medium"), font(size, "Bold")
    d.rectangle([x, y, x + W, y + rowh], fill=(32, 44, 64))
    for j, c in enumerate(cols):
        d.text((x + cw * j + cw / 2, y + rowh / 2), c, font=fb, fill=ACC, anchor="mm")
    for i, r in enumerate(rows):
        yy = y + rowh * (i + 1)
        if i % 2: d.rectangle([x, yy, x + W, yy + rowh], fill=(22, 32, 48))
        for j, v in enumerate(r):
            d.text((x + cw * j + cw / 2, yy + rowh / 2), v, font=fb if j == len(r) - 1 else f, fill=ACC if j == len(r) - 1 else FG, anchor="mm")
    yy = y + rowh * (len(rows) + 1)
    if foot:
        d.text((x + W / 2, yy + 14), foot, font=font(int(size * 0.8), "Medium"), fill=MUT, anchor="mt")
        yy += int(size * 1.4)
    return yy





def paste(im, path, x, y, w):
    p = Image.open(path).convert("RGBA")
    p = p.resize((w, int(p.height * w / p.width)), Image.LANCZOS)
    im.paste(p, (x, y), p); return y + p.height


# ---------- LONG VIDEO (1920x1080): each scene = list of (image, seconds) reveal steps
W, H = 1920, 1080
scenes = []
RED = (255, 107, 107); GRN = (80, 220, 140)

def reveal(title, items, total, extra=None, size=40):
    steps = []
    per = total / (len(items) + 1)
    for k in range(len(items) + 1):
        im, d, m, y = base(W, H, title)
        if extra: extra(im, d, m, y)
        bullets(d, items[:k], m, y, W - 2 * m if not extra else 900, size=size)
        steps.append((im, per * (1.6 if k == len(items) else 1) if k else per * 0.6))
    s = sum(t for _, t in steps); steps = [(i, t * total / s) for i, t in steps]
    scenes.append(steps)

# 1 title / question
dram_cell(f"{OUT}/cell_dark.png", scale=1.6)

im, d, m, y = base(W, H, None)
d.text((m, 210), "Phone mehenga kyu?", font=font(100, "Bold"), fill=FG)
d.text((m, 335), "AI ne memory kha li!", font=font(86, "Bold"), fill=RED)
d.text((m, 470), "Interesting Tech  •  Part 04  •  ECE", font=font(46, "Medium"), fill=ACC)
d.text((m, 550), "Dec 2026: RAM aur storage chips ke daam aasmaan pe — andar ki technology kya hai?", font=font(36, "Medium"), fill=MUT)
paste(im, f"{OUT}/circuit_short.png", 1000, 610, 860)
d.text((m, 960), "Theory PDF + sources description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Khabar: kya hua? (Dec 2026)", [
    "!AI data centres ko HBM memory chahiye — chip companies ne factory capacity usi taraf modi",
    "Nateeja: phone, laptop, TV wali normal DRAM (RAM) aur NAND (storage) ki supply tight, daam kai guna",
    f"!India: Jul–Sep 2026 me smartphone shipments {Q3_DROP_RANGE[0]}–{Q3_DROP_RANGE[1]} % gire (IDC: −{Q3_DROP_IDC} %)",
    f"₹20,000 se saste phones {SUB20K_DROP} % kam bike (Counterpoint);  Samsung, OnePlus samet kai brands ne daam badhaye",
    f"Smart TV ke daam +{TV_PRICE_UP} % (Techarc, Oct 2025 → Oct 2026);  2027 me bhi memory mehngi rehne ka anumaan"], 40, size=32)

def ram_extra(im, d, m, y):
    d.rounded_rectangle([1180, y + 10, 1850, y + 470], 24, outline=ACC, width=3)
    d.text((1515, y + 60), "Phone ke 2 memory chip", font=font(36, "Bold"), fill=ACC, anchor="mm")
    d.text((1515, y + 150), "RAM = DRAM (8 GB)", font=font(36, "Bold"), fill=BLUE, anchor="mm")
    d.text((1515, y + 195), "fast, power off = sab gayab", font=font(28, "Medium"), fill=FG, anchor="mm")
    d.text((1515, y + 290), "Storage = NAND (128 GB)", font=font(36, "Bold"), fill=GRN, anchor="mm")
    d.text((1515, y + 335), "slow, data hamesha safe", font=font(28, "Medium"), fill=FG, anchor="mm")
    d.text((1515, y + 420), "Dono ke daam badhe", font=font(30, "Bold"), fill=RED, anchor="mm")

reveal("RAM vs Storage", [
    "!RAM (DRAM): jo app abhi chal rahi hai uska data — CPU har nanosecond yahin se padhta hai",
    "Storage (NAND flash): photos, apps, OS — power band hone pe bhi rehta hai",
    "Dono silicon wafer pe arabon chhote cells se bante hain; DRAM ki zyadatar supply sirf 3 companies: Samsung, SK hynix, Micron",
    "!HBM bhi DRAM hi hai — bas AI chips ke liye khaas tarike se pack kiya hua"], 36, extra=ram_extra, size=32)

def cell_step():
    steps = []
    notes = ["!DRAM: ek transistor (darwaza) + ek capacitor (balti). Charge = 1, khaali = 0",
             f"Capacitor dheere dheere leak karta hai → chip har cell ko {REFRESH_MS} ms ke andar dobara charge karti hai (refresh)",
             f"8 GB RAM = {CELLS / 1e9:.1f} arab cells → har second ~{REFRESH_PER_S / 1e12:.2f} lakh crore cell-refresh",
             f"NAND: electrons ek 'charge trap' me qaid — power ke bina bhi; TLC me 1 cell = 3 bit = {TLC_LEVELS} charge levels"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Andar se: 1 bit kaise rakha jaata hai")
        paste(im, f"{OUT}/cell_dark.png", 900, 170, 960)
        bullets(d, notes[:k], m, y + 10, 800, size=31)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
cell_step()

def circ_steps():
    steps = []
    notes = [f"Phone: RAM chip SoC ke paas, 64 bit ka raasta → ~{BW_PHONE:.0f} GB/s",
             f"!AI chip: {HBM4_HIGH} DRAM dies ek ke upar ek, TSV (silicon ke aar-paar chhed) se jude, 2048 bit → {BW_HBM4:.0f} GB/s per stack",
             f"Same 1 GB ke liye HBM ko ~{HBM_WAFER_X}× wafer area chahiye (Micron) — aur wafer wahi factory ke"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Phone RAM vs AI ki HBM (diagram)")
        yy = paste(im, f"{OUT}/circuit_dark.png", 380, 165, 1160)
        bullets(d, notes[:k], m, yy + 4, W - 2 * m, size=30, gap=4)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
circ_steps()

reveal("AI ko HBM hi kyun chahiye?", [
    "!AI model ke arabon numbers (weights) har jawab pe memory se GPU tak aane padte hain",
    "GPU tez hai, par data ka 'pipe' patla ho to woh khaali baitha rehta hai — isse 'memory wall' kehte hain",
    f"Jawab: chaudi road. Phone ki 64-lane road vs HBM ki 2048-lane road → ~{BW_RATIO:.0f}× zyada data per second",
    f"Micron ka 12-high HBM4 = {HBM4_STACK_GB} GB, yaani {DIE_GB:.0f} GB ki {HBM4_HIGH} parat; ek AI chip ke saath kai stack",
    "Par stacking mushkil: patle dies, TSV, testing — ek kharab die = poora stack bekaar"], 42, size=31)

reveal("Wafer ka khel (simple example)", [
    "!Maan lo ek factory 100 wafer banati hai, sab normal DRAM — 100 unit memory",
    f"AI ka order zyada munafe wala → {TOY_SHIFT} wafer HBM ko de diye",
    f"Normal DRAM ab sirf {TOY_NORMAL:.0f} unit ({TOY_NORMAL_DROP:.0f} % kam) — phone, laptop wale line me",
    f"HBM ko {HBM_WAFER_X}× area chahiye → {TOY_SHIFT} wafer se sirf {TOY_HBM:.0f} unit HBM;  total {TOY_TOTAL:.0f} unit",
    "!Kam supply + same demand = daam upar. Nayi factory banne me saalon lagte hain"], 40, size=32)

im, d, m, y = base(W, H, "Graph: wafer shift  +  India par asar")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

reveal("Calculation: numbers ka matlab", [
    f"Phone bandwidth = 8533 × 10⁶ × 64 ÷ 8 = {BW_PHONE:.1f} GB/s",
    f"HBM4 stack = 8 × 10⁹ × 2048 ÷ 8 = {BW_HBM4:.0f} GB/s  →  {BW_HBM4:.0f} ÷ {BW_PHONE:.1f} ≈ {BW_RATIO:.0f}×",
    f"8 GB = 8 × 2³⁰ × 8 = {CELLS:,} bits;  ÷ 0.064 s = {REFRESH_PER_S:.2e} refresh/s",
    f"Example: 100 − {TOY_SHIFT} = {TOY_NORMAL:.0f} normal;  {TOY_SHIFT} ÷ {HBM_WAFER_X} = {TOY_HBM:.0f} HBM;  total {TOY_TOTAL:.0f} → {TOY_TOTAL_DROP:.0f} % kam GB",
    f"!India: shipments −{Q3_DROP_IDC} %, saste phone −{SUB20K_DROP} % — sabse zyada maar budget segment pe"], 44, size=31)

reveal("Myths vs Sach", [
    "!Myth: brands bas lalach me daam badha rahe.  Sach: RAM + storage phone ke bade parts hain, unki keemat kai guna hui",
    "Myth: AI se sirf software badla.  Sach: AI hardware ki bhookh ne factories ka plan badal diya",
    "!Myth: zyada RAM = hamesha behtar phone.  Sach: 8 GB normal use ke liye kaafi; processor, software updates bhi dekho",
    "Myth: agle mahine sab sasta.  Sach: analysts (TrendForce, IDC) 2027 me bhi supply tight bata rahe"], 42, size=32)

reveal("Aapke liye kya badla?", [
    "!Phone/laptop lena hai: RAM aur storage ki zaroorat socho; zyada GB variant ka extra daam ab bada hai",
    "Purana phone: storage saaf rakho, cloud backup — upgrade thoda taal sakte ho",
    "ECE student: DRAM cell, refresh, NAND, packaging (TSV, interposer) — VLSI syllabus seedha news me",
    "Career: memory design, testing, advanced packaging — India me chip packaging plants aur design centres badh rahe"], 34, size=32)

reveal("Quick Quiz", [
    "Q1. DRAM ka ek cell kis se bana hai?  → 1 transistor + 1 capacitor",
    f"Q2. DRAM ko refresh kyun karna padta hai?  → capacitor leak karta hai; har {REFRESH_MS} ms",
    "Q3. NAND power off pe data kaise rakhta hai?  → electrons charge trap me qaid",
    f"Q4. HBM itna fast kyun?  → 2048-bit chaudi bus, dies stacked (TSV)",
    f"Q5. HBM se phone RAM mehngi kyun?  → same GB ke liye ~{HBM_WAFER_X}× wafer, capacity AI ko gayi"], 30, size=33)

im, d, m, y = base(W, H, None)
d.text((m, 250), "Full theory PDF + sources → description", font=font(62, "Bold"), fill=FG)
d.text((m, 370), "Agla video: 555 Monostable Timer", font=font(56, "Bold"), fill=ACC)
d.text((m, 450), "Ek button = theek 10 second ka timer", font=font(40, "Medium"), fill=FG)
d.text((m, 515), "Link screen pe hai →", font=font(40, "Medium"), fill=BLUE)
d.rounded_rectangle([1220, 640, 1820, 1000], 28, outline=MUT, width=3)
d.text((1520, 820), "Subscribe", font=font(64, "Bold"), fill=(255, 80, 80), anchor="mm")
scenes.append([(im, 9)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 440), "Phone mehenga", font=font(110, "Bold"), fill=FG)
d.text((m, 580), "kyu ho raha?", font=font(110, "Bold"), fill=RED)
d.text((m, 740), "AI ne memory chips kha li", font=font(58, "Medium"), fill=FG)
paste(im, f"{OUT}/circuit_short.png", 30, 880, 1020)
d.text((m, 1560), "Andar ki tech 50 sec me", font=font(60, "Bold"), fill=ACC)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Khabar (Dec 2026)", True)
bullets(d, ["!AI data centres → HBM; normal RAM, storage ki supply kam",
            f"India: Jul–Sep me phone shipments −{Q3_DROP_IDC} % (IDC)",
            f"₹20k se saste phone −{SUB20K_DROP} % (Counterpoint)", "Kai brands ne daam badhaye"], m, 420, SW - 2 * m, size=54, gap=40)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "RAM ka 1 bit", True)
paste(im, f"{OUT}/cell_dark.png", 20, 420, 1040)
bullets(d, ["!1 transistor + 1 capacitor", f"Leak → har {REFRESH_MS} ms refresh"], m, 1200, SW - 2 * m, size=56)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "HBM", True)
yy = paste(im, f"{OUT}/circuit_short.png", 30, 400, 1020)
bullets(d, [f"!{HBM4_HIGH} dies stacked, 2048 bit = ~{BW_RATIO:.0f}× phone RAM", f"Par ~{HBM_WAFER_X}× wafer per GB"], m, yy + 40, SW - 2 * m, size=50)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Numbers", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 330, 1040)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Wafer ka khel", True)
d.text((m, 520), f"100 wafer, {TOY_SHIFT} → HBM", font=font(76, "Bold"), fill=FG)
d.text((m, 660), f"Phone RAM: {TOY_NORMAL:.0f}", font=font(84, "Bold"), fill=RED)
d.text((m, 800), f"HBM: sirf {TOY_HBM:.0f}", font=font(84, "Bold"), fill=BLUE)
d.text((m, 960), "Supply kam = daam upar", font=font(72, "Bold"), fill=ACC)
d.text((m, 1080), "(simple example)", font=font(48, "Medium"), fill=MUT)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Quiz", True)
d.text((m, 600), "RAM ko refresh", font=font(84, "Bold"), fill=ACC)
d.text((m, 700), "kyun chahiye?", font=font(84, "Bold"), fill=ACC)
bullets(d, [f"Capacitor ka charge leak hota hai — har {REFRESH_MS} ms me dobara bharna padta hai."], m, 860, SW - 2 * m, size=50)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Sources description me", font=font(48, "Medium"), fill=MUT)
short.append([(im, 4)])


if os.environ.get("PREVIEW"):
    pv = f"{OUT}/preview"; os.makedirs(pv, exist_ok=True)
    for i, st in enumerate(scenes): st[-1][0].save(f"{pv}/long_{i:02d}.png")
    for i, st in enumerate(short): st[-1][0].save(f"{pv}/short_{i:02d}.png")
    sys.exit(0)


def voice(texts, name, vname="hm_omega"):
    from kokoro_onnx import Kokoro
    import soundfile as sf, numpy as np
    k = Kokoro(os.environ.get("TTS", "/home/claude/tts") + "/kokoro-v1.0.onnx", os.environ.get("TTS", "/home/claude/tts") + "/voices-v1.0.bin")
    durs = []
    for i, t in enumerate(texts):
        a, sr = k.create(t, voice=vname, speed=1.0, lang="hi")
        pad = np.zeros(int(sr * 0.5), dtype=a.dtype)
        a = np.concatenate([pad, a, pad])
        sf.write(f"{OUT}/{name}_v{i:02d}.wav", a, sr); durs.append(len(a) / sr)
    return durs


def render(scenes, name, texts, fps=30):
    assert len(scenes) == len(texts), (len(scenes), len(texts))
    durs = voice(texts, name)
    tmp = f"{OUT}/{name}_parts"; os.makedirs(tmp, exist_ok=True)
    files, auds = [], []
    for si, steps in enumerate(scenes):
        total = round(max(durs[si] + 0.3, 3) * fps) / fps
        s0 = sum(t for _, t in steps); steps = [(im, t * total / s0) for im, t in steps]
        lst = f"{tmp}/s{si}.txt"
        with open(lst, "w") as fh:
            for k, (im, t) in enumerate(steps):
                p = f"{tmp}/s{si}_{k}.png"; im.save(p)
                fh.write(f"file '{p}'\nduration {t:.3f}\n")
            fh.write(f"file '{p}'\n")
        out = f"{tmp}/s{si:02d}.mp4"; part = out[:-4] + ".tmp.mp4"
        vf = f"fps={fps},format=yuv420p,fade=t=in:st=0:d=0.4,fade=t=out:st={total-0.4:.3f}:d=0.4,trim=duration={total:.3f}"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                        "-vf", vf, "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", part], check=True)
        os.rename(part, out); files.append(out)
        a = f"{tmp}/a{si:02d}.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{OUT}/{name}_v{si:02d}.wav",
                        "-af", f"apad,atrim=duration={total:.3f}", "-ar", "44100", "-ac", "2", a], check=True)
        auds.append(a)
    with open(f"{tmp}/all.txt", "w") as fh:
        for f in files: fh.write(f"file '{f}'\n")
    with open(f"{tmp}/aud.txt", "w") as fh:
        for f in auds: fh.write(f"file '{f}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{tmp}/all.txt",
                    "-f", "concat", "-safe", "0", "-i", f"{tmp}/aud.txt", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-af", "loudnorm=I=-16:TP=-1.5", f"{OUT}/{name}.mp4"], check=True)

from narration import LONG, SHORT
if not os.environ.get("ONLY_SHORT"): render(scenes, f"{NAME}_long", LONG)
if not os.environ.get("ONLY_LONG"): render(short, f"{NAME}_short", SHORT)
