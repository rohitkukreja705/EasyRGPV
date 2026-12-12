import os, subprocess, sys
from PIL import Image, ImageDraw
from common import (font, circuit, graph, draw_parts, VCC, A_OL, RIN, IBIAS, SLEW, GBW, VOS, VSAT_P, VSAT_N, VREF, CMP, SWING,
                    VD_FULL, T_SLEW, RF, R1, BETA, G_IDEAL, G_REAL, BW, AMP, VIN_MAX, G_MEAS, VD_AT, I_RF)

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "ELECTRONIC COMPONENTS  •  08  •  OP-AMP 741"
STAG = "COMPONENTS • 08"
NAME = "Comp08_OpAmp"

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
d.text((m, 230), "Op-amp 741", font=font(100, "Bold"), fill=FG)
d.text((m, 355), "Pins, Golden Rules & First Amplifier", font=font(60, "Bold"), fill=FG)
d.text((m, 480), "Electronic Components  •  Part 08", font=font(46, "Medium"), fill=ACC)
d.text((m, 565), "Gain 2,00,000 — phir bhi hum 11 pe kyun chalate hain?", font=font(38, "Medium"), fill=MUT)
draw_parts(d, lambda v: int(v * 0.95), 1460, 820)
d.text((m, 960), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: 741 ke pins pehchanna, open-loop (comparator) aur feedback (non-inverting amp) me output naapna, golden rules check karna",
    "IC UA741 (DIP-8), breadboard",
    "Dual supply ±12 V (pin 7 = +12 V, pin 4 = −12 V, ground common)",
    "Resistors: Rf = 10 kΩ, R1 = 1 kΩ;  10 kΩ pots (Vin aur Vref ke liye)",
    "Digital multimeter (DC V), connecting wires"], 24, size=35)

def parts_extra(im, d, m, y):
    draw_parts(d, lambda v: int(v * 0.95), 1440, 560)

reveal("Theory", [
    "!Op-amp = differential amplifier: Vout = A (V+ − V−), A ≈ 2,00,000",
    f"Output supply se bahar nahi ja sakta: ±12 V pe ~{VSAT_P:+.1f} / {VSAT_N:.1f} V (saturation)",
    f"Bina feedback: sirf {VD_FULL * 1e6:.0f} µV ka farak → output full swing → comparator",
    "!Negative feedback (output → − pin) se gain resistors tay karte hain: 1 + Rf/R1",
    "!Golden rule 1: V+ = V−  (sirf feedback ke saath, saturation se pehle)",
    f"Golden rule 2: input current ≈ 0  (741: ~{IBIAS * 1e9:.0f} nA bias, input R ~{RIN / 1e6:.0f} MΩ)"], 42, extra=parts_extra, size=30)

