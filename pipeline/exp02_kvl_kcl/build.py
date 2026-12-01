import os, subprocess, sys
from PIL import Image, ImageDraw
from common import font, circuit, graph, VS, V1, V2, I1, I2, I3, VSUM, ISUM, VERR, IERR, R1, R2, R3, RP, RT, TH_I1, TH_V1, TH_V2, TH_I2, TH_I3, N

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "RGPV BT-104 LAB  •  EXPERIMENT 2  •  KVL & KCL"

circuit(f"{OUT}/circuit_dark.png")
graph(f"{OUT}/graph_dark.png", dark=True)
graph(f"{OUT}/graph_dark_v.png", dark=True, size=(6.6, 8.4), vertical=True)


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
    d.text((m, 40 if not vertical else 120), TAG if not vertical else "RGPV LAB • EXP 2", font=font(26 if not vertical else 34), fill=MUT)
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


KVL_COLS = ["S.No", "Vs (V)", "V1 (V)", "V2 (V)", "V1+V2 (V)"]
KVL_ROWS = [[str(k + 1), f"{VS[k]:.2f}", f"{V1[k]:.2f}", f"{V2[k]:.2f}", f"{VSUM[k]:.2f}"] for k in range(N)]
KCL_COLS = ["S.No", "I1 (mA)", "I2 (mA)", "I3 (mA)", "I2+I3 (mA)"]
KCL_ROWS = [[str(k + 1), f"{I1[k]:.2f}", f"{I2[k]:.2f}", f"{I3[k]:.2f}", f"{ISUM[k]:.2f}"] for k in range(N)]
E3V = round(abs(VERR[2]) / VS[2] * 100, 2); E3I = round(abs(IERR[2]) / I1[2] * 100, 2)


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
d.text((m, 280), "KVL & KCL Verification", font=font(110, "Bold"), fill=FG)
d.text((m, 430), "Basic Electrical & Electronics Lab  •  Experiment 2", font=font(46, "Medium"), fill=ACC)
d.text((m, 520), "Ek hi circuit se dono laws — readings, calculation aur viva", font=font(40, "Medium"), fill=MUT)
d.text((m, 900), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: Kirchhoff's Voltage Law (KVL) aur Current Law (KCL) ko ek series-parallel circuit me verify karna",
    "DC regulated power supply (0–30 V)",
    "DC voltmeters (0–20 V) × 2  •  DC milliammeters (0–10 mA) × 3",
    "Resistors: R1 = 1 kΩ, R2 = 2.2 kΩ, R3 = 3.3 kΩ (1/4 W)",
    "Breadboard / connecting wires"], 20)

reveal("Theory: Kirchhoff ke do laws", [
    "!KVL: kisi bhi closed loop me saare voltages ka algebraic sum = 0",
    "Loop ke liye:  Vs − V1 − V2 = 0   →   Vs = V1 + V2",
    "!KCL: kisi node pe aane wala current = jaane wala current",
    "Node P pe:  I1 = I2 + I3",
    "KVL = energy conservation  •  KCL = charge conservation"], 22)

def circ(im, d, m, y): paste(im, f"{OUT}/circuit_dark.png", 880, 250, 990)
reveal("Circuit Diagram", [
    "R1 series me, R2 aur R3 aapas me parallel",
    "!A1 main line me → I1;  A2, A3 branches me → I2, I3",
    "!V1 → R1 ke across,  V2 → parallel combination (P–Q) ke across",
    f"Total R = 1 k + (2.2 k || 3.3 k) = 1 k + {RP/1000:.2f} k = {RT/1000:.2f} kΩ"], 22, extra=circ, size=36)

reveal("Procedure", [
    "Circuit diagram ke hisaab se connections karo, polarity check karo",
    "Supply knob zero pe rakh ke ON karo",
    "Vs = 4 V set karo, V1, V2 aur I1, I2, I3 note karo",
    "Vs = 8 V aur 12 V pe readings repeat karo",
    "Har reading me V1 + V2 aur I2 + I3 calculate karo",
    "Vs se aur I1 se compare karo"], 22, size=38)

# observation tables (single still)
im, d, m, y = base(W, H, "Observation Tables (sample readings)")
d.text((m + 120, y), "KVL table", font=font(36, "Bold"), fill=BLUE)
yy = table(d, m + 120, y + 55, W - 2 * m - 240, KVL_COLS, KVL_ROWS, None, size=34, rowh=64)
d.text((m + 120, yy + 30), "KCL table", font=font(36, "Bold"), fill=BLUE)
table(d, m + 120, yy + 85, W - 2 * m - 240, KCL_COLS, KCL_ROWS, None, size=34, rowh=64)
scenes.append([(im, 24)])

im, d, m, y = base(W, H, "Graph: Measured vs Sum")
paste(im, f"{OUT}/graph_dark.png", 120, 215, 1680)
scenes.append([(im, 18)])

