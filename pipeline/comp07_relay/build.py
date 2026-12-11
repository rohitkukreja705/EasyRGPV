import os, subprocess, sys
from PIL import Image, ImageDraw
from common import (font, circuit, graph, draw_parts, VCC, R_COIL, R_COIL_DS, PULL_IN_MAX, DROP_OUT_MIN, V_PICK, V_DROP, I_ARD_ABS, I_ARD_REC,
                    I_COIL, P_COIL, IC_SAT, IB_MIN, IB_DES, OD, HFE_MIN, RB_CALC, RB_STD, I_LAMP, I_MAINS, MAINS_W, GAIN, VCE_CLAMP,
                    PIN_ROWS, SWEEP, DRV, ON, P_Q, VCE_SAT_DS, VBE_ON)

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "ELECTRONIC COMPONENTS  •  07  •  RELAY"
STAG = "COMPONENTS • 07"
NAME = "Comp07_Relay"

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
d.text((m, 230), "Relay", font=font(100, "Bold"), fill=FG)
d.text((m, 355), "Pins, Pick-up / Drop-out & Driver", font=font(62, "Bold"), fill=FG)
d.text((m, 480), "Electronic Components  •  Part 07", font=font(46, "Medium"), fill=ACC)
d.text((m, 565), "Arduino ka pin 40 mA, relay ko 71 mA — phir kaise?", font=font(40, "Medium"), fill=MUT)
draw_parts(d, lambda v: int(v * 1.0), 980, 800)
d.text((m, 960), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: relay ke pins pehchanna, pick-up aur drop-out voltage naapna, aur transistor driver se Arduino pin pe relay chalana",
    "Relay: SRD-05VDC-SL-C (5 V coil, SPDT, 10 A contacts)",
    "2N2222A, RB = 1.5 kΩ, 1N4007 (flyback diode)",
    "0–5 V variable DC supply, 5 V supply / Arduino, 12 V supply + 12 V / 5 W lamp (load)",
    "DMM (Ω, continuity, mA), breadboard, wires"], 24, size=35)

def parts_extra(im, d, m, y):
    draw_parts(d, lambda v: int(v * 0.95), 1010, 470)

reveal("Theory", [
    "!Relay = electromagnet se chalne wala switch: coil me current → magnet → contact khinchta hai",
    "Pins: 2 coil, COM, NC (normally closed), NO (normally open)",
    "!Coil aur contacts electrically alag → chhota 5 V circuit, bada load (isolation)",
    "Pick-up: jis voltage pe contact NO pe jaaye; drop-out: jis pe wapas NC (hysteresis)",
    "Coil = inductor: OFF hote hi ulta spike → flyback diode zaroori",
    f"!Coil {I_COIL * 1e3:.0f} mA leta hai, Arduino pin max {I_ARD_ABS:.0f} mA → transistor driver"], 40, extra=parts_extra, size=28)

