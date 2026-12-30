"""Mini Project 14: Smart doorbell — push button on 555 TRIGGER, 555 monostable (91 kΩ × 100 µF ≈ 10 s), LED + active buzzer, STOP button on RESET."""
import math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Mini14_Smart_Doorbell",
    tag="MINI PROJECTS  •  14  •  SMART DOORBELL",
    stag="MINI PROJECT • 14",
    pdf_title="Mini Project 14: Smart Doorbell with LED + Buzzer and a 10 s Timer (555 Monostable)",
    pdf_sub="EasyRGPV • Mini Projects • Theory notes",
)

# ---------- data
VCC, R_PU = 9.0, 10e3                    # pull-ups on TRIGGER (pin 2) and RESET (pin 4)
R, C = 91e3, 100e-6                      # timing
LN3 = math.log(3)
T_EXACT = LN3 * R * C                    # capacitor 0 → 2/3 Vcc
T_RULE = 1.1 * R * C
V_TRIG, V_THR = VCC / 3, 2 * VCC / 3
V_OH, VF_LED, R_LED = VCC - 1.7, 2.0, 1e3
I_LED = (V_OH - VF_LED) / R_LED
I_BUZZ = 25e-3
I_PRESS = VCC / R_PU
TOL = 0.20                               # electrolytic ±20 %
T_MIN, T_MAX = T_RULE * (1 - TOL), T_RULE * (1 + TOL)
R_FOR_10 = 10 / (1.1 * C)                # exact R for 10.0 s


def t_on(r, c): return 1.1 * r * c


TIMES = [(47e3, 100e-6, 5.3), (91e3, 100e-6, 10.3), (100e3, 100e-6, 11.4), (220e3, 100e-6, 24.6), (91e3, 220e-6, 22.8)]
TROWS = [[f"{r / 1e3:.0f} kΩ", f"{c * 1e6:.0f} µF", f"{t_on(r, c):.1f} s", f"{m:.1f} s", f"{(m / t_on(r, c) - 1) * 100:+.0f} %"] for r, c, m in TIMES]
ROWS = [["Idle", "Open", "≈ 9 V", "0 V", "LOW", "Off"],
        ["S1 pressed", "Closed", "0 V (< 3 V)", "rising", "HIGH (≈ 7.3 V)", "Ring + LED"],
        ["S1 released, 5 s", "Open", "≈ 9 V", "≈ 3.9 V", "HIGH", "Ring + LED"],
        ["≈ 10 s after press", "Open", "≈ 9 V", "6 V → 0 V", "LOW", "Off"],
        ["S2 (STOP) pressed", "Open", "≈ 9 V", "→ 0 V", "LOW at once", "Off"]]


def vc(t, t0=1.0): return VCC * (1 - math.exp(-(t - t0) / (R * C)))


def selfcheck():
    assert abs(T_EXACT - 9.997) < 0.01 and abs(T_RULE - 10.01) < 0.01
    assert abs(vc(1 + T_EXACT) - V_THR) < 1e-9                      # timing ends exactly at 2/3 Vcc
    assert abs(vc(6.0) - 3.9) < 0.1                                  # 5 s into the timing
    assert abs(V_TRIG - 3.0) < 1e-9 and abs(V_THR - 6.0) < 1e-9
    assert 89e3 < R_FOR_10 < 92e3                                    # 91 kΩ is the nearest E24 value
    assert I_LED + I_BUZZ < 0.2 and abs(I_PRESS - 0.9e-3) < 1e-9
    assert abs(T_MIN - 8.0) < 0.05 and abs(T_MAX - 12.0) < 0.05
    for r in TROWS: assert abs(float(r[4].strip("%+ "))) < 15


# ---------- circuit
SPOTS = {"pull1": (200, 150, 55), "s1": (200, 365, 62), "trig": (430, 280, 34), "s2": (340, 365, 55), "reset": (430, 200, 34),
         "t555": (565, 270, 115), "r": (740, 120, 50), "c": (740, 290, 42), "led": (880, 475, 55), "buzz": (1030, 422, 62)}


