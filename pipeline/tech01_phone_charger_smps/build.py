import os, subprocess, sys
from PIL import Image, ImageDraw
from common import (font, circuit, graph, NUMBERS, VPK, VMIN, VAVG, FSW, F_RATIO, N, DUTY, T_ON, V_REFL, V_DS_MAX,
                    ETA, PIN, HEAT_SMPS, ETA_LIN, HEAT_LIN, P_NOLOAD, KWH_YEAR, COST_YEAR)

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "INTERESTING TECH  •  01  •  PHONE CHARGER (SMPS)"
STAG = "INTERESTING TECH • 01"
NAME = "Tech01_Phone_Charger_SMPS"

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
im, d, m, y = base(W, H, None)
d.text((m, 210), "230 V AC → 5 V DC", font=font(100, "Bold"), fill=FG)
d.text((m, 335), "Phone charger itna chhota kaise?", font=font(60, "Bold"), fill=FG)
d.text((m, 460), "Interesting Tech  •  Part 01  •  SMPS", font=font(46, "Medium"), fill=ACC)
d.text((m, 545), f"Raaz: {FSW / 1e3:.0f} kHz switching — 50 Hz se {F_RATIO:.0f} guna tez", font=font(38, "Medium"), fill=MUT)
paste(im, f"{OUT}/circuit_short.png", 1000, 640, 860)
d.text((m, 960), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Charger ke andar kya hai?", [
    "!Ek 5 V / 2 A (10 W) charger kholo to milta hai:",
    "Fuse resistor + EMI filter (choke, X-capacitor)",
    "Bridge rectifier (4 diodes) + bada 10 µF / 400 V capacitor",
    "MOSFET (600–650 V) + PWM controller IC",
    "Chhota ferrite transformer (angoothe jitna) + optocoupler + TL431",
    "Schottky diode (ya sync MOSFET) + output capacitor → USB"], 26, size=34)

def eq_extra(im, d, m, y):
    d.rounded_rectangle([1150, y + 10, 1850, y + 440], 24, outline=ACC, width=3)
    d.text((1500, y + 70), "Transformer EMF:", font=font(36, "Medium"), fill=MUT, anchor="mm")
    d.text((1500, y + 150), "E = 4.44 f N A B", font=font(54, "Bold"), fill=ACC, anchor="mm")
    d.text((1500, y + 250), "Same V, N, B  →  A ~ 1 / f", font=font(36, "Bold"), fill=FG, anchor="mm")
    d.text((1500, y + 340), f"f: 50 Hz → {FSW / 1e3:.0f} kHz", font=font(36, "Bold"), fill=FG, anchor="mm")
    d.text((1500, y + 400), "core bahut chhota", font=font(32, "Medium"), fill=(80, 220, 140), anchor="mm")

reveal("Idea: pehle DC, phir tez switching", [
    "!Purana charger: 50 Hz ka bhaari iron transformer → phir rectify → 7805",
    "SMPS ulta karta hai: pehle 230 V ko hi DC (≈ 325 V) bana do",
    f"Phir MOSFET us DC ko {FSW / 1e3:.0f},000 baar per second ON / OFF karta hai",
    "!Frequency jitni zyada, transformer ka core utna chhota",
    "Feedback se ON-time badal ke output exact 5 V pe hold"], 44, extra=eq_extra, size=30)

def circ_steps():
    steps = []
    notes = ["Laal blocks: 230 V wala khatarnak side;  hare: 5 V safe side",
             "!Peela dashed line = isolation: transformer aur opto hi isse paar karte hain",
             "Neela loop = feedback: output 5 V se upar gaya → ON-time kam"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Block Diagram")
        yy = paste(im, f"{OUT}/circuit_dark.png", 380, 165, 1160)
        bullets(d, notes[:k], m, yy + 4, W - 2 * m, size=31, gap=4)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
circ_steps()

reveal("Step by step", [
    f"1. Bridge + capacitor: 230 V rms ka peak {VPK:.0f} V → ~{VMIN:.0f}–{VPK:.0f} V DC",
    f"2. MOSFET ON ({T_ON * 1e6:.1f} µs): primary me current, energy core me store",
    f"3. MOSFET OFF: energy secondary me, Schottky se capacitor charge (flyback)",
    f"4. Transformer {N} : 1 — voltage kam, aur 230 V side se electrical connection nahi",
    "!5. TL431 5 V check karta hai → optocoupler ki light se IC ko signal → duty adjust"], 38, size=31)

im, d, m, y = base(W, H, "Real numbers (10 W charger, example design)")
table(d, m, y + 10, W - 2 * m, ["Stage", "Value"], [[a, b] for a, b in NUMBERS], None, size=32, rowh=74)
scenes.append([(im, 26)])

im, d, m, y = base(W, H, "Waveforms: har stage pe voltage")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 20)])

reveal("Calculation: duty, efficiency, garmi", [
    f"Peak = 230 × √2 = {VPK:.1f} V;  ripple ke baad average ≈ {VAVG:.0f} V",
    f"Flyback: (Vout + Vf) = Vin × D / (1 − D) / N  →  5.4 = {VAVG:.0f} × D/(1 − D)/{N}  →  D = {DUTY * 100:.0f} %",
    f"MOSFET pe OFF me {VAVG:.0f} + {N} × 5.4 = {VAVG + V_REFL:.0f} V (peak {V_DS_MAX:.0f} V) → isliye 600 V+ MOSFET",
    f"SMPS η ≈ {ETA * 100:.0f} %: input {PIN:.1f} W, garmi sirf {HEAT_SMPS:.1f} W",
    f"!Linear (50 Hz + 7805) η ≈ {ETA_LIN * 100:.0f} %: 10 W ke liye {HEAT_LIN:.1f} W garmi — {HEAT_LIN / HEAT_SMPS:.0f}× zyada"], 42, size=29)

