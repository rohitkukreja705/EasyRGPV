import os, subprocess, sys
from PIL import Image, ImageDraw
from common import font, circuit, graph, SETS, IA, IB, IT, ISUM, ERR, N, K, V1K, V2K, TH_A, TH_B, TH_I, TH_RA, TH_RB, TH_ISA, TH_ISB

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "RGPV BT-104 LAB  •  EXPERIMENT 3  •  SUPERPOSITION THEOREM"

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
    d.text((m, 40 if not vertical else 120), TAG if not vertical else "RGPV LAB • EXP 3", font=font(26 if not vertical else 34), fill=MUT)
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



COLS = ["S.No", "V1 (V)", "V2 (V)", "I' (mA)", "I'' (mA)", "I (mA)", "I'+I'' (mA)"]
ROWS = [[str(k + 1), f"{SETS[k][0]}", f"{SETS[k][1]}", f"{IA[k]:.2f}", f"{IB[k]:.2f}", f"{IT[k]:.2f}", f"{ISUM[k]:.2f}"] for k in range(N)]
SCOLS = ["V1", "V2", "I'", "I''", "I", "I'+I''"]
SROWS = [r[1:] for r in ROWS]
EK = round(abs(ISUM[K] - IT[K]) / IT[K] * 100, 2)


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
d.text((m, 280), "Superposition Theorem", font=font(110, "Bold"), fill=FG)
d.text((m, 430), "Basic Electrical & Electronics Lab  •  Experiment 3", font=font(46, "Medium"), fill=ACC)
d.text((m, 520), "Do sources, ek current — ek-ek karke nikalo, phir jodo", font=font(40, "Medium"), fill=MUT)
d.text((m, 900), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: do DC sources wale linear circuit me Superposition Theorem verify karna",
    "Dual-channel DC regulated power supply (0–30 V) — V1 aur V2",
    "DC milliammeter (0–10 mA) × 1  •  DC voltmeter (0–20 V) supply set karne ke liye",
    "Resistors: R1 = 1 kΩ, R2 = 1.5 kΩ, R3 = 2.2 kΩ (1/4 W)",
    "Two-way (SPDT) switches S1, S2  •  breadboard, connecting wires"], 20, size=38)

reveal("Theory: Superposition Theorem", [
    "!Linear circuit me kai sources hon, to kisi branch ka current = har source ke akele current ka algebraic sum",
    "Ek time pe ek source rakho, baaki ko unke internal resistance se replace karo",
    "!Voltage source hatana = SHORT karna  •  Current source hatana = OPEN karna",
    "Yahan:  I (R3 me) = I' (sirf V1) + I'' (sirf V2)",
    "Sirf linear, bilateral elements pe lagta hai — power pe nahi (P = I²R)"], 24, size=37)

def circ(im, d, m, y): paste(im, f"{OUT}/circuit_dark.png", 880, 250, 990)
reveal("Circuit Diagram", [
    "V1 → R1 → node N ← R2 ← V2;  N se R3 ground tak",
    "!Ammeter A, R3 ke series me → yahi current I naapna hai",
    "!S1 / S2: upar = source jude,  neeche = source ki jagah short",
    "V1 aur V2 dono ka + terminal upar (same direction)"], 22, extra=circ, size=36)

reveal("Procedure", [
    "Dono supplies ko voltmeter se set karo: V1 = 12 V, V2 = 8 V",
    "S1, S2 dono source pe → ammeter me I note karo",
    "S2 ko short pe karo (sirf V1) → I' note karo",
    "S2 wapas, S1 short pe (sirf V2) → I'' note karo",
    "Baaki do sets (10/5 V, 15/10 V) ke liye repeat karo",
    "!Check: I ≈ I' + I''  (current ki direction ka sign dhyan se)"], 24, size=37)

im, d, m, y = base(W, H, "Observation Table (sample readings)")
yy = table(d, m, y + 40, W - 2 * m, COLS, ROWS, "I' = sirf V1 active,  I'' = sirf V2 active,  I = dono active  (current R3 me)", size=34, rowh=80)
bullets(d, [f"Har row me last column (I' + I'') ≈ I column — difference {min(ERR)}–{max(ERR)} %"], m, yy + 50, W - 2 * m, size=36, color=ACC)
scenes.append([(im, 24)])

im, d, m, y = base(W, H, "Graph: I vs I' + I''")
paste(im, f"{OUT}/graph_dark.png", 120, 215, 1680)
scenes.append([(im, 18)])