reveal("Calculation & Result (reading 3, Vs = 12 V)", [
    f"KVL:  V1 + V2 = {V1[2]:.2f} + {V2[2]:.2f} = {VSUM[2]:.2f} V  ≈  Vs = {VS[2]:.2f} V   (error {E3V} %)",
    f"KCL:  I2 + I3 = {I2[2]:.2f} + {I3[2]:.2f} = {ISUM[2]:.2f} mA  ≈  I1 = {I1[2]:.2f} mA   (error {E3I} %)",
    f"Theory check: I1 = 12 V / {RT/1000:.2f} kΩ = {TH_I1} mA,  V1 = {TH_V1} V,  V2 = {TH_V2} V",
    "!Result: teeno readings me Vs ≈ V1 + V2 aur I1 ≈ I2 + I3",
    "!Isliye KVL aur KCL VERIFIED"], 24, size=36)

reveal("Precautions & Common Mistakes", [
    "Connections tight rakho, breadboard ke loose holes avoid karo",
    "Meters ki polarity: + terminal supply ke + side ki taraf",
    "Supply zero se badhao, ammeter range pehle badi rakho",
    "Reading ek hi supply setting pe saath me lo — supply drift na ho",
    "!Galti: V1 + V2 jodte waqt V2 ki jagah supply wala voltage dobara likh dena",
    "!Galti: ammeter ko resistor ke across (parallel) lagana → fuse ud sakta hai"], 24, size=35)

reveal("Viva Questions", [
    "Q1. KVL kis conservation law pe based hai?  → energy conservation",
    "Q2. KCL kis conservation law pe based hai?  → charge conservation",
    "Q3. Node kya hota hai?  → jahan do ya zyada elements milte hain",
    "Q4. Readings me thoda error kyu aata hai?  → meter resistance, tolerance, loose contacts",
    "Q5. Kya KVL/KCL AC circuit me bhi lagte hain?  → haan, instantaneous ya phasor values pe"], 30, size=35)

im, d, m, y = base(W, H, None)
d.text((m, 330), "Full theory PDF → description link", font=font(72, "Bold"), fill=FG)
d.text((m, 460), "Next: Exp-3  Superposition Theorem", font=font(52, "Medium"), fill=ACC)
d.text((m, 560), "Roz naye lab practicals — subscribe kar lo", font=font(42, "Medium"), fill=MUT)
scenes.append([(im, 7)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 560), "KVL + KCL", font=font(130, "Bold"), fill=FG)
d.text((m, 720), "1 circuit,", font=font(110, "Bold"), fill=ACC)
d.text((m, 850), "2 laws", font=font(110, "Bold"), fill=ACC)
d.text((m, 1020), "60 second me verify karo", font=font(56, "Medium"), fill=FG)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Formula", True)
d.text((SW // 2, 560), "Vs = V1 + V2", font=font(118, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 680), "KVL (loop)", font=font(48, "Medium"), fill=MUT, anchor="mm")
d.text((SW // 2, 880), "I1 = I2 + I3", font=font(118, "Bold"), fill=BLUE, anchor="mm")
d.text((SW // 2, 1000), "KCL (node)", font=font(48, "Medium"), fill=MUT, anchor="mm")
short.append([(im, 7)])

im, d, m, y = base(SW, SH, "Circuit", True)
yy = paste(im, f"{OUT}/circuit_dark.png", 20, 420, 1040)
bullets(d, ["R1 = 1 k series me", "R2 = 2.2 k || R3 = 3.3 k", "!3 ammeters + 2 voltmeters"], m, yy + 70, SW - 2 * m, size=52)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Readings", True)
d.text((m, 400), "KVL", font=font(46, "Bold"), fill=BLUE)
yy = table(d, 20, 460, SW - 40, KVL_COLS, KVL_ROWS, None, size=30, rowh=88)
d.text((m, yy + 60), "KCL", font=font(46, "Bold"), fill=BLUE)
table(d, 20, yy + 120, SW - 40, KCL_COLS, KCL_ROWS, None, size=30, rowh=88)
short.append([(im, 10)])

im, d, m, y = base(SW, SH, "Graph", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 330, 1040)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 560), f"{V1[2]:.2f} + {V2[2]:.2f} = {VSUM[2]:.2f} V", font=font(76, "Bold"), fill=ACC)
d.text((m, 660), f"≈ Vs = {VS[2]:.0f} V", font=font(64, "Medium"), fill=FG)
d.text((m, 800), f"{I2[2]:.2f} + {I3[2]:.2f} = {ISUM[2]:.2f} mA", font=font(76, "Bold"), fill=BLUE)
d.text((m, 900), f"≈ I1 = {I1[2]:.2f} mA", font=font(64, "Medium"), fill=FG)
d.text((m, 1060), "VERIFIED", font=font(120, "Bold"), fill=(80, 220, 140))
short.append([(im, 7)])

im, d, m, y = base(SW, SH, "Viva me pucha jaata hai", True)
d.text((m, 600), "KCL kis law pe", font=font(70, "Bold"), fill=ACC)
d.text((m, 690), "based hai?", font=font(70, "Bold"), fill=ACC)
bullets(d, ["Charge conservation pe — node pe charge na banta hai, na jama hota hai. KVL energy conservation pe based hai."], m, 840, SW - 2 * m, size=52)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: Superposition Theorem", font=font(52, "Medium"), fill=MUT)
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
if not os.environ.get("ONLY_SHORT"): render(scenes, "Exp02_KVL_KCL_long", LONG)
render(short, "Exp02_KVL_KCL_short", SHORT)
