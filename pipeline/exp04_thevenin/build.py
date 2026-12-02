import os, subprocess, sys
from PIL import Image, ImageDraw
from common import font, circuit, equiv, graph, RLS, VTH, RTH, VTH_M, RTH_M, IL_M, IL_TH, ERR, N, K, TH_VTH, TH_P12, TH_RTH, TH_IL

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "RGPV BT-104 LAB  •  EXPERIMENT 4  •  THEVENIN'S THEOREM"

circuit(f"{OUT}/circuit_dark.png")
equiv(f"{OUT}/equiv_dark.png")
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
    d.text((m, 40 if not vertical else 120), TAG if not vertical else "RGPV LAB • EXP 4", font=font(26 if not vertical else 34), fill=MUT)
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



COLS = ["S.No", "RL (kΩ)", "IL direct (mA)", "IL Thevenin (mA)", "% diff"]
ROWS = [[str(k + 1), f"{RLS[k]/1000:g}", f"{IL_M[k]:.2f}", f"{IL_TH[k]:.2f}", f"{ERR[k]:.2f}"] for k in range(N)]
SCOLS = ["RL (kΩ)", "IL meas.", "IL Thev.", "diff %"]
SROWS = [r[1:] for r in ROWS]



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
d.text((m, 280), "Thevenin's Theorem", font=font(110, "Bold"), fill=FG)
d.text((m, 430), "Basic Electrical & Electronics Lab  •  Experiment 4", font=font(46, "Medium"), fill=ACC)
d.text((m, 520), "Poora network → sirf ek source + ek resistor", font=font(40, "Medium"), fill=MUT)
d.text((m, 900), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: ek DC network ke load current ko Thevenin equivalent se nikaal ke direct measurement se verify karna",
    "DC regulated power supply (0–30 V), set at 12 V",
    "DC milliammeter (0–10 mA)  •  DC voltmeter (0–20 V)  •  digital multimeter (Ω range)",
    "Resistors: R1 = 1 kΩ, R2 = 2.2 kΩ, R3 = 470 Ω;  load RL = 1 k, 2.2 k, 3.3 kΩ",
    "Breadboard, connecting wires"], 20, size=37)

def eqv(im, d, m, y): paste(im, f"{OUT}/equiv_dark.png", 1100, 300, 760)
reveal("Theory: Thevenin's Theorem", [
    "!Koi bhi linear network, load ke terminals A–B se dekhne par = ek voltage source Vth + series resistance Rth",
    "Vth = A–B ka open-circuit voltage (RL hata ke)",
    "Rth = A–B se dekha resistance, sources hata ke (V-source short, I-source open)",
    "!IL = Vth / (Rth + RL)",
    "Fayda: RL badlo, poora circuit dobara solve nahi karna"], 24, extra=eqv, size=36)

def circ(im, d, m, y): paste(im, f"{OUT}/circuit_dark.png", 990, 260, 900)
reveal("Circuit Diagram", [
    "Vs = 12 V → R1 → node X;  R2 X se ground;  R3 X se terminal A",
    "!Dashed box wala hissa = network jiska Thevenin equivalent banana hai",
    "!Load RL aur ammeter A–B ke beech, series me",
    f"Vth = 12 × 2.2/3.2 = {VTH:.2f} V,  Rth = (1 k || 2.2 k) + 470 = {RTH:.1f} Ω"], 22, extra=circ, size=35)

reveal("Procedure", [
    "Step 1: RL = 1 kΩ lagao, supply 12 V, ammeter se IL note karo",
    "!Step 2: RL hatao, A–B pe voltmeter → open-circuit voltage = Vth",
    "!Step 3: supply OFF karke hatao, uski jagah wire (short); A–B pe multimeter → Rth",
    "Step 4: IL = Vth / (Rth + RL) calculate karo",
    "Step 5: RL = 2.2 kΩ aur 3.3 kΩ ke liye repeat, compare karo"], 26, size=37)

im, d, m, y = base(W, H, "Observation Table (sample readings)")
d.text((m, y + 10), f"Measured:  Vth (open-circuit A–B) = {VTH_M:.2f} V     Rth (multimeter, Vs shorted) = {RTH_M:.3f} kΩ", font=font(38, "Bold"), fill=BLUE)
yy = table(d, m, y + 100, W - 2 * m, COLS, ROWS, "IL direct = ammeter se;  IL Thevenin = Vth / (Rth + RL), measured Vth aur Rth se", size=34, rowh=80)
bullets(d, [f"Dono IL columns lagbhag same — difference {min(ERR)}–{max(ERR)} %"], m, yy + 50, W - 2 * m, size=36, color=ACC)
scenes.append([(im, 24)])

im, d, m, y = base(W, H, "Graph: IL vs RL")
paste(im, f"{OUT}/graph_dark.png", 120, 215, 1680)
scenes.append([(im, 18)])

