import os, subprocess, sys
from PIL import Image, ImageDraw
from common import (font, circuit, graph, draw_body, decode, fmt_r, short_name, CODE, SAMPLES, NOM, MEAS, ERR, IPW, R_NOM, R_ACT,
                    V_PTS, I_MA, P_VI, P_FORM, R_CALC, V_QW, P12, P_SAFE, CHOSEN, GOLD_EX)

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "ELECTRONIC COMPONENTS  •  01  •  RESISTOR COLOUR CODE & POWER RATING"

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
    d.text((m, 40 if not vertical else 120), TAG if not vertical else "COMPONENTS • 01", font=font(26 if not vertical else 34), fill=MUT)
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

def bands_strip(d, x, y, bands, h=34, bw=26):
    """small coloured swatches for a band list"""
    for k, b in enumerate(bands):
        d.rounded_rectangle([x + k * (bw + 6), y - h // 2, x + k * (bw + 6) + bw, y + h // 2], 5, fill=CODE[b][3], outline=(60, 70, 90), width=2)

i47 = 3                                    # 4.7 kΩ sample used in the worked example
r47, t47 = NOM[i47]
lo47, hi47 = r47 * (1 - t47 / 100), r47 * (1 + t47 / 100)
gold_r, gold_t = decode(GOLD_EX)

# 1 title
im, d, m, y = base(W, H, None)
d.text((m, 250), "Resistor Colour Code", font=font(92, "Bold"), fill=FG)
d.text((m, 360), "& Power Rating", font=font(92, "Bold"), fill=FG)
d.text((m, 500), "Electronic Components  •  Part 01", font=font(46, "Medium"), fill=ACC)
d.text((m, 585), "Bands padho, multimeter se check karo, sahi watt chuno", font=font(40, "Medium"), fill=MUT)
draw_body(d, lambda v: v, 1180, 1660, 800, 150, SAMPLES[IPW], 8, lead=FG)
d.text((m, 960), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: colour code se resistor ki value aur tolerance padhna, multimeter se verify karna, aur power rating ka matlab samajhna",
    "Carbon film resistors: 220 Ω, 470 Ω, 1 kΩ, 4.7 kΩ, 10 kΩ (4-band) + 1.2 kΩ (5-band, 1%)",
    "Digital multimeter (Ω range, DC V, DC mA)",
    "Variable DC supply 0–12 V, 470 Ω ½ W resistor (power test)",
    "Breadboard, connecting wires"], 24, size=35)

reveal("Theory", [
    "!Colour code: Black 0, Brown 1, Red 2, Orange 3, Yellow 4, Green 5, Blue 6, Violet 7, Grey 8, White 9",
    "4-band: 2 digits + multiplier + tolerance;  5-band: 3 digits + multiplier + tolerance",
    "Tolerance: Gold ±5%, Silver ±10%, Brown ±1%, Red ±2%  •  Gold multiplier ×0.1, Silver ×0.01",
    "!Power: P = V × I = I²R = V²/R — ye heat banti hai",
    "Power rating (⅛, ¼, ½, 1, 2 W) = kitni heat body safely nikaal sakti hai — size se pehchano",
    "!Safe design: rating ≥ 2 × actual dissipation"], 34, size=34)

def circ_steps():
    steps = []
    notes = ["A: tolerance band (gold) right side rakho, left se padho → 4 7 ×10 = 470 Ω",
             "B: supply → mA meter (series) → 470 Ω;  voltmeter resistor ke across (parallel)",
             "!Resistance hamesha power OFF aur circuit se bahar naapo"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Circuit Diagram")
        yy = paste(im, f"{OUT}/circuit_dark.png", 280, 180, 1360)
        bullets(d, notes[:k], m, yy + 6, W - 2 * m, size=32, gap=6)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
circ_steps()

reveal("Procedure", [
    "Part A: resistor ko aise pakdo ki gold/silver band right me ho; bands left se padho",
    "Nominal value aur tolerance likho, allowed range nikaalo (R ± tol%)",
    "!DMM ko Ω range pe, resistor akela (board se bahar), ungliyaan probe tips se door — reading note karo",
    "Part B: circuit jodo, supply 2 V se 12 V tak 2-2 V badhao, har step pe V aur I note karo",
    "P = V × I nikaalo; ¼ W aur ½ W limit se compare karo"], 30, size=34)

im, d, m, y = base(W, H, "Observation Tables (sample readings)")
d.text((m, y - 10), "Part A: colour code vs multimeter", font=font(30, "Bold"), fill=BLUE)
TW = W - 2 * m
rows = [["", fmt_r(r), f"±{t:g}%", fmt_r(mv), f"{e:+.2f}%"] for b, (r, t), mv, e in zip(SAMPLES, NOM, MEAS, ERR)]
ty = y + 28
yy = table(d, m, ty, TW, ["Bands", "Nominal", "Tolerance", "Measured", "% error"], rows, None, size=27, rowh=50)
cw = TW / 5
for k, b in enumerate(SAMPLES):
    n = len(b); bands_strip(d, int(m + cw / 2 - n * 32 / 2), int(ty + 50 * (k + 1) + 25), b, h=30, bw=26)
y2 = yy + 22
d.text((m, y2), f"Part B: {fmt_r(R_NOM)} resistor, power test", font=font(30, "Bold"), fill=BLUE)
table(d, m, y2 + 38, TW, ["V (V)", "I (mA)", "P = V×I (mW)", "V²/R (mW)"],
      [[f"{v:g}", f"{i:.2f}", f"{p:.1f}", f"{q:.1f}"] for v, i, p, q in zip(V_PTS, I_MA, P_VI, P_FORM)], None, size=27, rowh=46)
scenes.append([(im, 30)])

im, d, m, y = base(W, H, "Graphs: % Error & Power")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

reveal("Calculation & Result", [
    f"Yellow-Violet-Red-Gold = 47 × 100 = {fmt_r(r47)} ±{t47:g}%  → range {lo47:.0f} – {hi47:.0f} Ω",
    f"% error = ({MEAS[i47]:g} − {r47:g}) / {r47:g} × 100 = {ERR[i47]:+.2f}%  → tolerance ke andar ✓",
    f"Part B: R = V / I = 12 / {I_MA[-1]} mA = {12 / (I_MA[-1] * 1e-3):.1f} Ω  → 470 Ω ±5% ke andar ✓",
    f"12 V pe P = 12 × {I_MA[-1]} mA = {P12:g} mW  > 250 mW → ¼ W overload",
    f"¼ W limit: V = √(P × R) = √(0.25 × {R_NOM:g}) = {V_QW:g} V",
    f"!Result: sab resistors tolerance me; 12 V pe 2 × {P12:.0f} = {P_SAFE:.0f} mW → {CHOSEN / 1000:g} W chuno (½ W sirf minimum)"], 32, size=32)

reveal("Precautions & Common Mistakes", [
    "!Galti: ulta padh liya — Yellow-Violet-Red-Gold ko ulta padho to bakwas value; gold hamesha right",
    "!Galti: circuit me laga resistor ya power ON me Ω naapna — parallel path se galat reading / meter kharab",
    "!Galti: dono probe tips ungliyon se pakadna — 10 kΩ+ pe body resistance parallel aa jaata hai",
    "!Galti: sirf value dekhi, watt nahi — ¼ W ko 0.3 W diya to garam hoke value badal jaati hai / jal sakta hai",
    "DMM ka range value se thoda upar rakho; probes ko pehle short karke zero check karo"], 28, size=33)

reveal("Viva Questions", [
    f"Q1. Gold 3rd band (multiplier) me ho to?  → ×0.1;  Green-Blue-Gold-Gold = {fmt_r(gold_r)} ±{gold_t:g}%",
    "Q2. 5-band resistor kab?  → precision (1%, 2%) — 3 significant digits",
    "Q3. Power rating kis cheez pe depend?  → body size/material — badi body zyada heat nikaalti hai",
    "Q4. Resistor ki value temperature se badalti hai?  → haan, temperature coefficient (ppm/°C)",
    "Q5. E12 series kya hai?  → standard values 10, 12, 15, 18, 22, 27, 33, 39, 47, 56, 68, 82"], 30, size=31)

im, d, m, y = base(W, H, None)
d.text((m, 330), "Full theory PDF → description link", font=font(72, "Bold"), fill=FG)
d.text((m, 460), "Next: Capacitor — types, charging & discharging", font=font(52, "Medium"), fill=ACC)
d.text((m, 560), "Components series shuru — subscribe kar lo", font=font(42, "Medium"), fill=MUT)
scenes.append([(im, 7)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 470), "Is resistor ki", font=font(96, "Bold"), fill=FG)
d.text((m, 600), "value kya hai?", font=font(96, "Bold"), fill=FG)
draw_body(d, lambda v: v, 230, 850, 900, 190, SAMPLES[IPW], 10, lead=FG)
d.text((m, 1100), "Colour code, 60 sec me", font=font(60, "Medium"), fill=ACC)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Formula", True)
d.text((SW // 2, 520), "digit digit × multiplier", font=font(66, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 640), "± tolerance", font=font(66, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 820), "P = V² / R", font=font(84, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 960), "Rating ≥ 2 × P", font=font(72, "Bold"), fill=BLUE, anchor="mm")
d.text((SW // 2, 1100), "Gold ±5%  •  Silver ±10%", font=font(56, "Medium"), fill=MUT, anchor="mm")
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Circuit", True)
yy = paste(im, f"{OUT}/circuit_short.png", 30, 420, 1020)
bullets(d, ["!Gold band right, left se padho", "mA series me, V parallel me"], m, yy + 40, SW - 2 * m, size=46)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Readings (470 Ω)", True)
SROWS = [[f"{V_PTS[j]:g} V", f"{I_MA[j]:.2f} mA", f"{P_VI[j]:.0f} mW"] for j in (1, 3, 4, 5)]
table(d, 60, 380, SW - 120, ["V", "I", "P = V×I"], SROWS, "Sample readings", size=50, rowh=120)
short.append([(im, 10)])

im, d, m, y = base(SW, SH, "Graphs", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 330, 1040)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 520), "Yellow-Violet-Brown-Gold", font=font(58, "Medium"), fill=FG)
d.text((m, 600), f"= {fmt_r(R_NOM)} ±5%", font=font(110, "Bold"), fill=ACC)
d.text((m, 800), "12 V pe power", font=font(64, "Medium"), fill=FG)
d.text((m, 890), f"{P12:.0f} mW", font=font(110, "Bold"), fill=ACC)
d.text((m, 1070), f"¼ W ✗   {CHOSEN / 1000:g} W ✓", font=font(80, "Bold"), fill=(80, 220, 140))
short.append([(im, 7)])

im, d, m, y = base(SW, SH, "Viva me pucha jaata hai", True)
d.text((m, 600), "3rd band GOLD", font=font(70, "Bold"), fill=ACC)
d.text((m, 690), "ho to?", font=font(70, "Bold"), fill=ACC)
bullets(d, [f"Multiplier ×0.1 — Green-Blue-Gold-Gold = {fmt_r(gold_r)}."], m, 840, SW - 2 * m, size=52)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: Capacitor", font=font(52, "Medium"), fill=MUT)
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
if not os.environ.get("ONLY_SHORT"): render(scenes, "Comp01_Resistor_long", LONG)
if not os.environ.get("ONLY_LONG"): render(short, "Comp01_Resistor_short", SHORT)
