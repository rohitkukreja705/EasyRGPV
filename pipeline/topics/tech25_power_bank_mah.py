"""Trending Tech 25 [ECE] (evergreen backup): why a 10,000 mAh power bank charges a 5,000 mAh phone only ~1.5–2 times.
mAh × V = Wh (cells 3.7 V → 37 Wh vs phone 5,000 mAh × 3.87 V = 19.35 Wh), boost to 5 V (≈ 90 %), cable I²R, phone charger IC (≈ 92 %),
'rated capacity' at 5 V printed on the back, 20 → 100 % charges, cheap cable, 100 Wh airline limit."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Tech25_Power_Bank_mAh",
    tag="TRENDING TECH  •  ECE  •  WHY A POWER BANK CHARGES ONLY 2×",
    stag="TRENDING TECH • ECE",
    pdf_title="Trending Tech 25 [ECE]: Why Does a 10,000 mAh Power Bank Charge Your Phone Only About Twice? (mAh vs Wh, Boost Converter, Losses)",
    pdf_sub="EasyRGPV • Interesting Tech: Electronics, IT & CSE • Explainer notes",
)

# ---------- data (typical values; every number below is computed)
PB_MAH, V_CELL = 10_000, 3.7
PH_MAH, V_PH = 5_000, 3.87
E_PB = PB_MAH / 1000 * V_CELL                    # 37 Wh
E_PH = PH_MAH / 1000 * V_PH                      # 19.35 Wh
ETA_BOOST, ETA_IC = 0.90, 0.92
V_USB, I_OUT = 5.0, 2.0
def cable_eta(r): return 1 - I_OUT ** 2 * r / (V_USB * I_OUT)


R_GOOD, R_CHEAP = 0.10, 0.40                     # round-trip cable resistance (Ω)
ETA_CAB = cable_eta(R_GOOD)
STAGES = [("Cells (3.7 V)", 1.0), ("Boost to 5 V", ETA_BOOST), ("Cable 0.1 Ω", ETA_CAB), ("Phone charger IC", ETA_IC)]
LEFT = []
_e = E_PB
for n, eta in STAGES: _e *= eta; LEFT.append((n, _e))
E_DEL = LEFT[-1][1]
ETA_ALL = E_DEL / E_PB
FULL = E_DEL / E_PH
FROM20 = E_DEL / (0.8 * E_PH)
RATED_5V = E_PB * ETA_BOOST / V_USB * 1000       # mAh at 5 V as printed on the back
E_DEL_CHEAP = E_PB * ETA_BOOST * cable_eta(R_CHEAP) * ETA_IC
HEAT = E_PB - E_DEL
NAIVE = PB_MAH / PH_MAH
AIR_WH = 100
MAX_MAH_AIR = AIR_WH / V_CELL * 1000


def selfcheck():
    assert abs(E_PB - 37.0) < 1e-9 and abs(E_PH - 19.35) < 1e-9
    assert abs(ETA_CAB - 0.96) < 1e-9 and abs(cable_eta(R_CHEAP) - 0.84) < 1e-9
    assert abs(E_DEL - 29.41) < 0.01 and 0.79 < ETA_ALL < 0.80
    assert 1.5 < FULL < 1.55 and 1.88 < FROM20 < 1.92 and NAIVE == 2
    assert abs(RATED_5V - 6660) < 1 and 25 < E_DEL_CHEAP < 26 and 7 < HEAT < 8 and 27_000 < MAX_MAH_AIR < 27_100


# ---------- diagram
SPOTS = {"cell": (110, 230, 100), "boost": (330, 230, 100), "cable": (550, 230, 95), "ic": (770, 230, 100), "phone": (985, 230, 100),
         "wh_pb": (300, 400, 160), "wh_ph": (800, 400, 160)}


def draw(sc, stage="chain", label=True, cheap=False):
    eta_c = cable_eta(R_CHEAP if cheap else R_GOOD)
    e = [E_PB, E_PB * ETA_BOOST, E_PB * ETA_BOOST * eta_c, E_PB * ETA_BOOST * eta_c * ETA_IC]
    items = [("Li-ion cells", f"{PB_MAH:,} mAh • 3.7 V", "acc"), ("Boost", f"3.7 → 5 V • {ETA_BOOST:.0%}", "fg"),
             ("USB cable", f"{R_CHEAP if cheap else R_GOOD} Ω • {eta_c:.0%}", "red" if cheap else "fg"),
             ("Phone IC", f"5 → 4.2 V • {ETA_IC:.0%}", "fg"), ("Phone cell", f"{PH_MAH:,} mAh • {V_PH} V", "grn")]
    for k, (t, sub, c) in enumerate(items):
        x = 25 + k * 220; sc.box(x, 180, 175, 100, t, sub=sub, color=c)
        if k: sc.arrow((x - 45, 230), (x, 230), "acc")
        if k < 4: sc.text(x + 87, 310, f"{e[k]:.1f} Wh", 18, "acc" if k == 0 else "fg", "mm", "Bold")
    sc.text(550, 100, "Energy flows left → right; every box keeps a bit as heat", 22, "acc", "mm", "Bold")
    if stage == "wh":
        sc.box(80, 360, 440, 90, f"Power bank: {PB_MAH / 1000:.0f} Ah × 3.7 V = {E_PB:.0f} Wh", color="acc")
        sc.box(580, 360, 440, 90, f"Phone: {PH_MAH / 1000:.0f} Ah × {V_PH} V = {E_PH:.2f} Wh", color="grn")
    else:
        sc.text(550, 400, f"Delivered: {e[3]:.1f} Wh of {E_PB:.0f} Wh  →  {e[3] / E_PH:.2f} full charges", 22, "grn" if not cheap else "red", "mm", "Bold")
    if label:
        sc.text(30, 545, "mAh alone is not energy: multiply by the voltage → Wh" if stage == "wh" else
                ("Cheap thin cable: 0.4 Ω loses 16 % on its own" if cheap else f"{PB_MAH:,} ÷ {PH_MAH:,} = 2 is the wrong maths"), 17, "red" if cheap else "acc")


def cimg(out, hl=None, zoom=False, light=False, label=True, stage="chain", cheap=False):
    return schem.render(draw, f"{out}/d_{stage}_{hl}_{int(zoom)}_{int(light)}_{int(label)}_{int(cheap)}.png", SPOTS,
                        hl=hl, zoom=zoom, light=light, label=label, stage=stage, cheap=cheap)


def graph(out, light=False, size=(11, 5)):
    p = MPL_LIGHT if light else MPL_DARK
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    names = ["Printed\n(×3.7 V)"] + [n.replace(" ", "\n", 1) for n, _ in LEFT[1:]] + ["Phone\nbattery"]
    vals = [E_PB] + [e for _, e in LEFT[1:]] + [E_PH]
    cols = [p["acc"], p["line"], p["line"], p["line"], p["fg"]]
    ax.bar(names, vals, color=cols, width=0.6)
    prev = E_PB
    for i, v in enumerate(vals):
        ax.text(i, v + 0.6, f"{v:.1f} Wh", ha="center", color=p["fg"], fontsize=12)
        if 0 < i < 4: ax.text(i, v / 2, f"−{prev - v:.1f}", ha="center", color=p["red"], fontsize=12); prev = v
    ax.axhline(E_PH, color=p["fg"], lw=1, ls=":")
    ax.set_ylabel("Energy (Wh)"); ax.set_ylim(0, 42)
    ax.set_title(f"{E_DEL:.1f} ÷ {E_PH:.2f} = {FULL:.2f} full charges   •   20 → 100 %: {FROM20:.1f} times", color=p["fg"], fontsize=13)
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


ROWS = [[n, f"{3.7 if i == 0 else 5.0 if i < 3 else 4.2:.1f} V", f"{eta:.0%}", f"{e:.2f} Wh"] for i, ((n, eta), (_, e)) in enumerate(zip(STAGES, LEFT))]


# ---------- long video
def long(v, out):
    v.free("Ten thousand milliampere hours on the box, five thousand in your phone. So it should charge twice, from zero, right? "
           "In real life it's about one and a half. By the end you'll know exactly where the missing energy goes, and how to read the back of any power bank.", [
        Frame(texts=[T("10,000 ÷ 5,000 = 2?", 70, 210, 70, "fg")], image=(cimg(out), 840, 300, 1040)),
        Frame(texts=[T(f"Real: ≈ {FULL:.1f} full charges", 70, 210, 66, "red"), T(f"≈ {FROM20:.0f} times from 20 % → 100 %", 70, 310, 46, "acc")],
              image=(cimg(out), 840, 300, 1040), weight=1.3)])
    v.focus("First mistake: milliampere hours is charge, not energy. Energy is charge times voltage, in watt hours. The power bank's cells sit at three point seven volts, "
            "so ten amp hours is thirty seven watt hours. Your phone's battery is five amp hours at three point eight seven volts, about nineteen point four watt hours.",
            "mAh × Volts = Wh", [
        (cimg(out, "wh_pb", stage="wh"), f"!Power bank: 10 Ah × 3.7 V = {E_PB:.0f} Wh"),
        (cimg(out, "wh_ph", stage="wh"), f"Phone: 5 Ah × {V_PH} V = {E_PH:.2f} Wh"),
        (cimg(out, "wh_ph", stage="wh"), f"!Best case: {E_PB:.0f} ÷ {E_PH:.2f} = {E_PB / E_PH:.2f}, not 2.00")])
    v.focus("Now follow the energy. U S B needs five volts, so a boost converter steps three point seven up to five, keeping about ninety percent. "
            "The cable's resistance burns a little more. Then the phone's own charger chip steps five volts back down to about four point two, and keeps about ninety two percent.",
            "Where the Energy Goes", [
        (cimg(out, "cell"), "Cells: 3.7 V, the voltage printed with mAh"),
        (cimg(out, "boost"), f"!Boost converter 3.7 → 5 V: ≈ {ETA_BOOST:.0%} kept"),
        (cimg(out, "cable"), f"Cable: I²R = 2² × {R_GOOD} = {I_OUT ** 2 * R_GOOD:.1f} W of 10 W → {ETA_CAB:.0%}"),
        (cimg(out, "ic"), f"!Phone charger IC 5 → 4.2 V: ≈ {ETA_IC:.0%}"),
        (cimg(out, "phone"), f"Delivered ≈ {E_DEL:.1f} Wh")])
    v.table("Put the numbers in a table. Thirty seven watt hours in the cells, thirty three point three after the boost, about thirty two after the cable, and twenty nine point four into the phone. "
            "Overall, about eighty percent reaches the battery. The other seven point six watt hours become heat.",
            "Energy at Each Stage (typical)", ["Stage", "Voltage", "Kept", "Energy left"], ROWS,
            foot=f"Overall ≈ {ETA_ALL:.0%} • heat ≈ {HEAT:.1f} Wh • typical values, brands differ", size=31)
    v.image("Here it is as a chart. Twenty nine point four divided by nineteen point three five is one point five two full charges from zero. "
            "But most of us plug in at about twenty percent and stop at a hundred. That needs only eighty percent of the battery, so you get about one point nine, nearly two.",
            "From 37 Wh to 1.5 Charges", graph(out), box=(140, 200, 1640))
    v.reveal("Turn the power bank over. Good brands print a second number: rated capacity at five volts. For our ten thousand milliampere hour bank, "
             "thirty seven watt hours times ninety percent, divided by five volts, is about six thousand six hundred sixty milliampere hours. That's the honest number.",
             "Read the Back Label", [
        f"!'10,000 mAh 3.7 V' = cell capacity = {E_PB:.0f} Wh",
        f"'Rated capacity ≈ {RATED_5V:,.0f} mAh (5 V)' = what comes out of USB",
        f"{E_PB:.0f} Wh × {ETA_BOOST:.0%} ÷ 5 V = {RATED_5V:,.0f} mAh", "!Compare power banks by Wh or rated capacity, not the big number"], size=34)
    v.focus("The cable matters too. A cheap thin cable with zero point four ohms, at two amperes, wastes one point six watts out of ten, sixteen percent by itself. "
            "Then you get under one point four charges. A short, thick cable keeps more of the energy.",
            "Cheap Cable = Lost Charge", [
        (cimg(out, "cable", cheap=True), f"!0.4 Ω × 2² = {I_OUT ** 2 * R_CHEAP:.1f} W lost → {cable_eta(R_CHEAP):.0%} kept"),
        (cimg(out, "phone", cheap=True), f"Delivered {E_DEL_CHEAP:.1f} Wh → {E_DEL_CHEAP / E_PH:.2f} charges")])
    v.reveal("Myths. My power bank is fake because it gives only one and a half charges: usually not, it's physics. Bigger milliampere hours always means more charges: only if the voltage and losses match. "
             "Fast charging is free energy: no, higher power often means more heat. And any size can fly: airlines limit cabin power banks, usually to one hundred watt hours without approval.", "Myths vs Facts", [
        "✗ “1.5 charges = fake” → ✓ ≈ 20 % is lost as heat, normally",
        "✗ “More mAh = more charges, always” → ✓ compare Wh / rated capacity",
        "✗ “Fast charging is free” → ✓ more power, often more heat",
        f"!✗ “Any size can fly” → ✓ cabin bag only, usually ≤ {AIR_WH} Wh (≈ {MAX_MAH_AIR:,.0f} mAh at 3.7 V)"], size=31)
    v.reveal("Quick quiz. A twenty thousand milliampere hour bank, three point seven volts, how many watt hours? Seventy four. About how many full charges of our phone, at eighty percent overall? "
             "Seventy four times zero point eight is fifty nine, divided by nineteen point three five, about three.", "Quick Quiz", [
        "Q1. 20,000 mAh × 3.7 V = ? → 74 Wh", f"Q2. × {ETA_ALL:.2f} ÷ {E_PH:.2f} Wh = ? → ≈ {74 * ETA_ALL / E_PH:.1f} charges",
        "Q3. Which wastes more: 0.1 Ω or 0.4 Ω cable? → 0.4 Ω (4×)", "!Q4. Honest number on the back? → rated capacity at 5 V"], size=33)
    v.outro("If this saved you from buying the wrong power bank, subscribe, there's a new tech explainer every day. "
            "Next up: a major project, an I o T health monitoring wearable that reads heart rate and sends it to your phone. The link is on screen.",
            "IoT Health Monitoring Wearable", "Major project • heart rate → phone")


# ---------- Short
def short(v, out):
    v.free("Ten thousand milliampere hours, but your phone charges only one and a half times. Here's why.", [
        Frame(texts=[T("10,000 mAh", 540, 330, 130, "fg", "mm"), T(f"= {FULL:.1f} charges?", 540, 480, 100, "red", "mm")],
              image=(cimg(out, label=False), 20, 760, 1040))])
    v.focus("Those milliampere hours are at three point seven volts, thirty seven watt hours. Boosting to five volts, the cable and the phone's chip burn about twenty percent as heat.",
            None, [(cimg(out, "wh_pb", stage="wh", zoom=True, label=False), f"!10 Ah × 3.7 V = {E_PB:.0f} Wh"),
                   (cimg(out, "boost", zoom=True, label=False), "!Boost to 5 V: −10 %"),
                   (cimg(out, "cable", zoom=True, label=False), "!Cable: −4 %"),
                   (cimg(out, "ic", zoom=True, label=False), f"!Phone chip → {E_DEL:.1f} Wh")], size=52)
    v.free("Check the rated capacity on the back. Full video and free PDF on the channel, subscribe. Because ten thousand is never ten thousand…", [
        Frame(texts=[T("CHECK BACK", 540, 600, 110, "fg", "mm"), T(f"≈ {RATED_5V:,.0f} mAh", 540, 780, 110, "acc", "mm"), T("at 5 V", 540, 930, 76, "mut", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "The question"), ("p", f"A power bank labelled {PB_MAH:,} mAh and a phone with a {PH_MAH:,} mAh battery suggest {NAIVE:.0f} full charges, "
                                     f"but users typically see about {FULL:.1f} from empty. This note explains why, using energy (Wh) and converter efficiencies."),
        ("h", "1. mAh is charge, Wh is energy"), ("p", f"Energy E = Q × V. The power bank's label is at the Li-ion cell voltage of {V_CELL} V: "
            f"{PB_MAH / 1000:.0f} Ah × {V_CELL} V = {E_PB:.1f} Wh. The phone battery is {PH_MAH / 1000:.0f} Ah × {V_PH} V = {E_PH:.2f} Wh. "
            f"Even with zero losses the ratio is {E_PB / E_PH:.2f}, not 2."),
        ("image", cimg(out, light=True, stage="wh"), 160, None),
        ("h", "2. Conversion losses"), ("p", f"USB delivers 5 V, so a boost (step-up) converter raises the 3.7 V cell voltage, typically about {ETA_BOOST:.0%} efficient. "
            f"The cable has resistance; at {I_OUT:.0f} A a round-trip resistance of {R_GOOD} Ω dissipates I²R = {I_OUT ** 2 * R_GOOD:.1f} W of the 10 W ({1 - ETA_CAB:.0%}). "
            f"Inside the phone, a buck charger IC steps 5 V down to the battery's ~4.2 V charging voltage, typically about {ETA_IC:.0%} efficient."),
        ("table", "Energy at each stage (typical values)", ["Stage", "Voltage", "Kept", "Energy left"], ROWS, None,
         f"Overall efficiency ≈ {ETA_ALL:.1%}; about {HEAT:.1f} Wh becomes heat. Values vary by brand, temperature and charge rate."),
        ("image", graph(out, light=True), 165),
        ("h", "3. Calculations"), ("bullets", [f"Delivered energy = {E_PB:.0f} × {ETA_BOOST} × {ETA_CAB:.2f} × {ETA_IC} = {E_DEL:.2f} Wh",
                                              f"Full charges from 0 % = {E_DEL:.2f} ÷ {E_PH:.2f} = {FULL:.2f}",
                                              f"Charges from 20 % to 100 % = {E_DEL:.2f} ÷ (0.8 × {E_PH:.2f}) = {FROM20:.2f}",
                                              f"Rated capacity at 5 V = {E_PB:.0f} Wh × {ETA_BOOST} ÷ 5 V = {RATED_5V:,.0f} mAh",
                                              f"Cheap cable ({R_CHEAP} Ω): kept {cable_eta(R_CHEAP):.0%} → {E_DEL_CHEAP:.1f} Wh → {E_DEL_CHEAP / E_PH:.2f} charges",
                                              f"Airline cabin limit {AIR_WH} Wh ↔ {MAX_MAH_AIR:,.0f} mAh at 3.7 V"]),
        ("h", "4. Buying and using tips"), ("bullets", ["Compare power banks by Wh or 'rated capacity (5 V)', not only the big mAh number.",
                                                       "Use a short, thick, good-quality cable.", "Charge in a cool place; heat wastes energy and ages cells.",
                                                       "Keep power banks in cabin baggage when flying; check the airline's Wh rule.",
                                                       "Swollen, very hot or damaged power banks must not be used."]),
        ("h", "Quick quiz"), ("qa", [("Convert 10,000 mAh at 3.7 V to Wh.", f"{E_PB:.0f} Wh."),
                                    ("Why is a boost converter needed?", "USB needs 5 V but a Li-ion cell is about 3.7 V."),
                                    ("Power lost in a 0.4 Ω cable at 2 A?", f"I²R = {I_OUT ** 2 * R_CHEAP:.1f} W."),
                                    ("Why do 20 → 100 % charges number more than full charges?", "Each needs only 80 % of the battery's energy."),
                                    ("What does 'rated capacity' on the label mean?", "The mAh available at the 5 V USB output after conversion losses.")]),
        ("h", "Sources"), ("p", "Evergreen explainer (no ECE story in the last 14 days had enough independently verified detail). The physics is standard: E = Q × V, "
                                "P = I²R and converter efficiency; the efficiencies used are typical values and all results are computed in the video's code."),
    ]