def draw(sc, mode="ring", label=True):
    on = mode in ("press", "ring")
    sc.wire((60, 60), (1040, 60), color="red"); sc.text(60, 40, "+9 V", 15, "red")
    # S1 bell push on TRIGGER (pin 2)
    sc.resistor_v(200, 60, 240, "10 kΩ", side="l"); sc.wire((200, 240), (200, 320)); sc.dot(200, 280)
    sc.hop(200, 450, 280, 340)
    sc.switch_v(200, 320, 410, closed=mode == "press"); sc.text(222, 365, "S1 BELL", 14, "acc" if mode == "press" else "fg")
    sc.wire((200, 410), (200, 430)); sc.gnd(200, 430)
    # S2 stop push on RESET (pin 4)
    sc.resistor_v(340, 60, 160, "10 kΩ"); sc.wire((340, 160), (340, 320)); sc.dot(340, 200); sc.wire((340, 200), (450, 200))
    sc.switch_v(340, 320, 410, closed=mode == "stop"); sc.text(362, 365, "S2 STOP", 14, "acc" if mode == "stop" else "fg")
    sc.wire((340, 410), (340, 430)); sc.gnd(340, 430)
    # 555 monostable
    pins = sc.ic(480, 150, 170, 240, "NE555", pins_l=[("RESET", 50), ("TRIG", 130)], pins_r=[("DIS", 30), ("THR", 110), ("OUT", 215)])
    sc.text(565, 300, "monostable", 12, "mut", "mm")
    sc.wire((565, 60), (565, 150)); sc.wire((565, 390), (565, 420)); sc.gnd(565, 420)
    sc.wire(pins["DIS"], (740, 180)); sc.dot(740, 180); sc.resistor_v(740, 60, 180, "91 kΩ")
    sc.wire((740, 180), (740, 260)); sc.wire(pins["THR"], (740, 260)); sc.dot(740, 260)
    sc.capacitor_v(740, 260, 320, "100 µF"); sc.gnd(740, 320)
    # output: LED + active buzzer
    ox, oy = pins["OUT"]; sc.wire((ox, oy), (1030, oy)); sc.dot(880, oy)
    sc.resistor_v(880, oy, 445, "1 kΩ", side="l"); sc.led((880, 445), (880, 505), "red", on=on); sc.gnd(880, 507)
    sc.buzzer(1030, oy, 480, on=on); sc.gnd(1030, 482)
    if label:
        msg = {"idle": "Idle: pin 2 held at 9 V by 10 kΩ → output LOW → silent",
               "press": "S1 pressed → pin 2 drops below 3 V → output HIGH → ring starts",
               "ring": f"Released: C charges through 91 kΩ → rings for 1.1 RC ≈ {T_RULE:.0f} s, then stops",
               "stop": "S2 pressed → pin 4 = 0 V → ring stops at once"}[mode]
        sc.text(30, 540, msg, 17, "meter" if mode == "idle" else "acc")


def cimg(out, hl=None, zoom=False, light=False, label=True, mode="ring"):
    tag = f"{hl}_{int(zoom)}_{int(light)}_{int(label)}_{mode}"
    return schem.render(draw, f"{out}/circ_{tag}.png", SPOTS, hl=hl, zoom=zoom, light=light, label=label, mode=mode)


def graph(out, light=False, size=(11, 5)):
    p = MPL_LIGHT if light else MPL_DARK
    t = np.linspace(0, 14, 3000); t1 = 1 + T_EXACT
    trig = np.where((t >= 1) & (t < 1.4), 0.0, VCC)
    cap = np.array([vc(x) if 1 <= x < t1 else 0.0 for x in t])
    outv = np.where((t >= 1) & (t < t1), V_OH, 0.0)
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    ax.plot(t, trig + 0.15, color=p["mut"] if "mut" in p else p["fg"], lw=1.8, ls="--", label="pin 2 (S1 pressed at 1 s)")
    ax.plot(t, cap, color=p["acc"], lw=2.5, label="capacitor (pins 6, 7)")
    ax.plot(t, outv, color=p["line"], lw=2.5, label="output (pin 3)")
    ax.axhline(V_THR, color=p["red"], lw=1, ls=":"); ax.text(0.1, V_THR + 0.25, "2/3 Vcc = 6 V", color=p["red"], fontsize=11)
    ax.annotate(f"ring time = {T_EXACT:.1f} s", (t1, 6.0), (11.5, 7.7), color=p["fg"], fontsize=12, arrowprops=dict(color=p["fg"], arrowstyle="->"))
    ax.set_xlabel("Time (s)"); ax.set_ylabel("Voltage (V)"); ax.set_ylim(-0.3, 10.6)
    ax.legend(facecolor=p["bg"], labelcolor=p["fg"], edgecolor=p["fg"], loc="lower right", bbox_to_anchor=(1.0, 0.06), fontsize=10)
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


