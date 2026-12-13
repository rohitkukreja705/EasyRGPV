import os, subprocess, sys
from PIL import Image, ImageDraw
from common import (font, circuit, graph, draw_parts, LINE, LOAD, ADJ, V_DROP, V_NL, V_FL, LOAD_REG, V8, V20, LINE_REG_MV,
                    R12, R20, TJ20, P_OUT12, P_IN12, EFF12, R1, VREF)

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "ELECTRONIC COMPONENTS  •  10  •  VOLTAGE REGULATORS"
STAG = "COMPONENTS • 10"
NAME = "Comp10_Voltage_Regulators"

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
d.text((m, 230), "Voltage Regulators", font=font(100, "Bold"), fill=FG)
d.text((m, 355), "7805 (fixed 5 V) & LM317 (adjustable)", font=font(60, "Bold"), fill=FG)
d.text((m, 480), "Electronic Components  •  Part 10", font=font(46, "Medium"), fill=ACC)
d.text((m, 565), "12 V do ya 20 V — output 5 V hi kyu rehta hai?", font=font(38, "Medium"), fill=MUT)
draw_parts(d, lambda v: int(v * 0.95), 1530, 700)
d.text((m, 960), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: 7805 ki line & load regulation aur dropout naapna; LM317 se R2 badal kar Vout = 1.25(1 + R2/R1) verify karna",
    "ICs: 7805 aur LM317 (TO-220), heatsink, breadboard",
    "Variable DC supply 0–20 V",
    "Capacitors: 0.33 µF, 0.1 µF (7805);  0.1 µF, 1 µF (LM317)",
    "Resistors: 240 Ω (R1), 2 kΩ pot (R2), loads 220 / 100 / 47 / 22 Ω (2 W)",
    "Digital multimeter (4½ digit) × 2"], 26, size=34)

def parts_extra(im, d, m, y):
    draw_parts(d, lambda v: int(v * 0.9), 1500, 520)

reveal("Theory", [
    "!Linear regulator = andar ek transistor jo extra voltage ko garmi bana kar 'kha' jaata hai",
    "7805: fixed +5 V (4.8–5.2 V), 1 A tak, Vin ≥ ~7 V chahiye (dropout ≈ 2 V)",
    "!Heat: P = (Vin − Vout) × I  →  Vin jitna zyada, IC utna garam",
    "LM317: OUT aur ADJ ke beech hamesha 1.25 V (Vref) rakhta hai",
    "Vout = 1.25 × (1 + R2/R1);  R1 = 240 Ω → 5.2 mA (min load current poora)",
    "Dono me andar short-circuit aur thermal shutdown protection"], 44, extra=parts_extra, size=29)

