"""Mini Project 09: Mobile charger from a 9 V battery (7805 linear regulator) — with the honest heat, dropout and capacity limits."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Mini09_9V_Mobile_Charger",
    tag="MINI PROJECTS  •  09  •  9 V MOBILE CHARGER",
    stag="MINI PROJECT • 09",
    pdf_title="Mini Project 09: Mobile Charger from a 9 V Battery (7805) — Heat & Current Limits",
    pdf_sub="EasyRGPV • Mini Projects • Theory notes",
)

# ---------- data
VIN, VOUT, I_LOAD = 9.0, 5.0, 0.5         # phone takes ≈ 0.5 A (sample: data pins left open → slow charge)
P_REG = (VIN - VOUT) * I_LOAD             # 2 W of heat in the 7805
EFF = VOUT / VIN                          # 56 %: a linear regulator passes the same current, burns the volts
TH_JA, TH_HS, T_AMB, T_MAX = 65.0, 20.0, 30.0, 125.0   # TO-220 free air (KA7805 datasheet) vs junction-to-air with a small heatsink
TJ_BARE = T_AMB + P_REG * TH_JA           # 160 °C → thermal shutdown
TJ_HS = T_AMB + P_REG * TH_HS             # 70 °C
I_MAX_BARE = (T_MAX - T_AMB) / TH_JA / (VIN - VOUT)    # ≈ 0.37 A without heatsink
DROPOUT, IQ = 2.0, 5e-3                   # 7805 needs about 2 V headroom; draws ≈ 5 mA by itself
V_MIN = VOUT + DROPOUT                    # 7 V
BATT_MAH = 500                            # rated 9 V alkaline (less at 0.5 A)
WH_USB = VOUT * BATT_MAH / 1000           # 2.5 Wh at the USB port, best case
WH_PHONE = 5000 * 3.85 / 1000             # 5000 mAh, 3.85 V phone battery = 19.25 Wh
CHG_EFF = 0.85                            # assumed phone charging efficiency
PCT = WH_USB * CHG_EFF / WH_PHONE * 100   # ≈ 11 % at the very best
HOURS = BATT_MAH / (I_LOAD * 1000)        # ≤ 1 h
I_LED = (VOUT - 2.0) / 1e3                # 3 mA indicator
IQ_DAYS = BATT_MAH / (IQ * 1000) / 24     # battery flat in ≈ 4 days if left switched on


def vout(vb): return min(VOUT, vb - DROPOUT)


VB = [9.0, 8.0, 7.0, 6.5, 6.0]
ROWS = [[f"{vb:.1f}", f"{vout(vb):.1f}"] + ([f"{(vb - VOUT) * I_LOAD:.2f}", f"{VOUT / vb * 100:.0f} %", "charging"] if vout(vb) >= VOUT
         else ["–", "–", "too low – stops"]) for vb in VB]


def selfcheck():
    assert abs(P_REG - 2.0) < 1e-9 and abs(EFF - 0.5556) < 1e-3
    assert TJ_BARE > T_MAX and TJ_HS < 80
    assert 0.36 < I_MAX_BARE < 0.37
    assert V_MIN == 7.0 and [r[4] for r in ROWS] == ["charging"] * 3 + ["too low – stops"] * 2
    assert 10 < PCT < 12 and HOURS <= 1
    assert abs(I_LED - 0.003) < 1e-9 and 4 < IQ_DAYS < 4.3


# ---------- circuit
SPOTS = {"batt": (100, 310, 75), "sw": (100, 150, 50), "cin": (300, 285, 50), "reg": (530, 120, 110), "heat": (530, 45, 95),
         "gndpin": (530, 300, 45), "cout": (735, 285, 75), "led": (900, 300, 60), "usb": (1020, 300, 85)}


def draw(sc, hot=False, on=True, label=True):
    sc.wire((100, 100), (410, 100), color="red"); sc.text(150, 80, "9 V in", 14, "red")
    sc.switch_v(100, 100, 200, closed=on); sc.battery_v(100, 200, 420, "9 V")
    sc.wire((100, 420), (100, 470), (1000, 470)); sc.gnd(100, 470)
    sc.capacitor_v(300, 100, 470, "0.33 µF"); sc.dot(300, 100); sc.dot(300, 470)
    pins = sc.ic(440, 60, 180, 120, "7805", pins_l=[("IN", 40)], pins_r=[("OUT", 40)])
    for x in range(450, 625, 20): sc.wire((x, 22), (x, 52), color="red" if hot else "mut")
    sc.text(530, 12, "2 W of heat!" if hot else "heatsink", 13, "red" if hot else "mut", "mm", "Bold")
    sc.wire((530, 180), (530, 470)); sc.dot(530, 470); sc.text(542, 210, "GND", 12, "mut")
    ox, oy = pins["OUT"]; sc.wire((ox, oy), (1000, oy), (1000, 200), color="acc" if on else "fg"); sc.text(680, 80, "5 V out", 14, "acc")
    sc.capacitor_v(680, 100, 470, "0.1 µF"); sc.capacitor_v(790, 100, 470, "100 µF")
    for x in (680, 790, 900): sc.dot(x, 100); sc.dot(x, 470)
    sc.resistor_v(900, 100, 250, "1 kΩ", side="l"); sc.led((900, 250), (900, 360), "red", on=on); sc.wire((900, 360), (900, 470))
    sc.box(960, 200, 120, 200, "USB-A", "acc" if on else "fg", sub="D+ D− open"); sc.wire((1000, 400), (1000, 470))
    sc.text(1010, 215, "VBUS", 11, "mut"); sc.text(1010, 388, "GND", 11, "mut")
    if label:
        sc.text(30, 535, f"7805 burns (9 − 5) V × 0.5 A = {P_REG:.0f} W as heat → needs a heatsink" if hot
                else "9 V battery → 7805 → steady 5 V at the USB port", 17, "red" if hot else "acc")


def cimg(out, hl=None, zoom=False, light=False, label=True, hot=False, on=True):
    tag = f"{hl}_{int(zoom)}_{int(light)}_{int(label)}_{int(hot)}_{int(on)}"
    return schem.render(draw, f"{out}/circ_{tag}.png", SPOTS, hl=hl, zoom=zoom, light=light, label=label, hot=hot, on=on)


def graph(out, light=False, size=(11, 5)):
    p = MPL_LIGHT if light else MPL_DARK
    i = np.linspace(0, 1.0, 200); pw = (VIN - VOUT) * i
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    ax.plot(i, T_AMB + pw * TH_JA, color=p["red"], lw=3, label=f"No heatsink ({TH_JA:.0f} °C/W)")
    ax.plot(i, T_AMB + pw * TH_HS, color=p["line"], lw=3, label=f"Small heatsink (≈ {TH_HS:.0f} °C/W)")
    ax.axhline(T_MAX, color=p["acc"], lw=2, ls="--", label="125 °C limit → thermal shutdown")
    ax.axvline(I_LOAD, color=p["fg"], lw=1, ls=":"); ax.text(I_LOAD + 0.01, 40, "phone ≈ 0.5 A", color=p["fg"], fontsize=12)
    ax.set_xlabel("Phone current (A), with 9 V in"); ax.set_ylabel("7805 chip temperature (°C)"); ax.set_ylim(20, 300)
    ax.legend(facecolor=p["bg"], labelcolor=p["fg"], edgecolor=p["fg"], loc="upper left")
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


# ---------- long video
def long(v, out):
    v.free("This little charger really does charge a phone from a nine volt battery. But at the very best it adds about eleven percent, and without a heatsink it overheats in minutes. "
           "By the end you will know exactly why, with the circuit, the heat calculation and the viva questions.", [
        Frame(texts=[T("9 V battery → phone", 70, 200, 64, "acc")], image=(cimg(out), 820, 320, 1060)),
        Frame(texts=[T("best case ≈ 11 %", 70, 200, 72, "red"), T("and 2 W of heat", 70, 310, 52, "mut")],
              image=(cimg(out, hot=True), 820, 320, 1060), weight=1.3)])
    v.focus("The nine volt battery goes through a switch to the seven eight zero five regulator. The point three three microfarad capacitor at its input keeps it stable, "
            "and the switch matters, because the regulator alone draws about five milliamperes even with no phone.", "Battery → 7805", [
        (cimg(out, "batt"), "!9 V battery: + to the IN pin"), (cimg(out, "sw"), f"Switch: 7805 idles at ≈ 5 mA → flat in ≈ {IQ_DAYS:.0f} days if left on"),
        (cimg(out, "cin"), "!0.33 µF right at IN: stops oscillation")])
    v.focus("The seven eight zero five gives a steady five volts on its output, as long as its input stays at least two volts higher. "
            "The point one and hundred microfarad capacitors smooth the output, the red L E D shows power, and the U S B socket carries five volts and ground.",
            "5 V Out → USB", [
        (cimg(out, "reg"), "!7805: IN ≥ 7 V → OUT = 5.0 V"), (cimg(out, "gndpin"), "Middle pin = GND (common to both sides)"),
        (cimg(out, "cout"), "0.1 µF + 100 µF: steady 5 V for the phone"), (cimg(out, "led"), f"LED + 1 kΩ: (5 − 2) / 1 kΩ = {I_LED * 1e3:.0f} mA"),
        (cimg(out, "usb"), "!USB-A: VBUS = 5 V, GND; data pins left open")])
    v.focus("Here is the catch. A linear regulator passes the same current in and out, and burns the extra volts as heat. Four volts times half an ampere is two watts. "
            "That is why the seven eight zero five gets too hot to touch.", "Where the Energy Goes", [
        (cimg(out, "reg", hot=True), f"!Heat = (9 − 5) V × 0.5 A = {P_REG:.0f} W"),
        (cimg(out, "heat", hot=True), f"Efficiency = 5 / 9 = {EFF * 100:.0f} %  →  {100 - EFF * 100:.0f} % is heat")])
    v.reveal("Components. A nine volt battery with a snap and a switch, a seven eight zero five with a heatsink, point three three, point one and hundred microfarad capacitors, "
             "a red L E D with one kilo ohm, and a U S B A female socket.", "Components (≈ ₹100 + battery)", [
        "9 V battery + snap connector + ON/OFF switch", "!7805 regulator (TO-220) + small heatsink", "0.33 µF (input) • 0.1 µF + 100 µF (output)",
        "Red LED + 1 kΩ (power indicator)", "USB-A female socket + your phone cable"], size=34)
    v.table("Sample values at half an ampere. From nine down to seven volts the output stays at five, and the heat falls as the battery drops. "
            "Below seven volts the regulator runs out of headroom, the output sinks, and the phone stops charging.",
            "Battery Voltage vs Output (sample values, 0.5 A)", ["Battery (V)", "7805 out (V)", "Heat (W)", "Efficiency", "Phone"], ROWS,
            foot=f"7805 needs about {DROPOUT:.0f} V of headroom  →  usable only while the battery is above {V_MIN:.0f} V", size=31)
    v.image("This graph shows the chip temperature. The red line is without a heatsink: at half an ampere it would reach about one sixty degrees, "
            "far past the one twenty five degree limit, so the chip shuts itself down. The blue line, with a small heatsink, stays near seventy.",
            "Why it needs a heatsink", graph(out), box=(140, 210, 1640))
    v.reveal(f"The calculation. Heat is two watts. Without a heatsink, two watts times sixty five degrees per watt is a hundred and thirty degree rise. "
             f"With a small heatsink, about twenty degrees per watt, it is only forty. And the battery: five volts times half an ampere hour is two and a half watt hours, "
             f"against a phone battery of about nineteen. That is about eleven percent at the very best.", "Calculation", [
        f"P = (9 − 5) × 0.5 = {P_REG:.0f} W", f"!No heatsink: 30 + 2 × 65 = {TJ_BARE:.0f} °C  >  125 °C → shuts down",
        f"Small heatsink: 30 + 2 × 20 = {TJ_HS:.0f} °C ✓  •  bare limit ≈ {I_MAX_BARE:.2f} A",
        f"Battery: 5 V × 0.5 Ah = {WH_USB:.1f} Wh  vs  phone 5000 mAh × 3.85 V = {WH_PHONE:.2f} Wh",
        f"!At 85 % charging efficiency → ≈ {PCT:.0f} % added, in ≤ {HOURS:.0f} h"], size=31)
    v.reveal("Common mistakes. No heatsink, so it cuts out after a few minutes. Shorting the data pins can make the phone ask for more current than a nine volt battery can give. "
             "Forgetting the switch drains the battery in days. Expecting a full charge. And connecting the battery backwards can kill the regulator.", "Common Mistakes", [
        "!No heatsink → thermal shutdown, charging keeps stopping", "D+ D− shorted → phone may pull 1 A+ → battery voltage collapses",
        "No switch → 7805's own 5 mA flattens it in ≈ 4 days", "Expecting a full charge → a 9 V battery adds ≈ 11 % at best",
        "!Battery reversed → dead 7805 (add a series 1N4007 only if headroom allows)"], size=31)
    v.reveal("Viva questions. What does seven eight zero five mean? Seventy eight series, five volts positive. What is dropout voltage? The minimum extra input, about two volts here. "
             "Why does it heat up? It drops the extra voltage at full current. Why the capacitors? Stability and smoothing. Better option? A switching buck converter, around ninety percent.",
             "Viva Questions", [
        "Q1. 7805 meaning? → 78xx series, +5 V output", f"Q2. Dropout voltage? → ≈ {DROPOUT:.0f} V: needs IN ≥ {V_MIN:.0f} V",
        "Q3. Why so hot? → P = (Vin − Vout) × I", "Q4. Why 0.33 µF and 0.1 µF? → stability + noise",
        "!Q5. Better design? → switching buck converter (≈ 90 % efficient)"], size=33)
    v.outro("If honest numbers like these help in your practical file, subscribe, there's a new project every day. Next up: a burglar alarm that screams when a door opens, "
            "using a reed switch and a five five five. The link is on screen.", "Door-Open Burglar Alarm", "Reed switch + 555: door opens → alarm")


# ---------- Short
def short(v, out):
    v.free("A nine volt battery can charge your phone. By about eleven percent. Here's why.", [
        Frame(texts=[T("9 V battery → phone", 540, 330, 90, "fg", "mm"), T("≈ 11 %", 540, 500, 160, "red", "mm")],
              image=(cimg(out, label=False), 20, 760, 1040))])
    v.focus("The seven eight zero five gives five volts, but it burns the other four volts as heat. Two watts. And the whole battery holds only two and a half watt hours.",
            None, [(cimg(out, "reg", zoom=True, label=False), "!5 V out"), (cimg(out, "heat", zoom=True, label=False, hot=True), "!2 W of heat"),
                   (cimg(out, "batt", zoom=True, label=False), "!only 2.5 Wh")], size=52)
    v.free("Two and a half watt hours against a nineteen watt hour phone. Full video and free PDF on the channel. Still want to charge it with nine volts?", [
        Frame(texts=[T("2.5 Wh", 540, 560, 130, "acc", "mm"), T("vs 19.25 Wh phone", 540, 740, 80, "fg", "mm"),
                     T("≈ 11 % max", 540, 920, 110, "red", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "Aim"), ("p", "To build a USB mobile charger that runs from a 9 V battery using a 7805 linear regulator, and to calculate its heat, "
                            "efficiency, dropout limit and how much charge it can really give a phone."),
        ("h", "Components"), ("bullets", ["9 V battery, snap connector, ON/OFF switch", "7805 regulator (TO-220) with a small clip-on heatsink",
                                         "0.33 µF input capacitor; 0.1 µF and 100 µF output capacitors", "Red LED with 1 kΩ (power indicator)",
                                         "USB-A female socket (VBUS and GND used; D+ and D− left open)"]),
        ("h", "Working"), ("p", "The 7805 is a <b>linear</b> regulator: an internal transistor drops whatever voltage is above 5 V, so the output stays at 5.0 V "
                                "as long as the input is at least ≈ 2 V higher (the <b>dropout</b> voltage), i.e. above 7 V. The same current flows in and out, "
                                "so the dropped voltage becomes heat: P = (V<sub>in</sub> − V<sub>out</sub>) × I. At 9 V and 0.5 A that is 2 W, and the efficiency is only 5/9 ≈ 56 %. "
                                "The 0.33 µF and 0.1 µF capacitors, placed close to the pins, keep the regulator stable; 100 µF smooths load changes. "
                                "With the data pins left open, many phones charge slowly; the phone, not the charger, decides the current."),
        ("h", "Circuit Diagram"), ("image", cimg(out, light=True), 170, None),
        ("table", "Battery voltage vs output (sample values, 0.5 A load)", ["Battery (V)", "7805 out (V)", "Heat (W)", "Efficiency", "Phone"], ROWS, None,
         "Dropout taken as ≈ 2 V (it varies with current and temperature; see the datasheet). Below 7 V the output falls and charging stops."),
        ("h", "Graph"), ("image", graph(out, light=True), 165),
        ("h", "Calculations"), ("bullets", [f"Heat: (9 − 5) × 0.5 = {P_REG:.1f} W; efficiency = 5/9 = {EFF * 100:.1f} %",
                                           f"No heatsink (θ<sub>JA</sub> ≈ 65 °C/W, TO-220): T<sub>J</sub> = 30 + 2 × 65 = {TJ_BARE:.0f} °C > 125 °C → thermal shutdown",
                                           f"Small heatsink (≈ 20 °C/W total): T<sub>J</sub> = 30 + 2 × 20 = {TJ_HS:.0f} °C; bare-chip limit I = 95 / 65 / 4 = {I_MAX_BARE:.2f} A",
                                           f"Energy: 5 V × 0.5 Ah = {WH_USB:.1f} Wh at USB vs phone 5 Ah × 3.85 V = {WH_PHONE:.2f} Wh; × 85 % → ≈ {PCT:.0f} % added (best case)",
                                           f"Time: 500 mAh / 500 mA ≤ {HOURS:.0f} h; 7805 idle current 5 mA → a switched-on battery is flat in ≈ {IQ_DAYS:.1f} days",
                                           "500 mAh is the low-current rating of a 9 V alkaline; at 0.5 A and with the 7 V cut-off the usable charge is lower."]),
        ("h", "Precautions"), ("bullets", ["Always fit a heatsink; the tab is connected to GND on the 7805.",
                                          "Place the 0.33 µF and 0.1 µF capacitors close to the regulator pins.",
                                          "Do not short D+ and D− for a 9 V battery; the phone may then draw more current than the battery can supply.",
                                          "Switch off after use; check polarity before connecting the battery.",
                                          "For a practical charger use a 2-cell Li-ion pack with a switching buck/boost converter."]),
        ("h", "Viva Questions"), ("qa", [("What does 7805 stand for?", "78xx family of positive regulators; '05' means +5 V output."),
                                        ("What is dropout voltage?", "Minimum input-output difference for regulation, ≈ 2 V for the 7805, so V_in ≥ 7 V."),
                                        ("Why does the 7805 get hot?", "It dissipates P = (V_in − V_out) × I; here 2 W."),
                                        ("Why are the input/output capacitors needed?", "For stability (prevent oscillation) and to reduce noise/ripple."),
                                        ("What is a better alternative?", "A switching (buck) converter, ≈ 90 % efficient, which wastes far less energy as heat.")]),
    ]
