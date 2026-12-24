import os, subprocess, sys
from PIL import Image, ImageDraw
from common import *
from common import _style

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
RED = (255, 107, 107); GRN = (80, 220, 140)
TAG = "MINI PROJECTS  •  03  •  FIRE (HEAT) ALARM WITH NTC THERMISTOR + LM358"
STAG = "MINI PROJECTS • 03"
NAME = "Mini03_Fire_Alarm"
VOICE, LANG = "hm_omega", "hi"      # Kokoro fallback only

_cache = {}
def cimg(temp=60, hl=None, zoom=False, label=True):
    """circuit image at a temperature, optional red ring, optional 2x zoom crop around the ring"""
    key = (temp, hl, zoom, label)
    if key in _cache: return _cache[key]
    p = f"{OUT}/c_{temp}_{hl}_{int(zoom)}_{int(label)}.png"
    if not zoom:
        circuit(p, label=label, temp=temp, hl=hl)
    else:
        z = circuit(p, label=False, temp=temp, hl=hl, scale=2.0)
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
    """circuit (at a given temperature) with a red ring on the part being discussed + notes revealed one by one"""
    out = []; notes = []
    for k, (hl, note, tc) in enumerate(steps):
        im, d, m, y = base(W, H, title)
        yy = paste(im, cimg(tc, hl), 330, 155, 1260)
        if note: notes.append(note)
        bullets(d, notes, m, yy - 20, W - 2 * m, size=size, gap=2)
        out.append((im, 1.6 if k == len(steps) - 1 else 1))
    scenes.append(out)

ma = lambda i: f"{i * 1e3:.1f} mA"
TT = f"{T_TRIP:.1f} °C"

# 0 hook: the result first
st = []
for k in range(3):
    im, d, m, y = base(W, H, None)
    paste(im, cimg(57 if k == 0 else 58), 760, 170, 1120)
    d.text((m, 170), "57 °C", font=font(54, "Medium"), fill=FG)
    d.text((m, 235), "quiet", font=font(120, "Bold"), fill=BLUE)
    if k >= 1:
        d.text((m, 400), "58 °C", font=font(54, "Medium"), fill=FG)
        d.text((m, 465), "= BEEP", font=font(120, "Bold"), fill=RED)
    if k >= 2:
        d.text((m, 680), f"Trip point: {TT}", font=font(64, "Bold"), fill=ACC)
        d.text((m, 765), "You get: full circuit  •  trip-point calculation  •  5 viva answers", font=font(38, "Medium"), fill=FG)
        d.text((m, 960), "Mini Projects • Part 03   |   NTC + LM358 + BC547, no code   |   PDF link in the description", font=font(32, "Medium"), fill=BLUE)
    st.append((im, [1, 1, 1.6][k]))
scenes.append(st)

focus("The Circuit", [
    (None, "!One 9 V supply. Heat → NTC resistance falls → V+ rises above 4.5 V → buzzer ON", 60),
    ("ntc", "Divider: +9 V → NTC 10 kΩ (top) → point A → R1 2.7 kΩ → GND.  A goes to pin 3 (+)", 60),
    ("ref", "Reference: two 10 kΩ hold point B (pin 2, −) at exactly 4.5 V", 60),
    ("q", "Output pin 1 → 4.7 kΩ → BC547 → buzzer + red LED (with 470 Ω)", 60)])

reveal("Aim & Components", [
    "!Aim: build a heat alarm that sounds a buzzer above a set temperature, and calculate that temperature",
    "NTC thermistor 10 kΩ at 25 °C (B = 3950), LM358 op-amp IC, BC547 NPN transistor",
    "Resistors: 2.7 kΩ (R1), 2 × 10 kΩ (reference), 4.7 kΩ (base), 470 Ω (LED)",
    "9 V active buzzer, red LED, 9 V battery / adapter, breadboard, multimeter, thermometer"], 17, size=42)

