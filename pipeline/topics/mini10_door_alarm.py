"""Mini Project 10: Door-open burglar alarm (magnet + reed switch on 555 RESET, 555 astable beeper, LED + active buzzer)."""
import math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Mini10_Door_Alarm",
    tag="MINI PROJECTS  •  10  •  DOOR-OPEN ALARM",
    stag="MINI PROJECT • 10",
    pdf_title="Mini Project 10: Door-Open Burglar Alarm (Reed Switch + 555 Astable)",
    pdf_sub="EasyRGPV • Mini Projects • Theory notes",
)

# ---------- data
VCC, R_PU = 9.0, 10e3                    # pull-up on RESET (pin 4); reed shorts it to ground while the door is shut
R1, R2, C = 10e3, 33e3, 10e-6            # astable timing
LN2, LN3 = math.log(2), math.log(3)
T_FIRST = LN3 * (R1 + R2) * C            # first HIGH: capacitor starts from 0 V, not Vcc/3
T_HIGH = LN2 * (R1 + R2) * C
T_LOW = LN2 * R2 * C
PERIOD = T_HIGH + T_LOW; FREQ = 1 / PERIOD; DUTY = T_HIGH / PERIOD
V_RESET = 0.7                            # NE555 typical reset level (datasheet 0.3–1 V)
V_OH, VF_LED, R_LED = VCC - 1.7, 2.0, 1e3
I_LED = (V_OH - VF_LED) / R_LED
I_BUZZ = 25e-3                           # typical 9 V active buzzer
I_PU = VCC / R_PU                        # flows all the time the door is shut
I_Q_NE, I_Q_CMOS = 5.8e-3, 0.25e-3       # NE555 ≈ 3 mA @5 V … 10 mA @15 V; TLC555 ≈ 0.17 … 0.36 mA
BATT = 500                               # mAh, 9 V alkaline
I_IDLE_NE = I_Q_NE + I_PU
I_IDLE_CMOS = I_Q_CMOS + VCC / 100e3     # CMOS reset input needs no current, so a 100 kΩ pull-up is fine
DAYS_NE = BATT / (I_IDLE_NE * 1e3) / 24
DAYS_CMOS = BATT / (I_IDLE_CMOS * 1e3) / 24


def astable(r1, r2, c): return 1 / (LN2 * (r1 + 2 * r2) * c)


BEEPS = [(10e3, 15e3, 10e-6, "fast, urgent"), (10e3, 33e3, 10e-6, "this build"), (10e3, 68e3, 10e-6, "slow"), (10e3, 33e3, 22e-6, "slow, softer")]
BROWS = [[f"{a / 1e3:.0f} kΩ", f"{b / 1e3:.0f} kΩ", f"{c * 1e6:.0f} µF", f"{astable(a, b, c):.1f} Hz", n] for a, b, c, n in BEEPS]
ROWS = [["Door closed", "Closed (magnet near)", "0 V", "LOW", "Silent"],
        ["Door opened", "Open", "HIGH (8–9 V)", f"{FREQ:.1f} Hz square", "Beeping"],
        ["Reed wire cut", "— (broken)", "HIGH (8–9 V)", f"{FREQ:.1f} Hz square", "Beeping"],
        ["Door closed again", "Closed", "0 V", "LOW", "Stops"]]


def selfcheck():
    assert abs(T_FIRST - 0.4724) < 1e-3 and abs(T_HIGH - 0.2981) < 1e-3 and abs(T_LOW - 0.2287) < 1e-3
    assert abs(FREQ - 1.44 / ((R1 + 2 * R2) * C)) < 0.01 and 1.8 < FREQ < 2.0      # ≈ 2 beeps a second
    assert 0.5 < DUTY < 0.6 and T_FIRST > T_HIGH
    assert abs(astable(*BEEPS[1][:3]) - FREQ) < 1e-9
    assert I_LED + I_BUZZ < 0.2                                                     # 555 output limit 200 mA
    assert abs(I_PU - 0.9e-3) < 1e-9 and 2.5 < DAYS_NE < 3.5 and DAYS_CMOS > 15 * DAYS_NE
    assert V_RESET < 1.0


# ---------- circuit
SPOTS = {"pull": (200, 125, 55), "reed": (190, 330, 65), "magnet": (130, 330, 55), "reset": (440, 230, 38), "cut": (200, 255, 32),
         "t555": (565, 270, 115), "r1": (740, 120, 50), "r2": (740, 230, 45), "ct": (740, 305, 38), "led": (880, 470, 55), "buzz": (1030, 428, 62)}


