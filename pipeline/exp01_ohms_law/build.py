import os, subprocess, sys
from PIL import Image, ImageDraw
from common import font, circuit, graph, V, I, R, RAVG

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "RGPV BT-104 LAB  •  EXPERIMENT 1  •  OHM'S LAW"

circuit(f"{OUT}/circuit_dark.png")
graph(f"{OUT}/graph_dark.png", dark=True)
graph(f"{OUT}/graph_dark_v.png", dark=True, size=(6.6, 5.6))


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
    d.text((m, 40 if not vertical else 120), TAG if not vertical else "RGPV LAB • EXP 1", font=font(26 if not vertical else 34), fill=MUT)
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


def table(d, x, y, W, size=36, rowh=70):
    cols = ["S.No", "V (volt)", "I (mA)", "R = V/I (Ω)"]
    cw = W / 4
    f, fb = font(size, "Medium"), font(size, "Bold")
    d.rectangle([x, y, x + W, y + rowh], fill=(32, 44, 64))
    for j, c in enumerate(cols):
        d.text((x + cw * j + cw / 2, y + rowh / 2), c, font=fb, fill=ACC, anchor="mm")
    for i in range(5):
        yy = y + rowh * (i + 1)
        if i % 2: d.rectangle([x, yy, x + W, yy + rowh], fill=(22, 32, 48))
        for j, v in enumerate([i + 1, V[i], I[i], R[i]]):
            d.text((x + cw * j + cw / 2, yy + rowh / 2), str(v), font=f, fill=FG, anchor="mm")
    yy = y + rowh * 6
    d.rectangle([x, yy, x + W, yy + rowh], outline=ACC, width=3)
    d.text((x + W / 2, yy + rowh / 2), f"Mean R = {RAVG} Ω  (nominal 100 Ω)", font=fb, fill=ACC, anchor="mm")
    return yy + rowh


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
d.text((m, 300), "Ohm's Law Verification", font=font(110, "Bold"), fill=FG)
d.text((m, 450), "Basic Electrical & Electronics Lab  •  Experiment 1", font=font(46, "Medium"), fill=ACC)
d.text((m, 540), "Aim, circuit, readings, graph aur viva — sab ek video me", font=font(40, "Medium"), fill=MUT)
d.text((m, 900), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: Ohm's law verify karna — R constant rakh ke V aur I ka relation check karna",
    "DC regulated power supply (0–30 V)",
    "DC ammeter (0–200 mA)  •  DC voltmeter (0–20 V)",
    "Resistor 100 Ω  •  Rheostat",
    "Connecting wires / breadboard"], 18)

reveal("Theory: Ohm's Law kya kehta hai?", [
    "Temperature aur physical conditions same rahe, to conductor me current I uske across voltage V ke directly proportional hota hai",
    "!V ∝ I   →   V = I × R",
    "R = resistance, unit ohm (Ω).  1 Ω = 1 V / 1 A",
    "Simple bhasha me: voltage double karo → current bhi double"], 20)

def circ(im, d, m, y): paste(im, f"{OUT}/circuit_dark.png", 900, 260, 960)
reveal("Circuit Diagram", [
    "!Ammeter hamesha SERIES me",
    "!Voltmeter hamesha PARALLEL (R ke across)",
    "Rheostat se current control karte hain",
    "Meter ka + terminal supply ke + side pe"], 20, extra=circ)

reveal("Procedure", [
    "Circuit diagram ke hisaab se connections karo",
    "Supply knob zero pe rakh ke ON karo",
    "Voltage 2 V pe set karo, V aur I note karo",
    "2 V ke steps me 10 V tak readings lo",
    "Har reading ke liye R = V / I calculate karo",
    "V vs I graph plot karo"], 22, size=38)

# observation table (single still)
im, d, m, y = base(W, H, "Observation Table")
table(d, m + 150, y + 10, W - 2 * m - 300, size=38, rowh=78)
scenes.append([(im, 22)])

