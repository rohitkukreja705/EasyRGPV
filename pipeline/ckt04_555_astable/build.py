import os, subprocess, sys
from PIL import Image, ImageDraw
from common import *

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "BASIC CIRCUITS  •  04  •  555 ASTABLE LED BLINKER"
STAG = "BASIC CIRCUITS • 04"
NAME = "Ckt04_555_Astable"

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

def ms(x): return f"{x * 1000:.0f} ms"
def kk(x): return f"{x / 1e3:g} kΩ"

# 1 title
im, d, m, y = base(W, H, None)
d.text((m, 220), "555 Astable", font=font(104, "Bold"), fill=FG)
d.text((m, 345), "LED Blinker", font=font(80, "Bold"), fill=FG)
d.text((m, 470), "Basic Circuits  •  Part 04", font=font(46, "Medium"), fill=ACC)
d.text((m, 555), "Na Arduino, na code. Do resistor aur ek capacitor = 1 blink per second.", font=font(36, "Medium"), fill=MUT)
paste(im, f"{OUT}/circuit_short.png", 880, 610, 980)
d.text((m, 960), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: NE555 ko astable mode me jodkar ~1 Hz LED blinker design karna; tH, tL, frequency aur duty cycle naap kar formula se milana",
    "NE555 IC, 9 V supply (battery ya DC source), breadboard",
    "RA = 4.7 kΩ, RB = 68 kΩ (+ 22k, 33k, 47k, 100k table ke liye), C = 10 µF / 25 V electrolytic, 10 nF (pin 5)",
    "2 LED (red, green) + 2 × 470 Ω",
    "CRO (dual channel), multimeter, stopwatch (phone)"], 26, size=32)

def th_extra(im, d, m, y):
    d.rounded_rectangle([1180, y + 10, 1850, y + 500], 24, outline=ACC, width=3)
    d.text((1515, y + 60), "tH = 0.693 (RA + RB) C", font=font(34, "Bold"), fill=FG, anchor="mm")
    d.text((1515, y + 130), "tL = 0.693 · RB · C", font=font(34, "Bold"), fill=FG, anchor="mm")
    d.text((1515, y + 210), "f = 1.44 / ((RA + 2RB) C)", font=font(34, "Bold"), fill=ACC, anchor="mm")
    d.text((1515, y + 290), "D = (RA + RB) / (RA + 2RB)", font=font(34, "Bold"), fill=FG, anchor="mm")
    d.text((1515, y + 370), "0.693 = ln 2", font=font(32, "Bold"), fill=BLUE, anchor="mm")
    d.text((1515, y + 440), "C: 3 V ↔ 6 V (9 V supply)", font=font(30, "Bold"), fill=GRN, anchor="mm")

reveal("Theory", [
    "!Astable = koi stable state nahi: output khud HIGH-LOW hota rehta hai, trigger ki zaroorat nahi",
    "Charging: C, RA + RB se +9 V ki taraf chadhta hai; output HIGH (red LED ON)",
    "C = 2/3 VCC (6 V) → pin 6 comparator flip-flop reset → output LOW, pin 7 ON",
    "Discharging: C sirf RB se pin 7 me khaali hota hai (RA ka current seedha pin 7 me)",
    "C = 1/3 VCC (3 V) → pin 2 comparator set → output HIGH, pin 7 OFF → cycle repeat",
    "!Charge path (RA + RB) > discharge path (RB) → tH > tL, duty hamesha 50 % se zyada"], 52, extra=th_extra, size=29)

