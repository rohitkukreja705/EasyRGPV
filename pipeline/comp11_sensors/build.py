import os, subprocess, sys
from PIL import Image, ImageDraw
from common import (font, circuit, graph, draw_parts, LDR, NTC, SONAR, IR, SOIL, IR_RANGE, ADC_DRY, ADC_WET)

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "ELECTRONIC COMPONENTS  •  11  •  SENSORS"
STAG = "COMPONENTS • 11"
NAME = "Comp11_Sensors"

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
d.text((m, 230), "Sensors", font=font(100, "Bold"), fill=FG)
d.text((m, 355), "LDR, Thermistor, IR, Ultrasonic, Soil", font=font(60, "Bold"), fill=FG)
d.text((m, 480), "Electronic Components  •  Part 11", font=font(46, "Medium"), fill=ACC)
d.text((m, 565), "Arduino sirf voltage padhta hai — roshni aur garmi kaise samjhe?", font=font(38, "Medium"), fill=MUT)
draw_parts(d, lambda v: int(v * 0.95), 1380, 760)
d.text((m, 960), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: 5 common sensors ko Arduino se jod kar unka output naapna aur reading ko lux, °C, cm aur % me badalna",
    "Arduino UNO (5 V, 10-bit ADC: 0–1023), breadboard, USB cable",
    "LDR (GL5528) + 10 kΩ;  NTC thermistor 10 kΩ (B 3950) + 10 kΩ",
    "IR obstacle module (FC-51), ultrasonic HC-SR04, capacitive soil moisture sensor v1.2",
    "Multimeter, thermometer, garam paani, scale (cm), mitti ka gamla"], 24, size=34)

def parts_extra(im, d, m, y):
    draw_parts(d, lambda v: int(v * 0.7), 1500, 560)

reveal("Theory", [
    "!Resistive sensors (LDR, NTC): R badalta hai → 10k ke saath divider → voltage → ADC",
    "LDR: roshni badhi → R kam (10 lux ≈ 15 kΩ, andhera ≈ 1 MΩ)",
    "NTC: temperature badha → R kam;  25 °C pe 10 kΩ, Beta equation se °C",
    "IR module: IR LED + photodiode + comparator → digital OUT (LOW = cheez saamne)",
    "!HC-SR04: 40 kHz ki awaaz bhejo, echo ka time naapo → d = t × 343 m/s ÷ 2",
    "Capacitive soil sensor: geeli mitti → zyada capacitance → output voltage kam"], 46, extra=parts_extra, size=28)

