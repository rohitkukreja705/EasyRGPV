import os, subprocess, sys
from PIL import Image, ImageDraw
from common import (font, circuit, graph, VBE_PTS, IB_IN, VCE_IN, VCE_PTS, IC_OUT, IB_OUT, RI, RO, BDC, BAC, ALPHA, VKNEE, SHIFT_MV, RB, RC)

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "RGPV BT-104 LAB  •  EXPERIMENT 14  •  TRANSISTOR CE CHARACTERISTICS"

circuit(f"{OUT}/circuit_dark.png")
circuit(f"{OUT}/circuit_short.png", label=False)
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
    d.text((m, 40 if not vertical else 120), TAG if not vertical else "RGPV LAB • EXP 14", font=font(26 if not vertical else 34), fill=MUT)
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

def fmt_ib(x): return "—" if x is None else f"{x:.1f}"
i68, i70 = VBE_PTS.index(0.68), VBE_PTS.index(0.70)
k4, k6, k10 = VCE_PTS.index(4), VCE_PTS.index(6), VCE_PTS.index(10)

# 1 title
im, d, m, y = base(W, H, None)
d.text((m, 280), "Transistor CE Characteristics", font=font(92, "Bold"), fill=FG)
d.text((m, 420), "Basic Electrical & Electronics Lab  •  Experiment 14", font=font(46, "Medium"), fill=ACC)
d.text((m, 510), "Input & output curves, β, input/output resistance — NPN BC547", font=font(40, "Medium"), fill=MUT)
d.text((m, 900), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: NPN transistor ki common-emitter configuration me input (IB–VBE) aur output (IC–VCE) characteristics plot karna; ri, ro aur β nikaalna",
    "Transistor BC547 (NPN)  •  RB = 47 kΩ, RC = 470 Ω",
    "Dual DC supply: VBB 0–12 V, VCC 0–15 V",
    "DC microammeter (0–200 µA), milliammeter (0–10 mA / 0–20 mA)",
    "Voltmeters: 0–1 V (VBE), 0–20 V (VCE)  •  breadboard, wires"], 24, size=35)

reveal("Theory", [
    "!CE: emitter input aur output dono ka common terminal; input B–E, output C–E",
    "Active region ke liye: B–E junction forward, C–B junction reverse",
    "!Input characteristic: IB vs VBE, VCE constant — diode jaisa curve, ~0.6 V pe cut-in",
    "Output characteristic: IC vs VCE, IB constant — 3 regions: saturation, active, cut-off",
    "!β = IC / IB (current gain)  •  α = β / (1 + β)  •  IE = IB + IC",
    "ri = ΔVBE / ΔIB (VCE const)  •  ro = ΔVCE / ΔIC (IB const)"], 34, size=34)

