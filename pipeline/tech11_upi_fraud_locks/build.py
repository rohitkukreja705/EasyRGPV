import os, subprocess, sys
from PIL import Image, ImageDraw
from common import *

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
RED = (255, 107, 107); GRN = (80, 220, 140)
TAG = "INTERESTING TECH  •  11  •  UPI FRAUD & THE 3 LOCKS OF UPI SECURITY"
STAG = "INTERESTING TECH • 11"
NAME = "Tech11_UPI_Fraud_Locks"
VOICE, LANG = "hm_omega", "hi"      # Kokoro fallback only

circuit(f"{OUT}/locks_dark.png")
circuit(f"{OUT}/trick_dark.png", mode="trick")
for h in ("lock1", "lock2", "lock3"): circuit(f"{OUT}/locks_{h}.png", hl=h)
circuit(f"{OUT}/locks_short.png", label=False)
circuit(f"{OUT}/trick_short.png", label=False, mode="trick")
circuit(f"{OUT}/lock2_short.png", label=False, hl="lock2")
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


def pic(title, img, notes, w=1500, x=210, size=30):
    steps = []
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, title)
        yy = paste(im, img, x, 150, w)
        bullets(d, notes[:k], m, yy - 10, W - 2 * m, size=size, gap=4)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)


def bigcard(d, x0, y0, x1, y1, rows, title=None, tcol=BLUE):
    d.rounded_rectangle([x0, y0, x1, y1], 24, outline=ACC, width=3)
    yy = y0 + 40
    if title:
        d.text(((x0 + x1) / 2, yy + 10), title, font=font(32, "Bold"), fill=tcol, anchor="mm"); yy += 80
    for a, b, c in rows:
        d.text((x0 + 30, yy), a, font=font(30, "Medium"), fill=FG, anchor="lm")
        d.text((x1 - 30, yy), b, font=font(34, "Bold"), fill=c, anchor="rm"); yy += 90

L27 = f"{C27} lakh"; R27 = f"₹{A27:,.2f} crore"

# 0 hook: the result first
st = []
for k in range(3):
    im, d, m, y = base(W, H, None)
    d.text((m, 170), "UPI frauds, Apr–Nov 2026", font=font(54, "Medium"), fill=FG)
    d.text((m, 235), L27, font=font(130, "Bold"), fill=RED)
    if k >= 1:
        d.text((m, 410), f"More than all of last year ({C26} lakh)", font=font(46, "Medium"), fill=FG)
    if k >= 2:
        paste(im, f"{OUT}/locks_short.png", 820, 520, 1040)
        d.text((m, 560), "Yet UPI has", font=font(64, "Bold"), fill=FG)
        d.text((m, 645), "3 LOCKS", font=font(110, "Bold"), fill=ACC)
        d.text((m, 960), "Interesting Tech • Part 11 • IT   |   Sources + PDF in the description", font=font(32, "Medium"), fill=BLUE)
    st.append((im, [1, 1, 1.8][k]))
scenes.append(st)

# 1 news
def news_extra(im, d, m, y):
    bigcard(d, 1230, y + 10, 1850, y + 470, [("Apr–Nov 2026", L27, RED), ("Amount", f"₹{A27:,.0f} cr", RED), ("All of FY26", f"{C26} lakh", BLUE), ("Amount", f"₹{A26:,.0f} cr", BLUE)], "Lok Sabha, 21 Dec 2026")
reveal("The news (21 Dec 2026)", [
    "Finance Ministry, written reply in the Lok Sabha (MoS Finance Pankaj Chaudhary)",
    f"!April–November 2026: {L27} UPI fraud cases, {R27}",
    f"Whole of FY 2025-26: {C26} lakh cases, ₹{A26:,.2f} crore",
    "Safeguards named: device binding, PIN-based two-factor authentication, limits, NPCI's AI/ML fraud monitoring"], 18, extra=news_extra, size=33, maxw=1100)

# 2 maths
def maths_extra(im, d, m, y):
    bigcard(d, 1230, y + 10, 1850, y + 380, [("Per case", f"≈ ₹{AVG_CASE:,.0f}", ACC), ("Days (1 Apr–30 Nov)", "244", FG), ("Per day", f"≈ {PER_DAY27:,.0f}", RED)], "Calculated")
reveal("Let's do the maths", [
    f"Average per case = ₹{A27:,.2f} crore ÷ {L27} = ₹{A27 * 1e7:,.0f} ÷ {C27 * 1e5:,.0f} ≈ ₹{AVG_CASE:,.0f}",
    f"1 Apr to 30 Nov = {list(DAYS.values())[-1]} days",
    f"!Cases per day = {C27 * 1e5:,.0f} ÷ {list(DAYS.values())[-1]} ≈ {PER_DAY27:,.0f} every day (FY26: ≈ {PER_DAY['FY26']:,.0f})",
    f"In 8 months: {MORE_CASES:.1f} % more cases and {MORE_AMT:.1f} % more money than all of FY26"], 18, extra=maths_extra, size=33, maxw=1100)

