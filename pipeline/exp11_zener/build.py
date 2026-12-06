import os, subprocess, sys
from PIL import Image, ImageDraw
from common import (font, circuit, graph, VZ_M, IZ_M, NA, VF, IF_M, KA, VZ_KNEE, P1, P2, RZ_M, VIN, VO_L, LA, LB, LINE_REG,
                    RLS, VO_D, IL_D, V_NL, V_FL, LOAD_PCT, IS_12, RL_MIN, PZ_MAX)

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "RGPV BT-104 LAB  •  EXPERIMENT 11  •  ZENER DIODE & REGULATOR"

circuit(f"{OUT}/circuit_dark.png")
circuit(f"{OUT}/circuit_reg.png", mode="reg")
graph(f"{OUT}/graph_dark.png", dark=True)
graph(f"{OUT}/graph_reg_dark.png", dark=True, which="reg")
graph(f"{OUT}/graph_reg_dark_v.png", dark=True, size=(6.6, 7.6), which="reg")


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
    d.text((m, 40 if not vertical else 120), TAG if not vertical else "RGPV LAB • EXP 11", font=font(26 if not vertical else 34), fill=MUT)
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
d.text((m, 280), "Zener Diode & Voltage Regulator", font=font(92, "Bold"), fill=FG)
d.text((m, 410), "Basic Electrical & Electronics Lab  •  Experiment 11", font=font(46, "Medium"), fill=ACC)
d.text((m, 500), "V-I characteristics, breakdown voltage, line & load regulation", font=font(40, "Medium"), fill=MUT)
d.text((m, 900), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: Zener diode ki V-I characteristics plot karna, breakdown voltage nikaalna, aur Zener ko voltage regulator ki tarah test karna (line + load regulation)",
    "Zener diode 1N4733A (5.1 V, 1 W)",
    "Resistors: 1 kΩ (V-I ke liye), RS = 220 Ω / 1 W (regulator), RL = DRB / pot (120 Ω – 2 kΩ)",
    "Variable DC supply 0–15 V  •  2 DMM (mA + voltmeter)  •  breadboard, wires"], 22, size=35)

reveal("Theory", [
    "!Zener = heavily doped PN diode, jo REVERSE breakdown me hi kaam karta hai",
    "Forward bias me normal diode jaisa: ~0.7 V ke baad conduct",
    "Reverse me VZ tak current ~0; VZ par breakdown, phir current badhta hai par voltage lagbhag fixed",
    "!< ~5 V: Zener effect (strong field)  •  > ~6 V: avalanche — 5.1 V zener me dono milke",
    "!Regulator: RS series me, zener load ke parallel → Vo ≈ VZ",
    "IS = (Vin − VZ) / RS = IZ + IL  — jo current load nahi leta, zener le leta hai"], 34, size=34)

