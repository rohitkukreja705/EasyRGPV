import os, subprocess, sys
from PIL import Image, ImageDraw
from common import *

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
RED = (255, 107, 107); GRN = (80, 220, 140)
TAG = "INTERESTING TECH  •  10  •  INDIA'S FIRST QUANTUM CHIP: HOW A QUBIT WORKS"
STAG = "INTERESTING TECH • 10"
NAME = "Tech10_Quantum_Chip"
VOICE, LANG = "hm_omega", "hi"      # Kokoro fallback only

circuit(f"{OUT}/c_jj.png", label=False); circuit(f"{OUT}/c_lc.png", label=False, mode="lc")
for k in ("jj", "ladder", "cap"): circuit(f"{OUT}/hl_{k}.png", label=False, hl=k)
bits(None, stage=1).save(f"{OUT}/bits1.png"); bits(None, stage=2).save(f"{OUT}/bits2.png")
fridge(f"{OUT}/fridge.png"); fridge(f"{OUT}/fr_wire.png", hl="wire"); fridge(f"{OUT}/fr_chip.png", hl="chip")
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


def dia(title, img, notes, size=36, x=330, w=1260, y0=150):
    """diagram (one image or one per step) + notes revealed one by one"""
    st = []
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, title)
        yy = paste(im, img[min(k, len(img) - 1)] if isinstance(img, list) else img, x, y0, w)
        bullets(d, notes[:k], m, yy - 10, W - 2 * m, size=size, gap=4)
        st.append((im, 0.7 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(st)

def big(lines, title=None):
    """big-number slide built up line by line: lines = [(y, text, size, color)]"""
    st = []
    for k in range(1, len(lines) + 1):
        im, d, m, y = base(W, H, title)
        for (yy, t, sz, c) in lines[:k]: d.text((m, yy), t, font=font(sz, "Bold" if sz >= 60 else "Medium"), fill=c)
        st.append((im, 1.5 if k == len(lines) else 1))
    scenes.append(st)

# 0 hook: the surprising fact first
st = []
for k in range(3):
    im, d, m, y = base(W, H, None)
    d.text((m, 140), "Colder than outer space", font=font(96, "Bold"), fill=BLUE)
    d.text((m, 270), f"chip: {T_FRIDGE * 1000:.0f} mK  =  {T_FRIDGE} K      space: {T_SPACE} K", font=font(60, "Bold"), fill=FG)
    if k >= 1:
        d.text((m, 400), "India's first homegrown 10-qubit chip", font=font(66, "Bold"), fill=ACC)
        d.text((m, 490), "unveiled 21 Dec 2026, Vijayawada (Amaravati Quantum Valley)", font=font(40, "Medium"), fill=FG)
    if k >= 2:
        paste(im, f"{OUT}/c_jj.png", 1000, 600, 860)
        d.text((m, 640), "You'll learn:", font=font(44, "Bold"), fill=FG)
        for i, t in enumerate(["what a qubit really is", "why it needs millikelvin cold", "why 10 qubits is only the start + quiz"]):
            d.text((m + 20, 710 + i * 70), "• " + t, font=font(42, "Medium"), fill=FG)
    st.append((im, [1, 1.2, 1.6][k]))
scenes.append(st)

reveal("The news (21 Dec 2026)", [
    "!A 10-qubit superconducting quantum processor was unveiled at Quantum Leap Day, Vijayawada",
    "Designed and packaged in India by Srsti Quantum and SRM Institute of Science and Technology",
    "Also shown: a homegrown quantum control system and power systems",
    "Cryogenic wiring made in Amaravati flagged off for export to the US"], 18, size=46)

dia("Bit vs qubit", [f"{OUT}/bits1.png", f"{OUT}/bits1.png", f"{OUT}/bits2.png", f"{OUT}/bits2.png"], [
    "!A bit is exactly 0 or 1",
    "A qubit holds a mix: α·(state 0) + β·(state 1)",
    "Measure it → you get 0 or 1, with chances |α|² and |β|²"], size=38, x=420, w=1080)

def amps_scene():
    st = []
    rows_all = [[str(n), f"{amps(n):,}", human_bytes(mem_bytes(n))] for n in (1, 10, 20, 30, 50)]
    for k in range(4):
        im, d, m, y = base(W, H, "Measure 1000 times + the 2ⁿ rule")
        d.text((m, y), f"P(0) = {P0}  →  {SHOTS} measurements:", font=font(46, "Medium"), fill=FG)
        d.text((m, y + 70), f"{COUNT0} zeros, {COUNT1} ones (simulation)", font=font(64, "Bold"), fill=BLUE)
        if k >= 1:
            table(d, m, y + 200, W - 2 * m, ["Qubits n", "Numbers needed (2ⁿ)", "Memory to store them"], rows_all[:k * 2 - 1] if k < 3 else rows_all, None, size=40, rowh=78)
        st.append((im, [1.3, 1, 1, 1.6][k]))
    scenes.append(st)
amps_scene()

dia("Building a qubit: start with an LC circuit", f"{OUT}/c_lc.png", [
    f"!On the chip: a tiny capacitor (≈ 100 fF) + inductor (≈ 10 nH)",
    f"f = 1 / (2π√LC) = {F_Q / 1e9:.2f} GHz  (microwave range)",
    "Problem: a plain LC circuit has EQUAL energy steps"], size=38)

dia("The trick: the Josephson junction", [f"{OUT}/c_lc.png", f"{OUT}/c_jj.png", f"{OUT}/hl_jj.png", f"{OUT}/hl_ladder.png"], [
    "!Equal steps: a pulse for 0→1 also drives 1→2",
    "Replace L with a Josephson junction: aluminium / thin oxide / aluminium",
    f"It is a non-linear inductor → unequal steps (typ. {F_Q / 1e9:.2f} vs {(F_Q + ANH) / 1e9:.2f} GHz)",
    "Now a pulse at f01 talks only to the bottom two levels = one qubit"], size=34)

big([(170, "Why millikelvin?", 76, FG),
     (290, f"One qubit step: E = hf = {E_Q:.2e} J  (f = {F_Q / 1e9:.2f} GHz)", 48, BLUE),
     (370, f"Room 300 K: kT ≈ {RATIO_ROOM:.0f} × bigger → qubit scrambled", 48, RED),
     (450, f"10 mK: hf/kT = {X_FRIDGE:.1f} → heat jump chance e^−{X_FRIDGE:.1f} ≈ {P_EXC_FRIDGE:.1e}", 48, GRN),
     (560, f"≈ 1 in {ONE_IN / 1e9:.0f} billion", 110, ACC),
     (720, f"Aluminium superconducts only below ≈ {TC_AL} K", 46, FG)])

dia("Dilution refrigerator + cryogenic wiring", [f"{OUT}/fridge.png", f"{OUT}/fridge.png", f"{OUT}/fr_chip.png", f"{OUT}/fr_wire.png"], [
    "!Stages: 300 K → 50 K → 4 K → 0.7 K → 0.1 K → 0.01 K",
    "The chip (QPU) sits at the coldest plate",
    "Cryogenic wires: microwave pulses down, weak readout signals up (Amaravati now exports such wiring)"], size=35, x=380, w=1160)

im, d, m, y = base(W, H, "Graph: heat error vs temperature + the 2ⁿ wall")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

dia("How a qubit computes and is read", [f"{OUT}/c_jj.png", f"{OUT}/hl_cap.png", f"{OUT}/hl_cap.png", f"{OUT}/hl_ladder.png"], [
    "!A microwave pulse at f01 rotates the qubit's state",
    "Short pulse (π/2) → 50 : 50 mix.   Twice as long (π) → flips 0 to 1",
    "Readout: a nearby resonator's frequency shifts for 0 vs 1"], size=37)

big([(170, "The hard part: errors (typical values)", 70, FG),
     (300, f"Qubit keeps its state ≈ {T_COH * 1e6:.0f} µs;  one operation ≈ {T_GATE * 1e9:.0f} ns", 48, BLUE),
     (390, f"{T_COH * 1e6:.0f} µs / {T_GATE * 1e9:.0f} ns ≈ {OPS:,} operations, then noise wins", 48, RED),
     (500, "Error correction: many physical qubits → 1 reliable qubit", 52, GRN),
     (640, f"National Quantum Mission: ₹{NQM_CRORE:,.2f} crore", 60, ACC),
     (730, f"target {NQM_QUBITS[0]}–{NQM_QUBITS[1]} physical qubits in 8 years", 48, FG)])

reveal("Myths vs Facts", [
    "!Myth: a quantum computer tries every answer at once and picks the best",
    "Fact: measuring gives ONE answer; algorithms use interference to make the right one likely",
    "!Myth: this 10-qubit chip can break bank passwords",
    f"Fact: 10 qubits = {amps(10):,} numbers = {human_bytes(mem_bytes(10))}. A laptop simulates it easily"], 21, size=44)

reveal("What it means for you", [
    "!A quantum computer is mostly ELECTRONICS around a tiny chip",
    "Microwave / RF design, cryogenic wiring, low-noise amplifiers",
    "FPGA control boards, precise power supplies, packaging",
    "Shown with the chip: homegrown control system + power systems  →  ECE skills"], 19, size=46)

def quiz():
    st = []
    for k in range(3):
        im, d, m, y = base(W, H, "Quick quiz")
        d.text((m, y + 40), f"{QUIZ_N} qubits.", font=font(80, "Bold"), fill=FG)
        d.text((m, y + 160), "How many numbers describe them on a normal computer?", font=font(52, "Medium"), fill=FG)
        if k == 1: d.text((m, y + 330), "Pause now…", font=font(80, "Bold"), fill=MUT)
        if k == 2: d.text((m, y + 330), f"2²⁰ = {amps(QUIZ_N):,}", font=font(120, "Bold"), fill=GRN)
        st.append((im, [1.2, 1.2, 1.4][k]))
    scenes.append(st)
quiz()

im, d, m, y = base(W, H, None)
d.text((m, 250), "Free PDF + sources → link in description", font=font(60, "Bold"), fill=FG)
d.text((m, 370), "Next: Fire Alarm (Thermistor)", font=font(56, "Bold"), fill=ACC)
d.text((m, 450), "A mini project that beeps when it gets hot", font=font(40, "Medium"), fill=FG)
d.text((m, 515), "Link on screen →", font=font(40, "Medium"), fill=BLUE)
d.rounded_rectangle([1220, 640, 1820, 1000], 28, outline=MUT, width=3)
d.text((1520, 820), "Subscribe", font=font(64, "Bold"), fill=(255, 80, 80), anchor="mm")
scenes.append([(im, 9)])


# ---------- SHORT (1080x1920): payoff in 0-2 s, one idea (why so cold), loops
SW, SH = 1080, 1920
short = []
def sbase(): return base(SW, SH, None, True)
def crop(src, box):
    i = Image.open(src).convert("RGBA").crop(box); p = f"{src[:-4]}_z{box[0]}_{box[1]}.png"; i.save(p); return p

st = []
for k in range(2):
    im, d, m, y = sbase()
    d.text((SW // 2, 420), "0.01 K", font=font(220, "Bold"), fill=BLUE, anchor="mm")
    d.text((SW // 2, 590), "colder than space (2.7 K)", font=font(62, "Medium"), fill=FG, anchor="mm")
    if k:
        paste(im, crop(f"{OUT}/fr_chip.png", (120, 20, 1100, 560)), 40, 760, 1000)
        d.text((SW // 2, 1500), "WHY?", font=font(150, "Bold"), fill=ACC, anchor="mm")
    st.append((im, 1))
short.append(st)

st = []
for k, img in enumerate([f"{OUT}/c_jj.png", f"{OUT}/hl_jj.png"]):
    im, d, m, y = sbase()
    d.text((SW // 2, 380), "1 qubit =", font=font(90, "Bold"), fill=FG, anchor="mm")
    d.text((SW // 2, 520), "tiny circuit", font=font(120, "Bold"), fill=ACC, anchor="mm")
    paste(im, crop(img, (0, 90, 660, 500)), 40, 700, 1000)
    d.text((SW // 2, 1560), f"rings at {F_Q / 1e9:.0f} GHz", font=font(80, "Bold"), fill=BLUE, anchor="mm")
    st.append((im, 1))
short.append(st)

st = []
for k in range(2):
    im, d, m, y = sbase()
    d.text((SW // 2, 420), "Room heat", font=font(90, "Medium"), fill=FG, anchor="mm")
    d.text((SW // 2, 580), f"≈{RATIO_ROOM:.0f}×", font=font(220, "Bold"), fill=RED, anchor="mm")
    d.text((SW // 2, 740), "bigger than 1 qubit step", font=font(60, "Medium"), fill=FG, anchor="mm")
    if k:
        d.text((SW // 2, 1000), "Space, 2.7 K?", font=font(90, "Bold"), fill=FG, anchor="mm")
        d.text((SW // 2, 1140), "still ~50 % error", font=font(90, "Bold"), fill=RED, anchor="mm")
    st.append((im, 1))
short.append(st)

st = []
for k in range(2):
    im, d, m, y = sbase()
    d.text((SW // 2, 420), "At 10 mK", font=font(110, "Bold"), fill=GRN, anchor="mm")
    d.text((SW // 2, 600), f"1 in {ONE_IN / 1e9:.0f} billion", font=font(110, "Bold"), fill=ACC, anchor="mm")
    d.text((SW // 2, 740), "chance of a heat error", font=font(60, "Medium"), fill=FG, anchor="mm")
    if k: paste(im, crop(f"{OUT}/graph_dark.png", (0, 0, 900, 780)), 40, 880, 1000)
    st.append((im, 1))
short.append(st)

st = []
for k in range(2):
    im, d, m, y = sbase()
    d.text((SW // 2, 420), "India's first", font=font(90, "Bold"), fill=FG, anchor="mm")
    d.text((SW // 2, 550), "10-qubit chip", font=font(110, "Bold"), fill=ACC, anchor="mm")
    d.text((SW // 2, 680), "21 Dec 2026", font=font(60, "Medium"), fill=FG, anchor="mm")
    d.text((SW // 2, 900), "Full video + free PDF", font=font(70, "Bold"), fill=FG, anchor="mm")
    if k: d.text((SW // 2, 1200), "Why colder than space?", font=font(72, "Bold"), fill=GRN, anchor="mm")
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
