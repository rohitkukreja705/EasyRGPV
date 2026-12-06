import os, subprocess, sys
from PIL import Image, ImageDraw
from common import (font, circuit, graph, RLS, VM_CRO, VMO, VDC, VAC, RIP, VDC_F, VAC_F, VPP_F, RIP_F, K, VDC_TH, VRMS_K, ETA,
                    RIP_TH_F, VPP_TH_F, VMO_F)

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "RGPV BT-104 LAB  •  EXPERIMENT 12  •  HALF-WAVE RECTIFIER"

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
    d.text((m, 40 if not vertical else 120), TAG if not vertical else "RGPV LAB • EXP 12", font=font(26 if not vertical else 34), fill=MUT)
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
d.text((m, 280), "Half-Wave Rectifier", font=font(100, "Bold"), fill=FG)
d.text((m, 420), "Basic Electrical & Electronics Lab  •  Experiment 12", font=font(46, "Medium"), fill=ACC)
d.text((m, 510), "Vdc, ripple factor, efficiency — without & with capacitor filter", font=font(40, "Medium"), fill=MUT)
d.text((m, 900), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: Half-wave rectifier banakar input/output waveform dekhna; Vdc, ripple factor aur efficiency nikaalna — bina filter aur capacitor filter ke saath",
    "Step-down transformer 230 V / 12 V, 50 Hz  •  diode 1N4007",
    "Load resistors 470 Ω, 1 kΩ, 2.2 kΩ, 4.7 kΩ  •  capacitor 470 µF / 35 V",
    "CRO (dual trace)  •  DC voltmeter  •  true-RMS AC voltmeter (DMM)",
    "Breadboard, connecting wires"], 24, size=35)

reveal("Theory", [
    "!Positive half cycle: anode +, diode ON → current load me, Vo ≈ Vs − 0.7 V",
    "Negative half cycle: diode reverse, OFF → Vo = 0",
    "!Vdc = Vm / π ≈ 0.318 Vm   •   Vrms = Vm / 2",
    "!Ripple factor γ = Vac / Vdc = √((Vrms/Vdc)² − 1) = 1.21",
    "Efficiency η = Pdc / Pac = 40.6 % (max)  •  PIV = Vm",
    "Capacitor filter: peak tak charge, phir RL se dheere discharge → γ = 1 / (2√3 f RL C)"], 34, size=34)

