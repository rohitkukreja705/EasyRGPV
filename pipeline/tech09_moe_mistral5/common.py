from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import math

F = "/usr/share/fonts/opentype/inter/"
def font(size, w="SemiBold"):
    return ImageFont.truetype(F + f"Inter-{w}.otf", size)

# ---- Mistral 5 (17 Dec 2026): Mixture-of-Experts. Figures from Mistral docs release note + DataCamp / InfoWorld / AIM (see upload text).
FLASH_TOTAL, FLASH_ACTIVE = 422.1e9, 24.1e9
NANO_TOTAL, NANO_ACTIVE = 95e9, 6.7e9
CONTEXT = 1_000_000
PRICE_FLASH = dict(inp=0.21, cached=0.025, out=0.60)     # USD per million tokens
PRICE_NANO = dict(inp=0.105, cached=0.0125, out=0.30)
H100_GB, N_H100 = 80, 8                                  # Flash: 8 x H100 (or 4 x H200) per sources

FRAC_FLASH = FLASH_ACTIVE / FLASH_TOTAL                  # 5.7 %
FRAC_NANO = NANO_ACTIVE / NANO_TOTAL                     # 7.1 %
FLOP_DENSE = 2 * FLASH_TOTAL                             # ~2 FLOPs per used parameter per token (forward pass)
FLOP_FLASH = 2 * FLASH_ACTIVE
SPEEDUP = FLOP_DENSE / FLOP_FLASH
MEM = {bits: FLASH_TOTAL * bits / 8 / 1e9 for bits in (16, 8, 4)}   # GB of weights
GPU_MEM = H100_GB * N_H100                                         # 640 GB
CACHE_RATIO = PRICE_FLASH["inp"] / PRICE_FLASH["cached"]           # 8.4x

# worked router example: 8 experts, top-2 (Mixtral-style: softmax over the chosen k)
LOGITS = np.array([0.4, -1.1, 2.3, 0.2, -0.5, 1.6, -0.2, 0.9])
K = 2
P_ALL = np.exp(LOGITS) / np.exp(LOGITS).sum()
TOP = list(np.argsort(-LOGITS)[:K])                                # experts 3 and 6 (index 2, 5)
W_TOP = np.exp(LOGITS[TOP]) / np.exp(LOGITS[TOP]).sum()
# quiz: 64 experts, top-2
QUIZ = 2 / 64


def _selfcheck():
    assert abs(FRAC_FLASH - 0.0571) < 0.001 and abs(FRAC_NANO - 0.0705) < 0.001
    assert 17 < SPEEDUP < 18
    assert abs(MEM[16] - 844.2) < 0.1 and abs(MEM[8] - 422.1) < 0.1 and MEM[16] > GPU_MEM > MEM[8]
    assert TOP == [2, 5] and abs(W_TOP[0] - 0.668) < 0.001 and abs(W_TOP.sum() - 1) < 1e-9
    assert abs(PRICE_NANO["inp"] * 2 - PRICE_FLASH["inp"]) < 1e-12 and 8 < CACHE_RATIO < 9
_selfcheck()

SPOT = {"router": (330, 290, 85), "experts": (605, 290, 140), "top": (605, 202, 60), "sum": (900, 290, 65)}


def arrow(d, a, b, color, lw, s):
    d.line([a, b], fill=color, width=lw)
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); L = s(14)
    d.polygon([b, (b[0] - L * math.cos(ang - 0.45), b[1] - L * math.sin(ang - 0.45)),
               (b[0] - L * math.cos(ang + 0.45), b[1] - L * math.sin(ang + 0.45))], fill=color)


