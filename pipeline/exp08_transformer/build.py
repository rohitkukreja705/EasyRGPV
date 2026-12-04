import os, subprocess, sys
from PIL import Image, ImageDraw
from common import (font, circuit, graph, V1A, V2A_M, KA_M, K_AVG, I2S, V1_M, I1_M, W1_M, V2_M, I2_M, W2_M, ETA_M, LOSS_M, N, KMAX, KFL,
                    F_W1, F_W2, F_ETA, F_LOSS, F_PCU, ETA_MAX_T, P2_MAXETA, I2_MAXETA, REG, PI, PCU_FL)

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "RGPV BT-104 LAB  •  EXPERIMENT 8  •  SINGLE-PHASE TRANSFORMER"

circuit(f"{OUT}/circuit_dark.png")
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
    d.text((m, 40 if not vertical else 120), TAG if not vertical else "RGPV LAB • EXP 8", font=font(26 if not vertical else 34), fill=MUT)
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



COLS = ["S.No", "V1 (V)", "I1 (A)", "W1 (W)", "V2 (V)", "I2 (A)", "W2 (W)", "W1−W2 (W)", "η (%)"]
ROWS = [[str(k + 1), f"{V1_M[k]:.0f}", f"{I1_M[k]:.2f}", f"{W1_M[k]:.1f}", f"{V2_M[k]:.1f}", f"{I2_M[k]:.2f}", f"{W2_M[k]:.1f}",
         f"{LOSS_M[k]:.1f}", f"{ETA_M[k]:.2f}" if k else "0 (no load)"] for k in range(N)]
ACOLS = ["V1 (V)"] + [str(v) for v in V1A]
AROWS = [["V2 (V)"] + [f"{v:.1f}" for v in V2A_M], ["K = V2/V1"] + [f"{k:.3f}" for k in KA_M]]
SCOLS = ["I2 (A)", "W1 (W)", "W2 (W)", "η (%)"]
SROWS = [[f"{I2_M[k]:.2f}", f"{W1_M[k]:.1f}", f"{W2_M[k]:.1f}", f"{ETA_M[k]:.2f}"] for k in range(1, N)]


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
d.text((m, 280), "Single-Phase Transformer", font=font(100, "Bold"), fill=FG)
d.text((m, 420), "Basic Electrical & Electronics Lab  •  Experiment 8", font=font(46, "Medium"), fill=ACC)
d.text((m, 510), "Turns ratio + efficiency (direct load test)", font=font(40, "Medium"), fill=MUT)
d.text((m, 900), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: (A) turns ratio K nikaalna  (B) direct loading se efficiency η nikaalna",
    "1-φ transformer 1 kVA, 230 / 115 V, 50 Hz",
    "1-φ variac (0–270 V)  •  lamp load bank (resistive, ~1 kW)",
    "MI ammeters: 0–5 A (primary), 0–10 A (secondary)",
    "MI voltmeters: 0–300 V, 0–150 V  •  wattmeters (UPF): W1 input, W2 output"], 22, size=36)

reveal("Theory", [
    "!Turns ratio: K = N2 / N1 = V2 / V1 ≈ I1 / I2",
    "Yahan 230 / 115 V → K = 0.5 (step-down), N1 : N2 = 2 : 1",
    "!Efficiency: η = output / input × 100 = W2 / W1 × 100",
    "Input = output + iron loss Pi + copper loss Pcu",
    "Pi (core loss) har load pe lagbhag constant; Pcu = I² R, load ke saath badhta hai",
    "!η maximum jab Pcu ≈ Pi  (yahan ~75 % load pe)"], 30, size=36)

def circ(im, d, m, y): paste(im, f"{OUT}/circuit_dark.png", 990, 260, 900)
reveal("Circuit Diagram", [
    "Primary: variac → W1 → A1, V1 across primary",
    "Secondary: A2 → W2 → lamp load, V2 across secondary",
    "!Wattmeter: current coil series, pressure coil across",
    "Part A ke liye secondary open (load switch OFF)",
    "!HV side 230 V, LV side 115 V — meter range side ke hisaab se"], 22, extra=circ, size=35)

reveal("Procedure", [
    "Part A: load OFF; variac se V1 = 50, 100, 150, 200, 230 V; har baar V2 note karo",
    "Part B: V1 = 230 V rakho; no-load pe W1 note karo (= iron loss)",
    "!Lamps ek-ek karke ON karo; har step pe V1, I1, W1, V2, I2, W2 likho",
    "!Rated current (8.7 A) se zyada load mat do",
    "η = W2 / W1 × 100 nikaalo, η vs output graph banao"], 26, size=36)

im, d, m, y = base(W, H, "Observation Tables (sample readings)")
d.text((m, y - 4), "Part A: turns ratio (secondary open)", font=font(32, "Bold"), fill=BLUE)
ya = table(d, m, y + 40, W - 2 * m, ACOLS, AROWS, None, size=28, rowh=54)
d.text((m, ya + 18), "Part B: direct load test (V1 = 230 V, lamp load)", font=font(32, "Bold"), fill=BLUE)
ty = ya + 60; rh = 54
yy = table(d, m, ty, W - 2 * m, COLS, ROWS, None, size=27, rowh=rh)
yk = ty + rh * (KMAX + 1)
d.rectangle([m - 6, yk, W - m + 6, yk + rh], outline=(80, 220, 140), width=5)
d.text((m, yy + 14), f"K ≈ {K_AVG}  •  Hara box: I2 = 6 A pe η sabse zyada, {ETA_M[KMAX]:.2f} %", font=font(32, "Bold"), fill=(80, 220, 140))
scenes.append([(im, 28)])