def circ_steps():
    steps = []
    notes = ["Driver: pin → RB 1.5 kΩ → base;  emitter GND;  coil +5 V aur collector ke beech",
             "!1N4007 coil ke across ulta: cathode +5 V pe (band upar)",
             "Load: 12 V → COM, NO → lamp → wapas 12 V;  dono side ka koi connection nahi"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Circuit Diagram")
        yy = paste(im, f"{OUT}/circuit_dark.png", 330, 170, 1260)
        bullets(d, notes[:k], m, yy + 4, W - 2 * m, size=31, gap=4)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
circ_steps()

reveal("Procedure", [
    "Part A: DMM Ω pe: coil ~70 Ω; continuity: COM–NC beep, COM–NO nahi",
    "Part B: coil pe variable supply, 0 se dheere badhao; 'click' + COM–NO beep = pick-up",
    "!Phir dheere ghatao; jahan wapas COM–NC = drop-out. Dono voltage aur coil current likho",
    "Part C: driver circuit banao (diode ke saath), pin 0 / 5 V karo; IB, IC, VCE aur lamp dekho",
    "!12 V lamp se practice karo; 230 V sirf teacher ki supervision me, insulated wiring ke saath"], 32, size=33)

im, d, m, y = base(W, H, "Observation Tables (sample readings)")
d.text((m, y - 10), "Part A: DMM test", font=font(30, "Bold"), fill=BLUE)
table(d, m, y + 28, 560, ["Pins", "Reading"], [[a, c] for a, _, c in PIN_ROWS], None, size=25, rowh=56)
d.text((m, y + 340), "Part C: driver (RB = 1.5 kΩ)", font=font(30, "Bold"), fill=BLUE)
table(d, m, y + 378, 560, ["Pin", "IB mA", "IC mA", "VCE", "Relay"],
      [[f"{r['vin']:.0f} V", f"{r['ib']:.2f}", f"{r['ic']:.1f}", f"{r['vce']:.2f}", r['st'].split()[0]] for r in DRV], None, size=24, rowh=56)
XB = m + 640
d.text((XB, y - 10), "Part B: coil voltage sweep (up, phir down)", font=font(30, "Bold"), fill=BLUE)
SH_ = [1, 3, 4, 5, 7, 9, 11, 12, 14]
table(d, XB, y + 28, W - XB - m, ["Direction", "V coil (V)", "I coil (mA)", "Contact"],
      [[SWEEP[k]["dir"], f"{SWEEP[k]['v']:.1f}", f"{SWEEP[k]['i']:.1f}", SWEEP[k]["st"]] for k in SH_], None, size=25, rowh=56)
d.text((XB, y + 28 + 56 * 10 + 12), f"Pick-up = {V_PICK:.2f} V,  Drop-out = {V_DROP:.2f} V", font=font(30, "Bold"), fill=ACC)
scenes.append([(im, 32)])

im, d, m, y = base(W, H, "Graphs: hysteresis & current")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

reveal("Calculation & Result", [
    f"Coil current = 5 / {R_COIL_DS:g} = {I_COIL * 1e3:.1f} mA;  coil power = 5² / {R_COIL_DS:g} = {P_COIL:.2f} W  (> pin ka {I_ARD_ABS:.0f} mA)",
    f"IC = (5 − {VCE_SAT_DS:g}) / {R_COIL_DS:g} = {IC_SAT * 1e3:.1f} mA;  IB(min) = {IC_SAT * 1e3:.1f} / {HFE_MIN} = {IB_MIN * 1e3:.2f} mA;  {OD}× → {IB_DES * 1e3:.2f} mA",
    f"RB = (5 − {VBE_ON:g}) / {IB_DES * 1e3:.2f} mA = {RB_CALC:.0f} Ω → {RB_STD / 1000:g} kΩ;  pin se sirf {ON['ib']:.2f} mA",
    f"Pick-up {V_PICK:.2f} V ≤ {PULL_IN_MAX:.2f} V (datasheet max) ✓;  drop-out {V_DROP:.2f} V ≥ {DROP_OUT_MIN:.1f} V ✓",
    f"Load: 230 V / {MAINS_W:g} W bulb = {I_MAINS:.2f} A  (contact 10 A tak);  {P_COIL:.2f} W coil → {MAINS_W:g} W load",
    f"!Result: {ON['ib']:.2f} mA base current se relay ON (IC {ON['ic']:.1f} mA, VCE {ON['vce']:.2f} V), lamp jali"], 36, size=29)

reveal("Precautions & Common Mistakes", [
    "!Galti: Arduino pin se seedha coil — 71 mA, pin jal sakta hai",
    "!Galti: flyback diode nahi ya ulta laga — OFF pe spike transistor maar deta hai, ulta diode = short",
    "!Galti: NO aur NC confuse — load hamesha ON ya kabhi ON nahi",
    "Galti: 230 V wale contacts ke paas open wiring — touch ka khatra; insulated terminal / box use karo",
    "Galti: contact rating se zyada load (motor ka starting current bhi dekho)"], 32, size=31)

reveal("Viva Questions", [
    "Q1. NO aur NC kya hain?  → coil OFF pe NC juda rehta hai, coil ON pe NO",
    "Q2. Pick-up aur drop-out alag kyun?  → contact khinchne ke baad gap kam, kam current me bhi pakda rehta hai",
    "Q3. Flyback diode kyun?  → coil inductor hai, OFF pe L·di/dt spike; diode current ko ghumata hai",
    "Q4. Relay se isolation kaise?  → coil aur contacts ke beech sirf magnetic coupling",
    "Q5. Relay vs MOSFET?  → relay AC/DC dono, isolated par slow + wear;  MOSFET fast, silent, sirf DC"], 30, size=30)

im, d, m, y = base(W, H, None)
d.text((m, 250), "Full theory PDF → description link", font=font(66, "Bold"), fill=FG)
d.text((m, 370), "Agla video: Op-amp basics", font=font(56, "Bold"), fill=ACC)
d.text((m, 450), "Golden rules aur pehla amplifier", font=font(40, "Medium"), fill=FG)
d.text((m, 515), "Link screen pe hai →", font=font(40, "Medium"), fill=BLUE)
d.rounded_rectangle([1220, 640, 1820, 1000], 28, outline=MUT, width=3)
d.text((1520, 820), "Subscribe", font=font(64, "Bold"), fill=(255, 80, 80), anchor="mm")
scenes.append([(im, 9)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 440), "Pin: 40 mA", font=font(110, "Bold"), fill=FG)
d.text((m, 570), "Relay: 71 mA?", font=font(100, "Bold"), fill=ACC)
draw_parts(d, lambda v: int(v * 1.2), 0, 1000)
d.text((m, 1340), "Relay driver sahi tarike se", font=font(56, "Medium"), fill=ACC)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Formula", True)
d.text((SW // 2, 500), "I coil = 5 V / 70 Ω", font=font(76, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 660), "IB = 4 × IC / hFE", font=font(76, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 810), "RB = (5 − 0.75) / IB", font=font(70, "Bold"), fill=BLUE, anchor="mm")
d.text((SW // 2, 960), "Diode: cathode → +5 V", font=font(66, "Bold"), fill=BLUE, anchor="mm")
d.text((SW // 2, 1110), "Pick-up > Drop-out", font=font(56, "Medium"), fill=MUT, anchor="mm")
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Circuit", True)
yy = paste(im, f"{OUT}/circuit_short.png", 30, 420, 1020)
bullets(d, ["!Coil transistor ke collector pe", "Diode coil ke across, ulta"], m, yy + 40, SW - 2 * m, size=46)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Readings", True)
SROWS = [["Up", f"{SWEEP[k]['v']:.1f} V", SWEEP[k]["st"].split()[0]] for k in (3, 5)] + [["Down", f"{SWEEP[k]['v']:.1f} V", SWEEP[k]["st"].split()[0]] for k in (11, 12)]
table(d, 40, 380, SW - 80, ["Dir", "V coil", "Contact"], SROWS, "Sample readings, 5 V relay", size=48, rowh=120)
short.append([(im, 10)])

im, d, m, y = base(SW, SH, "Graphs", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 330, 1040)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 520), f"IB = 4 × {IC_SAT * 1e3:.1f} / {HFE_MIN}", font=font(62, "Medium"), fill=FG)
d.text((m, 600), f"= {IB_DES * 1e3:.2f} mA", font=font(120, "Bold"), fill=ACC)
d.text((m, 810), f"RB = 4.25 / {IB_DES * 1e3:.2f} mA", font=font(62, "Medium"), fill=FG)
d.text((m, 900), f"→ {RB_STD / 1000:g} kΩ", font=font(120, "Bold"), fill=ACC)
d.text((m, 1090), "Relay click ✓", font=font(70, "Bold"), fill=(80, 220, 140))
short.append([(im, 7)])

im, d, m, y = base(SW, SH, "Viva me pucha jaata hai", True)
d.text((m, 600), "Relay ke across", font=font(70, "Bold"), fill=ACC)
d.text((m, 690), "diode kyun?", font=font(70, "Bold"), fill=ACC)
bullets(d, ["Coil OFF hote hi ulta spike deta hai. Diode us current ko coil me hi ghuma deta hai."], m, 840, SW - 2 * m, size=52)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: Op-amp basics", font=font(52, "Medium"), fill=MUT)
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
