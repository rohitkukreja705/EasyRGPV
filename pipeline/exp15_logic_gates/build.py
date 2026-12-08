import os, subprocess, sys
from PIL import Image, ImageDraw
from common import (font, circuit, graph, symbols, GATES, TWO, COMBOS, TRUTH, VOUT, VIH_MIN, VIL_MAX, VOH_MIN, VOL_MAX,
                    VOH_MEAS, VOL_MEAS, NMH_DS, NML_DS, NMH_M, NML_M, VOH_AVG, I_LED, R_LED, VF_LED)

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "RGPV BT-104 LAB  •  EXPERIMENT 15  •  LOGIC GATES VERIFICATION"

circuit(f"{OUT}/circuit_dark.png")
circuit(f"{OUT}/circuit_short.png", label=False)
graph(f"{OUT}/graph_dark.png", dark=True)
graph(f"{OUT}/graph_dark_v.png", dark=True, size=(6.6, 8.4))
symbols(f"{OUT}/symbols_dark.png")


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
    d.text((m, 40 if not vertical else 120), TAG if not vertical else "RGPV LAB • EXP 15", font=font(26 if not vertical else 34), fill=MUT)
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

def cell(v): return f"{v:.2f} V → {1 if v >= VIH_MIN else 0}"

# 1 title
im, d, m, y = base(W, H, None)
d.text((m, 280), "Logic Gates Verification", font=font(92, "Bold"), fill=FG)
d.text((m, 420), "Basic Electrical & Electronics Lab  •  Experiment 15", font=font(46, "Medium"), fill=ACC)
d.text((m, 510), "AND, OR, NOT, NAND, NOR, XOR — 74LS ICs, truth tables, timing diagram", font=font(40, "Medium"), fill=MUT)
d.text((m, 900), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: AND, OR, NOT, NAND, NOR aur XOR gates ki truth table IC se verify karna",
    "ICs: 7408 (AND), 7432 (OR), 7404 (NOT), 7400 (NAND), 7402 (NOR), 7486 (XOR) — 74LS series",
    "Digital trainer kit: +5 V DC supply, logic switches, breadboard",
    f"Output indicator: red LED + {R_LED / 1e3:.0f} kΩ resistor  •  digital multimeter (DC volts)",
    "Connecting wires  •  IC datasheet (pin diagram)"], 24, size=35)

def theory_steps():
    notes = ["!Digital me sirf do level: 1 (HIGH, ~+5 V side) aur 0 (LOW, ~0 V)",
             "NAND aur NOR 'universal gates' — sirf inhi se baaki sab gates ban jaate hain",
             f"!74LS levels: input 1 ≥ {VIH_MIN} V, input 0 ≤ {VIL_MAX} V;  output 1 ≥ {VOH_MIN} V, output 0 ≤ {VOL_MAX} V"]
    steps = []
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Theory: 6 basic gates")
        yy = paste(im, f"{OUT}/symbols_dark.png", 160, 170, 1600)
        bullets(d, notes[:k], m, yy + 4, W - 2 * m, size=33, gap=4)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
theory_steps()