# 3 three locks
pic("Every UPI payment passes 3 locks", f"{OUT}/locks_dark.png", [
    "!Lock 1 phone + SIM  →  Lock 2 PIN  →  Lock 3 risk check  →  money moves bank to bank"], w=1380, x=270, size=32)

# 4 lock 1
pic("Lock 1: device binding (something you HAVE)", f"{OUT}/locks_lock1.png", [
    "Set-up: the app sends an SMS with a one-time token FROM your SIM",
    "!Server checks: did it come from YOUR registered number? Then it links the app to THIS phone",
    "New phone → bind again.  A stolen password alone can't pay"], w=1200, x=360, size=31)

# 5 lock 2
pic("Lock 2: the UPI PIN (something you KNOW)", f"{OUT}/locks_lock2.png", [
    "Encrypted on the phone; only YOUR bank can check it",
    "Phone (have) + PIN (know) = two-factor authentication",
    "!NPCI: enter the PIN ONLY to send money. It is NEVER needed to receive money"], w=1200, x=360, size=31)

# 6 lock 3 risk score (toy)
def risk_extra(im, d, m, y):
    x0, x1 = 1060, 1850; yy = y + 10
    d.rounded_rectangle([x0, yy, x1, yy + 590], 24, outline=ACC, width=3)
    d.text(((x0 + x1) / 2, yy + 45), "Toy risk score (illustration)", font=font(32, "Bold"), fill=BLUE, anchor="mm")
    for k, (a, p) in enumerate(RISK):
        d.text((x0 + 30, yy + 120 + k * 72), a, font=font(28, "Medium"), fill=FG, anchor="lm")
        d.text((x1 - 30, yy + 120 + k * 72), f"+{p}", font=font(32, "Bold"), fill=ACC, anchor="rm")
    d.line([(x0 + 30, yy + 480), (x1 - 30, yy + 480)], fill=MUT, width=2)
    d.text((x0 + 30, yy + 530), f"Total {RISK_TOTAL}  >  limit {RISK_LIMIT}", font=font(34, "Bold"), fill=RED, anchor="lm")
    d.text((x1 - 30, yy + 530), "HOLD / DECLINE", font=font(30, "Bold"), fill=RED, anchor="rm")
reveal("Lock 3: the risk check (AI/ML)", [
    "!NPCI runs an AI/ML fraud-monitoring system that flags suspicious payments for banks",
    "It looks at the PATTERN: device, payee, amount, time, reports",
    "Each odd signal adds points. Above a limit: extra check, hold or decline",
    f"Your usual ₹60 chai at a known shop: score {RISK_NORMAL} → goes through",
    "Real models are learned from data and kept secret; this table only shows the idea"], 19, extra=risk_extra, size=31, maxw=940)

# 7 they make you open the locks
pic("So how do ~8,000 frauds a day get through?", f"{OUT}/trick_dark.png", [
    "!The locks are strong, so scammers trick YOU into opening them, on YOUR phone, with YOUR PIN"], w=1380, x=270, size=32)

# 8-10 tricks
def trick_extra(lines, col):
    def f(im, d, m, y):
        x0, x1 = 1220, 1850
        d.rounded_rectangle([x0, y + 10, x1, y + 420], 24, outline=col, width=4)
        yy = y + 70
        for t, c, sz in lines:
            d.text(((x0 + x1) / 2, yy), t, font=font(sz, "Bold"), fill=c, anchor="mm"); yy += sz + 34
    return f
reveal("Trick 1: \"Enter your PIN to receive\"", [
    "A \"buyer\" on a selling app sends you a collect request",
    "\"Just enter your PIN and the money will come to you\"",
    "But a PIN only ever SENDS money → it leaves YOUR account",
    "!Rule: to receive money, you NEVER type a PIN"], 18,
    extra=trick_extra([("Receive money?", FG, 44), ("PIN needed:", FG, 40), ("NEVER", GRN, 90), ("PIN = money OUT", RED, 44)], RED), size=34, maxw=1100)
reveal("Trick 2: the fake payment screen", [
    "Customer scans the shop's QR, then shows a lookalike \"Payment successful\" screen",
    "Right amount, right name, tick mark … but no money moved",
    "None of the 3 locks ran, because no payment was made",
    "!Rule: trust YOUR bank account, merchant app or soundbox, not the customer's screen"], 18,
    extra=trick_extra([("Customer's screen:", FG, 40), ("✓ ₹500 paid", GRN, 64), ("Your bank:", FG, 40), ("₹0 received", RED, 64)], RED), size=33, maxw=1100)
