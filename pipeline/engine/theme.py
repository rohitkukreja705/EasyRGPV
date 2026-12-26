"""Shared look for every EasyRGPV video, thumbnail and PDF."""
from PIL import ImageFont

FONT_DIR = "/usr/share/fonts/opentype/inter/"


def font(size, weight="SemiBold"):
    return ImageFont.truetype(FONT_DIR + f"Inter-{weight}.otf", int(size))


# video palette (dark)
BG = (15, 23, 36); FG = (230, 236, 245); ACC = (255, 196, 61); MUT = (140, 155, 180)
BLUE = (88, 166, 255); RED = (255, 107, 107); GRN = (80, 220, 140); RING = (255, 80, 80)
ROW = (32, 44, 64); ROW2 = (22, 32, 48)

# schematic palettes
DARK = dict(bg=None, fg=FG, acc=ACC, meter=BLUE, red=(255, 90, 90), mut=MUT, ring=RING, grn=GRN)
LIGHT = dict(bg=(255, 255, 255, 255), fg=(20, 30, 50), acc=(200, 70, 10), meter=(31, 111, 209),
             red=(200, 40, 40), mut=(90, 100, 120), ring=(220, 30, 30), grn=(30, 140, 70))

# matplotlib
MPL_DARK = dict(fg="#E6ECF5", bg="#0F1724", acc="#FFC43D", line="#58A6FF", red="#FF6B6B", grn="#50DC8C")
MPL_LIGHT = dict(fg="#1A2233", bg="#FFFFFF", acc="#D9480F", line="#1F6FD1", red="#C92A2A", grn="#2B8A3E")


def mpl_style(ax, p):
    ax.set_facecolor(p["bg"]); ax.tick_params(colors=p["fg"])
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"): ax.spines[sp].set_color(p["fg"])
    ax.grid(alpha=0.15, color=p["fg"], which="both")
    ax.xaxis.label.set_color(p["fg"]); ax.yaxis.label.set_color(p["fg"]); ax.title.set_color(p["fg"])
