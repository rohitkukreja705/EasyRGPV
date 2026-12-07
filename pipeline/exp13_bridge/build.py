import os, subprocess, sys
from PIL import Image, ImageDraw
from common import (font, circuit, graph, RLS, VM_CRO, VMO, VDC, VAC, RIP, VDC_F, VAC_F, VPP_F, RIP_F, K, VDC_TH, VRMS_K, ETA,
                    RIP_TH_F, VPP_TH_F, VMO_F, DROP2, HW_VDC)

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "RGPV BT-104 LAB  •  EXPERIMENT 13  •  FULL-WAVE BRIDGE RECTIFIER"

circuit(f"{OUT}/circuit_dark.png")
circuit(f"{OUT}/circuit_short.png", label=False)
graph(f"{OUT}/graph_dark.png", dark=True)
graph(f"{OUT}/graph_dark_v.png", dark=True, size=(6.6, 7.6))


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
    d.text((m, 40 if not vertical else 120), TAG if not vertical else "RGPV LAB • EXP 13", font=font(26 if not vertical else 34), fill=MUT)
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
d.text((m, 280), "Full-Wave Bridge Rectifier", font=font(96, "Bold"), fill=FG)
d.text((m, 420), "Basic Electrical & Electronics Lab  •  Experiment 13", font=font(46, "Medium"), fill=ACC)
d.text((m, 510), "4 diodes, Vdc, ripple factor, efficiency — without & with capacitor filter", font=font(40, "Medium"), fill=MUT)
d.text((m, 900), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: Bridge rectifier ke input/output waveform dekhna; Vdc, ripple factor, efficiency nikaalna — bina filter aur 470 µF filter ke saath",
    "Step-down transformer 230 V / 12 V, 50 Hz (centre-tap ki zarurat nahi)",
    "4 × 1N4007 diode (ya bridge IC W10M / DB107)",
    "Load resistors 470 Ω, 1 kΩ, 2.2 kΩ, 4.7 kΩ  •  capacitor 470 µF / 35 V",
    "CRO (dual trace)  •  DC voltmeter  •  true-RMS DMM (AC mode)  •  breadboard, wires"], 24, size=35)

reveal("Theory", [
    "!Positive half: D1 + D4 ON  •  Negative half: D2 + D3 ON — load me current dono baar SAME direction",
    "Har half me 2 diode series me → output peak ≈ Vm − 1.4 V",
    "!Vdc = 2Vm / π ≈ 0.637 Vm   •   Vrms = Vm / √2",
    "!Ripple factor γ = √((Vrms/Vdc)² − 1) = 0.482   •   ripple frequency 100 Hz",
    "Efficiency η = 81.2 % (max)  •  PIV har diode = Vm  •  TUF = 0.812",
    "Capacitor filter: γ = 1 / (4√3 f RL C)  •  ripple p-p ≈ Idc / (2 f C)"], 34, size=34)

