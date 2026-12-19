import os, subprocess, sys
from PIL import Image, ImageDraw
from common import *

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "BASIC CIRCUITS  •  06  •  OP-AMP INVERTING & NON-INVERTING AMPLIFIER"
STAG = "BASIC CIRCUITS • 06"
NAME = "Ckt06_OpAmp_Amplifier"

circuit(f"{OUT}/circuit_dark.png")
circuit(f"{OUT}/circuit_short.png", label=False)
from PIL import Image as _I
_a = _I.open(f"{OUT}/circuit_short.png"); _a.crop((0, 60, 540, 620)).save(f"{OUT}/circuit_short_a.png"); _a.crop((560, 60, 1100, 620)).save(f"{OUT}/circuit_short_b.png")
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
    d.text((m, 40 if not vertical else 120), TAG if not vertical else STAG, font=font(26 if not vertical else 34), fill=MUT)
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

RED = (255, 107, 107); GRN = (80, 220, 140)

def vpp(x): return f"{x:.2f} Vpp"

# 1 title
im, d, m, y = base(W, H, None)
d.text((m, 220), "Op-Amp Amplifier", font=font(104, "Bold"), fill=FG)
d.text((m, 345), "Inverting vs Non-inverting", font=font(72, "Bold"), fill=FG)
d.text((m, 470), "Basic Circuits  •  Part 06", font=font(46, "Medium"), fill=ACC)
d.text((m, 555), "Wahi 10k aur 47k — ek circuit 4.7 deta hai, doosra 5.7. Kyun?", font=font(36, "Medium"), fill=MUT)
paste(im, f"{OUT}/circuit_short.png", 900, 600, 960)
d.text((m, 960), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: 741 se inverting aur non-inverting amplifier banana; 1 kHz sine pe gain aur phase CRO se naapna; theory se milana",
    "uA741 IC, ±12 V dual supply (DC regulated), breadboard, wires",
    "Rin = R1 = 10 kΩ, Rf = 47 kΩ (¼ W, 5 %)",
    "Function generator (1 kHz sine, 0.5–5 Vpp)",
    "Dual-channel CRO (CH1 input, CH2 output), digital multimeter"], 26, size=32)

def th_extra(im, d, m, y):
    d.rounded_rectangle([1180, y + 10, 1850, y + 520], 24, outline=ACC, width=3)
    d.text((1515, y + 60), "Golden rules (feedback ke saath)", font=font(28, "Bold"), fill=BLUE, anchor="mm")
    d.text((1515, y + 115), "V+ = V−   •   I(in) ≈ 0", font=font(32, "Bold"), fill=FG, anchor="mm")
    d.text((1515, y + 200), "Inverting:  Av = − Rf / Rin", font=font(36, "Bold"), fill=RED, anchor="mm")
    d.text((1515, y + 255), "= − 47k / 10k = − 4.7", font=font(34, "Bold"), fill=RED, anchor="mm")
    d.text((1515, y + 345), "Non-inv:  Av = 1 + Rf / R1", font=font(36, "Bold"), fill=BLUE, anchor="mm")
    d.text((1515, y + 400), "= 1 + 4.7 = 5.7", font=font(34, "Bold"), fill=BLUE, anchor="mm")
    d.text((1515, y + 475), "Clipping: ±10.5 V (21 Vpp)", font=font(30, "Bold"), fill=ACC, anchor="mm")

reveal("Theory", [
    "!Op-amp ka open-loop gain ~2 lakh — itna zyada ki bina feedback seedha saturate. Rf feedback gain ko resistors ke haath me de deta hai",
    "Inverting: input Rin se pin 2 (−) pe, pin 3 GND. V− bhi ≈ 0 V = virtual ground",
    "Rin me current = Vin/Rin; op-amp me nahi jaata, poora Rf se → Vout = −(Rf/Rin) Vin, 180° ulta",
    "Non-inverting: input seedha pin 3 (+) pe. Rf–R1 divider output ka 1/5.7 hissa pin 2 pe laata hai",
    "V− = V+ = Vin → Vout = (1 + Rf/R1) Vin, same phase; gain kabhi 1 se kam nahi",
    "!Output ±12 V supply se bahar nahi ja sakta: ~±10.5 V pe top flat = clipping"], 52, extra=th_extra, size=29)

