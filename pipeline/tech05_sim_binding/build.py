import os, subprocess, sys
from PIL import Image, ImageDraw
from common import *

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "INTERESTING TECH  •  05  •  IT  •  SIM BINDING"
STAG = "INTERESTING TECH • 05"
NAME = "Tech05_SIM_Binding"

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
RED = (255, 107, 107); GRN = (80, 220, 140)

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

# 1 title / question
circuit(f"{OUT}/otp_dark.png", mode="otp")
circuit(f"{OUT}/otp_short.png", mode="otp", label=False)
auth(f"{OUT}/auth_dark.png", scale=1.3)

im, d, m, y = base(W, H, None)
d.text((m, 210), "1 Jan se WhatsApp", font=font(100, "Bold"), fill=FG)
d.text((m, 335), "bina SIM nahi?", font=font(86, "Bold"), fill=RED)
d.text((m, 470), "Interesting Tech  •  Part 05  •  IT", font=font(46, "Medium"), fill=ACC)
d.text((m, 550), "SIM binding ka naya niyam — aur andar ki technology: OTP, SIM key, device check", font=font(36, "Medium"), fill=MUT)
paste(im, f"{OUT}/circuit_short.png", 1000, 610, 860)
d.text((m, 960), "Theory PDF + sources description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Khabar: kya hua? (12 Dec 2026)", [
    "!Sanchar mantralaya (DoT): 1 Jan 2027 se messaging apps naye account sirf SIM binding ke saath banayenge",
    "WhatsApp, Telegram, Signal jaise apps;  niyam pehli baar 28 Nov 2025 ko aaye, deadline badh kar 31 Dec 2026",
    "Purane account (31 Dec 2026 tak wale): app khud background me check karega ki registered number ka SIM phone me hai",
    "!Check fail → pehle notice aur help, phir dheere dheere restriction, aakhir me logout; niyam poora karo to wapas login",
    f"Wajah: number se account bana ke bina SIM chalana — fraud trace karna mushkil.  2025 me cyber fraud se ₹{FRAUD_CR:,}+ crore ka nuksaan"], 40, size=31)

