import os, subprocess, sys
from PIL import Image, ImageDraw
from common import (font, circuit, graph, draw_parts, ROWS, VCC, RL, RB, IC_SAT, IB_MIN, IB_DES, OD, HFE_MIN, RB_CALC, RB_STD, ON, P_ON, P_MAX,
                    P_LOAD, FORCED_B, WRONG, DMM_ROWS, VIN_HI, VBE_ON, VCE_SAT_DS)

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "ELECTRONIC COMPONENTS  •  05  •  BJT: NPN / PNP AS A SWITCH"
STAG = "COMPONENTS • 05"
NAME = "Comp05_BJT_Switch"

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
d.text((m, 230), "BJT as a Switch", font=font(100, "Bold"), fill=FG)
d.text((m, 355), "NPN / PNP, Base Resistor & Saturation", font=font(62, "Bold"), fill=FG)
d.text((m, 480), "Electronic Components  •  Part 05", font=font(46, "Medium"), fill=ACC)
d.text((m, 565), "4 mA se 100 mA ka load kaise chalta hai?", font=font(40, "Medium"), fill=MUT)
draw_parts(d, lambda v: int(v * 1.1), 930, 720)
d.text((m, 960), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: BJT ke pins pehchanna, multimeter se test karna, aur NPN ko switch bana ke 5 V signal se 100 mA load chalana",
    "Transistors: 2N2222A (NPN), BC547 (NPN), 2N2907A (PNP)",
    "RB = 1 kΩ, RL = 120 Ω / 2 W (12 V, 100 mA load ki jagah), 10 kΩ (galti dikhane ke liye)",
    "DC supply 0–5 V (input) aur 12 V (load), 2 milliammeter, voltmeter, DMM",
    "Breadboard, connecting wires"], 24, size=35)

def parts_extra(im, d, m, y):
    draw_parts(d, lambda v: int(v * 0.95), 1010, 420)

reveal("Theory", [
    "!BJT = current se control hone wala switch: chhota IB → bada IC  (IC = hFE × IB)",
    "Cutoff: VBE < 0.6 V → IB = 0, IC = 0 → switch OFF, VCE = pura supply",
    "Active: IC = hFE × IB, VCE beech me → aadha ON, transistor garam",
    "!Saturation: IB itna ki IC load se limit ho → VCE ≈ 0.2 V → switch ON",
    "NPN: base HIGH = ON, load upar (low-side);  PNP: base LOW = ON, load neeche (high-side)",
    "!Pinout part pe depend: BC547 = C-B-E, 2N2222A = E-B-C — datasheet dekho"], 38, extra=parts_extra, size=28)