def circ_steps():
    steps = []
    notes = ["!A: Vin → Rin 10k → pin 2;  Rf 47k pin 6 se pin 2;  pin 3 GND",
             "B: Vin → pin 3;  R1 10k pin 2 se GND;  Rf 47k pin 6 se pin 2",
             "Dono me pin 7 → +12 V, pin 4 → −12 V, supply ka 0 V = common GND;  CRO CH1 Vin, CH2 pin 6"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Circuit Diagram")
        yy = paste(im, f"{OUT}/circuit_dark.png", 420, 160, 1080)
        bullets(d, notes[:k], m, yy + 2, W - 2 * m, size=29, gap=2)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
circ_steps()

reveal("Procedure", [
    f"DMM se resistors naapo: Rin {RIN_M / 1e3:.2f}k, R1 {R1_M / 1e3:.2f}k, Rf {RF_M / 1e3:.1f}k",
    "±12 V supply OFF rakh ke circuit A banao; pin 4 pe −12 V aur pin 7 pe +12 V dobara check karo",
    "Function generator: 1 kHz sine, 1 Vpp; CRO dono channel DC coupling, same V/div pehle",
    "Vout (pp) aur phase note karo; Vin 0.5 se 5 Vpp tak badhao, har baar Vout likho",
    "!Wahi steps circuit B pe; jahan sine ka top flat dikhe, wahan clipping mark karo"], 34, size=31)

def obs():
    im, d, m, y = base(W, H, "Observation Table (sample readings, 1 kHz)")
    rows = []
    for q in TAB:
        rows.append([vpp(q["vin"]), vpp(q["vi"]) + (" *" if q["ci"] else ""), f"{q['gi']:.2f}",
                     vpp(q["vn"]) + (" *" if q["cn"] else ""), f"{q['gn']:.2f}"])
    yy = table(d, m, y - 10, W - 2 * m, ["Vin", "Vout (Inverting)", "|Av| inv", "Vout (Non-inv)", "Av non-inv"], rows, None, size=31, rowh=64)
    d.text((m, yy + 22), "* = clipped (sine ka top flat) — 21 Vpp se upar output nahi jaata", font=font(30, "Medium"), fill=MUT)
    d.text((m, yy + 80), "Phase: Inverting output 180° ulta  •  Non-inverting output same phase", font=font(32, "Bold"), fill=ACC)
    d.text((m, yy + 135), f"Theory: 4.7 aur 5.7  •  DMM values se: {GI_M:.2f} aur {GN_M:.2f}", font=font(32, "Bold"), fill=GRN)
    scenes.append([(im, 30)])
obs()

im, d, m, y = base(W, H, "Graph: CRO waveform  +  Vout vs Vin")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

reveal("Calculation & Result", [
    f"Inverting: Av = −Rf/Rin = −46.7k / 9.96k = {-GI_M:.2f}  (nominal −4.7);  1 Vpp → {ROW1['vi']:.2f} Vpp ✓",
    f"Non-inv: Av = 1 + 46.7k / 9.93k = {GN_M:.2f}  (nominal 5.7);  1 Vpp → {ROW1['vn']:.2f} Vpp ✓",
    f"Virtual ground check: Vin peak 0.5 V → I = 0.5/10k = {I_IN_PK * 1e6:.0f} µA → Vout = −50 µA × 47k = {VOUT_PK_IDEAL:.2f} V peak",
    f"Clipping shuru: 21 / {GI_M:.2f} = {VIN_CLIP_I:.2f} Vpp (inv),  21 / {GN_M:.2f} = {VIN_CLIP_N:.2f} Vpp (non-inv)",
    f"Bandwidth: dono ka noise gain 5.7 → 1 MHz / 5.7 = {BW / 1e3:.0f} kHz",
    "!Result: gain sirf resistors se set hua (4.69, 5.70); inverting 180° ulta, non-inverting same phase; 21 Vpp pe clipping"], 48, size=29)

reveal("Precautions & Common Mistakes", [
    "!Galti: −12 V lagana bhool gaye — sine ka neeche wala aadha kat jaata hai; pin 4 pe −12 V zaroori",
    "Galti: non-inverting gain Rf/R1 = 4.7 likh diya — sahi 1 + Rf/R1 = 5.7",
    "Galti: input itna bada ki output 21 Vpp cross kare — top flat; gain galat lagta hai, Vin kam karo",
    f"Galti: 10k internal resistance wala source inverting me lagaya — Rin 20k ban gaya, gain {G_RS10K:.2f} reh gaya",
    f"Galti: 10 V peak sine 20 kHz pe — slew rate 0.5 V/µs; sahi shape sirf ~{FPBW_10 / 1e3:.0f} kHz tak"], 38, size=30)

reveal("Viva Questions", [
    "Q1. Virtual ground kya hai?  → inverting me V− ≈ 0 V hota hai, par GND se juda nahi; current andar nahi jaata",
    "Q2. Non-inverting ka gain 1 se kam ho sakta hai?  → nahi, minimum 1 (Rf = 0 → voltage follower)",
    "Q3. Input impedance?  → inverting = Rin (10k);  non-inverting = bahut zyada (MΩ se upar)",
    "Q4. Inverting gain 0.5 chahiye?  → Rf = 5k, Rin = 10k (attenuator); non-inverting me possible nahi",
    f"Q5. Bandwidth kaise nikalein?  → GBW / (1 + Rf/Rin) = 1 MHz / 5.7 ≈ {BW / 1e3:.0f} kHz"], 30, size=29)

im, d, m, y = base(W, H, None)
d.text((m, 250), "Full theory PDF → description link", font=font(66, "Bold"), fill=FG)
d.text((m, 370), "Agla video: H-Bridge Motor Driver", font=font(56, "Bold"), fill=ACC)
d.text((m, 450), "4 switch se DC motor aage-peeche: direction control", font=font(40, "Medium"), fill=FG)
d.text((m, 515), "Link screen pe hai →", font=font(40, "Medium"), fill=BLUE)
d.rounded_rectangle([1220, 640, 1820, 1000], 28, outline=MUT, width=3)
d.text((1520, 820), "Subscribe", font=font(64, "Bold"), fill=(255, 80, 80), anchor="mm")
scenes.append([(im, 9)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 440), "Same resistors,", font=font(100, "Bold"), fill=FG)
d.text((m, 570), "alag gain!", font=font(110, "Bold"), fill=ACC)
d.text((m, 730), "741 op-amp amplifier", font=font(62, "Medium"), fill=FG)
paste(im, f"{OUT}/circuit_short.png", 30, 900, 1020)
d.text((m, 1760), "4.7 ya 5.7?", font=font(70, "Bold"), fill=RED)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Formula", True)
d.text((SW // 2, 470), "Inverting", font=font(70, "Bold"), fill=RED, anchor="mm")
d.text((SW // 2, 590), "Av = − Rf / Rin", font=font(90, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 710), "= − 47k / 10k = − 4.7", font=font(64, "Bold"), fill=RED, anchor="mm")
d.text((SW // 2, 900), "Non-inverting", font=font(70, "Bold"), fill=BLUE, anchor="mm")
d.text((SW // 2, 1020), "Av = 1 + Rf / R1", font=font(90, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 1140), "= 1 + 4.7 = 5.7", font=font(64, "Bold"), fill=BLUE, anchor="mm")
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Circuit", True)
paste(im, f"{OUT}/circuit_short_a.png", 180, 330, 720)
paste(im, f"{OUT}/circuit_short_b.png", 180, 1080, 720)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Readings (1 kHz)", True)
table(d, 40, 380, SW - 80, ["Vin", "Inv", "Non-inv"],
      [[f"{q['vin']:g} V", f"{q['vi']:.2f}" + ("*" if q["ci"] else ""), f"{q['vn']:.2f}" + ("*" if q["cn"] else "")] for q in TAB[1:]],
      "Vpp, sample readings  • * clipped", size=46, rowh=120)
d.text((m, 1180), "21 Vpp pe top flat!", font=font(70, "Bold"), fill=ACC)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "CRO Graph", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 330, 1040)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 520), "1 Vpp input", font=font(62, "Medium"), fill=FG)
d.text((m, 610), f"{ROW1['vi']:.2f} Vpp", font=font(120, "Bold"), fill=RED)
d.text((m, 760), "inverting, 180° ulta", font=font(56, "Bold"), fill=RED)
d.text((m, 880), f"{ROW1['vn']:.2f} Vpp", font=font(120, "Bold"), fill=BLUE)
d.text((m, 1030), "non-inverting, same phase", font=font(56, "Bold"), fill=BLUE)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Viva me pucha jaata hai", True)
d.text((m, 600), "Gain 0.5 chahiye.", font=font(80, "Bold"), fill=ACC)
d.text((m, 700), "Kaunsa circuit?", font=font(80, "Bold"), fill=ACC)
bullets(d, ["Inverting: Rf = 5k, Rin = 10k. Non-inverting ka gain kabhi 1 se kam nahi hota."], m, 860, SW - 2 * m, size=50)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: H-Bridge Motor Driver", font=font(52, "Medium"), fill=MUT)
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
if not os.environ.get("ONLY_SHORT"): render(scenes, f"{NAME}_long", LONG)
if not os.environ.get("ONLY_LONG"): render(short, f"{NAME}_short", SHORT)