def circ_steps():
    steps = []
    notes = ["A: Vin → (+) pin 3, Vref 2.0 V → (−) pin 2, koi feedback nahi",
             "!B: Vin → (+) pin 3;  Rf 10 kΩ output (6) se (−) pin 2;  R1 1 kΩ (−) se GND",
             "Dono me: pin 7 = +12 V, pin 4 = −12 V, sab GND common, DMM output pe"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Circuit Diagram")
        yy = paste(im, f"{OUT}/circuit_dark.png", 330, 170, 1260)
        bullets(d, notes[:k], m, yy + 4, W - 2 * m, size=31, gap=4)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
circ_steps()

reveal("Procedure", [
    "Supply OFF karke IC lagao: notch upar, pin 1 dot ke paas; pehle pin 7 aur pin 4 jodo",
    "Part A: Vref = 2.0 V set karo; Vin 0 se 4 V tak badhao, har step pe Vout likho",
    "!2.0 V ke paas chhote steps lo — dekho output kahan palat-ta hai",
    "Part B: Rf aur R1 lagao; Vin 0 se 1.1 V tak, Vout aur (−) pin ka voltage dono naapo",
    "!Jab Vout badhna band ho jaaye, wahi saturation — wahan V− bhi Vin se peeche reh jaata hai"], 32, size=33)

im, d, m, y = base(W, H, "Observation Tables (sample readings)")
d.text((m, y - 10), f"Part A: comparator (Vref = {VREF:.1f} V)", font=font(30, "Bold"), fill=BLUE)
table(d, m, y + 28, 600, ["Vin (V)", "Vout (V)"], [[f"{r['vin']:.2f}", f"{r['vout']:+.1f}"] for r in CMP], None, size=26, rowh=56)
XB = m + 680
d.text((XB, y - 10), "Part B: non-inverting (Rf 10 kΩ, R1 1 kΩ)", font=font(30, "Bold"), fill=BLUE)
table(d, XB, y + 28, W - XB - m, ["Vin (V)", "Vout (V)", "V− (V)", "Vout / Vin"],
      [[f"{r['vin']:.1f}", f"{r['vout']:.2f}", f"{r['vneg']:.3f}", "—" if r["gain"] is None else (f"{r['gain']:.2f}" + (" sat" if r["sat"] else ""))] for r in AMP],
      None, size=26, rowh=56)
d.text((XB, y + 28 + 56 * 10 + 12), f"Gain (slope 0.2→0.8 V) = {G_MEAS:.2f};  output {VSAT_P:.1f} V pe ruk gaya", font=font(28, "Bold"), fill=ACC)
scenes.append([(im, 32)])

im, d, m, y = base(W, H, "Graphs: comparator vs amplifier")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

reveal("Calculation & Result", [
    f"Gain = 1 + Rf/R1 = 1 + 10k/1k = {G_IDEAL:.0f};  finite A ke saath = {G_REAL:.4f} (farak 0.006 % — ignore)",
    f"Vin 0.8 V → Vout = 11 × 0.8 = 8.8 V;  measured {AMP[5]['vout']:.2f} V (+1 mV offset × 11)",
    f"V+ − V− = Vout / A = {AMP[5]['vout']:.2f} / 2,00,000 = {VD_AT * 1e6:.0f} µV → V+ ≈ V− ✓  (golden rule)",
    f"Max Vin = {VSAT_P:.1f} / 11 ≈ {VIN_MAX:.2f} V;  uske upar clipping",
    f"Comparator: full swing {SWING:.1f} V ke liye sirf {VD_FULL * 1e6:.0f} µV;  bandwidth gain 11 pe = 1 MHz / 11 ≈ {BW / 1e3:.0f} kHz",
    f"!Result: comparator 2.0 V pe palta ({VSAT_N:.1f} → {VSAT_P:+.1f} V); amplifier gain {G_MEAS:.1f} mila, 0.98 V tak linear"], 38, size=29)

reveal("Precautions & Common Mistakes", [
    "!Galti: sirf +12 V diya, pin 4 ko GND kar diya — negative output aayega hi nahi",
    "!Galti: Rf ko (+) pin pe jod diya — positive feedback, output ek side chipak jaata hai",
    "!Galti: 'output 15 V tak jaayega' — 741 supply se ~1–2 V kam pe hi saturate hota hai",
    "Galti: IC ulta lagana (notch dekho) — pin 4 aur 7 ulte, IC garam",
    "Galti: dono supplies ka GND alag chhodna; supply ON karke wiring badalna"], 32, size=31)

reveal("Viva Questions", [
    "Q1. Ideal op-amp ki properties?  → A = ∞, Rin = ∞, Rout = 0, bandwidth = ∞",
    "Q2. Virtual short kya hai?  → feedback ke saath V+ = V−, par current nahi behta",
    "Q3. Non-inverting gain?  → 1 + Rf/R1;  Rf = 0 → voltage follower (gain 1)",
    "Q4. Open loop me linear amplifier kyun nahi?  → µV me hi saturate, offset aur noise bhi amplify",
    f"Q5. Slew rate?  → output ki max speed, 741: {SLEW} V/µs; {SWING:.1f} V swing me ~{T_SLEW:.0f} µs"], 30, size=30)

im, d, m, y = base(W, H, None)
d.text((m, 250), "Full theory PDF → description link", font=font(66, "Bold"), fill=FG)
d.text((m, 370), "Agla video: 555 Timer IC", font=font(56, "Bold"), fill=ACC)
d.text((m, 450), "Andar ke 2 comparators — 1/3 aur 2/3 VCC", font=font(40, "Medium"), fill=FG)
d.text((m, 515), "Link screen pe hai →", font=font(40, "Medium"), fill=BLUE)
d.rounded_rectangle([1220, 640, 1820, 1000], 28, outline=MUT, width=3)
d.text((1520, 820), "Subscribe", font=font(64, "Bold"), fill=(255, 80, 80), anchor="mm")
scenes.append([(im, 9)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 440), "Gain: 2 lakh", font=font(108, "Bold"), fill=FG)
d.text((m, 570), "Use: sirf 11?", font=font(100, "Bold"), fill=ACC)
draw_parts(d, lambda v: int(v * 1.15), 400, 1050)
d.text((m, 1340), "741 op-amp ka raaz", font=font(56, "Medium"), fill=ACC)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Formula", True)
d.text((SW // 2, 500), "Vout = A (V+ − V−)", font=font(74, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 660), "Gain = 1 + Rf / R1", font=font(76, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 810), "= 1 + 10k / 1k = 11", font=font(70, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 960), "Golden rule: V+ = V−", font=font(66, "Bold"), fill=BLUE, anchor="mm")
d.text((SW // 2, 1110), "Input current ≈ 0", font=font(56, "Medium"), fill=MUT, anchor="mm")
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Circuit", True)
yy = paste(im, f"{OUT}/circuit_short.png", 30, 420, 1020)
bullets(d, ["!Rf output se (−) pin pe = negative feedback", "Bina Rf: comparator, output ±10 V pe chipka"], m, yy + 40, SW - 2 * m, size=46)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Readings", True)
SROWS = [[f"{AMP[k]['vin']:.1f} V", f"{AMP[k]['vout']:.2f} V", f"{AMP[k]['vneg']:.3f} V"] for k in (2, 5, 6, 8)]
table(d, 40, 380, SW - 80, ["Vin", "Vout", "V−"], SROWS, "Sample readings, 741 @ ±12 V", size=48, rowh=120)
short.append([(im, 10)])

im, d, m, y = base(SW, SH, "Graphs", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 330, 1040)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 520), "Gain (slope)", font=font(62, "Medium"), fill=FG)
d.text((m, 600), f"= {G_MEAS:.1f}", font=font(130, "Bold"), fill=ACC)
d.text((m, 810), "V+ − V− =", font=font(62, "Medium"), fill=FG)
d.text((m, 900), f"{VD_AT * 1e6:.0f} µV", font=font(120, "Bold"), fill=ACC)
d.text((m, 1090), "Golden rule ✓", font=font(70, "Bold"), fill=(80, 220, 140))
short.append([(im, 7)])

im, d, m, y = base(SW, SH, "Viva me pucha jaata hai", True)
d.text((m, 600), "Virtual short", font=font(70, "Bold"), fill=ACC)
d.text((m, 690), "kya hai?", font=font(70, "Bold"), fill=ACC)
bullets(d, ["V+ aur V− ka voltage barabar, lekin dono pins ke beech current zero."], m, 840, SW - 2 * m, size=52)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: 555 Timer IC", font=font(52, "Medium"), fill=MUT)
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
