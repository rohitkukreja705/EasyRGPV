import os, subprocess, sys
from PIL import Image, ImageDraw
from common import (font, circuit, graph, ARRESTS, N_ARREST, N_STATES, N_LOC, PHONES, LAPTOPS, APK_COMPLAINTS, APK_LOSS,
                    AVG_LOSS, SIDELOAD_PCT, RISKY, OTP_DIGITS, OTP_SPACE, TRIES, GUESS_P, NUMBERS)

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "INTERESTING TECH  •  02  •  FAKE APK & OTP FRAUD"
STAG = "INTERESTING TECH • 02"
NAME = "Tech02_Fake_APK_OTP_Fraud"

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
im, d, m, y = base(W, H, None)
d.text((m, 210), "Ek APK file →", font=font(100, "Bold"), fill=FG)
d.text((m, 335), "khaali bank account?", font=font(80, "Bold"), fill=RED)
d.text((m, 470), "Interesting Tech  •  Part 02  •  Cyber safety", font=font(46, "Medium"), fill=ACC)
d.text((m, 550), f"Dec 2026: {N_ARREST} arrest, {N_STATES} states — fake app se OTP chori kaise hoti thi?", font=font(38, "Medium"), fill=MUT)
paste(im, f"{OUT}/circuit_short.png", 1060, 610, 800)
d.text((m, 960), "Theory PDF + sources description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Khabar: kya hua? (I4C, Dec 2026)", [
    f"!1–3 Dec 2026: I4C (Home Ministry) + state police ke raids, {N_LOC} jagah, {N_STATES} states/UTs",
    f"{N_ARREST} arrest: Jharkhand {ARRESTS['Jharkhand']}, Rajasthan {ARRESTS['Rajasthan']}, Bihar {ARRESTS['Bihar']}, UP {ARRESTS['UP']}, Delhi {ARRESTS['Delhi']}, baaki 1-1",
    f"{PHONES} phone, {LAPTOPS} laptop/computer, SIM cards zabt; 10 Dec ko announce hua",
    "Gang fake Android APK banati aur failati thi: sarkari yojana, bill payment, messaging / video-call ya 'update' ke naam pe",
    f"!2026 me NCRP portal pe APK fraud ki {APK_COMPLAINTS:,} complaints, ~₹133 crore ka nuksaan"], 34, size=37)

def apk_extra(im, d, m, y):
    d.rounded_rectangle([1150, y + 10, 1850, y + 470], 24, outline=ACC, width=3)
    d.text((1500, y + 60), "app.apk = ZIP file", font=font(42, "Bold"), fill=ACC, anchor="mm")
    rows = [("AndroidManifest.xml", "permissions ki list"), ("classes.dex", "app ka code"),
            ("res/, assets/", "icon, screens"), ("META-INF/", "developer signature")]
    for k, (a, b) in enumerate(rows):
        yy = y + 140 + k * 82
        d.text((1190, yy), a, font=font(32, "Bold"), fill=FG, anchor="lm")
        d.text((1190, yy + 34), b, font=font(26, "Medium"), fill=MUT, anchor="lm")

reveal("APK kya hai?", [
    "!APK = Android Package: app install karne wali file (andar se ek ZIP)",
    "Manifest me likha hota hai app kaun si permissions maangegi",
    "Play Store se app aaye to Google pehle scan karta hai; WhatsApp / browser se aayi APK = 'sideload' — yeh check skip",
    "Install ke baad app wahi kar sakti hai jiski permission aapne 'Allow' ki",
    "!Isliye asli khel permissions ka hai — naam aur icon kuch bhi ho sakta hai"], 44, extra=apk_extra, size=30)

def circ_steps():
    steps = []
    notes = ["Peele: fraudster ki chaal;  laal: jahan nuksaan hota hai",
             "!Hare tags: har step pe chain todne ka tareeka",
             "Ek bhi green step follow kiya to chain toot jaati hai"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "Fraud ka flow (diagram)")
        yy = paste(im, f"{OUT}/circuit_dark.png", 380, 165, 1160)
        bullets(d, notes[:k], m, yy + 4, W - 2 * m, size=31, gap=4)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
circ_steps()

reveal("OTP chori: andar ki technology", [
    "1. SMS permission (RECEIVE_SMS / READ_SMS): har naya SMS aate hi Android app ko bata deta hai",
    "2. App message me 6 digit ka number dhoondhti hai — yahi OTP",
    "3. Internet se chupke se fraudster ke server ko bhej deti hai — screen pe kuch nahi dikhta",
    "4. Notification access: dusre apps ke notifications bhi padh leti hai",
    "!5. Accessibility: screen ka text padhna aur khud button dabana — sabse khatarnak permission"], 40, size=38)

