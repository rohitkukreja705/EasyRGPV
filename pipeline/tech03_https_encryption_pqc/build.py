import os, subprocess, sys
from PIL import Image, ImageDraw
from common import (font, circuit, graph, NSA_DATE, CERTIN_DATE, CERTIN_ID, LABS_DATE, CHROME_DATE, LAB_MIGRATE, P, G, A_SEC, B_SEC, A_PUB, B_PUB, S_ALICE, S_BOB,
                    BF, BF56_HOURS, UNIVERSE_AGE, X25519_SHARE, MLKEM768_EK, MLKEM768_CT, HYB_CLIENT, HYB_SERVER, HYB_SECRET)

OUT = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(OUT, exist_ok=True)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180); BLUE = (88, 166, 255)
TAG = "INTERESTING TECH  •  03  •  HTTPS, AI & POST-QUANTUM CRYPTO"
STAG = "INTERESTING TECH • 03"
NAME = "Tech03_HTTPS_Encryption_PQC"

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
d.text((m, 210), "HTTPS ka lock", font=font(100, "Bold"), fill=FG)
d.text((m, 335), "ab khatre me?", font=font(86, "Bold"), fill=RED)
d.text((m, 470), "Interesting Tech  •  Part 03  •  CSE", font=font(46, "Medium"), fill=ACC)
d.text((m, 550), "Dec 2026: AI models ne internet ki cryptography me kamzori dhoondhi — asli matlab kya hai?", font=font(36, "Medium"), fill=MUT)
paste(im, f"{OUT}/circuit_short.png", 1000, 610, 860)
d.text((m, 960), "Theory PDF + sources description me", font=font(34, "Medium"), fill=BLUE)
scenes.append([(im, 6)])

reveal("Khabar: kya hua? (Dec 2026)", [
    f"{NSA_DATE}: US NSA ne national-security systems ko kaha — post-quantum cryptography pe 'turant' shift tez karo",
    f"!{CERTIN_DATE}: CERT-In ki Critical advisory {CERTIN_ID} — RSA, Diffie-Hellman, ECC wale systems dhoondho, time-bound PQC migration plan banao",
    f"{LABS_DATE}: OpenAI + Anthropic: unreleased AI models ki testing me kuch cryptography ke 'underlying mathematics' me kamzori mili",
    "Kaun se algorithm? Naam nahi bataya. Unke mutabik public ke liye turant khatra nahi, NIST ke post-quantum standards safe",
    f"!Google Chrome: {CHROME_DATE} se ECDSA P-256 wali CA keys pe trust band — aisi certificate chain pe full-page warning"], 40, size=33)

def sym_extra(im, d, m, y):
    d.rounded_rectangle([1180, y + 10, 1850, y + 470], 24, outline=ACC, width=3)
    d.text((1515, y + 60), "2 tarah ki cryptography", font=font(38, "Bold"), fill=ACC, anchor="mm")
    d.text((1515, y + 150), "Symmetric (AES-256)", font=font(34, "Bold"), fill=GRN, anchor="mm")
    d.text((1515, y + 195), "1 hi key, bahut fast", font=font(28, "Medium"), fill=FG, anchor="mm")
    d.text((1515, y + 290), "Public-key (RSA, ECC)", font=font(34, "Bold"), fill=RED, anchor="mm")
    d.text((1515, y + 335), "key exchange + signature", font=font(28, "Medium"), fill=FG, anchor="mm")
    d.text((1515, y + 420), "Khabar = public-key wala hissa", font=font(28, "Bold"), fill=ACC, anchor="mm")

reveal("Encryption: 2 hisse", [
    "!Data ko AES-256 jaisi symmetric cipher lock karti hai: dono taraf ek hi secret key",
    "Problem: anjaan server ke saath woh key internet pe kaise share karein, jahan sab sun sakte hain?",
    "Jawab: public-key cryptography — key exchange (Diffie-Hellman / ECC) se dono ek secret bana lete hain",
    "Aur signature (RSA / ECDSA) se pata chalta hai ki server asli bank.com hi hai, nakli nahi",
    "!Dono ki security ek 'one-way' math problem pe tiki hai: aage aasaan, ulta bahut mushkil"], 44, extra=sym_extra, size=31)