reveal("Calculation & Result (RL = 2.2 kΩ)", [
    f"Vth = Vs × R2/(R1 + R2) = 12 × 2.2/3.2 = {TH_VTH} V",
    f"Rth = (R1 || R2) + R3 = {TH_P12} k + 0.47 k = {TH_RTH} kΩ",
    f"IL (theory) = {TH_VTH} / ({TH_RTH} + 2.2) = {TH_IL} mA",
    f"IL (measured Vth, Rth) = {VTH_M:.2f} / ({RTH_M:.3f} + 2.2) = {IL_TH[K]:.2f} mA;  direct ammeter = {IL_M[K]:.2f} mA",
    "!Result: teeno loads pe IL (direct) ≈ IL (Thevenin) → Thevenin's Theorem VERIFIED"], 26, size=35)

reveal("Precautions & Common Mistakes", [
    "Vth naapte waqt RL poori tarah hata do — A–B open hona chahiye",
    "Supply ko voltmeter se 12 V pe set karo",
    "!Galti: supply ON rakh ke multimeter se Rth naapna — reading galat, meter kharab ho sakta hai",
    "!Galti: Rth ke time supply hata ke wahan open chhod dena — voltage source ki jagah short chahiye",
    "!Galti: Vth naapte waqt RL laga rehne dena — woh open-circuit voltage nahi, load voltage hai",
    "Ammeter RL ke series me, polarity sahi"], 28, size=34)

reveal("Viva Questions", [
    "Q1. Thevenin equivalent me kya hota hai?  → ek voltage source Vth + series Rth",
    "Q2. Vth kaise naapte hain?  → load hata ke A–B ka open-circuit voltage",
    "Q3. Rth nikalte waqt sources ka kya karte hain?  → V-source short, I-source open",
    "Q4. Thevenin aur Norton ka relation?  → Rth = Rn,  Vth = In × Rn",
    "Q5. Thevenin kab useful hai?  → jab ek hi load ko baar-baar badalna ho"], 30, size=35)

im, d, m, y = base(W, H, None)
d.text((m, 330), "Full theory PDF → description link", font=font(72, "Bold"), fill=FG)
d.text((m, 460), "Next: Exp-5  Norton's Theorem", font=font(52, "Medium"), fill=ACC)
d.text((m, 560), "Roz naye lab practicals — subscribe kar lo", font=font(42, "Medium"), fill=MUT)
scenes.append([(im, 7)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 560), "Poora circuit", font=font(110, "Bold"), fill=FG)
d.text((m, 700), "= 1 battery", font=font(110, "Bold"), fill=ACC)
d.text((m, 840), "+ 1 resistor?", font=font(110, "Bold"), fill=ACC)
d.text((m, 1010), "Thevenin's Theorem, 60 sec", font=font(56, "Medium"), fill=FG)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Formula", True)
d.text((SW // 2, 540), "IL = Vth / (Rth + RL)", font=font(84, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 700), "Vth → RL hata ke open voltage", font=font(50, "Medium"), fill=FG, anchor="mm")
d.text((SW // 2, 790), "Rth → source short karke Ω", font=font(50, "Medium"), fill=FG, anchor="mm")
paste(im, f"{OUT}/equiv_dark.png", 120, 900, 840)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Circuit", True)
yy = paste(im, f"{OUT}/circuit_dark.png", 20, 420, 1040)
bullets(d, ["Vs 12 V, R1 1 k, R2 2.2 k, R3 470 Ω", f"!Vth = {VTH:.2f} V,  Rth = {RTH:.1f} Ω", "RL = 1 k, 2.2 k, 3.3 k"], m, yy + 70, SW - 2 * m, size=50)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Readings", True)
d.text((m, 420), f"Vth = {VTH_M:.2f} V   Rth = {RTH_M:.3f} kΩ", font=font(48, "Bold"), fill=BLUE)
table(d, 20, 540, SW - 40, SCOLS, SROWS, "IL in mA", size=38, rowh=110)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Graph", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 400, 1040)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 560), "RL = 2.2 kΩ pe:", font=font(64, "Medium"), fill=FG)
d.text((m, 680), f"Thevenin: {IL_TH[K]:.2f} mA", font=font(88, "Bold"), fill=ACC)
d.text((m, 810), f"Ammeter: {IL_M[K]:.2f} mA", font=font(88, "Bold"), fill=BLUE)
d.text((m, 1000), "VERIFIED", font=font(120, "Bold"), fill=(80, 220, 140))
short.append([(im, 7)])

im, d, m, y = base(SW, SH, "Viva me pucha jaata hai", True)
d.text((m, 600), "Rth nikalte waqt", font=font(70, "Bold"), fill=ACC)
d.text((m, 690), "source ka kya?", font=font(70, "Bold"), fill=ACC)
bullets(d, ["Voltage source ko short karo, current source ko open. Supply ON rakh ke kabhi Ω mat naapo."], m, 840, SW - 2 * m, size=52)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: Norton's Theorem", font=font(52, "Medium"), fill=MUT)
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
if not os.environ.get("ONLY_SHORT"): render(scenes, "Exp04_Thevenin_long", LONG)
render(short, "Exp04_Thevenin_short", SHORT)