def draw(sc, mode="open", label=True):
    alarm = mode != "closed"
    sc.wire((60, 60), (1040, 60), color="red"); sc.text(60, 40, "+9 V", 15, "red")
    # pull-up on RESET, reed switch to ground
    sc.resistor_v(200, 60, 190, "10 kΩ", side="l"); sc.wire((200, 190), (200, 230)); sc.dot(200, 230); sc.wire((200, 230), (450, 230))
    if mode == "cut":
        sc.wire((200, 230), (200, 245)); sc.wire((200, 265), (200, 270))
        sc.wire((188, 243), (212, 267), color="red"); sc.wire((188, 267), (212, 243), color="red")
    else:
        sc.wire((200, 230), (200, 270))
    sc.reed_v(200, 270, 390, closed=mode != "open", magnet="far" if mode == "open" else "near")
    sc.wire((200, 390), (200, 420)); sc.gnd(200, 420)
    # 555 astable
    pins = sc.ic(480, 150, 170, 240, "NE555", pins_l=[("RESET", 80)], pins_r=[("DIS", 30), ("THR/TRIG", 130), ("OUT", 225)])
    sc.text(565, 300, "astable", 12, "mut", "mm")
    sc.wire((565, 60), (565, 150)); sc.wire((565, 390), (565, 420)); sc.gnd(565, 420)
    sc.wire(pins["DIS"], (740, 180)); sc.dot(740, 180); sc.resistor_v(740, 60, 180, "10 kΩ"); sc.resistor_v(740, 180, 280, "33 kΩ")
    sc.wire(pins["THR/TRIG"], (740, 280)); sc.dot(740, 280); sc.capacitor_v(740, 280, 330, "10 µF"); sc.gnd(740, 330)
    # output: LED + active buzzer
    ox, oy = pins["OUT"]; sc.wire((ox, oy), (1030, oy)); sc.dot(880, oy)
    sc.resistor_v(880, oy, 445, "1 kΩ", side="l"); sc.led((880, 445), (880, 505), "red", on=alarm); sc.gnd(880, 507)
    sc.buzzer(1030, oy, 480, on=alarm); sc.gnd(1030, 482)
    if label:
        msg = {"closed": "Door shut → magnet holds reed CLOSED → pin 4 = 0 V → silent",
               "open": f"Door opened → reed OPENS → 10 kΩ pulls pin 4 HIGH → {FREQ:.1f} beeps per second",
               "cut": "Wire to the reed cut → same as door open → alarm still sounds"}[mode]
        sc.text(30, 540, msg, 17, "meter" if mode == "closed" else "acc")


def cimg(out, hl=None, zoom=False, light=False, label=True, mode="open"):
    tag = f"{hl}_{int(zoom)}_{int(light)}_{int(label)}_{mode}"
    return schem.render(draw, f"{out}/circ_{tag}.png", SPOTS, hl=hl, zoom=zoom, light=light, label=label, mode=mode)


def out_wave(t, t_open=1.0, t_close=4.0):
    tau = t - t_open
    if tau < 0 or t >= t_close: return 0.0
    if tau < T_FIRST: return V_OH
    return V_OH if (tau - T_FIRST) % PERIOD >= T_LOW else 0.0


def graph(out, light=False, size=(11, 5)):
    p = MPL_LIGHT if light else MPL_DARK
    t = np.linspace(0, 5, 4000); v = [out_wave(x) for x in t]
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    ax.axvspan(1, 4, color=p["red"], alpha=0.12, label="door open (pin 4 HIGH)")
    ax.plot(t, v, color=p["line"], lw=2.5, label="555 output (pin 3)")
    ax.annotate(f"first beep longer: {T_FIRST:.2f} s", (1.24, V_OH), (0.15, 9.9), color=p["acc"], fontsize=12, arrowprops=dict(color=p["acc"], arrowstyle="->"))
    ax.text(2.0, 9.9, f"then {T_HIGH:.2f} s ON / {T_LOW:.2f} s OFF = {FREQ:.1f} beeps per second", color=p["fg"], fontsize=13)
    ax.set_xlabel("Time (s)  •  door opens at 1 s, shut again at 4 s"); ax.set_ylabel("Output voltage (V)"); ax.set_ylim(-0.3, 11.2)
    ax.legend(facecolor=p["bg"], labelcolor=p["fg"], edgecolor=p["fg"], loc="center right")
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