def dh_extra(im, d, m, y):
    d.rounded_rectangle([1180, y + 10, 1850, y + 480], 24, outline=ACC, width=3)
    d.text((1515, y + 55), f"Public: p = {P}, g = {G}", font=font(36, "Bold"), fill=ACC, anchor="mm")
    d.text((1515, y + 130), f"Browser secret a = {A_SEC}", font=font(32, "Bold"), fill=FG, anchor="mm")
    d.text((1515, y + 175), f"A = {G}^{A_SEC} mod {P} = {A_PUB}", font=font(32, "Bold"), fill=BLUE, anchor="mm")
    d.text((1515, y + 245), f"Server secret b = {B_SEC}", font=font(32, "Bold"), fill=FG, anchor="mm")
    d.text((1515, y + 290), f"B = {G}^{B_SEC} mod {P} = {B_PUB}", font=font(32, "Bold"), fill=BLUE, anchor="mm")
    d.text((1515, y + 370), f"{B_PUB}^{A_SEC} mod {P} = {S_ALICE}", font=font(32, "Bold"), fill=GRN, anchor="mm")
    d.text((1515, y + 415), f"{A_PUB}^{B_SEC} mod {P} = {S_BOB}  ✓ same", font=font(32, "Bold"), fill=GRN, anchor="mm")

reveal("Key exchange: chhote numbers se samjho", [
    f"Dono public number p = {P}, g = {G} pe agree karte hain (sab dekh sakte hain)",
    f"Browser secret {A_SEC} chunta hai, bhejta hai {A_PUB};  server secret {B_SEC} chunta hai, bhejta hai {B_PUB}",
    f"!Dono apne secret se same answer {S_ALICE} nikaalte hain — yahi session key ka beej",
    f"Chor ke paas sirf {P}, {G}, {A_PUB}, {B_PUB} hain; secret nikaalna = 'discrete log' problem",
    "Asli internet me 256-bit numbers (X25519 / P-256 curve) — itne bade ki ulta nikaalna practically namumkin… ab tak"], 46, extra=dh_extra, size=30)

def circ_steps():
    steps = []
    notes = ["1–2: key share ke saath hybrid: purana X25519 + naya post-quantum ML-KEM-768",
             "!3: certificate ka signature — Chrome P-256 wali CA keys ko yahin rokega",
             "4–5: dono secret mila ke session key, phir saara data AES-256-GCM se lock"]
    for k in range(len(notes) + 1):
        im, d, m, y = base(W, H, "HTTPS handshake (diagram)")
        yy = paste(im, f"{OUT}/circuit_dark.png", 380, 165, 1160)
        bullets(d, notes[:k], m, yy + 4, W - 2 * m, size=31, gap=4)
        steps.append((im, 0.6 if k == 0 else (1.6 if k == len(notes) else 1)))
    scenes.append(steps)
circ_steps()

reveal("Kamzori ka matlab kya hai?", [
    "Yeh software bug nahi: companies ke mutabik kamzori algorithm ke maths me hai, 'hamesha se thi'",
    "Matlab: ulta nikaalne ka koi shortcut — har key try karne ki zaroorat nahi",
    "!Methods, exact algorithm aur timeline public nahi kiye; US agencies (NSA, CISA, ONCD): 'immediate aur widespread threat nahi'",
    "Harvest now, decrypt later: koi aaj encrypted data record kare, kal tod sake — isliye abhi se migration",
    f"OpenAI aur Anthropic apna PQC migration '{LAB_MIGRATE}' tak le aaye"], 44, size=33)

