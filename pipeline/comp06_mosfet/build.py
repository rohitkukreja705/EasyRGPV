import os, subprocess, sys
from PIL import Image, ImageDraw
from common import (font, circuit, graph, draw_parts, ROWS, VDD, RL, RG, RPD, VTH, ON, VGS_ON, RDS_ON, ID_ON, VDS_ON, P_ON, P_LOAD, P_MAX,
                    TRISE_ON, TRISE_MAX, TJ_MAX_HALF, TJMAX, RTHJA, IG_PEAK, I_PD, DMM_ROWS, BJT_IMAX, DS_WORST_ON)

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "ELECTRONIC COMPONENTS  •  06  •  MOSFET AS A SWITCH"
STAG = "COMPONENTS • 06"
NAME = "Comp06_MOSFET"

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



LIN = max((r for r in ROWS if r["reg"].startswith("Linear")), key=lambda r: r["p"])
# 1 title
im, d, m, y = base(W, H, None)
d.text((m, 230), "MOSFET as a Switch", font=font(100, "Bold"), fill=FG)
d.text((m, 355), "Logic-level, Gate Resistor & RDS(on)", font=font(62, "Bold"), fill=FG)
d.text((m, 480), "Electronic Components  •  Part 06", font=font(46, "Medium"), fill=ACC)
d.text((m, 565), "Gate current zero, phir bhi 1 A ka load ON?", font=font(40, "Medium"), fill=MUT)
draw_parts(d, lambda v: int(v * 1.05), 920, 760)
d.text((m, 960), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Aim & Apparatus", [
    "!Aim: MOSFET ke pins pehchanna, DMM se test karna, aur N-channel MOSFET se 5 V signal pe 12 V / 1 A load switch karna",
    "MOSFET: IRLZ44N (logic-level N-ch); comparison ke liye IRF540N (standard)",
    "RG = 220 Ω (gate), 10 kΩ pull-down, RL = 12 Ω / 25 W (12 V, 1 A load ki jagah)",
    "DC supply 0–5 V (gate) aur 12 V / 2 A (load), DC ammeter 0–2 A, 2 voltmeter, DMM",
    "Breadboard (sirf gate side), load side pe moti wires / screw terminal"], 24, size=35)

def parts_extra(im, d, m, y):
    draw_parts(d, lambda v: int(v * 0.95), 1000, 440)

reveal("Theory", [
    "!MOSFET = voltage se chalne wala switch: gate pe VGS, DC gate current ≈ 0",
    f"VGS < Vth (~1–2 V): channel nahi → OFF;  VGS thoda upar: linear → aadha ON, garam",
    "!VGS kaafi upar: channel poora → ON, ek chhota resistor RDS(on) (IRLZ44N: 25 mΩ @ 5 V)",
    "Gate andar se ek capacitor (~1.7 nF) — isliye RG aur pull-down lagate hain",
    "N-ch: low-side, gate HIGH = ON;  P-ch: high-side, gate source se neeche = ON",
    "!Logic-level (IRLZ44N) ka RDS(on) 4–5 V pe rated; IRF540N ka sirf 10 V pe"], 40, extra=parts_extra, size=28)