# ---------- long video
def long(v, out):
    v.free("Somebody opens your hostel room door, and this alarm starts beeping about two times a second. Close the door, and it goes quiet. "
           "By the end you will have the full circuit, the beep rate calculation, a sample table and the viva answers.", [
        Frame(texts=[T("Door opens → BEEP", 70, 200, 64, "acc")], image=(cimg(out), 820, 320, 1060)),
        Frame(texts=[T("Door shut → silent", 70, 200, 64, "fg"), T("1 magnet • 1 reed • 1 555", 70, 310, 48, "mut")],
              image=(cimg(out, mode="closed"), 820, 320, 1060), weight=1.3)])
    v.focus("The sensor is a reed switch, two thin metal strips sealed in glass, fixed on the door frame. A small magnet sits on the door. "
            "While the door is shut, the magnet pulls the strips together, so the switch is closed and pin four of the five five five is tied to ground.",
            "Magnet + Reed Switch", [
        (cimg(out, "magnet", mode="closed"), "!Magnet on the door, reed switch on the frame (gap ≈ 1 cm)"),
        (cimg(out, "reed", mode="closed"), "Door shut → strips pulled together → switch CLOSED"),
        (cimg(out, "reset", mode="closed"), "!Pin 4 (RESET) = 0 V → 555 held OFF → silent")])
    v.focus("Now open the door. The magnet moves away, the strips spring apart, and the ten kilo ohm resistor pulls pin four high. "
            "Reset needs less than about zero point seven volts to keep the timer off, so the five five five starts running.",
            "Door Opens", [
        (cimg(out, "reed"), "Magnet gone → strips spring apart → switch OPEN"),
        (cimg(out, "pull"), f"!10 kΩ pulls pin 4 HIGH (only {I_PU * 1e3:.1f} mA while the door is shut)"),
        (cimg(out, "reset"), f"RESET is active-LOW: below ≈ {V_RESET} V = OFF, HIGH = run")])
    v.focus("The five five five is wired as an astable, a free running oscillator. The ten microfarad capacitor charges through ten kilo ohm plus thirty three kilo ohm, "
            "then discharges through thirty three kilo ohm alone. Its output goes high and low, so the L E D flashes and the buzzer beeps.",
            "555 Astable → Beeps", [
        (cimg(out, "t555"), "!NE555 astable: output keeps switching HIGH ↔ LOW"),
        (cimg(out, "r1"), "Charge path: R1 + R2 = 10 kΩ + 33 kΩ"),
        (cimg(out, "ct"), "Discharge path: R2 only, through pin 7"),
        (cimg(out, "buzz"), f"!Active buzzer + LED on pin 3 → {FREQ:.1f} beeps per second")])
    v.reveal("You need a reed switch with a small magnet, an N E five five five, a ten kilo ohm pull up, ten kilo ohm and thirty three kilo ohm timing resistors, "
             "a ten microfarad capacitor, a red L E D with one kilo ohm, a nine volt active buzzer, and a nine volt supply.",
             "Components (≈ ₹100)", [
        "!Reed switch (normally open) + small magnet", "NE555 timer IC (astable)", "10 kΩ pull-up on pin 4",
        "R1 = 10 kΩ, R2 = 33 kΩ, C = 10 µF (beep rate)", "Red LED + 1 kΩ • 9 V active buzzer", "9 V adaptor (or battery, see mistakes)"], size=34)
    v.table("Sample readings with a multimeter on pin four. Door shut, zero volts and silent. Door open, pin four is high and the output switches about two times a second. "
            "And if a thief cuts the reed wire, that looks exactly like an open door, so it still beeps.",
            "Observation Table (sample readings)", ["Condition", "Reed switch", "Pin 4", "Pin 3 output", "Buzzer"], ROWS,
            foot="Cut wire = open switch → fail-safe  •  measure pin 4 with a multimeter, pin 3 with an LED or scope", size=30)
    v.image("Here is the output. The door opens at one second. The very first beep is longer, because the capacitor starts from zero instead of one third of the supply. "
            "After that it is about zero point three seconds on and zero point two three seconds off, until the door is shut at four seconds.",
            "Output Waveform", graph(out), box=(140, 210, 1640))
    v.reveal("The calculation. High time is zero point six nine three times R one plus R two, times C, that is zero point three seconds. "
             "Low time is zero point six nine three times R two times C, zero point two three seconds. Add them, and the frequency is about one point nine hertz.", "Calculation", [
        f"!t_HIGH = 0.693 (R1 + R2) C = 0.693 × 43 kΩ × 10 µF = {T_HIGH:.3f} s",
        f"t_LOW = 0.693 R2 C = 0.693 × 33 kΩ × 10 µF = {T_LOW:.3f} s",
        f"!f = 1 / {PERIOD:.3f} s = {FREQ:.2f} Hz  (= 1.44 / ((R1 + 2R2) C))",
        f"Duty cycle = {T_HIGH:.3f} / {PERIOD:.3f} = {DUTY * 100:.0f} %  •  first beep 1.1 (R1+R2) C = {T_FIRST:.2f} s",
        f"Output load: LED {I_LED * 1e3:.1f} mA + buzzer ≈ 25 mA (555 gives up to 200 mA)"], size=31)
    v.reveal("Common mistakes. A normally closed reed switch flips the logic, so it beeps when the door is shut. Mount the magnet within about a centimetre, and on wood, not steel. "
             "Never leave pin four floating. And an N E five five five draws around six milliamperes even when silent, so a nine volt battery lasts only about three days.",
             "Common Mistakes", [
        "!NC reed instead of NO → beeps while the door is SHUT", "Magnet gap > 1–2 cm or on a steel frame → never closes",
        "No pull-up → pin 4 floats → random beeps", "Electrolytic 10 µF reversed • no 10 nF on pin 5",
        f"!NE555 idles ≈ 6 mA → 9 V battery ≈ {DAYS_NE:.0f} days • TLC555 + 100 kΩ ≈ {DAYS_CMOS:.0f} days"], size=31)
    v.reveal("Viva questions. Why connect the reed to the reset pin? Because reset is active low, so a closed switch keeps the timer off. "
             "Why is the first beep longer? The capacitor starts from zero. What sets the beep rate? R one, R two and C. "
             "And what happens if the wire is cut? The alarm sounds, so it is fail safe.", "Viva Questions", [
        "Q1. Why the reed on pin 4? → RESET is active-LOW: closed = 555 OFF", "Q2. NO or NC reed? → NO type, held closed by the magnet",
        f"Q3. Beep rate? → f = 1.44 / ((R1 + 2R2) C) = {FREQ:.1f} Hz", "Q4. Why is the first cycle longer? → C starts at 0 V, not Vcc/3",
        "!Q5. Wire cut? → looks like an open door → alarm (fail-safe)"], size=33)
    v.outro("If your mini project submission is coming up, subscribe, there is a fresh build here every single day. "
            "Next up: an automatic plant watering system with a soil probe and a pump, no microcontroller. The link is on screen.",
            "Automatic Plant Watering", "Soil probe + transistor + pump, no code")