reveal("Post-quantum crypto: naya taala", [
    "!ML-KEM (NIST standard FIPS 203): lattice maths — 'thoda noise mila ke likhe equations' solve karna",
    "Yeh problem quantum computer ke liye bhi mushkil maani jaati hai — isliye 'post-quantum'",
    "Hybrid X25519MLKEM768: purana + naya dono ek saath; chor ko DONO todne padenge",
    f"Size: X25519 share {X25519_SHARE} B, hybrid client share {HYB_CLIENT} B, server {HYB_SERVER} B",
    "CERT-In ki salah: TLS 1.3 + X25519MLKEM768 jahan support ho; P-256 CA chain hatao, P-384 interim"], 44, size=32)

im, d, m, y = base(W, H, "Graph: brute force vs key size")
paste(im, f"{OUT}/graph_dark.png", 120, 200, 1680)
scenes.append([(im, 18)])

reveal("Calculation: numbers ka matlab", [
    f"56-bit key: 2⁵⁶ ÷ 10¹² per sec = {BF56_HOURS:.0f} ghante — isliye purana DES kab ka retire",
    f"128-bit: 2¹²⁸ ÷ 10¹² = {BF[128] / 1e19:.1f} × 10¹⁹ saal — universe ki umar (1.4 × 10¹⁰ saal) se ~{BF[128] / UNIVERSE_AGE / 1e7:.0f} crore guna",
    "!Isliye attack brute force se nahi, maths shortcut se hota hai — wahi is khabar ka point",
    f"Toy DH check: {B_PUB}^{A_SEC} mod {P} = {S_ALICE} = {A_PUB}^{B_SEC} mod {P}",
    f"Hybrid client share = {MLKEM768_EK} + {X25519_SHARE} = {HYB_CLIENT} B (~{HYB_CLIENT // X25519_SHARE}× X25519) — ek photo ke saamne kuch nahi"], 44, size=32)

reveal("Myths vs Sach", [
    "!Myth: HTTPS toot gaya, ab online banking band karo.  Sach: labs + US agencies — public ke liye turant khatra nahi",
    "Myth: quantum computer ne tod diya.  Sach: companies ne nahi bataya ki quantum computer chahiye ya nahi",
    "!Myth: AES bhi gaya.  Sach: khabar public-key (key exchange / signature) ki hai; CERT-In bhi RSA, DH, ECC ko hi list karta hai",
    "Myth: hume kuch nahi karna.  Sach: browser / OS update rakho — naye taale updates se hi aate hain"], 42, size=33)

reveal("Aapke liye kya badla?", [
    "!User: Chrome, Android, Windows auto-update ON rakho; full-page certificate warning aaye to aage mat badho",
    "Web developer: TLS 1.3 + X25519MLKEM768 enable, certificate chain me P-256 CA check, ACME se auto-renew",
    "Student: RSA, Diffie-Hellman, ECC, lattice — syllabus ka 'network security' ab news me hai",
    "Career: 'crypto inventory' aur PQC migration — banks, telecom, govt me nayi skill ki demand"], 34, size=33)

reveal("Quick Quiz", [
    "Q1. HTTPS me data kaun lock karta hai?  → symmetric cipher (AES-GCM)",
    "Q2. Key exchange ka kaam?  → anjaan server ke saath secret key banana",
    f"Q3. p = {P}, g = {G}, a = {A_SEC}: A kya hoga?  → {G}^{A_SEC} mod {P} = {A_PUB}",
    "Q4. Hybrid key exchange kyun?  → naya PQC + purana ECC, dono todne padenge",
    f"Q5. Chrome kab se P-256 CA keys pe trust band karega?  → {CHROME_DATE}"], 30, size=34)

