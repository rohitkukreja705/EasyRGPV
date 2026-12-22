import os, subprocess, sys
from PIL import Image, ImageDraw
from common import *

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
RED = (255, 107, 107); GRN = (80, 220, 140)
TAG = "MINI PROJECTS  •  01  •  AUTOMATIC STREET LIGHT (LDR + LM358)"
STAG = "MINI PROJECTS • 01"
NAME = "Mini01_Street_Light"
VOICE, LANG = "hm_omega", "hi"      # Kokoro fallback only

circuit(f"{OUT}/circuit_dark.png")
circuit(f"{OUT}/circuit_short.png", label=False)
for k in SPOT:
    circuit(f"{OUT}/hl_{k}.png", label=False, hl=k, lamp_on=k not in ("ldr", "ref"))
    z = circuit(f"{OUT}/z_{k}.png", label=False, hl=k, lamp_on=k not in ("ldr", "ref"), scale=2.0)
    x, y_, _ = SPOT[k]; x0 = max(0, min(1100 - 560, x - 280)); y0 = max(0, min(560 - 400, y_ - 200))
    z.crop((2 * x0, 2 * y0, 2 * (x0 + 560), 2 * (y0 + 400))).save(f"{OUT}/z_{k}.png")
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


def kohm(r): return f"{r / 1e3:.1f} kΩ"

def focus(title, steps, size=31):
    """circuit with a red ring moving over the part being discussed + notes revealed one by one"""
    out = []; notes = []
    for k, (hl, note) in enumerate(steps):
        im, d, m, y = base(W, H, title)
        img = f"{OUT}/hl_{hl}.png" if hl else f"{OUT}/circuit_short.png"
        yy = paste(im, img, 330, 130, 1260)
        if note: notes.append(note)
        bullets(d, notes, m, yy - 20, W - 2 * m, size=size, gap=2)
        out.append((im, 1.6 if k == len(steps) - 1 else 1))
    scenes.append(out)

# 0 hook: the result first
st = []
for k in range(3):
    im, d, m, y = base(W, H, None)
    paste(im, f"{OUT}/circuit_short.png", 820, 150, 1060)
    d.text((m, 170), "Turns ON at", font=font(54, "Medium"), fill=FG)
    d.text((m, 235), f"{LUX_ON:.1f} lux", font=font(120, "Bold"), fill=GRN)
    if k >= 1:
        d.text((m, 400), "Turns OFF at", font=font(54, "Medium"), fill=FG)
        d.text((m, 465), f"{LUX_OFF:.1f} lux", font=font(120, "Bold"), fill=RED)
    if k >= 2:
        d.text((m, 680), "Automatic Street Light", font=font(64, "Bold"), fill=ACC)
        d.text((m, 765), "You get: full circuit  •  threshold calculation  •  5 viva answers", font=font(38, "Medium"), fill=FG)
        d.text((m, 960), "Mini Projects • Part 01   |   Theory PDF link in the description", font=font(32, "Medium"), fill=BLUE)
    st.append((im, [1, 1, 1.6][k]))
scenes.append(st)

focus("The Circuit", [
    (None, "!One 12 V adapter: LDR senses light → LM358 compares → BC547 drives the relay → relay switches the lamp"),
    ("ldr", "LDR + R1 = light sensor (node A)"),
    ("opamp", "LM358 comparator: A on pin 2 (−), B on pin 3 (+)"),
    ("q", "BC547 + 12 V relay; the relay's NO contact switches the 12 V 5 W lamp")])

reveal("Aim & Components", [
    "!Aim: a street light that turns ON at dusk and OFF at dawn by itself, with no flicker",
    "LDR (GL5528 type), R1 = 10 kΩ;  RA = 10 kΩ, RB = 6.8 kΩ, RF = 47 kΩ, R4 = 4.7 kΩ",
    "LM358 op-amp (used as a comparator), BC547 NPN transistor",
    "12 V relay (400 Ω coil), 1N4007 flyback diode, 12 V 5 W LED lamp, 12 V 1 A adapter, multimeter, lux meter app"], 16, size=42)

lux_pts = [(300, "bright"), (10, "dusk"), (1, "dark")]
focus("Theory 1: LDR + divider", [
    ("ldr", "!LDR = light dependent resistor (CdS). Less light → higher resistance"),
    ("ldr", "   |   ".join(f"{l} lux → {kohm(float(r_ldr(l)))}" for l, _ in lux_pts)),
    ("ldr", "V_A = 12 × R1 / (R1 + R_LDR)  →  darker → R_LDR rises → V_A falls")], size=33)

focus("Theory 2: Comparator", [
    ("opamp", "!LM358 with no negative feedback = comparator: output is only HIGH or LOW"),
    ("ref", "B = fixed reference from RA and RB → pin 3 (+).  A (from the LDR) → pin 2 (−)"),
    ("opamp", f"A < B → output HIGH (about {VOH:.1f} V) → lamp ON.   A > B → output LOW → lamp OFF")], size=32)