im, d, m, y = base(W, H, "Real numbers (news reports, Dec 2026)")
table(d, m, y + 10, W - 2 * m, ["Kya", "Number"], [[a, b] for a, b in NUMBERS], None, size=32, rowh=80)
d.text((W // 2, 1000), "Sources: Moneylife, Sentinel Assam, ANI / Republic, Inc42 — links description me", font=font(28, "Medium"), fill=MUT, anchor="mm")
scenes.append([(im, 24)])

im, d, m, y = base(W, H, "Graph: arrests aur install ka source")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

reveal("Calculation: numbers ka matlab", [
    f"Average nuksaan / complaint = ₹133 crore ÷ {APK_COMPLAINTS:,} ≈ ₹{round(AVG_LOSS, -2):,.0f}",
    f"6 digit OTP: 10^6 = {OTP_SPACE:,} combinations;  maan lo {TRIES} try → guess chance {GUESS_P * 100:.4f} %",
    "!Isliye fraudster OTP guess nahi karta — chura leta hai (SMS permission ya phone call pe pooch ke)",
    f"Google ke hisaab se badi fraud-malware families ke >{SIDELOAD_PCT} % installs browser / messaging / file manager se",
    "India pilot (2024 se): aisi sideloaded APK jo SMS / notification / accessibility maange → Play Protect install block"], 44, size=35)

reveal("Myths vs Sach", [
    "!Myth: maine OTP kisi ko bataya hi nahi, to safe hoon.  Sach: SMS permission wali app khud padh leti hai",
    "Myth: icon pe sarkari logo hai to app asli hai.  Sach: naam aur logo copy karna 1 minute ka kaam",
    "!Myth: PDF / photo dekhne ke liye app install karni padti hai.  Sach: 'Invitation.apk' document nahi, app hai",
    "Myth: sirf naye log fraud me fanste hain.  Sach: urgent deadline wale message sabko target karte hain"], 42, size=36)

reveal("Kaise bachein (aaj hi karo)", [
    "!App sirf Play Store / official site se; 'Install unknown apps' OFF rakho",
    "SMS, Notification access, Accessibility maange to ruko — torch ya bill app ko inki zaroorat nahi",
    "Android 13+: sideloaded app ke liye ye settings 'Restricted' aati hain — 'Allow restricted settings' mat dabao",
    "OTP / UPI PIN kabhi share nahi; Play Protect ON rakho",
    "!Fraud hua? Turant 1930 call karo ya cybercrime.gov.in pe report, aur bank ko batao"], 40, size=36)

reveal("Quick Quiz", [
    "Q1. APK andar se kya hai?  → ZIP file: manifest + code + resources + signature",
    "Q2. 'Sideload' ka matlab?  → Play Store ke bahar se app install karna",
    "Q3. OTP chori ke liye sabse common permissions?  → RECEIVE_SMS / READ_SMS",
    "Q4. Sabse khatarnak permission?  → Accessibility: screen padh bhi sakti, tap bhi kar sakti",
    "Q5. Cyber fraud helpline?  → 1930 (aur cybercrime.gov.in)"], 30, size=36)

im, d, m, y = base(W, H, None)
d.text((m, 250), "Full theory PDF + sources → description", font=font(62, "Bold"), fill=FG)
d.text((m, 370), "Agla video: Transistor Switch se Relay", font=font(56, "Bold"), fill=ACC)
d.text((m, 450), "Arduino ke 5 V pin se 12 V relay — BC547 + diode", font=font(40, "Medium"), fill=FG)
d.text((m, 515), "Link screen pe hai →", font=font(40, "Medium"), fill=BLUE)
d.rounded_rectangle([1220, 640, 1820, 1000], 28, outline=MUT, width=3)
d.text((1520, 820), "Subscribe", font=font(64, "Bold"), fill=(255, 80, 80), anchor="mm")
scenes.append([(im, 9)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 440), "1 APK file", font=font(120, "Bold"), fill=FG)
d.text((m, 580), "= OTP chori?", font=font(110, "Bold"), fill=RED)
d.text((m, 740), f"{N_ARREST} arrest, {N_STATES} states (Dec 2026)", font=font(56, "Medium"), fill=FG)
paste(im, f"{OUT}/circuit_short.png", 30, 900, 1020)
d.text((m, 1560), "Kaise? 50 sec me samjho", font=font(60, "Bold"), fill=ACC)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Khabar", True)
bullets(d, [f"!I4C raids: {N_LOC} jagah, {N_STATES} states", f"{N_ARREST} arrest, {PHONES} phone zabt",
            "Fake sarkari / bill / update apps", f"2026: {APK_COMPLAINTS:,} APK complaints, ~₹133 crore"], m, 420, SW - 2 * m, size=56, gap=40)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "6 steps", True)
yy = paste(im, f"{OUT}/circuit_short.png", 30, 400, 1020)
bullets(d, ["!Link → install → permission → OTP chori → paisa gaya"], m, yy + 40, SW - 2 * m, size=48)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Andar ki tech", True)
bullets(d, ["!SMS permission: har SMS app ko bhi milta hai", "App 6 digit ka OTP dhoondhti hai", "Chupke se server ko bhej deti hai",
            "Accessibility: screen padh ke khud tap"], m, 420, SW - 2 * m, size=56, gap=40)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Numbers", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 330, 1040)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Bachao", True)
d.text((m, 520), "Play Store only", font=font(84, "Bold"), fill=GRN)
d.text((m, 660), "SMS permission? NO", font=font(84, "Bold"), fill=ACC)
d.text((m, 800), "OTP share? NEVER", font=font(84, "Bold"), fill=RED)
d.text((m, 980), "Fraud hua → 1930", font=font(84, "Bold"), fill=FG)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Quiz", True)
d.text((m, 600), "'Invitation.apk'", font=font(80, "Bold"), fill=ACC)
d.text((m, 700), "document hai ya app?", font=font(70, "Bold"), fill=ACC)
bullets(d, ["App! .apk = Android app. Document kabhi install nahi hota."], m, 860, SW - 2 * m, size=52)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "Theory PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "channel pe hai", font=font(60, "Medium"), fill=FG)
d.text((m, 1100), "Share karo — kisi ka account bachega", font=font(48, "Medium"), fill=MUT)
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
