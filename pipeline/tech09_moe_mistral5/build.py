import os, subprocess, sys
from PIL import Image, ImageDraw
from common import *

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
RED = (255, 107, 107); GRN = (80, 220, 140)
TAG = "INTERESTING TECH  •  09  •  MIXTURE OF EXPERTS (MISTRAL 5)"
STAG = "INTERESTING TECH • 09"
NAME = "Tech09_MoE_Mistral5"
VOICE, LANG = "hm_omega", "hi"      # Kokoro fallback only

for md in ("dense", "router", "full"):
    circuit(f"{OUT}/d_{md}.png", mode=md, label=False)
for k in SPOT:
    circuit(f"{OUT}/hl_{k}.png", mode="full", label=False, hl=k)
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



def dia(title, img, notes, size=36, x=330, w=1260):
    """diagram + notes revealed one by one"""
    st = []
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, title)
        yy = paste(im, img[k] if isinstance(img, list) else img, x, 130, w)
        bullets(d, notes[:k], m, yy - 10, W - 2 * m, size=size, gap=4)
        st.append((im, 0.7 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(st)

def big(lines, w=None):
    """big-number slide built up line by line: lines = [(y, text, size, color)]"""
    st = []
    for k in range(1, len(lines) + 1):
        im, d, m, y = base(W, H, None)
        for (yy, t, sz, c) in lines[:k]: d.text((m, yy), t, font=font(sz, "Bold" if sz >= 60 else "Medium"), fill=c)
        st.append((im, 1.5 if k == len(lines) else 1))
    scenes.append(st)

# 0 hook: the number first
st = []
for k in range(3):
    im, d, m, y = base(W, H, None)
    d.text((m, 150), "422 billion parameters", font=font(96, "Bold"), fill=BLUE)
    if k >= 1:
        d.text((m, 290), "only 24.1 billion work per word", font=font(80, "Bold"), fill=GRN)
        d.text((m, 410), f"= {FRAC_FLASH * 100:.1f} %", font=font(120, "Bold"), fill=ACC)
    if k >= 2:
        paste(im, f"{OUT}/d_full.png", 900, 560, 960)
        d.text((m, 640), "You'll learn:", font=font(44, "Bold"), fill=FG)
        for i, t in enumerate(["how a router picks experts", "why it still needs 8 GPUs", "3 myths vs facts + quiz"]):
            d.text((m + 20, 710 + i * 70), "• " + t, font=font(42, "Medium"), fill=FG)
    st.append((im, [1, 1.2, 1.6][k]))
scenes.append(st)

reveal("The news: Mistral 5 (17 Dec 2026)", [
    "!Mistral AI released public previews of Mistral 5 Flash and Mistral 5 Nano",
    "Open-weight Mixture-of-Experts (MoE) models, pretrained jointly with NVIDIA, post-trained by Mistral",
    "Text + image input, 1 million-token context, up to 256K output tokens",
    "Licence: Mistral open-weight licence (a modified MIT licence)"], 18, size=50)

def specs():
    st = []
    for k in range(3):
        im, d, m, y = base(W, H, "Total vs active parameters")
        rows = [["Mistral 5 Flash", "422.1 B", "24.1 B", f"{FRAC_FLASH * 100:.1f} %"]]
        if k >= 1: rows.append(["Mistral 5 Nano", "95 B", "6.7 B", f"{FRAC_NANO * 100:.1f} %"])
        yy = table(d, m, y + 20, W - 2 * m, ["Model", "Total", "Active per token", "Used"], rows, "Source: Mistral docs release note, 17 Dec 2026", size=44, rowh=100)
        if k >= 2: d.text((m, yy + 60), "So how can most of a model sit idle?", font=font(60, "Bold"), fill=ACC)
        st.append((im, [1.2, 1, 1.4][k]))
    scenes.append(st)
specs()

dia("Dense transformer layer", f"{OUT}/d_dense.png", [
    "!Each layer: attention → feed-forward network (FFN)",
    "Dense: every FFN weight works on every token",
    "Cost ≈ 2 operations per weight, per token"], size=40)

dia("Mixture of Experts: the idea", [f"{OUT}/d_dense.png", f"{OUT}/d_router.png", f"{OUT}/hl_router.png"], [
    "!One big FFN → many smaller FFNs called experts",
    "A small router network scores every expert for each token"], size=40)

dia("Router example: top-2 of 8 for one token", [f"{OUT}/d_router.png", f"{OUT}/hl_router.png", f"{OUT}/hl_top.png", f"{OUT}/hl_sum.png"], [
    f"!Softmax scores: Expert 3 = {P_ALL[2]:.2f}, Expert 6 = {P_ALL[5]:.2f} (highest two)",
    f"Keep top-2, rescale: {W_TOP[0]:.2f} and {W_TOP[1]:.2f} (they add up to 1)",
    f"Output = {W_TOP[0]:.2f}·E3(x) + {W_TOP[1]:.2f}·E6(x).  The other 6 experts do nothing"], size=36)

im, d, m, y = base(W, H, "Graph: active share + router scores")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

big([(200, "Compute follows ACTIVE parameters", 76, FG),
     (370, f"Dense 422B: 2 × 422.1B ≈ {FLOP_DENSE / 1e9:.0f} billion operations / token", 54, RED),
     (470, f"Flash MoE: 2 × 24.1B ≈ {FLOP_FLASH / 1e9:.0f} billion operations / token", 54, GRN),
     (640, f"≈ {SPEEDUP:.1f}× less work per token", 120, ACC)])

def mem():
    st = []
    for k in range(4):
        im, d, m, y = base(W, H, "Memory follows TOTAL parameters")
        d.text((m, y), "All experts must be in GPU memory: the next token may need any of them", font=font(38, "Medium"), fill=FG)
        rows = [[f"{b}-bit", f"{b // 8 if b >= 8 else 0.5} byte" + ("s" if b > 8 else ""), f"{MEM[b]:.0f} GB"] for b in (16, 8, 4)][:k + 1 if k < 3 else 3]
        yy = table(d, m, y + 80, 1200, ["Weights stored as", "per parameter", "Flash weights"], rows, None, size=40, rowh=86)
        if k >= 3:
            d.text((m, yy + 40), f"8 × H100 (80 GB) = {GPU_MEM} GB  →  Flash needs 8 × H100 or 4 × H200", font=font(44, "Bold"), fill=ACC)
            d.text((m, yy + 110), "Nano runs on a single data-centre GPU", font=font(40, "Medium"), fill=GRN)
        st.append((im, [1, 1, 1, 1.6][k]))
    scenes.append(st)
mem()

def routing():
    st = []
    words = ["The", "current", "in", "the", "resistor", "is", "2", "mA"]
    pick = [(1, 4), (3, 6), (1, 2), (1, 4), (3, 8), (2, 5), (7, 8), (3, 7)]   # illustration only
    cols = [(88, 166, 255), (80, 220, 140), (255, 196, 61), (255, 107, 107), (190, 140, 255), (255, 150, 80), (120, 220, 230), (230, 236, 245)]
    for k in range(3):
        im, d, m, y = base(W, H, "Every token, every layer + load balancing")
        bw, gap = 200, 26
        for i, wd in enumerate(words):
            x = m + i * (bw + gap); f = font(46, "Bold")
            d.rounded_rectangle([x, y + 20, x + bw, y + 100], 14, outline=FG, width=3)
            d.text((x + bw / 2, y + 60), wd, font=f, fill=FG, anchor="mm")
            if k >= 1:
                a, b = pick[i]
                d.text((x + bw / 2, y + 145), f"E{a} + E{b}", font=font(40, "Bold"), fill=cols[a - 1], anchor="mm")
        if k >= 1: d.text((m, y + 200), "One layer shown (illustration). Neighbouring words can use different experts.", font=font(34, "Medium"), fill=MUT)
        if k >= 2:
            bullets(d, ["!Training adds a balancing (auxiliary) loss",
                        "Without it, the router sends most tokens to a few experts; the rest stay idle and untrained"], m, y + 300, W - 2 * m, size=42)
        st.append((im, [1, 1, 1.6][k]))
    scenes.append(st)
routing()

reveal("Myths vs Facts (1)", [
    "!Myth: a 422B model does 422B of work for every word",
    "Fact: only 24.1B parameters are active per token (Mistral docs)",
    "!Myth: each expert is a subject expert (maths, Hindi …)",
    "Fact: research on Mixtral (Mistral AI, 2024) found no clear topic-wise expert specialisation"], 20, size=48)

reveal("Myths vs Facts (2)", [
    "!Myth: open weights = open source with no rules",
    "Fact: the licence is a modified MIT licence",
    "Companies with annual revenue above $1 billion, and model-as-a-service hosts, need a separate agreement",
    "You can download the weights, but read the licence before you use them"], 18, size=48)

def cost():
    st = []
    for k in range(3):
        im, d, m, y = base(W, H, "What it means for you: price per token")
        rows = [["Flash", "$0.21", "$0.025", "$0.60"], ["Nano", "$0.105", "$0.0125", "$0.30"]]
        yy = table(d, m, y + 20, W - 2 * m, ["USD per 1M tokens", "Input", "Cached input", "Output"], rows, "Source: Mistral docs release note", size=42, rowh=96)
        if k >= 1: d.text((m, yy + 50), f"Cached input ≈ {CACHE_RATIO:.1f}× cheaper  •  Nano = exactly half of Flash", font=font(46, "Bold"), fill=ACC)
        if k >= 2: d.text((m, yy + 130), "Nano runs on a single data-centre GPU → teams can self-host it", font=font(42, "Medium"), fill=GRN)
        st.append((im, [1.2, 1, 1.4][k]))
    scenes.append(st)
cost()

def quiz():
    st = []
    for k in range(3):
        im, d, m, y = base(W, H, "Quick quiz")
        d.text((m, y + 40), "64 experts per layer, top-2 routing.", font=font(64, "Bold"), fill=FG)
        d.text((m, y + 140), "What fraction of the expert weights runs per token?", font=font(52, "Medium"), fill=FG)
        if k == 1: d.text((m, y + 330), "Pause now…", font=font(80, "Bold"), fill=MUT)
        if k == 2: d.text((m, y + 330), f"2 / 64 = {QUIZ * 100:.1f} %", font=font(120, "Bold"), fill=GRN)
        st.append((im, [1.2, 1.2, 1.2][k]))
    scenes.append(st)
quiz()

im, d, m, y = base(W, H, None)
d.text((m, 250), "Free PDF + sources → link in description", font=font(60, "Bold"), fill=FG)
d.text((m, 370), "Next: Water Level Indicator", font=font(56, "Bold"), fill=ACC)
d.text((m, 450), "A mini project that shows how full a tank is", font=font(40, "Medium"), fill=FG)
d.text((m, 515), "Link on screen →", font=font(40, "Medium"), fill=BLUE)
d.rounded_rectangle([1220, 640, 1820, 1000], 28, outline=MUT, width=3)
d.text((1520, 820), "Subscribe", font=font(64, "Bold"), fill=(255, 80, 80), anchor="mm")
scenes.append([(im, 9)])


# ---------- SHORT (1080x1920): payoff in 0-2 s, one idea, loops
SW, SH = 1080, 1920
short = []
def sbase(): return base(SW, SH, None, True)

st = []
for k in range(2):
    im, d, m, y = sbase()
    d.text((SW // 2, 440), "422 B", font=font(220, "Bold"), fill=BLUE, anchor="mm")
    d.text((SW // 2, 600), "parameters", font=font(70, "Medium"), fill=FG, anchor="mm")
    if k:
        d.text((SW // 2, 860), "only 24 B", font=font(160, "Bold"), fill=GRN, anchor="mm")
        d.text((SW // 2, 1000), "work per word", font=font(70, "Medium"), fill=FG, anchor="mm")
    st.append((im, 1))
short.append(st)

def zoom(src, box, w=1040):
    i = Image.open(src).convert("RGBA").crop(box); p = f"{src[:-4]}_z{box[0]}.png"; i.save(p); return p

st = []
for k, img in enumerate([f"{OUT}/d_router.png", f"{OUT}/hl_router.png"]):
    im, d, m, y = sbase()
    d.text((SW // 2, 400), "Mixture of", font=font(96, "Bold"), fill=FG, anchor="mm")
    d.text((SW // 2, 520), "Experts", font=font(120, "Bold"), fill=ACC, anchor="mm")
    paste(im, zoom(img, (0, 40, 720, 540)), 20, 700, 1040)
    if k: d.text((SW // 2, 1560), "router scores all 8", font=font(66, "Bold"), fill=FG, anchor="mm")
    st.append((im, 1))
short.append(st)

st = []
for k, img in enumerate([f"{OUT}/hl_top.png", f"{OUT}/hl_sum.png"]):
    im, d, m, y = sbase()
    d.text((SW // 2, 300), "Example:", font=font(64, "Medium"), fill=MUT, anchor="mm"); d.text((SW // 2, 400), "only top-2 run", font=font(100, "Bold"), fill=GRN, anchor="mm")
    d.text((SW // 2, 530), f"{W_TOP[0]:.2f} + {W_TOP[1]:.2f}", font=font(90, "Bold"), fill=ACC, anchor="mm")
    paste(im, zoom(img, (380, 40, 1100, 540)), 20, 700, 1040)
    if k: d.text((SW // 2, 1560), "6 of 8 experts idle", font=font(66, "Bold"), fill=FG, anchor="mm")
    st.append((im, 1))
short.append(st)

st = []
for k in range(2):
    im, d, m, y = sbase()
    d.text((SW // 2, 450), "Compute", font=font(90, "Medium"), fill=FG, anchor="mm")
    d.text((SW // 2, 590), "≈ 24 B model", font=font(120, "Bold"), fill=GRN, anchor="mm")
    if k:
        d.text((SW // 2, 860), "Memory", font=font(90, "Medium"), fill=FG, anchor="mm")
        d.text((SW // 2, 1000), "all 422 B", font=font(120, "Bold"), fill=RED, anchor="mm")
        d.text((SW // 2, 1160), f"{MEM[8]:.0f} GB at 8-bit", font=font(66, "Bold"), fill=ACC, anchor="mm")
    st.append((im, 1))
short.append(st)

st = []
for k in range(2):
    im, d, m, y = sbase()
    d.text((SW // 2, 560), "Full video +", font=font(90, "Bold"), fill=FG, anchor="mm")
    d.text((SW // 2, 690), "free PDF", font=font(110, "Bold"), fill=ACC, anchor="mm")
    d.text((SW // 2, 820), "on the channel", font=font(60, "Medium"), fill=FG, anchor="mm")
    if k: d.text((SW // 2, 1100), "How can a giant model", font=font(64, "Bold"), fill=GRN, anchor="mm"); d.text((SW // 2, 1190), "use under 6 %?", font=font(64, "Bold"), fill=GRN, anchor="mm")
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