def circ_steps():
    steps = []
    notes = ["Input: Vin → IB meter → RB 1 kΩ → base;  emitter seedha GND",
             "Output: 12 V → IC meter → load 120 Ω → collector;  voltmeter C aur E ke beech",
             "!Dono supplies ka GND common hona zaroori"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Circuit Diagram")
        yy = paste(im, f"{OUT}/circuit_dark.png", 330, 170, 1260)
        bullets(d, notes[:k], m, yy + 4, W - 2 * m, size=31, gap=4)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
circ_steps()

reveal("Procedure", [
    "Part A: datasheet se pinout dekho;  DMM diode mode: red probe base pe, black E aur C pe",
    "Part B: circuit banao, Vin = 0 se shuru, 12 V supply ON",
    "!Vin ko 0 se 5 V tak badhao; har step pe IB, IC aur VCE note karo",
    "Har reading se region pehchano: OFF, active ya saturation",
    "Part C: RB ki jagah 10 kΩ lagao, Vin = 5 V pe phir readings lo — farak dekho"], 30, size=34)

im, d, m, y = base(W, H, "Observation Tables (sample readings)")
d.text((m, y - 10), "Part A: DMM diode mode (NPN)", font=font(30, "Bold"), fill=BLUE)
table(d, m, y + 28, 640, ["Red", "Black", "Reading"], [list(r) for r in DMM_ROWS], None, size=25, rowh=58)
XB = m + 700
SHOW = [0, 2, 3, 4, 5, 6, 7, 8, 10]
d.text((XB, y - 10), f"Part B: RB = 1 kΩ, VCC = 12 V, RL = 120 Ω", font=font(30, "Bold"), fill=BLUE)
table(d, XB, y + 28, W - XB - m, ["Vin (V)", "IB (mA)", "IC (mA)", "VCE (V)", "Region"],
      [[f"{ROWS[k]['vin']:.1f}", f"{ROWS[k]['ib']:.3f}", f"{ROWS[k]['ic']:.1f}", f"{ROWS[k]['vce']:.2f}", ROWS[k]['reg'].split()[0]] for k in SHOW],
      None, size=25, rowh=58)
d.text((m, 700), f"Part C (galti): RB = 10 kΩ, Vin = 5 V", font=font(30, "Bold"), fill=BLUE)
d.multiline_text((m, 748), f"IB = {WRONG['ib']:.2f} mA\nIC = {WRONG['ic']:.1f} mA\nVCE = {WRONG['vce']:.2f} V\nP = {WRONG['p'] * 1e3:.0f} mW → garam!",
                 font=font(32, "Bold"), fill=ACC, spacing=14)
scenes.append([(im, 30)])

im, d, m, y = base(W, H, "Graphs: switch regions & heat")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

reveal("Calculation & Result", [
    f"IC(sat) = (12 − {VCE_SAT_DS:g}) / 120 = {IC_SAT * 1e3:.1f} mA;   IB(min) = IC / hFE(min) = {IC_SAT * 1e3:.1f} / {HFE_MIN} = {IB_MIN * 1e3:.2f} mA",
    f"Pakka saturation: IB = {OD} × IB(min) = {IB_DES * 1e3:.2f} mA;   RB = (5 − {VBE_ON:g}) / {IB_DES * 1e3:.2f} mA = {RB_CALC:.0f} Ω → {RB_STD / 1000:g} kΩ",
    f"Measured @ 5 V: IB = {ON['ib']:.2f} mA, IC = {ON['ic']:.1f} mA, VCE = {ON['vce']:.2f} V;  forced β = {FORCED_B:.0f}",
    f"Transistor me P = {ON['vce']:.2f} × {ON['ic']:.1f} mA = {P_ON * 1e3:.0f} mW;  load ko {P_LOAD:.2f} W",
    f"Worst case (aadha ON): P = VCC² / 4RL = {P_MAX * 1e3:.0f} mW — isi liye switch ko beech me mat chhodo",
    f"!Result: 1 kΩ RB se 5 V signal ne {ON["ic"]:.1f} mA load poora ON kiya, transistor me sirf {P_ON * 1e3:.0f} mW"], 34, size=29)

reveal("Precautions & Common Mistakes", [
    "!Galti: base pe resistor nahi — 5 V seedha base pe, BE junction jal jaata hai",
    f"!Galti: RB bahut bada (10 kΩ) — transistor saturate nahi hota, VCE {WRONG['vce']:.1f} V, {WRONG['p'] * 1e3:.0f} mW garmi",
    "!Galti: BC547 ka pinout 2N2222A pe maan liya — C aur E ulte lag jaate hain",
    "!Galti: relay / motor ke across flyback diode nahi — OFF hote hi spike se transistor kharab",
    "Galti: Arduino aur 12 V supply ka GND alag — base current ka raasta hi nahi"], 30, size=31)

reveal("Viva Questions", [
    "Q1. Switch ke liye BJT kin regions me?  → cutoff (OFF) aur saturation (ON)",
    "Q2. Saturation me VCE kitna?  → lagbhag 0.1–0.3 V",
    f"Q3. RB design ke liye kaun sa hFE?  → minimum hFE ({HFE_MIN}), phir 3–5 guna overdrive",
    "Q4. NPN aur PNP switch me farak?  → NPN base HIGH pe ON (low-side), PNP base LOW pe ON (high-side)",
    "Q5. Active region me transistor garam kyun?  → VCE aur IC dono bade, P = VCE × IC"], 30, size=31)

im, d, m, y = base(W, H, None)
d.text((m, 330), "Full theory PDF → description link", font=font(72, "Bold"), fill=FG)
d.text((m, 460), "Next: MOSFET — voltage se chalne wala switch", font=font(50, "Medium"), fill=ACC)
d.text((m, 560), "Components series chal rahi hai — subscribe kar lo", font=font(42, "Medium"), fill=MUT)
scenes.append([(im, 7)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 440), "4 mA se", font=font(110, "Bold"), fill=FG)
d.text((m, 570), "100 mA ON?", font=font(100, "Bold"), fill=ACC)
draw_parts(d, lambda v: int(v * 1.12), 40, 860)
d.text((m, 1260), "Transistor as a switch", font=font(60, "Medium"), fill=ACC)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Formula", True)
d.text((SW // 2, 500), "IC = (VCC − 0.2) / RL", font=font(76, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 660), "IB(min) = IC / hFE", font=font(76, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 810), "RB = (Vin − 0.75) / IB", font=font(70, "Bold"), fill=BLUE, anchor="mm")
d.text((SW // 2, 960), "IB = 4 × IB(min)", font=font(70, "Bold"), fill=BLUE, anchor="mm")
d.text((SW // 2, 1110), "ON: VCE ≈ 0.2 V", font=font(56, "Medium"), fill=MUT, anchor="mm")
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Circuit", True)
yy = paste(im, f"{OUT}/circuit_short.png", 30, 420, 1020)
bullets(d, ["!Load collector pe, emitter GND pe", "Dono supplies ka GND common"], m, yy + 40, SW - 2 * m, size=46)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Readings", True)
SROWS = [[f"{ROWS[k]['vin']:.0f} V" if k in (0, 10) else f"{ROWS[k]['vin']:.1f} V", f"{ROWS[k]['ic']:.1f} mA", f"{ROWS[k]['vce']:.2f} V"] for k in (0, 5, 7, 10)]
table(d, 40, 380, SW - 80, ["Vin", "IC", "VCE"], SROWS, "Sample readings, RB = 1 kΩ", size=48, rowh=120)
short.append([(im, 10)])

im, d, m, y = base(SW, SH, "Graphs", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 330, 1040)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 520), f"IB = 4 × {IC_SAT * 1e3:.0f} / {HFE_MIN}", font=font(62, "Medium"), fill=FG)
d.text((m, 600), f"= {IB_DES * 1e3:.1f} mA", font=font(120, "Bold"), fill=ACC)
d.text((m, 810), f"RB = 4.25 / {IB_DES * 1e3:.1f} mA", font=font(62, "Medium"), fill=FG)
d.text((m, 900), f"→ {RB_STD / 1000:g} kΩ", font=font(120, "Bold"), fill=ACC)
d.text((m, 1090), f"VCE = {ON['vce']:.2f} V ✓", font=font(70, "Bold"), fill=(80, 220, 140))
short.append([(im, 7)])

im, d, m, y = base(SW, SH, "Viva me pucha jaata hai", True)
d.text((m, 600), "Switch ke liye", font=font(70, "Bold"), fill=ACC)
d.text((m, 690), "kaun se regions?", font=font(70, "Bold"), fill=ACC)
bullets(d, ["Cutoff = OFF, Saturation = ON. Active me transistor garam hota hai."], m, 840, SW - 2 * m, size=52)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: MOSFET switch", font=font(52, "Medium"), fill=MUT)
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
