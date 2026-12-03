import os, subprocess, sys
from PIL import Image, ImageDraw
from common import font, circuit, graph, RLS, VL_M, IL_M, P_M, P_T, ETA, N, K, W_IL, W_VL, W_P, W_P2, W_P3

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "RGPV BT-104 LAB  •  EXPERIMENT 6  •  MAXIMUM POWER TRANSFER"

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
    d.text((m, 40 if not vertical else 120), TAG if not vertical else "RGPV LAB • EXP 6", font=font(26 if not vertical else 34), fill=MUT)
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



COLS = ["S.No", "RL (Ω)", "VL (V)", "IL (mA)", "P = VL×IL (mW)", "η (%)"]
ROWS = [[str(k + 1), f"{RLS[k]}", f"{VL_M[k]:.2f}", f"{IL_M[k]:.2f}", f"{P_M[k]:.2f}", f"{ETA[k]:.1f}"] for k in range(N)]
SCOLS = ["RL (Ω)", "VL (V)", "IL (mA)", "P (mW)"]
SROWS = [[f"{RLS[k]}", f"{VL_M[k]:.2f}", f"{IL_M[k]:.2f}", f"{P_M[k]:.2f}"] for k in range(N)]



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
d.text((m, 280), "Maximum Power Transfer", font=font(100, "Bold"), fill=FG)
d.text((m, 420), "Basic Electrical & Electronics Lab  •  Experiment 6", font=font(46, "Medium"), fill=ACC)
d.text((m, 510), "Kis load pe sabse zyada power milti hai?", font=font(40, "Medium"), fill=MUT)
d.text((m, 900), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: verify karna ki load me maximum power tab jaati hai jab RL = Rs",
    "DC regulated power supply (0–30 V), set at 10 V",
    "Source resistance Rs = 1 kΩ (yahi source/Thevenin resistance hai)",
    "Decade resistance box (DRB) as load RL: 200 Ω se 3 kΩ",
    "DC milliammeter (0–10 mA)  •  DC voltmeter (0–10 V)  •  breadboard, wires"], 20, size=37)

reveal("Theory", [
    "!Statement: DC source (Vs, Rs) se load ko maximum power tab milti hai jab RL = Rs",
    "IL = Vs / (Rs + RL),   P = IL² × RL = Vs² × RL / (Rs + RL)²",
    "dP/dRL = 0 rakhne par → RL = Rs",
    "!Pmax = Vs² / (4 Rs) = 100 / 4000 = 25 mW",
    "Us waqt efficiency η = RL / (Rs + RL) = 50 % — aadhi power Rs me jaati hai",
    "Network ho to Rs ki jagah uska Thevenin resistance Rth lo"], 28, size=36)

def circ(im, d, m, y): paste(im, f"{OUT}/circuit_dark.png", 990, 260, 900)
reveal("Circuit Diagram", [
    "Vs = 10 V ke series me Rs = 1 kΩ — dashed box = source",
    "!Load RL = decade resistance box, terminals A–B pe",
    "Ammeter RL ke series me → IL",
    "Voltmeter RL ke across (parallel) → VL",
    "!Power P = VL × IL  (V × mA = mW)"], 22, extra=circ, size=35)

reveal("Procedure", [
    "Step 1: circuit banao, supply 10 V pe set karo",
    "Step 2: DRB pe RL = 200 Ω set karo, VL aur IL note karo",
    "Step 3: RL ko 400, 600, 800 Ω … 3 kΩ tak badhao, har baar VL, IL likho",
    "!Step 4: 1 kΩ ke aas-paas chhote steps lo — peak wahi hai",
    "Step 5: P = VL × IL nikaalo, P vs RL graph plot karo"], 26, size=37)

im, d, m, y = base(W, H, "Observation Table (sample readings)")
ty = y + 10; rh = 62
yy = table(d, m, ty, W - 2 * m, COLS, ROWS, "Vs = 10 V, Rs = 1 kΩ;  P = VL × IL (measured);  η = RL / (Rs + RL)", size=30, rowh=rh)
yk = ty + rh * (K + 1)
d.rectangle([m - 6, yk, W - m + 6, yk + rh], outline=(80, 220, 140), width=5)
d.text((m, yy + 16), f"Hara box: RL = 1 kΩ = Rs pe sabse zyada power, {P_M[K]:.2f} mW", font=font(34, "Bold"), fill=(80, 220, 140))
scenes.append([(im, 26)])

im, d, m, y = base(W, H, "Graph: P vs RL")
paste(im, f"{OUT}/graph_dark.png", 120, 215, 1680)
scenes.append([(im, 18)])

