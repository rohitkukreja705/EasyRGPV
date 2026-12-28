"""Trending Tech 19 [ECE] (evergreen backup): why a 9 W LED gives the light of a 60 W bulb — lumens vs watts, blackbody filament at 2700 K
(visible fraction computed from Planck's law), LED band gap & photon energy, phosphor white, driver, heat, bill maths."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Tech19_LED_vs_Bulb",
    tag="TRENDING TECH  •  19  •  ECE  •  LED vs BULB",
    stag="TRENDING TECH • 19",
    pdf_title="Trending Tech 19: Why Does a 9 W LED Give as Much Light as a 60 W Bulb? (Lumens, Blackbody Radiation, Band Gap)",
    pdf_sub="EasyRGPV • Trending Tech (ECE) • Explainer notes",
)

# ---------- physics
H, C0, KB = 6.626e-34, 2.998e8, 1.381e-23
T_FIL = 2700.0                                       # typical incandescent filament temperature (K)
W_BULB, LM_BULB = 60, 800                            # common "60 W ≈ 800 lm" equivalence
W_LED, EFF_LED = 9, 90                               # typical LED bulb ≈ 90 lm/W
LM_LED = W_LED * EFF_LED
EFF_BULB = LM_BULB / W_BULB
LAM = np.linspace(100e-9, 40e-6, 400000)


def planck(lam, t=T_FIL): return 2 * H * C0 ** 2 / lam ** 5 / (np.exp(H * C0 / (lam * KB * t)) - 1)
def vlam(lam): return 1.019 * np.exp(-285.4 * (lam * 1e6 - 0.559) ** 2)                 # CIE photopic curve (Gaussian fit)


B = planck(LAM); TOTAL = np.trapezoid(B, LAM)
VIS = (LAM >= 380e-9) & (LAM <= 780e-9)
FRAC_VIS = np.trapezoid(B[VIS], LAM[VIS]) / TOTAL                                          # share of radiation that is visible
EFF_BB = 683 * np.trapezoid(B * vlam(LAM), LAM) / TOTAL                                    # lm per radiated watt
PEAK_NM = 2.898e-3 / T_FIL * 1e9                                                           # Wien's law


def ev(nm): return 1239.84 / nm                                                            # photon energy E = hc/λ in eV


E_BLUE, E_YELLOW = ev(450), ev(570)
STOKES = 450 / 570                                   # energy kept when phosphor turns a blue photon into a yellow one
HOURS = 5 * 365; TARIFF = 7.0                        # 5 h a day, sample ₹7 per unit
KWH_BULB, KWH_LED = W_BULB * HOURS / 1000, W_LED * HOURS / 1000
SAVE_RS = (KWH_BULB - KWH_LED) * TARIFF
LIFE_LED, LIFE_BULB = 15000, 1000                    # typical rated hours
POWER_CUT = 1 - W_LED / W_BULB
ROWS = [["Input power", f"{W_BULB} W", f"{W_LED} W"], ["Light output (typical)", f"≈ {LM_BULB} lm", f"≈ {LM_LED} lm"],
        ["Efficacy", f"≈ {EFF_BULB:.0f} lm/W", f"≈ {EFF_LED} lm/W"], ["How light is made", f"hot filament ≈ {T_FIL:.0f} K", "electrons cross a band gap"],
        ["Energy, 5 h/day × 1 year", f"{KWH_BULB:.1f} kWh", f"{KWH_LED:.1f} kWh"], ["Rated life (typical)", f"≈ {LIFE_BULB:,} h", f"≈ {LIFE_LED:,} h"]]


def selfcheck():
    assert abs(TOTAL - 5.670e-8 * T_FIL ** 4 / np.pi) / TOTAL < 0.01                      # matches Stefan–Boltzmann (per steradian)
    assert 0.08 < FRAC_VIS < 0.09 and 11 < EFF_BB < 14                                     # ≈ 10 % visible, ≈ 15 lm/W at best
    assert abs(PEAK_NM - 1073) < 2 and abs(EFF_BB - EFF_BULB) < 3                         # peak in infrared; same ballpark as a real bulb
    assert abs(E_BLUE - 2.755) < 0.01 and 0.78 < STOKES < 0.8
    assert LM_LED >= LM_BULB and abs(POWER_CUT - 0.85) < 1e-9
    assert abs(KWH_BULB - 109.5) < 1e-9 and abs(KWH_LED - 16.425) < 1e-9 and 640 < SAVE_RS < 660
    assert EFF_LED / EFF_BULB > 6


# ---------- block diagram
SPOTS = {"ac1": (110, 105, 90), "fil": (420, 105, 120), "ir": (730, 105, 110), "lt1": (960, 105, 90),
         "ac2": (110, 330, 90), "drv": (370, 330, 110), "chip": (620, 330, 110), "ph": (860, 330, 100), "lt2": (1000, 450, 80), "heat": (620, 470, 90)}


def draw(sc, view="both", label=True):
    top, bot = view in ("both", "bulb"), view in ("both", "led")
    if top:
        sc.text(20, 22, f"60 W bulb (incandescent)", 16, "mut")
        sc.box(20, 55, 180, 100, "230 V AC", sub="60 W in")
        sc.box(290, 55, 260, 100, "Tungsten filament", sub=f"glows at ≈ {T_FIL:.0f} K", color="red")
        sc.box(610, 55, 240, 100, "Infrared heat", sub=f"≈ {100 - FRAC_VIS * 100:.0f} % of the radiation", color="red")
        sc.box(890, 55, 150, 100, "Light", sub=f"≈ {LM_BULB} lm", color="acc")
        sc.arrow((200, 105), (290, 105)); sc.arrow((550, 95), (610, 95), "red"); sc.arrow((550, 140), (890, 140), "acc")
    if bot:
        sc.text(20, 248, "9 W LED bulb", 16, "mut")
        sc.box(20, 280, 180, 100, "230 V AC", sub="9 W in")
        sc.box(260, 280, 220, 100, "Driver", sub="AC → steady DC current")
        sc.box(520, 280, 200, 100, "LED chip", sub="InGaN → blue 450 nm", color="meter")
        sc.box(760, 280, 200, 100, "Phosphor", sub="blue + yellow = white", color="acc")
        sc.box(930, 410, 140, 80, "Light", sub=f"≈ {LM_LED} lm", color="acc")
        sc.box(520, 430, 200, 80, "Heat in the base", sub="aluminium heatsink", color="mut")
        sc.arrow((200, 330), (260, 330)); sc.arrow((480, 330), (520, 330)); sc.arrow((720, 330), (760, 330), "meter")
        sc.arrow((900, 380), (970, 410), "acc"); sc.arrow((620, 380), (620, 430), "mut")
    if label:
        msg = {"both": "Same light: the bulb heats a wire till it glows, the LED makes light directly",
               "bulb": f"Only ≈ {FRAC_VIS * 100:.0f} % of a 2700 K filament's radiation is visible", "led": "Each electron crossing the band gap gives one photon"}[view]
        sc.text(30, 540, msg, 17, "acc")


def cimg(out, hl=None, zoom=False, light=False, label=True, view="both"):
    tag = f"{hl}_{int(zoom)}_{int(light)}_{int(label)}_{view}"
    return schem.render(draw, f"{out}/circ_{tag}.png", SPOTS, hl=hl, zoom=zoom, light=light, label=label, view=view)


def graph(out, light=False, size=(11, 5)):
    p = MPL_LIGHT if light else MPL_DARK
    nm = np.linspace(250, 3000, 1200); lam = nm * 1e-9
    bb = planck(lam); bb /= bb.max()
    led = 1.0 * np.exp(-((nm - 450) / 11) ** 2) + 0.55 * np.exp(-((nm - 565) / 55) ** 2)
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    ax.axvspan(380, 780, color=p["acc"], alpha=0.15, label="visible light (380–780 nm)")
    ax.plot(nm, bb, color=p["red"], lw=3, label=f"filament at {T_FIL:.0f} K (Planck) — peak ≈ {PEAK_NM:.0f} nm")
    ax.plot(nm, led, color=p["line"], lw=2.5, label="white LED: blue chip + yellow phosphor (shape only)")
    ax.text(2000, 0.08, f"most of the bulb's energy\nis invisible infrared\n(≈ {100 - FRAC_VIS * 100:.0f} %)", color=p["red"], fontsize=13)
    ax.set_xlabel("Wavelength (nm)"); ax.set_ylabel("Relative power"); ax.set_ylim(0, 1.15); ax.set_xlim(250, 3000)
    ax.legend(facecolor=p["bg"], labelcolor=p["fg"], edgecolor=p["fg"], loc="upper right", fontsize=10)
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


# ---------- long video
def long(v, out):
    v.free("A nine watt L E D bulb gives about the same light as an old sixty watt bulb, with eighty five percent less power. "
           "By the end you will know why, using real physics: what lumens are, why a hot wire wastes most of its energy, and how an L E D makes light directly.", [
        Frame(texts=[T("9 W  =  60 W ?", 70, 200, 76, "acc")], image=(cimg(out), 820, 320, 1060)),
        Frame(texts=[T("85 % less power", 70, 200, 64, "fg"), T("same ≈ 800 lumens", 70, 310, 52, "mut")],
              image=(cimg(out), 820, 320, 1060), weight=1.3)])
    v.focus("First, watts are not brightness. Watts are the power a bulb takes from the wall. Brightness is measured in lumens. "
            "A sixty watt bulb gives about eight hundred lumens, and a typical nine watt L E D gives about eight hundred ten. So what matters is lumens per watt.",
            "Watts ≠ Brightness", [
        (cimg(out, "ac1"), "!Watts = power taken from the wall"),
        (cimg(out, "lt1"), f"Lumens = visible light out: 60 W bulb ≈ {LM_BULB} lm"),
        (cimg(out, "lt2"), f"9 W LED × ≈ 90 lm/W ≈ {LM_LED} lm"),
        (cimg(out, "lt1"), f"!Efficacy: bulb ≈ {EFF_BULB:.0f} lm/W vs LED ≈ {EFF_LED} lm/W → ≈ {EFF_LED / EFF_BULB:.1f}×")])
    v.focus("An old bulb makes light by heating a tungsten wire to about two thousand seven hundred kelvin. Any hot object glows, but at that temperature "
            "the glow peaks at about one thousand seventy nanometres, which is infrared. Planck's law says only about eight percent of the radiation is visible light. The rest is heat.",
            "The Hot Wire", [
        (cimg(out, "fil", view="bulb"), f"!Filament ≈ {T_FIL:.0f} K: light by heat (incandescence)"),
        (cimg(out, "ir", view="bulb"), f"Wien's law: peak = 2.898 mm·K / 2700 K = {PEAK_NM:.0f} nm → infrared"),
        (cimg(out, "ir", view="bulb"), f"!Planck's law: only ≈ {FRAC_VIS * 100:.1f} % of the radiation is visible")])
    v.focus("An L E D works differently. It is a P N junction made of indium gallium nitride. When an electron crosses the junction, it drops across the band gap "
            "and gives out one photon. For blue light at four hundred fifty nanometres, that photon carries about two point seven six electron volts, "
            "which is why a blue L E D needs about three volts.", "Light Without Heat", [
        (cimg(out, "chip", view="led"), "!InGaN PN junction: electron falls across the band gap → photon"),
        (cimg(out, "chip", view="led"), f"E = hc / λ = 1240 / 450 nm = {E_BLUE:.2f} eV → forward voltage ≈ 3 V"),
        (cimg(out, "ph", view="led"), "Yellow phosphor converts part of the blue → blue + yellow looks white")])
    v.focus("Inside the bulb, a small driver circuit rectifies two hundred thirty volts A C and keeps a constant current through a string of L E D chips. "
            "The L E D still makes some heat, but at the chip, not as infrared light, so an aluminium base carries it away.", "Inside the LED Bulb", [
        (cimg(out, "ac2", view="led"), "230 V AC in"),
        (cimg(out, "drv", view="led"), "!Driver: bridge rectifier + constant-current control"),
        (cimg(out, "heat", view="led"), "Heat stays in the chip → aluminium heatsink base"),
        (cimg(out, "lt2", view="led"), f"!≈ {LM_LED} lm from 9 W")])
    v.image("Here is the proof in one graph. The red curve is the glow of a two thousand seven hundred kelvin filament. Almost all of it is to the right of the visible band, "
            "in the infrared, which you feel as heat. The blue curve is a white L E D: a sharp blue peak plus the yellow phosphor, almost entirely inside the visible band.",
            "Where the Energy Goes", graph(out), box=(140, 210, 1640))
    v.table("Side by side, with typical values. Same light, one sixth of the power, about seven times the lumens per watt, and around fifteen times the rated life.",
            "60 W Bulb vs 9 W LED", ["", "60 W bulb", "9 W LED"], ROWS, foot="Typical values; check the lumens and BEE star label on the box", size=30)
    v.reveal("The bill maths. At five hours a day for a year, the sixty watt bulb uses one hundred nine point five units, and the L E D about sixteen point four. "
             "That saves about ninety three units. At a sample tariff of seven rupees a unit, that is about six hundred fifty rupees a year, from one bulb.", "Bill Calculation", [
        f"!60 W × 5 h × 365 = {KWH_BULB:.1f} kWh (units)", f"9 W × 5 h × 365 = {KWH_LED:.1f} kWh",
        f"Saved = {KWH_BULB - KWH_LED:.1f} units × ₹{TARIFF:.0f} = ₹{SAVE_RS:.0f} per bulb per year",
        f"Power cut = 1 − 9/60 = {POWER_CUT * 100:.0f} %", f"!Rated life: ≈ {LIFE_LED:,} h vs ≈ {LIFE_BULB:,} h → {LIFE_LED // LIFE_BULB} old bulbs per LED"], size=32)
    v.reveal("Myths versus facts. Myth: more watts means brighter. Fact: compare lumens. Myth: L E Ds make no heat. Fact: they do, in the base, which is why they fail in closed fittings. "
             "Myth: cool white is brighter. Fact: colour temperature in kelvin is the tint, not the brightness. And not every L E D can be dimmed.", "Myths vs Facts", [
        "!Myth: more watts = brighter → Fact: compare lumens (lm)", "Myth: LEDs make no heat → Fact: heat in the base; closed fittings shorten life",
        "Myth: 6500 K cool white is brighter → Fact: K = tint, lm = brightness", "!Myth: any LED works on a dimmer → Fact: only 'dimmable' drivers"], size=32)
    v.reveal("Quick quiz. What unit measures brightness? Lumens. Why is an incandescent bulb so wasteful? Over ninety percent of its radiation is infrared. "
             "What sets an L E D's colour? The band gap. And why does a white L E D need phosphor? The chip only makes blue.", "Quick Quiz", [
        "Q1. Unit of brightness? → lumen (lm); efficacy = lm/W", f"Q2. Why is a bulb wasteful? → ≈ {100 - FRAC_VIS * 100:.0f} % of its radiation is infrared",
        "Q3. What sets an LED's colour? → band gap: E = hc/λ", "Q4. Why phosphor? → chip is blue; phosphor adds yellow → white",
        "!Q5. Why a driver? → LEDs need a steady DC current, not 230 V AC"], size=32)
    v.outro("If physics like this makes your E C E basics click, subscribe, a new explainer comes every day. "
            "Next up: a gas leak alarm with an M Q two sensor, a comparator and a buzzer. The link is on screen.", "Gas Leak Alarm", "MQ-2 sensor + comparator + buzzer")


# ---------- Short
def short(v, out):
    v.free("Nine watts. Sixty watts. Same light. Here is why.", [
        Frame(texts=[T("9 W  =  60 W", 540, 330, 120, "acc", "mm"), T("same ≈ 800 lumens", 540, 480, 80, "fg", "mm")],
              image=(cimg(out, label=False), 20, 760, 1040))])
    v.focus("The old bulb heats a wire to two thousand seven hundred kelvin, and over ninety percent of that glow is invisible infrared. "
            "The L E D makes light directly: each electron crossing the band gap gives one photon.",
            None, [(cimg(out, "fil", zoom=True, label=False, view="bulb"), "!2700 K wire"), (cimg(out, "ir", zoom=True, label=False, view="bulb"), "!> 90 % infrared"),
                   (cimg(out, "chip", zoom=True, label=False, view="led"), "!LED: 1 electron → 1 photon")], size=52)
    v.free("That is about six hundred fifty rupees a year per bulb. Full video and free PDF on the channel. Nine watts, sixty watts…", [
        Frame(texts=[T("≈ ₹650 / year", 540, 620, 120, "acc", "mm"), T("saved per bulb", 540, 790, 84, "fg", "mm"),
                     T("5 h/day • ₹7/unit", 540, 940, 64, "mut", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "The question"), ("p", f"Why does a 9 W LED bulb give about the same light (≈ {LM_LED} lm) as a 60 W incandescent bulb (≈ {LM_BULB} lm)? "
                                     "Because brightness is measured in lumens, not watts, and the two lamps turn electrical power into visible light in completely different ways."),
        ("h", "Watts, lumens and efficacy"), ("bullets", ["Watt (W): electrical power taken from the supply.", "Lumen (lm): visible light output, weighted by the eye's sensitivity (peak at 555 nm, 683 lm/W).",
                                                         f"Efficacy = lm/W: 60 W bulb ≈ {EFF_BULB:.1f} lm/W; typical LED bulb ≈ {EFF_LED} lm/W (≈ {EFF_LED / EFF_BULB:.1f}× better)."]),
        ("h", "Incandescent bulb: light from heat"), ("p", f"The tungsten filament is heated to about {T_FIL:.0f} K and radiates like a blackbody. Wien's law puts the peak at "
                                     f"2.898 mm·K / {T_FIL:.0f} K = {PEAK_NM:.0f} nm, in the infrared. Integrating Planck's law numerically, only <b>{FRAC_VIS * 100:.1f} %</b> of the radiated power "
                                     f"falls between 380 and 780 nm, which works out to ≈ {EFF_BB:.0f} lm per radiated watt, the same ballpark as the ≈ {EFF_BULB:.0f} lm/W of a real 60 W bulb "
                                     "(real tungsten emits slightly less infrared than an ideal blackbody, but also loses some heat to the gas and leads)."),
        ("h", "LED bulb: light from a band gap"), ("p", f"An LED is a PN junction (InGaN for blue). An electron recombining with a hole falls across the band gap and emits one photon with "
                                     f"E = hc/λ; at 450 nm that is 1240/450 = {E_BLUE:.2f} eV, so a blue LED needs a forward voltage of about 3 V. A yellow phosphor (e.g. YAG:Ce) absorbs part of "
                                     f"the blue and re-emits around 570 nm ({E_YELLOW:.2f} eV); blue + yellow looks white. That conversion keeps {STOKES * 100:.0f} % of each photon's energy (Stokes loss). "
                                     "A driver rectifies 230 V AC and regulates a constant current through a string of LED chips; the remaining heat is produced at the chip and conducted away by the aluminium base."),
        ("h", "Block diagram"), ("image", cimg(out, light=True), 170, None),
        ("h", "Spectrum graph"), ("image", graph(out, light=True), 165),
        ("table", "60 W bulb vs 9 W LED (typical values)", ["", "60 W bulb", "9 W LED"], ROWS, None, "Lamp data vary by brand; read the lumen rating and BEE star label on the pack."),
        ("h", "Calculations"), ("bullets", [f"Power saving: 1 − 9/60 = {POWER_CUT * 100:.0f} %",
                                           f"Energy at 5 h/day for 365 days: 60 W → {KWH_BULB:.1f} kWh; 9 W → {KWH_LED:.2f} kWh; saved {KWH_BULB - KWH_LED:.2f} kWh",
                                           f"Money at a sample ₹{TARIFF:.0f}/unit: ≈ ₹{SAVE_RS:.0f} per bulb per year",
                                           f"Photon energy: E(450 nm) = {E_BLUE:.3f} eV, E(570 nm) = {E_YELLOW:.3f} eV",
                                           f"Blackbody at {T_FIL:.0f} K: visible fraction {FRAC_VIS * 100:.1f} %, efficacy {EFF_BB:.1f} lm per radiated W (CIE V(λ) Gaussian fit)"]),
        ("h", "Myths vs facts"), ("bullets", ["More watts = brighter → compare lumens.", "LEDs produce no heat → they do, at the chip; closed fittings shorten their life.",
                                             "6500 K is brighter than 2700 K → colour temperature is the tint, not the light output.", "Any LED works on a dimmer → only bulbs with a dimmable driver."]),
        ("h", "Viva / quiz"), ("qa", [("What is luminous efficacy?", "Visible light output per watt of input, in lm/W."),
                                     ("Why is an incandescent bulb inefficient?", f"At {T_FIL:.0f} K about {100 - FRAC_VIS * 100:.0f} % of its radiation is infrared, not visible."),
                                     ("What decides the colour of an LED?", "The band gap of the semiconductor, through E = hc/λ."),
                                     ("How does a white LED make white light?", "A blue InGaN chip plus a yellow phosphor; together they look white."),
                                     ("Why does an LED bulb need a driver?", "LEDs need a regulated DC current; the driver rectifies the AC mains and limits the current.")]),
        ("h", "Sources"), ("bullets", ["Evergreen explainer (no ECE story in the last 14 days had enough verified detail). Physics: Planck's law, Wien's law, CIE photopic curve, E = hc/λ.",
                                      "Lamp figures (60 W ≈ 800 lm, LED ≈ 90 lm/W, rated lives) are typical values; actual products vary."]),
    ]
