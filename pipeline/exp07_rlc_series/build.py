import os, subprocess, sys
from PIL import Image, ImageDraw
from common import (font, circuit, graph, phasor, CS, V_M, I_M, VR_M, VL_M, VC_M, W_M, Z_M, PF_M, KIND, N, K, KR,
                    E_V, E_I, E_VR, E_VL, E_VC, E_W, E_Z, E_PF, E_PHI, E_R, E_RT, E_r, E_ZCOIL, E_XL, E_L, E_XC, E_C, E_SUM, T_Z, T_PF, C_RES)

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "RGPV BT-104 LAB  •  EXPERIMENT 7  •  R-L-C SERIES AC CIRCUIT"

circuit(f"{OUT}/circuit_dark.png")
graph(f"{OUT}/graph_dark.png", dark=True)
graph(f"{OUT}/graph_dark_v.png", dark=True, size=(6.6, 7.4))
phasor(f"{OUT}/phasor_dark.png", dark=True)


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
    d.text((m, 40 if not vertical else 120), TAG if not vertical else "RGPV LAB • EXP 7", font=font(26 if not vertical else 34), fill=MUT)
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



COLS = ["C (µF)", "V (V)", "I (A)", "VR (V)", "VL (V)", "VC (V)", "W (W)", "Z = V/I (Ω)", "pf = W/VI"]
ROWS = [[f"{CS[k]}", f"{V_M[k]:.1f}", f"{I_M[k]:.3f}", f"{VR_M[k]:.1f}", f"{VL_M[k]:.1f}", f"{VC_M[k]:.1f}", f"{W_M[k]:.1f}",
         f"{Z_M[k]:.1f}", f"{PF_M[k]:.3f} {KIND[k]}"] for k in range(N)]
SCOLS = ["C (µF)", "I (A)", "Z (Ω)", "pf"]
SROWS = [[f"{CS[k]}", f"{I_M[k]:.3f}", f"{Z_M[k]:.1f}", f"{PF_M[k]:.3f} {KIND[k]}"] for k in range(N)]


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
d.text((m, 280), "R-L-C Series AC Circuit", font=font(100, "Bold"), fill=FG)
d.text((m, 420), "Basic Electrical & Electronics Lab  •  Experiment 7", font=font(46, "Medium"), fill=ACC)
d.text((m, 510), "Impedance aur power factor, readings se", font=font(40, "Medium"), fill=MUT)
d.text((m, 900), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: R-L-C series circuit ka impedance Z aur power factor cos φ nikaalna",
    "1-φ variac (0–270 V), output 100 V, 50 Hz",
    "Rheostat R = 100 Ω (2 A)  •  choke coil (L ≈ 0.4 H, apna resistance r)",
    "Capacitor bank 10–50 µF (≥ 250 V AC rating)",
    "MI ammeter (0–1 A)  •  MI voltmeters (0–300 V) × 4  •  wattmeter (UPF, 150 W)"], 22, size=36)

def ph(im, d, m, y): paste(im, f"{OUT}/phasor_dark.png", 1040, 210, 820)
reveal("Theory", [
    "XL = 2πfL,   XC = 1 / (2πfC)",
    "!Z = √[(R + r)² + (XL − XC)²],   I = V / Z",
    "!pf = cos φ = (R + r) / Z = W / (V·I)",
    "XL > XC → lagging,  XC > XL → leading",
    "XL = XC → Z minimum, I maximum, pf = 1",
    "!V = phasor sum: V ≠ VR + VL + VC (seedha jod nahi)"], 30, extra=ph, size=34)

def circ(im, d, m, y): paste(im, f"{OUT}/circuit_dark.png", 990, 260, 900)
reveal("Circuit Diagram", [
    "Variac → wattmeter → ammeter → R → coil → C, sab series me",
    "!Wattmeter: current coil series me, pressure coil supply ke across",
    "Voltmeter V supply ke across",
    "VR, VL, VC: har element ke across alag voltmeter",
    "!Choke coil ka apna resistance r hota hai — pure L nahi"], 22, extra=circ, size=35)

reveal("Procedure", [
    "Step 1: variac ko zero pe rakh ke circuit banao, connections check karao",
    "Step 2: supply ON, variac se V = 100 V set karo",
    "Step 3: capacitor bank pe C = 10 µF rakho; V, I, VR, VL, VC, W note karo",
    "!Step 4: variac zero karke hi C badlo: 15, 20, 25, 30, 40, 50 µF",
    "Step 5: har reading ke liye Z = V/I aur pf = W/(VI) nikaalo"], 26, size=37)

im, d, m, y = base(W, H, "Observation Table (sample readings)")
ty = y + 10; rh = 68
yy = table(d, m, ty, W - 2 * m, COLS, ROWS, "R = 100 Ω rheostat, choke coil (L, r), f = 50 Hz;  VL = coil ke across (r bhi shaamil)", size=28, rowh=rh)
yk = ty + rh * (KR + 1)
d.rectangle([m - 6, yk, W - m + 6, yk + rh], outline=(80, 220, 140), width=5)
d.text((m, yy + 16), f"Hara box: C = 25 µF pe I max, pf ≈ 1 — aur VL, VC dono supply (100 V) se zyada!", font=font(34, "Bold"), fill=(80, 220, 140))
scenes.append([(im, 28)])

im, d, m, y = base(W, H, "Graph: I aur pf vs C")
paste(im, f"{OUT}/graph_dark.png", 120, 215, 1680)
scenes.append([(im, 18)])