# ---------- long video
def long(v, out):
    v.free("One tap on the button, and this doorbell rings for exactly ten seconds, then stops by itself. Press it five times in a row, it still rings only ten seconds. "
           "By the end you will have the circuit, the one point one R C calculation, a sample table and the viva answers.", [
        Frame(texts=[T("1 tap → rings 10 s", 70, 200, 64, "acc")], image=(cimg(out, mode="press"), 820, 320, 1060)),
        Frame(texts=[T("…then stops by itself", 70, 200, 64, "fg"), T("1 × 555 • 91 kΩ • 100 µF", 70, 310, 48, "mut")],
              image=(cimg(out), 820, 320, 1060), weight=1.3)])
    v.focus("The bell push, S one, goes to pin two, the trigger. A ten kilo ohm resistor holds pin two at nine volts. "
            "Press the button, and pin two falls below one third of the supply, that is three volts. That single dip starts the timer.",
            "The Bell Button", [
        (cimg(out, "pull1", mode="idle"), "!10 kΩ pull-up keeps pin 2 at 9 V → output LOW"),
        (cimg(out, "s1", mode="press"), "S1 pressed → pin 2 pulled to 0 V"),
        (cimg(out, "trig", mode="press"), "!Pin 2 below Vcc/3 = 3 V → TRIGGER → output HIGH")])
    v.focus("Now the five five five is a monostable, a one shot. Its output goes high, the L E D lights and the buzzer rings. "
            "At the same moment the hundred microfarad capacitor starts charging through ninety one kilo ohm. When it reaches two thirds of nine volts, six volts, the output drops and the ring ends.",
            "555 Monostable = 10 s", [
        (cimg(out, "t555"), "!555 monostable: one trigger → one fixed-length HIGH pulse"),
        (cimg(out, "r"), "C charges through R = 91 kΩ"),
        (cimg(out, "c"), "!At 2/3 Vcc = 6 V → output LOW, pin 7 empties C"),
        (cimg(out, "buzz"), "Output drives the LED and the active buzzer")])
    v.focus("The second button is the smart part. S two pulls pin four, reset, to ground. Reset beats everything else, so the ring stops at once, "
            "for example when you already shout I am coming. Release it, and the bell is ready for the next visitor.",
            "STOP Button on RESET", [
        (cimg(out, "s2", mode="stop"), "!S2 → pin 4 (RESET) = 0 V"),
        (cimg(out, "reset", mode="stop"), "RESET is active-LOW and overrides the timer → silent at once"),
        (cimg(out, "led", mode="idle"), "Release S2 → ready for the next press")])
    v.reveal("Components. An N E five five five, two push buttons, two ten kilo ohm pull ups, a ninety one kilo ohm resistor and a hundred microfarad capacitor for the timing, "
             "a ten nanofarad on pin five, a red L E D with one kilo ohm, a nine volt active buzzer, and a nine volt adaptor. All of it costs around a hundred rupees.",
             "Components (≈ ₹100)", [
        "!NE555 timer IC (monostable)", "S1 bell push + S2 stop push • 2 × 10 kΩ pull-ups",
        "!R = 91 kΩ, C = 100 µF (sets the 10 s)", "10 nF on pin 5 (noise filter)",
        "Red LED + 1 kΩ • 9 V active buzzer", "9 V adaptor (or battery, see mistakes)"], size=34)
    v.table("Sample readings with a multimeter. Idle, pin two at nine volts and the output low. Press S one, pin two drops to zero and the output jumps high. "
            "Five seconds later the capacitor is near four volts and it is still ringing. At ten seconds the capacitor hits six volts and the output falls. And S two stops it any time.",
            "Observation Table (sample readings)", ["Condition", "S1", "Pin 2", "Capacitor", "Pin 3 output", "Buzzer"], ROWS,
            foot="Sample values • pin 3 HIGH ≈ Vcc − 1.7 V for an NE555 • time it with a phone stopwatch", size=27)
    v.image("Here is the timing graph. The button is pressed at one second, the dashed line. The output, in blue, goes high at once. "
            "The capacitor curve rises slowly, and the moment it touches the six volt line, at about eleven seconds, the output falls and the capacitor is emptied.",
            "Timing Graph", graph(out), box=(140, 210, 1640))
    v.reveal("The calculation. The capacitor needs R C times natural log three to reach two thirds of the supply, that is about one point one R C. "
             "One point one times ninety one kilo ohm times a hundred microfarad gives ten point zero one seconds. For a twenty second ring, double R or double C.", "Calculation", [
        f"!T = ln3 × RC ≈ 1.1 RC = 1.1 × 91 kΩ × 100 µF = {T_RULE:.2f} s",
        f"Why 91 kΩ? 10 s ÷ (1.1 × 100 µF) = {R_FOR_10 / 1e3:.1f} kΩ → nearest standard value",
        f"C tolerance ±20 % → real ring {T_MIN:.0f} to {T_MAX:.0f} s",
        f"Load: LED {I_LED * 1e3:.1f} mA + buzzer ≈ 25 mA (555 gives up to 200 mA)",
        "!20 s ring → 220 kΩ, or 91 kΩ with 220 µF"], size=31)
    v.table("Sample stopwatch readings for different parts. The measured time is usually a few percent longer than one point one R C, because electrolytic capacitors are often above their marked value.",
            "Choosing the Ring Time (sample readings)", ["R", "C", "1.1 RC", "Measured", "Error"], TROWS,
            foot="Sample values • electrolytic C is ±20 % • leakage makes it slightly longer", size=30)
    v.reveal("Common mistakes. Holding the button down keeps it ringing, because the trigger is still low, so the timer counts only after release. "
             "Leaving pin four floating gives random stops. Reversing the hundred microfarad capacitor kills the timing. And without the pull up on pin two, it rings on its own.",
             "Common Mistakes", [
        "!Button held down → keeps ringing (pin 2 still LOW)", "No pull-up on pin 2 → rings by itself (pin floats)",
        "Pin 4 left floating → random stops • no 10 nF on pin 5", "100 µF electrolytic reversed → wrong or no timing",
        "!NE555 idles ≈ 6 mA → 9 V battery only ≈ 3 days → use an adaptor"], size=31)
    v.reveal("Viva questions. What is a monostable? A circuit with one stable state that gives one pulse per trigger. What sets the ten seconds? One point one R C. "
             "Why does pressing again during the ring not extend it? The trigger is ignored while the output is already high. And why is reset on a button? To stop the ring at once.", "Viva Questions", [
        "Q1. Monostable? → one stable state, one pulse per trigger", f"Q2. Ring time? → T = 1.1 RC = {T_RULE:.1f} s",
        "Q3. Trigger level? → pin 2 below Vcc/3 = 3 V", "Q4. Press again while ringing? → ignored (not retriggerable)",
        "!Q5. Why S2 on pin 4? → RESET (active-LOW) stops it at once"], size=33)
    v.outro("If your mini project demo is close, subscribe, a new working circuit lands here every day. "
            "Next up: an automatic plant watering system with an E S P thirty two, a soil sensor and a pump. The link is on screen.",
            "ESP32 Plant Watering", "Soil sensor + ESP32 + relay pump")