def ntc_extra(im, d, m, y):
    paste(im, f"{OUT}/ntc_only.png", 1150, 230, 700)

import matplotlib.pyplot as _plt
def _ntc_plot(path):
    fig, ax = _plt.subplots(figsize=(5.6, 4.6), dpi=150); fig.patch.set_facecolor("#0F1724")
    t = np.linspace(20, 90, 300); ax.plot(t, r_ntc(t) / 1e3, color="#58A6FF", lw=3)
    for tc in (25, 60):
        ax.plot([tc], [r_ntc(tc) / 1e3], "o", color="#FFC43D", ms=9)
        ax.annotate(f"{r_ntc(tc) / 1e3:.2f} kΩ @ {tc} °C", (tc, r_ntc(tc) / 1e3), xytext=(8, 10), textcoords="offset points", color="#FFC43D", fontsize=11)
    _style(ax, "#E6ECF5", "#0F1724"); ax.set_xlabel("Temperature (°C)", color="#E6ECF5", fontsize=12); ax.set_ylabel("R_NTC (kΩ)", color="#E6ECF5", fontsize=12)
    ax.set_title("NTC: hotter → lower R", color="#E6ECF5", fontsize=13)
    fig.tight_layout(); fig.savefig(path, facecolor="#0F1724"); _plt.close(fig)
_ntc_plot(f"{OUT}/ntc_only.png")

reveal("Theory 1: The NTC thermistor", [
    "!NTC = Negative Temperature Coefficient: hotter → resistance goes DOWN",
    f"Ours: {R25 / 1e3:.0f} kΩ at 25 °C,  {r_ntc(60) / 1e3:.2f} kΩ at 60 °C",
    f"Near the trip point: dR/dT ≈ {DR_DT:.0f} Ω/°C  ≈ {ALPHA:.1f} % per °C",
    "R(T) = R25 · e^(B(1/T − 1/298.15)),  T in kelvin"], 17, extra=ntc_extra, size=38, maxw=1060)

focus("Theory 2: Divider turns heat into voltage", [
    ("ntc", "!NTC on TOP, R1 at the bottom:  V_A = 9 × R1 / (R1 + R_NTC)", 30),
    ("r1", f"30 °C: R_NTC = {r_ntc(30) / 1e3:.2f} kΩ → V_A = {float(v_plus(30)):.2f} V", 30),
    ("r1", f"60 °C: R_NTC = {r_ntc(60) / 1e3:.2f} kΩ → V_A = {float(v_plus(60)):.2f} V   (hotter → higher V_A)", 60)], size=31)

focus("Theory 3: LM358 as a comparator", [
    ("opamp", "!No feedback → the op-amp only compares:  is V+ (pin 3) > V− (pin 2)?", 57),
    ("minus", "V− = 9 × 10k / (10k + 10k) = 4.50 V  (the reference)", 57),
    ("plus", f"V+ < 4.5 V → output ≈ 0 V.   V+ > 4.5 V → output ≈ {VOH:.1f} V (Vcc − 1.5 V)", 58)], size=31)

focus("Theory 4: Transistor drives the buzzer", [
    ("rb", "!Output HIGH → current through RB 4.7 kΩ into the BC547 base", 60),
    ("q", "BC547 saturates → acts like a closed switch between collector and GND", 60),
    ("buzzer", f"Buzzer {I_BUZ * 1e3:.0f} mA + red LED {ma(I_LED)} = {ma(IC)} from +9 V", 60)], size=31)

reveal("Procedure", [
    "Build the circuit. LM358: pin 8 → +9 V, pin 4 → GND, pin 3 = +, pin 2 = −, pin 1 = output",
    "Check the BC547 pins (E-B-C, flat side facing you) and LED polarity (long leg towards 470 Ω)",
    "Seal the NTC legs with heat-shrink. Put it in a cup of water next to a thermometer",
    "Add hot water slowly. At each temperature note V at pin 3, pin 2, pin 1 and the buzzer",
    "!Let it cool: the buzzer must stop again just below the trip point"], 19, size=41)