focus("Theory 3: Hysteresis (RF)", [
    ("rf", "!RF feeds the output back to B, so B depends on the lamp state"),
    ("rf", f"Lamp OFF (output LOW): B = {VL:.2f} V → turns ON when A falls below {VL:.2f} V"),
    ("rf", f"Lamp ON (output HIGH): B = {VU:.2f} V → turns OFF only when A rises above {VU:.2f} V"),
    ("rf", f"Gap of {HYST:.2f} V = no flicker at dusk. This is a Schmitt trigger")], size=31)

focus("Driver: transistor, relay, diode", [
    ("q", f"!Output → R4 4.7 kΩ → BC547 base: about {IB * 1e3:.1f} mA, so the transistor saturates"),
    ("relay", f"Relay coil: 12 V / 400 Ω ≈ {IC * 1e3:.1f} mA. Its NO contact closes and the lamp turns ON"),
    ("diode", "1N4007 across the coil (band to +12 V) absorbs the spike when the relay turns OFF")], size=31)

reveal("Procedure", [
    "Build on a breadboard or PCB. Check BC547 pins (E-B-C, flat side facing you) and the diode band",
    "Power from 12 V. Measure V_A (node A) and V_B (pin 3) with a multimeter",
    "Cover the LDR slowly (evening). Note lux, V_A, V_B and the moment the relay clicks ON",
    "Uncover it slowly (morning). Note the moment the lamp turns OFF",
    "!Place the LDR so the lamp's own light cannot reach it"], 22, size=42)

def obs():
    st = []
    ev = [q for q in OBS if q["phase"] == "Evening"]; mo = [q for q in OBS if q["phase"] == "Morning"]
    for k in range(3):
        im, d, m, y = base(W, H, "Observation Table (sample readings)")
        cols = ["Lux", "R_LDR", "V_A", "V_B", "Lamp"]
        def rows(qs, mark):
            return [[f"{q['lux']}", kohm(q['r']), f"{q['va']:.2f} V", f"{q['vb']:.2f} V", ("ON" if q["on"] else "OFF") + (" ◀" if mark and q["lux"] == 10 else "")] for q in qs]
        d.text((m, y - 10), "Evening: getting darker", font=font(34, "Bold"), fill=BLUE)
        table(d, m, y + 40, 860, cols, rows(ev, k == 2), None, size=28, rowh=62)
        if k >= 1:
            d.text((990, y - 10), "Morning: getting brighter", font=font(34, "Bold"), fill=ACC)
            table(d, 990, y + 40, 860, cols, rows(mo, k == 2), None, size=28, rowh=62)
        if k >= 2:
            d.text((m, 1000), "Same 10 lux: OFF in the evening, ON in the morning. That is hysteresis.", font=font(36, "Bold"), fill=GRN)
        st.append((im, [1.2, 1, 1.4][k]))
    scenes.append(st)
obs()

im, d, m, y = base(W, H, "Graph: LDR resistance + hysteresis loop")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

reveal("Calculation 1: switching levels", [
    f"Lamp OFF: RB ∥ RF = {RB * RF / (RB + RF) / 1e3:.2f} kΩ → V_B = 12 × {RB * RF / (RB + RF) / 1e3:.2f} / ({RA / 1e3:.0f} + {RB * RF / (RB + RF) / 1e3:.2f}) = {VL:.2f} V",
    f"ON when V_A < {VL:.2f} V → R_LDR > R1 (12 / {VL:.2f} − 1) = {kohm(R_ON)} → about {LUX_ON:.1f} lux",
    f"Lamp ON (output {VOH} V): V_B = (12/RA + {VOH}/RF) / (1/RA + 1/RB + 1/RF) = {VU:.2f} V",
    f"!OFF when R_LDR < R1 (12 / {VU:.2f} − 1) = {kohm(R_OFF)} → about {LUX_OFF:.1f} lux.  Hysteresis = {HYST:.2f} V"], 24, size=40)

reveal("Calculation 2: driver & result", [
    f"I_B = ({VOH} − {VBE}) / 4.7 kΩ = {IB * 1e3:.2f} mA",
    f"I_C = (12 − {VCE_SAT}) / 400 Ω = {IC * 1e3:.1f} mA →  forced β = {BETA_F:.0f}  (BC547 hFE ≥ {BETA_MIN}) → saturated ✓",
    f"Lamp current = 5 W / 12 V = {I_LAMP:.2f} A, well within the relay contact rating",
    f"!Result: lamp ON at about {LUX_ON:.1f} lux (dusk), OFF at about {LUX_OFF:.1f} lux (dawn), no flicker in between"], 24, size=40)

reveal("Precautions & Common Mistakes", [
    "!Mistake: the lamp's light falls on the LDR → it turns itself OFF, then ON again. Shield the LDR, point it at the sky",
    "Mistake: no RF → only one threshold → the relay chatters at dusk",
    "Mistake: no 1N4007 across the coil, or fitted backwards → the spike kills the BC547 (backwards = a short)",
    "Mistake: relay driven straight from the LM358 output → not enough current, the output sags",
    "Mistake: BC547 pins swapped (E-B-C).  For a 230 V lamp, use an insulated relay module and a fuse"], 22, size=39)