def circ_steps():
    steps = []
    notes = ["Pin 14 → +5 V, pin 7 → GND: ye har 14-pin IC me pehle lagao",
             "Gate 1: inputs pin 1, 2 (switch A, B), output pin 3 → 1 kΩ → LED → GND, voltmeter pin 3 pe",
             "!7402 (NOR) me output pin 1 hai, inputs 2, 3;  7404 (NOT) me input 1, output 2 — datasheet dekho"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Circuit Diagram")
        yy = paste(im, f"{OUT}/circuit_dark.png", 330, 170, 1260)
        bullets(d, notes[:k], m, yy + 4, W - 2 * m, size=32, gap=4)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
circ_steps()

reveal("Procedure", [
    "Supply OFF karke IC breadboard ke beech ke gap pe lagao — notch upar, pin 1 left-top",
    "Pin 14 ko +5 V, pin 7 ko GND; inputs logic switches se, output LED + voltmeter pe",
    "!Supply ON karke A, B ko 00, 01, 10, 11 pe set karo; har baar LED aur output voltage note karo",
    "Supply OFF karke agla IC lagao — 7432, 7400, 7402, 7486, phir 7404 (sirf A)",
    "Har gate ki measured table ko theoretical truth table se milao"], 30, size=35)

im, d, m, y = base(W, H, "Observation Table (sample readings)")
d.text((m, y - 14), "Output voltage → logic level  (2-input gates, gate 1 of each IC)", font=font(30, "Bold"), fill=BLUE)
yy = table(d, m, y + 30, W - 2 * m, ["A", "B"] + [f"{g} ({GATES[g][0]})" for g in TWO],
           [[str(a), str(b)] + [cell(VOUT[g][j]) for g in TWO] for j, (a, b) in enumerate(COMBOS)], None, size=28, rowh=62)
d.text((m, yy + 30), "NOT (7404)", font=font(30, "Bold"), fill=BLUE)
table(d, m, yy + 76, 600, ["A", "Y = A'"], [[str(a), cell(VOUT["NOT"][j])] for j, a in enumerate((0, 1))], None, size=28, rowh=62)
bullets(d, [f"≥ {VIH_MIN} V = 1,  ≤ {VIL_MAX} V = 0", "!Har reading truth table se match", "LED ON = 1, LED OFF = 0"], m + 700, yy + 90, 1100, size=32, gap=10)
d.text((m, 1030), "Sample readings (74LS, VCC = 5 V).  Apni file me apni readings likhna.", font=font(26, "Medium"), fill=MUT)
scenes.append([(im, 30)])

im, d, m, y = base(W, H, "Timing Diagram")
paste(im, f"{OUT}/graph_dark.png", 210, 175, 1500)
scenes.append([(im, 18)])

reveal("Calculation & Result", [
    f"Measured: lowest HIGH = {VOH_MEAS} V,  highest LOW = {VOL_MEAS} V",
    f"NMH = VOH − VIH = {VOH_MEAS} − {VIH_MIN} = {NMH_M} V   (datasheet min: {VOH_MIN} − {VIH_MIN} = {NMH_DS} V)",
    f"NML = VIL − VOL = {VIL_MAX} − {VOL_MEAS} = {NML_M} V   (datasheet min: {VIL_MAX} − {VOL_MAX} = {NML_DS} V)",
    f"LED current = (VOH − VF) / R = ({VOH_AVG} − {VF_LED}) / {R_LED / 1e3:.0f} kΩ ≈ {I_LED} mA",
    "!Result: AND, OR, NOT, NAND, NOR, XOR — sabki truth table verify ho gayi"], 32, size=40)

reveal("Precautions & Common Mistakes", [
    "IC lagane/nikaalne se pehle supply OFF; VCC 5 V se zyada nahi (74LS max 7 V abs.)",
    "!Galti: pin 14 / pin 7 ulta — IC turant garam, kharab",
    "!Galti: input khula chhod diya — TTL use HIGH (1) maanta hai, readings galat",
    "!Galti: 7402 ko 7408 jaisa wire kiya — NOR ka output pin 1 pe hai, pin 3 pe nahi",
    "Galti: LED bina resistor ke — output overload, LED dim/kharab",
    "Har IC ka part number padh ke lagao (74LS08 ≠ 74LS00)"], 30, size=33)

reveal("Viva Questions", [
    "Q1. Universal gate kaun se aur kyun?  → NAND, NOR — inse AND, OR, NOT sab ban jaate hain",
    "Q2. NAND se NOT kaise?  → dono inputs jod do: Y = (A·A)' = A'",
    "Q3. XOR kab 1 deta hai?  → jab inputs alag hon (odd number of 1s) — adder me sum bit",
    "Q4. TTL me floating input kya padhta hai?  → HIGH (1), isliye unused inputs tie karo",
    "Q5. Noise margin kya hai?  → VOH − VIH aur VIL − VOL: kitna noise sehkar bhi level sahi rahe"], 30, size=32)

im, d, m, y = base(W, H, None)
d.text((m, 330), "Full theory PDF → description link", font=font(72, "Bold"), fill=FG)
d.text((m, 460), "Next: Resistor — Colour Code & Power Rating", font=font(52, "Medium"), fill=ACC)
d.text((m, 560), "Labs ke baad ab components — subscribe kar lo", font=font(42, "Medium"), fill=MUT)
scenes.append([(im, 7)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 560), "Input khula", font=font(104, "Bold"), fill=FG)
d.text((m, 690), "chhoda?", font=font(104, "Bold"), fill=FG)
d.text((m, 840), "TTL = 1 !", font=font(130, "Bold"), fill=ACC)
d.text((m, 1020), "Logic gates practical, 60 sec", font=font(54, "Medium"), fill=FG)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "6 Gates", True)
for k, g in enumerate(["AND", "OR", "NOT", "NAND", "NOR", "XOR"]):
    yy = 420 + k * 150
    d.text((m, yy), g, font=font(72, "Bold"), fill=ACC)
    d.text((m + 330, yy + 6), GATES[g][2], font=font(64, "Medium"), fill=FG)
d.text((m, 1360), "NAND, NOR = universal", font=font(60, "Bold"), fill=BLUE)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Circuit", True)
yy = paste(im, f"{OUT}/circuit_short.png", 20, 420, 1040)
bullets(d, ["!Pin 14 = +5 V, pin 7 = GND", "Output pin 3 → 1 kΩ → LED"], m, yy + 40, SW - 2 * m, size=46)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Readings: AND (7408)", True)
SROWS = [[str(a), str(b), f"{VOUT['AND'][j]:.2f} V", str(TRUTH["AND"][j])] for j, (a, b) in enumerate(COMBOS)]
table(d, 60, 400, SW - 120, ["A", "B", "Vout", "Y"], SROWS, "Sample readings, 74LS08", size=52, rowh=120)
short.append([(im, 10)])

im, d, m, y = base(SW, SH, "Timing diagram", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 330, 1040)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 540), "HIGH output", font=font(64, "Medium"), fill=FG)
d.text((m, 630), f"≈ {VOH_AVG} V", font=font(110, "Bold"), fill=ACC)
d.text((m, 820), "LOW output", font=font(64, "Medium"), fill=FG)
d.text((m, 910), f"≤ {VOL_MEAS} V", font=font(110, "Bold"), fill=ACC)
d.text((m, 1100), "6/6 truth tables ✓", font=font(76, "Bold"), fill=(80, 220, 140))
short.append([(im, 7)])

im, d, m, y = base(SW, SH, "Viva me pucha jaata hai", True)
d.text((m, 600), "NAND se NOT", font=font(76, "Bold"), fill=ACC)
d.text((m, 700), "kaise banega?", font=font(76, "Bold"), fill=ACC)
bullets(d, ["Dono inputs jod do: Y = (A·A)' = A'."], m, 860, SW - 2 * m, size=54)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: Resistor colour code", font=font(52, "Medium"), fill=MUT)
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
if not os.environ.get("ONLY_SHORT"): render(scenes, "Exp15_Logic_Gates_long", LONG)
if not os.environ.get("ONLY_LONG"): render(short, "Exp15_Logic_Gates_short", SHORT)