def circ_steps():
    steps = []
    notes = ["7805: IN pe 0.33 µF, OUT pe 0.1 µF — dono IC ke paas, GND pin common",
             "!LM317: R1 = 240 Ω OUT se ADJ, R2 (2k pot) ADJ se GND — R2 ghumao, Vout badlo",
             "Output pe DMM;  7805 ke liye RL badal kar load test"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Circuit Diagram")
        yy = paste(im, f"{OUT}/circuit_dark.png", 330, 170, 1260)
        bullets(d, notes[:k], m, yy + 4, W - 2 * m, size=31, gap=4)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
circ_steps()

reveal("Procedure", [
    "Part A (line): RL = 47 Ω lagao; Vin 5 V se 20 V tak badhao, har step pe Vout likho",
    "Part B (load): Vin = 12 V fix; RL = khula, 220, 100, 47, 22 Ω — har baar Vout",
    "!Har reading ke baad 7805 ko chhoo kar mat dekho — 20 V pe woh bahut garam hota hai, heatsink lagao",
    "Part C (LM317): Vin = 15 V; R2 = 0, 240, 470, 720, 1k, 1.5k, 2k Ω (DMM se set karke) — Vout naapo",
    "Supply OFF karke hi R / IC badlo"], 32, size=33)

im, d, m, y = base(W, H, "Observation Tables (sample readings)")
d.text((m, y - 10), "Part A: 7805 line (RL 47 Ω)", font=font(28, "Bold"), fill=BLUE)
table(d, m, y + 26, 560, ["Vin (V)", "Vout (V)", "Reg?"],
      [[f"{r['vin']:g}", f"{r['vo']:.3f}", "✓" if r["reg"] == "Haan" else "✗ drop"] for r in LINE], None, size=24, rowh=50)
XB = m + 610
d.text((XB, y - 10), "Part B: 7805 load (Vin 12 V)", font=font(28, "Bold"), fill=BLUE)
table(d, XB, y + 26, 520, ["RL", "IL (mA)", "Vout (V)"],
      [["khula" if r["rl"] is None else f"{r['rl']:g} Ω", f"{r['il'] * 1e3:.0f}", f"{r['vo']:.3f}"] for r in LOAD], None, size=24, rowh=50)
XC = XB + 570
d.text((XC, y - 10), "Part C: LM317 (Vin 15 V)", font=font(28, "Bold"), fill=BLUE)
table(d, XC, y + 26, W - XC - m, ["R2 (Ω)", "Formula", "Vout"],
      [[f"{r['r2']:g}", f"{r['ideal']:.2f}", f"{r['vo']:.2f}"] for r in ADJ], None, size=24, rowh=50)
d.text((m, y + 26 + 50 * 9 + 24), f"7 V se neeche 7805 'dropout' me: Vout = Vin − {V_DROP} V.   LM317 me Iadj (50 µA) × R2 se thoda zyada aata hai", font=font(27, "Bold"), fill=ACC)
scenes.append([(im, 32)])

im, d, m, y = base(W, H, "Graphs: dropout & LM317 line")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

reveal("Calculation & Result", [
    f"Line regulation: Vout(20 V) − Vout(9 V) = {V20:.3f} − {V8:.3f} = {LINE_REG_MV:.0f} mV  (11 V input change pe!)",
    f"Load regulation = ({V_NL:.3f} − {V_FL:.3f}) / {V_FL:.3f} × 100 = {LOAD_REG:.2f} %",
    f"Heat @ 12 V, 107 mA: (12 − 5.02) × 0.107 + 12 × 5 mA = {R12['pd']:.2f} W;  20 V pe {R20['pd']:.2f} W → Tj ≈ {TJ20:.0f} °C bina heatsink!",
    f"Efficiency @ 12 V = {P_OUT12:.3f} W / {P_IN12:.3f} W = {EFF12:.0f} %",
    f"LM317 @ R2 = 720 Ω: 1.25 × (1 + 720/240) = 5.00 V (+ 50 µA × 720 Ω = {ADJ[3]['vo']:.2f} V measured)",
    "!Result: 7805 ne 7–20 V par 5.02 V fix rakha; LM317 ka formula sab readings se match"], 40, size=31)

reveal("Precautions & Common Mistakes", [
    "!Galti: 7805 aur LM317 ke pins same samajhna — 7805: IN-GND-OUT, LM317: ADJ-OUT-IN",
    "!Galti: Vin sirf 5–6 V dena — 7805 ko kam se kam ~7 V chahiye",
    "Galti: bina heatsink 20 V se 5 V banana — 1.7 W, IC thermal shutdown me",
    "Galti: capacitors IC se door ya bilkul nahi — output oscillate kar sakta hai",
    "Galti: LM317 me R1 bahut bada (jaise 10k) — min load current poora nahi, output upar chala jaata hai"], 34, size=30)

reveal("Viva Questions", [
    "Q1. 7805 me '78' aur '05' ka matlab?  → 78 = positive fixed series, 05 = 5 V output",
    "Q2. Dropout voltage kya hai?  → Vin − Vout ka minimum farak (7805 ≈ 2 V)",
    "Q3. LM317 ka formula?  → Vout = 1.25 (1 + R2/R1) + Iadj·R2",
    "Q4. Negative 5 V ke liye?  → 7905 (79xx series) / LM337",
    "Q5. Linear regulator ki kami?  → efficiency kam, extra power heat banta hai (SMPS better)"], 30, size=30)

im, d, m, y = base(W, H, None)
d.text((m, 250), "Full theory PDF → description link", font=font(66, "Bold"), fill=FG)
d.text((m, 370), "Agla video: Sensors", font=font(56, "Bold"), fill=ACC)
d.text((m, 450), "LDR, thermistor, IR, ultrasonic, soil moisture", font=font(40, "Medium"), fill=FG)
d.text((m, 515), "Link screen pe hai →", font=font(40, "Medium"), fill=BLUE)
d.rounded_rectangle([1220, 640, 1820, 1000], 28, outline=MUT, width=3)
d.text((1520, 820), "Subscribe", font=font(64, "Bold"), fill=(255, 80, 80), anchor="mm")
scenes.append([(im, 9)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 440), "12 V do ya 20 V", font=font(100, "Bold"), fill=FG)
d.text((m, 570), "output 5 V hi!", font=font(110, "Bold"), fill=ACC)
draw_parts(d, lambda v: int(v * 1.25), 560, 1060)
d.text((m, 1360), "7805 vs LM317", font=font(60, "Medium"), fill=ACC)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Formula", True)
d.text((SW // 2, 500), "7805: Vout = 5 V", font=font(72, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 640), "Vin ≥ 7 V chahiye", font=font(64, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 820), "LM317:", font=font(64, "Bold"), fill=BLUE, anchor="mm")
d.text((SW // 2, 930), "1.25 × (1 + R2/R1)", font=font(72, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 1100), "Heat = (Vin − Vout) × I", font=font(56, "Medium"), fill=MUT, anchor="mm")
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Circuit", True)
yy = paste(im, f"{OUT}/circuit_short.png", 30, 420, 1020)
bullets(d, ["!LM317: R1 = 240 Ω OUT–ADJ, R2 ADJ–GND", "IN aur OUT pe chhote capacitors zaroori"], m, yy + 40, SW - 2 * m, size=46)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Readings", True)
SROWS = [[f"{r['vin']:g} V", f"{r['vo']:.2f} V"] for r in LINE if r["vin"] in (5.0, 7.0, 12.0, 20.0)]
table(d, 40, 380, SW - 80, ["7805 Vin", "Vout"], SROWS, "Sample readings, RL 47 Ω", size=52, rowh=120)
short.append([(im, 10)])

im, d, m, y = base(SW, SH, "Graphs", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 330, 1040)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 520), "LM317, R2 = 720 Ω", font=font(62, "Medium"), fill=FG)
d.text((m, 600), f"= {ADJ[3]['vo']:.2f} V", font=font(120, "Bold"), fill=ACC)
d.text((m, 810), "7805 @ 20 V input", font=font(62, "Medium"), fill=FG)
d.text((m, 900), f"= {R20['pd']:.1f} W garmi", font=font(110, "Bold"), fill=(255, 107, 107))
d.text((m, 1090), "Heatsink lagao ✓", font=font(70, "Bold"), fill=(80, 220, 140))
short.append([(im, 7)])

im, d, m, y = base(SW, SH, "Viva me pucha jaata hai", True)
d.text((m, 600), "7805 ka", font=font(70, "Bold"), fill=ACC)
d.text((m, 690), "dropout kitna?", font=font(70, "Bold"), fill=ACC)
bullets(d, ["Lagbhag 2 V: Vin kam se kam 7 V ho, tabhi 5 V regulate hoga."], m, 840, SW - 2 * m, size=52)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: Sensors", font=font(52, "Medium"), fill=MUT)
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