def circuit(path, fg=(230, 236, 245), accent=(255, 196, 61), bg=None, scale=1.0, meter=(88, 166, 255), label=True, mode="full", hl=None, hlc=(255, 80, 80)):
    """The MoE layer diagram (the 'circuit' of this topic). mode: 'dense' | 'router' | 'full'."""
    W, H = int(1100 * scale), int(560 * scale)
    img = Image.new("RGBA", (W, H), bg or (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    s = lambda v: v * scale; lw = max(2, int(s(4)))
    green, dim, red = (80, 220, 140), (70, 82, 104), (255, 90, 90)
    lf = font(int(s(20)), "Bold"); sf = font(int(s(16)), "Medium")
    # token in
    d.rounded_rectangle([s(30), s(255), s(190), s(325)], int(s(12)), outline=meter, width=lw)
    d.text((s(110), s(280)), "token", font=lf, fill=meter, anchor="mm"); d.text((s(110), s(305)), '"current"', font=sf, fill=fg, anchor="mm")
    if mode == "dense":
        d.rounded_rectangle([s(420), s(150), s(760), s(430)], int(s(16)), outline=accent, width=lw)
        d.text((s(590), s(270)), "ONE big FFN", font=font(int(s(30)), "Bold"), fill=accent, anchor="mm")
        d.text((s(590), s(315)), "all weights used for every token", font=sf, fill=fg, anchor="mm")
        arrow(d, (s(190), s(290)), (s(415), s(290)), fg, lw, s); arrow(d, (s(760), s(290)), (s(1000), s(290)), fg, lw, s)
        d.text((s(1010), s(290)), "out", font=lf, fill=green, anchor="lm")
    else:
        # router
        d.rounded_rectangle([s(260), s(240), s(400), s(340)], int(s(14)), outline=accent, width=lw)
        d.text((s(330), s(275)), "ROUTER", font=lf, fill=accent, anchor="mm"); d.text((s(330), s(305)), "scores 8", font=sf, fill=fg, anchor="mm")
        arrow(d, (s(190), s(290)), (s(255), s(290)), fg, lw, s)
        # 8 experts in two columns
        boxes = []
        for i in range(8):
            x0 = s(520); y0 = s(62 + i * 58)
            boxes.append((x0, y0, x0 + s(170), y0 + s(48)))
        for i, (x0, y0, x1, y1) in enumerate(boxes):
            on = mode == "full" and i in TOP
            c = green if on else (fg if mode == "router" else dim)
            d.rounded_rectangle([x0, y0, x1, y1], int(s(10)), outline=c, width=lw + (2 if on else 0))
            d.text((x0 + s(12), (y0 + y1) / 2), f"Expert {i + 1}", font=sf, fill=c, anchor="lm")
            d.text((x1 - s(10), (y0 + y1) / 2), f"p={P_ALL[i]:.2f}" if mode == "full" else "FFN", font=font(int(s(14)), "Medium"), fill=c, anchor="rm")
            ln = c if (on or mode == "router") else dim
            arrow(d, (s(400), s(290)), (x0 - s(4), (y0 + y1) / 2), ln, max(2, lw - (0 if on else 2)), s)
            if mode == "full":
                if on:
                    arrow(d, (x1 + s(4), (y0 + y1) / 2), (s(860), s(290)), green, lw, s)
                    k = TOP.index(i)
                    d.text((x1 + s(14), y0 + s(2)) if k == 0 else (x1 + s(14), y1 + s(4)), f"w={W_TOP[k]:.2f}", font=font(int(s(16)), "Bold"), fill=green, anchor="lb" if k == 0 else "lt")
        if mode == "full":
            d.ellipse([s(860), s(250), s(940), s(330)], outline=green, width=lw)
            d.text((s(900), s(290)), "Σ", font=font(int(s(34)), "Bold"), fill=green, anchor="mm")
            arrow(d, (s(940), s(290)), (s(1000), s(290)), green, lw, s)
            d.text((s(1008), s(290)), "out", font=lf, fill=green, anchor="lm")
            d.text((s(900), s(350)), f"{W_TOP[0]:.2f}·E3 + {W_TOP[1]:.2f}·E6", font=sf, fill=green, anchor="mt")
            d.text((s(900), s(420)), "6 of 8 experts\nstay idle for\nthis token", font=sf, fill=fg, anchor="mm", align="center")
    if label:
        t = {"dense": "DENSE layer: every weight works on every token",
             "router": "MoE layer: a router picks experts for each token",
             "full": "MoE layer: top-2 of 8 experts run, outputs mixed by weights"}[mode]
        d.text((s(20), s(20)), t, font=font(int(s(28)), "Bold"), fill=accent)
    if hl:
        x, y, r = SPOT[hl]
        for k_, c in ((max(6, lw + 3), (0, 0, 0)), (max(4, lw), hlc)):
            d.ellipse([s(x - r), s(y - r), s(x + r), s(y + r)], outline=c, width=k_)
    img.save(path)
    return img


def _style(ax, fg, bg):
    ax.set_facecolor(bg); ax.tick_params(colors=fg)
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
    for sp in ["left", "bottom"]: ax.spines[sp].set_color(fg)
    ax.grid(alpha=0.15, color=fg, axis="y")


def graph(path, dark=True, size=(12, 5.2)):
    fg, bg, c1, c2, c3, c4 = (("#E6ECF5", "#0F1724", "#FFC43D", "#58A6FF", "#FF6B6B", "#50DC8C") if dark
                              else ("#1A2233", "white", "#D9480F", "#1F6FD1", "#C92A2A", "#2B8A3E"))
    vert = size[1] > size[0]
    fig, (a1, a2) = plt.subplots(2 if vert else 1, 1 if vert else 2, figsize=size, dpi=150); fig.patch.set_facecolor(bg)
    fs = 9 if vert else 10.5
    names = ["Mistral 5 Flash", "Mistral 5 Nano"]; tot = [FLASH_TOTAL / 1e9, NANO_TOTAL / 1e9]; act = [FLASH_ACTIVE / 1e9, NANO_ACTIVE / 1e9]
    x = np.arange(2)
    a1.bar(x - 0.2, tot, 0.38, color=c2, label="total parameters (in memory)")
    a1.bar(x + 0.2, act, 0.38, color=c4, label="active per token (compute)")
    for i in range(2):
        a1.text(x[i] - 0.2, tot[i] + 8, f"{tot[i]:.0f}B", color=fg, ha="center", fontsize=fs)
        a1.text(x[i] + 0.2, act[i] + 8, f"{act[i]:.1f}B\n({act[i] / tot[i] * 100:.1f} %)", color=c4, ha="center", fontsize=fs)
    a1.set_xticks(x); a1.set_xticklabels(names, color=fg, fontsize=fs + 0.5); a1.set_ylim(0, 500)
    a1.set_ylabel("Parameters (billions)", color=fg, fontsize=fs + 1)
    a1.set_title("Total vs active parameters", color=fg, fontsize=fs + 1.5, pad=10); _style(a1, fg, bg)
    a1.legend(loc="upper right", frameon=False, fontsize=fs - 1, labelcolor=fg)
    cols = [c4 if i in TOP else c2 for i in range(8)]
    a2.bar(np.arange(1, 9), P_ALL, color=cols)
    for i in range(8): a2.text(i + 1, P_ALL[i] + 0.01, f"{P_ALL[i]:.2f}", color=fg, ha="center", fontsize=fs - 1)
    a2.set_xticks(range(1, 9)); a2.set_xlabel("Expert", color=fg, fontsize=fs + 1); a2.set_ylabel("Router softmax probability", color=fg, fontsize=fs + 1)
    a2.set_ylim(0, 0.6)
    a2.set_title(f"Router for one token: top-2 = E3 (w {W_TOP[0]:.2f}) + E6 (w {W_TOP[1]:.2f})", color=fg, fontsize=fs + 0.5, pad=10); _style(a2, fg, bg)
    fig.tight_layout(); fig.savefig(path, facecolor=bg); plt.close(fig)


if __name__ == "__main__":
    print(f"frac flash {FRAC_FLASH*100:.2f}% nano {FRAC_NANO*100:.2f}% speedup {SPEEDUP:.1f} mem {MEM} gpu {GPU_MEM} cache {CACHE_RATIO:.1f}")
    print("P", P_ALL.round(3), "top", TOP, "w", W_TOP.round(3), "quiz", QUIZ)
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else "."
    for md in ("dense", "router", "full"): circuit(f"{o}/c_{md}.png", bg=(15, 23, 36, 255), mode=md)
    graph(f"{o}/g.png"); graph(f"{o}/gv.png", size=(6.6, 8.4))