def circ_steps():
    steps = []
    notes = ["Transformer secondary → diode (anode) → load RL; diode ka band wala sira load ki taraf",
             "CRO + DC voltmeter + AC voltmeter teeno RL ke across",
             "!Filter test: 470 µF RL ke parallel — + terminal diode ke cathode wali line pe"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Circuit Diagram")
        yy = paste(im, f"{OUT}/circuit_dark.png", 280, 180, 1360)
        bullets(d, notes[:k], m, yy + 6, W - 2 * m, size=32, gap=6)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
circ_steps()

reveal("Procedure", [
    "Circuit jodo (pehle bina capacitor); transformer ka primary mains se — dhyan se",
    "CRO pe input aur output dono waveform dekho; output peak Vm note karo",
    "!DC voltmeter se Vdc, AC voltmeter (AC mode) se ripple Vac padho",
    "RL = 470 Ω, 1 kΩ, 2.2 kΩ, 4.7 kΩ har ek ke liye repeat karo",
    "Supply OFF; 470 µF parallel lagao (polarity dekh ke) aur same readings + ripple p-p"], 28, size=35)

im, d, m, y = base(W, H, "Observation Table (sample readings)")
d.text((m, y - 6), f"Without filter  (secondary peak on CRO = {VM_CRO} V)", font=font(32, "Bold"), fill=BLUE)
cols = ["RL (Ω)", "Vm out (V)", "Vdc (V)", "Vac (V)", "γ = Vac/Vdc"]
ya = table(d, m, y + 36, W - 2 * m, cols, [[str(r), f"{a:.1f}", f"{b:.2f}", f"{c:.2f}", f"{g:.2f}"] for r, a, b, c, g in zip(RLS, VMO, VDC, VAC, RIP)],
           None, size=30, rowh=54)
d.text((m, ya + 18), "With filter  (C = 470 µF)", font=font(32, "Bold"), fill=BLUE)
cols2 = ["RL (Ω)", "Vdc (V)", "Vac (V)", "Ripple p-p (V)", "γ = Vac/Vdc"]
yb = table(d, m, ya + 60, W - 2 * m, cols2, [[str(r), f"{a:.2f}", f"{b:.3f}", f"{c:.2f}", f"{g:.4f}"] for r, a, b, c, g in zip(RLS, VDC_F, VAC_F, VPP_F, RIP_F)],
           None, size=30, rowh=54)
d.text((m, yb + 16), f"Bina filter γ ≈ {RIP[K]} (load se farak nahi). Capacitor lagate hi Vdc {VDC[K]} → {VDC_F[K]} V, γ 100 guna kam", font=font(30, "Bold"), fill=(80, 220, 140))
scenes.append([(im, 28)])

im, d, m, y = base(W, H, "Waveforms (CRO)")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

reveal("Calculation & Result  (RL = 1 kΩ)", [
    f"Vdc (theory) = Vm / π = {VMO[K]} / π = {VDC_TH} V;  measured {VDC[K]} V",
    f"γ = Vac / Vdc = {VAC[K]} / {VDC[K]} = {RIP[K]}  (theory 1.21)",
    f"Vrms = √(Vdc² + Vac²) = {VRMS_K} V  →  η = (Vdc / Vrms)² = {ETA} %  (max 40.6 %)",
    f"With C: γ = 1 / (2√3 · 50 · 1000 · 470µ) = {RIP_TH_F};  measured {RIP_F[K]}",
    f"Ripple p-p ≈ Idc / (f C) = {VPP_TH_F} V;  CRO pe {VPP_F[K]} V",
    "!Result: HWR ka γ ≈ 1.2, η ≈ 40 % — capacitor se ripple bahut kam"], 32, size=33)

reveal("Precautions & Common Mistakes", [
    "Transformer primary 230 V — connections OFF karke hi badlo",
    "Electrolytic capacitor ki polarity sahi; voltage rating > peak (35 V)",
    "!Galti: CRO ke dono channel ki ground alag points pe — short circuit!",
    "!Galti: AC voltmeter seedha 'Vrms' samajhna — AC mode sirf ripple (Vac) padhta hai",
    "!Galti: diode ulta — output negative half aayega, Vdc minus me",
    "Ripple factor ke liye Vdc aur Vac same load pe, ek saath padho"], 28, size=34)

reveal("Viva Questions", [
    f"Q1. Rectifier kya hai?  → AC ko pulsating DC me badalne wala circuit",
    f"Q2. HWR ka PIV?  → Vm (bina filter); capacitor ke saath ~2Vm",
    "Q3. HWR ki ripple frequency?  → 50 Hz (input jitni); FWR me 100 Hz",
    "Q4. Efficiency sirf 40.6 % kyun?  → aadha cycle bekaar, aur output me bahut AC",
    "Q5. Transformer utilisation factor (HWR)?  → 0.287 — secondary me DC current core ko saturate karta hai"], 30, size=31)

im, d, m, y = base(W, H, None)
d.text((m, 330), "Full theory PDF → description link", font=font(72, "Bold"), fill=FG)
d.text((m, 460), "Next: Exp-13  Full-Wave Bridge Rectifier", font=font(52, "Medium"), fill=ACC)
d.text((m, 560), "Roz naye lab practicals — subscribe kar lo", font=font(42, "Medium"), fill=MUT)
scenes.append([(im, 7)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 560), "12 V AC ka", font=font(104, "Bold"), fill=FG)
d.text((m, 690), "DC sirf", font=font(104, "Bold"), fill=FG)
d.text((m, 830), f"{VDC[K]} V?!", font=font(120, "Bold"), fill=ACC)
d.text((m, 1000), "Half-wave rectifier, 60 sec", font=font(56, "Medium"), fill=FG)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Formula", True)
d.text((SW // 2, 540), "Vdc = Vm / π", font=font(84, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 690), "Vrms = Vm / 2", font=font(76, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 840), "γ = 1.21", font=font(84, "Bold"), fill=BLUE, anchor="mm")
d.text((SW // 2, 990), "η(max) = 40.6 %", font=font(70, "Medium"), fill=MUT, anchor="mm")
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Circuit", True)
yy = paste(im, f"{OUT}/circuit_short.png", 30, 420, 1020)
bullets(d, ["!Diode ka band load ki taraf", "Filter: 470 µF RL ke parallel"], m, yy + 40, SW - 2 * m, size=46)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Readings (RL = 1 kΩ)", True)
SROWS = [["Vm out", f"{VMO[K]:.1f} V", f"{VMO_F[K]:.1f} V"], ["Vdc", f"{VDC[K]:.2f} V", f"{VDC_F[K]:.2f} V"],
         ["Vac", f"{VAC[K]:.2f} V", f"{VAC_F[K]:.3f} V"], ["γ", f"{RIP[K]:.2f}", f"{RIP_F[K]:.4f}"]]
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
d.text((m, 600), "HWR ki ripple", font=font(70, "Bold"), fill=ACC)
d.text((m, 690), "frequency?", font=font(70, "Bold"), fill=ACC)
bullets(d, ["50 Hz — har cycle me ek hi pulse. Full-wave me 100 Hz."], m, 840, SW - 2 * m, size=52)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: Bridge Rectifier", font=font(52, "Medium"), fill=MUT)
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
if not os.environ.get("ONLY_SHORT"): render(scenes, "Exp12_Half_Wave_long", LONG)
if not os.environ.get("ONLY_LONG"): render(short, "Exp12_Half_Wave_short", SHORT)