def otp_steps():
    steps = []
    notes = ["!Aaj: number daalo → OTP SMS aaya → OTP daala → account ON. Bas itna",
             "OTP sirf itna saabit karta hai ki us PAL SIM wale phone tak SMS pahuncha",
             "!Loophole: OTP kisi tarah fraudster tak pahunch gaya (call pe maang liya) → woh apne phone pe aapke number se account chalaye"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Problem: OTP sirf ek baar ka check")
        yy = paste(im, f"{OUT}/otp_dark.png", 380, 165, 1160)
        bullets(d, notes[:k], m, yy + 4, W - 2 * m, size=30, gap=4)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
otp_steps()

def sim_step():
    steps = []
    notes = [f"!SIM ek chhota computer chip hai. Card pe ICCID ({ICCID_DIGITS[0]}–{ICCID_DIGITS[1]} digit serial)",
             f"Andar IMSI ({IMSI_DIGITS} digit): network me aapki pehchaan; India ka country code (MCC) {MCC_INDIA[0]}/{MCC_INDIA[1]}",
             f"Asli raaz: secret key Ki ({KI_BITS} bit) — SIM se kabhi bahar nahi nikalti",
             "Network RAND bhejta hai, SIM Ki se jawab (RES) banata hai; operator apni copy se milata hai = challenge-response"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "SIM ke andar kya hai?")
        paste(im, f"{OUT}/auth_dark.png", 930, 190, 940)
        bullets(d, notes[:k], m, y + 10, 800, size=30)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
sim_step()

def bind_steps():
    steps = []
    notes = ["!Common tareeka (UPI apps yahi karte hain): app aapke phone ke SIM se ek SMS server ko bhejta hai",
             "Server dekhta hai: SMS ka sender number = registered number? Haan → SIM isi phone me hai",
             "!Phir app samay samay pe dekhta hai ki wahi SIM abhi bhi phone me hai; phone ki ek secret key bhi device se bandh jaati hai"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "SIM binding kaise check hota hai?")
        yy = paste(im, f"{OUT}/circuit_dark.png", 380, 165, 1160)
        bullets(d, notes[:k], m, yy + 4, W - 2 * m, size=30, gap=4)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
bind_steps()

def users_extra(im, d, m, y):
    d.rounded_rectangle([1180, y + 10, 1850, y + 480], 24, outline=ACC, width=3)
    d.text((1515, y + 60), "Purane users ke 4 step", font=font(34, "Bold"), fill=ACC, anchor="mm")
    for k, (t, c) in enumerate([("1. Auto check (background)", GRN), ("2. Notice + help", FG), ("3. Dheere restriction", ACC), ("4. Logout (wapas aa sakte)", RED)]):
        d.text((1240, y + 140 + k * 80), t, font=font(32, "Bold"), fill=c, anchor="lm")

reveal("Naye vs purane account", [
    "!Naya account 1 Jan 2027 se: registered number ka SIM usi phone me hona zaroori",
    "Purana account: automatic check; ek hi SIM wale phone pe zyadatar users ko kuch karna hi nahi padega",
    "Dual SIM, naya phone, ya doosra SIM laga ho → app screen pe steps batayega",
    "!WhatsApp Web / desktop chalta rahega: laptop me SIM nahi chahiye, bas SIM-bound phone se link karo"], 38, extra=users_extra, size=31)

im, d, m, y = base(W, H, "Graph: timeline  +  OTP vs SIM key")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

reveal("Calculation: numbers ka matlab", [
    f"6 digit OTP = 10⁶ = 10 lakh options;  {OTP_TRIES} try me guess ka chance = {OTP_TRIES}/10⁶ = {P_GUESS * 100:.4f} %",
    "!Matlab OTP guess karna mushkil hai — fraud OTP guess se nahi, aapse OTP MAANG kar hota hai",
    f"SIM key Ki = 2¹²⁸ ≈ 3.4 × 10³⁸ options (log₁₀ = {LOG_KI:.1f}) — aur woh chip se bahar hi nahi aati",
    "Isliye check 'OTP kisne daala' se badal kar 'SIM kis phone me hai' pe aa raha hai",
    f"Timeline: 28 Nov 2025 → 26 Feb 2026 = {(D_OLD_DEADLINE - D_RULES).days} din (pehli deadline);  aaj 19 Dec se 1 Jan = {DAYS_LEFT} din"], 44, size=31)

reveal("Myths vs Sach", [
    "!Myth: 1 Jan ko sabka WhatsApp band.  Sach: purane accounts ke liye graded check — notice, help, phir restriction",
    "Myth: laptop pe WhatsApp Web ke liye SIM chahiye.  Sach: nahi, SIM-bound phone se link kaafi",
    "!Myth: SIM binding se app aapke message padhega.  Sach: yeh sirf SIM aur number ka check hai, chat content ka nahi",
    "Myth: ab fraud khatam.  Sach: OTP/PIN maangne wale calls ab bhi aayenge — kabhi share mat karo"], 42, size=32)

reveal("Aapke liye kya karna hai?", [
    "!Jis number se WhatsApp hai, woh SIM phone me active rakho; dual SIM me sahi slot app ko dikhao",
    "Naya phone / SIM change: pehle SIM lagao, phir app ka verification",
    "!OTP, UPI PIN kisi ko mat do; achanak 'No service' aaye to SIM swap ho sakta hai — turant operator ko call",
    "Sanchar Saathi portal pe dekho aapke naam pe kitne number hain; fraud → 1930 ya cybercrime.gov.in",
    "IT/CSE student: authentication factors, challenge-response, device binding — security syllabus seedha news me"], 40, size=31)

reveal("Quick Quiz", [
    "Q1. OTP kya saabit karta hai?  → us pal SMS aapke SIM wale phone tak pahuncha",
    f"Q2. SIM ki secret key ka naam aur size?  → Ki, {KI_BITS} bit; SIM se bahar nahi aati",
    "Q3. Challenge-response me network kya bhejta hai?  → RAND; SIM RES lauta-ta hai",
    "Q4. UPI jaisa SIM check kaise hota hai?  → phone ke SIM se SMS, server sender number milata hai",
    "Q5. 1 Jan 2027 se kya badla?  → naye messaging accounts sirf SIM binding se"], 30, size=32)

im, d, m, y = base(W, H, None)
d.text((m, 250), "Full theory PDF + sources → description", font=font(62, "Bold"), fill=FG)
d.text((m, 370), "Agla video: Op-Amp Amplifier", font=font(56, "Bold"), fill=ACC)
d.text((m, 450), "Inverting & Non-inverting — gain khud design karo", font=font(40, "Medium"), fill=FG)
d.text((m, 515), "Link screen pe hai →", font=font(40, "Medium"), fill=BLUE)
d.rounded_rectangle([1220, 640, 1820, 1000], 28, outline=MUT, width=3)
d.text((1520, 820), "Subscribe", font=font(64, "Bold"), fill=(255, 80, 80), anchor="mm")
scenes.append([(im, 9)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 440), "1 Jan se", font=font(120, "Bold"), fill=FG)
d.text((m, 580), "SIM binding", font=font(110, "Bold"), fill=RED)
d.text((m, 740), "WhatsApp, Telegram, Signal...", font=font(58, "Medium"), fill=FG)
paste(im, f"{OUT}/circuit_short.png", 30, 880, 1020)
d.text((m, 1560), "Andar ki tech 50 sec me", font=font(60, "Bold"), fill=ACC)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Khabar (12 Dec 2026)", True)
bullets(d, ["!1 Jan 2027 se naye account sirf SIM binding se",
            "Purane: auto check, phir notice, phir restriction",
            "Laptop/Web: SIM nahi chahiye, phone se link"], m, 420, SW - 2 * m, size=54, gap=40)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "OTP ki kamzori", True)
yy = paste(im, f"{OUT}/otp_short.png", 30, 400, 1020)
bullets(d, ["!OTP = sirf ek baar ka check", "OTP kisi aur ko mila → account uske phone pe"], m, yy + 40, SW - 2 * m, size=50)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "SIM ka raaz", True)
paste(im, f"{OUT}/auth_dark.png", 20, 420, 1040)
bullets(d, [f"!Ki = {KI_BITS} bit secret key", "Chip se bahar nahi aati"], m, 1100, SW - 2 * m, size=56)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Binding check", True)
yy = paste(im, f"{OUT}/circuit_short.png", 30, 400, 1020)
bullets(d, ["!SIM se SMS → sender = registered?", "Phir baar baar: wahi SIM phone me?"], m, yy + 40, SW - 2 * m, size=50)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Numbers", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 330, 1040)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Quiz", True)
d.text((m, 600), "Fraud OTP guess", font=font(84, "Bold"), fill=ACC)
d.text((m, 700), "karke hota hai?", font=font(84, "Bold"), fill=ACC)
bullets(d, [f"Nahi! 3 try me chance sirf {P_GUESS * 100:.4f} %. Fraud aapse OTP maang kar hota hai — kabhi share mat karo."], m, 860, SW - 2 * m, size=50)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Sources description me", font=font(48, "Medium"), fill=MUT)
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
