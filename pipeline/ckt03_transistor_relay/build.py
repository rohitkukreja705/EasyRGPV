import os, subprocess, sys
from PIL import Image, ImageDraw
from common import (font, circuit, graph, STATES, ON, OFF, SWEEP, SH_ROWS, VCC, V_GPIO, VOH_MIN, R_COIL_DS, R_COIL, P_COIL,
                    V_PICK, V_DROP, PULL_IN_MAX, DROP_OUT_MIN, HFE_MIN, IC_NEED, IC_NEED_WC, IB_MIN, IB_DES, RB_CALC, RB, IB_ACT,
                    IB_WC, IC_AVAIL_WC, OD_WC, OD, V_EMITTER_COIL, VCE_CLAMP, VCEO, P_Q, VIN_PICK, VIN_DROP, VIN_SAT, FAN_I, VBE_ON, VCE_SAT_DS)

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "BASIC CIRCUITS  •  03  •  TRANSISTOR SWITCH DRIVING A RELAY"
STAG = "BASIC CIRCUITS • 03"
NAME = "Ckt03_Transistor_Relay"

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

RED = (255, 107, 107); GRN = (80, 220, 140)
def ua(x): return f"{x * 1000:.0f} µA" if x < 1 else f"{x:.2f} mA"

# 1 title
im, d, m, y = base(W, H, None)
d.text((m, 230), "Transistor Switch", font=font(96, "Bold"), fill=FG)
d.text((m, 350), "se 12 V Relay chalao", font=font(66, "Bold"), fill=FG)
d.text((m, 470), "Basic Circuits  •  Part 03", font=font(46, "Medium"), fill=ACC)
d.text((m, 555), "ESP32 ka pin sirf 3.3 V deta hai. Relay ko 12 V chahiye. Beech me ek BC547.", font=font(36, "Medium"), fill=MUT)
paste(im, f"{OUT}/circuit_short.png", 900, 600, 960)
d.text((m, 960), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: 3.3 V logic (ESP32 GPIO) se BC547 switch design karke 12 V relay aur 12 V fan chalana; RB worst case ke liye nikalna",
    "12 V relay (SRD-12VDC type: coil 400 Ω, 0.36 W, contacts 10 A 30 VDC)",
    "BC547 NPN, RB = 2.2 kΩ, 1N4007 diode, 12 V DC fan (0.2 A)",
    "12 V DC supply, ESP32 board (ya 0–5 V variable supply), breadboard",
    "Digital multimeter (V, mA), CRO optional (flyback dekhne ke liye)"], 24, size=33)

def th_extra(im, d, m, y):
    d.rounded_rectangle([1180, y + 10, 1850, y + 480], 24, outline=ACC, width=3)
    d.text((1515, y + 60), "IC = (12 − 0.2) / 400", font=font(36, "Bold"), fill=FG, anchor="mm")
    d.text((1515, y + 115), f"= {IC_NEED * 1e3:.1f} mA", font=font(40, "Bold"), fill=ACC, anchor="mm")
    d.text((1515, y + 200), "IB(min) = IC / hFE(min)", font=font(34, "Bold"), fill=FG, anchor="mm")
    d.text((1515, y + 280), "IB = 4 × IB(min)", font=font(36, "Bold"), fill=FG, anchor="mm")
    d.text((1515, y + 360), "RB = (Vin − 0.75) / IB", font=font(36, "Bold"), fill=ACC, anchor="mm")
    d.text((1515, y + 430), "Saturation: VCE ≈ 0.1 V", font=font(32, "Bold"), fill=GRN, anchor="mm")

reveal("Theory", [
    "!Problem: GPIO 3.3 V, max kuch mA; coil ko 12 V aur ~30 mA chahiye — pin seedha nahi chala sakta",
    "NPN low-side switch: coil +12 V aur collector ke beech, emitter ground pe",
    "Chhota base current (~1 mA) → bada collector current (~30 mA): transistor = current-controlled switch",
    "!Switch ke liye saturation chahiye: IB ko IC/hFE(min) se 3–5 guna rakho, taaki VCE ≈ 0.1 V aur transistor thanda rahe",
    "Coil ek inductor hai: OFF hote hi ulta spike — 1N4007 (cathode +12 V pe) usse 12.75 V pe clamp karta hai",
    "Coil aur contacts electrically alag: low-voltage side safe, contacts pe 12 V fan (ya rating ke andar bada load)"], 50, extra=th_extra, size=29)