def obs():
    st = []
    cols = ["Temp", "R_NTC", "V+ (pin 3)", "V− (pin 2)", "Output", "Buzzer"]
    def row(q): return [f"{q['t']} °C", f"{q['r'] / 1e3:.2f} kΩ", f"{q['vp']:.2f} V", f"{q['vm']:.2f} V", f"{q['vout']:.1f} V", "ON" if q["on"] else "OFF"]
    for k, nrow in enumerate([3, 5, 9]):
        im, d, m, y = base(W, H, "Observation Table (sample readings)")
        table(d, m, y - 10, W - 2 * m, cols, [row(q) for q in OBS[:nrow]], "Calculated sample values: NTC 10 kΩ, B = 3950, R1 = 2.7 kΩ, Vcc = 9 V" if k == 2 else None, size=33, rowh=68)
        st.append((im, [1, 1.1, 1.6][k]))
    scenes.append(st)
obs()

im, d, m, y = base(W, H, "Graph: NTC resistance + comparator switching")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

reveal("Calculation 1: trip temperature", [
    "Trip when V+ = V−:  9 × R1 / (R1 + R_NTC) = 4.5  →  R_NTC = R1 = 2.7 kΩ",
    "1/T = 1/298.15 + ln(R_NTC / R25) / B = 1/298.15 + ln(2.7/10) / 3950",
    f"T = {T_TRIP + 273.15:.1f} K  =  {TT}",
    "!Want a different trip point? Change R1 (bigger R1 → lower trip temperature)"], 20, size=40)

reveal("Calculation 2: transistor current", [
    f"I_B = (V_OH − V_BE) / RB = ({VOH:.1f} − {VBE}) / 4.7 kΩ = {IB * 1e3:.2f} mA",
    f"I_C = buzzer {I_BUZ * 1e3:.0f} mA + LED (9 − {VF_LED} − {VCE_SAT}) / 470 = {ma(IC)}",
    f"Forced β = I_C / I_B = {IC * 1e3:.1f} / {IB * 1e3:.2f} = {BETA_F:.0f}",
    f"!{BETA_F:.0f} < h_FE min {BETA_MIN} → BC547 fully saturated (needs only {IB_NEED * 1e3:.2f} mA)"], 20, size=41)

reveal("Battery & Result", [
    f"Standby (25 °C): NTC divider + reference + LM358 ≈ {I_IDLE * 1e3:.2f} mA → 9 V battery ≈ {BATT_IDLE_D:.0f} days",
    f"Alarm: ≈ {I_ALARM * 1e3:.1f} mA → at most ≈ {BATT_ALARM_H:.0f} h of beeping",
    f"V+ at 100 °C = {V_PLUS_100:.2f} V, still inside the LM358 input range (≤ Vcc − 1.5 V)",
    f"!Result: alarm ON above {TT}, quiet below it"], 19, size=40)

reveal("Precautions & Common Mistakes", [
    "!Mistake: pins 2 and 3 swapped → alarm ON when cold, OFF when hot",
    "Mistake: NTC at the bottom of the divider → V_A falls with heat → logic reversed",
    "Mistake: heating the NTC with a soldering iron or a flame → it melts / cracks. Use warm water",
    "Mistake: water on bare NTC legs → leakage changes the reading. Seal with heat-shrink",
    "Remember: this senses HEAT, not smoke. Near 57.7 °C it can chatter: add a latch or hysteresis"], 21, size=38)

reveal("Viva Questions", [
    "Q1. What is an NTC thermistor?  → its resistance falls as temperature rises",
    "Q2. Why use a comparator?  → it gives a sharp ON/OFF output, no weak middle state",
    "Q3. Why is pin 2 at 4.5 V?  → it is the reference set by two equal 10 kΩ resistors",
    "Q4. How do you change the trip temperature?  → change R1 (or use a preset)",
    "Q5. Why a transistor?  → the buzzer + LED need 34.5 mA, more than the LM358 should supply"], 22, size=38)

