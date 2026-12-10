import os, subprocess, sys
from PIL import Image, ImageDraw
from common import (font, circuit, graph, draw_parts, DMM_ROWS, V_DMM_SI, V_DMM_RED, V_DMM_BLUE, VS, R_LIST, I_LED, V_LED, I_CHECK, SAFE,
                    I_MAX, VF_DES, R5, R5S, I5, P5, R12, R12S, I12, P12, I_NOR, VD_S, RD, VZ_REV, IZ_REV, VN_REV)

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "ELECTRONIC COMPONENTS  •  04  •  DIODE, LED & ZENER: PEHCHAAN AUR TESTING"
STAG = "COMPONENTS • 04"
NAME = "Comp04_Diode_LED_Zener"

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
d.text((m, 230), "Diode, LED & Zener", font=font(100, "Bold"), fill=FG)
d.text((m, 355), "Pehchaan, Testing & LED Resistor", font=font(66, "Bold"), fill=FG)
d.text((m, 480), "Electronic Components  •  Part 04", font=font(46, "Medium"), fill=ACC)
d.text((m, 565), "Multimeter pe zener 5.1 V kyun nahi dikhata?", font=font(40, "Medium"), fill=MUT)
draw_parts(d, lambda v: int(v * 1.15), 900, 790)
d.text((m, 960), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: diode, LED aur zener ki polarity pehchanna, multimeter se test karna, aur LED ke liye sahi series resistor chunna",
    "Components: 1N4007 diode, 5 mm red / green / blue LED, zener 1N4733A (5V1)",
    "Resistors: 1 kΩ, 470, 330, 220, 150, 100 Ω (¼ W)",
    "Digital multimeter (diode mode), DC milliammeter, DC voltmeter",
    "DC supply 5 V aur 12 V, breadboard, connecting wires"], 24, size=35)

def parts_extra(im, d, m, y):
    draw_parts(d, lambda v: int(v * 0.95), 1010, 470)

reveal("Theory", [
    "!Diode = one-way valve: anode (+) se cathode (−) tak hi current; band wala side cathode",
    "Si diode ~0.6–0.7 V pe ON;  LED ka Vf rang pe depend: red ~2 V, green ~2.2 V, blue/white ~3 V",
    "!LED ke saath hamesha series resistor:  R = (Vs − Vf) / I",
    "Zener reverse me lagta hai: breakdown pe voltage fix (5V1 = 5.1 V)",
    "!DMM diode mode ~1 mA aur ~3 V se test karta hai — isliye 5.1 V zener reverse me OL dikhata hai"], 36, extra=parts_extra, size=29)