reveal(f"Calculation & Result (V1 = {V1K} V, V2 = {V2K} V)", [
    f"Sirf V1:  R = 1 k + (1.5 k || 2.2 k) = {TH_RA} kΩ → {TH_ISA} mA;  I' = {TH_ISA} × 1.5/3.7 = {TH_A} mA",
    f"Sirf V2:  R = 1.5 k + (1 k || 2.2 k) = {TH_RB} kΩ → {TH_ISB} mA;  I'' = {TH_ISB} × 1/3.2 = {TH_B} mA",
    f"Theory:  I' + I'' = {TH_A} + {TH_B} = {TH_I} mA",
    f"Measured:  I' + I'' = {IA[K]:.2f} + {IB[K]:.2f} = {ISUM[K]:.2f} mA  ≈  I = {IT[K]:.2f} mA  (diff {EK} %)",
    "!Result: teeno sets me I ≈ I' + I'' → Superposition Theorem VERIFIED"], 26, size=35)

reveal("Precautions & Common Mistakes", [
    "Supply voltage hamesha voltmeter se set karo, knob ke number pe bharosa mat karo",
    "Ammeter R3 ke series me, + terminal node N ki taraf",
    "Readings jaldi lo, resistors garam na hon",
    "!Galti: source hatate waqt power supply ke terminals ko seedha short kar dena — supply short ho jaayegi! Switch se branch short karo",
    "!Galti: source hata ke wire khula (open) chhod dena — voltage source ki jagah short chahiye",
    "!Galti: ulti direction wale current ko + le lena — sign ke saath jodo"], 28, size=34)

reveal("Viva Questions", [
    "Q1. Superposition kin circuits pe lagta hai?  → linear, bilateral elements wale",
    "Q2. Voltage source ko kaise hataate hain?  → short (ideal) / internal resistance se replace",
    "Q3. Current source ko kaise hataate hain?  → open circuit",
    "Q4. Power pe superposition kyu nahi lagta?  → P = I²R, linear nahi hai",
    "Q5. Diode wale circuit me lagega?  → nahi, diode non-linear hai"], 30, size=35)

im, d, m, y = base(W, H, None)
d.text((m, 330), "Full theory PDF → description link", font=font(72, "Bold"), fill=FG)
d.text((m, 460), "Next: Exp-4  Thevenin's Theorem", font=font(52, "Medium"), fill=ACC)
d.text((m, 560), "Roz naye lab practicals — subscribe kar lo", font=font(42, "Medium"), fill=MUT)
scenes.append([(im, 7)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 560), "2 batteries,", font=font(110, "Bold"), fill=FG)
d.text((m, 700), "1 resistor —", font=font(110, "Bold"), fill=FG)
d.text((m, 860), "current kitna?", font=font(100, "Bold"), fill=ACC)
d.text((m, 1020), "Superposition se 60 sec me", font=font(56, "Medium"), fill=FG)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Formula", True)
d.text((SW // 2, 600), "I = I' + I''", font=font(130, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 760), "I'  → sirf V1 ON", font=font(56, "Medium"), fill=FG, anchor="mm")
d.text((SW // 2, 850), "I'' → sirf V2 ON", font=font(56, "Medium"), fill=FG, anchor="mm")
d.text((SW // 2, 1010), "Hataya source = SHORT", font=font(60, "Bold"), fill=BLUE, anchor="mm")
short.append([(im, 7)])

im, d, m, y = base(SW, SH, "Circuit", True)
yy = paste(im, f"{OUT}/circuit_dark.png", 20, 420, 1040)
bullets(d, ["Ammeter R3 ke series me", "!S1 / S2 se source ↔ short", "V1, V2 + upar"], m, yy + 70, SW - 2 * m, size=52)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Readings (mA)", True)
table(d, 20, 520, SW - 40, SCOLS, SROWS, "I' sirf V1,  I'' sirf V2,  I dono", size=36, rowh=110)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Graph", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 400, 1040)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 560), f"{V1K} V + {V2K} V set pe:", font=font(64, "Medium"), fill=FG)
d.text((m, 680), f"{IA[K]:.2f} + {IB[K]:.2f}", font=font(96, "Bold"), fill=ACC)
d.text((m, 800), f"= {ISUM[K]:.2f} mA", font=font(96, "Bold"), fill=ACC)
d.text((m, 940), f"≈ I = {IT[K]:.2f} mA", font=font(76, "Medium"), fill=BLUE)
d.text((m, 1100), "VERIFIED", font=font(120, "Bold"), fill=(80, 220, 140))
short.append([(im, 7)])

im, d, m, y = base(SW, SH, "Viva me pucha jaata hai", True)
d.text((m, 600), "Power pe super-", font=font(70, "Bold"), fill=ACC)
d.text((m, 690), "position kyu nahi?", font=font(70, "Bold"), fill=ACC)
bullets(d, ["Kyunki P = I²R hai — current ke saath linear nahi. Pehle currents jodo, phir power nikalo."], m, 840, SW - 2 * m, size=52)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: Thevenin's Theorem", font=font(52, "Medium"), fill=MUT)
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
if not os.environ.get("ONLY_SHORT"): render(scenes, "Exp03_Superposition_long", LONG)
render(short, "Exp03_Superposition_short", SHORT)
