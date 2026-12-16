from PIL import Image, ImageDraw, ImageFont
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- news facts (each in >= 2 sources; links in upload-text)
NSA_DATE = "2 Dec 2026"          # NSA: NSS owners "immediately accelerate the transition to post-quantum cryptography"
CERTIN_DATE, CERTIN_ID = "4 Dec 2026", "CIAD-2026-0063"   # CERT-In advisory, rated Critical
LABS_DATE = "5 Dec 2026"         # OpenAI + Anthropic joint statement
CHROME_DATE = "15 March 2027"    # Chrome stops trusting CA keys that use ECDSA P-256
LAB_MIGRATE = "first half of 2027"

# ---- toy Diffie-Hellman (small numbers so it fits on screen; real systems use ~256-bit numbers)
P, G = 23, 5
A_SEC, B_SEC = 6, 15
A_PUB = pow(G, A_SEC, P)
B_PUB = pow(G, B_SEC, P)
S_ALICE = pow(B_PUB, A_SEC, P)
S_BOB = pow(A_PUB, B_SEC, P)

# ---- brute force: how long to try every key at 1 lakh crore (10^12) guesses per second
RATE = 1e12
YEAR = 365.25 * 24 * 3600
def brute_years(bits): return 2 ** bits / RATE / YEAR
BITS = [56, 128, 256]
BF = {b: brute_years(b) for b in BITS}
BF56_HOURS = 2 ** 56 / RATE / 3600
UNIVERSE_AGE = 1.38e10           # years

# ---- TLS 1.3 key-share sizes (bytes), RFC 10024 / FIPS 203
X25519_SHARE = 32
MLKEM768_EK, MLKEM768_CT = 1184, 1088
HYB_CLIENT = MLKEM768_EK + X25519_SHARE
HYB_SERVER = MLKEM768_CT + X25519_SHARE
HYB_SECRET = 32 + 32


def _selfcheck():
    assert (A_PUB, B_PUB) == (8, 19) and S_ALICE == S_BOB == 2
    assert HYB_CLIENT == 1216 and HYB_SERVER == 1120 and HYB_SECRET == 64
    assert 18 < BF56_HOURS < 22
    assert 1.0e19 < BF[128] < 1.1e19 and BF[128] > 1e8 * UNIVERSE_AGE
    assert abs(HYB_CLIENT / X25519_SHARE - 38) < 1e-9
_selfcheck()


# ---------------- drawings
def arr(d, s, a, b, color, lw):
    d.line([a, b], fill=color, width=lw)
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); L = s(20)
    d.polygon([b, (b[0] - L * math.cos(ang - 0.45), b[1] - L * math.sin(ang - 0.45)),
               (b[0] - L * math.cos(ang + 0.45), b[1] - L * math.sin(ang + 0.45))], fill=color)