def circ_steps():
    steps = []
    notes = ["5 V supply → milliammeter (series) → R → LED (anode upar) → wapas",
             "Voltmeter sirf LED ke across: Vf naapo;  R badal-badal ke readings lo",
             "!Pehle 1 kΩ se shuru karo, phir chhota R — 20 mA cross mat karo"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Circuit Diagram")
        yy = paste(im, f"{OUT}/circuit_dark.png", 280, 180, 1360)
        bullets(d, notes[:k], m, yy + 6, W - 2 * m, size=32, gap=6)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
circ_steps()

reveal("Procedure", [
    "Part A: band / lamba-chhota leg / flat edge dekh ke har part ka anode-cathode mark karo",
    "Part B: DMM diode mode — red probe anode pe, black cathode pe; phir ulta karke dekho",
    "!Part C: 5 V, LED + resistor; R = 1 kΩ se 100 Ω tak badlo, har baar I aur Vf note karo",
    "Part D: zener aur 1N4007 ko reverse me, 12 V + 1 kΩ se — dono ke across voltage naapo",
    "Readings se check karo: I = (Vs − Vf) / R;  supply OFF karke hi R badlo"], 30, size=34)

im, d, m, y = base(W, H, "Observation Tables (sample readings)")
d.text((m, y - 10), "Part B: DMM diode mode", font=font(30, "Bold"), fill=BLUE)
table(d, m, y + 28, 860, ["Part", "Red probe", "Reading (V)"], [[a, b, c] for a, b, c, _ in DMM_ROWS], None, size=25, rowh=60)
XB = m + 920
d.text((XB, y - 10), f"Part C: red LED, Vs = {VS:g} V", font=font(30, "Bold"), fill=BLUE)
table(d, XB, y + 28, W - XB - m, ["R (Ω)", "I (mA)", "Vf (V)", "Check"],
      [[f"{r:g}", f"{i:.2f}", f"{v:.2f}", c] for r, i, v, c in zip(R_LIST, I_LED, V_LED, SAFE)], None, size=27, rowh=60)
d.text((m, 800), f"Part D (reverse, 12 V + 1 kΩ):  Zener → {VZ_REV:.2f} V ({IZ_REV:.1f} mA, 5V1 ±5% ke andar)   •   1N4007 → {VN_REV:.2f} V",
       font=font(32, "Bold"), fill=ACC)
scenes.append([(im, 30)])

im, d, m, y = base(W, H, "Graphs: Vf by colour, I vs R")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

reveal("Calculation & Result", [
    f"Check: R = 220 Ω pe I = (5 − {V_LED[3]:.2f}) / 220 = {I_CHECK[3]:.2f} mA;  meter ne {I_LED[3]:.2f} mA dikhaya ✓",
    f"Design 15 mA @ 5 V:  R = (5 − {VF_DES:.2f}) / 0.015 = {R5:.0f} Ω → agla standard {R5S} Ω → {I5 * 1e3:.1f} mA",
    f"Design 15 mA @ 12 V:  R = (12 − {VF_DES:.2f}) / 0.015 = {R12:.0f} Ω → {R12S} Ω;  P = I²R = {P12 * 1e3:.0f} mW → ¼ W OK",
    f"Bina resistor (5 V): sirf taar ka ~1 Ω → current 300 mA se upar — 20 mA LED turant kharab",
    f"!Result: red LED Vf ≈ 2 V;  5 V pe {R5S} Ω, 12 V pe {R12S} Ω;  zener reverse me {VZ_REV:.2f} V pe clamp, normal diode nahi"], 32, size=30)

reveal("Precautions & Common Mistakes", [
    "!Galti: LED seedha 5 V / 9 V battery pe — resistor ke bina LED jal jaati hai",
    "!Galti: LED ulta — jalegi nahi; lamba leg (+) supply ki taraf",
    "!Galti: zener forward me lagaya — 5.1 V ki jagah sirf ~0.7 V milega",
    "!Galti: DMM pe zener reverse OL dekh ke 'kharab' maan liya — DMM ka test voltage hi 3 V hai",
    "Kai LEDs parallel me ek hi resistor se mat chalao — har LED ka apna resistor"], 28, size=32)

reveal("Viva Questions", [
    "Q1. Diode pe silver band?  → cathode (−) side",
    "Q2. LED ka Vf Si diode se zyada kyun?  → material ka bandgap zyada; wahi rang bhi decide karta hai",
    f"Q3. 5 V pe red LED ke liye R?  → (5 − 2) / 15 mA ≈ 200 Ω → {R5S} Ω",
    "Q4. Zener reverse me kyun?  → breakdown region me voltage almost constant rehta hai",
    "Q5. Zener aur normal diode kaise pehchane?  → reverse me supply + R: zener 5.1 V pe ruk jaata hai"], 30, size=31)

im, d, m, y = base(W, H, None)
d.text((m, 330), "Full theory PDF → description link", font=font(72, "Bold"), fill=FG)
d.text((m, 460), "Next: BJT — NPN / PNP as a switch", font=font(50, "Medium"), fill=ACC)
d.text((m, 560), "Components series chal rahi hai — subscribe kar lo", font=font(42, "Medium"), fill=MUT)
scenes.append([(im, 7)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 440), "LED + 5 V =", font=font(100, "Bold"), fill=FG)
d.text((m, 570), "kitna resistor?", font=font(80, "Bold"), fill=ACC)
draw_parts(d, lambda v: int(v * 1.12), 40, 930)
d.text((m, 1260), "Diode • LED • Zener", font=font(60, "Medium"), fill=ACC)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Formula", True)
d.text((SW // 2, 500), "R = (Vs − Vf) / I", font=font(96, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 680), "Red Vf ≈ 2 V", font=font(76, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 810), "Blue / White ≈ 3 V", font=font(68, "Bold"), fill=BLUE, anchor="mm")
d.text((SW // 2, 940), "Si diode ≈ 0.7 V", font=font(68, "Bold"), fill=BLUE, anchor="mm")
d.text((SW // 2, 1090), "LED max ≈ 20 mA", font=font(56, "Medium"), fill=MUT, anchor="mm")
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Circuit", True)
yy = paste(im, f"{OUT}/circuit_short.png", 30, 420, 1020)
bullets(d, ["!Lamba leg (+) resistor ki taraf", "Ammeter series, voltmeter LED ke across"], m, yy + 40, SW - 2 * m, size=46)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Readings", True)
SROWS = [[f"{R_LIST[j]:g} Ω", f"{I_LED[j]:.1f} mA", SAFE[j]] for j in (0, 3, 4, 5)]
table(d, 40, 380, SW - 80, ["R", "I", "LED"], SROWS, "Sample readings, 5 V", size=46, rowh=120)
short.append([(im, 10)])

im, d, m, y = base(SW, SH, "Graphs", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 330, 1040)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 520), f"R = (5 − {VF_DES:.1f}) / 15 mA", font=font(62, "Medium"), fill=FG)
d.text((m, 600), f"= {R5:.0f} Ω", font=font(120, "Bold"), fill=ACC)
d.text((m, 810), "Standard value", font=font(64, "Medium"), fill=FG)
d.text((m, 900), f"→ {R5S} Ω", font=font(120, "Bold"), fill=ACC)
d.text((m, 1090), f"I = {I5 * 1e3:.1f} mA ✓", font=font(70, "Bold"), fill=(80, 220, 140))
short.append([(im, 7)])

im, d, m, y = base(SW, SH, "Viva me pucha jaata hai", True)
d.text((m, 600), "DMM pe zener", font=font(70, "Bold"), fill=ACC)
d.text((m, 690), "reverse me OL?", font=font(70, "Bold"), fill=ACC)
bullets(d, ["DMM ka test voltage ~3 V, zener ko 5.1 V chahiye. Zener theek hai!"], m, 840, SW - 2 * m, size=52)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: BJT as a switch", font=font(52, "Medium"), fill=MUT)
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
