import os, subprocess, sys
from PIL import Image, ImageDraw
from common import (font, circuit, graph, VL, N, K, S_VPH, S_IL, S_IPH, S_RV, S_P, D_VPH, D_IPH, D_IL, D_RI, D_P,
                    S_RV_AVG, D_RI_AVG)

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "RGPV BT-104 LAB  •  EXPERIMENT 9  •  STAR & DELTA CONNECTION"

circuit(f"{OUT}/circuit_dark.png")
circuit(f"{OUT}/circuit_star.png", mode="star")
circuit(f"{OUT}/circuit_delta.png", mode="delta")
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
    d.text((m, 40 if not vertical else 120), TAG if not vertical else "RGPV LAB • EXP 9", font=font(26 if not vertical else 34), fill=MUT)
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



SCOLS_L = ["S.No", "VL (V)", "Vph (V)", "IL = Iph (A)", "VL / Vph", "P = √3·VL·IL (W)"]
SROWS_L = [[str(k + 1), f"{VL[k]}", f"{S_VPH[k]:.1f}", f"{S_IL[k]:.3f}", f"{S_RV[k]:.3f}", f"{S_P[k]:.1f}"] for k in range(N)]
DCOLS_L = ["S.No", "VL = Vph (V)", "Iph (A)", "IL (A)", "IL / Iph", "P = √3·VL·IL (W)"]
DROWS_L = [[str(k + 1), f"{D_VPH[k]:.0f}", f"{D_IPH[k]:.3f}", f"{D_IL[k]:.3f}", f"{D_RI[k]:.3f}", f"{D_P[k]:.1f}"] for k in range(N)]
P_RATIO = round(D_P[K] / S_P[K], 2)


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
d.text((m, 280), "Star & Delta Connection", font=font(100, "Bold"), fill=FG)
d.text((m, 420), "Basic Electrical & Electronics Lab  •  Experiment 9", font=font(46, "Medium"), fill=ACC)
d.text((m, 510), "Line vs phase voltage aur current — √3 kahan aata hai?", font=font(40, "Medium"), fill=MUT)
d.text((m, 900), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: balanced 3-φ load ko star aur delta me jod kar line aur phase ke V, I ka relation verify karna",
    "3-φ supply 400 V, 50 Hz  •  3-φ variac (0–470 V)",
    "3 rheostats (load): 300 Ω, 2 A each  •  TPST switch",
    "Voltmeters 0–500 V (2 nos)  •  ammeters 0–5 A (2 nos, digital)",
    "Connecting wires (thick, 3-φ ke liye rated)"], 22, size=36)

reveal("Theory", [
    "!Line voltage VL: do lines ke beech  •  Phase voltage Vph: ek load element ke across",
    "!Star: VL = √3 × Vph,  IL = Iph",
    "!Delta: VL = Vph,  IL = √3 × Iph",
    "√3 = 1.732 kyunki 3 phases 120° pe hain: do phasors ka difference = √3 guna",
    "Power (balanced, resistive): P = √3 VL IL cos φ = 3 Vph Iph,  cos φ = 1",
    "Ghar ki supply: 400 V line, 400 / √3 ≈ 230 V phase — yahi star hai"], 32, size=35)

