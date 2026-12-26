"""Mini Project 06: Clap switch (electret mic + BC547 amplifier + CD4027 toggle flip-flop + BC547 relay driver)."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Mini06_Clap_Switch",
    tag="MINI PROJECTS  •  06  •  CLAP SWITCH",
    stag="MINI PROJECT • 06",
    pdf_title="Mini Project 06: Clap Switch with CD4027 and Relay",
    pdf_sub="EasyRGPV • Mini Projects • Theory notes",
)

# ---------- data (simple small-signal model, 12 V supply)
VCC, VBE, VT = 12.0, 0.7, 0.026
RB1, RC1, RMIC, HFE1 = 1e6, 4.7e3, 10e3, 200          # Q1: 1 MΩ bias, 4.7 kΩ collector, mic bias 10 kΩ
RB2, HFE2_MIN, R_COIL = 10e3, 100, 400                # Q2: 10 kΩ base, design hFE 100, 12 V / 400 Ω relay coil
IB1 = (VCC - VBE) / RB1                               # 11.3 µA
IC1 = HFE1 * IB1                                      # 2.26 mA
VC1 = VCC - IC1 * RC1                                 # ≈ 1.38 V → logic LOW
HIE = HFE1 * VT / IC1                                 # ≈ 2.3 kΩ
GAIN = HFE1 * RC1 / (RMIC + HIE)                      # mic open-circuit volts → collector volts ≈ 76
VIH = 0.7 * VCC                                       # CMOS logic HIGH threshold ≈ 8.4 V
V_TRIG = (VIH - VC1) / GAIN                           # mic peak needed ≈ 92 mV
I_COIL = VCC / R_COIL                                 # 30 mA
IB2 = (VCC - VBE) / RB2                               # 1.13 mA
IB2_NEED = I_COIL / HFE2_MIN                          # 0.3 mA
OVERDRIVE = IB2 / IB2_NEED


def vc_peak(v): return min(VCC, VC1 + GAIN * v)


SOUNDS = [("Normal talking (1 m)", 0.010), ("Loud shout (1 m)", 0.040), ("Clap (3 m)", 0.120),
          ("Clap (1 m)", 0.400), ("Door slam", 0.300)]
ROWS = [[n, f"{v * 1e3:.0f}", f"{vc_peak(v):.1f}", "YES" if vc_peak(v) >= VIH else "no"] for n, v in SOUNDS]
TOGGLE = [["0 (power on)", "0", "OFF", "OFF"], ["1", "1", "ON", "ON"], ["2", "0", "OFF", "OFF"], ["3", "1", "ON", "ON"]]


def selfcheck():
    assert abs(IB1 - 11.3e-6) < 1e-9 and abs(IC1 - 2.26e-3) < 1e-6
    assert 1.3 < VC1 < 1.45 and VC1 < 0.3 * VCC          # idle collector is a solid LOW
    assert 75 < GAIN < 78, GAIN
    assert 0.088 < V_TRIG < 0.096, V_TRIG
    assert [r[3] for r in ROWS] == ["no", "no", "YES", "YES", "YES"]
    assert abs(I_COIL - 0.030) < 1e-9 and abs(IB2 - 1.13e-3) < 1e-9 and 3.5 < OVERDRIVE < 4
    assert IC1 * RC1 < VCC - 0.2                           # Q1 is not saturated at idle


# ---------- circuit
SPOTS = {"mic": (110, 270, 80), "cap": (155, 200, 50), "rb": (230, 155, 60), "q1": (335, 255, 85),
         "ff": (585, 230, 125), "rb2": (745, 270, 55), "q2": (850, 270, 80), "relay": (850, 130, 70),
         "diode": (780, 125, 55), "lamp": (1000, 230, 110)}


def draw(sc, on=True, label=True):
    sc.wire((80, 60), (1000, 60), color="red"); sc.text(80, 40, "+12 V", 15, "red")
    # mic + bias
    sc.resistor_v(110, 60, 175, "10 kΩ", side="l"); sc.wire((110, 175), (110, 200)); sc.dot(110, 200)
    sc.mic_v(110, 200, 340, "Mic"); sc.gnd(110, 340)
    sc.capacitor_h(110, 200, 200, "1 µF"); sc.wire((200, 200), (200, 260), (300, 260)); sc.dot(230, 260)
    sc.resistor_v(230, 60, 245, "1 MΩ"); sc.wire((230, 245), (230, 260))
    (xc, yc), (xe, ye) = sc.npn(300, 260, "Q1 BC547")
    sc.resistor_v(xc, 60, 175, "4.7 kΩ"); sc.wire((xc, 175), (xc, yc)); sc.dot(xc, 190)
    sc.wire((xe, ye), (xe, 350)); sc.gnd(xe, 350)
    # flip-flop
    pins = sc.ic(500, 130, 170, 200, "CD4027", pins_l=[("CLK", 60)], pins_r=[("Q", 140)])
    sc.text(585, 275, "J = K = 1 (toggle)", 11, "mut", "mm")
    sc.wire((xc, 190), pins["CLK"]); sc.wire((585, 60), (585, 130)); sc.wire((585, 330), (585, 370)); sc.gnd(585, 370)
    # relay driver
    qx, qy = pins["Q"]
    sc.resistor_h(qx, 790, qy, "10 kΩ"); sc.wire((790, qy), (815, qy))
    (c2, y2), (e2, ye2) = sc.npn(815, qy, "Q2 BC547")
    sc.wire((c2, 60), (c2, 75)); sc.relay(c2, 75, 185, 1000, on=on); sc.wire((c2, 185), (c2, y2)); sc.dot(c2, 192)
    sc.wire((c2, 192), (780, 192)); sc.diode((780, 192), (780, 60)); sc.dot(780, 60); sc.text(770, 150, "1N4007", 12, "mut", "rm")
    sc.wire((e2, ye2), (e2, 360)); sc.gnd(e2, 360)
    # load
    sc.switch_v(1000, 60, 200, closed=on); sc.lamp_v(1000, 220, 360, on=on); sc.wire((1000, 200), (1000, 220))
    sc.wire((1000, 360), (1000, 380)); sc.gnd(1000, 380)
    if label:
        sc.text(30, 530, "Clap → Q1 pulse → flip-flop toggles → relay " + ("ON → lamp ON" if on else "OFF → lamp OFF"),
                17, "acc" if on else "meter")


def cimg(out, hl=None, zoom=False, light=False, label=True, on=True):
    tag = f"{hl}_{int(zoom)}_{int(light)}_{int(label)}_{int(on)}"
    return schem.render(draw, f"{out}/circ_{tag}.png", SPOTS, hl=hl, zoom=zoom, light=light, label=label, on=on)


def graph(out, light=False, size=(11, 5)):
    """sample waveforms: talking (no toggle), clap 1 (ON), clap 2 (OFF)"""
    p = MPL_LIGHT if light else MPL_DARK
    t = np.linspace(0, 4, 4000); rng = np.random.default_rng(6)
    mic = 0.012 * np.sin(2 * np.pi * 9 * t) * ((t > 0.3) & (t < 0.9))
    for tc in (1.6, 3.0): mic += 0.35 * np.exp(-(t - tc) / 0.03) * (t >= tc) * np.sin(2 * np.pi * 40 * (t - tc))
    mic += 0.004 * rng.standard_normal(t.size)
    vc = np.where(mic < 0, np.clip(VC1 + GAIN * -mic, 0, VCC), np.maximum(0.15, VC1 - 0.3 * GAIN * mic))
    q = np.where((t >= 1.6) & (t < 3.0), VCC, 0.0)
    fig, ax = plt.subplots(3, 1, figsize=size, dpi=150, sharex=True); fig.patch.set_facecolor(p["bg"])
    for a, y, c, lab in ((ax[0], mic * 1e3, p["line"], "Mic (mV)"), (ax[1], vc, p["acc"], "Q1 collector (V)"), (ax[2], q, p["grn"], "Flip-flop Q (V)")):
        mpl_style(a, p); a.plot(t, y, color=c, lw=1.6); a.set_ylabel(lab, fontsize=10)
    ax[1].axhline(VIH, color=p["red"], ls=":", lw=1.4); ax[1].text(0.05, VIH + 0.4, "logic HIGH ≈ 8.4 V", color=p["red"], fontsize=10)
    ax[0].text(0.35, 120, "talking", color=p["fg"], fontsize=11); ax[0].text(1.65, 250, "clap 1", color=p["fg"], fontsize=11)
    ax[0].text(3.05, 250, "clap 2", color=p["fg"], fontsize=11); ax[2].set_xlabel("Time (s)")
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


# ---------- long video
def long(v, out):
    v.free("Clap once, and the lamp turns on. Clap again, and it turns off. No code, no microcontroller, just two transistors and one flip-flop chip. "
           "By the end you will know what every part does, why talking does not trigger it, and the viva answers.", [
        Frame(texts=[T("1 clap → ON", 70, 200, 76, "acc")], image=(cimg(out), 820, 320, 1060)),
        Frame(texts=[T("2nd clap → OFF", 70, 200, 76, "fg"), T("no code • 2 transistors", 70, 320, 54, "mut")],
              image=(cimg(out, on=False), 820, 320, 1060), weight=1.4)])
    v.focus("Start with the ear of the circuit, an electret microphone. The ten kilo ohm resistor powers it. A clap makes a quick voltage wiggle "
            "on the mic. The one microfarad capacitor passes only that wiggle to the next stage and blocks the steady D C.", "The Microphone", [
        (cimg(out, "mic"), "!Electret mic: sound → small voltage wiggle"),
        (cimg(out, "cap"), "1 µF coupling capacitor: passes the clap, blocks DC")])
    v.focus(f"Q one is biased fully on by the one mega ohm resistor. Base current is about eleven microamperes, collector current about two point three milliamperes, "
            f"so the collector sits low, near one point four volts. A clap pulls the base down for a moment, Q one switches off, and its collector jumps up to twelve volts. "
            f"That jump is a clean pulse.", "Q1: Clap → Pulse", [
        (cimg(out, "rb"), f"!1 MΩ bias: I_B = 11.3 V / 1 MΩ = {IB1 * 1e6:.1f} µA"),
        (cimg(out, "q1"), f"Idle: I_C ≈ {IC1 * 1e3:.2f} mA → collector ≈ {VC1:.1f} V (LOW)"),
        (cimg(out, "q1"), "!Clap: Q1 turns OFF → collector jumps to 12 V (HIGH)")])
    v.focus("The pulse goes to the clock pin of the C D four zero two seven. Its J and K inputs are tied high, so on every rising edge the output Q flips. "
            "Low becomes high, high becomes low. That is the memory that makes one clap mean on and the next clap mean off.", "Flip-Flop = Memory", [
        (cimg(out, "ff"), "!CD4027 JK flip-flop, J = K = 1 → toggle mode"),
        (cimg(out, "ff"), "Every rising edge on CLK flips Q: 0 → 1 → 0 → 1")])
    v.focus(f"Q drives the second transistor through ten kilo ohms. That gives one point one milliamperes of base current, almost four times what the relay coil needs, "
            f"so Q two saturates. The relay clicks and its contact switches the lamp. The diode across the coil eats the voltage spike when the relay turns off.",
            "Relay Driver", [
        (cimg(out, "rb2"), f"10 kΩ: I_B2 = 11.3 V / 10 kΩ = {IB2 * 1e3:.2f} mA"),
        (cimg(out, "q2"), f"Q2 saturates: coil needs only {I_COIL * 1e3:.0f} mA / 100 = {IB2_NEED * 1e3:.1f} mA"),
        (cimg(out, "relay"), "!Relay contact switches the lamp"),
        (cimg(out, "diode"), "!1N4007 flyback diode protects Q2")])
    v.reveal("Here is the parts list. An electret mic, two B C five four seven transistors, one C D four zero two seven, a twelve volt relay with a four hundred ohm coil, "
             "a one N four zero zero seven diode, resistors and a capacitor. Use a twelve volt lamp for testing.", "Components (≈ ₹150)", [
        "Electret microphone • 1 µF capacitor", "2 × BC547 NPN transistor", "!CD4027 dual JK flip-flop (use one half)",
        "12 V relay (≈ 400 Ω coil) • 1N4007 diode", "Resistors: 10 kΩ ×2, 1 MΩ, 4.7 kΩ", "12 V supply • 12 V test lamp"], size=36)
    v.table(f"These are sample values from a simple model. The stage has a voltage gain of about seventy six, and the collector must rise above eight point four volts "
            f"to count as a logic high. So the mic must give about ninety two millivolts. Talking and shouting are too weak. A clap at three metres works. "
            f"Notice the door slam also triggers it.", "Sound vs Trigger (sample values)", ["Sound", "Mic peak (mV)", "Q1 collector peak (V)", "Toggles?"], ROWS,
            foot=f"Needed mic peak = (8.4 − {VC1:.1f}) V / {GAIN:.0f} ≈ {V_TRIG * 1e3:.0f} mV")
    v.image("Look at the three traces. Talking makes a tiny wiggle, and the collector stays below the red line, so nothing happens. "
            "Each clap is a sharp spike. The collector shoots above the line, and the flip-flop output flips: on at the first clap, off at the second.",
            "Waveforms: talk vs clap", graph(out), box=(140, 200, 1640))
    v.reveal(f"The calculation. Base current of Q one is eleven point three microamperes, so collector current is two point two six milliamperes and the collector sits at "
             f"one point four volts. For Q two, the coil needs thirty milliamperes, so the base needs point three milliamperes. We give one point one three, "
             f"which is about three point eight times more, so Q two is surely saturated.", "Calculation", [
        f"I_B1 = (12 − 0.7) / 1 MΩ = {IB1 * 1e6:.1f} µA → I_C1 = 200 × I_B1 = {IC1 * 1e3:.2f} mA",
        f"V_C1 = 12 − {IC1 * 1e3:.2f} mA × 4.7 kΩ = {VC1:.2f} V (LOW)",
        f"I_coil = 12 V / 400 Ω = {I_COIL * 1e3:.0f} mA → I_B2 needed = {IB2_NEED * 1e3:.1f} mA",
        f"!I_B2 = 11.3 V / 10 kΩ = {IB2 * 1e3:.2f} mA ≈ {OVERDRIVE:.1f}× → saturated"], size=34)
    v.reveal("Common mistakes. Missing the flyback diode, which kills Q two after a few clicks. Leaving the J and K pins floating, so the chip behaves randomly. "
             "Mic polarity reversed, so there is no signal. Echoes in a room that toggle it twice. And never touch the mains side of the relay on a breadboard.",
             "Common Mistakes", [
        "!No 1N4007 across the coil → spike kills Q2", "Unused CMOS inputs left floating → random toggling",
        "Electret mic reversed (its − lead goes to the case)", "Echo = 2 pulses → add a 555 one-shot (~0.5 s)",
        "!Mains on a breadboard: NEVER. Test with a 12 V lamp"], size=34)
    v.reveal("Viva questions. Why a flip-flop? Because a transistor alone only gives a pulse, it has no memory. Why the capacitor? It blocks D C and passes the clap. "
             "Why is the diode there? To absorb the back E M F of the relay coil. What mode is the J K flip-flop in? Toggle mode, with J and K both high.",
             "Viva Questions", [
        "Q1. Why a flip-flop? → transistor gives a pulse, flip-flop remembers", "Q2. Why the 1 µF capacitor? → blocks DC, passes the clap",
        "Q3. Why the diode across the coil? → absorbs back EMF", "Q4. J = K = 1 means? → toggle on every clock edge",
        "!Q5. Why a relay? → isolates the low-voltage circuit from the lamp"], size=33)
    v.outro("If your mini project file needed this clap switch, subscribe, a new circuit comes out every day. Next up: a touch-free hand sanitizer, "
            "where your hand breaks an infrared beam and a pump sprays. The link is on screen.", "Touch-Free Sanitizer", "IR beam + relay pump, no touch")


# ---------- Short
def short(v, out):
    v.free("Clap once, light on. Clap again, light off. The secret is one chip that remembers.", [
        Frame(texts=[T("CLAP → ON", 540, 330, 120, "acc", "mm"), T("CLAP → OFF", 540, 480, 110, "fg", "mm")],
              image=(cimg(out, label=False), 20, 760, 1040))])
    v.focus("The mic hears the clap. Q one turns it into a sharp pulse. The flip-flop flips its output and the relay clicks.", None, [
        (cimg(out, "mic", zoom=True, label=False), "!Mic hears the clap"), (cimg(out, "q1", zoom=True, label=False), "!Q1 → sharp pulse"),
        (cimg(out, "ff", zoom=True, label=False), "!Flip-flop: 0 → 1 → 0"), (cimg(out, "relay", zoom=True, label=False), "!Relay clicks")], size=52)
    v.free(f"Talking gives ten millivolts, a clap gives hundreds, and the trigger needs about ninety. Full video and free PDF on the channel. Clap once…", [
        Frame(texts=[T("Talk: 10 mV ✗", 540, 600, 100, "fg", "mm"), T("Clap: 400 mV ✓", 540, 780, 100, "acc", "mm"),
                     T(f"trigger ≈ {V_TRIG * 1e3:.0f} mV", 540, 940, 70, "mut", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "Aim"), ("p", "To build a clap switch that toggles a lamp ON with one clap and OFF with the next, using an electret microphone, "
                            "a BC547 amplifier, a CD4027 JK flip-flop and a BC547 relay driver."),
        ("h", "Components"), ("bullets", ["Electret microphone, 1 µF capacitor", "2 × BC547 NPN transistors", "CD4027 dual JK flip-flop",
                                         "12 V relay (≈400 Ω coil), 1N4007 diode", "Resistors: 10 kΩ × 2, 1 MΩ, 4.7 kΩ",
                                         "12 V DC supply, 12 V test lamp, breadboard, wires"]),
        ("h", "Working"), ("p", "The 10 kΩ resistor biases the electret mic. A clap produces a short voltage spike that the 1 µF capacitor couples to the base of Q1. "
                                "Q1 is biased ON by 1 MΩ, so its collector normally sits LOW (≈1.4 V). The negative half of the clap spike turns Q1 OFF for a moment and the "
                                "collector rises to 12 V: a rising edge. The CD4027 has J = K = 1, so it is in <b>toggle mode</b>: each rising clock edge inverts Q. "
                                "Q drives Q2 through 10 kΩ; Q2 saturates and energises the relay, whose contact switches the lamp. The 1N4007 across the coil "
                                "absorbs the back EMF when the relay switches off."),
        ("h", "Circuit Diagram"), ("image", cimg(out, light=True), 170, None),
        ("table", "Sound vs Trigger (sample values, simple model)", ["Sound", "Mic peak (mV)", "Q1 collector peak (V)", "Toggles?"], ROWS, None,
         f"Model: hFE(Q1) = 200, r_be ≈ {HIE / 1e3:.1f} kΩ, source 10 kΩ, gain ≈ {GAIN:.0f}; logic HIGH taken as 0.7 × 12 V = 8.4 V. "
         "Real mic output depends on the mic, distance and room."),
        ("table", "Toggle sequence", ["Claps", "Flip-flop Q", "Relay", "Lamp"], TOGGLE, None, "Q starts at 0 if the flip-flop is reset at power-on (RESET pin pulse)."),
        ("h", "Waveforms"), ("image", graph(out, light=True), 165),
        ("h", "Calculations"), ("bullets", [f"I_B1 = (12 − 0.7) / 1 MΩ = {IB1 * 1e6:.1f} µA; I_C1 = 200 × I_B1 = {IC1 * 1e3:.2f} mA",
                                           f"V_C1 = 12 − {IC1 * 1e3:.2f} mA × 4.7 kΩ = {VC1:.2f} V (logic LOW)",
                                           f"Gain ≈ hFE × R_C / (R_mic + r_be) = 200 × 4.7 k / {(RMIC + HIE) / 1e3:.1f} k ≈ {GAIN:.0f}",
                                           f"Trigger: mic peak ≥ (8.4 − {VC1:.2f}) / {GAIN:.0f} ≈ {V_TRIG * 1e3:.0f} mV",
                                           f"Relay: I_coil = 12 / 400 = {I_COIL * 1e3:.0f} mA; I_B2 = 11.3 V / 10 kΩ = {IB2 * 1e3:.2f} mA "
                                           f"(≈{OVERDRIVE:.1f}× the {IB2_NEED * 1e3:.1f} mA needed → saturated)"]),
        ("h", "Precautions"), ("bullets", ["Always fit the 1N4007 flyback diode across the relay coil (cathode to +12 V).",
                                          "Tie unused CMOS inputs (SET, RESET, second flip-flop) to a fixed level.",
                                          "Check mic polarity: the lead connected to the metal case is negative.",
                                          "Echoes can toggle twice; a 555 monostable of about 0.5 s after Q1 fixes it.",
                                          "Never wire mains on a breadboard; test with a 12 V lamp and use an enclosed relay board for mains."]),
        ("h", "Viva Questions"), ("qa", [("Why is a flip-flop needed?", "A transistor gives only a short pulse; the flip-flop stores the ON/OFF state between claps."),
                                        ("What does the 1 µF capacitor do?", "It blocks the mic's DC bias and passes only the clap signal to Q1."),
                                        ("Why use a diode across the relay coil?", "It provides a path for the coil current at turn-off, absorbing the back EMF spike."),
                                        ("What is toggle mode?", "In a JK flip-flop with J = K = 1, Q inverts on every active clock edge."),
                                        ("Why can a door slam trigger it?", "The circuit reacts to any loud sharp sound above the threshold, not only claps.")]),
    ]
