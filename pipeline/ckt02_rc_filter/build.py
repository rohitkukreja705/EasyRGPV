import os, subprocess, sys
from PIL import Image, ImageDraw
from common import (font, circuit, graph, TLP, THP, R, C, RM, CM, FC, FCM, TAU, VIN, V_FC, lp, hp, db,
                    PWM_F, PR, PC, PWM_FC, PWM_G, FC_WRONG, FREQS)

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "BASIC CIRCUITS  •  02  •  RC LOW-PASS / HIGH-PASS FILTER"
STAG = "BASIC CIRCUITS • 02"
NAME = "Ckt02_RC_Filter"

circuit(f"{OUT}/circuit_dark.png")
circuit(f"{OUT}/circuit_short.png", label=False)
circuit(f"{OUT}/circuit_lp.png", label=False, mode="lp")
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

L1k = [r for r in TLP if r["f"] == 1000][0]; H1k = [r for r in THP if r["f"] == 1000][0]
L16 = [r for r in TLP if r["f"] == 1600][0]; H16 = [r for r in THP if r["f"] == 1600][0]
L10 = [r for r in TLP if r["f"] == 10000][0]; H100 = [r for r in THP if r["f"] == 100][0]
G10 = lp(10000)

# 1 title
im, d, m, y = base(W, H, None)
d.text((m, 230), "RC Filter", font=font(100, "Bold"), fill=FG)
d.text((m, 355), "Low-pass  &  High-pass", font=font(60, "Bold"), fill=FG)
d.text((m, 480), "Basic Circuits  •  Part 02", font=font(46, "Medium"), fill=ACC)
d.text((m, 565), f"Same R aur C — jagah badli, kaam ulta. {FC:.0f} Hz pe kya hota hai?", font=font(38, "Medium"), fill=MUT)
paste(im, f"{OUT}/circuit_short.png", 960, 600, 900)
d.text((m, 960), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: RC low-pass aur high-pass filter ka frequency response plot karna, cut-off frequency fc = 1/(2πRC) verify karna",
    "Function generator (sine, 10 Vpp), dual-channel CRO / DSO, probes",
    "R = 1 kΩ (¼ W, ±1 %), C = 0.1 µF ceramic ('104'), breadboard, wires",
    "Digital multimeter (R naapne ke liye), LCR meter ho to C bhi naap lo",
    "Semi-log graph paper (frequency log scale pe)"], 24, size=34)

def eq_extra(im, d, m, y):
    d.rounded_rectangle([1150, y + 10, 1850, y + 470], 24, outline=ACC, width=3)
    d.text((1500, y + 70), "Xc = 1 / (2π f C)", font=font(40, "Bold"), fill=FG, anchor="mm")
    d.text((1500, y + 150), "fc = 1 / (2π R C)", font=font(44, "Bold"), fill=ACC, anchor="mm")
    d.text((1500, y + 230), "LPF: 1 / √(1 + (f/fc)²)", font=font(34, "Bold"), fill=FG, anchor="mm")
    d.text((1500, y + 300), "HPF: (f/fc) / √(1 + (f/fc)²)", font=font(34, "Bold"), fill=FG, anchor="mm")
    d.text((1500, y + 390), "fc pe: 0.707 = −3 dB", font=font(40, "Bold"), fill=ACC, anchor="mm")

reveal("Theory", [
    "!Capacitor ka reactance Xc = 1/(2πfC): low f pe bahut bada (open jaisa), high f pe chhota (short jaisa)",
    "R aur C ek AC voltage divider hain — jahan zyada 'resistance', wahan zyada voltage",
    "Low-pass: Vout C ke across → low f pass, high f C se ground ho jaati hai",
    "High-pass: Vout R ke across → C DC aur low f rok deta hai",
    f"!Jab Xc = R: f = fc = 1/(2π × 1k × 0.1 µ) = {FC:.0f} Hz → gain 0.707 (−3 dB), phase ±45°",
    "Iske baad first-order filter −20 dB/decade se girta hai"], 50, extra=eq_extra, size=29)

