import os, subprocess, sys
from PIL import Image, ImageDraw
from common import *

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "INTERESTING TECH  •  07  •  ECE  •  CHIP DESIGN"
STAG = "INTERESTING TECH • 07"
NAME = "Tech07_Chip_Design"

circuit(f"{OUT}/c_flow.png"); circuit(f"{OUT}/c_gates.png", mode="gates")
circuit(f"{OUT}/c_flow_s.png", label=False); circuit(f"{OUT}/c_gates_s.png", mode="gates", label=False)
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


# 1 title / hook
im, d, m, y = base(W, H, None)
d.text((m, 200), "India ke 10 desi chips:", font=font(96, "Bold"), fill=FG)
d.text((m, 315), "chip design hota kaise hai?", font=font(90, "Bold"), fill=ACC)
d.text((m, 450), "18 Dec 2026: Semicon 2.0 ka Design Pillar launch", font=font(42, "Medium"), fill=FG)
d.text((m, 520), "Verilog → gates → layout → tape-out — andar ki technology", font=font(36, "Medium"), fill=MUT)
paste(im, f"{OUT}/c_flow_s.png", 960, 590, 900)
d.text((m, 960), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Khabar: kya hua? (18 Dec 2026)", [
    "!18 Dec 2026, New Delhi: IT minister Ashwini Vaishnaw ne Semicon 2.0 ka 'Design Pillar' launch kiya",
    f"Target: kam se kam {TARGET_COS} companies & startups chip design me",
    f"Duniya ke chip-design engineers me India ka hissa ~{SHARE_NOW} % → {SHARE_2032} % (2032 tak)",
    f"Lakshya: {TOP5_YEARS} saal me ek Indian fabless company duniya ki top 5 me",
    f"!Saath me {CHIPS_SHOWN} Indian-designed chips dikhaye gaye — AI, EV battery, radar, IoT ke liye"], 30, size=32)

def pic(title, img, notes, w=1500, x=210):
    steps = []
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, title)
        yy = paste(im, img, x, 150, w)
        bullets(d, notes[:k], m, yy - 10, W - 2 * m, size=29, gap=2)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)

pic("Chip design: 8 steps", f"{OUT}/c_flow_s.png", [
    "!Fabless = design + IP apna, manufacturing foundry se (Qualcomm, Nvidia, AMD bhi aise hi)",
    "Tape-out = final layout file foundry ko; uske baad galti = naye masks + mahino ka delay"], w=1400, x=260)
pic("Synthesis: code se gates", f"{OUT}/c_gates_s.png", [
    f"!Same function, {T_NAIVE} ki jagah {T_OPT} transistors — tool aise crore jagah optimise karta hai",
    "Kam transistors = chhoti chip, kam power, tez signal"], w=1400, x=260)

def chips():
    im, d, m, y = base(W, H, "Dikhaye gaye chips me se kuch")
    yy = table(d, m, y - 10, W - 2 * m, ["Company", "Chip kya karti hai", "Node"],
               [[a, b, c] for a, b, c in CHIPS], None, size=30, rowh=66)
    d.text((m, yy + 22), "Kai chips abhi prototype / sample stage pe; production 2027 ke aas-paas (reports ke hisaab se)", font=font(30, "Medium"), fill=MUT)
    d.text((m, yy + 80), f"Semicon 1.0 ka design result: {TAPEOUTS} designs tape-out ({TAPE_SCL} SCL Mohali me)", font=font(32, "Bold"), fill=ACC)
    d.text((m, yy + 135), f"{EDA_ORGS} sansthaon ne {EDA_HOURS_CR} crore ghante EDA tools chalaye  •  1 lakh+ engineers trained", font=font(32, "Bold"), fill=GRN)
    scenes.append([(im, 30)])
chips()

reveal("Sabse mushkil kaam: timing + verification", [
    f"!Timing: clock tabhi chalega jab sabse lamba raasta ek cycle me poora ho",
    f"Example: {DEPTH} gates × {GATE_PS} ps = {T_PATH_NS} ns → max clock 1 / {T_PATH_NS} ns = {F_MAX_GHZ} GHz",
    f"Verification: 8-bit adder ke saare input = 2¹⁶ = 65,536 → {SEC_8 * 1e6:.0f} µs me test",
    f"32-bit adder: 2⁶⁴ combinations → 1 arab test/sec pe bhi ~{YRS_32:.0f} saal!",
    "!Isliye smart testing: random + corner cases + formal proof — verification engineer ek alag badi job hai"], 40, size=30)

im, d, m, y = base(W, H, "Graph: timing + wafer ka maths")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

reveal("Calculation: ek wafer se kitni chips?", [
    f"300 mm wafer, {A_EX} mm² die: dies ≈ π·150² / {A_EX} − π·300 / √(2·{A_EX}) = {DPW_EX:.0f}",
    f"Yield (defect density {D0}/cm²): e^(−{D0} × 1 cm²) = {Y_EX * 100:.1f} % → ~{GOOD_EX:.0f} achhi chips",
    f"{A_BIG} mm² badi chip: {DPW_BIG:.0f} dies, yield {Y_BIG * 100:.0f} % → sirf ~{GOOD_BIG:.0f}",
    f"Area 4× → achhi chips ~{GOOD_EX / GOOD_BIG:.0f}× kam. Isliye synthesis me har transistor bachana kaam ka",
    "!Ye example values hain — asli defect density foundry aur node pe depend karti hai"], 44, size=30)