def circ_steps():
    steps = []
    notes = ["Secondary ke dono sire bridge ke AC points (diamond ka top & bottom) pe",
             "!Do cathodes jahan milte hain wo (+) output; do anodes wala point (−) output",
             "CRO, DC & AC voltmeter RL ke across  •  filter: 470 µF, + terminal (+) line pe"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Circuit Diagram")
        yy = paste(im, f"{OUT}/circuit_dark.png", 280, 180, 1360)
        bullets(d, notes[:k], m, yy + 6, W - 2 * m, size=32, gap=6)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
circ_steps()

reveal("Procedure", [
    "Bridge breadboard pe banao, diodes ki direction do baar check karo — phir hi mains ON",
    "CRO pe secondary aur output dekho: output me har 10 ms pe ek hump (100 Hz)",
    "!DC voltmeter se Vdc, DMM ke AC mode se ripple Vac — dono same load pe",
    "RL = 470 Ω, 1 kΩ, 2.2 kΩ, 4.7 kΩ ke liye repeat",
    "Supply OFF → 470 µF lagao (polarity!) → Vdc, Vac aur CRO pe ripple p-p"], 28, size=35)

im, d, m, y = base(W, H, "Observation Table (sample readings)")
d.text((m, y - 6), f"Without filter  (secondary peak on CRO = {VM_CRO} V)", font=font(32, "Bold"), fill=BLUE)
cols = ["RL (Ω)", "Vm out (V)", "Vdc (V)", "Vac (V)", "γ = Vac/Vdc"]
ya = table(d, m, y + 36, W - 2 * m, cols, [[str(r), f"{a:.1f}", f"{b:.2f}", f"{c:.2f}", f"{g:.3f}"] for r, a, b, c, g in zip(RLS, VMO, VDC, VAC, RIP)],
           None, size=30, rowh=54)
d.text((m, ya + 18), "With filter  (C = 470 µF)", font=font(32, "Bold"), fill=BLUE)
cols2 = ["RL (Ω)", "Vdc (V)", "Vac (V)", "Ripple p-p (V)", "γ = Vac/Vdc"]
yb = table(d, m, ya + 60, W - 2 * m, cols2, [[str(r), f"{a:.2f}", f"{b:.3f}", f"{c:.2f}", f"{g:.4f}"] for r, a, b, c, g in zip(RLS, VDC_F, VAC_F, VPP_F, RIP_F)],
           None, size=30, rowh=54)
d.text((m, yb + 16), f"Same 12 V transformer: half-wave Vdc {HW_VDC} V → bridge {VDC[K]} V (1 kΩ). Filter ke saath {VDC_F[K]} V", font=font(30, "Bold"), fill=(80, 220, 140))
scenes.append([(im, 28)])

im, d, m, y = base(W, H, "Waveforms (CRO)")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

reveal("Calculation & Result  (RL = 1 kΩ)", [
    f"Vdc (theory) = 2Vm / π = 2 × {VMO[K]} / π = {VDC_TH} V;  measured {VDC[K]} V",
    f"γ = Vac / Vdc = {VAC[K]} / {VDC[K]} = {RIP[K]}  (ideal 0.482; 2 diodes ka ~1.2 V dead zone)",
    f"Vrms = √(Vdc² + Vac²) = {VRMS_K} V  →  η = (Vdc / Vrms)² = {ETA} %  (max 81.2 %)",
    f"With C: γ = 1 / (4√3 · 50 · 1000 · 470µ) = {RIP_TH_F};  measured {RIP_F[K]}",
    f"Ripple p-p ≈ Idc / (2fC) = {VPP_TH_F} V;  CRO pe {VPP_F[K]} V (formula thoda zyada batata hai)",
    "!Result: bridge ka γ ≈ 0.5, η ≈ 78 % — half-wave se dugna DC, ripple aadhe se kam"], 32, size=33)

reveal("Precautions & Common Mistakes", [
    "Primary par 230 V — har connection supply OFF karke",
    "Capacitor ki polarity sahi; rating > peak (35 V)",
    "!Galti: CRO ground secondary pe aur output pe ek saath — bridge me dono ground alag potential pe hote hain, diode short ho jaata hai!",
    "!Galti: ek diode ulta — us half me secondary short, diode/fuse jal sakta hai",
    "!Galti: output (+) aur (−) ulte pakadna — Vdc minus me, electrolytic C ulta lag jaata hai",
    "Secondary aur output ek saath dekhna ho to CRO ke saath isolation (differential probe) use karo"], 28, size=32)

reveal("Viva Questions", [
    "Q1. Bridge me ek waqt me kitne diode ON?  → 2 (D1+D4 ya D2+D3)",
    "Q2. Har diode ka PIV?  → Vm (centre-tap FWR me 2Vm)",
    "Q3. Ripple frequency?  → 100 Hz — input ka dugna",
    "Q4. Centre-tap se bridge better kyun?  → normal transformer, PIV aadha, TUF 0.812",
    "Q5. Bridge ka nuksaan?  → 2 diode drop (~1.4 V), low voltage supply me loss zyada"], 30, size=31)

im, d, m, y = base(W, H, None)
d.text((m, 330), "Full theory PDF → description link", font=font(72, "Bold"), fill=FG)
d.text((m, 460), "Next: Exp-14  Transistor CE Characteristics", font=font(52, "Medium"), fill=ACC)
d.text((m, 560), "Roz naye lab practicals — subscribe kar lo", font=font(42, "Medium"), fill=MUT)
scenes.append([(im, 7)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 560), "Same 12 V", font=font(104, "Bold"), fill=FG)
d.text((m, 690), "transformer,", font=font(96, "Bold"), fill=FG)
d.text((m, 830), f"DC {HW_VDC} → {VDC[K]} V", font=font(96, "Bold"), fill=ACC)
d.text((m, 1000), "Bridge rectifier, 60 sec", font=font(56, "Medium"), fill=FG)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Formula", True)
d.text((SW // 2, 540), "Vdc = 2Vm / π", font=font(84, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 690), "Vrms = Vm / √2", font=font(76, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 840), "γ = 0.482", font=font(84, "Bold"), fill=BLUE, anchor="mm")
d.text((SW // 2, 990), "η(max) = 81.2 %", font=font(70, "Medium"), fill=MUT, anchor="mm")
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Circuit", True)
yy = paste(im, f"{OUT}/circuit_short.png", 30, 420, 1020)
bullets(d, ["!+ half: D1 + D4,  − half: D2 + D3", "Do cathode milein = (+) output"], m, yy + 40, SW - 2 * m, size=46)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Readings (RL = 1 kΩ)", True)
SROWS = [["Vm out", f"{VMO[K]:.1f} V", f"{VMO_F[K]:.1f} V"], ["Vdc", f"{VDC[K]:.2f} V", f"{VDC_F[K]:.2f} V"],
         ["Vac", f"{VAC[K]:.2f} V", f"{VAC_F[K]:.3f} V"], ["γ", f"{RIP[K]:.3f}", f"{RIP_F[K]:.4f}"]]
table(d, 60, 380, SW - 120, ["", "No filter", "470 µF"], SROWS, "Sample readings, 12 V transformer", size=46, rowh=110)
short.append([(im, 10)])

im, d, m, y = base(SW, SH, "Waveform", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 360, 1040)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 540), "Ripple factor", font=font(64, "Medium"), fill=FG)
d.text((m, 630), f"γ ≈ {RIP[K]}", font=font(110, "Bold"), fill=ACC)
d.text((m, 820), "Efficiency", font=font(64, "Medium"), fill=FG)
d.text((m, 910), f"η ≈ {ETA} %", font=font(110, "Bold"), fill=ACC)
d.text((m, 1100), f"C ke saath γ ≈ {RIP_F[K]}", font=font(80, "Bold"), fill=(80, 220, 140))
short.append([(im, 7)])

im, d, m, y = base(SW, SH, "Viva me pucha jaata hai", True)
d.text((m, 600), "Bridge me har", font=font(70, "Bold"), fill=ACC)
d.text((m, 690), "diode ka PIV?", font=font(70, "Bold"), fill=ACC)
bullets(d, ["Sirf Vm — centre-tap rectifier me 2Vm hota hai."], m, 840, SW - 2 * m, size=52)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: Transistor CE", font=font(52, "Medium"), fill=MUT)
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
if not os.environ.get("ONLY_SHORT"): render(scenes, "Exp13_Bridge_long", LONG)
if not os.environ.get("ONLY_LONG"): render(short, "Exp13_Bridge_short", SHORT)