def circ_steps():
    steps = []
    notes = ["Gate: Vin → RG 220 Ω → gate;  10 kΩ gate se source;  voltmeter G–S (VGS)",
             "Load: 12 V → ammeter → RL 12 Ω → drain;  source seedha GND;  voltmeter D–S",
             "!Dono supplies ka GND common, load current wali wires moti"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Circuit Diagram")
        yy = paste(im, f"{OUT}/circuit_dark.png", 330, 170, 1260)
        bullets(d, notes[:k], m, yy + 4, W - 2 * m, size=31, gap=4)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
circ_steps()

reveal("Procedure", [
    "Part A: DMM diode mode: red S pe, black D pe → body diode ~0.5 V; baaki OL",
    "Gate trick: red G pe, black S pe (gate charge) → ab D–S chalega; G–S short karo → phir OFF",
    "Part B: circuit banao, Vin = 0, phir 12 V supply ON",
    "!Vin 0 → 5 V tak badhao; har step pe VGS, ID aur VDS note karo",
    "!Linear region (VGS ≈ 1.7–2 V) pe zyada der mat ruko — MOSFET garam hota hai"], 32, size=33)

im, d, m, y = base(W, H, "Observation Tables (sample readings)")
d.text((m, y - 10), "Part A: DMM diode mode (N-ch)", font=font(30, "Bold"), fill=BLUE)
table(d, m, y + 28, 640, ["Red", "Black", "Reading"], [list(r) for r in DMM_ROWS[:4]], None, size=25, rowh=58)
d.multiline_text((m, y + 340), f"Gate charge kiya → D–S {DMM_ROWS[4][2]}\nG–S short kiya → D–S {DMM_ROWS[5][2]}",
                 font=font(26, "Bold"), fill=ACC, spacing=12)
XB = m + 700
SHOW = [0, 2, 4, 5, 6, 7, 8, 10, 12]
d.text((XB, y - 10), "Part B: VDD = 12 V, RL = 12 Ω, IRLZ44N", font=font(30, "Bold"), fill=BLUE)
table(d, XB, y + 28, W - XB - m, ["Vin (V)", "VGS (V)", "ID (A)", "VDS (V)", "Region"],
      [[f"{ROWS[k]['vin']:.1f}", f"{ROWS[k]['vgs']:.2f}", f"{ROWS[k]['id']:.3f}", f"{ROWS[k]['vds']:.3f}" if ROWS[k]['vds'] < 1 else f"{ROWS[k]['vds']:.2f}",
        ROWS[k]['reg'].split()[0]] for k in SHOW], None, size=25, rowh=58)
d.text((XB, y + 28 + 58 * 10 + 14), "Gate DC current: µA meter pe 0.00 (datasheet IGSS ≤ 100 nA)", font=font(24, "Medium"), fill=MUT)
scenes.append([(im, 32)])

im, d, m, y = base(W, H, "Graphs: switch regions & heat")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

reveal("Calculation & Result", [
    f"RDS(on) @ VGS = {VGS_ON:.2f} V = VDS / ID = {ON['vds'] * 1e3:.0f} mV / {ON['id']:.3f} A ≈ {RDS_ON * 1e3:.0f} mΩ  (datasheet max 25 mΩ ✓)",
    f"ID = {VDD:g} / ({RL:g} + {RDS_ON:.3f}) = {ID_ON:.3f} A;   P(MOSFET) = I² × RDS(on) = {P_ON * 1e3:.0f} mW;  load = {P_LOAD:.2f} W",
    f"Temp rise (bina heatsink, RθJA = {RTHJA:g} °C/W) = {P_ON:.3f} × {RTHJA:g} ≈ {TRISE_ON:.1f} °C — thanda",
    f"!Aadha ON worst case: P = VDD² / 4RL = {P_MAX:g} W → {P_MAX:g} × {RTHJA:g} = {TRISE_MAX:.0f} °C rise → {TJ_MAX_HALF:.0f} °C > {TJMAX:.0f} °C max",
    f"Gate: switching ke waqt peak current = 5 V / {RG:g} Ω = {IG_PEAK * 1e3:.1f} mA; steady me sirf pull-down ka {I_PD * 1e3:.2f} mA",
    f"!Result: IRLZ44N ne {VGS_ON:.1f} V gate pe {ON['id']:.3f} A load ON kiya, VDS sirf {ON['vds'] * 1e3:.0f} mV, garmi {P_ON * 1e3:.0f} mW"], 36, size=29)

reveal("Precautions & Common Mistakes", [
    "!Galti: pull-down nahi — gate float, MOSFET khud ON / aadha ON reh jaata hai",
    "!Galti: 5 V logic ke saath standard MOSFET (IRF540N) — RDS(on) sirf 10 V pe guaranteed; logic-level ('L') lo",
    "!Galti: D aur S ulte — body diode conduct karta hai, load hamesha ON",
    "!Galti: motor / relay ke across flyback diode nahi — OFF hote hi spike",
    "Galti: gate ko haath se chhuna (static) — MOSFET ESD se kharab ho sakta hai"], 32, size=31)

reveal("Viva Questions", [
    "Q1. MOSFET voltage-controlled kyun?  → gate insulated hai, DC gate current ≈ 0",
    "Q2. Vth kya hai?  → jis VGS pe ID = 250 µA; ye ON voltage nahi hai",
    "Q3. Switch ON me MOSFET kis region me?  → ohmic / triode (BJT ka saturation jaisa)",
    "Q4. Pull-down resistor kyun?  → gate capacitor discharge karke MOSFET ko pakka OFF rakhne ke liye",
    "Q5. BJT vs MOSFET?  → BJT current-controlled, VCE(sat) ~0.2 V;  MOSFET voltage-controlled, I × RDS(on)"], 30, size=31)

im, d, m, y = base(W, H, None)
d.text((m, 250), "Full theory PDF → description link", font=font(66, "Bold"), fill=FG)
d.text((m, 370), "Agla video: Relay", font=font(56, "Bold"), fill=ACC)
d.text((m, 450), "MOSFET / transistor se 230 V ka load safely", font=font(40, "Medium"), fill=FG)
d.text((m, 515), "Link screen pe hai →", font=font(40, "Medium"), fill=BLUE)
d.rounded_rectangle([1220, 640, 1820, 1000], 28, outline=MUT, width=3)
d.text((1520, 820), "Subscribe", font=font(64, "Bold"), fill=(255, 80, 80), anchor="mm")
scenes.append([(im, 9)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 440), "Gate current 0,", font=font(96, "Bold"), fill=FG)
d.text((m, 570), "load 1 A ON?", font=font(100, "Bold"), fill=ACC)
draw_parts(d, lambda v: int(v * 1.08), 30, 900)
d.text((m, 1260), "MOSFET as a switch", font=font(60, "Medium"), fill=ACC)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Formula", True)
d.text((SW // 2, 500), "VGS > Vth → ON", font=font(76, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 660), "VDS = ID × RDS(on)", font=font(70, "Bold"), fill=FG, anchor="mm")
d.text((SW // 2, 810), "P = ID² × RDS(on)", font=font(70, "Bold"), fill=BLUE, anchor="mm")
d.text((SW // 2, 960), "IG(peak) = 5 V / RG", font=font(66, "Bold"), fill=BLUE, anchor="mm")
d.text((SW // 2, 1110), "5 V logic → logic-level FET", font=font(50, "Medium"), fill=MUT, anchor="mm")
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Circuit", True)
yy = paste(im, f"{OUT}/circuit_short.png", 30, 420, 1020)
bullets(d, ["!Load drain pe, source GND pe", "Gate pe 220 Ω + 10 kΩ pull-down"], m, yy + 40, SW - 2 * m, size=46)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Readings", True)
SROWS = [[f"{ROWS[k]['vgs']:.2f} V", f"{ROWS[k]['id']:.3f} A", f"{ROWS[k]['vds']:.3f} V" if ROWS[k]['vds'] < 1 else f"{ROWS[k]['vds']:.2f} V"] for k in (0, 6, 8, 12)]
table(d, 40, 380, SW - 80, ["VGS", "ID", "VDS"], SROWS, "Sample readings, IRLZ44N, 12 Ω load", size=48, rowh=120)
short.append([(im, 10)])

im, d, m, y = base(SW, SH, "Graphs", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 330, 1040)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Result", True)
d.text((m, 520), f"RDS(on) = {ON['vds'] * 1e3:.0f} mV / {ON['id']:.3f} A", font=font(58, "Medium"), fill=FG)
d.text((m, 600), f"≈ {RDS_ON * 1e3:.0f} mΩ", font=font(120, "Bold"), fill=ACC)
d.text((m, 810), f"P = {ID_ON:.2f}² × {RDS_ON:.3f}", font=font(62, "Medium"), fill=FG)
d.text((m, 900), f"= {P_ON * 1e3:.0f} mW", font=font(120, "Bold"), fill=ACC)
d.text((m, 1090), f"Aadha ON: {P_MAX:g} W ✗", font=font(70, "Bold"), fill=(255, 107, 107))
short.append([(im, 7)])

im, d, m, y = base(SW, SH, "Viva me pucha jaata hai", True)
d.text((m, 600), "Vth pe MOSFET", font=font(70, "Bold"), fill=ACC)
d.text((m, 690), "poora ON hai?", font=font(70, "Bold"), fill=ACC)
bullets(d, ["Nahi! Vth pe ID sirf 250 µA. Poora ON ke liye datasheet ka RDS(on) wala VGS do."], m, 840, SW - 2 * m, size=52)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: Relay", font=font(52, "Medium"), fill=MUT)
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
