import os, subprocess, sys
from PIL import Image, ImageDraw
from common import *

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
RED = (255, 107, 107); GRN = (80, 220, 140)
TAG = "MINI PROJECTS  •  02  •  WATER LEVEL INDICATOR (4 × BC547 + BUZZER)"
STAG = "MINI PROJECTS • 02"
NAME = "Mini02_Water_Level"
VOICE, LANG = "hm_omega", "hi"      # Kokoro fallback only

_cache = {}
def cimg(level=33, hl=None, zoom=False):
    """circuit image at a water level, optional red ring, optional 2x zoom crop around the ring"""
    key = (level, hl, zoom)
    if key in _cache: return _cache[key]
    p = f"{OUT}/c_{level}_{hl}_{int(zoom)}.png"
    if not zoom:
        circuit(p, label=True, level=level, hl=hl)
    else:
        z = circuit(p, label=False, level=level, hl=hl, scale=2.0)
        x, y_, _ = SPOT[hl]; x0 = max(0, min(1100 - 560, x - 280)); y0 = max(0, min(560 - 400, y_ - 200))
        z.crop((int(2 * x0), int(2 * y0), int(2 * (x0 + 560)), int(2 * (y0 + 400)))).save(p)
    _cache[key] = p; return p

graph(f"{OUT}/graph_dark.png", dark=True)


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


def focus(title, steps, size=31):
    """circuit (at a given water level) with a red ring on the part being discussed + notes revealed one by one"""
    out = []; notes = []
    for k, (hl, note, lvl) in enumerate(steps):
        im, d, m, y = base(W, H, title)
        yy = paste(im, cimg(lvl, hl), 330, 155, 1260)
        if note: notes.append(note)
        bullets(d, notes, m, yy - 20, W - 2 * m, size=size, gap=2)
        out.append((im, 1.6 if k == len(steps) - 1 else 1))
    scenes.append(out)

ma = lambda i: f"{i * 1e3:.1f} mA"

# 0 hook: the result first
st = []
for k in range(3):
    im, d, m, y = base(W, H, None)
    paste(im, cimg(39 if k else 23), 760, 170, 1120)
    d.text((m, 170), "Water level", font=font(54, "Medium"), fill=FG)
    d.text((m, 235), "4 LEDs", font=font(120, "Bold"), fill=BLUE)
    if k >= 1:
        d.text((m, 400), "Tank full", font=font(54, "Medium"), fill=FG)
        d.text((m, 465), "= BEEP", font=font(120, "Bold"), fill=RED)
    if k >= 2:
        d.text((m, 680), "Water Level Indicator", font=font(64, "Bold"), fill=ACC)
        d.text((m, 765), "You get: full circuit  •  current calculation  •  5 viva answers", font=font(38, "Medium"), fill=FG)
        d.text((m, 960), "Mini Projects • Part 02   |   No code, no microcontroller   |   PDF link in the description", font=font(32, "Medium"), fill=BLUE)
    st.append((im, [1, 1, 1.6][k]))
scenes.append(st)

focus("The Circuit", [
    (None, "!One 9 V battery. Water joins COM (+9 V) to a probe → that BC547 turns ON → its LED glows", 33),
    ("com", "COM probe: the longest wire, at the bottom of the tank, connected to +9 V", 33),
    ("p1", f"P1–P4 end at {', '.join(str(h) for h in PROBE_CM)} cm  =  25 %, 50 %, 75 %, FULL", 33),
    ("q1", "Each probe → 1 kΩ → BC547 base.  LED + 470 Ω sit in the collector", 33)])

reveal("Aim & Components", [
    "!Aim: show a tank's water level in 4 steps and sound a buzzer when it is full",
    "4 × BC547 NPN transistors, 4 × 1 kΩ (base), 4 × 470 Ω (LED)",
    "4 LEDs: red 25 %, yellow 50 %, green 75 %, blue FULL;  9 V active buzzer",
    "9 V battery (or 9 V adapter), 5 stainless-steel probe wires, PCB / breadboard, multimeter"], 17, size=42)

focus("Theory 1: Why water conducts", [
    ("tank", "!Pure (distilled) water: very poor conductor.  Tap water: dissolved salts → conducts a little", 12),
    ("p1", f"Probe ↔ COM through water ≈ {R_W / 1e3:.0f} kΩ here (sample; depends on the water and probe spacing)", 12),
    ("p1", "Water touches a probe → the probe is joined to +9 V through that resistance", 12)], size=31)