im, d, m, y = base(W, H, "Graphs: V2 vs V1  aur  η vs output")
paste(im, f"{OUT}/graph_dark.png", 120, 215, 1680)
scenes.append([(im, 18)])

reveal("Calculation & Result", [
    f"Turns ratio: K = V2 / V1 = {V2A_M[-1]:.1f} / 230 = {KA_M[-1]:.3f} (average {K_AVG}) → N1 : N2 = 2 : 1",
    f"Full load: η = W2 / W1 = {F_W2:.1f} / {F_W1:.1f} × 100 = {F_ETA:.2f} %",
    f"Total loss = W1 − W2 = {F_LOSS:.1f} W;  iron loss = no-load W1 = {W1_M[0]:.1f} W",
    f"Copper loss = {F_LOSS:.1f} − {W1_M[0]:.1f} = {F_PCU:.1f} W  (rated ≈ {PCU_FL:.0f} W)",
    f"Max η = {ETA_M[KMAX]:.2f} % at I2 = 6 A (theory peak ~{I2_MAXETA:.1f} A, ~{ETA_MAX_T:.2f} %)",
    "!Result: K = 0.5 aur η ≈ 92 % — transformer VERIFIED"], 32, size=33)

reveal("Precautions & Common Mistakes", [
    "Variac zero se shuru karo; HV aur LV side pehchaan ke connect karo",
    "Load rated current (8.7 A) se upar mat le jao",
    "!Galti: K = N1/N2 ko V2/V1 ke saath mix karna — ek convention pakdo",
    "!Galti: wattmeter ka current coil load ke parallel laga dena",
    "!Galti: no-load W1 ko 'zero' samajhna — wo iron loss hai",
    "Readings jaldi lo, lamps garam hone par current thoda badalta hai"], 28, size=34)

reveal("Viva Questions", [
    "Q1. Transformer kis principle pe kaam karta hai?  → mutual induction (Faraday's law)",
    "Q2. DC supply pe transformer kyun nahi chalta?  → flux change nahi, emf nahi; winding jal sakti hai",
    "Q3. Iron loss constant kyun?  → V aur f fixed, to flux fixed",
    "Q4. Max efficiency ki condition?  → copper loss = iron loss",
    "Q5. Rating kVA me kyun?  → losses V aur I pe depend, load ke pf pe nahi"], 30, size=34)

im, d, m, y = base(W, H, None)
d.text((m, 330), "Full theory PDF → description link", font=font(72, "Bold"), fill=FG)
d.text((m, 460), "Next: Exp-9  Star & Delta Connection", font=font(52, "Medium"), fill=ACC)
d.text((m, 560), "Roz naye lab practicals — subscribe kar lo", font=font(42, "Medium"), fill=MUT)
scenes.append([(im, 7)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 560), "Transformer", font=font(104, "Bold"), fill=FG)
d.text((m, 700), "100 % efficient?", font=font(104, "Bold"), fill=ACC)
d.text((m, 840), "Naap ke dekho!", font=font(104, "Bold"), fill=ACC)
d.text((m, 1010), "1-φ Transformer, 60 sec", font=font(56, "Medium"), fill=FG)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Formula", True)
d.text((SW // 2, 520), "K = N2/N1 = V2/V1", font=font(72, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 680), "η = W2 / W1 × 100", font=font(70, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 800), "W1 = W2 + Pi + Pcu", font=font(70, "Bold"), fill=BLUE, anchor="mm")
d.text((SW // 2, 930), "ηmax: Pcu ≈ Pi", font=font(60, "Medium"), fill=MUT, anchor="mm")
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Circuit", True)
yy = paste(im, f"{OUT}/circuit_dark.png", 20, 420, 1040)
bullets(d, ["1 kVA, 230 / 115 V", "!W1 input pe, W2 output pe", "Lamp load ek-ek karke ON"], m, yy + 70, SW - 2 * m, size=50)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Readings", True)
ty = 400; rh = 100
table(d, 20, ty, SW - 40, SCOLS, SROWS, "V1 = 230 V,  η = W2/W1", size=38, rowh=rh)
yk = ty + rh * KMAX
d.rectangle([14, yk, SW - 14, yk + rh], outline=(80, 220, 140), width=6)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Graph", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 400, 1040)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 560), "Full load pe:", font=font(64, "Medium"), fill=FG)
d.text((m, 680), f"η = {F_ETA:.2f} %", font=font(110, "Bold"), fill=ACC)
d.text((m, 830), f"Losses = {F_LOSS:.1f} W", font=font(80, "Bold"), fill=BLUE)
d.text((m, 1000), f"K = {K_AVG}", font=font(110, "Bold"), fill=(80, 220, 140))
short.append([(im, 7)])

im, d, m, y = base(SW, SH, "Viva me pucha jaata hai", True)
d.text((m, 600), "Max efficiency", font=font(70, "Bold"), fill=ACC)
d.text((m, 690), "kab hoti hai?", font=font(70, "Bold"), fill=ACC)
bullets(d, ["Jab copper loss = iron loss. Isliye peak full load se pehle aata hai."], m, 840, SW - 2 * m, size=52)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: Star & Delta Connection", font=font(52, "Medium"), fill=MUT)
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
if not os.environ.get("ONLY_SHORT"): render(scenes, "Exp08_Transformer_long", LONG)
render(short, "Exp08_Transformer_short", SHORT)
