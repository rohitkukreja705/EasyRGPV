import os, subprocess, sys
from PIL import Image, ImageDraw
from common import *

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "BASIC CIRCUITS  •  05  •  555 MONOSTABLE TIMER"
STAG = "BASIC CIRCUITS • 05"
NAME = "Ckt05_555_Monostable"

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

RED = (255, 107, 107); GRN = (80, 220, 140)

def sec(x): return f"{x:.2f} s"
def kk(x): return f"{x / 1e3:g} kΩ"
def uf(x): return f"{x * 1e6:g} µF"

# 1 title
im, d, m, y = base(W, H, None)
d.text((m, 220), "555 Monostable", font=font(104, "Bold"), fill=FG)
d.text((m, 345), "Timer", font=font(80, "Bold"), fill=FG)
d.text((m, 470), "Basic Circuits  •  Part 05", font=font(46, "Medium"), fill=ACC)
d.text((m, 555), "Ek baar button dabao → LED theek ~10 second jale, phir khud band.", font=font(36, "Medium"), fill=MUT)
paste(im, f"{OUT}/circuit_short.png", 880, 610, 980)
d.text((m, 960), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: NE555 ko monostable mode me jodkar 10 s ka timer design karna; pulse time T naap kar T = 1.1 R C se milana",
    "NE555 IC, 9 V supply, breadboard, push button (START)",
    "R = 91 kΩ (+ 10k, 22k, 47k, 150k table ke liye), 10 kΩ pull-up, 470 Ω + LED",
    "C = 100 µF / 25 V electrolytic (+ 10 µF, 47 µF), 10 nF (pin 5)",
    "CRO (dual channel, slow time-base), multimeter, stopwatch (phone)"], 26, size=32)

def th_extra(im, d, m, y):
    d.rounded_rectangle([1180, y + 10, 1850, y + 500], 24, outline=ACC, width=3)
    d.text((1515, y + 60), "Vc = VCC (1 − e^(−t/RC))", font=font(32, "Bold"), fill=FG, anchor="mm")
    d.text((1515, y + 135), "Vc = 2/3 VCC  →  t = RC·ln 3", font=font(32, "Bold"), fill=FG, anchor="mm")
    d.text((1515, y + 220), "T = 1.1 R C", font=font(52, "Bold"), fill=ACC, anchor="mm")
    d.text((1515, y + 300), "ln 3 = 1.0986 ≈ 1.1", font=font(32, "Bold"), fill=BLUE, anchor="mm")
    d.text((1515, y + 370), "Trigger: pin 2 < 1/3 VCC (3 V)", font=font(30, "Bold"), fill=GRN, anchor="mm")
    d.text((1515, y + 440), "VCC badle, T nahi badalta", font=font(30, "Bold"), fill=FG, anchor="mm")

reveal("Theory", [
    "!Monostable = ek hi stable state (output LOW). Trigger milne par sirf ek baar, fixed time ke liye HIGH",
    "Normal: pin 7 ON → C ko 0 V pe pakad ke rakhta hai; output LOW, LED OFF",
    "START dabaya → pin 2 0 V (1/3 VCC = 3 V se neeche) → flip-flop set → output HIGH, pin 7 OFF",
    "Ab C, R se +9 V ki taraf charge hota hai (exponential)",
    "C = 2/3 VCC (6 V) → pin 6 comparator reset → output LOW, pin 7 C ko turant khaali kar deta hai",
    "!0 → 2/3 VCC ka time = RC ln 3 = 1.1 RC. VCC dono taraf cancel → time supply pe depend nahi"], 52, extra=th_extra, size=29)

