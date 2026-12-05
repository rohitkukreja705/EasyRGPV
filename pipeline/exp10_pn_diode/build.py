import os, subprocess, sys
from PIL import Image, ImageDraw
from common import (font, circuit, graph, VF, IF_M, NF_, VR, IR_M, KN, V_CUTIN, A, B, RD, KS, RSTAT, RREV)

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "RGPV BT-104 LAB  •  EXPERIMENT 10  •  PN JUNCTION DIODE V-I"

circuit(f"{OUT}/circuit_dark.png")
circuit(f"{OUT}/circuit_fwd.png", mode="forward")
circuit(f"{OUT}/circuit_rev.png", mode="reverse")
graph(f"{OUT}/graph_dark.png", dark=True)
graph(f"{OUT}/graph_dark_v.png", dark=True, size=(6.6, 7.4))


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
    d.text((m, 40 if not vertical else 120), TAG if not vertical else "RGPV LAB • EXP 10", font=font(26 if not vertical else 34), fill=MUT)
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



FCOLS = ["VF (V)"] + [f"{v:g}" for v in VF[:7]]
FCOLS2 = ["VF (V)"] + [f"{v:g}" for v in VF[7:]]
FROW = ["IF (mA)"] + [f"{i:.2f}" for i in IF_M[:7]]
FROW2 = ["IF (mA)"] + [f"{i:.2f}" for i in IF_M[7:]]
RCOLS = ["VR (V)"] + [str(v) for v in VR]
RROW = ["IR (µA)"] + [f"{i:.1f}" for i in IR_M]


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
d.text((m, 280), "PN Junction Diode V-I", font=font(100, "Bold"), fill=FG)
d.text((m, 420), "Basic Electrical & Electronics Lab  •  Experiment 10", font=font(46, "Medium"), fill=ACC)
d.text((m, 510), "Forward + reverse characteristics, cut-in voltage, resistance", font=font(40, "Medium"), fill=MUT)
d.text((m, 900), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: PN junction diode ki forward aur reverse V-I characteristics plot karna; cut-in voltage, static aur dynamic resistance nikaalna",
    "Si diode 1N4007  •  resistor 1 kΩ (current limit)",
    "Variable DC supply 0–30 V  •  breadboard / diode trainer kit",
    "Digital multimeters: mA (forward), µA (reverse), voltmeter 0–2 V / 0–30 V",
    "Connecting wires"], 22, size=35)

reveal("Theory", [
    "!P side (anode) + pe, N side (cathode) − pe = forward bias",
    "Depletion layer patli; ~0.6 V (Si) ke baad current tezi se badhta hai",
    "!Diode equation: I = Is (e^(V / nVT) − 1) — exponential curve",
    "Reverse bias: depletion layer chaudi; sirf minority carriers → µA / nA current",
    "!Static R = V / I;  dynamic rd = ΔV / ΔI (curve ka slope)",
    "Ge diode ka cut-in ~0.2–0.3 V, Si ka ~0.6–0.7 V"], 32, size=35)

