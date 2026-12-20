import os, subprocess, sys
from PIL import Image, ImageDraw
from common import *

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "BASIC CIRCUITS  •  07  •  H-BRIDGE MOTOR DRIVER (L293D)"
STAG = "BASIC CIRCUITS • 07"
NAME = "Ckt07_HBridge_Motor"

circuit(f"{OUT}/circuit_dark.png")
circuit(f"{OUT}/circuit_short.png", label=False)
circuit(f"{OUT}/bridge_fwd.png", label=False, mode="bridge", state="fwd")
circuit(f"{OUT}/bridge_rev.png", label=False, mode="bridge", state="rev")
circuit(f"{OUT}/ic_only.png", label=False, mode="ic")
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

def sv(x): return '—' if x is None else ('0 V' if x == 0 else f'{x:+.1f} V')

# 1 title
im, d, m, y = base(W, H, None)
d.text((m, 220), "H-Bridge Motor Driver", font=font(100, "Bold"), fill=FG)
d.text((m, 345), "L293D se motor aage-peeche", font=font(68, "Bold"), fill=FG)
d.text((m, 465), "Basic Circuits  •  Part 07", font=font(46, "Medium"), fill=ACC)
d.text((m, 550), "Battery ulti kiye bina motor ulta kaise ghoome?", font=font(36, "Medium"), fill=MUT)
paste(im, f"{OUT}/circuit_short.png", 1000, 500, 880)
d.text((m, 960), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: H-bridge ka 4-switch concept samajhna; L293D se DC motor ko forward, reverse, brake aur coast karana; motor voltage naap ke IC ka drop nikalna",
    "L293D IC (16-pin, built-in clamp diodes), breadboard, wires",
    "Small DC motor (Ra = 8 Ω, DMM se naapa), 9 V supply (motor) + 5 V (logic)",
    "Arduino Uno (D7, D8 direction, D9 PWM) — ya 3 slide switches",
    "Digital multimeter (DC V aur DC A range)"], 26, size=32)

def th_extra(im, d, m, y):
    d.rounded_rectangle([1180, y + 10, 1850, y + 540], 24, outline=ACC, width=3)
    d.text((1515, y + 60), "Truth table (EN = 1)", font=font(30, "Bold"), fill=BLUE, anchor="mm")
    rows = [("IN1 IN2", "Motor", ACC), ("1   0", "Forward", GRN), ("0   1", "Reverse", GRN), ("0   0", "Brake", RED), ("1   1", "Brake", RED), ("EN = 0", "Coast", MUT)]
    for k, (a, b, c) in enumerate(rows):
        yy = y + 125 + k * 62
        d.text((1340, yy), a, font=font(32, "Bold"), fill=FG if k else ACC, anchor="mm")
        d.text((1680, yy), b, font=font(32, "Bold"), fill=c, anchor="mm")
    d.text((1515, y + 500), "Motor V = 9 − 2.4 = 6.6 V", font=font(30, "Bold"), fill=ACC, anchor="mm")

reveal("Theory", [
    "!DC motor ki direction = current ki direction. Ulta ghumana hai to motor ke terminals pe voltage ulta karna padega",
    "H-bridge: 4 switch, beech me motor — 'H' jaisa shape. S1 + S4 ON → current A se B → forward",
    "S3 + S2 ON → current B se A → reverse. Battery wahi, sirf switches badle",
    "!Kabhi S1 + S2 (ek hi side ke upar-neeche) ON mat karo: 9 V seedha GND = short (shoot-through)",
    "L293D me 2 aise H-bridge (4 half-bridge) ready hain; har OUT ya H hai ya L, isliye same-side short andar hi ruk jaata hai",
    "EN = 0 → outputs open (coast). EN pe PWM → speed control. Andar ke transistors ~2.4 V kha jaate hain"], 52, extra=th_extra, size=29)