def circ_steps():
    steps = []
    notes = ["+9 V → R (91 k) → pins 7 + 6 (jode hue) → C (100 µF) → GND;  pin 8 aur pin 4 (reset) +9 V, pin 1 GND",
             "!Pin 2: 10 k pull-up se +9 V pe HIGH; START button pin 2 ko GND karta hai = trigger",
             "Pin 3 → 470 Ω → LED → GND;  pin 5 → 10 nF → GND;  C ka + side pins 6/7 ki taraf"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Circuit Diagram")
        yy = paste(im, f"{OUT}/circuit_dark.png", 400, 160, 1120)
        bullets(d, notes[:k], m, yy + 2, W - 2 * m, size=29, gap=2)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
circ_steps()

reveal("Procedure", [
    f"DMM se parts naapo: R {R_M / 1e3:.1f} kΩ, C {C_M * 1e6:.1f} µF (electrolytic ±20 %)",
    "Circuit banao; C ki polarity, pin 4 → +9 V aur pin 2 ka pull-up check karo, phir supply ON",
    "CRO CH1 pin 3 pe, CH2 pins 6/7 (capacitor) pe; DC coupling, 2 V/div, 1 s/div (roll mode)",
    "START ek baar chhota sa dabao (< 1 s); CRO se output HIGH ka time T naapo, stopwatch se bhi",
    "!R badal kar (10k → 150k) aur phir C badal kar har baar T note karo"], 34, size=31)

def obs():
    im, d, m, y = base(W, H, "Observation Table (sample readings)")
    yy = table(d, m, y - 10, W - 2 * m, ["R (nominal)", "R (DMM)", "T = 1.1 R C", "T (CRO)", "Error"],
               [[kk(q["r"]), f"{q['rm'] / 1e3:.2f} kΩ", sec(q["t"]), sec(q["tm"]), f"{q['e']:+.1f} %"] for q in SWEEP], None, size=29, rowh=56)
    d.text((m, yy + 18), "C = 100 µF (DMM 104.2 µF)", font=font(28, "Medium"), fill=MUT)
    table(d, m, yy + 64, W - 2 * m, ["C (R = 91 kΩ)", "C (DMM)", "T = 1.1 R C", "T (CRO)"],
          [[uf(q["c"]), f"{q['cm'] * 1e6:.1f} µF", sec(q["t"]), sec(q["tm"])] for q in CSWEEP], None, size=28, rowh=54)
    d.text((W // 2, 1040), "Button dabaye rakha (12 s) → LED tab tak ON jab tak button chhoda nahi", font=font(30, "Bold"), fill=ACC, anchor="mm")
    scenes.append([(im, 30)])
obs()

im, d, m, y = base(W, H, "Graph: ek press ka waveform  +  T vs R")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

reveal("Calculation & Result", [
    f"Design: T = 10 s, C = 100 µF → R = T / (1.1 C) = 10 / (1.1 × 100 µF) = {R_DESIGN / 1e3:.1f} kΩ → standard 91 kΩ (E24)",
    f"Check: T = 1.1 × 91k × 100 µF = {T_11:.2f} s  (exact ln 3 se {T_EXACT:.2f} s)",
    f"Measured T = {T_M:.2f} s ({ERR:+.1f} %): C asal me {C_M * 1e6:.1f} µF hai — electrolytic tolerance",
    f"Agar 100 k laga diya (E12) → {T_IF_100K:.0f} s; 1 second ke liye 10 k ke saath C ≈ {C_FOR_1S * 1e6:.0f} µF",
    f"LED current = (7.5 − 2.0)/470 = {I_LED * 1e3:.1f} mA;  button dabane pe pull-up me {I_PU * 1e3:.1f} mA",
    f"!Result: 10 s timer bana — measured {T_M:.2f} s, formula se {abs(ERR):.1f} % ke andar; T, R aur C ke seedhe proportional"], 48, size=29)

reveal("Precautions & Common Mistakes", [
    "!Galti: pin 2 ka pull-up nahi lagaya — pin 2 hawa me, noise se apne aap trigger; 10 k se +9 V pe rakho",
    "!Galti: button T se zyada der dabaye rakha — pin 2 LOW rahe to output HIGH hi rehta hai; trigger pulse chhota",
    f"Galti: R bahut bada (1 MΩ+) — 6 V ke paas C me sirf ~{I_CH_END_1M * 1e6:.0f} µA, electrolytic leakage se timer khatam hi na ho",
    "Galti: pin 4 (reset) khula — timing beech me kat sakti hai; pin 4 +9 V pe",
    "Galti: sochna ki beech me dobara dabane se time badhega — 555 non-retriggerable hai, koi farak nahi"], 38, size=30)

reveal("Viva Questions", [
    "Q1. Monostable ki kitni stable states?  → ek (output LOW); HIGH state temporary (quasi-stable)",
    "Q2. T = 1.1 R C me 1.1 kahan se?  → C 0 se 2/3 VCC tak: t = RC ln 3 = 1.0986 RC",
    "Q3. VCC 9 se 12 V karne pe T?  → wahi rahega, thresholds bhi VCC ke saath badhte hain",
    "Q4. Trigger kab hota hai?  → pin 2 jab 1/3 VCC (3 V) se neeche jaaye",
    "Q5. Uses?  → timer, debounce, missing-pulse detector, PWM, staircase light"], 30, size=29)

im, d, m, y = base(W, H, None)
d.text((m, 250), "Full theory PDF → description link", font=font(66, "Bold"), fill=FG)
d.text((m, 370), "Agla video: Op-Amp Amplifier", font=font(56, "Bold"), fill=ACC)
d.text((m, 450), "Inverting & Non-inverting: gain khud set karo, Rf/Rin se", font=font(40, "Medium"), fill=FG)
d.text((m, 515), "Link screen pe hai →", font=font(40, "Medium"), fill=BLUE)
d.rounded_rectangle([1220, 640, 1820, 1000], 28, outline=MUT, width=3)
d.text((1520, 820), "Subscribe", font=font(64, "Bold"), fill=(255, 80, 80), anchor="mm")
scenes.append([(im, 9)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 440), "1 press =", font=font(120, "Bold"), fill=FG)
d.text((m, 580), "10 second", font=font(120, "Bold"), fill=ACC)
d.text((m, 740), "555 monostable timer", font=font(62, "Medium"), fill=FG)
paste(im, f"{OUT}/circuit_short.png", 30, 860, 1020)
d.text((m, 1730), "R kitna lagega?", font=font(62, "Bold"), fill=RED)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Formula", True)
d.text((SW // 2, 480), "T = 1.1 R C", font=font(110, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 640), "T = 10 s, C = 100 µF", font=font(60, "Bold"), fill=MUT, anchor="mm")
d.text((SW // 2, 790), "R = 10 / (1.1 × 100 µF)", font=font(64, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 920), f"= {R_DESIGN / 1e3:.1f}k → 91 kΩ", font=font(84, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 1080), "1.1 = ln 3", font=font(72, "Bold"), fill=GRN, anchor="mm")
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Circuit", True)
yy = paste(im, f"{OUT}/circuit_short.png", 20, 400, 1040)
bullets(d, ["!Pins 6 + 7 jode, R upar, C neeche", "Pin 2 pe 10k pull-up + button", "Pin 4 aur 8 → +9 V"], m, yy + 40, SW - 2 * m, size=46)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Readings", True)
table(d, 40, 380, SW - 80, ["R", "1.1RC", "CRO"],
      [[kk(q["r"]), sec(q["t"]), sec(q["tm"])] for q in SWEEP[1:]], "Sample readings, C = 100 µF", size=46, rowh=120)
d.text((m, 1120), "R double → T double", font=font(70, "Bold"), fill=ACC)
short.append([(im, 10)])

im, d, m, y = base(SW, SH, "Graph", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 330, 1040)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 520), "Measured", font=font(62, "Medium"), fill=FG)
d.text((m, 600), f"{T_M:.2f} s", font=font(130, "Bold"), fill=ACC)
d.text((m, 770), f"formula se {ERR:+.1f} %", font=font(70, "Bold"), fill=RED)
d.text((m, 900), f"wajah: C asal me {C_M * 1e6:.1f} µF", font=font(60, "Bold"), fill=GRN)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Viva me pucha jaata hai", True)
d.text((m, 600), "9 V se 12 V kiya,", font=font(80, "Bold"), fill=ACC)
d.text((m, 700), "time badlega?", font=font(80, "Bold"), fill=ACC)
bullets(d, ["Nahi. Thresholds bhi VCC ke saath badhte hain, isliye T = 1.1 R C hi rehta hai."], m, 860, SW - 2 * m, size=50)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: Op-Amp Amplifier", font=font(52, "Medium"), fill=MUT)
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