def circ_steps():
    steps = []
    notes = ["GPIO → RB 2.2 kΩ → base;  coil +12 V se collector tak;  1N4007 coil ke across, band (cathode) +12 V ki taraf",
             "!ESP32 ka GND aur 12 V supply ka minus jodo — common ground ke bina base current ka raasta hi nahi",
             "COM +12 V pe, NO → fan → GND;  NC khaali (fan sirf relay ON pe chale)"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Circuit Diagram")
        yy = paste(im, f"{OUT}/circuit_dark.png", 400, 160, 1120)
        bullets(d, notes[:k], m, yy + 2, W - 2 * m, size=30, gap=2)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
circ_steps()

reveal("Procedure", [
    f"DMM se coil resistance naapo (sample {R_COIL:.0f} Ω, spec 400 Ω ±10 %); relay ke COM-NC pe beep check karo",
    "Circuit banao, supply ON se pehle diode ki direction aur common GND dobara dekho",
    "GPIO LOW (0 V): VBE, IB, VCE, coil voltage note karo → relay OFF, fan band",
    "GPIO HIGH (3.3 V): wahi readings → click, fan chalu;  VCE ≈ 0.1 V aana chahiye",
    "!GPIO ki jagah variable supply 0 → 3.3 V dheere badhao: kis Vin pe click hua? Phir ghatao: kis Vin pe chhoda?"], 34, size=31)

def obs():
    im, d, m, y = base(W, H, "Observation Table (sample readings)")
    yy = table(d, m, y - 10, W - 2 * m, ["GPIO", "VBE", "IB", "IC", "VCE", "V coil", "Relay / Fan"],
               [[f"{r['vin']:.1f} V", f"{r['vbe']:.2f} V", ua(r["ib"]) if r["ib"] else "0", f"{r['ic']:.1f} mA", f"{r['vce']:.2f} V", f"{r['vcoil']:.2f} V",
                 ("ON, chalu" if r["ic"] else "OFF, band")] for r in STATES], None, size=30, rowh=62)
    rows = [r for r in SWEEP if r["vin"] in (0.6, 0.7, 0.8, 0.85, 0.9, 1.5, 3.3)]
    table(d, m, yy + 30, W - 2 * m, ["Vin (sweep)", "IB", "IC (mA)", "VCE (V)", "V coil (V)", "Relay"],
          [[f"{r['vin']:.2f} V", ua(r["ib"]), f"{r['ic']:.1f}", f"{r['vce']:.2f}", f"{r['vcoil']:.2f}", r["st"]] for r in rows], None, size=28, rowh=56)
    d.text((W // 2, 1030), f"Click ON ≈ {VIN_PICK:.2f} V (coil {V_PICK} V),  wapas OFF ≈ {VIN_DROP:.2f} V (coil {V_DROP} V)", font=font(30, "Bold"), fill=ACC, anchor="mm")
    scenes.append([(im, 30)])
obs()

im, d, m, y = base(W, H, "Graph: Vin vs coil voltage  +  worst-case margin")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

reveal("Calculation & Result", [
    f"IC = (12 − 0.2)/400 = {IC_NEED * 1e3:.1f} mA;  IB(min) = {IC_NEED * 1e3:.1f}/110 = {IB_MIN * 1e3:.3f} mA;  ×4 = {IB_DES * 1e3:.2f} mA",
    f"RB = (3.3 − 0.75)/{IB_DES * 1e3:.2f} mA = {RB_CALC / 1e3:.2f} kΩ → standard 2.2 kΩ (chhota RB = zyada IB, safe side)",
    f"Actual IB = 2.55/2.2k = {IB_ACT * 1e3:.2f} mA (reading {ON['ib']:.2f});  VCE {ON['vce']:.2f} V → saturation ✓",
    f"Worst case: GPIO {VOH_MIN:.2f} V, hFE 110 → IB {IB_WC * 1e3:.2f} mA → hFE × IB = {IC_AVAIL_WC * 1e3:.1f} mA vs chahiye {IC_NEED_WC * 1e3:.1f} mA ({OD_WC:.1f}×) ✓",
    f"Transistor me heat: {ON['ic']:.1f} mA × {ON['vce']:.2f} V = {P_Q:.1f} mW (limit 500 mW);  coil {P_COIL:.2f} W",
    f"!Result: 3.3 V GPIO se 12 V relay saaf switch hua — click {VIN_PICK:.2f} V pe, release {VIN_DROP:.2f} V pe, ON me VCE {ON['vce']:.2f} V"], 48, size=29)

reveal("Precautions & Common Mistakes", [
    "!Galti: diode ulta (band GND/collector side) — transistor ON hote hi diode 12 V ko short karega, diode/transistor jal sakte hain",
    "!Galti: ESP32 GND aur 12 V ka minus nahi joda — base current loop hi nahi banega, relay kabhi click nahi karega",
    f"Galti: relay emitter me lagaya — coil ko sirf ~{V_EMITTER_COIL:.2f} V milega (3.3 − 0.75), pick-up {V_PICK} V se bahut kam",
    "Galti: RB hi nahi lagaya — base-emitter seedha diode, GPIO pin overload",
    "230 V load sirf sahi wiring, insulation aur supervision ke saath; lab me 12 V load se test karo"], 38, size=30)

reveal("Viva Questions", [
    "Q1. Relay ko seedha GPIO se kyun nahi chalate?  → 3.3 V aur kuch mA; coil ko 12 V, 30 mA",
    "Q2. Transistor switch kis region me kaam karta hai?  → OFF = cut-off, ON = saturation",
    "Q3. Flyback diode kyun?  → coil OFF hote hi ulta EMF; diode use clamp karta hai, VCEO 45 V bachata hai",
    "Q4. RB nikalte waqt hFE(min) kyun lete hain?  → har BC547 ka hFE alag; worst case pe bhi saturation chahiye",
    "Q5. Common ground kyun?  → base current GPIO se nikal kar emitter se ESP32 GND tak wapas jaata hai"], 30, size=29)

im, d, m, y = base(W, H, None)
d.text((m, 250), "Full theory PDF → description link", font=font(66, "Bold"), fill=FG)
d.text((m, 370), "Agla video: 555 Astable LED Blinker", font=font(56, "Bold"), fill=ACC)
d.text((m, 450), "Ek 555, do resistor, ek capacitor — LED khud blink karegi", font=font(40, "Medium"), fill=FG)
d.text((m, 515), "Link screen pe hai →", font=font(40, "Medium"), fill=BLUE)
d.rounded_rectangle([1220, 640, 1820, 1000], 28, outline=MUT, width=3)
d.text((1520, 820), "Subscribe", font=font(64, "Bold"), fill=(255, 80, 80), anchor="mm")
scenes.append([(im, 9)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 440), "3.3 V pin", font=font(120, "Bold"), fill=FG)
d.text((m, 580), "12 V relay?", font=font(120, "Bold"), fill=ACC)
d.text((m, 740), "beech me sirf ek BC547", font=font(62, "Medium"), fill=FG)
paste(im, f"{OUT}/circuit_short.png", 30, 860, 1020)
d.text((m, 1730), "RB kitna lagega?", font=font(64, "Bold"), fill=RED)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Formula", True)
d.text((SW // 2, 470), "IC = 11.8 / 400", font=font(84, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 580), f"= {IC_NEED * 1e3:.1f} mA", font=font(84, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 740), "IB = 4 × IC / 110", font=font(76, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 850), f"= {IB_DES * 1e3:.2f} mA", font=font(76, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 1010), "RB = 2.55 V / IB", font=font(76, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 1130), f"= {RB_CALC / 1e3:.2f}k → 2.2 kΩ", font=font(84, "Bold"), fill=ACC, anchor="mm")
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Circuit", True)
yy = paste(im, f"{OUT}/circuit_short.png", 20, 400, 1040)
bullets(d, ["!Diode ka band +12 V ki taraf", "ESP32 GND = 12 V ka minus (common)"], m, yy + 40, SW - 2 * m, size=46)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Readings", True)
table(d, 40, 380, SW - 80, ["GPIO", "IC", "VCE", "Relay"],
      [[f"{r['vin']:.1f} V", f"{r['ic']:.1f} mA", f"{r['vce']:.2f} V", "ON" if r["ic"] else "OFF"] for r in STATES], "Sample readings (DMM)", size=50, rowh=140)
d.text((m, 1000), f"Click ON at Vin ≈ {VIN_PICK:.2f} V", font=font(62, "Bold"), fill=ACC)
d.text((m, 1100), f"Release at ≈ {VIN_DROP:.2f} V", font=font(62, "Bold"), fill=BLUE)
short.append([(im, 10)])

im, d, m, y = base(SW, SH, "Graph", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 330, 1040)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 520), "Worst case me bhi de sakta:", font=font(62, "Medium"), fill=FG)
d.text((m, 600), f"{IC_AVAIL_WC * 1e3:.1f} mA", font=font(120, "Bold"), fill=ACC)
d.text((m, 760), f"vs chahiye {IC_NEED_WC * 1e3:.1f} mA", font=font(72, "Bold"), fill=RED)
d.text((m, 900), f"VCE {ON['vce']:.2f} V, heat {P_Q:.1f} mW", font=font(62, "Bold"), fill=GRN)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Viva me pucha jaata hai", True)
d.text((m, 600), "Relay ke across", font=font(76, "Bold"), fill=ACC)
d.text((m, 695), "diode kyun?", font=font(76, "Bold"), fill=ACC)
bullets(d, ["Coil OFF hote hi ulta spike deti hai. Diode use 12.75 V pe rok leta hai, transistor bach jaata hai."], m, 860, SW - 2 * m, size=50)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: 555 LED Blinker", font=font(52, "Medium"), fill=MUT)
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