def lock(d, s, x, y, color):
    d.arc([x - s(14), y - s(30), x + s(14), y], 180, 360, fill=color, width=s(6))
    d.rounded_rectangle([x - s(22), y - s(12), x + s(22), y + s(22)], s(5), fill=color)


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter_c=(88, 166, 255), label=True,
            red=(255, 107, 107), green=(80, 220, 140), fill=(24, 34, 52, 255)):
    """TLS 1.3 handshake with hybrid post-quantum key exchange. Canvas 1100x600."""
    W = int(1100 * scale); H = int(600 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lambda v: int(v * scale)
    lw = max(3, s(4))
    LX, RX = s(30), s(880)
    for x, t, sub in [(LX, "Browser", "aapka phone / laptop"), (RX, "Server", "bank.com / google.com")]:
        d.rounded_rectangle([x, s(90), x + s(190), s(180)], s(16), outline=meter_c, width=lw, fill=fill)
        d.text((x + s(95), s(122)), t, font=font(s(28), "Bold"), fill=meter_c, anchor="mm")
        d.text((x + s(95), s(158)), sub, font=font(s(16), "Medium"), fill=fg, anchor="mm")
        d.line([(x + s(95), s(180)), (x + s(95), s(560))], fill=(90, 100, 120), width=max(2, s(3)))
    A, B = LX + s(95), RX + s(95)
    rows = [(s(225), 1, "1  ClientHello + key share", f"X25519 ({X25519_SHARE} B) + ML-KEM-768 ({MLKEM768_EK} B) = {HYB_CLIENT} B", accent),
            (s(300), -1, "2  ServerHello + key share", f"ML-KEM ciphertext ({MLKEM768_CT} B) + X25519 ({X25519_SHARE} B) = {HYB_SERVER} B", accent),
            (s(375), -1, "3  Certificate + signature", "CA ne sign kiya (RSA / ECDSA P-256 / P-384)", red)]
    for y, dr, t, sub, c in rows:
        a, b = ((A + s(10), y), (B - s(10), y)) if dr > 0 else ((B - s(10), y), (A + s(10), y))
        arr(d, s, a, b, c, lw)
        d.text(((A + B) // 2, y - s(12)), t, font=font(s(22), "Bold"), fill=c, anchor="mb")
        d.text(((A + B) // 2, y + s(10)), sub, font=font(s(17), "Medium"), fill=fg, anchor="mt")
    # both derive the session key
    d.rounded_rectangle([A + s(40), s(430), B - s(40), s(482)], s(12), outline=green, width=max(2, s(3)), fill=fill)
    d.text(((A + B) // 2, s(456)), "4  Dono taraf same session key = X25519 secret + ML-KEM secret (64 B)", font=font(s(19), "Bold"), fill=green, anchor="mm")
    # encrypted data both ways
    y = s(530)
    arr(d, s, (A + s(70), y), (B - s(10), y), green, lw); arr(d, s, (B - s(70), y), (A + s(10), y), green, lw)
    lock(d, s, (A + B) // 2, y - s(4), green)
    d.text(((A + B) // 2 - s(40), y + s(10)), "5  Data: AES-256-GCM", font=font(s(19), "Bold"), fill=green, anchor="rt")
    if label:
        d.text((s(20), s(20)), "HTTPS (TLS 1.3) handshake: hybrid post-quantum", font=font(s(32), "Bold"), fill=accent)
    img.save(path)
    return img


def _style(ax, fg, bg):
    ax.set_facecolor(bg); ax.tick_params(colors=fg, which="both")
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
    for sp in ["left", "bottom"]: ax.spines[sp].set_color(fg)
    ax.grid(alpha=0.15, color=fg, axis="x")


def graph(path, dark=True, size=(12, 5.2)):
    fg, bg, c1, c2, c3, sh = (("#E6ECF5", "#0F1724", "#FFC43D", "#58A6FF", "#50DC8C", "#FF6B6B") if dark
                              else ("#1A2233", "white", "#D9480F", "#1F6FD1", "#1E8E4E", "#C92A2A"))
    vert = size[1] > size[0]
    fig, (a1, a2) = plt.subplots(2 if vert else 1, 1 if vert else 2, figsize=size, dpi=150); fig.patch.set_facecolor(bg)
    fs = 9 if vert else 10.5
    names = ["56-bit\n(purana DES)", "128-bit", "256-bit"]
    vals = [BF[b] for b in BITS]
    a1.barh(names, np.log10(vals) + 4, left=-4, color=[sh, c1, c3])
    def sci(v):
        e = int(math.floor(math.log10(v))); sup = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")
        return f"{v / 10 ** e:.1f} × 10{str(e).translate(sup)} saal"
    labs = [f"{BF56_HOURS:.0f} ghante", sci(BF[128]), sci(BF[256])]
    for k, (v, t) in enumerate(zip(vals, labs)):
        a1.text(max(np.log10(v), -1) + 1.5, k, t, va="center", color=fg, fontsize=fs)
    a1.axvline(math.log10(UNIVERSE_AGE), color=c2, ls="--", lw=1.3)
    a1.text(math.log10(UNIVERSE_AGE) + 1, 0.5, "universe ki umar = 1.4 × 10¹⁰ saal", color=c2, fontsize=fs - 1, va="center")
    a1.set_xlim(-4, 92); a1.set_xlabel("log₁₀(saal)  — 10¹² guesses/second pe", color=fg, fontsize=fs + 1)
    a1.set_title("Har key try karna namumkin — khatra 'math shortcut' se", color=fg, fontsize=fs + 1.5, pad=12); _style(a1, fg, bg)
    n2 = ["X25519\n(aaj)", "ML-KEM-768\nclient key", "Hybrid\nclient", "Hybrid\nserver"]
    v2 = [X25519_SHARE, MLKEM768_EK, HYB_CLIENT, HYB_SERVER]
    b = a2.bar(n2, v2, color=[c2, c1, c3, c3], width=0.6)
    for r, v in zip(b, v2): a2.text(r.get_x() + r.get_width() / 2, v + 25, f"{v} B", ha="center", color=fg, fontsize=fs)
    a2.set_ylim(0, 1400); a2.set_ylabel("Key share size (bytes)", color=fg, fontsize=fs + 1)
    a2.tick_params(axis="x", labelsize=fs - 0.5)
    a2.set_title("Post-quantum key ~38× badi, par handshake me sirf ~1 KB", color=fg, fontsize=fs + 1.5, pad=12)
    _style(a2, fg, bg); a2.grid(alpha=0.15, color=fg, axis="y")
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print(A_PUB, B_PUB, S_ALICE, S_BOB, BF, BF56_HOURS, HYB_CLIENT, HYB_SERVER)
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    circuit(f"{o}/c.png", bg=(15, 23, 36, 255)); graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