im, d, m, y = base(W, H, None)
d.text((m, 250), "Full theory PDF → link in description", font=font(62, "Bold"), fill=FG)
d.text((m, 370), "Next: IR Obstacle Detector", font=font(56, "Bold"), fill=ACC)
d.text((m, 450), "Senses things without touching them", font=font(40, "Medium"), fill=FG)
d.text((m, 515), "Link on screen →", font=font(40, "Medium"), fill=BLUE)
d.rounded_rectangle([1220, 640, 1820, 1000], 28, outline=MUT, width=3)
d.text((1520, 820), "Subscribe", font=font(64, "Bold"), fill=(255, 80, 80), anchor="mm")
scenes.append([(im, 9)])


# ---------- SHORT (1080x1920): no title card, payoff in the first 2 s, one idea, loops
SW, SH = 1080, 1920
short = []

def sbase(): return base(SW, SH, None, True)

st = []
for k, tc in enumerate([58, 57]):
    im, d, m, y = sbase()
    d.text((SW // 2, 400), f"{tc} °C", font=font(150, "Bold"), fill=FG, anchor="mm")
    d.text((SW // 2, 580), "BEEP!" if tc == 58 else "quiet", font=font(170, "Bold"), fill=RED if tc == 58 else BLUE, anchor="mm")
    paste(im, cimg(tc, None, label=False), 20, 820, 1040)
    st.append((im, 1))
short.append(st)

st = []
for k, tc in enumerate([25, 58]):
    im, d, m, y = sbase()
    d.text((SW // 2, 380), "NTC thermistor", font=font(84, "Bold"), fill=FG, anchor="mm")
    d.text((SW // 2, 540), f"{tc} °C → {r_ntc(tc) / 1e3:.1f} kΩ", font=font(110, "Bold"), fill=BLUE if tc == 25 else ACC, anchor="mm")
    paste(im, cimg(tc, "ntc", True), 20, 720, 1040)
    d.text((SW // 2, 1560), "Hotter = LOWER resistance", font=font(64, "Bold"), fill=FG, anchor="mm")
    st.append((im, 1))
short.append(st)

st = []
for k, (hl, txt) in enumerate([("r1", "NTC = R1 = 2.7 kΩ"), ("ref", "→ exactly 4.5 V")]):
    im, d, m, y = sbase()
    d.text((SW // 2, 400), txt, font=font(100, "Bold"), fill=ACC, anchor="mm")
    d.text((SW // 2, 540), f"trip = {TT}", font=font(72, "Medium"), fill=FG, anchor="mm")
    paste(im, cimg(58, hl, True), 20, 720, 1040)
    st.append((im, 1))
short.append(st)

st = []
for k, (hl, txt, sub) in enumerate([("opamp", "LM358", "compares with 4.5 V"), ("q", "BC547", "switches the buzzer")]):
    im, d, m, y = sbase()
    d.text((SW // 2, 400), txt, font=font(140, "Bold"), fill=ACC, anchor="mm")
    d.text((SW // 2, 560), sub, font=font(70, "Medium"), fill=FG, anchor="mm")
    paste(im, cimg(58, hl, True), 20, 720, 1040)
    st.append((im, 1))
short.append(st)

st = []
for k in range(2):
    im, d, m, y = sbase()
    d.text((SW // 2, 520), "Full circuit +", font=font(90, "Bold"), fill=FG, anchor="mm")
    d.text((SW // 2, 640), "free PDF", font=font(110, "Bold"), fill=ACC, anchor="mm")
    d.text((SW // 2, 770), "on the channel", font=font(60, "Medium"), fill=FG, anchor="mm")
    if k:
        paste(im, cimg(58, None, label=False), 20, 920, 1040)
        d.text((SW // 2, 1560), "Why 58 and not 57?", font=font(72, "Bold"), fill=GRN, anchor="mm")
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