im, d, m, y = base(W, H, None)
d.text((m, 250), "Full theory PDF + sources → description", font=font(62, "Bold"), fill=FG)
d.text((m, 370), "Agla video: 555 Astable LED Blinker", font=font(56, "Bold"), fill=ACC)
d.text((m, 450), "Ek 555 IC se LED khud blink — frequency ka formula bhi", font=font(40, "Medium"), fill=FG)
d.text((m, 515), "Link screen pe hai →", font=font(40, "Medium"), fill=BLUE)
d.rounded_rectangle([1220, 640, 1820, 1000], 28, outline=MUT, width=3)
d.text((1520, 820), "Subscribe", font=font(64, "Bold"), fill=(255, 80, 80), anchor="mm")
scenes.append([(im, 9)])


# ---------- SHORT (1080x1920)
SW, SH = 1080, 1920
short = []
im, d, m, y = base(SW, SH, None, True)
d.text((m, 440), "HTTPS lock", font=font(120, "Bold"), fill=FG)
d.text((m, 580), "khatre me?", font=font(116, "Bold"), fill=RED)
d.text((m, 740), "AI ne crypto me kamzori dhoondhi", font=font(52, "Medium"), fill=FG)
paste(im, f"{OUT}/circuit_short.png", 30, 880, 1020)
d.text((m, 1560), "Asli matlab 50 sec me", font=font(60, "Bold"), fill=ACC)
short.append([(im, 4)])

im, d, m, y = base(SW, SH, "Khabar (Dec 2026)", True)
bullets(d, [f"!{LABS_DATE}: OpenAI + Anthropic — maths me kamzori", "Algorithm ka naam nahi; 'turant khatra nahi'",
            f"CERT-In Critical advisory ({CERTIN_DATE})", f"Chrome: P-256 CA keys band, {CHROME_DATE}"], m, 420, SW - 2 * m, size=54, gap=40)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Key exchange", True)
d.text((SW // 2, 470), f"p = {P},  g = {G}", font=font(80, "Bold"), fill=ACC, anchor="mm")
d.text((SW // 2, 610), f"{G}^{A_SEC} mod {P} = {A_PUB}", font=font(76, "Bold"), fill=BLUE, anchor="mm")
d.text((SW // 2, 730), f"{G}^{B_SEC} mod {P} = {B_PUB}", font=font(76, "Bold"), fill=BLUE, anchor="mm")
d.text((SW // 2, 880), f"{B_PUB}^{A_SEC} = {A_PUB}^{B_SEC} = {S_ALICE}", font=font(76, "Bold"), fill=GRN, anchor="mm")
d.text((SW // 2, 1000), f"(mod {P})", font=font(52, "Medium"), fill=MUT, anchor="mm")
bullets(d, ["Dono ke paas same secret, chor ke paas nahi"], m, 1120, SW - 2 * m, size=52)
short.append([(im, 9)])

im, d, m, y = base(SW, SH, "Handshake", True)
yy = paste(im, f"{OUT}/circuit_short.png", 30, 400, 1020)
bullets(d, ["!Hybrid: X25519 + ML-KEM — dono todne padenge"], m, yy + 40, SW - 2 * m, size=50)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Numbers", True)
paste(im, f"{OUT}/graph_dark_v.png", 20, 330, 1040)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Aap kya karo", True)
d.text((m, 520), "Browser update ON", font=font(84, "Bold"), fill=GRN)
d.text((m, 660), "Cert warning? Ruko", font=font(84, "Bold"), fill=ACC)
d.text((m, 800), "Panic? Zaroorat nahi", font=font(80, "Bold"), fill=FG)
d.text((m, 980), "Devs: TLS 1.3 + PQC", font=font(80, "Bold"), fill=BLUE)
short.append([(im, 8)])

im, d, m, y = base(SW, SH, "Quiz", True)
d.text((m, 600), "AES-256 bhi", font=font(84, "Bold"), fill=ACC)
d.text((m, 700), "toot gaya?", font=font(84, "Bold"), fill=ACC)
bullets(d, ["Nahi! Khabar public-key (key exchange, signature) ki hai. CERT-In ki list: RSA, DH, ECC."], m, 860, SW - 2 * m, size=50)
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