reveal("Myths vs Sach", [
    "!Myth: chip India me fab nahi hui to desi nahi.  Sach: design + IP hi sabse keemti hissa; fabless model duniya bhar me normal",
    "Myth: 12 nm = transistor 12 nm ka.  Sach: node ka naam ek generation label hai, kisi ek size ka naap nahi",
    "Myth: chip design = sirf hardware.  Sach: Verilog, scripting, Python — kaafi kaam code jaisa",
    "Myth: launch hua = kal dukaan me.  Sach: kai chips prototype stage pe; production 2027 se"], 36, size=30)

reveal("Aapke liye (ECE students)", [
    "!Roles: RTL design, verification, physical design, DFT (testing), analog/RF layout",
    "Seekho: Digital Electronics + CMOS (syllabus me hai!), Verilog, STA (timing), thoda Python",
    "Free tools: Icarus Verilog (simulate), Yosys (synthesis), OpenROAD (layout) — laptop pe",
    "Project idea: 4-bit ALU Verilog me likho, testbench se verify karo, Yosys se gate count dekho",
    "1 lakh+ engineers 4 saal me trained ho chuke — competition hai, isliye project + GitHub portfolio banao"], 36, size=30)

reveal("Quick Quiz", [
    "Q1. Fabless company kya karti hai?  → chip design karti hai, manufacturing foundry se",
    "Q2. Tape-out kya hai?  → final layout (GDSII) foundry ko bhejna",
    f"Q3. AOI21 + INV me kitne transistor?  → {T_OPT} (AND + OR se {T_NAIVE})",
    f"Q4. Path delay 0.8 ns ho to max clock?  → {F_MAX_GHZ} GHz",
    "Q5. Badi die me yield kyun girti hai?  → zyada area = defect padne ka zyada chance"], 32, size=29)

im, d, m, y = base(W, H, None)
d.text((m, 250), "Full theory PDF → description link", font=font(66, "Bold"), fill=FG)
d.text((m, 370), "Agla video: 5 V Regulated Power Supply", font=font(56, "Bold"), fill=ACC)
d.text((m, 450), "Transformer, bridge, capacitor, 7805 — Basic Circuits 08", font=font(40, "Medium"), fill=FG)
d.text((m, 515), "Link screen pe hai →", font=font(40, "Medium"), fill=BLUE)
d.rounded_rectangle([1220, 640, 1820, 1000], 28, outline=MUT, width=3)
d.text((1520, 820), "Subscribe", font=font(64, "Bold"), fill=(255, 80, 80), anchor="mm")
scenes.append([(im, 9)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 440), "India ke", font=font(110, "Bold"), fill=FG)
d.text((m, 570), "10 desi chips", font=font(110, "Bold"), fill=ACC)
d.text((m, 720), "chip bani kaise?", font=font(90, "Bold"), fill=FG)
d.text((m, 860), "18 Dec 2026, Semicon 2.0", font=font(56, "Medium"), fill=MUT)
paste(im, f"{OUT}/c_flow_s.png", 20, 980, 1040)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Khabar", True)
d.text((m, 450), f"{TARGET_COS}+", font=font(150, "Bold"), fill=ACC)
d.text((m, 630), "chip design companies", font=font(60, "Bold"), fill=FG)
d.text((m, 800), f"{SHARE_NOW} % → {SHARE_2032} %", font=font(130, "Bold"), fill=GRN)
d.text((m, 970), "duniya ke chip designers", font=font(60, "Bold"), fill=FG)
d.text((m, 1050), "India me (2032 tak)", font=font(60, "Bold"), fill=FG)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "8 steps", True)
paste(im, f"{OUT}/c_flow_s.png", 20, 360, 1040)
bullets(d, ["!Code → verify → gates → layout → tape-out → fab", "Fabless = design apna, fab foundry ka"], m, 900, SW - 2 * m, size=50)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Code se gates", True)
paste(im, f"{OUT}/c_gates_s.png", 20, 360, 1040)
bullets(d, [f"!{T_NAIVE} ki jagah {T_OPT} transistors, kaam wahi"], m, 900, SW - 2 * m, size=54)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Sabse mushkil", True)
d.text((m, 520), "32-bit adder", font=font(90, "Bold"), fill=FG)
d.text((m, 640), "ke saare test:", font=font(80, "Bold"), fill=FG)
d.text((m, 800), f"~{YRS_32:.0f} saal!", font=font(140, "Bold"), fill=RED)
d.text((m, 990), "(1 arab test/sec pe)", font=font(56, "Medium"), fill=MUT)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Wafer ka maths", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 330, 1040)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Quiz", True)
d.text((m, 600), "Chip India me fab", font=font(76, "Bold"), fill=ACC)
d.text((m, 700), "nahi hui to desi nahi?", font=font(76, "Bold"), fill=ACC)
bullets(d, ["Galat. Design aur IP hi asli keemat hai — Qualcomm, Nvidia bhi fabless hain."], m, 860, SW - 2 * m, size=50)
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