def circ_steps():
    steps = []
    notes = ["+9 V → RA → pin 7 → RB → pins 2 + 6 (jode hue) → C → GND;  pin 8 aur pin 4 (reset) +9 V pe, pin 1 GND",
             "!C ka + side pins 2/6 ki taraf;  pin 5 pe 10 nF se GND (noise filter)",
             "Pin 3 → 470 Ω → red LED → GND (HIGH me ON);  +9 V → 470 Ω → green LED → pin 3 (LOW me ON) = alternate flasher"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Circuit Diagram")
        yy = paste(im, f"{OUT}/circuit_dark.png", 400, 160, 1120)
        bullets(d, notes[:k], m, yy + 2, W - 2 * m, size=29, gap=2)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
circ_steps()

reveal("Procedure", [
    f"DMM se parts naapo: RA {RA_M / 1e3:.2f} kΩ, RB {RB_M / 1e3:.1f} kΩ, C {C_M * 1e6:.1f} µF (electrolytic ±20 %)",
    "Circuit banao; C ki polarity aur pin 4 → +9 V dobara check karo, phir supply ON",
    "CRO CH1 pin 3 pe, CH2 pins 2/6 (capacitor) pe; DC coupling, 2 V/div, 0.2 s/div",
    "CRO se tH (HIGH time) aur tL (LOW time) naapo; stopwatch se 60 s me red LED ke blink gino",
    "!RB badal kar (22k → 100k) har baar f aur duty note karo"], 34, size=31)

def obs():
    im, d, m, y = base(W, H, "Observation Table (sample readings)")
    yy = table(d, m, y - 10, W - 2 * m, ["", "tH", "tL", "T", "f", "Duty"],
               [["Theory (0.693)", ms(TH), ms(TL), ms(T), f"{FREQ:.2f} Hz", f"{DUTY * 100:.1f} %"],
                ["CRO (sample)", ms(TH_M), ms(TL_M), ms(T_M), f"{F_M:.2f} Hz", f"{DUTY_M * 100:.1f} %"]], None, size=30, rowh=62)
    table(d, m, yy + 30, W - 2 * m, ["RB", "tH (CRO)", "tL (CRO)", "f theory", "f measured", "Duty"],
          [[kk(r["rb"]), ms(r["thm"]), ms(r["tlm"]), f"{r['f']:.2f} Hz", f"{r['fm']:.2f} Hz", f"{r['dm']:.1f} %"] for r in SWEEP], None, size=28, rowh=56)
    d.text((W // 2, 1030), f"60 s me {BLINKS_60} blink  •  pehla HIGH lamba: {T_FIRST_M:.2f} s (C 0 V se shuru)", font=font(30, "Bold"), fill=ACC, anchor="mm")
    scenes.append([(im, 30)])
obs()

im, d, m, y = base(W, H, "Graph: capacitor waveform  +  f vs RB")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

reveal("Calculation & Result", [
    f"Design: f = 1 Hz, C = 10 µF, RA = 4.7k → RB = (1.44/(f·C) − RA)/2 = {RB_DESIGN / 1e3:.2f} kΩ → standard 68 kΩ",
    f"tH = 0.693 × 72.7k × 10 µF = {ms(TH)};  tL = 0.693 × 68k × 10 µF = {ms(TL)}",
    f"T = {ms(T)} → f = {FREQ:.2f} Hz;  duty = 72.7/140.7 = {DUTY * 100:.1f} %",
    f"Measured f = {F_M:.2f} Hz ({ERR:+.1f} %): C asal me {C_M * 1e6:.1f} µF hai — electrolytic tolerance",
    f"LED current: red (7.5 − 2.0)/470 = {I_LED1 * 1e3:.1f} mA;  green (9 − 2.1 − 0.1)/470 = {I_LED2 * 1e3:.1f} mA (limit 200 mA)",
    f"!Result: ~1 Hz blinker bana — f {F_M:.2f} Hz, duty {DUTY_M * 100:.1f} %, formula se {abs(ERR):.1f} % ke andar"], 48, size=29)

reveal("Precautions & Common Mistakes", [
    "!Galti: pin 4 (reset) khula chhoda — output beech beech me ruk jaata hai; pin 4 hamesha +9 V pe",
    "!Galti: electrolytic C ulta — leakage, garam, phool sakta hai; + side pins 2/6 ki taraf",
    f"Galti: RA bahut chhota (100 Ω) — discharge me ~{I_DIS_RA0 * 1e3:.0f} mA seedha pin 7 me; RA ≥ 1 kΩ rakho (yahan {I_DIS * 1e3:.1f} mA)",
    "Galti: LED bina resistor — 555 output 200 mA tak de sakta hai, LED jal jaayegi",
    "Galti: 50 % duty expect karna — is circuit me tH > tL hamesha; 50 % ke liye RB ke across diode lagao"], 38, size=30)

reveal("Viva Questions", [
    "Q1. Astable ko free-running kyun kehte hain?  → koi stable state nahi, bina trigger ke oscillate karta hai",
    "Q2. Capacitor kin voltages ke beech ghoomta hai?  → 1/3 VCC aur 2/3 VCC (9 V pe 3 V ↔ 6 V)",
    "Q3. 0.693 kahan se aaya?  → ln 2: 1/3 se 2/3 tak RC charging ka time = RC ln 2",
    "Q4. Duty 50 % se kam kyun nahi?  → charge RA + RB se, discharge sirf RB se → tH > tL",
    "Q5. Pehla blink lamba kyun?  → C 0 V se 2/3 VCC tak jaata hai: 1.1 (RA + RB) C"], 30, size=29)

im, d, m, y = base(W, H, None)
d.text((m, 250), "Full theory PDF → description link", font=font(66, "Bold"), fill=FG)
d.text((m, 370), "Agla video: 555 Monostable Timer", font=font(56, "Bold"), fill=ACC)
d.text((m, 450), "Button dabao → LED theek 10 second jale, phir khud band", font=font(40, "Medium"), fill=FG)
d.text((m, 515), "Link screen pe hai →", font=font(40, "Medium"), fill=BLUE)
d.rounded_rectangle([1220, 640, 1820, 1000], 28, outline=MUT, width=3)
d.text((1520, 820), "Subscribe", font=font(64, "Bold"), fill=(255, 80, 80), anchor="mm")
scenes.append([(im, 9)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 440), "LED blink", font=font(120, "Bold"), fill=FG)
d.text((m, 580), "bina code?", font=font(120, "Bold"), fill=ACC)
d.text((m, 740), "sirf 555 + 2 R + 1 C", font=font(62, "Medium"), fill=FG)
paste(im, f"{OUT}/circuit_short.png", 30, 860, 1020)
d.text((m, 1730), "1 Hz ke liye RB kitna?", font=font(62, "Bold"), fill=RED)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Formula", True)
d.text((SW // 2, 470), "f = 1.44 / ((RA + 2RB) C)", font=font(64, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 620), "RA 4.7k, C 10 µF, f = 1 Hz", font=font(60, "Bold"), fill=MUT, anchor="mm")
d.text((SW // 2, 770), "RB = (144k − 4.7k) / 2", font=font(68, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 890), f"= {RB_DESIGN / 1e3:.1f}k → 68 kΩ", font=font(84, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 1050), f"f = {FREQ:.2f} Hz", font=font(84, "Bold"), fill=GRN, anchor="mm")
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Circuit", True)
yy = paste(im, f"{OUT}/circuit_short.png", 20, 400, 1040)
bullets(d, ["!Pin 4 aur 8 → +9 V", "Pins 2 + 6 jode, C ka + unki taraf", "Red LED HIGH pe, green LOW pe"], m, yy + 40, SW - 2 * m, size=46)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Readings", True)
table(d, 40, 380, SW - 80, ["", "tH", "tL", "f"],
      [["Theory", ms(TH), ms(TL), f"{FREQ:.2f}"], ["CRO", ms(TH_M), ms(TL_M), f"{F_M:.2f}"]], "Sample readings, f in Hz", size=48, rowh=140)
d.text((m, 1000), f"60 s me {BLINKS_60} blink", font=font(70, "Bold"), fill=ACC)
d.text((m, 1110), f"Duty {DUTY_M * 100:.1f} % (> 50 %)", font=font(62, "Bold"), fill=BLUE)
short.append([(im, 10)])

im, d, m, y = base(SW, SH, "Graph", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 330, 1040)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 520), "Measured", font=font(62, "Medium"), fill=FG)
d.text((m, 600), f"{F_M:.2f} Hz", font=font(130, "Bold"), fill=ACC)
d.text((m, 770), f"formula se {ERR:+.1f} %", font=font(70, "Bold"), fill=RED)
d.text((m, 900), f"wajah: C asal me {C_M * 1e6:.1f} µF", font=font(60, "Bold"), fill=GRN)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Viva me pucha jaata hai", True)
d.text((m, 600), "Duty 50 % se", font=font(80, "Bold"), fill=ACC)
d.text((m, 700), "kam kyun nahi?", font=font(80, "Bold"), fill=ACC)
bullets(d, ["Charge RA + RB se, discharge sirf RB se. Isliye HIGH time hamesha LOW se lamba."], m, 860, SW - 2 * m, size=50)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: 555 Monostable Timer", font=font(52, "Medium"), fill=MUT)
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
