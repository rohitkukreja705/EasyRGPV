import os, subprocess, sys
from PIL import Image, ImageDraw
from common import *

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "INTERESTING TECH  •  06  •  CSE  •  APP OUTAGE"
STAG = "INTERESTING TECH • 06"
NAME = "Tech06_App_Outage"

circuit(f"{OUT}/c_path.png"); circuit(f"{OUT}/c_shared.png", mode="shared")
circuit(f"{OUT}/c_path_s.png", label=False); circuit(f"{OUT}/c_shared_s.png", mode="shared", label=False)
bgp(f"{OUT}/bgp.png", scale=1.4)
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

def cr(n): return f"{n / 1e7:g} crore"

# 1 title / hook
im, d, m, y = base(W, H, None)
d.text((m, 200), "WhatsApp, Instagram", font=font(96, "Bold"), fill=FG)
d.text((m, 315), "ek saath band kyun?", font=font(96, "Bold"), fill=ACC)
d.text((m, 450), "14 Dec 2026 ka outage  •  bade apps down kaise hote hain", font=font(42, "Medium"), fill=FG)
d.text((m, 520), "DNS, BGP, load balancer, retry storm — andar ki technology", font=font(36, "Medium"), fill=MUT)
paste(im, f"{OUT}/c_shared_s.png", 960, 570, 900)
d.text((m, 960), "Theory PDF ka link description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Khabar: kya hua? (14 Dec 2026)", [
    f"!Somvaar 14 Dec 2026, subah ~{T_START} se WhatsApp pe messages jaane band",
    f"Downdetector India: WhatsApp {WA_REPORTS:,}+ reports, Instagram {IG_REPORTS:,}+; Facebook pe bhi dikkat",
    "Kuch ghanton me services dheere-dheere normal hui",
    "!Wajah: Meta ne abhi tak cause nahi bataya (reports ke hisaab se)",
    "Usi subah Microsoft Azure me bhi dikkat thi — dono jude the ya nahi, clear nahi"], 30, size=32)

def pic(title, img, notes, w=1500, x=210):
    steps = []
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, title)
        yy = paste(im, img, x, 150, w)
        bullets(d, notes[:k], m, yy - 20, W - 2 * m, size=29, gap=2)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)

pic("Ek message ka safar", f"{OUT}/c_path_s.png", [
    "!DNS: naam ko IP me badalta hai  •  BGP: internet ke routers ko raasta batata hai",
    "Load balancer requests baant ta hai  •  servers + database kai data centres me copies"], w=1380, x=270)
pic("Teen apps, ek common layer", f"{OUT}/c_shared_s.png", [
    "!Ek hi company ke apps DNS, network, login, deploy system share karte hain",
    "Common layer gire → sab ek saath down (2026 ka cause confirmed nahi, ye pattern hai)"], w=1380, x=270)

im, d, m, y = base(W, H, "Asli example: 4 Oct 2021")
yy = paste(im, f"{OUT}/bgp.png", 160, 170, 1064)
d.multiline_text((1270, 260), f"~{H_2021_LO:.0f}–{H_2021_HI:.0f} ghante\nFacebook, Instagram,\nWhatsApp band\n\nCause: config\ncommand, hack nahi\n\n(Meta engineering\nblog, Cloudflare,\nThousandEyes)", font=font(36, "Bold"), fill=ACC, spacing=10)
scenes.append([(im, 30)])

reveal("Retry storm: users khud load badhaate hain", [
    "!App fail → phone turant dobara try karta hai. Crore phones × har second retry = toofan",
    f"Har 1 s retry: 1 minute me ek phone {N_FIXED} requests → {cr(USERS)} phones = {REQ_FIXED / 1e7:g} crore",
    f"Exponential backoff: 1, 2, 4, 8, 16 s ruko → sirf {N_BACK} requests → {REQ_BACK / 1e7:g} crore ({RATIO:.0f}× kam)",
    "Jitter: har phone thoda random wait kare, taaki sab ek saath na aayein",
    "!Isliye server theek hone pe bhi recovery dheere hoti hai — load dheere kholna padta hai"], 34, size=30)

im, d, m, y = base(W, H, "Graph: '9s' ka khel + backoff")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

reveal("Calculation: numbers ka matlab", [
    f"99.9 % uptime = saal me {DOWN_999_H:.2f} ghante band;  99.99 % = {DOWN_9999_MIN:.1f} min;  99.999 % = {DOWN_99999_MIN:.2f} min",
    f"Saal me ek 3 ghante ka outage → availability {A_3H:.3f} % (four nines gaye)",
    f"Series: 5 layers, har ek 99.99 % → poora system 0.9999⁵ = {A_SERIES * 100:.2f} %",
    f"Parallel: ek server 99 %; 2 copies → {A_PAR2 * 100:.2f} %, 3 copies → {A_PAR3 * 100:.4f} %",
    "!Copies (redundancy) madad karti hain — par jo layer SAB share karte hain, woh single point of failure"], 44, size=30)

