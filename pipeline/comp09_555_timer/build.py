import os, subprocess, sys
from PIL import Image, ImageDraw
from common import (font, circuit, graph, draw_parts, VCC, UT_TH, LT_TH, UT, LT, I_DIV, VOH, VOL, VLED, R_LED, I_LED, VCC_MIN, VCC_MAX,
                    PINS, PIN_V, SWEEP, HYST, CV, T_MONO, F_AST, R_M, C_M, RA, RB, C_A)

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "ELECTRONIC COMPONENTS  •  09  •  555 TIMER IC"
STAG = "COMPONENTS • 09"
NAME = "Comp09_555_Timer"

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


# 1 title
im, d, m, y = base(W, H, None)
d.text((m, 230), "555 Timer IC", font=font(100, "Bold"), fill=FG)
d.text((m, 355), "Pins, Andar ka Circuit & 1/3–2/3 Rule", font=font(60, "Bold"), fill=FG)
d.text((m, 480), "Electronic Components  •  Part 09", font=font(46, "Medium"), fill=ACC)
d.text((m, 565), "Ek ₹10 ki chip — andar 2 comparators aur ek memory", font=font(38, "Medium"), fill=MUT)
draw_parts(d, lambda v: int(v * 0.95), 1460, 820)
d.text((m, 960), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: 555 ke pins pehchanna, andar ke threshold (2/3 VCC) aur trigger (1/3 VCC) level naapna, aur pin 5 se unhe badalna",
    "IC NE555 (DIP-8), breadboard",
    "9 V DC supply (NE555: 4.5–16 V chalta hai)",
    "10 kΩ pot (pins 2 + 6 ke liye), 10 kΩ pot (pin 5 ke liye), 1 kΩ + LED (output)",
    "Digital multimeter (DC V), connecting wires"], 24, size=35)

def parts_extra(im, d, m, y):
    draw_parts(d, lambda v: int(v * 0.95), 1440, 560)

reveal("Theory", [
    "!Andar: 3 resistors (5k-5k-5k) → 2/3 VCC aur 1/3 VCC reference",
    "C1 (threshold, pin 6): pin 6 > 2/3 VCC → flip-flop RESET → output LOW",
    "C2 (trigger, pin 2): pin 2 < 1/3 VCC → flip-flop SET → output HIGH",
    "!Beech me (1/3 se 2/3) → flip-flop purani state yaad rakhta hai",
    "Pin 7 (discharge): output LOW hote hi GND se short — capacitor khaali karta hai",
    "Pin 4 reset ko +VCC pe rakho;  pin 5 se thresholds badal sakte ho"], 42, extra=parts_extra, size=29)

