import os, subprocess, sys
from PIL import Image, ImageDraw
from common import (font, circuit, graph, draw_types, fmt_c, code_pf, CODES, CODE_VAL, ELECTRO, VS, R, C, TAU, T_PTS, VC_CH, VR_CH,
                    I_CH, VC_DIS, V63, V37, TAU_G_CH, TAU_G_DIS, TAU_FIT, Q, E, I0, T5, I_V60)

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "ELECTRONIC COMPONENTS  •  02  •  CAPACITOR: TYPES, CHARGING & DISCHARGING"
STAG = "COMPONENTS • 02"
NAME = "Comp02_Capacitor"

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


ID = lambda v: v
err_g = (TAU_G_CH - TAU) / TAU * 100
v_tau = VS * (1 - 2.718281828459045 ** -1)
pct5 = (1 - 2.718281828459045 ** -5) * 100

# 1 title
im, d, m, y = base(W, H, None)
d.text((m, 240), "Capacitor", font=font(100, "Bold"), fill=FG)
d.text((m, 360), "Types, Charging & Discharging", font=font(70, "Bold"), fill=FG)
d.text((m, 490), "Electronic Components  •  Part 02", font=font(46, "Medium"), fill=ACC)
d.text((m, 575), "Code padho, polarity pehchano, τ = RC naapo", font=font(40, "Medium"), fill=MUT)
draw_types(d, lambda v: int(v * 1.35), 1010, 700)
d.text((m, 960), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: capacitor ke types aur code padhna, aur RC circuit me charging-discharging curve se time constant τ verify karna",
    "Capacitors: ceramic 104, 222;  film 473J, 105K;  electrolytic 470 µF / 25 V",
    "Resistor 100 kΩ, DC supply 10 V, SPDT switch",
    "Digital multimeter (DC V), stopwatch (mobile bhi chalega)",
    "Breadboard, connecting wires"], 24, size=35)

def types_extra(im, d, m, y):
    draw_types(d, lambda v: int(v * 1.05), 1120, 380)

reveal("Theory", [
    "!Capacitor = do plates + beech me dielectric; charge store karta hai:  Q = C × V",
    "Code: 2 digit × 10ⁿ pF →  104 = 10 × 10⁴ pF = 100 nF;  letter J ±5%, K ±10%, M ±20%",
    "!Electrolytic polarised: lamba leg +, stripe wala −;  ulta lagaya to garam / phat sakta hai",
    "Charging: Vc = V(1 − e^(−t/RC));  Discharging: Vc = V·e^(−t/RC)",
    "!τ = R × C: t = τ pe 63.2% charge;  5τ me ~99% (full)",
    "Energy: E = ½ C V²"], 36, extra=types_extra, size=31)