reveal("Myths vs Sach", [
    "!Myth: outage = hacking.  Sach: zyada tar galat config/update ya network change (jaise 2021)",
    "Myth: app delete karke dobara daalo.  Sach: dikkat server side hai, phone me nahi",
    "Myth: messages gayab ho gaye.  Sach: phone pe ruke rehte hain (clock icon), service lautne pe jaate hain",
    "Myth: bade companies kabhi down nahi hoti.  Sach: 100 % uptime possible nahi, sirf 9s badhaate hain"], 34, size=31)

reveal("Aapke liye (students)", [
    "!Outage me: Downdetector / official status dekho; app reinstall mat karo, OTP/login baar baar mat maango",
    "Fake 'WhatsApp theek karo' links aur APK se bacho — outage ke time scam badhte hain",
    "Seekho: DNS, BGP, load balancing, caching — Computer Networks ke syllabus me hi hain",
    "Career: SRE / DevOps / cloud engineer yahi systems chalaate hain: canary deploy, rollback, backoff",
    "Project idea: apni website ka uptime monitor + retry with backoff code me likho"], 34, size=30)

reveal("Quick Quiz", [
    "Q1. DNS ka kaam?  → naam (whatsapp.com) ko IP address me badalna",
    "Q2. BGP route hat jaaye to?  → internet ko us IP tak pahunchne ka raasta hi nahi milta",
    f"Q3. 99.99 % uptime = saal me kitna downtime?  → ~{DOWN_9999_MIN:.0f} minute",
    "Q4. Retry storm kaise rokein?  → exponential backoff + jitter",
    "Q5. Ek company ke 3 apps ek saath kyun girte hain?  → shared infrastructure (single point of failure)"], 32, size=29)

im, d, m, y = base(W, H, None)
d.text((m, 250), "Full theory PDF → description link", font=font(66, "Bold"), fill=FG)
d.text((m, 370), "Agla video: H-Bridge Motor Driver", font=font(56, "Bold"), fill=ACC)
d.text((m, 450), "4 switch se DC motor aage-peeche — Basic Circuits 07", font=font(40, "Medium"), fill=FG)
d.text((m, 515), "Link screen pe hai →", font=font(40, "Medium"), fill=BLUE)
d.rounded_rectangle([1220, 640, 1820, 1000], 28, outline=MUT, width=3)
d.text((1520, 820), "Subscribe", font=font(64, "Bold"), fill=(255, 80, 80), anchor="mm")
scenes.append([(im, 9)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 440), "WhatsApp +", font=font(110, "Bold"), fill=FG)
d.text((m, 570), "Instagram", font=font(110, "Bold"), fill=FG)
d.text((m, 700), "ek saath band?", font=font(100, "Bold"), fill=ACC)
d.text((m, 850), "14 Dec 2026, subah 9 baje", font=font(56, "Medium"), fill=MUT)
paste(im, f"{OUT}/c_shared_s.png", 20, 980, 1040)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Message ka safar", True)
paste(im, f"{OUT}/c_path_s.png", 20, 360, 1040)
bullets(d, ["!DNS → BGP → load balancer → servers → database", "Ek layer gire, message ruk jaata hai"], m, 1000, SW - 2 * m, size=50)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Teeno ek saath kyun?", True)
paste(im, f"{OUT}/c_shared_s.png", 20, 360, 1040)
bullets(d, ["!Common layer = single point of failure", "2026 ka cause Meta ne nahi bataya"], m, 1000, SW - 2 * m, size=50)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "2021 me kya hua tha", True)
paste(im, f"{OUT}/bgp.png", 20, 360, 1040)
d.text((m, 1100), "Ek command →", font=font(80, "Bold"), fill=FG)
d.text((m, 1200), "6+ ghante band", font=font(90, "Bold"), fill=RED)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Retry storm", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 330, 1040)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "99.9 % kaafi nahi?", True)
d.text((m, 520), "99.9 % =", font=font(80, "Bold"), fill=FG)
d.text((m, 620), f"{DOWN_999_H:.2f} ghante/saal", font=font(100, "Bold"), fill=RED)
d.text((m, 820), "99.99 % =", font=font(80, "Bold"), fill=FG)
d.text((m, 920), f"{DOWN_9999_MIN:.0f} minute/saal", font=font(100, "Bold"), fill=GRN)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Quiz", True)
d.text((m, 600), "Outage me app", font=font(80, "Bold"), fill=ACC)
d.text((m, 700), "reinstall karein?", font=font(80, "Bold"), fill=ACC)
bullets(d, ["Nahi. Dikkat server pe hai, phone me nahi. Messages phone pe ruke rehte hain."], m, 860, SW - 2 * m, size=50)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Next: H-Bridge Motor Driver", font=font(52, "Medium"), fill=MUT)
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