def circ_steps():
    steps = []
    notes = ["Pin 8 → +9 V, pin 1 → GND, pin 4 (reset) → +9 V",
             "!Pins 2 aur 6 ek saath jode, pot se 0–9 V do — ab 555 ek Schmitt trigger hai",
             "Output pin 3 → 1 kΩ → LED → GND;  pin 7 khaali, pin 5 pe DMM (ya Part C me pot)"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Block Diagram & Test Circuit")
        yy = paste(im, f"{OUT}/circuit_dark.png", 330, 170, 1260)
        bullets(d, notes[:k], m, yy + 4, W - 2 * m, size=31, gap=4)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
circ_steps()

reveal("Procedure", [
    "Part A: supply ON karke pin 8, 4, 1 aur pin 5 ka voltage naapo (pin 5 = 2/3 VCC)",
    "Part B: pot se pins 2 + 6 ka voltage 0 se 9 V tak dheere badhao; jahan LED OFF ho, woh upper threshold",
    "!Ab dheere ghatao; LED wapas ON = lower threshold. Beech me LED pehle jaisi rehti hai",
    "Part C: pin 5 pe doosre pot se 4, 5, 6, 7 V lagao; har baar dono thresholds dobara naapo",
    "!Pin 4 ko kabhi khula mat chhodo — noise se chip reset hoti rahegi"], 32, size=33)

im, d, m, y = base(W, H, "Observation Tables (sample readings)")
d.text((m, y - 10), "Part A: pin voltages", font=font(30, "Bold"), fill=BLUE)
table(d, m, y + 28, 520, ["Pin", "V"], [[a, b] for a, b in PIN_V], None, size=26, rowh=54)
d.text((m, y + 330), "Part C: pin 5 pe Vc", font=font(30, "Bold"), fill=BLUE)
table(d, m, y + 368, 520, ["Vc", "Upper", "Lower"], [[f"{r['vc']:.1f}", f"{r['ut']:.1f}", f"{r['lt']:.1f}"] for r in CV], None, size=26, rowh=54)
XB = m + 600
d.text((XB, y - 10), "Part B: pins 2 + 6 sweep (up, phir down)", font=font(30, "Bold"), fill=BLUE)
SH_ = [1, 3, 4, 5, 7, 10, 12, 13, 14]
table(d, XB, y + 28, W - XB - m, ["Direction", "Pins 2+6 (V)", "Out pin 3 (V)", "LED"],
      [[SWEEP[k]["dir"], f"{SWEEP[k]['v']:.1f}", f"{SWEEP[k]['vout']:.2f}", SWEEP[k]["led"]] for k in SH_], None, size=25, rowh=54)
d.text((XB, y + 28 + 54 * 10 + 12), f"Upper = {UT:.2f} V,  Lower = {LT:.2f} V  (3–6 V ke beech: up me ON, down me OFF)", font=font(27, "Bold"), fill=ACC)
scenes.append([(im, 32)])

im, d, m, y = base(W, H, "Graphs: hysteresis & pin 5")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

reveal("Calculation & Result", [
    f"Upper = 2/3 × {VCC:g} = {UT_TH:.1f} V;  lower = 1/3 × {VCC:g} = {LT_TH:.1f} V;  measured {UT:.2f} / {LT:.2f} V ✓",
    f"Divider current = {VCC:g} / 15 kΩ = {I_DIV * 1e3:.1f} mA;  hysteresis = {UT:.2f} − {LT:.2f} = {HYST:.2f} V",
    f"Pin 5 pe Vc: upper = Vc, lower = Vc / 2  →  Vc = 4 V pe 4.0 / 2.0 V",
    f"LED current = ({VOH} − {VLED:g}) / 1 kΩ = {I_LED * 1e3:.1f} mA  (555 output 200 mA tak de sakta hai)",
    f"Preview: monostable T = 1.1 R C = 1.1 × 100 kΩ × 10 µF = {T_MONO:.1f} s",
    f"!Result: output {UT:.2f} V pe LOW, {LT:.2f} V pe HIGH — 2/3 aur 1/3 VCC ka rule verify"], 38, size=29)

reveal("Precautions & Common Mistakes", [
    "!Galti: pin 4 (reset) khula — output bina wajah LOW / unstable",
    "!Galti: pin 2 aur pin 6 ka kaam ulta samajhna — 6 = OFF karta hai, 2 = ON karta hai",
    "Galti: pin 5 khula chhodna jab noise ho — 10 nF capacitor GND pe lagao",
    "Galti: CMOS 7555 ke saath NE555 ke current / voltage numbers maan lena",
    "Galti: 16 V se zyada supply, ya IC ulta (notch dekho)"], 32, size=31)

reveal("Viva Questions", [
    "Q1. 555 me kitne comparator?  → 2: threshold (2/3 VCC) aur trigger (1/3 VCC)",
    "Q2. 555 ke 3 modes?  → monostable (one-shot), astable (oscillator), bistable (flip-flop)",
    "Q3. Pin 5 ka kaam?  → threshold voltage badalna; use na ho to 10 nF se GND",
    "Q4. Pin 7 kya karta hai?  → output LOW pe capacitor ko GND se discharge",
    "Q5. Monostable time?  → T = 1.1 R C;  astable f = 1.44 / ((Ra + 2Rb) C)"], 30, size=30)

im, d, m, y = base(W, H, None)
d.text((m, 250), "Full theory PDF → description link", font=font(66, "Bold"), fill=FG)
d.text((m, 370), "Agla video: Voltage Regulators", font=font(56, "Bold"), fill=ACC)
d.text((m, 450), "7805 (fixed 5 V) aur LM317 (adjustable)", font=font(40, "Medium"), fill=FG)
d.text((m, 515), "Link screen pe hai →", font=font(40, "Medium"), fill=BLUE)
d.rounded_rectangle([1220, 640, 1820, 1000], 28, outline=MUT, width=3)
d.text((1520, 820), "Subscribe", font=font(64, "Bold"), fill=(255, 80, 80), anchor="mm")
scenes.append([(im, 9)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 440), "6 V pe OFF", font=font(110, "Bold"), fill=FG)
d.text((m, 570), "3 V pe ON?", font=font(110, "Bold"), fill=ACC)
draw_parts(d, lambda v: int(v * 1.15), 400, 1050)
d.text((m, 1340), "555 timer ka asli raaz", font=font(56, "Medium"), fill=ACC)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Formula", True)
d.text((SW // 2, 500), "Pin 6 > 2/3 VCC → LOW", font=font(68, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 650), "Pin 2 < 1/3 VCC → HIGH", font=font(68, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 800), "9 V → 6 V aur 3 V", font=font(70, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 950), "Beech me: yaad rakhta hai", font=font(60, "Bold"), fill=BLUE, anchor="mm")
d.text((SW // 2, 1100), "T = 1.1 R C", font=font(56, "Medium"), fill=MUT, anchor="mm")
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Andar ka circuit", True)
yy = paste(im, f"{OUT}/circuit_short.png", 30, 420, 1020)
bullets(d, ["!3 × 5k divider → 2 comparators → flip-flop", "Pins 2 + 6 jode = Schmitt trigger test"], m, yy + 40, SW - 2 * m, size=46)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Readings", True)
SROWS = [[SWEEP[k]["dir"], f"{SWEEP[k]['v']:.1f} V", SWEEP[k]["led"]] for k in (4, 5, 12, 13)]
table(d, 40, 380, SW - 80, ["Dir", "Pins 2+6", "LED"], SROWS, "Sample readings, NE555 @ 9 V", size=48, rowh=120)
short.append([(im, 10)])

im, d, m, y = base(SW, SH, "Graphs", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 330, 1040)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 520), "Upper (2/3 × 9)", font=font(62, "Medium"), fill=FG)
d.text((m, 600), f"= {UT:.2f} V", font=font(120, "Bold"), fill=ACC)
d.text((m, 810), "Lower (1/3 × 9)", font=font(62, "Medium"), fill=FG)
d.text((m, 900), f"= {LT:.2f} V", font=font(120, "Bold"), fill=ACC)
d.text((m, 1090), "Rule verify ✓", font=font(70, "Bold"), fill=(80, 220, 140))
short.append([(im, 7)])

im, d, m, y = base(SW, SH, "Viva me pucha jaata hai", True)
d.text((m, 600), "555 ka pin 5", font=font(70, "Bold"), fill=ACC)
d.text((m, 690), "kis kaam ka?", font=font(70, "Bold"), fill=ACC)
bullets(d, ["Control voltage: upper threshold = Vc, lower = Vc / 2. Use na ho to 10 nF se GND."], m, 840, SW - 2 * m, size=52)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: 7805 & LM317", font=font(52, "Medium"), fill=MUT)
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