def circ_steps():
    steps = []
    notes = ["LDR aur NTC: 5 V — 10k — (A0 / A1) — sensor — GND",
             "!IR OUT → D2,  HC-SR04 TRIG → D9, ECHO → D10,  soil AOUT → A2",
             "Sab modules ka VCC 5 V aur GND common — GND alag hua to reading galat"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Circuit / Wiring Diagram")
        yy = paste(im, f"{OUT}/circuit_dark.png", 330, 170, 1260)
        bullets(d, notes[:k], m, yy + 4, W - 2 * m, size=31, gap=4)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
circ_steps()

reveal("Procedure", [
    "Har sensor ka analogRead() / digitalRead() Serial Monitor pe print karo",
    "LDR: andhera, dim light, tube light, khidki — har jagah A0 note karo",
    "NTC: thermistor ko thermometer ke saath paani me rakho, 25 → 80 °C tak A1 note karo",
    "IR: white aur black card ko 3, 8, 12, 20 cm pe rakho, D2 dekho;  HC-SR04: scale se 10–200 cm, echo time (pulseIn) note karo",
    "!Soil: pehle hawa (dry) aur paani (wet) me calibrate karo, phir mitti me naapo"], 34, size=31)

im, d, m, y = base(W, H, "Observation Tables (sample readings)")
f2 = lambda t, xx, yy: d.text((xx, yy), t, font=font(26, "Bold"), fill=BLUE)
f2("LDR (A0)", m, y - 14)
table(d, m, y + 20, 560, ["Lux", "R", "A0 (V)", "ADC"],
      [[f"{r['lux']:g}" if r["lux"] else "dark", f"{r['r'] / 1e3:.1f}k" if r["r"] < 1e6 else "1M", f"{r['v']:.2f}", str(r["adc"])] for r in LDR], None, size=22, rowh=44)
X2 = m + 600
f2("NTC (A1)", X2, y - 14)
table(d, X2, y + 20, 560, ["°C", "R", "ADC", "ADC → °C"],
      [[f"{r['t']:g}", f"{r['r'] / 1e3:.2f}k", str(r["adc"]), f"{r['t_back']:.1f}"] for r in NTC], None, size=22, rowh=44)
X3 = X2 + 600
f2("HC-SR04", X3, y - 14)
table(d, X3, y + 20, W - X3 - m, ["Scale (cm)", "Echo (µs)", "d (cm)"],
      [[str(r["d"]), str(r["t"]), f"{r['d_back']:.1f}"] for r in SONAR], None, size=22, rowh=44)
Y2 = y + 20 + 44 * 6 + 40
f2("IR module (D2)", m, Y2)
table(d, m, Y2 + 34, 760, ["Doori (cm)", "White card", "Black card"],
      [[str(r["d"]), r["white"], r["black"]] for r in IR], None, size=22, rowh=44)
f2("Soil moisture (A2)", m + 820, Y2)
table(d, m + 820, Y2 + 34, W - 2 * m - 820, ["Jagah", "ADC", "Moisture %"],
      [[r["name"], str(r["adc"]), f"{r['pct']:.0f}"] for r in SOIL], None, size=22, rowh=40)
scenes.append([(im, 34)])

im, d, m, y = base(W, H, "Graphs: LDR & NTC")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

L10 = [r for r in LDR if r["lux"] == 10][0]; N60 = [r for r in NTC if r["t"] == 60][0]; S50 = [r for r in SONAR if r["d"] == 50][0]
S3 = SOIL[2]
reveal("Calculation & Result", [
    f"LDR @ 10 lux: V = 5 × 15k / (15k + 10k) = {L10['v']:.2f} V → ADC = {L10['v']:.2f}/5 × 1023 = {L10['adc']}",
    f"NTC: ADC {N60['adc']} → V = {N60['adc'] * 5 / 1023:.3f} V → R = 10k × V/(5 − V) = {10 * (N60['adc'] * 5 / 1023) / (5 - N60['adc'] * 5 / 1023):.2f}k → T = {N60['t_back']:.1f} °C",
    f"HC-SR04: echo {S50['t']} µs → d = {S50['t']} × 0.0343 / 2 = {S50['d_back']:.1f} cm  (ya t / 58.3)",
    f"Soil: ({ADC_DRY} − {S3['adc']}) / ({ADC_DRY} − {ADC_WET}) × 100 = {S3['pct']:.0f} %",
    f"IR: white card {IR_RANGE['White']} cm tak, black sirf {IR_RANGE['Black']} cm — kaala rang IR soak karta hai",
    "!Result: har sensor ki reading formula se sahi unit me badli — LDR, NTC ulte (R ghatta), sonar linear"], 40, size=29)

reveal("Precautions & Common Mistakes", [
    "!Galti: LDR / NTC ko seedha A0 pe lagana bina 10k — divider ke bina voltage nahi badlega",
    "!Galti: HC-SR04 ka ECHO (5 V) seedha ESP32 (3.3 V) pin pe — divider (1k / 2k) lagao",
    "Galti: NTC ko linear maan lena — Beta equation ya table use karo",
    "Galti: resistive soil probe ko hamesha ON rakhna — jaldi corrode; capacitive better",
    "Galti: IR module dhoop me test karna — sunlight me bhi IR hota hai, false trigger"], 34, size=30)

reveal("Viva Questions", [
    "Q1. LDR ka resistance roshni me?  → kam hota hai (photoconductivity)",
    "Q2. NTC aur PTC me farak?  → NTC: garam → R kam;  PTC: garam → R zyada",
    "Q3. HC-SR04 distance formula?  → d = (echo time × speed of sound) / 2",
    "Q4. Arduino UNO ADC kitne bit?  → 10-bit, 0–1023 (5 V / 1023 ≈ 4.9 mV per step)",
    "Q5. Capacitive vs resistive soil sensor?  → capacitive me metal mitti ko nahi chhoota, corrode nahi hota"], 30, size=29)

im, d, m, y = base(W, H, None)
d.text((m, 250), "Full theory PDF → description link", font=font(66, "Bold"), fill=FG)
d.text((m, 370), "Agla video: Voltage Divider", font=font(56, "Bold"), fill=ACC)
d.text((m, 450), "Basic Circuits series shuru — har sensor isi pe chalta hai", font=font(40, "Medium"), fill=FG)
d.text((m, 515), "Link screen pe hai →", font=font(40, "Medium"), fill=BLUE)
d.rounded_rectangle([1220, 640, 1820, 1000], 28, outline=MUT, width=3)
d.text((1520, 820), "Subscribe", font=font(64, "Bold"), fill=(255, 80, 80), anchor="mm")
scenes.append([(im, 9)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 440), "5 sensors,", font=font(110, "Bold"), fill=FG)
d.text((m, 570), "1 Arduino", font=font(110, "Bold"), fill=ACC)
draw_parts(d, lambda v: int(v * 1.3), 560, 980)
d.text((m, 1340), "Roshni, garmi, doori, nami", font=font(56, "Medium"), fill=ACC)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Formula", True)
d.text((SW // 2, 480), "V = 5 × R / (R + 10k)", font=font(66, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 620), "ADC = V / 5 × 1023", font=font(64, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 800), "Sonar: d = t / 58.3", font=font(70, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 950), "(t µs me, d cm me)", font=font(50, "Medium"), fill=BLUE, anchor="mm")
d.text((SW // 2, 1100), "IR OUT LOW = cheez saamne", font=font(52, "Medium"), fill=MUT, anchor="mm")
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Wiring", True)
yy = paste(im, f"{OUT}/circuit_short.png", 30, 420, 1020)
bullets(d, ["!LDR, NTC: 10k ke saath divider", "Modules: VCC, GND, signal pin"], m, yy + 40, SW - 2 * m, size=46)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Readings", True)
SROWS = [["LDR 10 lux", f"{L10['adc']}"], ["NTC 60 °C", f"{N60['adc']}"], ["Sonar 50 cm", f"{S50['t']} µs"], ["Soil nam", f"{S3['pct']:.0f} %"]]
table(d, 40, 380, SW - 80, ["Sensor", "Reading"], SROWS, "Sample readings, Arduino UNO", size=50, rowh=120)
short.append([(im, 10)])

im, d, m, y = base(SW, SH, "Graphs", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 330, 1040)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 520), f"Echo {S50['t']} µs", font=font(62, "Medium"), fill=FG)
d.text((m, 600), f"= {S50['d_back']:.0f} cm", font=font(120, "Bold"), fill=ACC)
d.text((m, 810), f"ADC {N60['adc']} (NTC)", font=font(62, "Medium"), fill=FG)
d.text((m, 900), f"= {N60['t_back']:.0f} °C", font=font(120, "Bold"), fill=ACC)
d.text((m, 1090), "Formula se sahi ✓", font=font(70, "Bold"), fill=(80, 220, 140))
short.append([(im, 7)])

im, d, m, y = base(SW, SH, "Viva me pucha jaata hai", True)
d.text((m, 600), "NTC aur PTC", font=font(70, "Bold"), fill=ACC)
d.text((m, 690), "me farak?", font=font(70, "Bold"), fill=ACC)
bullets(d, ["NTC garam hone pe R kam karta hai, PTC ka R badhta hai."], m, 840, SW - 2 * m, size=52)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: Voltage Divider", font=font(52, "Medium"), fill=MUT)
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