reveal("Calculation & Result (RL = Rs = 1 kΩ)", [
    f"IL = 10 / (1 k + 1 k) = {W_IL:.2f} mA,   VL = {W_IL:.2f} mA × 1 kΩ = {W_VL:.2f} V",
    f"P = VL × IL = {W_VL:.2f} × {W_IL:.2f} = {W_P:.2f} mW   = Vs²/(4Rs)  (match)",
    f"Measured: {VL_M[K]:.2f} V × {IL_M[K]:.2f} mA = {P_M[K]:.2f} mW  (table me sabse zyada)",
    f"Compare: RL = 500 Ω → {W_P2:.2f} mW,   RL = 2 kΩ → {W_P3:.2f} mW — dono kam",
    "!Result: P maximum at RL = Rs = 1 kΩ, η = 50 % → Theorem VERIFIED"], 28, size=35)

reveal("Precautions & Common Mistakes", [
    "Supply 10 V pe hi rakho; har reading ke baad check karo",
    "1 kΩ ke paas readings zyada lo, warna peak miss ho jaayega",
    "!Galti: P = V × I me mA ko A samajh lena — V × mA = mW",
    "!Galti: ammeter ko RL ke parallel lagana — wo series me hota hai",
    "!Galti: socha ki max power pe efficiency bhi max — nahi, sirf 50 %",
    "Resistors ki wattage check karo (yahan max 25 mW, 1/4 W kaafi)"], 28, size=34)

reveal("Viva Questions", [
    "Q1. Max power transfer ki condition?  → RL = Rs (ya Rth)",
    "Q2. Pmax ka formula?  → Vs² / 4Rs",
    "Q3. Max power pe efficiency?  → 50 %",
    "Q4. Power system me ye condition kyun nahi rakhte?  → 50 % loss, efficiency chahiye",
    "Q5. Kahan use hota hai?  → audio amplifier-speaker, antenna, communication circuits (impedance matching)"], 30, size=35)

im, d, m, y = base(W, H, None)
d.text((m, 330), "Full theory PDF → description link", font=font(72, "Bold"), fill=FG)
d.text((m, 460), "Next: Exp-7  R-L-C Series AC Circuit", font=font(52, "Medium"), fill=ACC)
d.text((m, 560), "Roz naye lab practicals — subscribe kar lo", font=font(42, "Medium"), fill=MUT)
scenes.append([(im, 7)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 560), "Load badhao,", font=font(104, "Bold"), fill=FG)
d.text((m, 700), "power badhegi?", font=font(104, "Bold"), fill=ACC)
d.text((m, 840), "Hamesha nahi!", font=font(104, "Bold"), fill=ACC)
d.text((m, 1010), "Max Power Transfer, 60 sec", font=font(56, "Medium"), fill=FG)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Formula", True)
d.text((SW // 2, 520), "P = Vs² RL / (Rs + RL)²", font=font(72, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 680), "Max jab  RL = Rs", font=font(70, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 800), "Pmax = Vs² / 4Rs", font=font(70, "Bold"), fill=BLUE, anchor="mm")
d.text((SW // 2, 930), "η = 50 %", font=font(60, "Medium"), fill=MUT, anchor="mm")
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Circuit", True)
yy = paste(im, f"{OUT}/circuit_dark.png", 20, 420, 1040)
bullets(d, ["Vs 10 V, Rs 1 kΩ", "!RL = decade box, 200 Ω → 3 kΩ", "Ammeter series, voltmeter across RL"], m, yy + 70, SW - 2 * m, size=50)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Readings", True)
ty = 400; rh = 96
table(d, 20, ty, SW - 40, SCOLS, SROWS, "P = VL × IL", size=38, rowh=rh)
yk = ty + rh * (K + 1)
d.rectangle([14, yk, SW - 14, yk + rh], outline=(80, 220, 140), width=6)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Graph", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 400, 1040)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 560), "RL = Rs = 1 kΩ pe:", font=font(64, "Medium"), fill=FG)
d.text((m, 680), f"P = {P_M[K]:.2f} mW", font=font(96, "Bold"), fill=ACC)
d.text((m, 810), "Theory: 25 mW", font=font(88, "Bold"), fill=BLUE)
d.text((m, 1000), "VERIFIED", font=font(120, "Bold"), fill=(80, 220, 140))
short.append([(im, 7)])

im, d, m, y = base(SW, SH, "Viva me pucha jaata hai", True)
d.text((m, 600), "Max power pe", font=font(70, "Bold"), fill=ACC)
d.text((m, 690), "efficiency kitni?", font=font(70, "Bold"), fill=ACC)
bullets(d, ["Sirf 50 %. Aadhi power source resistance me hi waste hoti hai."], m, 840, SW - 2 * m, size=52)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: R-L-C Series AC Circuit", font=font(52, "Medium"), fill=MUT)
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
if not os.environ.get("ONLY_SHORT"): render(scenes, "Exp06_Max_Power_long", LONG)
render(short, "Exp06_Max_Power_short", SHORT)