def circ_steps():
    steps = []
    notes = ["Switch 1: 10 V → 100 kΩ → C;  C dheere-dheere charge (current shuru me max 100 µA)",
             "Switch 2: supply hat gayi, C apna charge R ke through ground me nikaalta hai",
             "!Voltmeter C ke across;  electrolytic ka + leg supply ki + side"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Circuit Diagram")
        yy = paste(im, f"{OUT}/circuit_dark.png", 280, 180, 1360)
        bullets(d, notes[:k], m, yy + 6, W - 2 * m, size=32, gap=6)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
circ_steps()

reveal("Procedure", [
    "Part A: har capacitor ka code padho, value pF / nF / µF me likho; electrolytic ka leg aur voltage dekho",
    "!Part B shuru karne se pehle C ko 1 kΩ se short karke poora discharge karo",
    "Switch 1 pe daalo aur saath hi stopwatch start; 20 s ke gap pe Vc note karo (240 s tak)",
    "Vc ~10 V ho jaaye to switch 2 pe, stopwatch reset; phir se har step pe Vc note karo",
    "Dono graph banao; 6.32 V aur 3.68 V wale point se τ padho"], 30, size=34)

im, d, m, y = base(W, H, "Observation Tables (sample readings)")
d.text((m, y - 10), "Part A: codes", font=font(30, "Bold"), fill=BLUE)
rowsA = [[c, t.split()[0], v] for (c, t, _), v in zip(CODES, CODE_VAL)] + [["470µF 25V", "Electrolytic", ELECTRO[0]]]
table(d, m, y + 28, 640, ["Code", "Type", "Value"], rowsA, None, size=27, rowh=60)
XB = m + 700
d.text((XB, y - 10), "Part B: R = 100 kΩ, C = 470 µF, V = 10 V", font=font(30, "Bold"), fill=BLUE)
table(d, XB, y + 28, W - XB - m, ["t (s)", "Vc charge (V)", "I (µA)", "Vc discharge (V)"],
      [[f"{t}", f"{a:.2f}", f"{i:.1f}", f"{b:.2f}"] for t, a, i, b in zip(T_PTS, VC_CH, I_CH, VC_DIS)], None, size=27, rowh=58)
scenes.append([(im, 30)])

im, d, m, y = base(W, H, "Graphs: Charging & Discharging")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

reveal("Calculation & Result", [
    f"τ = R × C = 100 × 10³ × 470 × 10⁻⁶ = {TAU:g} s;   5τ = {T5:g} s ≈ 4 min",
    f"t = τ pe Vc = 10 (1 − e⁻¹) = {v_tau:.2f} V;   graph se τ ≈ {TAU_G_CH:g} s  (error {err_g:.1f}%)",
    f"Discharge: 3.68 V wala point → τ ≈ {TAU_G_DIS:g} s;  ln(Vc) vs t ka slope → τ = {TAU_FIT:g} s",
    f"Shuru ka current I₀ = V/R = 10 / 100 kΩ = {I0 * 1e6:g} µA;  60 s pe sirf {I_CH[I_V60]:g} µA",
    f"Q = C V = {Q * 1e3:g} mC;   E = ½ C V² = {E * 1e3:g} mJ",
    f"!Result: τ (graph) ≈ {TAU_G_CH:g} s, τ (RC) = {TAU:g} s — charging exponential rise, discharging exponential decay verified"], 32, size=32)

reveal("Precautions & Common Mistakes", [
    "!Galti: electrolytic ulta laga diya — leakage, garam, phat sakta hai; stripe (−) ground ki taraf",
    "!Galti: voltage rating dekhi hi nahi — 10 V ke liye 25 V cap theek; 6.3 V wala nahi",
    "!Galti: pehle se charged C se reading shuru — t = 0 pe Vc zero hona chahiye, pehle discharge karo",
    "!Galti: bada C, chota R ho to τ bahut chhota — stopwatch se padh hi nahi paoge; τ ≥ 30 s rakho",
    "Charged bade capacitor ke dono leg haath se mat chhuo; DMM DC V range pe"], 28, size=33)

reveal("Viva Questions", [
    "Q1. Capacitor DC ko block kyun karta hai?  → charge hone ke baad current zero; AC pass karta hai (Xc = 1/2πfC)",
    "Q2. Time constant kya hai?  → τ = RC; itne time me 63.2% charge ya 36.8% tak discharge",
    "Q3. 473J ka matlab?  → 47 × 10³ pF = 47 nF, J = ±5%",
    "Q4. Series me capacitor jodne pe?  → 1/C = 1/C₁ + 1/C₂ (resistor ka ulta)",
    "Q5. Unit?  → Farad;  1 µF = 10⁻⁶ F, 1 nF = 10⁻⁹ F, 1 pF = 10⁻¹² F"], 30, size=31)

im, d, m, y = base(W, H, None)
d.text((m, 330), "Full theory PDF → description link", font=font(72, "Bold"), fill=FG)
d.text((m, 460), "Next: Inductor — types, reactance & L measurement", font=font(50, "Medium"), fill=ACC)
d.text((m, 560), "Components series chal rahi hai — subscribe kar lo", font=font(42, "Medium"), fill=MUT)
scenes.append([(im, 7)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 440), "Capacitor 'full'", font=font(96, "Bold"), fill=FG)
d.text((m, 570), "kab hota hai?", font=font(96, "Bold"), fill=FG)
draw_types(d, lambda v: int(v * 1.4), 60, 940)
d.text((m, 1400), "τ = RC, 60 sec me", font=font(60, "Medium"), fill=ACC)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Formula", True)
d.text((SW // 2, 500), "τ = R × C", font=font(110, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 680), "Vc = V(1 − e^(−t/RC))", font=font(62, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 830), "t = τ  →  63.2%", font=font(72, "Bold"), fill=BLUE, anchor="mm")
d.text((SW // 2, 960), "t = 5τ  →  ~99%", font=font(72, "Bold"), fill=BLUE, anchor="mm")
d.text((SW // 2, 1110), "104 = 100 nF", font=font(56, "Medium"), fill=MUT, anchor="mm")
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Circuit", True)
yy = paste(im, f"{OUT}/circuit_short.png", 30, 420, 1020)
bullets(d, ["!100 kΩ × 470 µF = 47 s", "Switch 1 charge, 2 discharge"], m, yy + 40, SW - 2 * m, size=46)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Readings (charging)", True)
SROWS = [[f"{T_PTS[j]} s", f"{VC_CH[j]:.2f} V", f"{I_CH[j]:.1f} µA"] for j in (0, 1, 3, 5, 8)]
table(d, 60, 380, SW - 120, ["t", "Vc", "I"], SROWS, "Sample readings", size=50, rowh=120)
short.append([(im, 10)])

im, d, m, y = base(SW, SH, "Graphs", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 330, 1040)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 520), "τ = 100 kΩ × 470 µF", font=font(62, "Medium"), fill=FG)
d.text((m, 600), f"= {TAU:g} s", font=font(120, "Bold"), fill=ACC)
d.text((m, 810), "Full charge (5τ)", font=font(64, "Medium"), fill=FG)
d.text((m, 900), f"≈ {T5:g} s", font=font(120, "Bold"), fill=ACC)
d.text((m, 1090), f"graph se τ ≈ {TAU_G_CH:g} s ✓", font=font(70, "Bold"), fill=(80, 220, 140))
short.append([(im, 7)])

im, d, m, y = base(SW, SH, "Viva me pucha jaata hai", True)
d.text((m, 600), "Capacitor DC ko", font=font(70, "Bold"), fill=ACC)
d.text((m, 690), "block kyun karta hai?", font=font(70, "Bold"), fill=ACC)
bullets(d, ["Charge hone ke baad current zero ho jaata hai."], m, 840, SW - 2 * m, size=52)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: Inductor", font=font(52, "Medium"), fill=MUT)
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