reveal("Myths vs Sach", [
    "!Myth: andar 230 V → 5 V ka seedha chhota 50 Hz transformer hai.  Sach: transformer kHz pe chalta hai, isliye chhota",
    f"!Myth: socket me laga khaali charger bahut bijli khata hai.  Sach: ≈ {P_NOLOAD} W → saal me {KWH_YEAR:.2f} unit ≈ ₹{COST_YEAR:.0f}",
    "Myth: 3 A ka charger 2 A wale phone ko jala dega.  Sach: current phone khud leta hai; voltage match hona chahiye",
    "Myth: 230 V seedha phone tak aata hai.  Sach: transformer + opto isolation, USB pe sirf 5 V (fast charge me ~20 V tak)"], 44, size=29)

reveal("Safety: kya na karein", [
    "!Charger plug me laga ho to kabhi mat kholo — 325 V DC andar",
    "Plug nikaalne ke baad bhi 400 V capacitor kuch der charged reh sakta hai",
    "Bina BIS (IS 13252, R-number) wale saste charger se bacho — isolation gap aur fuse kam",
    "Phoola hua, garam ya jalne ki smell wala charger turant band",
    "Geele haath se ya paani ke paas charging mat karo"], 30, size=31)

reveal("Quick Quiz", [
    "Q1. 230 V rms ka peak kitna?  → 230 × √2 ≈ 325 V",
    "Q2. SMPS transformer chhota kyun?  → high frequency (65 kHz): E = 4.44 f N A B",
    "Q3. Feedback isolation paar kaise karta hai?  → optocoupler (LED + phototransistor)",
    "Q4. Output 5 V pe kaise tikta hai?  → PWM IC MOSFET ka ON-time (duty) badalta hai",
    "Q5. SMPS vs linear efficiency?  → ~85 % vs ~40 %"], 30, size=30)

im, d, m, y = base(W, H, None)
d.text((m, 250), "Full theory PDF → description link", font=font(66, "Bold"), fill=FG)
d.text((m, 370), "Agla video: UPI payment 2 sec me kaise?", font=font(56, "Bold"), fill=ACC)
d.text((m, 450), "Aapke ₹ ka safar: app → NPCI → bank → bank", font=font(40, "Medium"), fill=FG)
d.text((m, 515), "Link screen pe hai →", font=font(40, "Medium"), fill=BLUE)
d.rounded_rectangle([1220, 640, 1820, 1000], 28, outline=MUT, width=3)
d.text((1520, 820), "Subscribe", font=font(64, "Bold"), fill=(255, 80, 80), anchor="mm")
scenes.append([(im, 9)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 440), "230 V →", font=font(120, "Bold"), fill=FG)
d.text((m, 580), "5 V", font=font(140, "Bold"), fill=ACC)
d.text((m, 760), "itne chhote charger me?", font=font(60, "Medium"), fill=FG)
paste(im, f"{OUT}/circuit_short.png", 30, 900, 1020)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Raaz: frequency", True)
d.text((SW // 2, 520), "E = 4.44 f N A B", font=font(84, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 680), "50 Hz → 65 kHz", font=font(80, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 820), f"= {F_RATIO:.0f}× tez", font=font(90, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 980), "→ transformer bahut chhota", font=font(54, "Medium"), fill=(80, 220, 140), anchor="mm")
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Andar ke blocks", True)
yy = paste(im, f"{OUT}/circuit_short.png", 30, 420, 1020)
bullets(d, ["!AC → 325 V DC → 65 kHz chop", "Chhota transformer → 5 V", "Opto se feedback"], m, yy + 40, SW - 2 * m, size=46)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Real numbers", True)
SROWS = [["Peak", f"{VPK:.0f} V"], ["Switching", f"{FSW / 1e3:.0f} kHz"], ["Np : Ns", f"{N} : 1"], ["Efficiency", f"{ETA * 100:.0f} %"]]
table(d, 40, 380, SW - 80, ["Cheez", "Value"], SROWS, "10 W charger, example design", size=54, rowh=130)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Waveforms", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 330, 1040)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 520), "10 W pe garmi:", font=font(62, "Medium"), fill=FG)
d.text((m, 610), f"SMPS {HEAT_SMPS:.1f} W", font=font(100, "Bold"), fill=(80, 220, 140))
d.text((m, 760), f"Linear {HEAT_LIN:.1f} W", font=font(100, "Bold"), fill=(255, 107, 107))
d.text((m, 960), "Isliye charger thanda + halka", font=font(56, "Bold"), fill=ACC)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, "Quiz", True)
d.text((m, 600), "230 V ka", font=font(80, "Bold"), fill=ACC)
d.text((m, 700), "peak kitna?", font=font(80, "Bold"), fill=ACC)
bullets(d, ["230 × √2 ≈ 325 V — charger ke capacitor pe yahi DC hota hai."], m, 860, SW - 2 * m, size=52)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: UPI 2 sec me kaise?", font=font(52, "Medium"), fill=MUT)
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