reveal("Trick 3: fake APK / screen sharing", [
    "An APK or a screen-sharing app arrives as a WhatsApp link (\"bank KYC\", \"delivery\", \"refund\")",
    "SMS or accessibility permission → it reads your OTPs and watches you type the PIN",
    "Now the scammer holds BOTH factors",
    "!Rule: install apps only from the Play Store / App Store, and never share your screen while paying"], 19,
    extra=trick_extra([("Unknown app asks for:", FG, 40), ("SMS", RED, 60), ("Accessibility", RED, 60), ("= DENY", GRN, 64)], RED), size=32, maxw=1100)

# 11 myths
reveal("Myths vs facts", [
    "Myth: \"UPI itself got hacked.\"  Fact: in these tricks the locks worked; a person was fooled",
    "Myth: \"A refund needs my PIN.\"  Fact: money comes IN without any PIN",
    "Myth: \"Reporting is useless.\"  Fact: report fast on 1930 or cybercrime.gov.in, and call your bank",
    "!Never share PIN or OTP with anyone: no bank, app or police officer asks for them"], 19, size=33)

# 12 students + quiz
reveal("For IT students + quick quiz", [
    "Real engineering: device binding, two-factor auth, fraud models scoring payments in milliseconds",
    "Q1. Need a PIN to receive money?  → No, never",
    "Q2. Who checks your UPI PIN?  → Only your own bank",
    "!Q3. Which lock do scammers attack?  → You (social engineering)"], 18, size=34)

# 13 outro
im, d, m, y = base(W, H, None)
d.text((m, 250), "Sources + theory PDF → description", font=font(62, "Bold"), fill=FG)
d.text((m, 370), "Next: IR Obstacle Detector", font=font(56, "Bold"), fill=ACC)
d.text((m, 450), "A mini project that senses things without touching", font=font(40, "Medium"), fill=FG)
d.text((m, 515), "Link on screen →", font=font(40, "Medium"), fill=BLUE)
d.rounded_rectangle([1220, 640, 1820, 1000], 28, outline=MUT, width=3)
d.text((1520, 820), "Subscribe", font=font(64, "Bold"), fill=(255, 80, 80), anchor="mm")
scenes.append([(im, 9)])


# ---------- SHORT (1080x1920): payoff first, one idea, loops
SW, SH = 1080, 1920
short = []
def sb(): return base(SW, SH, None, True)

st = []
for k in range(2):
    im, d, m, y = sb()
    d.text((SW // 2, 420), "19.45 lakh", font=font(150, "Bold"), fill=RED, anchor="mm")
    d.text((SW // 2, 570), "UPI frauds in 8 months", font=font(62, "Bold"), fill=FG, anchor="mm")
    if k:
        d.text((SW // 2, 760), "Yet UPI has 3 locks", font=font(80, "Bold"), fill=ACC, anchor="mm")
        paste(im, f"{OUT}/locks_short.png", 20, 900, 1040)
    st.append((im, 1))
short.append(st)

st = []
for k, (t, c) in enumerate([("SIM + phone", ACC), ("UPI PIN", BLUE), ("AI risk check", GRN)]):
    im, d, m, y = sb()
    d.text((SW // 2, 420), f"Lock {k + 1}", font=font(90, "Bold"), fill=FG, anchor="mm")
    d.text((SW // 2, 560), t, font=font(110, "Bold"), fill=c, anchor="mm")
    paste(im, f"{OUT}/locks_short.png", 20, 760, 1040)
    st.append((im, 1))
short.append(st)

st = []
for k in range(2):
    im, d, m, y = sb()
    d.text((SW // 2, 400), "\"Type your PIN", font=font(90, "Bold"), fill=RED, anchor="mm")
    d.text((SW // 2, 510), "to RECEIVE\"", font=font(90, "Bold"), fill=RED, anchor="mm")
    paste(im, f"{OUT}/trick_short.png", 20, 680, 1040)
    if k: d.text((SW // 2, 1400), "PIN = money OUT", font=font(96, "Bold"), fill=ACC, anchor="mm")
    st.append((im, 1))
short.append(st)

st = []
for k in range(2):
    im, d, m, y = sb()
    d.text((SW // 2, 420), "To receive money:", font=font(76, "Bold"), fill=FG, anchor="mm")
    d.text((SW // 2, 580), "NO PIN", font=font(170, "Bold"), fill=GRN, anchor="mm")
    if k: d.text((SW // 2, 760), "Not for a refund. Not for a prize.", font=font(54, "Medium"), fill=FG, anchor="mm")
    paste(im, f"{OUT}/lock2_short.png", 20, 880, 1040)
    st.append((im, 1))
short.append(st)

st = []
for k in range(2):
    im, d, m, y = sb()
    d.text((SW // 2, 520), "Free PDF", font=font(110, "Bold"), fill=ACC, anchor="mm")
    d.text((SW // 2, 650), "on the channel", font=font(60, "Medium"), fill=FG, anchor="mm")
    if k:
        paste(im, f"{OUT}/locks_short.png", 20, 820, 1040)
        d.text((SW // 2, 1460), "How many locks?", font=font(80, "Bold"), fill=GRN, anchor="mm")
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