def circ_steps():
    steps = []
    notes = ["!Left: concept — S1 + S4 ON, current A → B, motor forward",
             "Right: L293D — pin 2 IN1 ← D7, pin 7 IN2 ← D8, pin 1 EN1 ← D9 (PWM); motor pin 3 aur 6 ke beech",
             "Pin 8 VS = +9 V (motor), pin 16 VCC1 = +5 V (logic), pin 4, 5, 12, 13 GND — sab GND common"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Circuit Diagram")
        yy = paste(im, f"{OUT}/circuit_dark.png", 420, 160, 1080)
        bullets(d, notes[:k], m, yy + 2, W - 2 * m, size=29, gap=2)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
circ_steps()

reveal("Procedure", [
    f"Motor ke terminals pe DMM (Ω range) lagao: Ra = {RA:.0f} Ω note karo",
    "Supply OFF rakh ke circuit banao; IC ka notch upar, pin 8 pe 9 V, pin 16 pe 5 V, sab GND joDo",
    "EN1 = 1 (D9 HIGH). IN1 = 1, IN2 = 0 → DMM se OUT1–OUT2 voltage aur series ammeter se current naapo",
    "IN1 = 0, IN2 = 1 karo — voltage ka sign ulta aur direction dekho",
    "!Phir 0-0, 1-1 (brake) aur EN = 0 (coast) try karo: motor kitni jaldi rukti hai, compare karo"], 34, size=31)

def obs():
    im, d, m, y = base(W, H, "Observation Table (sample readings, VS = 9 V)")
    rows = [[str(q["en"]), str(q["a"]), str(q["b"]), f"{q['o1']} / {q['o2']}", sv(q["vm"]), f"{q['i'] * 1000:.0f} mA", q["st"]] for q in TT]
    yy = table(d, m, y - 10, W - 2 * m, ["EN", "IN1", "IN2", "OUT1/2", "V motor", "I", "Motor"], rows, None, size=29, rowh=66)
    d.text((m, yy + 22), "H = high (≈ 7.7 V), L = low (≈ 1.1 V), Z = open — current motor ke no-load par", font=font(30, "Medium"), fill=MUT)
    d.text((m, yy + 80), f"Forward: OUT1 {OUT_H:.1f} V − OUT2 {OUT_L:.1f} V = {VM:.1f} V  •  speed ≈ {RPM:.0f} rpm", font=font(32, "Bold"), fill=ACC)
    d.text((m, yy + 135), f"9 V me se {V_DROP:.1f} V L293D ke andar — motor ko sirf {VM:.1f} V ({EFF * 100:.0f} %)", font=font(32, "Bold"), fill=GRN)
    scenes.append([(im, 30)])
obs()

im, d, m, y = base(W, H, "Graph: direction sequence  +  supply vs motor voltage")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

reveal("Calculation & Result", [
    f"Motor voltage = VS − (high drop + low drop) = 9 − ({V_HI_DROP} + {V_LO_DROP}) = {VM:.1f} V",
    f"Back EMF = {VM:.1f} − {I0:.2f} × {RA:.0f} = {VM - I0 * RA:.2f} V → speed = {VM - I0 * RA:.2f} / {KE} = {RPM:.0f} rpm",
    f"Power: motor {VM:.1f} × {I0:.2f} = {P_MOT:.2f} W,  IC me {V_DROP:.1f} × {I0:.2f} = {P_IC:.2f} W garmi",
    f"Shaft pakad lo (stall): I ≈ {VM:.1f} / {RA:.0f} = {I_STALL:.2f} A — L293D ka limit {I_CONT} A continuous!",
    f"5 V supply pe motor ko sirf {SUP[0]['vm']:.1f} V ({SUP[0]['pct']} %), 12 V pe {SUP[2]['vm']:.1f} V",
    "!Result: IN1/IN2 badalte hi motor voltage +6.6 V ↔ −6.6 V hua, direction ulti; brake jaldi roka, coast dheere"], 48, size=29)

reveal("Precautions & Common Mistakes", [
    "!Galti: Arduino ka GND aur 9 V battery ka (−) alag — logic float, motor random. GND common karo",
    "Galti: motor Arduino ke 5 V pin se chalayi — board reset hota hai. Motor ko alag supply (pin 8)",
    f"Galti: 5 V supply pe 5 V motor — L293D 2.4 V kha leta hai, motor ko sirf {SUP[0]['vm']:.1f} V",
    f"Galti: bada motor (stall {I_STALL:.2f} A) — 600 mA se upar IC garam; bade motor ke liye L298N / MOSFET bridge",
    "Galti: discrete bridge me S1 + S2 ek saath ON — shoot-through, transistor jal jaata hai. L293 (bina D) me diodes lagao"], 38, size=30)

reveal("Viva Questions", [
    "Q1. Ise H-bridge kyun kehte hain?  → 4 switch aur beech me motor ka shape 'H' jaisa",
    "Q2. Shoot-through kya hai?  → ek hi leg ke upar-neeche dono switch ON: supply short",
    "Q3. Brake aur coast me farak?  → brake: dono terminal same voltage, motor turant rukti; coast: open, dheere",
    "Q4. L293D me 'D' kya hai?  → andar flyback (clamp) diodes; motor ka back-EMF spike sambhalte hain",
    "Q5. Speed kaise badlein?  → EN pin pe PWM: duty cycle zyada = average power zyada"], 30, size=29)

im, d, m, y = base(W, H, None)
d.text((m, 250), "Full theory PDF → description link", font=font(66, "Bold"), fill=FG)
d.text((m, 370), "Agla video: 5 V Regulated Power Supply", font=font(56, "Bold"), fill=ACC)
d.text((m, 450), "230 V AC se steady 5 V DC: transformer, bridge, 7805", font=font(40, "Medium"), fill=FG)
d.text((m, 515), "Link screen pe hai →", font=font(40, "Medium"), fill=BLUE)
d.rounded_rectangle([1220, 640, 1820, 1000], 28, outline=MUT, width=3)
d.text((1520, 820), "Subscribe", font=font(64, "Bold"), fill=(255, 80, 80), anchor="mm")
scenes.append([(im, 9)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 440), "Battery wahi,", font=font(100, "Bold"), fill=FG)
d.text((m, 570), "motor ulti!", font=font(110, "Bold"), fill=ACC)
d.text((m, 730), "H-bridge ka jaadu", font=font(62, "Medium"), fill=FG)
paste(im, f"{OUT}/bridge_fwd.png", 190, 830, 700)
d.text((m, 1730), "4 switch ka khel", font=font(70, "Bold"), fill=RED)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Rule", True)
d.text((SW // 2, 470), "S1 + S4 ON", font=font(90, "Bold"), fill=GRN, anchor="mm")
d.text((SW // 2, 590), "→ Forward", font=font(80, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 800), "S3 + S2 ON", font=font(90, "Bold"), fill=GRN, anchor="mm")
d.text((SW // 2, 920), "→ Reverse", font=font(80, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 1130), "S1 + S2 = SHORT!", font=font(84, "Bold"), fill=RED, anchor="mm")
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Circuit: L293D", True)
paste(im, f"{OUT}/ic_only.png", 30, 380, 1020)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Readings (9 V)", True)
table(d, 40, 380, SW - 80, ["IN1 IN2", "V motor", "Motor"],
      [[f"{q['a']}  {q['b']}" if q["en"] else "EN = 0", sv(q["vm"]), q["st"].split(" (")[0]] for q in TT],
      "sample readings, EN = 1 jab tak likha na ho", size=44, rowh=120)
d.text((m, 1250), "9 V me se 2.4 V IC me!", font=font(64, "Bold"), fill=ACC)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Graph", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 330, 1040)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 520), "IN1 = 1, IN2 = 0", font=font(62, "Medium"), fill=FG)
d.text((m, 610), f"+{VM:.1f} V", font=font(120, "Bold"), fill=GRN)
d.text((m, 760), "forward", font=font(56, "Bold"), fill=GRN)
d.text((m, 880), f"−{VM:.1f} V", font=font(120, "Bold"), fill=RED)
d.text((m, 1030), "IN1 = 0, IN2 = 1: reverse", font=font(56, "Bold"), fill=RED)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Viva me pucha jaata hai", True)
d.text((m, 600), "Brake aur coast", font=font(80, "Bold"), fill=ACC)
d.text((m, 700), "me farak?", font=font(80, "Bold"), fill=ACC)
bullets(d, ["Brake: dono terminal same voltage — motor turant rukti. Coast: EN = 0, motor dheere apne aap rukti."], m, 860, SW - 2 * m, size=50)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: 5 V Regulated Power Supply", font=font(48, "Medium"), fill=MUT)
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
