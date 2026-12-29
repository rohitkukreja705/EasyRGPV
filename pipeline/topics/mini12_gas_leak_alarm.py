"""Mini Project 12: LPG gas leak alarm (MQ-2 sensor + LM358 comparator + BC547 + buzzer/LED)."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Mini12_Gas_Leak_Alarm",
    tag="MINI PROJECTS  •  12  •  GAS LEAK ALARM",
    stag="MINI PROJECT • 12",
    pdf_title="Mini Project 12: LPG Gas Leak Alarm (MQ-2 Sensor + LM358 Comparator + Buzzer)",
    pdf_sub="EasyRGPV • Mini Projects • Theory notes",
)

# ---------- data (MQ-2 LPG curve: typical datasheet line Rs/R0 = 1.62 at 200 ppm, log-log slope −0.47; clean air Rs/R0 ≈ 9.83)
VCC, VBE, VCE_SAT = 5.0, 0.7, 0.2
R0, RL = 10e3, 10e3                      # sample sensor R0 and load resistor
CLEAN = 9.83
R_HEAT = 33.0; I_HEAT = VCC / R_HEAT; P_HEAT = VCC * I_HEAT
R1 = R2 = 10e3; VREF = VCC * R2 / (R1 + R2)
VOH = 3.5                                # LM358 output high on 5 V (≈ Vcc − 1.5 V)
R_B, R_LED, VF_LED, I_BUZ, BETA_MIN = 1e3, 330, 2.0, 0.030, 110


def ratio(ppm): return 1.62 * (ppm / 200) ** -0.47
def ppm_of(rt): return 200 * (rt / 1.62) ** (1 / -0.47)
def vout(rt): return VCC * RL / (RL + rt * R0)


RS_TH = RL * (VCC / VREF - 1)            # sensor resistance at the switch point
PPM_TH = ppm_of(RS_TH / R0)
V_CLEAN = vout(CLEAN)
I_LED = (VCC - VF_LED - VCE_SAT) / R_LED
IC = I_BUZ + I_LED; IB = (VOH - VBE) / R_B; IB_NEED = IC / BETA_MIN
I_TOTAL = I_HEAT + IC + VCC / (R1 + R2) + VCC / (RL + R0) + 0.0007
CASES = [("Clean air", None), ("200 ppm LPG", 200), ("500 ppm", 500), ("1,000 ppm", 1000), ("5,000 ppm", 5000)]
ROWS = []
for n, p in CASES:
    rt = CLEAN if p is None else ratio(p); v = vout(rt); on = v > VREF
    ROWS.append([n, f"{rt * R0 / 1e3:.1f} kΩ", f"{v:.2f} V", "HIGH" if on else "LOW", "BEEP + LED" if on else "silent"])


def selfcheck():
    assert abs(VREF - 2.5) < 1e-9 and abs(RS_TH - 10e3) < 1e-6
    assert 540 < PPM_TH < 580, PPM_TH                   # ≈ 558 ppm ≈ 3 % of LPG's lower explosive limit (~1.8–2 %)
    assert 0.4 < V_CLEAN < 0.5
    assert [r[3] for r in ROWS] == ["LOW", "LOW", "LOW", "HIGH", "HIGH"]
    assert abs(ratio(10000) - 0.258) < 0.005 and abs(vout(ratio(1000)) - 2.84) < 0.02
    assert 0.15 < I_HEAT < 0.155 and 0.75 < P_HEAT < 0.8   # datasheet heater ≤ 800 mW
    assert IB > 5 * IB_NEED                              # BC547 saturates
    assert IC < 0.1                                      # within BC547's 100 mA
    assert I_TOTAL < 0.25


# ---------- circuit
SPOTS = {"heater": (90, 155, 60), "sensor": (290, 145, 70), "rl": (290, 390, 60), "ref": (420, 240, 55), "r2": (420, 420, 50),
         "opamp": (545, 280, 95), "rb": (700, 280, 50), "q": (790, 285, 75), "buzzer": (805, 135, 60), "led": (940, 168, 50)}


def draw(sc, gas=False, label=True):
    on = gas
    sc.wire((60, 60), (1010, 60), color="red"); sc.text(60, 40, "+5 V (USB adapter, ≥ 500 mA)", 15, "red")
    # MQ-2: heater + sensing element
    sc.resistor_v(90, 60, 250, "Heater"); sc.text(108, 185, "33 Ω", 12, "mut"); sc.gnd(90, 250)
    sc.gas_v(290, 60, 230, gas=gas, label="MQ-2")
    sc.wire((290, 230), (290, 320)); sc.dot(290, 320)
    sc.resistor_v(290, 320, 450, "RL 10 kΩ", side="l"); sc.gnd(290, 450)
    # reference divider 2.5 V into the − input
    sc.resistor_v(420, 60, 200, "R1 10 kΩ"); sc.wire((420, 200), (420, 240)); sc.dot(420, 240)
    sc.wire((420, 240), (420, 370)); sc.resistor_v(420, 370, 470, "R2 10 kΩ"); sc.gnd(420, 470); sc.text(432, 225, "2.5 V", 12, "meter", "lb")
    yt, yb, (xo, yc) = sc.opamp(480, 200, 360, "LM358", plus_top=False)
    sc.wire((420, 240), (480, yt)); sc.hop(290, 480, yb, 420, color="acc" if gas else "fg")
    sc.text(300, 342, f"{vout(ratio(1000)) if gas else V_CLEAN:.2f} V", 13, "acc" if gas else "meter")
    sc.text(555, 375, "pin 8 → +5 V, pin 4 → GND", 11, "mut", "mt")
    # driver: BC547 switches buzzer + LED
    sc.wire((xo, yc), (650, yc)); sc.resistor_h(650, 750, yc, "1 kΩ"); sc.wire((750, yc), (770, yc))
    c, e = sc.npn(770, yc, "BC547"); sc.wire(e, (805, 420)); sc.gnd(805, 420)
    sc.buzzer(805, 60, c[1], on=on); sc.dot(805, c[1])
    sc.resistor_v(940, 60, 135, None); sc.text(958, 98, "330 Ω", 13, "fg")
    sc.led((940, 135), (940, 198), on=on); sc.wire((940, 198), (940, c[1]), (805, c[1]))
    if label:
        msg = (f"LPG 1,000 ppm → Rs ≈ {ratio(1000) * R0 / 1e3:.1f} kΩ → + input {vout(ratio(1000)):.2f} V > 2.5 V → output HIGH → BEEP" if gas else
               f"Clean air → Rs ≈ {CLEAN * R0 / 1e3:.0f} kΩ → + input {V_CLEAN:.2f} V < 2.5 V → output LOW → silent")
        sc.text(30, 535, msg, 17, "acc" if gas else "meter")


def cimg(out, hl=None, zoom=False, light=False, label=True, gas=False):
    tag = f"{hl}_{int(zoom)}_{int(light)}_{int(label)}_{int(gas)}"
    return schem.render(draw, f"{out}/circ_{tag}.png", SPOTS, hl=hl, zoom=zoom, light=light, label=label, gas=gas)


def graph(out, light=False, size=(11, 5)):
    p = MPL_LIGHT if light else MPL_DARK
    ppm = np.geomspace(100, 10000, 300)
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    ax.plot(ppm, vout(ratio(ppm)), color=p["acc"], lw=3, label="Sensor node voltage (+ input), RL = 10 kΩ")
    ax.axhline(VREF, color=p["red"], lw=2, ls="--", label="2.5 V reference (− input)")
    ax.axhline(V_CLEAN, color=p["fg"], lw=1.5, ls=":", label=f"clean air ≈ {V_CLEAN:.2f} V")
    ax.axvspan(PPM_TH, 10000, color=p["red"], alpha=0.10)
    ax.text(1500, 1.3, f"ALARM above ≈ {PPM_TH:.0f} ppm", color=p["red"], fontsize=13)
    ax.set_xscale("log"); ax.set_ylim(0, 5)
    ax.set_xlabel("LPG concentration (ppm, log scale)"); ax.set_ylabel("Voltage (V)")
    ax.legend(facecolor=p["bg"], labelcolor=p["fg"], edgecolor=p["fg"], loc="upper left", fontsize=10)
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


# ---------- long video
def long(v, out):
    v.free("In clean air this sensor gives under half a volt. Let a little cooking gas reach it and the voltage jumps to almost three volts, and the buzzer goes off. "
           "By the end you will know the circuit, the exact alarm point in p p m, sample readings, and the viva answers.", [
        Frame(texts=[T("Clean air: 0.46 V", 70, 200, 64, "fg"), T("silent", 70, 300, 52, "mut")], image=(cimg(out), 820, 320, 1060)),
        Frame(texts=[T("LPG: 2.84 V", 70, 200, 64, "acc"), T("BEEP!", 70, 300, 60, "red")], image=(cimg(out, gas=True), 820, 320, 1060), weight=1.3)])
    v.focus("The M Q two has two parts. A small heater, about thirty three ohms, keeps a tin oxide layer hot. "
            "That hot layer is the sensor. In clean air oxygen grabs its electrons, so its resistance is high. Gas burns off that oxygen, electrons return, and the resistance falls.",
            "Inside the MQ-2", [
        (cimg(out, "heater"), f"!Heater 33 Ω on 5 V → {I_HEAT * 1e3:.0f} mA, {P_HEAT:.2f} W: the sensor runs HOT"),
        (cimg(out, "sensor"), "Hot tin oxide (SnO₂): oxygen traps electrons → HIGH resistance in clean air"),
        (cimg(out, "sensor", gas=True), "!LPG reacts with that oxygen → electrons freed → resistance DROPS")])
    v.focus("The sensor and a ten kilo ohm load resistor form a voltage divider. In clean air the sensor is about ninety eight kilo ohms, so the middle point sits at zero point four six volts. "
            "At a thousand p p m of L P G the sensor drops to seven point six kilo ohms, and the node rises to two point eight four volts.", "Sensor + RL = Divider", [
        (cimg(out, "rl"), f"!V = 5 × 10k / (10k + Rs)"),
        (cimg(out, "rl"), f"Clean air: Rs ≈ 98 kΩ → {V_CLEAN:.2f} V"),
        (cimg(out, "rl", gas=True), f"!1,000 ppm LPG: Rs ≈ {ratio(1000) * 10:.1f} kΩ → {vout(ratio(1000)):.2f} V")])
    v.focus("The L M three five eight is used as a comparator. Two equal ten kilo ohm resistors put exactly two point five volts on the minus input. "
            "When the sensor voltage on the plus input crosses two point five volts, the output snaps high, the B C five four seven turns on and drives the buzzer and the red L E D.",
            "Comparator → Alarm", [
        (cimg(out, "ref", gas=True), "!R1 = R2 = 10 kΩ → reference 2.5 V on the − input"),
        (cimg(out, "opamp", gas=True), "+ input > − input → output HIGH (≈ 3.5 V)"),
        (cimg(out, "q", gas=True), f"1 kΩ → {IB * 1e3:.1f} mA base → BC547 saturates"),
        (cimg(out, "buzzer", gas=True), f"!Buzzer ≈ 30 mA + LED {I_LED * 1e3:.1f} mA → BEEP + light")])
    v.reveal("You need an M Q two sensor or module, an L M three five eight, three ten kilo ohm resistors, a B C five four seven with a one kilo ohm base resistor, "
             "a five volt buzzer, a red L E D with three hundred and thirty ohms, and a five volt adapter of at least five hundred milliamperes, because the heater alone takes a hundred and fifty.",
             "Components (≈ ₹200)", [
        "!MQ-2 gas sensor (bare or module)", "LM358 dual op-amp (used as comparator)", "3 × 10 kΩ (RL, R1, R2) • 1 kΩ • 330 Ω",
        "BC547 • 5 V active buzzer • red LED", f"!5 V adapter ≥ 500 mA (heater alone {I_HEAT * 1e3:.0f} mA)", "Optional: 10 kΩ preset in place of R2 to tune"], size=34)
    v.table("Sample readings. Clean air, two hundred and even five hundred p p m stay under two point five volts, so the alarm is silent. "
            "At one thousand p p m the node is two point eight four volts and it beeps. The switching point works out to about five hundred and sixty p p m.",
            "Observation Table (sample readings)", ["Air", "Sensor Rs", "+ input", "LM358 out", "Alarm"], ROWS,
            foot=f"Alarm above ≈ {PPM_TH:.0f} ppm LPG  •  typical datasheet curve, R0 = 10 kΩ: every sensor differs, calibrate yours", size=30)
    v.image("On this log scale graph the yellow curve is the sensor voltage as gas increases. It crosses the red two point five volt line near five hundred and sixty p p m. "
            "That is only about three percent of the level where L P G can explode, so the alarm warns you early.", "Voltage vs Gas", graph(out), box=(140, 210, 1640))
    v.reveal("The calculation. At the switch point, the sensor voltage equals two point five volts, so R s equals R L, ten kilo ohms. "
             "That is one times R zero. On the datasheet line, R s over R zero equals one point six two at two hundred p p m with slope minus zero point four seven, which gives about five hundred and fifty eight p p m.",
             "Calculation", [
        "!Switch: 5 × RL / (RL + Rs) = 2.5 V → Rs = RL = 10 kΩ",
        "Rs / R0 = 10k / 10k = 1.0",
        "Datasheet line: Rs/R0 = 1.62 × (ppm / 200)^−0.47",
        f"!ppm = 200 × (1.0 / 1.62)^(−1/0.47) = {PPM_TH:.0f} ppm",
        f"LPG explodes from ≈ 18,000 ppm (1.8 %) → alarm at ≈ {PPM_TH / 18000 * 100:.0f} % of that"], size=31)
    v.reveal("Common mistakes. L P G is heavier than air, so mount the sensor low, about thirty centimetres above the floor. "
             "The sensor needs a couple of minutes to warm up and can beep at switch on, so ignore that. A nine volt battery dies in hours with this heater. "
             "Alcohol and smoke also trigger it. And this is a learning project, not a certified safety device.",
             "Common Mistakes", [
        "!Sensor near the ceiling → LPG sinks: mount ≈ 30 cm above floor", "Reading at switch-on → warm-up false alarm: wait 2–3 min",
        "9 V battery → heater drains it in hours: use a 5 V adapter", "Sanitiser / deo / smoke near it → false alarm",
        "!Not a certified detector: at home use a BIS-certified one"], size=31)
    v.reveal("If you ever smell gas: do not touch any electrical switch, close the regulator, open doors and windows, and call the L P G emergency number, one nine zero six.",
             "Smell Gas? Do This", [
        "!No switches ON or OFF, no flame, no phone inside", "Close the cylinder regulator", "Open all doors and windows",
        "!Call LPG emergency helpline 1906 from outside"], size=36)
    v.reveal("Viva questions. Why does the sensor need a heater? The tin oxide reacts with gas only when it is hot. "
             "Why a comparator and not just a transistor? It switches at an exact voltage. What sets the alarm point? R L and the reference divider. "
             "Why mount it low? L P G is heavier than air.", "Viva Questions", [
        "Q1. Why a heater? → SnO₂ reacts only when hot (≈ 0.76 W)", "Q2. Why does Rs fall with gas? → gas removes adsorbed oxygen, frees electrons",
        "Q3. Role of LM358? → comparator: + input vs 2.5 V reference", f"Q4. Alarm point? → Rs = RL = 10 kΩ → ≈ {PPM_TH:.0f} ppm",
        "!Q5. Why mount low? → LPG (propane + butane) is heavier than air"], size=31)
    v.outro("If you want a project that could one day save your kitchen, subscribe, there is a new build every day. "
            "Next up: a line follower robot without any code, just two I R sensors and two transistors. The link is on screen.", "Line Follower Robot", "No code: 2 IR sensors + 2 transistors")


# ---------- Short
def short(v, out):
    v.free("Clean air, zero point four six volts. Cooking gas, two point eight four volts. That jump is your alarm.", [
        Frame(texts=[T("0.46 V", 540, 330, 130, "fg", "mm"), T("→ 2.84 V", 540, 490, 130, "acc", "mm")],
              image=(cimg(out, gas=True, label=False), 20, 760, 1040))])
    v.focus("The M Q two's hot tin oxide loses resistance when L P G touches it. That pushes the voltage above two point five volts, a comparator flips, and the buzzer screams.",
            None, [(cimg(out, "sensor", zoom=True, label=False, gas=True), "!Gas → Rs drops"),
                   (cimg(out, "ref", zoom=True, label=False, gas=True), "!> 2.5 V"),
                   (cimg(out, "opamp", zoom=True, label=False, gas=True), "!Comparator flips"),
                   (cimg(out, "buzzer", zoom=True, label=False, gas=True), "!BEEP")], size=52)
    v.free("It trips near five hundred and sixty p p m, far below danger. Full video and free PDF on the channel, subscribe! Clean air, zero point four six volts.", [
        Frame(texts=[T("Alarm at", 540, 600, 84, "fg", "mm"), T("≈ 558 ppm", 540, 780, 140, "acc", "mm"),
                     T("mount it LOW", 540, 950, 84, "mut", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "Aim"), ("p", "To build an LPG gas leak alarm that sounds a buzzer and lights an LED when the gas concentration crosses a set level, "
                            "using an MQ-2 sensor, an LM358 comparator and a BC547 driver."),
        ("h", "Components"), ("bullets", ["MQ-2 gas sensor (bare sensor or module)", "LM358 dual op-amp (one half used as comparator)",
                                         "RL = 10 kΩ load resistor; R1 = R2 = 10 kΩ reference divider (or a 10 kΩ preset for R2)",
                                         "BC547 NPN, 1 kΩ base resistor", "5 V active buzzer (≈ 30 mA), red LED + 330 Ω",
                                         "5 V regulated adapter, at least 500 mA"]),
        ("h", "Working"), ("p", "The MQ-2 contains a heater (R<sub>H</sub> ≈ 33 Ω) and a tin-oxide (SnO<sub>2</sub>) sensing layer. "
                                f"On 5 V the heater draws {I_HEAT * 1e3:.0f} mA ({P_HEAT:.2f} W) and keeps the layer hot. In clean air, oxygen adsorbed on the hot surface traps free electrons, "
                                "so the layer's resistance R<sub>s</sub> is high. Reducing gases such as LPG react with that oxygen, release the electrons and lower R<sub>s</sub>. "
                                "R<sub>s</sub> and RL form a divider: V = 5 × RL / (RL + R<sub>s</sub>). This voltage goes to the comparator's + input; R1 and R2 hold the − input at 2.5 V. "
                                "When V exceeds 2.5 V the LM358 output goes high (≈ 3.5 V on a 5 V supply), the BC547 saturates and the buzzer and LED switch on."),
        ("h", "Circuit Diagram"), ("image", cimg(out, light=True, gas=True), 170, None),
        ("table", "Observation table (sample readings)", ["Air", "Sensor Rs", "+ input", "LM358 out", "Alarm"], ROWS, None,
         "Sample values from the typical MQ-2 LPG curve with R0 = 10 kΩ and clean-air Rs/R0 ≈ 9.8. Real sensors vary widely: calibrate with a preset."),
        ("h", "Graph"), ("image", graph(out, light=True), 165),
        ("h", "Calculations"), ("bullets", ["Switching point: 5 × RL / (RL + Rs) = 2.5 V → Rs = RL = 10 kΩ, so Rs/R0 = 1.0",
                                           "Typical LPG line (log-log): Rs/R0 = 1.62 × (ppm/200)<super>−0.47</super>",
                                           f"ppm = 200 × (1.0/1.62)<super>−1/0.47</super> ≈ {PPM_TH:.0f} ppm",
                                           f"LPG lower explosive limit ≈ 1.8–2 % (18,000–20,000 ppm) → alarm at ≈ {PPM_TH / 18000 * 100:.0f} % of LEL",
                                           f"Clean air: Rs ≈ 98 kΩ → V = {V_CLEAN:.2f} V; 1,000 ppm: Rs ≈ {ratio(1000) * 10:.1f} kΩ → V = {vout(ratio(1000)):.2f} V",
                                           f"Driver: LED (5 − 2 − 0.2)/330 = {I_LED * 1e3:.1f} mA + buzzer 30 mA = {IC * 1e3:.1f} mA; base (3.5 − 0.7)/1 kΩ = {IB * 1e3:.1f} mA vs {IB_NEED * 1e3:.2f} mA needed (β = 110)",
                                           f"Supply: heater {I_HEAT * 1e3:.0f} mA + rest ≈ {(I_TOTAL - I_HEAT) * 1e3:.0f} mA ≈ {I_TOTAL * 1e3:.0f} mA → use a ≥ 500 mA adapter"]),
        ("h", "Procedure (calibration)"), ("steps", ["Build the circuit and power it from the 5 V adapter in clean, well-ventilated air.",
                                                    "Wait 2–3 minutes for warm-up (a new sensor needs a long burn-in, about 24 h per datasheet, for stable readings).",
                                                    "Measure the + input: it should be well below 2.5 V (≈ 0.3–0.8 V).",
                                                    "With no flame anywhere, release a short puff of gas from an unlit lighter about a hand's length away; the + input should rise and the alarm sound.",
                                                    "If it is too sensitive or too slow, replace R2 with a 10 kΩ preset and adjust the reference."]),
        ("h", "Precautions"), ("bullets", ["LPG is heavier than air: mount the sensor about 30 cm above the floor near the cylinder/stove (methane/PNG rises: mount high).",
                                          "Ignore alarms during warm-up; the sensor body becomes hot, do not touch it.",
                                          "Do not run it from a 9 V battery; the heater drains it in hours.",
                                          "Alcohol, deodorant, smoke and humidity also change Rs and can cause false alarms.",
                                          "This is a learning project, not a certified safety device. If you smell gas: no switches, close the regulator, open windows, call 1906 from outside."]),
        ("h", "Viva Questions"), ("qa", [("Why does the MQ-2 need a heater?", "The SnO₂ layer reacts with gases only at high temperature; the heater keeps it hot."),
                                        ("Why does the sensor resistance fall with gas?", "Gas reacts with adsorbed oxygen, which releases trapped electrons into the tin oxide."),
                                        ("What does the LM358 do here?", "It works as a comparator: output high when the sensor voltage exceeds the 2.5 V reference."),
                                        ("How is the alarm level set?", f"By RL and the reference: Rs = RL = 10 kΩ at 2.5 V, about {PPM_TH:.0f} ppm LPG on the typical curve."),
                                        ("Why is a transistor used after the comparator?", "The LM358 cannot supply 38 mA reliably; the BC547 switches the buzzer and LED."),
                                        ("Where should an LPG sensor be mounted and why?", "Low, near the floor, because propane and butane are heavier than air.")]),
    ]
