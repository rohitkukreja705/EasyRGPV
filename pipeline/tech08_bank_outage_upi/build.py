import os, subprocess, sys
from PIL import Image, ImageDraw
from common import *

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
RED = (255, 107, 107); GRN = (80, 220, 140)
TAG = "INTERESTING TECH  •  08  •  BANK OUTAGE & HOW UPI WORKS"
STAG = "INTERESTING TECH • 08"
NAME = "Tech08_Bank_Outage_UPI"
VOICE, LANG = "hm_omega", "hi"      # Kokoro fallback only

circuit(f"{OUT}/flow_dark.png")
circuit(f"{OUT}/down_dark.png", mode="down")
circuit(f"{OUT}/flow_short.png", label=False)
circuit(f"{OUT}/down_short.png", label=False, mode="down")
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


def pic(title, img, notes, w=1500, x=210, size=30):
    steps = []
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, title)
        yy = paste(im, img, x, 150, w)
        bullets(d, notes[:k], m, yy - 10, W - 2 * m, size=size, gap=4)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)

# 0 title
im, d, m, y = base(W, H, None)
d.text((m, 210), "Bank Down for a Day:", font=font(92, "Bold"), fill=FG)
d.text((m, 325), "How Does UPI Really Work?", font=font(92, "Bold"), fill=ACC)
d.text((m, 455), "Interesting Tech  •  Part 08  •  IT", font=font(46, "Medium"), fill=BLUE)
d.text((m, 530), "Kotak Mahindra Bank outage, 14 Dec 2026", font=font(38, "Medium"), fill=MUT)
paste(im, f"{OUT}/down_short.png", 880, 520, 980)
d.text((m, 960), "Theory PDF + sources in the description", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

# 1 news
reveal("The news: what happened? (14 Dec 2026)", [
    "Late on Sunday night, 13 Dec, Kotak Mahindra Bank customers began reporting failed payments",
    "Hit: " + ", ".join(SERVICES) + f". Over {DD_MORNING} Downdetector reports by about 8:30 AM",
    f"About {DD_APP_PCT} % of complaints were about the app, {DD_TRANSFER_PCT} % about fund transfers",
    "!Cause (bank): its security monitoring found suspicious activity in parts of its cloud infrastructure; it paused services as a precaution",
    f"All services restored by {RESTORED} on Monday, 14 Dec",
    "Bank: no customer data compromise or financial loss identified so far"], 40, size=32)

# 2 players diagram
pic("The 5 players in every UPI payment", f"{OUT}/flow_dark.png", [
    f"!UPI in Nov 2026: {UPI_NOV_TXN_BN} billion payments worth ₹{UPI_NOV_LAKH_CR} lakh crore (NPCI data)",
    f"Record day: {UPI_PEAK_DAY_M} million payments → about {PER_SEC:,.0f} every second"], w=1380, x=270)

# 3 step by step
reveal("Step by step: you pay ₹500 at a shop", [
    "1. App reads the shop's QR → payee VPA (like shop@bank). Builds a request with a unique reference ID",
    "2. App → its PSP bank → NPCI. NPCI's mapper finds which bank and account the VPA belongs to",
    "3. You type your UPI PIN. It is encrypted on the phone; only YOUR bank can check it",
    "!4. Your bank's core banking system (CBS) checks the PIN and balance, then debits ₹500",
    "5. NPCI tells the shop's bank to credit ₹500. Both banks send an OK back",
    "6. With both OKs, NPCI marks it SUCCESS and both phones show it — usually within seconds"], 46, size=31)

# 4 why only one bank
pic("Why only one bank's customers were stuck", f"{OUT}/down_dark.png", [
    "!Arrow 3, the debit, needs your bank's own systems. If they are paused, NPCI gets no debit → payment fails",
    "Money coming INTO the paused bank also needs its systems (arrow 4, the credit)"], w=1380, x=270)

# 5 failed but debited
def comp_extra(im, d, m, y):
    x0, x1 = 1230, 1850
    d.rounded_rectangle([x0, y + 10, x1, y + 520], 24, outline=ACC, width=3)
    d.text(((x0 + x1) / 2, y + 55), "RBI rule (UPI transfer)", font=font(32, "Bold"), fill=BLUE, anchor="mm")
    for k, (a, b) in enumerate([("Back by", "T + 1 day"), ("Late?", "₹100 per day"), ("Paid 14 Dec,", "back 18 Dec"), ("You are owed", f"₹{EX_COMP}")]):
        yy = y + 130 + k * 95
        d.text((x0 + 30, yy), a, font=font(30, "Medium"), fill=FG, anchor="lm")
        d.text((x1 - 30, yy), b, font=font(32, "Bold"), fill=GRN if k == 3 else ACC, anchor="rm")
reveal("Money debited, payment failed?", [
    "If the credit OK never arrives in time, NPCI tells your bank to reverse the debit",
    "!RBI rule: the money must come back by T + 1 (T = day of payment)",
    "If it is late, the bank owes you ₹100 for every extra day",
    "Don't pay again in a panic. Check the transaction status first, then raise a complaint in the app"], 38, extra=comp_extra, size=31)

# 6 graph
im, d, m, y = base(W, H, "Graph: compensation  +  why a second bank helps")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

# 7 calculation
reveal("Calculation", [
    f"Load: {UPI_PEAK_DAY_M} million / 86,400 s = {PER_SEC:,.0f} payments every second, on average, on the record day",
    f"Average payment: ₹{UPI_NOV_LAKH_CR} lakh crore / {UPI_NOV_TXN_BN} billion ≈ ₹{AVG_TXN:,.0f}",
    f"Late refund: paid 14 Dec, back 18 Dec = T + 4 → 3 days late × ₹100 = ₹{EX_COMP}",
    f"Example: 1 bank down 24 h a year → up {AVAIL_1 * 100:.2f} % of the time",
    f"!Two banks linked, failing independently: both down ≈ {BOTH_DOWN_MIN:.0f} min a year → {AVAIL_2 * 100:.4f} %"], 46, size=31)

# 8 incident response
reveal("Why shut down on purpose?", [
    "!Security vs availability: a short stop is cheaper than letting an attacker move money or data",
    "1. Detect: monitoring flags unusual activity",
    "2. Contain: isolate the suspicious systems, pause the channels that touch money",
    "3. Investigate with the cloud provider, fix, add safeguards",
    "4. Restore step by step, and watch closely"], 34, size=32)

# 9 myths vs facts
reveal("Myths vs facts", [
    "Myth: \"Bank down = my money is gone.\"  Fact: your balance is a record in the bank's core system; failed debits are reversed",
    "Myth: \"UPI itself was down.\"  Fact: the issue was inside one bank's systems",
    "!Myth: \"Support will fix it if I share my PIN or OTP.\"  Fact: no bank or app ever asks for them. Outages bring fake helplines",
    "Tip: link a second bank account in your UPI app as a backup"], 38, size=31)

# 10 for students
reveal("For you (IT & CSE students)", [
    "Idempotency: the unique reference ID makes a retry safe — the same ID is never paid twice",
    "Timeouts + reversal: a payment is done only when BOTH debit and credit are confirmed",
    "Single point of failure: one bank's system sits in the path of its own customers",
    "!Jobs: payments backend, site reliability (SRE), security operations (SOC), cloud security"], 34, size=31)

# 11 quiz
reveal("Quick Quiz", [
    "Q1. Who checks your UPI PIN?  → only your own bank (remitter bank)",
    "Q2. What does NPCI's mapper do?  → turns a VPA into a bank and account",
    "Q3. Debited but failed — by when must it come back?  → T + 1 day, else ₹100 per day",
    "Q4. Why a unique reference ID?  → so a retry can never pay twice (idempotency)"], 30, size=31)

# 12 outro
im, d, m, y = base(W, H, None)
d.text((m, 250), "Theory PDF + sources → description", font=font(62, "Bold"), fill=FG)
d.text((m, 370), "Next: Automatic Street Light (LDR)", font=font(56, "Bold"), fill=ACC)
d.text((m, 450), "A lamp that turns on by itself when it gets dark", font=font(40, "Medium"), fill=FG)
d.text((m, 515), "Link on screen →", font=font(40, "Medium"), fill=BLUE)
d.rounded_rectangle([1220, 640, 1820, 1000], 28, outline=MUT, width=3)
d.text((1520, 820), "Subscribe", font=font(64, "Bold"), fill=(255, 80, 80), anchor="mm")
scenes.append([(im, 9)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 420), "Bank down", font=font(110, "Bold"), fill=RED)
d.text((m, 550), "for a day.", font=font(110, "Bold"), fill=RED)
d.text((m, 700), "Why did only its", font=font(64, "Medium"), fill=FG)
d.text((m, 780), "UPI stop?", font=font(64, "Medium"), fill=FG)
paste(im, f"{OUT}/down_short.png", 20, 900, 1040)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "14 Dec 2026", True)
bullets(d, ["Kotak Mahindra Bank paused UPI, net banking and its apps",
            "Reason: suspicious activity in parts of its cloud setup",
            f"Back by {RESTORED}. No data or money loss found so far"], m, 420, SW - 2 * m, size=52, gap=40)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "5 players", True)