reveal("Viva Questions", [
    "Q1. What is an LDR made of?  → cadmium sulphide (CdS); resistance falls as light increases",
    "Q2. Why use a comparator, not just a transistor?  → a sharp, clean ON/OFF at a set light level",
    f"Q3. What is hysteresis?  → two switching levels ({VL:.2f} V / {VU:.2f} V) so noise and slow dusk cannot cause flicker",
    "Q4. Why the diode across the relay coil?  → it absorbs the back-EMF spike when the coil switches off",
    "Q5. How do you change the switch-on light level?  → replace RB with a 10 kΩ preset (changes V_B)"], 24, size=38)

im, d, m, y = base(W, H, None)
d.text((m, 250), "Full theory PDF → link in description", font=font(62, "Bold"), fill=FG)
d.text((m, 370), "Next: Water Level Indicator", font=font(56, "Bold"), fill=ACC)
d.text((m, 450), "See how full a tank is, with LEDs", font=font(40, "Medium"), fill=FG)
d.text((m, 515), "Link on screen →", font=font(40, "Medium"), fill=BLUE)
d.rounded_rectangle([1220, 640, 1820, 1000], 28, outline=MUT, width=3)
d.text((1520, 820), "Subscribe", font=font(64, "Bold"), fill=(255, 80, 80), anchor="mm")
scenes.append([(im, 9)])


# ---------- SHORT (1080x1920): no title card, payoff in the first 2 s, one idea, loops
SW, SH = 1080, 1920
short = []

def sbase(): return base(SW, SH, None, True)

st = []
for k in range(2):
    im, d, m, y = sbase()
    d.text((SW // 2, 420), "ON at", font=font(90, "Bold"), fill=FG, anchor="mm")
    d.text((SW // 2, 570), f"{LUX_ON:.0f} lux", font=font(200, "Bold"), fill=GRN, anchor="mm")
    paste(im, f"{OUT}/circuit_short.png", 20, 860, 1040)
    if k: d.text((SW // 2, 1560), "No switch. No code.", font=font(76, "Bold"), fill=ACC, anchor="mm")
    st.append((im, 1))
short.append(st)

st = []
for k, (lux, lab, col) in enumerate([(300, "bright", ACC), (1, "dark", BLUE)]):
    im, d, m, y = sbase()
    d.text((SW // 2, 380), "LDR resistance", font=font(72, "Bold"), fill=FG, anchor="mm")
    d.text((SW // 2, 540), f"{lab}: {float(r_ldr(lux)) / 1e3:.0f} kΩ", font=font(110, "Bold"), fill=col, anchor="mm")
    paste(im, f"{OUT}/z_ldr.png", 20, 720, 1040)
    if k: d.text((SW // 2, 1560), "Dark → resistance rises", font=font(66, "Bold"), fill=FG, anchor="mm")
    st.append((im, 1))
short.append(st)

st = []
for k, (hl, txt) in enumerate([("opamp", "LM358 compares"), ("relay", "→ relay clicks ON")]):
    im, d, m, y = sbase()
    d.text((SW // 2, 400), txt, font=font(92, "Bold"), fill=ACC, anchor="mm")
    d.text((SW // 2, 530), "A < B → output HIGH", font=font(64, "Medium"), fill=FG, anchor="mm")
    paste(im, f"{OUT}/z_{hl}.png", 20, 720, 1040)
    st.append((im, 1))
short.append(st)

st = []
for k in range(2):
    im, d, m, y = sbase()
    d.text((SW // 2, 360), "Two thresholds", font=font(88, "Bold"), fill=FG, anchor="mm")
    d.text((SW // 2, 520), f"ON {LUX_ON:.0f} lux", font=font(120, "Bold"), fill=GRN, anchor="mm")
    if k:
        d.text((SW // 2, 680), f"OFF {LUX_OFF:.0f} lux", font=font(120, "Bold"), fill=RED, anchor="mm")
        d.text((SW // 2, 1660), "= never flickers", font=font(80, "Bold"), fill=ACC, anchor="mm")
    paste(im, f"{OUT}/z_rf.png", 20, 820, 1040)
    st.append((im, 1))
short.append(st)

st = []
for k in range(2):
    im, d, m, y = sbase()
    d.text((SW // 2, 520), "Full circuit +", font=font(90, "Bold"), fill=FG, anchor="mm")
    d.text((SW // 2, 640), "free PDF", font=font(110, "Bold"), fill=ACC, anchor="mm")
    d.text((SW // 2, 770), "on the channel", font=font(60, "Medium"), fill=FG, anchor="mm")
    if k:
        paste(im, f"{OUT}/circuit_short.png", 20, 920, 1040)
        d.text((SW // 2, 1560), "How does it turn ON by itself?", font=font(58, "Bold"), fill=GRN, anchor="mm")
    st.append((im, 1))
short.append(st)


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
