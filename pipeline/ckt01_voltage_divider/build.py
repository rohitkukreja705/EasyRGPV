import os, subprocess, sys
from PIL import Image, ImageDraw
from common import (font, circuit, graph, battery, T1, T2, R1, R2, R1M, R2M, K, KM, V_NL, VL, VBAT, V_BAT_A0, ADC_BAT,
                    P_R1, P_R2, I_NL, RTH, V_10X, DROP_10X, vout)

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "BASIC CIRCUITS  •  01  •  VOLTAGE DIVIDER"
STAG = "BASIC CIRCUITS • 01"
NAME = "Ckt01_Voltage_Divider"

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
d.text((m, 230), "Voltage Divider", font=font(100, "Bold"), fill=FG)
d.text((m, 355), "2 resistor, koi bhi chhota voltage", font=font(60, "Bold"), fill=FG)
d.text((m, 480), "Basic Circuits  •  Part 01", font=font(46, "Medium"), fill=ACC)
d.text((m, 565), f"12 V se {V_NL:.2f} V bana — load lagaya to {T2[4]['vout']:.2f} V kyun?", font=font(38, "Medium"), fill=MUT)
paste(im, f"{OUT}/circuit_short.png", 1000, 600, 860)
d.text((m, 960), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: voltage divider banakar Vout = Vin × R2/(R1 + R2) verify karna, aur load lagane pe Vout kitna girta hai woh naapna",
    "Variable DC supply 0–12 V (RPS), breadboard, connecting wires",
    "R1 = 10 kΩ, R2 = 4.7 kΩ (¼ W, ±5 %);  load RL: 1 MΩ, 100k, 47k, 10k, 4.7k, 1k",
    "Digital multimeter (DMM, 10 MΩ input) — voltmeter aur R naapne ke liye",
    "DC milliammeter (0–2 mA) ya DMM ka mA range"], 24, size=34)

def eq_extra(im, d, m, y):
    d.rounded_rectangle([1150, y + 10, 1850, y + 420], 24, outline=ACC, width=3)
    d.text((1500, y + 80), "I = Vin / (R1 + R2)", font=font(40, "Bold"), fill=FG, anchor="mm")
    d.text((1500, y + 170), "Vout = I × R2", font=font(40, "Bold"), fill=FG, anchor="mm")
    d.text((1500, y + 260), "Vout = Vin × R2", font=font(44, "Bold"), fill=ACC, anchor="mm")
    d.line([(1350, y + 300), (1650, y + 300)], fill=ACC, width=4)
    d.text((1500, y + 340), "R1 + R2", font=font(44, "Bold"), fill=ACC, anchor="mm")

reveal("Theory", [
    "!Series circuit me current same: I = Vin / (R1 + R2)",
    "Har resistor pe voltage uske R ke ratio me divide hota hai (Ohm's law + KVL)",
    f"Ratio R2/(R1 + R2) = 4.7/14.7 = {K:.3f} — Vin chahe jitna ho, Vout uska {K * 100:.0f} %",
    "!Load RL lagaya → R2 aur RL parallel → neeche ka R kam → Vout girta hai (loading effect)",
    f"Vout node ka Thevenin R = R1 ∥ R2 = {RTH / 1e3:.2f} kΩ — load isse bahut bada hona chahiye"], 46, extra=eq_extra, size=30)

