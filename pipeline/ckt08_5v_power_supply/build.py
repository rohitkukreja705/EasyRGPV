import os, subprocess, sys
from PIL import Image, ImageDraw
from common import *

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
RED = (255, 107, 107); GRN = (80, 220, 140)
TAG = "BASIC CIRCUITS  •  08  •  5 V REGULATED POWER SUPPLY (7805)"
STAG = "BASIC CIRCUITS • 08"
NAME = "Ckt08_5V_Power_Supply"
VOICE, LANG = "hm_omega", "hi"      # Kokoro fallback only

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
        hl = it.startswith("!"); it = it.lstrip("!")
        c = ACC if hl else color
        d.ellipse([x, y + size // 2 - 7, x + 14, y + size // 2 + 7], fill=c)
        for ln in wrap(d, it, f, maxw - 50):
            d.text((x + 40, y), ln, font=f, fill=c); y += int(size * 1.3)
        y += gap
    return y


def table(d, x, y, W, cols, rows, foot, size=36, rowh=70):
    cw = W / len(cols); f, fb = font(size, "Medium"), font(size, "Bold")
    d.rectangle([x, y, x + W, y + rowh], fill=(32, 44, 64))
    for j, c in enumerate(cols): d.text((x + cw * j + cw / 2, y + rowh / 2), c, font=fb, fill=ACC, anchor="mm")
    for i, r in enumerate(rows):
        yy = y + rowh * (i + 1)
        if i % 2: d.rectangle([x, yy, x + W, yy + rowh], fill=(22, 32, 48))
        for j, v in enumerate(r):
            d.text((x + cw * j + cw / 2, yy + rowh / 2), v, font=fb if j == len(r) - 1 else f, fill=ACC if j == len(r) - 1 else FG, anchor="mm")
    yy = y + rowh * (len(rows) + 1)
    if foot:
        d.text((x + W / 2, yy + 14), foot, font=font(int(size * 0.8), "Medium"), fill=MUT, anchor="mt"); yy += int(size * 1.4)
    return yy


def paste(im, path, x, y, w):
    p = Image.open(path).convert("RGBA"); p = p.resize((w, int(p.height * w / p.width)), Image.LANCZOS)
    im.paste(p, (x, y), p); return y + p.height


W, H = 1920, 1080
scenes = []

def reveal(title, items, total, extra=None, size=40, maxw=None):
    steps = []; per = total / (len(items) + 1)
    for k in range(len(items) + 1):
        im, d, m, y = base(W, H, title)
        if extra: extra(im, d, m, y)
        bullets(d, items[:k], m, y, maxw or (W - 2 * m if not extra else 1060), size=size)
        steps.append((im, per * (1.6 if k == len(items) else 1) if k else per * 0.6))
    s = sum(t for _, t in steps); scenes.append([(i, t * total / s) for i, t in steps])

def ma(i): return f"{i * 1000:.0f} mA"
def rl(q): return "open" if q["rl"] is None else f"{q['rl']:.0f} Ω"

# 1 title
im, d, m, y = base(W, H, None)
d.text((m, 220), "5 V Regulated", font=font(100, "Bold"), fill=FG)
d.text((m, 340), "Power Supply", font=font(100, "Bold"), fill=FG)
d.text((m, 470), "Basic Circuits  •  Part 08", font=font(46, "Medium"), fill=ACC)
d.text((m, 550), "230 V AC in, a steady 5 V DC out", font=font(38, "Medium"), fill=MUT)
paste(im, f"{OUT}/circuit_short.png", 900, 470, 980)
d.text((m, 960), "Theory PDF link in the description", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: build a 5 V regulated DC supply from 230 V AC; measure ripple and output voltage from no load to 500 mA; find the load regulation",
    "Step-down transformer 230 V / 9 V, 1 A, with a fuse on the primary",
    "4 × 1N4007 diodes (bridge), C1 = 2200 µF 25 V, C2 = 0.33 µF, C3 = 0.1 µF",
    "7805 regulator (TO-220) with heat sink, LED + 330 Ω indicator",
    "Load resistors 100, 47, 22, 10 Ω (5 W), DMM, CRO for ripple"], 26, size=33)

def th_extra(im, d, m, y):
    x0, x1 = 1230, 1850
    d.rounded_rectangle([x0, y + 10, x1, y + 560], 24, outline=ACC, width=3)
    d.text(((x0 + x1) / 2, y + 55), "4 stages", font=font(32, "Bold"), fill=BLUE, anchor="mm")
    rows = [("Transformer", "230 V → 9 V AC", RED), ("Bridge", "AC → pulsing DC", BLUE), ("Capacitor", "pulses → ripple", ACC), ("7805", "ripple → 5.00 V", GRN)]
    for k, (a, b, c) in enumerate(rows):
        yy = y + 120 + k * 105
        d.text((x0 + 30, yy), a, font=font(32, "Bold"), fill=c, anchor="lm")
        d.text((x0 + 30, yy + 40), b, font=font(28, "Medium"), fill=FG, anchor="lm")
    d.text(((x0 + x1) / 2, y + 530), f"Vpk = 9 × √2 = {V_PK:.2f} V", font=font(28, "Bold"), fill=ACC, anchor="mm")

reveal("Theory", [
    f"!Transformer steps 230 V AC down to 9 V RMS. Turns ratio = 230 / 9 ≈ {TURNS:.1f} : 1",
    f"Bridge rectifier: two diodes conduct in each half cycle. Peak DC = {V_PK:.2f} − 2 × {V_D} = {V_PK_DC:.2f} V",
    "Filter capacitor C1 charges at each peak and discharges into the load. The dip is the ripple",
    "!Full-wave ripple: Vr = I / (2 f C). Ripple frequency is 100 Hz, not 50 Hz",
    "7805 keeps the output at 5 V as long as its input stays at least 2 V higher (7 V minimum)",
    "C2 (0.33 µF) and C3 (0.1 µF) sit close to the 7805 pins and stop it from oscillating"], 52, extra=th_extra, size=30)

def circ_steps():
    steps = []
    notes = ["!Left to right: fuse → transformer → bridge (D1–D4) → C1 → 7805 → C3 → LED and load",
             "Bridge: cathodes meet at (+), anodes meet at (−). C1's + lead goes to the (+) rail",
             "7805 pins (front view): 1 IN, 2 GND, 3 OUT. V1 reads DC in, V2 reads 5 V out, A in series with RL"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Circuit Diagram")
        yy = paste(im, f"{OUT}/circuit_dark.png", 370, 150, 1180)
        bullets(d, notes[:k], m, yy - 20, W - 2 * m, size=29, gap=2)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
circ_steps()

reveal("Procedure", [
    "Insulate the 230 V side and fit the fuse. Build the circuit with mains OFF",
    "Check diode bands and C1 polarity before you switch on",
    "No load first: switch on, the LED should glow. Note V1 and V2",
    "Add RL = 100, 47, 22, 10 Ω one by one. Note load current, V2 and the ripple on C1 (CRO, AC coupling)",
    "!Switch off and discharge C1 before you change any wire"], 34, size=32)

def obs():
    im, d, m, y = base(W, H, "Observation Table (sample readings, C1 = 2200 µF)")
    rows = [[str(k + 1), rl(q), ma(q["i"]), f"{q['vavg']:.2f} V", f"{q['vr']:.2f} V", f"{q['vo']:.2f} V"] for k, q in enumerate(OBS)]
    yy = table(d, m, y - 10, W - 2 * m, ["S.No", "RL", "I load", "V1 (avg)", "Ripple p-p", "V2 out"], rows, None, size=32, rowh=74)
    d.text((m, yy + 22), "Load current includes about 9 mA for the LED. Ripple measured across C1 on the CRO.", font=font(30, "Medium"), fill=MUT)
    d.text((m, yy + 80), f"Input ripple grew from {OBS[0]['vr']:.2f} V to {FULL['vr']:.2f} V, but V2 moved only {(OBS[0]['vo'] - FULL['vo']) * 1000:.0f} mV", font=font(33, "Bold"), fill=ACC)
    d.text((m, yy + 135), f"Ripple left at the output at full load: about {FULL['vr_out_mv']:.1f} mV", font=font(33, "Bold"), fill=GRN)
    scenes.append([(im, 30)])
obs()

im, d, m, y = base(W, H, "Graph: waveforms  +  load current vs voltage")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

reveal("Calculation & Result", [
    f"Ripple at {ma(I_FULL)}: Vr = {I_FULL:.3f} / (2 × 50 × 0.0022) = {FULL['vr']:.2f} V → lowest V1 = {V_PK_DC:.2f} − {FULL['vr']:.2f} = {FULL['vmin']:.2f} V (above 7 V ✓)",
    f"With 1000 µF: Vr = {VR_SMALL:.2f} V → lowest V1 = {VMIN_SMALL:.2f} V, below 7 V → output dips ✗",
    f"C needed = I / (2 f (Vpk − 7)) = {C_NEED * 1e6:.0f} µF → use the next standard value, 2200 µF",
    f"7805 heat = ({FULL['vavg']:.2f} − {FULL['vo']:.2f}) × {I_FULL:.2f} = {FULL['p_reg']:.2f} W → heat sink needed. Efficiency ≈ {EFF:.0f} %",
    f"Load regulation = ({OBS[0]['vo']:.2f} − {FULL['vo']:.2f}) / {FULL['vo']:.2f} × 100 = {LOAD_REG:.1f} %",
    f"!Result: output stayed at {FULL['vo']:.2f}–{OBS[0]['vo']:.2f} V from no load to {ma(I_FULL)}"], 48, size=29)

reveal("Precautions & Common Mistakes", [
    "!Mistake: bare 230 V joints. Use a fuse, insulate the primary, never touch it with power on",
    f"Mistake: C1 too small (1000 µF at 500 mA) → V1 falls to {VMIN_SMALL:.1f} V and the 5 V output dips every 10 ms",
    "Mistake: C1 fitted backwards or rated 10 V — it can bulge or burst. Use 25 V, + to the (+) rail",
    "Mistake: 7805 pins swapped (OUT and IN). Front view, left to right: IN, GND, OUT",
    f"Mistake: no heat sink at full load — {FULL['p_reg']:.1f} W makes the 7805 too hot and it shuts down",
    "Mistake: C2 and C3 missing or far from the pins — the regulator can oscillate"], 40, size=30)

reveal("Viva Questions", [
    "Q1. Why a bridge and not a half-wave rectifier?  → both halves used, ripple at 100 Hz, half the ripple for the same C",
    "Q2. What is the dropout voltage of 7805?  → about 2 V, so the input must stay above about 7 V",
    "Q3. What is the PIV of each bridge diode?  → about Vpk ≈ 12.7 V; 1N4007 is rated 1000 V",
    "Q4. Why is the efficiency only about 50 %?  → the extra input voltage is burnt as heat in the 7805",
    "Q5. 7805 vs 7905?  → 7805 gives +5 V, 7905 gives −5 V (and its pin order is different)"], 30, size=29)

im, d, m, y = base(W, H, None)
d.text((m, 250), "Full theory PDF → link in description", font=font(62, "Bold"), fill=FG)
d.text((m, 370), "Next: Automatic Street Light (LDR)", font=font(56, "Bold"), fill=ACC)
d.text((m, 450), "A lamp that turns on by itself when it gets dark", font=font(40, "Medium"), fill=FG)
d.text((m, 515), "Link on screen →", font=font(40, "Medium"), fill=BLUE)
d.rounded_rectangle([1220, 640, 1820, 1000], 28, outline=MUT, width=3)
d.text((1520, 820), "Subscribe", font=font(64, "Bold"), fill=(255, 80, 80), anchor="mm")
scenes.append([(im, 9)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 440), "230 V AC", font=font(110, "Bold"), fill=RED)
d.text((m, 580), "→ 5.00 V DC", font=font(110, "Bold"), fill=GRN)
d.text((m, 740), "in 4 stages", font=font(62, "Medium"), fill=FG)
paste(im, f"{OUT}/circuit_short.png", 20, 880, 1040)
d.text((m, 1500), "Which part kills the ripple?", font=font(56, "Bold"), fill=ACC)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Formula", True)
d.text((SW // 2, 520), "Vr = I / (2 f C)", font=font(96, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 680), "f = 50 Hz → ripple at 100 Hz", font=font(52, "Medium"), fill=FG, anchor="mm")
d.text((SW // 2, 880), "7805 needs Vin ≥ 7 V", font=font(70, "Bold"), fill=GRN, anchor="mm")
d.text((SW // 2, 1000), "(5 V + 2 V dropout)", font=font(50, "Medium"), fill=MUT, anchor="mm")
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Circuit", True)
paste(im, f"{OUT}/circuit_short.png", 20, 400, 1040)
d.text((m, 1000), "Transformer → bridge → C1 → 7805", font=font(48, "Bold"), fill=FG)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Readings (2200 µF)", True)
table(d, 40, 380, SW - 80, ["I load", "Ripple", "V out"],
      [[ma(q["i"]), f"{q['vr']:.2f} V", f"{q['vo']:.2f} V"] for q in OBS], "sample readings", size=46, rowh=120)
d.text((m, 1250), "Ripple grows, output stays 5 V", font=font(54, "Bold"), fill=ACC)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Graph", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 330, 1040)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 520), f"2200 µF at {ma(I_FULL)}", font=font(60, "Medium"), fill=FG)
d.text((m, 610), f"{FULL['vmin']:.1f} V min ✓", font=font(110, "Bold"), fill=GRN)
d.text((m, 820), "1000 µF:", font=font(60, "Medium"), fill=FG)
d.text((m, 910), f"{VMIN_SMALL:.1f} V min ✗", font=font(110, "Bold"), fill=RED)
d.text((m, 1080), "below 7 V, the 5 V output dips", font=font(50, "Bold"), fill=RED)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Asked in viva", True)
d.text((m, 600), "Dropout voltage", font=font(84, "Bold"), fill=ACC)
d.text((m, 700), "of 7805?", font=font(84, "Bold"), fill=ACC)
bullets(d, ["About 2 V. The input must stay above about 7 V, or the output falls below 5 V."], m, 860, SW - 2 * m, size=50)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "free PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "on the channel", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: Automatic Street Light", font=font(48, "Medium"), fill=MUT)
short.append([(im, 4)])


if os.environ.get("PREVIEW"):
    pv = f"{OUT}/preview"; os.makedirs(pv, exist_ok=True)
    for i, st in enumerate(scenes): st[-1][0].save(f"{pv}/long_{i:02d}.png")
    for i, st in enumerate(short): st[-1][0].save(f"{pv}/short_{i:02d}.png")
    sys.exit(0)


def voice(texts, texts_dv, name):
    """Owner's cloned voice when VOICE_REF is set (pipeline/voice_clone.py); otherwise the Kokoro fallback."""
    if os.environ.get("VOICE_REF"):
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from voice_clone import synth_scenes
        return synth_scenes(texts, out_prefix=f"{OUT}/{name}_v")
    from kokoro_onnx import Kokoro
    import soundfile as sf, numpy as np
    tts = os.environ.get("TTS", "/home/claude/tts")
    k = Kokoro(tts + "/kokoro-v1.0.onnx", tts + "/voices-v1.0.bin")
    durs = []
    for i, t in enumerate(texts_dv):
        a, sr = k.create(t, voice=VOICE, speed=1.0, lang=LANG)
        pad = np.zeros(int(sr * 0.5), dtype=a.dtype); a = np.concatenate([pad, a, pad])
        sf.write(f"{OUT}/{name}_v{i:02d}.wav", a, sr); durs.append(len(a) / sr)
    return durs


def render(scenes, name, texts, texts_dv, fps=30):
    assert len(scenes) == len(texts) == len(texts_dv), (len(scenes), len(texts), len(texts_dv))
    if os.environ.get("REUSE_AUDIO"):
        import soundfile as sf
        durs = [sf.info(f"{OUT}/{name}_v{i:02d}.wav").duration for i in range(len(texts))]
    else:
        durs = voice(texts, texts_dv, name)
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

from narration import LONG, SHORT, LONG_DV, SHORT_DV
if not os.environ.get("ONLY_SHORT"): render(scenes, f"{NAME}_long", LONG, LONG_DV)
if not os.environ.get("ONLY_LONG"): render(short, f"{NAME}_short", SHORT, SHORT_DV)