paste(im, f"{OUT}/flow_short.png", 20, 380, 1040)
d.text((m, 1000), "App → PSP bank → NPCI", font=font(54, "Bold"), fill=ACC)
d.text((m, 1080), "→ your bank DEBITS", font=font(54, "Bold"), fill=GRN)
d.text((m, 1160), "→ shop's bank CREDITS", font=font(54, "Bold"), fill=GRN)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Bank offline?", True)
paste(im, f"{OUT}/down_short.png", 20, 380, 1040)
d.text((m, 1020), "No debit = no payment", font=font(64, "Bold"), fill=RED)
d.text((m, 1110), "Other banks: not needed", font=font(54, "Medium"), fill=FG)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Money debited?", True)
d.text((SW // 2, 560), "Back by T + 1", font=font(100, "Bold"), fill=GRN, anchor="mm")
d.text((SW // 2, 720), "else ₹100 per day", font=font(80, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 880), "(RBI rule)", font=font(54, "Medium"), fill=MUT, anchor="mm")
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Backup", True)
d.text((m, 520), "1 bank, 1 bad day:", font=font(62, "Medium"), fill=FG)
d.text((m, 610), "24 h stuck", font=font(110, "Bold"), fill=RED)
d.text((m, 820), "2 banks linked:", font=font(62, "Medium"), fill=FG)
d.text((m, 910), f"≈ {BOTH_DOWN_MIN:.0f} min", font=font(110, "Bold"), fill=GRN)
d.text((m, 1080), "(example, independent failures)", font=font(44, "Medium"), fill=MUT)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Quick quiz", True)
d.text((m, 600), "Who checks your", font=font(84, "Bold"), fill=ACC)
d.text((m, 700), "UPI PIN?", font=font(84, "Bold"), fill=ACC)
bullets(d, ["Only your own bank. Never share it with anyone, not even \"support\"."], m, 860, SW - 2 * m, size=50)
short.append([(im, 7)])

im, d, m, y = base(SW, SH, None, True)
d.text((m, 700), "Full video +", font=font(90, "Bold"), fill=FG)
d.text((m, 820), "free PDF", font=font(90, "Bold"), fill=ACC)
d.text((m, 980), "on the channel", font=font(60, "Medium"), fill=FG)
short.append([(im, 4)])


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