focus("Theory 2: Transistor as a switch", [
    ("rb", "!Base path: +9 V → COM → water → probe → 1 kΩ → base → emitter → GND", 12),
    ("q1", f"I_B ≈ {IB * 1e3:.2f} mA is enough to saturate the BC547 → it acts like a closed switch", 12),
    ("led", f"Collector path: +9 V → 470 Ω → LED → Q1 → GND ≈ {ma(I_LED[0])} → red LED glows", 12)], size=31)

focus("Theory 3: One probe = one LED", [
    (None, "!12 cm: only P1 under water → 1 LED", 12),
    (None, "23 cm: P1 + P2 → 2 LEDs", 23),
    (None, "33 cm: P1 + P2 + P3 → 3 LEDs", 33),
    (None, "39 cm: all 4 probes → 4 LEDs + buzzer", 39)], size=34)

focus("FULL alarm: the buzzer stage", [
    ("buzzer", "!Buzzer in parallel with the blue FULL LED, both switched by Q4", 39),
    ("q4", f"Q4 current = {ma(I_LED[3])} (LED) + {I_BUZ * 1e3:.0f} mA (buzzer) = {ma(IC[3])}, the heaviest stage", 39),
    ("buzzer", "Water reaches the top probe → blue LED + beep → switch off the pump", 39)], size=31)

reveal("Procedure", [
    f"Fix the probes: COM at the bottom, P1–P4 at {', '.join(str(h) for h in PROBE_CM)} cm. Use stainless-steel wire",
    "Check BC547 pins (E-B-C, flat side facing you) and LED legs (long leg = anode, towards 470 Ω)",
    "Connect the 9 V battery. Fill the tank slowly; note the LEDs and the buzzer at each level",
    "Measure the battery current with a multimeter at each level",
    "!Empty the tank: the LEDs must turn OFF in the reverse order"], 19, size=41)

def obs():
    st = []
    cols = ["Level", "%", "Probes in water", "LEDs ON", "Buzzer", "Battery I"]
    def row(q): return [f"{q['level']} cm", f"{q['pct']:.0f} %", str(q["n"]), str(q["n"]), "ON" if q["buzzer"] else "OFF", f"{q['i'] * 1e3:.1f} mA"]
    for k, nrow in enumerate([3, 6, 8]):
        im, d, m, y = base(W, H, "Observation Table (sample readings)")
        table(d, m, y + 10, W - 2 * m, cols, [row(q) for q in OBS[:nrow]], "Sample values with tap water ≈ 15 kΩ between probe and COM" if k == 2 else None, size=34, rowh=72)
        st.append((im, [1, 1.1, 1.6][k]))
    scenes.append(st)
obs()

im, d, m, y = base(W, H, "Graph: level steps + base current vs water")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

reveal("Calculation 1: base and LED current", [
    f"I_B = (9 − {VBE}) / (R_water + R_B) = 8.3 V / ({R_W / 1e3:.0f} k + 1 k) = {IB * 1e3:.3f} mA",
    f"Red LED: I_C = (9 − {VF[0]} − {VCE_SAT}) / 470 Ω = {ma(I_LED[0])}   (blue: {ma(I_LED[3])})",
    f"Forced β = I_C / I_B = {I_LED[0] * 1e3:.2f} / {IB * 1e3:.3f} = {BETA_F[0]:.0f}",
    f"!{BETA_F[0]:.0f} < h_FE min {BETA_MIN} → BC547 is saturated → LED fully bright"], 20, size=41)

reveal("Calculation 2: limits & result", [
    f"Q4 (LED + buzzer): I_C = {ma(IC[3])} → forced β = {BETA_F[3]:.0f} (still < {BETA_MIN})",
    f"Max water resistance = 8.3 / (I_C / {BETA_MIN}) − 1 k:  LED stage {RW_MAX[0] / 1e3:.0f} kΩ,  buzzer stage {RW_MAX[3] / 1e3:.1f} kΩ",
    f"Full tank: battery current = {I_FULL * 1e3:.1f} mA → 9 V battery (~{BATT_MAH} mAh) ≈ {BATT_H:.1f} h",
    f"!Result: 4 clear levels + FULL alarm.  Empty tank draws ~0 mA"], 22, size=40)

reveal("Precautions & Common Mistakes", [
    "!Mistake: COM wire not at the bottom → probes never connect to +9 V → nothing glows",
    "Mistake: no 1 kΩ base resistor → if two probes touch, a huge base current kills the BC547",
    "Mistake: testing with distilled water → almost no conduction → LEDs stay OFF",
    "Mistake: plain iron/copper wire → DC electrolysis corrodes it in days. Use stainless steel",
    "Mistake: LED without 470 Ω, or LED reversed.  Use a 9 V adapter for long use"], 21, size=39)