# ---------- Short
def short(v, out):
    v.free("One tap, ten seconds of ring, then silence. Just one chip.", [
        Frame(texts=[T("1 TAP", 540, 330, 130, "fg", "mm"), T("= 10 s RING", 540, 490, 120, "acc", "mm")],
              image=(cimg(out, mode="press", label=False), 20, 760, 1040))])
    v.focus("The button pulls pin two of the five five five below three volts. The output goes high and rings. "
            "A hundred microfarad capacitor charges through ninety one kilo ohm, and at six volts the ring stops.",
            None, [(cimg(out, "s1", zoom=True, label=False, mode="press"), "!Tap → pin 2 < 3 V"),
                   (cimg(out, "buzz", zoom=True, label=False), "!Output HIGH → RING"),
                   (cimg(out, "c", zoom=True, label=False), "!C charges to 6 V…"),
                   (cimg(out, "t555", zoom=True, label=False, mode="idle"), "!…ring stops")], size=52)
    v.free("One point one times R times C, ten seconds. Full video and free PDF on the channel. Now tap again.", [
        Frame(texts=[T("T = 1.1 × R × C", 540, 620, 96, "fg", "mm"), T("= 10 s", 540, 800, 150, "acc", "mm"),
                     T("91 kΩ × 100 µF", 540, 980, 70, "mut", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "Aim"), ("p", "To build a smart doorbell that rings an active buzzer and lights an LED for about 10 seconds after one press, "
                            "ignores extra presses during the ring, and can be silenced at once with a STOP button, using an NE555 monostable."),
        ("h", "Components"), ("bullets", ["NE555 timer IC", "S1 bell push button (on pin 2, TRIGGER) and S2 stop push button (on pin 4, RESET)",
                                         "2 × 10 kΩ pull-up resistors (pins 2 and 4)", "Timing: R = 91 kΩ, C = 100 µF (electrolytic, ≥ 16 V); 10 nF on pin 5",
                                         "Red LED + 1 kΩ, 9 V active buzzer", "9 V adaptor (preferred) or 9 V battery"]),
        ("h", "Working"), ("p", "In the idle state the 10 kΩ pull-up holds pin 2 at 9 V, the output (pin 3) is LOW and the discharge transistor (pin 7) keeps C empty. "
                                f"Pressing S1 pulls pin 2 below V<sub>CC</sub>/3 = {V_TRIG:.0f} V. The lower comparator sets the internal flip-flop: the output goes HIGH, "
                                "the LED lights, the buzzer sounds and pin 7 releases the capacitor. C now charges through R. When it reaches "
                                f"2/3 V<sub>CC</sub> = {V_THR:.0f} V the upper comparator resets the flip-flop: the output returns LOW and pin 7 discharges C quickly, ready for the next press. "
                                "Extra presses during the ring do nothing because the flip-flop is already set (the circuit is not retriggerable). "
                                "S2 pulls RESET (pin 4, active-LOW) to ground, which overrides both comparators and stops the ring immediately."),
        ("h", "Circuit Diagram"), ("image", cimg(out, light=True), 170, None),
        ("table", "Observation table (sample readings)", ["Condition", "S1", "Pin 2", "Capacitor", "Pin 3", "Buzzer"], ROWS, None,
         "Pin 3 HIGH is about V<sub>CC</sub> − 1.7 V for a bipolar NE555; a CMOS 555 swings almost to 9 V."),
        ("table", "Choosing the ring time, T = 1.1 RC (sample readings)", ["R", "C", "1.1 RC", "Measured", "Error"], TROWS, None,
         "Electrolytic capacitors are typically ±20 %; leakage current also lengthens the time slightly."),
        ("h", "Graph"), ("image", graph(out, light=True), 165),
        ("h", "Calculations"), ("bullets", [f"V<sub>C</sub>(t) = V<sub>CC</sub>(1 − e<super>−t/RC</super>); setting V<sub>C</sub> = 2/3 V<sub>CC</sub> gives t = RC ln3 = 1.0986 RC",
                                           f"T = 1.0986 × 91 kΩ × 100 µF = {T_EXACT:.2f} s (rule 1.1 RC = {T_RULE:.2f} s)",
                                           f"Required R for exactly 10 s: 10 / (1.1 × 100 µF) = {R_FOR_10 / 1e3:.1f} kΩ → use 91 kΩ (E24)",
                                           f"Halfway check: 5 s after the press V<sub>C</sub> = 9 (1 − e<super>−5/9.1</super>) = {vc(6.0):.2f} V",
                                           f"With ±20 % capacitor tolerance: {T_MIN:.1f} s to {T_MAX:.1f} s",
                                           f"Output load: LED (9 − 1.7 − 2.0) / 1 kΩ = {I_LED * 1e3:.1f} mA + buzzer ≈ 25 mA ≪ 200 mA limit",
                                           f"Pull-up current only while a button is pressed: 9 V / 10 kΩ = {I_PRESS * 1e3:.1f} mA"]),
        ("h", "Precautions"), ("bullets", ["Fit the pull-ups on pins 2 and 4; never leave them floating.",
                                          "Observe the polarity of the 100 µF capacitor; use a low-leakage type for repeatable timing.",
                                          "Decouple the supply with 100 µF + 100 nF close to the 555; a buzzer can cause false triggers.",
                                          "Keep long bell-push wires away from mains wiring; add 10 nF from pin 2 to ground if it triggers on its own.",
                                          "The ring time counts from the release of S1, so a held button keeps it ringing.",
                                          "For battery use choose a CMOS 555 (TLC555/7555); the NE555 idles at several milliamperes."]),
        ("h", "Viva Questions"), ("qa", [("What is a monostable multivibrator?", "A circuit with one stable state that gives a single output pulse of fixed length for each trigger."),
                                        ("What decides the ring time?", f"R and C: T = 1.1 RC ≈ {T_RULE:.1f} s here."),
                                        ("At what voltage does the 555 trigger?", f"When pin 2 falls below V<sub>CC</sub>/3 = {V_TRIG:.0f} V."),
                                        ("Why does a second press during the ring not extend it?", "The flip-flop is already set; a basic 555 monostable is not retriggerable."),
                                        ("What does the STOP button do?", "It pulls RESET (active-LOW) to 0 V, which forces the output LOW immediately."),
                                        ("Why 1.1 and not 1?", "C must charge from 0 to 2/3 V<sub>CC</sub>, which takes RC ln3 = 1.0986 RC.")]),
    ]