# ---------- Short
def short(v, out):
    v.free("Open the door, it beeps. Shut it, silence. The secret is one magnet.", [
        Frame(texts=[T("Door OPEN", 540, 330, 120, "fg", "mm"), T("→ BEEP!", 540, 480, 120, "acc", "mm")],
              image=(cimg(out, label=False), 20, 760, 1040))])
    v.focus("While the door is shut, the magnet holds a reed switch closed, and that keeps pin four of the five five five at zero. "
            "Open the door, the switch springs open, pin four goes high, and the timer beeps.",
            None, [(cimg(out, "magnet", zoom=True, label=False, mode="closed"), "!Magnet holds reed shut"),
                   (cimg(out, "reset", zoom=True, label=False, mode="closed"), "!Pin 4 = 0 V → silent"),
                   (cimg(out, "reed", zoom=True, label=False), "!Door opens → switch opens"),
                   (cimg(out, "buzz", zoom=True, label=False), "!BEEP BEEP")], size=52)
    v.free("Cut the wire, and it still beeps. Full video and free PDF on the channel. Now, open the door…", [
        Frame(texts=[T("Thief cuts the wire?", 540, 600, 84, "fg", "mm"), T("STILL BEEPS", 540, 780, 130, "acc", "mm"),
                     T("open = cut = alarm", 540, 950, 70, "mut", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "Aim"), ("p", "To build a door-open (burglar) alarm that beeps while a door is open and stays silent while it is shut, "
                            "using a magnet, a reed switch, an NE555 astable and an active buzzer, without any microcontroller."),
        ("h", "Components"), ("bullets", ["Reed switch, normally open (NO), with a small permanent magnet", "NE555 timer IC",
                                         "10 kΩ pull-up resistor on pin 4 (RESET)", "Timing: R1 = 10 kΩ, R2 = 33 kΩ, C = 10 µF; 10 nF on pin 5",
                                         "Red LED + 1 kΩ, 9 V active buzzer", "9 V adaptor (preferred) or 9 V battery"]),
        ("h", "Working"), ("p", "The reed switch is two ferromagnetic strips sealed in a glass tube. It is fixed on the door frame and the magnet on the door, about 1 cm apart. "
                                "With the door shut the magnetic field pulls the strips together, so the switch is <b>closed</b> and ties pin 4 (RESET) to ground. "
                                f"RESET is active-LOW: below about {V_RESET} V (datasheet 0.3–1 V) the 555 is held off, its output stays LOW and the buzzer is silent. "
                                "When the door opens the strips spring apart, the 10 kΩ pull-up raises pin 4 HIGH, and the 555 runs as an <b>astable</b>: C charges through R1 + R2 "
                                "to 2/3 V<sub>CC</sub>, then discharges through R2 into pin 7 down to 1/3 V<sub>CC</sub>, again and again. Pin 3 switches HIGH/LOW, so the LED flashes "
                                f"and the buzzer beeps about {FREQ:.1f} times per second. Shutting the door pulls RESET low again and the alarm stops. "
                                "A cut reed wire behaves like an open door, so the alarm is fail-safe."),
        ("h", "Circuit Diagram"), ("image", cimg(out, light=True), 170, None),
        ("table", "Observation table (sample readings)", ["Condition", "Reed switch", "Pin 4", "Pin 3 output", "Buzzer"], ROWS, None,
         "Pin 4 reads a little below 9 V when HIGH because the NE555 reset input draws a small current through the 10 kΩ pull-up."),
        ("table", "Choosing the beep rate, f = 1.44 / ((R1 + 2R2) C)", ["R1", "R2", "C", "f", "Sound"], BROWS, None,
         "Electrolytic capacitors are typically ±20 %, so the real rate can differ by about that much."),
        ("h", "Graph"), ("image", graph(out, light=True), 165),
        ("h", "Calculations"), ("bullets", [f"t<sub>HIGH</sub> = ln2 (R1 + R2) C = 0.693 × 43 kΩ × 10 µF = {T_HIGH:.3f} s",
                                           f"t<sub>LOW</sub> = ln2 R2 C = 0.693 × 33 kΩ × 10 µF = {T_LOW:.3f} s",
                                           f"Period {PERIOD:.3f} s → f = {FREQ:.2f} Hz; duty = {DUTY * 100:.1f} %",
                                           f"First HIGH after opening: C starts at 0 V, so ln3 (R1 + R2) C = {T_FIRST:.3f} s",
                                           f"Output load: LED (9 − 1.7 − 2.0) / 1 kΩ = {I_LED * 1e3:.1f} mA + buzzer ≈ 25 mA, well below the 200 mA limit",
                                           f"Standby: NE555 ≈ 6 mA + pull-up 9 V / 10 kΩ = {I_PU * 1e3:.1f} mA → {I_IDLE_NE * 1e3:.1f} mA → 500 mAh lasts ≈ {DAYS_NE:.0f} days",
                                           f"CMOS TLC555 ≈ 0.25 mA + 100 kΩ pull-up 0.09 mA → {I_IDLE_CMOS * 1e3:.2f} mA → ≈ {DAYS_CMOS:.0f} days"]),
        ("h", "Precautions"), ("bullets", ["Use a normally open (NO) reed switch; an NC type reverses the logic.",
                                          "Keep the magnet–reed gap within the reed's rated range (typically 1–2 cm); avoid mounting both on steel.",
                                          "Reed glass is fragile: do not bend the leads close to the body.",
                                          "Never leave RESET floating; always fit the pull-up.",
                                          "Decouple pin 5 with 10 nF and observe electrolytic polarity.",
                                          "For battery use, choose a CMOS 555 (TLC555/7555) with a 100 kΩ pull-up, or use a 9 V adaptor."]),
        ("h", "Viva Questions"), ("qa", [("Why is the reed switch connected to the RESET pin?", "RESET is active-LOW, so a closed reed holds the 555 off while the door is shut."),
                                        ("NO or NC reed switch, and why?", "NO: the magnet on the shut door keeps it closed; opening the door opens it."),
                                        ("What sets the beep rate?", f"R1, R2 and C: f = 1.44 / ((R1 + 2R2) C) ≈ {FREQ:.1f} Hz here."),
                                        ("Why is the first beep longer?", "The capacitor starts from 0 V instead of 1/3 Vcc, so the first HIGH is 1.1 (R1 + R2) C."),
                                        ("What happens if the reed wire is cut?", "It looks like an open door, so the alarm sounds: the design is fail-safe."),
                                        ("How can the alarm keep ringing after the door is shut again?", "Add a latch, e.g. an SCR or a second 555 as a bistable, set by the door opening.")]),
    ]