reveal("Viva Questions", [
    "Q1. Why does tap water conduct?  → dissolved salts give it ions",
    "Q2. Why use a transistor?  → the water current (~0.5 mA) is too small to light an LED",
    "Q3. Why a 1 kΩ base resistor?  → it limits base current if a probe touches COM directly",
    "Q4. Why 470 Ω with each LED?  → it limits the LED current to about 14 mA",
    "Q5. Why do the probes corrode?  → direct current causes electrolysis at the probe surface"], 22, size=39)

im, d, m, y = base(W, H, None)
d.text((m, 250), "Full theory PDF → link in description", font=font(62, "Bold"), fill=FG)
d.text((m, 370), "Next: Fire Alarm (Thermistor)", font=font(56, "Bold"), fill=ACC)
d.text((m, 450), "A circuit that beeps when it gets hot", font=font(40, "Medium"), fill=FG)
d.text((m, 515), "Link on screen →", font=font(40, "Medium"), fill=BLUE)
d.rounded_rectangle([1220, 640, 1820, 1000], 28, outline=MUT, width=3)
d.text((1520, 820), "Subscribe", font=font(64, "Bold"), fill=(255, 80, 80), anchor="mm")
scenes.append([(im, 9)])


# ---------- SHORT (1080x1920): no title card, payoff in the first 2 s, one idea, loops
SW, SH = 1080, 1920
short = []

def sbase(): return base(SW, SH, None, True)

def cshort(level): return cimg(level, None)

st = []
for k in range(2):
    im, d, m, y = sbase()
    d.text((SW // 2, 400), "Tank FULL?", font=font(110, "Bold"), fill=FG, anchor="mm")
    d.text((SW // 2, 560), "BEEP!", font=font(190, "Bold"), fill=RED, anchor="mm")
    paste(im, cshort(39), 20, 820, 1040)
    if k: d.text((SW // 2, 1560), "4 transistors. 0 code.", font=font(76, "Bold"), fill=ACC, anchor="mm")
    st.append((im, 1))
short.append(st)

st = []
for k in range(2):
    im, d, m, y = sbase()
    d.text((SW // 2, 380), "Tap water", font=font(84, "Bold"), fill=FG, anchor="mm")
    d.text((SW // 2, 540), f"≈ {R_W / 1e3:.0f} kΩ", font=font(150, "Bold"), fill=BLUE, anchor="mm")
    paste(im, cimg(12, "tank", True), 20, 720, 1040)
    if k: d.text((SW // 2, 1560), "It conducts (a little)", font=font(66, "Bold"), fill=FG, anchor="mm")
    st.append((im, 1))
short.append(st)

st = []
for k, (hl, txt) in enumerate([("rb", f"{IB * 1e3:.2f} mA in"), ("led", f"{I_LED[0] * 1e3:.1f} mA LED")]):
    im, d, m, y = sbase()
    d.text((SW // 2, 400), txt, font=font(110, "Bold"), fill=ACC, anchor="mm")
    d.text((SW // 2, 540), "BC547 = switch", font=font(64, "Medium"), fill=FG, anchor="mm")
    paste(im, cimg(12, hl, True), 20, 720, 1040)
    st.append((im, 1))
short.append(st)

st = []
for k, lv in enumerate([12, 23, 33, 39]):
    im, d, m, y = sbase()
    n = sum(covered(lv))
    d.text((SW // 2, 380), f"{lv} cm", font=font(120, "Bold"), fill=BLUE, anchor="mm")
    d.text((SW // 2, 540), f"{n} LED{'s' if n > 1 else ''}" + (" + BEEP" if n == 4 else ""), font=font(100, "Bold"), fill=RED if n == 4 else ACC, anchor="mm")
    paste(im, cshort(lv), 20, 820, 1040)
    st.append((im, 1))
short.append(st)

st = []
for k in range(2):
    im, d, m, y = sbase()
    d.text((SW // 2, 520), "Full circuit +", font=font(90, "Bold"), fill=FG, anchor="mm")
    d.text((SW // 2, 640), "free PDF", font=font(110, "Bold"), fill=ACC, anchor="mm")
    d.text((SW // 2, 770), "on the channel", font=font(60, "Medium"), fill=FG, anchor="mm")
    if k:
        paste(im, cshort(39), 20, 920, 1040)
        d.text((SW // 2, 1560), "How does it know it's full?", font=font(62, "Bold"), fill=GRN, anchor="mm")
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