def circ_steps():
    steps = []
    notes = ["Func. gen → R → C → ground (LPF);  C aur R ki jagah badlo → HPF",
             "!CH1 input pe, CH2 output pe — dono probe ki ground clip circuit GND pe",
             "Har frequency pe CH1 = 10 Vpp check karo, CH2 ka Vpp aur time-shift note karo"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Circuit Diagram")
        yy = paste(im, f"{OUT}/circuit_dark.png", 380, 165, 1160)
        bullets(d, notes[:k], m, yy + 4, W - 2 * m, size=31, gap=4)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
circ_steps()

reveal("Procedure", [
    f"DMM / LCR se R aur C naapo (sample: {RM / 1e3:.2f} kΩ, {CM * 1e6:.3f} µF) → expected fc = {FCM:.0f} Hz",
    "Low-pass circuit banao, function generator sine 10 Vpp, 100 Hz pe set karo",
    "Frequency 100 Hz → 20 kHz tak badlo (100, 200, 500, 1k, 1.6k, 2k, 5k, 10k, 20k)",
    "!Har step pe CH1 dobara 10 Vpp karo, phir CH2 ka Vpp aur phase (Δt × f × 360°) note karo",
    "R aur C swap karke high-pass ke liye same readings lo; gain (dB) = 20 log(Vout/Vin)"], 34, size=31)

im, d, m, y = base(W, H, "Observation Table (sample readings, Vin = 10 Vpp)")
cols = ["f (Hz)", "LPF Vout", "LPF dB", "LPF φ", "HPF Vout", "HPF dB", "HPF φ"]
table(d, m, y, W - 2 * m, cols,
      [[f"{l['f']:,}", f"{l['vout']:.2f}", f"{l['db']:.1f}", f"{l['ph']:.0f}°", f"{h['vout']:.2f}", f"{h['db']:.1f}".replace("-0.0", "0.0"), f"{h['ph']:.0f}°"] for l, h in zip(TLP, THP)],
      None, size=28, rowh=64)
d.text((W // 2, 1000), f"Vout in Vpp. Measured R, C se fc = {FCM:.0f} Hz — isliye 1.6 kHz row me dono ~7 Vpp", font=font(28, "Medium"), fill=MUT, anchor="mm")
scenes.append([(im, 30)])

im, d, m, y = base(W, H, "Graphs: Bode plot (gain & phase)")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

reveal("Calculation & Result", [
    f"fc = 1 / (2π × 1000 × 0.1×10⁻⁶) = {FC:.1f} Hz;  measured parts se {FCM:.0f} Hz",
    f"fc pe Xc = R = 1 kΩ → Vout = 10/√2 = {V_FC:.2f} Vpp;  reading LPF {L16['vout']:.2f}, HPF {H16['vout']:.2f} ✓",
    f"10 kHz LPF: 1/√(1 + (10000/{FC:.0f})²) = {G10:.3f} → {VIN * G10:.2f} Vpp (reading {L10['vout']:.2f}), {db(G10):.1f} dB",
    f"Check @1 kHz: LPF² + HPF² = {L1k['gain']:.3f}² + {H1k['gain']:.3f}² = {L1k['gain'] ** 2 + H1k['gain'] ** 2:.3f} ≈ 1",
    f"Use: Arduino PWM {PWM_F} Hz → 10 kΩ + 10 µF LPF (fc {PWM_FC:.2f} Hz) → ripple sirf {PWM_G * 100:.2f} % = smooth DC",
    f"!Result: −3 dB point ≈ {FCM:.0f} Hz (theory {FC:.0f} Hz), phase ±45° there, slope −20 dB/decade"], 46, size=29)

reveal("Precautions & Common Mistakes", [
    f"!Galti: fc = 1/(RC) likhna — 2π bhool gaye to {FC_WRONG / 1000:.0f} kHz aayega, asli {FC / 1000:.2f} kHz (6.28× galat)",
    "!Galti: output galat component se lena — LPF me C ke across, HPF me R ke across",
    "Galti: CRO probes ki ground alag-alag points pe — dono ground circuit GND pe hi lagao",
    "Vpp aur Vrms mix mat karo; har frequency pe input 10 Vpp dobara set karo",
    "R >> generator ka 50 Ω output rakho, warna fc khisak jaata hai"], 36, size=30)

reveal("Viva Questions", [
    "Q1. Cut-off frequency kya hai?  → jahan gain 0.707 (−3 dB) ho jaata hai, Xc = R",
    "Q2. −3 dB ko half-power point kyun kehte?  → P = V²/R: 0.707² = 0.5",
    "Q3. First-order RC filter ka slope?  → −20 dB/decade (−6 dB/octave)",
    "Q4. fc pe phase kitna?  → LPF −45°, HPF +45° (dono me 90° ka farak)",
    "Q5. Uses?  → LPF: PWM → DC, noise hatana;  HPF: coupling capacitor, DC block"], 30, size=29)

im, d, m, y = base(W, H, None)
d.text((m, 250), "Full theory PDF → description link", font=font(66, "Bold"), fill=FG)
d.text((m, 370), "Agla video: Transistor Switch se Relay", font=font(56, "Bold"), fill=ACC)
d.text((m, 450), "Arduino ka 5 V pin, 12 V relay — beech me ek BC547 + diode", font=font(40, "Medium"), fill=FG)
d.text((m, 515), "Link screen pe hai →", font=font(40, "Medium"), fill=BLUE)
d.rounded_rectangle([1220, 640, 1820, 1000], 28, outline=MUT, width=3)
d.text((1520, 820), "Subscribe", font=font(64, "Bold"), fill=(255, 80, 80), anchor="mm")
scenes.append([(im, 9)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 440), "1 R + 1 C", font=font(120, "Bold"), fill=FG)
d.text((m, 580), "= FILTER", font=font(120, "Bold"), fill=ACC)
d.text((m, 740), "jagah badlo, kaam ulta", font=font(64, "Medium"), fill=FG)
paste(im, f"{OUT}/circuit_lp.png", 140, 830, 800)
d.text((m, 1730), f"{FC:.0f} Hz pe kya hota hai?", font=font(60, "Bold"), fill=(255, 107, 107))
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Formula", True)
d.text((300, 590), "fc =", font=font(90, "Bold"), fill=FG, anchor="rm")
d.text((640, 530), "1", font=font(90, "Bold"), fill=FG, anchor="mm")
d.line([(420, 600), (860, 600)], fill=FG, width=5)
d.text((640, 670), "2π R C", font=font(90, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 850), "= 1 / (2π × 1k × 0.1µ)", font=font(60, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 980), f"= {FC:.0f} Hz", font=font(100, "Bold"), fill=ACC, anchor="mm")
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Circuit", True)
yy = paste(im, f"{OUT}/circuit_lp.png", 40, 380, 1000)
bullets(d, ["!Low-pass: output C ke across", "High-pass: R aur C swap, output R ke across"], m, yy + 40, SW - 2 * m, size=46)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Readings (10 Vpp in)", True)
SROWS = [[f"{l['f']:,}", f"{l['vout']:.2f}", f"{h['vout']:.2f}"] for l, h in zip(TLP, THP) if l["f"] in (100, 1600, 10000)]
table(d, 40, 380, SW - 80, ["f (Hz)", "LPF", "HPF"], SROWS, "Sample readings, Vout in Vpp", size=54, rowh=140)
short.append([(im, 10)])

im, d, m, y = base(SW, SH, "Bode plot", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 330, 1040)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 520), f"{FC:.0f} Hz pe:", font=font(62, "Medium"), fill=FG)
d.text((m, 600), "10 → 7.07 Vpp", font=font(110, "Bold"), fill=ACC)
d.text((m, 800), "−3 dB, phase 45°", font=font(84, "Bold"), fill=(255, 107, 107))
d.text((m, 980), "Uske baad −20 dB/decade", font=font(64, "Bold"), fill=(80, 220, 140))
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Viva me pucha jaata hai", True)
d.text((m, 600), "−3 dB ko half-power", font=font(70, "Bold"), fill=ACC)
d.text((m, 690), "point kyun kehte?", font=font(70, "Bold"), fill=ACC)
bullets(d, ["Power V² ke saath badhti hai: 0.707² = 0.5, yaani aadhi power."], m, 840, SW - 2 * m, size=52)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: Transistor + Relay", font=font(52, "Medium"), fill=MUT)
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