im, d, m, y = base(W, H, "Graph: V vs I")
paste(im, f"{OUT}/graph_dark.png", 260, 230, 1400)
scenes.append([(im, 18)])

reveal("Calculation & Result", [
    "Example (reading 3):  R = 6 V / 0.0597 A = 100.5 Ω",
    f"Mean R = (101.0 + 99.8 + 100.5 + 99.6 + 100.4) / 5 = {RAVG} Ω",
    "!Result: V–I graph straight line hai aur R lagbhag constant (~100 Ω) hai",
    "!Isliye Ohm's law VERIFIED"], 20)

reveal("Precautions & Common Mistakes", [
    "Connections tight rakho, loose wire = galat reading",
    "Meters ki polarity check karo (+ to +)",
    "Supply hamesha zero se badhao",
    "Resistor garam na ho — high current pe der tak mat chalao",
    "Meter seedha saamne se padho (parallax error)",
    "!Galti: ammeter ko parallel me lagana → ammeter/fuse ud sakta hai"], 22, size=36)

reveal("Viva Questions", [
    "Q1. Ohm's law kya hai?  → V = IR, temperature constant ho to",
    "Q2. Ohm's law kab follow nahi hota?  → diode, transistor, bulb filament (non-ohmic)",
    "Q3. Ammeter series me kyu?  → bahut kam resistance, poora current isme se jaaye",
    "Q4. Voltmeter parallel me kyu?  → bahut zyada resistance, same voltage measure kare",
    "Q5. V–I graph ka slope kya batata hai?  → resistance R"], 28, size=36)

im, d, m, y = base(W, H, None)
d.text((m, 330), "Full theory PDF → description link", font=font(72, "Bold"), fill=FG)
d.text((m, 460), "Next: Exp-2  KVL & KCL Verification", font=font(52, "Medium"), fill=ACC)
d.text((m, 560), "Roz naye lab practicals — subscribe kar lo", font=font(42, "Medium"), fill=MUT)
scenes.append([(im, 7)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 600), "Ohm's Law", font=font(130, "Bold"), fill=FG)
d.text((m, 760), "Practical", font=font(130, "Bold"), fill=ACC)
d.text((m, 940), "1 minute me poora samjho", font=font(56, "Medium"), fill=FG)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Formula", True)
d.text((SW // 2, 650), "V = I × R", font=font(150, "Bold"), fill=ACC, anchor="mm")
bullets(d, ["Voltage double → current double", "R constant rehta hai (temperature same ho to)"], m, 850, SW - 2 * m, size=50)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, "Circuit", True)
yy = paste(im, f"{OUT}/circuit_dark.png", 20, 420, 1040)
bullets(d, ["!Ammeter → SERIES", "!Voltmeter → PARALLEL", "Rheostat → current control"], m, yy + 80, SW - 2 * m, size=54)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Readings", True)
table(d, 30, 500, SW - 60, size=34, rowh=95)
short.append([(im, 10)])

im, d, m, y = base(SW, SH, "Graph", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 450, 1040)
d.text((m, 1450), "Straight line = Ohm's law follow ho raha hai", font=font(48, "Medium"), fill=FG)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 650), f"Mean R = {RAVG} Ω", font=font(92, "Bold"), fill=ACC)
d.text((m, 820), "Ohm's law", font=font(92, "Bold"), fill=FG)
d.text((m, 940), "VERIFIED", font=font(110, "Bold"), fill=(80, 220, 140))
short.append([(im, 6)])

im, d, m, y = base(SW, SH, "Viva me pucha jaata hai", True)
d.text((m, 600), "Ammeter series me kyu?", font=font(64, "Bold"), fill=ACC)
bullets(d, ["Iska resistance bahut kam hota hai, isliye poora circuit current isme se guzarta hai aur reading sahi aati hai"], m, 760, SW - 2 * m, size=52)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: KVL & KCL", font=font(56, "Medium"), fill=MUT)
short.append([(im, 4)])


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
render(scenes, "Exp01_Ohms_Law_long", LONG)
render(short, "Exp01_Ohms_Law_short", SHORT)