def circ_steps():
    steps = []
    notes = ["Star: teeno R ka ek end common point N pe; Vph = R aur N ke beech",
             "Delta: R1 R–Y ke beech, R2 Y–B, R3 B–R; Aph R1 ke series me",
             "!Dono me AL line R me, VL lines R–Y ke beech"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Circuit Diagram")
        yy = paste(im, f"{OUT}/circuit_dark.png", 150, 195, 1620)
        bullets(d, notes[:k], m, yy + 12, W - 2 * m, size=32, gap=8)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
circ_steps()

reveal("Procedure", [
    "Part A (star): teeno rheostats 300 Ω set karo, star me jodo; variac zero pe",
    "Variac se VL = 100, 200, 300, 400 V; har baar VL, Vph, IL note karo",
    "!Supply OFF karke hi star se delta me badlo",
    "Part B (delta): R–Y, Y–B, B–R; Aph ek phase ke series me",
    "!Wahi VL steps; har baar VL, Iph, IL note karo",
    "Ratios VL / Vph (star) aur IL / Iph (delta) nikaalo"], 28, size=35)

im, d, m, y = base(W, H, "Observation Tables (sample readings)")
d.text((m, y - 6), "Part A: STAR", font=font(32, "Bold"), fill=BLUE)
ya = table(d, m, y + 36, W - 2 * m, SCOLS_L, SROWS_L, None, size=29, rowh=54)
d.text((m, ya + 16), "Part B: DELTA", font=font(32, "Bold"), fill=BLUE)
yy = table(d, m, ya + 58, W - 2 * m, DCOLS_L, DROWS_L, None, size=29, rowh=54)
d.text((m, yy + 16), f"Star me VL / Vph ≈ {S_RV_AVG}  •  Delta me IL / Iph ≈ {D_RI_AVG}  •  dono ≈ √3 = 1.732",
       font=font(32, "Bold"), fill=(80, 220, 140))
scenes.append([(im, 28)])

im, d, m, y = base(W, H, "Graphs: Vph vs VL  aur  IL vs Iph")
paste(im, f"{OUT}/graph_dark.png", 120, 215, 1680)
scenes.append([(im, 18)])

reveal("Calculation & Result", [
    f"Star (VL = 400 V): VL / Vph = 400 / {S_VPH[K]:.1f} = {S_RV[K]:.3f} ≈ √3;  IL = Iph = {S_IL[K]:.3f} A",
    f"Delta (VL = 400 V): IL / Iph = {D_IL[K]:.3f} / {D_IPH[K]:.3f} = {D_RI[K]:.3f} ≈ √3;  VL = Vph",
    f"Power star: √3 × 400 × {S_IL[K]:.3f} = {S_P[K]:.1f} W",
    f"Power delta: √3 × 400 × {D_IL[K]:.3f} = {D_P[K]:.1f} W  →  {P_RATIO} guna",
    "!Result: star me VL = √3 Vph, delta me IL = √3 Iph — VERIFIED",
    "!Same supply pe delta, star se 3 guna power leta hai"], 32, size=33)

reveal("Precautions & Common Mistakes", [
    "Variac zero se shuru; connection badalne se pehle supply OFF",
    "Rheostat ka current rating (2 A) check karo; teeno phase barabar (balanced) rakho",
    "!Galti: star me Vph ko do lines ke beech naap lena — wo VL hai, N tak naapo",
    "!Galti: delta me phase ammeter ko line me laga dena — wo IL dikhayega",
    "!Galti: 230 V wale lamps ko delta me 400 V pe chala dena — fuse/lamp udega",
    "Meters ki range 500 V / 5 A, 3-φ pe dhyaan se — line-to-line 400 V hai"], 28, size=33)

reveal("Viva Questions", [
    "Q1. Star me VL aur Vph ka relation?  → VL = √3 Vph, aur VL Vph se 30° aage",
    "Q2. Delta me neutral kyun nahi hota?  → koi common point nahi hai",
    "Q3. Balanced star me neutral current?  → zero (teeno currents ka phasor sum 0)",
    "Q4. Motor star-delta starter kyun?  → star me phase voltage 1/√3, starting current 1/3",
    "Q5. Distribution me star kyun?  → neutral milta hai: 230 V aur 400 V dono"], 30, size=33)

im, d, m, y = base(W, H, None)
d.text((m, 330), "Full theory PDF → description link", font=font(72, "Bold"), fill=FG)
d.text((m, 460), "Next: Exp-10  PN Junction Diode V-I", font=font(52, "Medium"), fill=ACC)
d.text((m, 560), "Roz naye lab practicals — subscribe kar lo", font=font(42, "Medium"), fill=MUT)
scenes.append([(im, 7)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 560), "Same 3 resistor,", font=font(92, "Bold"), fill=FG)
d.text((m, 690), "3 guna power?", font=font(104, "Bold"), fill=ACC)
d.text((m, 830), "Star vs Delta!", font=font(104, "Bold"), fill=ACC)
d.text((m, 1000), "RGPV Exp 9, 60 sec", font=font(56, "Medium"), fill=FG)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Formula", True)
d.text((m, 470), "STAR", font=font(60, "Bold"), fill=MUT)
d.text((SW // 2, 610), "VL = √3 Vph", font=font(80, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 720), "IL = Iph", font=font(80, "Bold"), fill=FG, anchor="mm")
d.text((m, 830), "DELTA", font=font(60, "Bold"), fill=MUT)
d.text((SW // 2, 970), "VL = Vph", font=font(80, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 1080), "IL = √3 Iph", font=font(80, "Bold"), fill=ACC, anchor="mm")
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Circuit", True)
yy = paste(im, f"{OUT}/circuit_star.png", 150, 320, 790)
yy = paste(im, f"{OUT}/circuit_delta.png", 150, yy + 10, 790)
bullets(d, ["!R = 300 Ω har phase, VL = 400 V"], m, yy + 20, SW - 2 * m, size=44)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Readings (VL = 400 V)", True)
ROWS_S = [["Vph", f"{S_VPH[K]:.1f} V", f"{D_VPH[K]:.0f} V"], ["IL", f"{S_IL[K]:.3f} A", f"{D_IL[K]:.3f} A"],
          ["Iph", f"{S_IPH[K]:.3f} A", f"{D_IPH[K]:.3f} A"], ["Power", f"{S_P[K]:.0f} W", f"{D_P[K]:.0f} W"]]
table(d, 20, 460, SW - 40, ["", "Star", "Delta"], ROWS_S, "Sample readings, R = 300 Ω", size=48, rowh=120)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Graph", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 400, 1040)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 540), "Star: VL / Vph", font=font(64, "Medium"), fill=FG)
d.text((m, 630), f"= {S_RV[K]:.3f}", font=font(110, "Bold"), fill=ACC)
d.text((m, 820), "Delta: IL / Iph", font=font(64, "Medium"), fill=FG)
d.text((m, 910), f"= {D_RI[K]:.3f}", font=font(110, "Bold"), fill=ACC)
d.text((m, 1100), "≈ √3 = 1.732", font=font(96, "Bold"), fill=(80, 220, 140))
short.append([(im, 7)])

im, d, m, y = base(SW, SH, "Viva me pucha jaata hai", True)
d.text((m, 600), "Balanced star me", font=font(70, "Bold"), fill=ACC)
d.text((m, 690), "neutral current?", font=font(70, "Bold"), fill=ACC)
bullets(d, ["Zero. Teeno phase currents 120° pe hain, unka phasor sum zero hota hai."], m, 840, SW - 2 * m, size=52)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: PN Junction Diode V-I", font=font(52, "Medium"), fill=MUT)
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
if not os.environ.get("ONLY_SHORT"): render(scenes, "Exp09_Star_Delta_long", LONG)
render(short, "Exp09_Star_Delta_short", SHORT)