def circ_steps():
    steps = []
    notes = ["Supply (+) → mA meter → R1 → Vout node → R2 → supply (−)",
             "!Voltmeter Vout node aur GND ke beech (R2 ke parallel)",
             "Switch S se load RL R2 ke parallel judta hai — pehle S open rakho"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Circuit Diagram")
        yy = paste(im, f"{OUT}/circuit_dark.png", 380, 165, 1160)
        bullets(d, notes[:k], m, yy + 4, W - 2 * m, size=31, gap=4)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
circ_steps()

reveal("Procedure", [
    f"Pehle DMM se R1 aur R2 naapo (sample: {R1M / 1e3:.2f} kΩ, {R2M / 1e3:.2f} kΩ) — colour code se thoda alag hoga",
    "Circuit banao, supply knob zero pe rakh ke ON karo, S open",
    "Vin ko 2, 4, 6, 8, 10, 12 V pe set karo; har baar I aur Vout note karo",
    "!Vin = 12 V fix karke S close karo, RL badal badal ke (1 MΩ → 1 kΩ) Vout note karo",
    "Vout / Vin ratio nikalo aur theory se compare karo"], 32, size=32)

im, d, m, y = base(W, H, "Observation Tables (sample readings)")
d.text((m, y - 14), "Table 1: bina load (S open)", font=font(28, "Bold"), fill=BLUE)
table(d, m, y + 26, 860, ["Vin (V)", "I (mA)", "Vout (V)", "Theory", "Vout/Vin"],
      [[f"{r['vin']}", f"{r['i']:.3f}", f"{r['vout']:.2f}", f"{r['vth']:.2f}", f"{r['ratio']:.3f}"] for r in T1], None, size=26, rowh=58)
X2 = m + 920
d.text((X2, y - 14), f"Table 2: Vin = {VL:g} V, load RL", font=font(28, "Bold"), fill=BLUE)
table(d, X2, y + 26, W - X2 - m, ["RL", "Theory (V)", "Reading (V)", "Drop %"],
      [[r["name"], f"{r['vout']:.2f}", f"{r['vmeas']:.2f}", f"{r['drop']:.1f}"] for r in T2], None, size=26, rowh=58)
d.text((W // 2, 990), f"Readings measured R ({R1M / 1e3:.2f}k, {R2M / 1e3:.2f}k) se — isliye theory se ~0.4 % upar", font=font(28, "Medium"), fill=MUT, anchor="mm")
scenes.append([(im, 30)])

im, d, m, y = base(W, H, "Graphs: Vout vs Vin  &  Vout vs Load")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

T10 = [r for r in T2 if r["rl"] == 10e3][0]
reveal("Calculation & Result", [
    f"Theory: Vout = 12 × 4.7 / (10 + 4.7) = {V_NL:.3f} V;  reading {T1[-1]['vout']:.3f} V → error {T1[-1]['err']:.2f} %",
    f"Current: I = 12 V / 14.7 kΩ = {I_NL * 1e3:.3f} mA  (P in R1 = {P_R1 * 1e3:.1f} mW — ¼ W kaafi)",
    f"RL = 10k: R2 ∥ RL = 4.7×10/14.7 = {R2 * 10e3 / (R2 + 10e3) / 1e3:.3f} kΩ → Vout = {T10['vout']:.2f} V  ({T10['drop']:.0f} % gira!)",
    f"Shortcut: drop = Rth/(Rth + RL), Rth = {RTH / 1e3:.2f}k;  RL = 47k (10 × R2) pe sirf {DROP_10X:.1f} %",
    f"Use: 12.6 V battery → {V_BAT_A0:.2f} V → Arduino ADC {ADC_BAT} (5 V se neeche, safe)",
    f"!Result: Vout/Vin = {T1[-1]['ratio']:.3f} constant ≈ theory {K:.3f}; load ≤ R2 pe divider fail"], 42, size=29)

reveal("Precautions & Common Mistakes", [
    "!Galti: divider se motor / LED / relay chalana — load current aate hi voltage gir jaata hai; regulator (7805) lagao",
    "!Galti: R1 aur R2 ulta lagana — formula me R2 woh hai jiske across Vout naap rahe ho",
    "Galti: bahut chhote R (100 Ω) lena — current aur heat badhte hain; bahut bade (MΩ) — meter hi load ban jaata hai",
    "Voltmeter parallel, ammeter series; supply zero se badhao",
    "Colour code pe bharosa mat karo — DMM se R naap ke theory nikalo"], 34, size=30)

reveal("Viva Questions", [
    "Q1. Voltage divider ka formula?  → Vout = Vin × R2 / (R1 + R2)",
    "Q2. Divider kis law pe based hai?  → Ohm's law + KVL (series me current same)",
    "Q3. Loading effect kya hai?  → load R2 ke parallel aake Vout ghata deta hai",
    "Q4. Load kitna bada ho?  → RL ≥ 10 × R2 (better 100 ×) taaki drop kam ho",
    "Q5. Divider ko power supply kyun nahi maante?  → output load ke saath badalta hai, regulation nahi hai"], 30, size=29)

im, d, m, y = base(W, H, None)
d.text((m, 250), "Full theory PDF → description link", font=font(66, "Bold"), fill=FG)
d.text((m, 370), "Agla video: RC Low-pass / High-pass Filter", font=font(56, "Bold"), fill=ACC)
d.text((m, 450), "Divider me ek R ki jagah capacitor — frequency se Vout badlega", font=font(40, "Medium"), fill=FG)
d.text((m, 515), "Link screen pe hai →", font=font(40, "Medium"), fill=BLUE)
d.rounded_rectangle([1220, 640, 1820, 1000], 28, outline=MUT, width=3)
d.text((1520, 820), "Subscribe", font=font(64, "Bold"), fill=(255, 80, 80), anchor="mm")
scenes.append([(im, 9)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 440), "12 V →", font=font(120, "Bold"), fill=FG)
d.text((m, 580), f"{V_NL:.2f} V", font=font(120, "Bold"), fill=ACC)
d.text((m, 740), "sirf 2 resistor se", font=font(64, "Medium"), fill=FG)
paste(im, f"{OUT}/circuit_short.png", 30, 900, 1020)
d.text((m, 1540), "Par load lagao to…?", font=font(60, "Bold"), fill=(255, 107, 107))
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Formula", True)
d.text((SW // 2, 520), "Vout = Vin × R2", font=font(80, "Bold"), fill=FG, anchor="mm")
d.line([(300, 590), (780, 590)], fill=FG, width=5)
d.text((SW // 2, 650), "R1 + R2", font=font(80, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 830), "= 12 × 4.7 / 14.7", font=font(64, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 950), f"= {V_NL:.2f} V", font=font(90, "Bold"), fill=ACC, anchor="mm")
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Circuit", True)
yy = paste(im, f"{OUT}/circuit_short.png", 30, 420, 1020)
bullets(d, ["!R1 upar, R2 neeche, Vout beech me", "Voltmeter R2 ke parallel"], m, yy + 40, SW - 2 * m, size=46)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Readings (Vin 12 V)", True)
SROWS = [[r["name"], f"{r['vout']:.2f} V"] for r in T2 if r["rl"] in (None, 100e3, 10e3, 1e3)]
table(d, 40, 380, SW - 80, ["Load RL", "Vout"], SROWS, "Sample readings (theory values)", size=54, rowh=130)
short.append([(im, 10)])

im, d, m, y = base(SW, SH, "Graphs", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 330, 1040)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 520), "10k load lagaya:", font=font(62, "Medium"), fill=FG)
d.text((m, 600), f"{V_NL:.2f} → {T10['vout']:.2f} V", font=font(110, "Bold"), fill=ACC)
d.text((m, 800), f"{T10['drop']:.0f} % gira!", font=font(90, "Bold"), fill=(255, 107, 107))
d.text((m, 980), "Rule: RL ≥ 10 × R2", font=font(70, "Bold"), fill=(80, 220, 140))
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Viva me pucha jaata hai", True)
d.text((m, 600), "Divider se motor", font=font(70, "Bold"), fill=ACC)
d.text((m, 690), "kyun nahi chalate?", font=font(70, "Bold"), fill=ACC)
bullets(d, ["Load current aate hi Vout gir jaata hai — regulator chahiye."], m, 840, SW - 2 * m, size=52)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: RC Filter", font=font(52, "Medium"), fill=MUT)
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