reveal("Calculation & Result (C = 40 µF)", [
    f"Z = V / I = {E_V:.1f} / {E_I:.3f} = {E_Z:.1f} Ω   (theory {T_Z:.1f} Ω)",
    f"pf = W / (V·I) = {E_W:.1f} / ({E_V:.1f} × {E_I:.3f}) = {E_PF:.3f} lag,  φ = {E_PHI:.1f}°   (theory {T_PF:.3f})",
    f"R + r = W / I² = {E_RT:.1f} Ω,  R = VR / I = {E_R:.1f} Ω  →  coil r = {E_r:.1f} Ω",
    f"XL = √[(VL/I)² − r²] = {E_XL:.1f} Ω → L = {E_L:.2f} H;   XC = VC / I = {E_XC:.1f} Ω → C = {E_C:.1f} µF",
    f"VR + VL + VC = {E_SUM:.1f} V, par V = {E_V:.1f} V — isliye phasor sum",
    "!Result: Z aur pf readings aur theory dono se match → circuit VERIFIED"], 32, size=32)

reveal("Precautions & Common Mistakes", [
    "Variac hamesha zero se shuru karo; C badalne se pehle supply zero",
    "Capacitor ka voltage rating supply se zyada ho (yahan VC ≈ 143 V tak)",
    "!Galti: VR + VL + VC ko V ke barabar maan lena — ye phasor sum hai",
    "!Galti: wattmeter ka pressure coil series me laga dena",
    "!Galti: choke ko pure inductor maan ke r ignore karna",
    "Supply OFF ke baad capacitor ko discharge karke hi chhuo"], 28, size=34)

reveal("Viva Questions", [
    "Q1. Series RLC ka impedance?  → Z = √[R² + (XL − XC)²]",
    "Q2. Power factor kaise naapte ho?  → cos φ = W / (V·I) = R / Z",
    "Q3. Lagging kab, leading kab?  → XL > XC lagging, XC > XL leading",
    "Q4. XL = XC hone par kya hota hai?  → resonance: Z = R, I max, pf = 1",
    "Q5. VL ya VC supply se zyada kaise?  → dono opposite phase me, ek-doosre ko cancel karte hain"], 30, size=35)

im, d, m, y = base(W, H, None)
d.text((m, 330), "Full theory PDF → description link", font=font(72, "Bold"), fill=FG)
d.text((m, 460), "Next: Exp-8  Single-Phase Transformer", font=font(52, "Medium"), fill=ACC)
d.text((m, 560), "Roz naye lab practicals — subscribe kar lo", font=font(42, "Medium"), fill=MUT)
scenes.append([(im, 7)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 560), "Supply 100 V,", font=font(104, "Bold"), fill=FG)
d.text((m, 700), "coil pe 106 V?", font=font(104, "Bold"), fill=ACC)
d.text((m, 840), "Galat nahi hai!", font=font(104, "Bold"), fill=ACC)
d.text((m, 1010), "R-L-C Series Circuit, 60 sec", font=font(56, "Medium"), fill=FG)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Formula", True)
d.text((SW // 2, 520), "Z = √[R² + (XL − XC)²]", font=font(68, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 680), "I = V / Z", font=font(70, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 800), "pf = R / Z = W / VI", font=font(70, "Bold"), fill=BLUE, anchor="mm")
d.text((SW // 2, 930), "XL > XC → lagging", font=font(60, "Medium"), fill=MUT, anchor="mm")
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Circuit", True)
yy = paste(im, f"{OUT}/circuit_dark.png", 20, 420, 1040)
bullets(d, ["Variac 100 V, 50 Hz", "!R + choke coil + capacitor bank, series", "W, A series me; har element pe voltmeter"], m, yy + 70, SW - 2 * m, size=50)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Readings", True)
ty = 400; rh = 100
table(d, 20, ty, SW - 40, SCOLS, SROWS, "V = 100 V,  Z = V/I,  pf = W/VI", size=36, rowh=rh)
yk = ty + rh * (KR + 1)
d.rectangle([14, yk, SW - 14, yk + rh], outline=(80, 220, 140), width=6)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Graph", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 400, 1040)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 560), "C = 25 µF pe:", font=font(64, "Medium"), fill=FG)
d.text((m, 680), f"VL = {VL_M[KR]:.1f} V", font=font(96, "Bold"), fill=ACC)
d.text((m, 810), f"VC = {VC_M[KR]:.1f} V", font=font(96, "Bold"), fill=BLUE)
d.text((m, 960), "Supply sirf 100 V", font=font(72, "Bold"), fill=FG)
d.text((m, 1080), f"pf = {PF_M[KR]:.3f}", font=font(96, "Bold"), fill=(80, 220, 140))
short.append([(im, 7)])

im, d, m, y = base(SW, SH, "Viva me pucha jaata hai", True)
d.text((m, 600), "VR + VL + VC", font=font(70, "Bold"), fill=ACC)
d.text((m, 690), "= V kyun nahi?", font=font(70, "Bold"), fill=ACC)
bullets(d, ["Kyunki voltages alag phase me hain. Phasor sum lo, seedha jod nahi."], m, 840, SW - 2 * m, size=52)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: Single-Phase Transformer", font=font(52, "Medium"), fill=MUT)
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
if not os.environ.get("ONLY_SHORT"): render(scenes, "Exp07_RLC_Series_long", LONG)
render(short, "Exp07_RLC_Series_short", SHORT)