def circ_steps():
    steps = []
    notes = ["Base side: VBB → RB → µA meter → base;  VBE voltmeter B–E ke across",
             "Collector side: VCC → RC → mA meter → collector;  VCE voltmeter C–E ke across",
             "!Emitter dono supplies ke (−) se — isliye 'common emitter'. BC547: flat side saamne, pins C–B–E"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Circuit Diagram")
        yy = paste(im, f"{OUT}/circuit_dark.png", 280, 180, 1360)
        bullets(d, notes[:k], m, yy + 6, W - 2 * m, size=32, gap=6)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
circ_steps()

reveal("Procedure", [
    "Input: VCC se VCE = 0 V set karo (C–E short), VBB dheere badhao, har VBE pe IB note karo",
    "Phir VCE = 5 V fix karke same VBE values pe IB — VCE har reading pe check karte raho",
    "!Output: VBB se IB = 10 µA set karo, VCC badhakar VCE 0.05 se 10 V tak IC note karo",
    "IB = 20 µA aur 30 µA ke liye repeat — IB beech me badal jaaye to dobara set karo",
    "Graph plot karo, slope se ri, ro aur β nikaalo"], 30, size=34)

im, d, m, y = base(W, H, "Observation Tables (sample readings)")
LW = 780
d.text((m, y - 10), "Input: IB (µA)", font=font(32, "Bold"), fill=BLUE)
table(d, m, y + 30, LW, ["VBE (V)", "VCE = 0 V", "VCE = 5 V"],
      [[f"{v:.2f}", fmt_ib(IB_IN[0.0][j]), fmt_ib(IB_IN[5.0][j])] for j, v in enumerate(VBE_PTS)], None, size=27, rowh=58)
RX = m + LW + 60
d.text((RX, y - 10), "Output: IC (mA)", font=font(32, "Bold"), fill=BLUE)
table(d, RX, y + 30, W - m - RX, ["VCE (V)"] + [f"IB = {b} µA" for b in IB_OUT],
      [[f"{v:g}"] + [f"{IC_OUT[b][j]:.2f}" for b in IB_OUT] for j, v in enumerate(VCE_PTS)], None, size=27, rowh=58)
d.text((m, 1030), "— = IB 150 µA se upar, reading nahi li.  Apni file me apni readings likhna.", font=font(26, "Medium"), fill=MUT)
scenes.append([(im, 30)])

im, d, m, y = base(W, H, "Characteristic Curves")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

reveal("Calculation & Result", [
    f"ri = ΔVBE / ΔIB = (0.70 − 0.68) / ({IB_IN[5.0][i70]} − {IB_IN[5.0][i68]}) µA = {RI} Ω  (VCE = 5 V)",
    f"ro = ΔVCE / ΔIC = (10 − 4) / ({IC_OUT[20][k10]} − {IC_OUT[20][k4]}) mA = {RO} kΩ  (IB = 20 µA)",
    f"βdc = IC / IB = {IC_OUT[20][k6]} mA / 20 µA = {BDC}  (VCE = 6 V)",
    f"βac = ΔIC / ΔIB = ({IC_OUT[30][k6]} − {IC_OUT[10][k6]}) mA / 20 µA = {BAC}",
    f"α = β / (1 + β) = {ALPHA}",
    f"!Result: ri ≈ {RI} Ω (low), ro ≈ {RO} kΩ (high), β ≈ {BDC:.0f} — saturation VCE < {VKNEE} V"], 32, size=32)

reveal("Precautions & Common Mistakes", [
    "Pin identification datasheet se — BC547 me flat side saamne: C, B, E",
    "Meters ki polarity aur range: base me µA, collector me mA",
    "!Galti: RB lagaye bina VBB seedha base pe — IB bahut zyada, transistor garam/kharab",
    "!Galti: output readings ke beech IB drift ho gaya — har VCE pe IB dobara check karo",
    "!Galti: input readings ke time VCE constant nahi rakha — curve galat shift hoga",
    f"IC × VCE < 500 mW (BC547) — yahan max ~{max(IC_OUT[30]) * 10:.0f} mW"], 28, size=33)

reveal("Viva Questions", [
    "Q1. CE ko sabse zyada kyun use karte hain?  → current aur voltage dono gain, aur 180° phase shift",
    f"Q2. VCE = 0 wala input curve left kyun?  → C–B junction bhi forward, extra IB (~{SHIFT_MV} mV shift); VCE badhe to curve right (Early effect)",
    "Q3. Active region me IC lagbhag flat kyun?  → IC sirf IB pe depend (β IB); thoda slope Early effect",
    "Q4. Saturation kya hai?  → dono junction forward, VCE ≈ 0.2 V, transistor switch ON",
    "Q5. α aur β ka relation?  → β = α / (1 − α);  α < 1, β >> 1"], 30, size=31)

im, d, m, y = base(W, H, None)
d.text((m, 330), "Full theory PDF → description link", font=font(72, "Bold"), fill=FG)
d.text((m, 460), "Next: Exp-15  Logic Gates Verification", font=font(52, "Medium"), fill=ACC)
d.text((m, 560), "Roz naye lab practicals — subscribe kar lo", font=font(42, "Medium"), fill=MUT)
scenes.append([(im, 7)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 560), "Base me 20 µA,", font=font(96, "Bold"), fill=FG)
d.text((m, 690), "collector me", font=font(96, "Bold"), fill=FG)
d.text((m, 830), f"{IC_OUT[20][k6]} mA!", font=font(120, "Bold"), fill=ACC)
d.text((m, 1000), "Transistor CE curves, 60 sec", font=font(56, "Medium"), fill=FG)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Formula", True)
d.text((SW // 2, 540), "β = IC / IB", font=font(84, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 690), "ri = ΔVBE / ΔIB", font=font(72, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 840), "ro = ΔVCE / ΔIC", font=font(72, "Bold"), fill=BLUE, anchor="mm")
d.text((SW // 2, 990), "α = β / (1 + β)", font=font(66, "Medium"), fill=MUT, anchor="mm")
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Circuit", True)
yy = paste(im, f"{OUT}/circuit_short.png", 30, 420, 1020)
bullets(d, ["!Base me µA, collector me mA", "Emitter dono side common"], m, yy + 40, SW - 2 * m, size=46)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Readings (VCE = 6 V)", True)
SROWS = [[f"{b} µA", f"{IC_OUT[b][k6]:.2f} mA", f"{IC_OUT[b][k6] / (b * 1e-3):.0f}"] for b in IB_OUT]
table(d, 60, 380, SW - 120, ["IB", "IC", "β = IC/IB"], SROWS, "Sample readings, BC547", size=50, rowh=120)
short.append([(im, 10)])

im, d, m, y = base(SW, SH, "Curves", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 330, 1040)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 540), "Current gain", font=font(64, "Medium"), fill=FG)
d.text((m, 630), f"β ≈ {BDC:.0f}", font=font(110, "Bold"), fill=ACC)
d.text((m, 820), "Input resistance", font=font(64, "Medium"), fill=FG)
d.text((m, 910), f"ri ≈ {RI} Ω", font=font(110, "Bold"), fill=ACC)
d.text((m, 1100), f"ro ≈ {RO} kΩ", font=font(80, "Bold"), fill=(80, 220, 140))
short.append([(im, 7)])

im, d, m, y = base(SW, SH, "Viva me pucha jaata hai", True)
d.text((m, 600), "Saturation me", font=font(70, "Bold"), fill=ACC)
d.text((m, 690), "VCE kitna?", font=font(70, "Bold"), fill=ACC)
bullets(d, ["Lagbhag 0.2 V — dono junction forward, transistor switch ON."], m, 840, SW - 2 * m, size=52)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: Logic Gates", font=font(52, "Medium"), fill=MUT)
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
if not os.environ.get("ONLY_SHORT"): render(scenes, "Exp14_Transistor_CE_long", LONG)
if not os.environ.get("ONLY_LONG"): render(short, "Exp14_Transistor_CE_short", SHORT)