def circ_steps():
    steps = []
    notes = ["(a) V-I: cathode (bent bar) supply ke + se — zener reverse me; 1 kΩ current limit",
             "(b) Regulator: RS series me, zener aur RL parallel; IL ke liye mA meter, Vo ke liye voltmeter",
             "!Bina RS ke zener kabhi supply pe mat lagao — current ki koi limit nahi, zener jal jaayega"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Circuit Diagram")
        yy = paste(im, f"{OUT}/circuit_dark.png", 190, 190, 1540)
        bullets(d, notes[:k], m, yy + 10, W - 2 * m, size=32, gap=6)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
circ_steps()

reveal("Procedure", [
    "V-I: supply 0 se 1 V steps; 4.5 V ke baad 0.5 V ya chhote steps (knee yahin hai)",
    "Har step pe VZ aur IZ note karo; IZ ~10 mA pe ruk jao",
    "Forward ke liye zener ulta karke 0–0.7 V tak readings",
    "!Line regulation: RL = 1 kΩ fix, Vin 6 → 15 V, har step pe Vo",
    "!Load regulation: Vin = 12 V fix, RL ko open se 120 Ω tak ghatao, Vo aur IL note karo"], 28, size=35)

im, d, m, y = base(W, H, "Observation Table: V-I (sample readings)")
d.text((m, y - 6), "Reverse bias (supply through 1 kΩ)", font=font(32, "Bold"), fill=BLUE)
h = NA // 2
ya = table(d, m, y + 36, W - 2 * m, ["VZ (V)"] + [f"{v:.2f}" for v in VZ_M[:h]], [["IZ (mA)"] + [f"{i:.2f}" for i in IZ_M[:h]]], None, size=30, rowh=58)
y2 = ya + 14
ya = table(d, m, y2, W - 2 * m, ["VZ (V)"] + [f"{v:.2f}" for v in VZ_M[h:]], [["IZ (mA)"] + [f"{i:.2f}" for i in IZ_M[h:]]], None, size=30, rowh=58)
cw = (W - 2 * m) / (h + 1)
d.rectangle([m + cw * (KA - h + 1) - 4, y2 - 4, m + cw * (KA - h + 2) + 4, y2 + 116 + 4], outline=(80, 220, 140), width=5)
d.text((m, ya + 22), "Forward bias", font=font(32, "Bold"), fill=BLUE)
yy = table(d, m, ya + 66, W - 2 * m, ["VF (V)"] + [f"{v:g}" for v in VF], [["IF (mA)"] + [f"{i:.2f}" for i in IF_M]], None, size=30, rowh=58)
d.text((m, yy + 20), f"Hara box: {VZ_KNEE} V pe IZ ~1 mA — breakdown shuru. Uske baad 1 → 10 mA me VZ sirf {VZ_M[-1] - VZ_KNEE:.2f} V badha", font=font(30, "Bold"), fill=(80, 220, 140))
scenes.append([(im, 28)])

im, d, m, y = base(W, H, "Regulator Readings (sample)")
d.text((m, y - 6), "Line regulation  (RL = 1 kΩ)", font=font(32, "Bold"), fill=BLUE)
ya = table(d, m, y + 36, W - 2 * m, ["Vin (V)"] + [str(v) for v in VIN], [["Vo (V)"] + [f"{v:.2f}" for v in VO_L]], None, size=30, rowh=58)
d.text((m, ya + 22), "Load regulation  (Vin = 12 V)", font=font(32, "Bold"), fill=BLUE)
yb = table(d, m, ya + 66, W - 2 * m, ["RL (Ω)"] + ["open" if r is None else str(r) for r in RLS],
           [["IL (mA)"] + [f"{i:.1f}" for i in IL_D], ["Vo (V)"] + [f"{v:.2f}" for v in VO_D]], None, size=30, rowh=58)
cw = (W - 2 * m) / (len(RLS) + 1)
d.rectangle([m + cw * len(RLS) - 4, ya + 62, m + cw * (len(RLS) + 1) + 4, yb + 4], outline=(255, 99, 99), width=5)
d.text((m, yb + 20), f"8 → 15 V input pe Vo sirf {VO_L[LA]:.2f} → {VO_L[LB]:.2f} V.  Laal box: 120 Ω ko 5 V pe {V_FL / 120 * 1e3:.0f} mA chahiye, RS sirf ~{IS_12:.0f} mA deta hai → zener OFF", font=font(30, "Bold"), fill=(80, 220, 140))
scenes.append([(im, 26)])

im1, d, m, y = base(W, H, "Graph: Zener V-I")
paste(im1, f"{OUT}/graph_dark.png", 120, 215, 1680)
im2, d, m, y = base(W, H, "Graph: Line & Load Regulation")
paste(im2, f"{OUT}/graph_reg_dark.png", 120, 215, 1680)
scenes.append([(im1, 1), (im2, 1)])

reveal("Calculation & Result", [
    f"Breakdown (knee, IZ ≈ 1 mA): VZ ≈ {VZ_KNEE} V;  at 10 mA: {VZ_M[-1]} V (5.1 V ±5 % ke andar)",
    f"Zener rz = ΔV / ΔI = ({VZ_M[P2]} − {VZ_M[P1]}) / ({IZ_M[P2]:.2f} − {IZ_M[P1]:.2f}) mA ≈ {RZ_M} Ω",
    f"Line reg. = ΔVo / ΔVin = ({VO_L[LB]:.2f} − {VO_L[LA]:.2f}) / (15 − 8) = {LINE_REG} mV/V",
    f"Load reg. = (VNL − VFL) / VFL = ({V_NL:.2f} − {V_FL:.2f}) / {V_FL:.2f} × 100 = {LOAD_PCT} %  (FL: 220 Ω)",
    f"!RL(min) = VZ / (IS − IZ(min)) ≈ {V_FL:.2f} / ({IS_12:.1f} − 1) mA ≈ {RL_MIN} Ω",
    "!Result: Zener output ko ~5 V par hold karta hai — jab tak IZ > ~1 mA"], 32, size=33)

reveal("Precautions & Common Mistakes", [
    "RS hamesha series me; RS ki wattage check karo (yahan max ~0.44 W → 1 W resistor)",
    f"Zener power PZ = VZ × IZ rating se kam (yahan max ~{PZ_MAX:.2f} W, rating 1 W)",
    "!Galti: zener ko forward me lagakar 'regulator' banana — output sirf ~0.7 V aayega",
    "!Galti: RL itna chhota kar dena ki IL > IS — zener OFF, regulation khatam",
    "!Galti: knee ke paas bade steps — breakdown point miss ho jaata hai",
    "Supply dheere badhao; readings ke beech zener ko thanda hone do"], 28, size=34)

reveal("Viva Questions", [
    "Q1. Zener aur normal diode me farak?  → heavy doping, sharp breakdown; zener reverse me use hota hai",
    "Q2. Zener breakdown vs avalanche?  → strong field se bond tootna (< 5 V) vs collision ionisation (> 6 V)",
    "Q3. Zener ko regulator me reverse me kyun lagate hain?  → breakdown me hi voltage constant rehta hai",
    "Q4. RS ka kaam?  → extra voltage drop + zener current limit",
    "Q5. Temperature coefficient?  → zener (−ve), avalanche (+ve); ~5–6 V zener lagbhag zero"], 30, size=31)

im, d, m, y = base(W, H, None)
d.text((m, 330), "Full theory PDF → description link", font=font(72, "Bold"), fill=FG)
d.text((m, 460), "Next: Exp-12  Half-Wave Rectifier", font=font(52, "Medium"), fill=ACC)
d.text((m, 560), "Roz naye lab practicals — subscribe kar lo", font=font(42, "Medium"), fill=MUT)
scenes.append([(im, 7)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 560), "Input 8 → 15 V,", font=font(96, "Bold"), fill=FG)
d.text((m, 690), "output sirf", font=font(96, "Bold"), fill=FG)
d.text((m, 830), f"{VO_L[LA]:.2f} → {VO_L[LB]:.2f} V!", font=font(96, "Bold"), fill=ACC)
d.text((m, 1000), "Zener regulator, 60 sec", font=font(56, "Medium"), fill=FG)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Formula", True)
d.text((SW // 2, 540), "IS = (Vin − VZ) / RS", font=font(70, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 690), "IS = IZ + IL", font=font(76, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 840), "Vo ≈ VZ", font=font(90, "Bold"), fill=BLUE, anchor="mm")
d.text((SW // 2, 990), "zener REVERSE me!", font=font(64, "Medium"), fill=MUT, anchor="mm")
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Circuit", True)
yy = paste(im, f"{OUT}/circuit_reg.png", 60, 360, 960)
bullets(d, ["!RS series me, zener aur RL parallel", "Cathode + ki taraf"], m, yy + 40, SW - 2 * m, size=46)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Readings (Vin = 12 V)", True)
SROWS = [["open" if RLS[k] is None else str(RLS[k]), f"{IL_D[k]:.1f}", f"{VO_D[k]:.2f}"] for k in range(len(RLS))]
table(d, 60, 380, SW - 120, ["RL (Ω)", "IL (mA)", "Vo (V)"], SROWS, "Sample readings, 1N4733A + 220 Ω", size=46, rowh=100)
yk = 380 + 100 * len(RLS)
d.rectangle([54, yk, SW - 54, yk + 100], outline=(255, 99, 99), width=6)
short.append([(im, 10)])

im, d, m, y = base(SW, SH, "Graph", True)
paste(im, f"{OUT}/graph_reg_dark_v.png", 20, 400, 1040)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 540), "Load regulation", font=font(64, "Medium"), fill=FG)
d.text((m, 630), f"{LOAD_PCT} %", font=font(110, "Bold"), fill=ACC)
d.text((m, 820), "Line regulation", font=font(64, "Medium"), fill=FG)
d.text((m, 910), f"{LINE_REG} mV/V", font=font(110, "Bold"), fill=ACC)
d.text((m, 1100), f"RL(min) ≈ {RL_MIN} Ω", font=font(86, "Bold"), fill=(80, 220, 140))
short.append([(im, 7)])

im, d, m, y = base(SW, SH, "Viva me pucha jaata hai", True)
d.text((m, 600), "Zener ko reverse", font=font(70, "Bold"), fill=ACC)
d.text((m, 690), "me kyun lagate hain?", font=font(70, "Bold"), fill=ACC)
bullets(d, ["Breakdown region me current badalta hai par voltage lagbhag VZ pe fixed rehta hai."], m, 840, SW - 2 * m, size=52)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: Half-Wave Rectifier", font=font(52, "Medium"), fill=MUT)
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
if not os.environ.get("ONLY_SHORT"): render(scenes, "Exp11_Zener_long", LONG)
if not os.environ.get("ONLY_LONG"): render(short, "Exp11_Zener_short", SHORT)