def circ_steps():
    steps = []
    notes = ["Forward: 1 kΩ + mA meter series me, voltmeter seedha diode ke across",
             "Reverse: diode ulta; µA meter diode ke bilkul series me",
             "!Reverse me voltmeter (µA + diode) ke across — warna voltmeter ka current bhi µA me judega"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Circuit Diagram")
        yy = paste(im, f"{OUT}/circuit_dark.png", 190, 190, 1540)
        bullets(d, notes[:k], m, yy + 10, W - 2 * m, size=32, gap=6)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
circ_steps()

reveal("Procedure", [
    "Forward: supply zero; dheere-dheere badhao taaki VF = 0, 0.1 … 0.5 V aaye",
    "!0.5 V ke baad chhote steps (0.55, 0.6, 0.65 …) — yahin curve mudta hai",
    "Har step pe VF aur IF note karo; IF ~25 mA pe ruk jao",
    "Reverse: diode ulta lagao, µA range; VR = 0, 5, 10 … 30 V",
    "Har step pe VR aur IR note karo",
    "Graph: forward mA me, reverse µA me (alag scale)"], 28, size=35)

im, d, m, y = base(W, H, "Observation Tables (sample readings)")
d.text((m, y - 6), "Forward bias", font=font(32, "Bold"), fill=BLUE)
ya = table(d, m, y + 36, W - 2 * m, FCOLS, [FROW], None, size=30, rowh=58)
y2 = ya + 14
ya = table(d, m, y2, W - 2 * m, FCOLS2, [FROW2], None, size=30, rowh=58)
d.text((m, ya + 22), "Reverse bias", font=font(32, "Bold"), fill=BLUE)
yy = table(d, m, ya + 66, W - 2 * m, RCOLS, [RROW], None, size=30, rowh=58)
cw = (W - 2 * m) / 7
d.rectangle([m + cw * (KN - 6) - 4, y2 - 4, m + cw * (KN - 5) + 4, y2 + 116 + 4], outline=(80, 220, 140), width=5)
d.text((m, yy + 20), "Hara box: 0.6 V pe current ~1 mA — yahin se diode 'ON' hota hai", font=font(32, "Bold"), fill=(80, 220, 140))
d.text((m, yy + 70), "Reverse: 30 V pe bhi sirf 0.3 µA — lagbhag open circuit", font=font(32, "Bold"), fill=(80, 220, 140))
scenes.append([(im, 28)])

im, d, m, y = base(W, H, "Graph: V-I Characteristics")
paste(im, f"{OUT}/graph_dark.png", 120, 215, 1680)
scenes.append([(im, 18)])

reveal("Calculation & Result", [
    f"Cut-in (knee) voltage ≈ {V_CUTIN} V (yahan IF ≈ {IF_M[KN]:.2f} mA)",
    f"Static R at {VF[KS]} V: R = VF / IF = {VF[KS]} / {IF_M[KS]:.2f} mA = {RSTAT} Ω",
    f"Dynamic rd = ΔV / ΔI = ({VF[B]} − {VF[A]}) / ({IF_M[B]:.2f} − {IF_M[A]:.2f}) mA = {RD} Ω",
    f"Reverse R at 30 V = 30 V / {IR_M[-1]:.1f} µA ≈ {RREV:.0f} MΩ",
    "!Result: forward me chhota R (Ω), reverse me MΩ — diode ek one-way valve hai"], 30, size=34)

reveal("Precautions & Common Mistakes", [
    "Series resistor zaroor lagao; forward current rating se upar mat jao",
    "Knee ke paas chhote voltage steps lo, warna curve ka mod miss ho jaayega",
    "!Galti: reverse me voltmeter seedha diode ke across — µA reading galat",
    "!Galti: diode ki polarity ulti (band wala side = cathode)",
    "!Galti: forward aur reverse ko ek hi scale pe plot karna — reverse flat dikhega",
    "Reverse voltage breakdown (1N4007: 1000 V) ke paas bhi nahi jaana"], 28, size=34)

reveal("Viva Questions", [
    "Q1. Cut-in voltage kya hai?  → jis voltage ke baad current tezi se badhe; Si ~0.6 V",
    "Q2. Reverse saturation current kis wajah se?  → minority carriers; temperature se badhta hai",
    "Q3. Depletion layer kya hai?  → junction ke paas immobile ions ka region, carriers nahi",
    "Q4. Static aur dynamic resistance me farak?  → V/I vs ΔV/ΔI (slope)",
    "Q5. Avalanche aur Zener breakdown?  → high reverse V: collision vs strong field (heavy doping)"], 30, size=32)

im, d, m, y = base(W, H, None)
d.text((m, 330), "Full theory PDF → description link", font=font(72, "Bold"), fill=FG)
d.text((m, 460), "Next: Exp-11  Zener Diode & Voltage Regulator", font=font(52, "Medium"), fill=ACC)
d.text((m, 560), "Roz naye lab practicals — subscribe kar lo", font=font(42, "Medium"), fill=MUT)
scenes.append([(im, 7)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 560), "0.4 V pe", font=font(104, "Bold"), fill=FG)
d.text((m, 690), "current ~0,", font=font(104, "Bold"), fill=FG)
d.text((m, 830), "0.74 V pe 25 mA!", font=font(96, "Bold"), fill=ACC)
d.text((m, 1000), "Diode V-I, 60 sec", font=font(56, "Medium"), fill=FG)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Formula", True)
d.text((SW // 2, 540), "I = Is (e^(V/nVT) − 1)", font=font(64, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 700), "Static R = V / I", font=font(72, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 830), "rd = ΔV / ΔI", font=font(72, "Bold"), fill=BLUE, anchor="mm")
d.text((SW // 2, 980), "Si cut-in ≈ 0.6 V", font=font(64, "Medium"), fill=MUT, anchor="mm")
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Circuit", True)
yy = paste(im, f"{OUT}/circuit_fwd.png", 140, 320, 800)
yy = paste(im, f"{OUT}/circuit_rev.png", 140, yy + 10, 800)
bullets(d, ["!Reverse: µA meter diode ke series me"], m, yy + 20, SW - 2 * m, size=44)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Readings (forward)", True)
SROWS = [[f"{VF[k]:g}", f"{IF_M[k]:.2f}"] for k in range(5, NF_)]
table(d, 60, 380, SW - 120, ["VF (V)", "IF (mA)"], SROWS, "Sample readings, 1N4007", size=46, rowh=100)
yk = 380 + 100 * (KN - 5 + 1)
d.rectangle([54, yk, SW - 54, yk + 100], outline=(80, 220, 140), width=6)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Graph", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 400, 1040)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 540), "Cut-in voltage", font=font(64, "Medium"), fill=FG)
d.text((m, 630), f"≈ {V_CUTIN} V", font=font(110, "Bold"), fill=ACC)
d.text((m, 820), "Dynamic rd", font=font(64, "Medium"), fill=FG)
d.text((m, 910), f"≈ {RD} Ω", font=font(110, "Bold"), fill=ACC)
d.text((m, 1100), f"Reverse ≈ {RREV:.0f} MΩ", font=font(86, "Bold"), fill=(80, 220, 140))
short.append([(im, 7)])

im, d, m, y = base(SW, SH, "Viva me pucha jaata hai", True)
d.text((m, 600), "Temperature badhe to", font=font(70, "Bold"), fill=ACC)
d.text((m, 690), "reverse current?", font=font(70, "Bold"), fill=ACC)
bullets(d, ["Badhta hai — har ~10 °C pe lagbhag double, kyunki minority carriers badhte hain."], m, 840, SW - 2 * m, size=52)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: Zener Diode Regulator", font=font(52, "Medium"), fill=MUT)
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
if not os.environ.get("ONLY_SHORT"): render(scenes, "Exp10_PN_Diode_long", LONG)
render(short, "Exp10_PN_Diode_short", SHORT)
