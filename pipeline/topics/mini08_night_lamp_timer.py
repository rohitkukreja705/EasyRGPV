"""Mini Project 08: Dark-activated night lamp with auto-off timer (LDR divider + capacitor-coupled edge trigger + 555 monostable + 3 white LEDs)."""
import math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Mini08_Night_Lamp_Timer",
    tag="MINI PROJECTS  •  08  •  AUTO-OFF NIGHT LAMP",
    stag="MINI PROJECT • 08",
    pdf_title="Mini Project 08: Dark-Activated Night Lamp with Auto-Off Timer (LDR + 555)",
    pdf_sub="EasyRGPV • Mini Projects • Theory notes",
)

# ---------- data
VCC, R1 = 9.0, 10e3                      # LDR on top, 10 kΩ to ground
R_LIGHT, R_DARK = 2e3, 1e6               # typical LDR: room light ≈ 2 kΩ, dark ≈ 1 MΩ
R_PU, C_K = 100e3, 10e-6                 # pin-2 pull-up + coupling capacitor
TAU_K = R_PU * C_K                       # 1 s: long vs LDR response, tiny vs T
R_T, C_T = 1e6, 220e-6
T_ON = 1.1 * R_T * C_T                   # 242 s ≈ 4 min
T_EXACT = math.log(3) * R_T * C_T        # 1.0986 RC = 241.7 s
V_TRIG = VCC / 3; V_THR = 2 * VCC / 3
V_OH, VF, R_LED, N_LED = VCC - 1.7, 3.0, 220, 3
I_LED = (V_OH - VF) / R_LED; I_LAMP = N_LED * I_LED    # 19.5 mA each, 59 mA total
BATT_MAH = 500
MAH_NIGHT = I_LAMP * 1e3 * 8             # lamp on all 8 h of a night
MAH_TIMER = I_LAMP * 1e3 * T_ON / 3600   # one 4-minute glow


def node(r): return VCC * R1 / (R1 + r)
def pin2_dip(r0): return VCC - (node(r0) - node(R_DARK))      # where pin 2 dips to when the light goes off


V_PIN2 = pin2_dip(R_LIGHT)
R_MAX = R1 * (VCC / (VCC - V_TRIG + node(R_DARK)) - 1)        # brightest-room limit for a reliable trigger
CASES = [("Bright tube light", 1e3), ("Normal room light", 2e3), ("Dim light", 4e3), ("Zero-watt bulb", 10e3)]
ROWS = [[n, f"{r / 1e3:.0f} kΩ", f"{node(r):.2f}", f"{pin2_dip(r):.2f}", f"ON {T_ON / 60:.0f} min" if pin2_dip(r) < V_TRIG else "stays OFF"]
        for n, r in CASES]
TIMES = [(470e3, 100e-6), (1e6, 100e-6), (1e6, 220e-6), (1e6, 470e-6)]
TROWS = [[f"{r / 1e3:.0f} kΩ", f"{c * 1e6:.0f} µF", f"{1.1 * r * c:.0f} s", f"{1.1 * r * c / 60:.1f} min"] for r, c in TIMES]


def selfcheck():
    assert abs(node(R_LIGHT) - 7.5) < 1e-9 and node(R_DARK) < 0.1
    assert V_PIN2 < V_TRIG                                   # switching the light off really fires the 555
    assert 4.5e3 < R_MAX < 5e3
    assert [r[4] for r in ROWS] == ["ON 4 min"] * 3 + ["stays OFF"]
    assert abs(T_ON - 242) < 1e-6 and abs(T_EXACT - 241.7) < 0.1
    assert TAU_K < T_ON / 100
    assert abs(I_LED - 0.01955) < 1e-4 and I_LAMP < 0.2       # 555 output can source 200 mA
    assert MAH_NIGHT > 0.9 * BATT_MAH and MAH_TIMER < 0.01 * BATT_MAH


# ---------- circuit
SPOTS = {"ldr": (120, 130, 60), "r1": (120, 305, 55), "node": (120, 230, 40), "cap": (260, 230, 50), "pull": (360, 120, 50),
         "clamp": (410, 145, 40), "t555": (565, 270, 115), "rt": (760, 115, 55), "ct": (760, 255, 50), "leds": (940, 430, 125)}


def draw(sc, mode="on", label=True):
    on = mode == "on"
    sc.wire((60, 60), (1040, 60), color="red"); sc.text(60, 40, "+9 V", 15, "red")
    sc.text(40, 165, "room light" if mode == "lit" else "dark", 13, "acc" if mode == "lit" else "mut", "lm")
    # LDR divider
    sc.ldr_v(120, 60, 200, "LDR", color="acc" if mode == "lit" else "fg"); sc.wire((120, 200), (120, 230)); sc.dot(120, 230)
    sc.resistor_v(120, 230, 380, "10 kΩ"); sc.wire((120, 380), (120, 400)); sc.gnd(120, 400)
    # capacitor coupling to pin 2, pull-up and clamp diode
    sc.wire((120, 230), (200, 230)); sc.capacitor_h(200, 320, 230, "10 µF"); sc.wire((320, 230), (450, 230))
    sc.resistor_v(360, 60, 180, "100 kΩ", side="l"); sc.wire((360, 180), (360, 230)); sc.dot(360, 230)
    sc.diode((410, 230), (410, 60)); sc.dot(410, 230); sc.text(422, 100, "1N4148", 12, "mut")
    # 555 monostable
    pins = sc.ic(480, 150, 170, 240, "NE555", pins_l=[("TRIG", 80)], pins_r=[("THR/DIS", 60), ("OUT", 200)])
    sc.text(565, 300, "monostable", 12, "mut", "mm")
    sc.wire((565, 60), (565, 150)); sc.wire((565, 390), (565, 420)); sc.gnd(565, 420)
    tx, ty = pins["THR/DIS"]; sc.wire((tx, ty), (760, ty)); sc.dot(760, ty)
    sc.resistor_v(760, 60, 170, "1 MΩ"); sc.wire((760, 170), (760, ty)); sc.capacitor_v(760, ty, 300, "220 µF"); sc.gnd(760, 300)
    # three white LEDs, each with its own 220 Ω
    ox, oy = pins["OUT"]; sc.wire((ox, oy), (1040, oy))
    for x in (840, 940, 1040):
        if x < 1040: sc.dot(x, oy)
        sc.resistor_v(x, oy, 420, "220 Ω", side="l"); sc.led((x, 420), (x, 490), "acc" if on else "fg", on=on); sc.gnd(x, 492)
    if label:
        msg = {"lit": "Room light ON → LDR ≈ 2 kΩ → node 7.5 V, lamp OFF",
               "on": "Light switched OFF → pin 2 dips to 1.6 V → lamp ON for 4 min",
               "off": "4 min later: capacitor reaches 6 V → lamp OFF (still dark)"}[mode]
        sc.text(30, 535, msg, 17, "acc" if on else "meter")


def cimg(out, hl=None, zoom=False, light=False, label=True, mode="on"):
    tag = f"{hl}_{int(zoom)}_{int(light)}_{int(label)}_{mode}"
    return schem.render(draw, f"{out}/circ_{tag}.png", SPOTS, hl=hl, zoom=zoom, light=light, label=label, mode=mode)


def graph(out, light=False, size=(11, 5)):
    p = MPL_LIGHT if light else MPL_DARK
    t = np.linspace(0, 330, 600); vc = np.where(t < T_EXACT, VCC * (1 - np.exp(-t / (R_T * C_T))), 0)
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    ax.plot(t, vc, color=p["line"], lw=3, label="Timing capacitor voltage")
    ax.axhline(V_THR, color=p["acc"], lw=2, ls="--", label="2/3 Vcc = 6 V (threshold)")
    ax.fill_between(t, 0, 9, where=t < T_EXACT, color=p["red"], alpha=0.12)
    ax.text(70, 1.2, f"lamp ON ≈ {T_ON:.0f} s (≈ 4 min)", color=p["red"], fontsize=13)
    ax.set_xlabel("Time after the room light is switched off (s)"); ax.set_ylabel("Capacitor voltage (V)"); ax.set_ylim(0, 9.5)
    ax.legend(facecolor=p["bg"], labelcolor=p["fg"], edgecolor=p["fg"], loc="upper right")
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


# ---------- long video
def long(v, out):
    v.free("Switch off your room light, and this lamp glows for four minutes, enough to reach your bed, then it switches itself off. "
           "By the end you will have the full circuit, the timing formula, a sample table and the viva answers.", [
        Frame(texts=[T("Light OFF → lamp ON", 70, 200, 64, "acc")], image=(cimg(out), 820, 320, 1060)),
        Frame(texts=[T("4 min later → OFF", 70, 200, 64, "fg"), T("on its own • no code", 70, 310, 52, "mut")],
              image=(cimg(out, mode="off"), 820, 320, 1060), weight=1.3)])
    v.focus("Start with the L D R. In room light it is about two kilo ohms, so with the ten kilo ohm resistor below it, the middle point sits at seven and a half volts. "
            "Switch the light off and the L D R jumps to about one mega ohm, so the node falls almost to zero.", "Light → Voltage", [
        (cimg(out, "ldr", mode="lit"), f"!Room light: LDR ≈ 2 kΩ → node = 9 × 10 / 12 = {node(R_LIGHT):.1f} V"),
        (cimg(out, "r1", mode="lit"), "LDR on top, 10 kΩ below: darker → LOWER node"),
        (cimg(out, "node"), f"!Dark: LDR ≈ 1 MΩ → node ≈ {node(R_DARK):.2f} V")])
    v.focus("This sudden fall passes through the ten microfarad capacitor. Pin two was held at nine volts by the pull up, so it now dips to about one point six volts. "
            "That is below one third of nine, three volts, so the five five five fires. The small diode stops pin two going above nine volts when the light comes back.",
            "The Edge Trigger", [
        (cimg(out, "cap"), f"!Capacitor passes the CHANGE: 7.5 → 0.1 V = {node(R_LIGHT) - node(R_DARK):.1f} V drop"),
        (cimg(out, "pull"), f"Pin 2 dips to 9 − 7.4 = {V_PIN2:.1f} V  (< Vcc/3 = 3 V) → TRIGGER"),
        (cimg(out, "clamp"), "1N4148 clamps pin 2 when the light comes back on")])
    v.focus("The five five five is a monostable. Its output goes high and the three white L E Ds light up, about twenty milliamperes each. "
            "Meanwhile the two hundred twenty microfarad capacitor charges through one mega ohm. When it reaches six volts, the output drops and the lamp turns off.",
            "555 Timer → Lamp", [
        (cimg(out, "t555"), "!NE555 monostable: output HIGH after the trigger"),
        (cimg(out, "leds"), f"3 white LEDs: (7.3 − 3.0) / 220 Ω = {I_LED * 1e3:.1f} mA each"),
        (cimg(out, "rt"), "1 MΩ charges the 220 µF timing capacitor"),
        (cimg(out, "ct", mode="off"), "!At 2/3 Vcc = 6 V → output LOW → lamp OFF")])
    v.reveal("You need an L D R, a ten kilo ohm resistor, an N E five five five, a one mega ohm resistor with a two hundred twenty microfarad capacitor, "
             "a ten microfarad coupling capacitor with a hundred kilo ohm pull up, a one N four one four eight, and three white L E Ds with two twenty ohm resistors.",
             "Components (≈ ₹120)", [
        "LDR + 10 kΩ (light sensor divider)", "!NE555 timer IC (monostable)", "1 MΩ + 220 µF (timing)",
        "10 µF + 100 kΩ (edge trigger) • 1N4148 clamp", "3 white LEDs + 3 × 220 Ω", "9 V battery or 9 V adaptor"], size=34)
    v.table("Sample readings. The pin two dip depends on how bright the room was before you switched off. From a tube light, normal light or dim light, "
            "it falls below three volts and the lamp turns on. From a zero watt bulb, the change is too small and nothing happens.",
            "Room Light vs Trigger (sample values)", ["Before switch-off", "LDR", "Node (V)", "Pin 2 dips to (V)", "Lamp"], ROWS,
            foot=f"Works if the room makes the LDR lower than ≈ {R_MAX / 1e3:.1f} kΩ  •  trigger level Vcc/3 = 3 V", size=30)
    v.image("This is the timing capacitor after the switch off. It charges along a curve, and the moment it crosses six volts, two thirds of the supply, "
            "the output goes low. With one mega ohm and two hundred twenty microfarads, that takes about two hundred forty two seconds.",
            "Charging to 2/3 Vcc", graph(out), box=(140, 210, 1640))
    v.reveal("The calculation. On time equals one point one times R times C. One point one times one mega ohm times two hundred twenty microfarads is two hundred forty two seconds, "
             "about four minutes. The one point one comes from the natural log of three. For two minutes, use a hundred microfarads.", "Calculation", [
        f"!T = 1.1 R C = 1.1 × 1 MΩ × 220 µF = {T_ON:.0f} s ≈ {T_ON / 60:.0f} min",
        f"Why 1.1? Charging 0 → 2/3 Vcc takes RC × ln 3 = {math.log(3):.4f} RC", "1 MΩ + 100 µF → 110 s  •  1 MΩ + 470 µF → 517 s",
        f"Lamp current = 3 × {I_LED * 1e3:.1f} = {I_LAMP * 1e3:.0f} mA (555 gives up to 200 mA)",
        f"!All night (8 h) = {MAH_NIGHT:.0f} mAh ≈ a whole 9 V battery  •  4 min = {MAH_TIMER:.0f} mAh"], size=32)
    v.reveal("Common mistakes. If the L D R can see the lamp, the lamp itself keeps it bright, and when it turns off it triggers again, so it never stops. "
             "Wiring the L D R straight to pin two keeps the lamp on all night. Big electrolytic capacitors are plus or minus twenty percent, so the time varies. "
             "And the N E five five five draws a few milliamperes all day, so use an adaptor or a C MOS five five five.", "Common Mistakes", [
        "!LDR sees the lamp → re-triggers forever: point it away", "LDR straight on pin 2 → lamp stays on all night (no auto-off)",
        "220 µF is ±20 % → time anywhere from ≈ 3.2 to 4.8 min", "No 1N4148 clamp → pin 2 kicked above 9 V when light returns",
        "!NE555 idles at a few mA: use a 9 V adaptor or CMOS TLC555"], size=32)
    v.reveal("Viva questions. Why is the L D R on top of the divider? So darkness gives a low voltage, which is what the trigger needs. "
             "Why the ten microfarad capacitor? It passes only the sudden change, so the lamp turns off even while the room stays dark. "
             "What is the trigger level? One third of the supply. And the formula? One point one R C.", "Viva Questions", [
        "Q1. Why LDR on top? → dark = LOW node, and pin 2 triggers on LOW", "Q2. Why the 10 µF? → passes only the change → auto-off in the dark",
        "Q3. 555 trigger level? → below Vcc/3 = 3 V", f"Q4. Monostable time? → T = 1.1 R C = {T_ON:.0f} s",
        "!Q5. What resets the output? → capacitor reaches 2/3 Vcc = 6 V"], size=33)
    v.outro("If this makes your mini project file easier, subscribe, a new build comes out every day. Next up: a mobile charger running from a nine volt battery, "
            "with the real heat and current limits. Find the link on screen.", "9 V Battery Mobile Charger", "7805: heat, current & honest limits")


# ---------- Short
def short(v, out):
    v.free("Turn off the light. This lamp turns on, and after four minutes it turns itself off.", [
        Frame(texts=[T("Light OFF…", 540, 330, 110, "fg", "mm"), T("lamp ON 4 min", 540, 480, 110, "acc", "mm")],
              image=(cimg(out, label=False), 20, 760, 1040))])
    v.focus("The L D R goes dark. The capacitor sends only that sudden drop to the five five five. The timer lights the lamp, and switches it off when its capacitor reaches six volts.",
            None, [(cimg(out, "ldr", zoom=True, label=False), "!LDR goes dark"), (cimg(out, "cap", zoom=True, label=False), "!10 µF: the drop only"),
                   (cimg(out, "t555", zoom=True, label=False), "!555 fires"), (cimg(out, "ct", zoom=True, label=False, mode="off"), "!6 V → OFF")], size=52)
    v.free("One point one times one mega ohm times two twenty microfarads. Full video and free PDF on the channel. Now, turn off the light…", [
        Frame(texts=[T("T = 1.1 R C", 540, 600, 120, "acc", "mm"), T("1.1 × 1 MΩ × 220 µF", 540, 780, 76, "fg", "mm"),
                     T("= 242 s ≈ 4 min", 540, 940, 100, "acc", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "Aim"), ("p", "To build a night lamp that switches ON when the room light is turned off and switches itself OFF after a set time (≈ 4 min), "
                            "using an LDR, an NE555 monostable and white LEDs, without any microcontroller."),
        ("h", "Components"), ("bullets", ["LDR (≈ 2 kΩ in room light, ≈ 1 MΩ in dark) + 10 kΩ resistor", "NE555 timer IC; 1 MΩ + 220 µF timing pair",
                                         "10 µF coupling capacitor, 100 kΩ pull-up, 1N4148 clamp diode", "3 white LEDs, each with 220 Ω",
                                         "9 V supply (adaptor preferred; see precautions)"]),
        ("h", "Working"), ("p", "The LDR sits on top of a divider with 10 kΩ, so the node voltage V = 9 × 10k / (10k + R<sub>LDR</sub>) is 7.5 V in room light and ≈ 0.09 V in the dark. "
                                "The node is <b>capacitor-coupled</b> to pin 2 (TRIG), which a 100 kΩ pull-up holds at 9 V. A sudden fall of ≈ 7.4 V at the node passes through "
                                "the 10 µF capacitor and drags pin 2 down to ≈ 1.6 V, below V<sub>CC</sub>/3 = 3 V, so the 555 monostable fires. Its output goes HIGH and lights the LEDs, "
                                "while the 220 µF capacitor charges through 1 MΩ. At 2/3 V<sub>CC</sub> = 6 V the output returns LOW and the lamp switches off. Pin 2 has already "
                                "recovered (τ = 100 kΩ × 10 µF = 1 s), so the lamp stays off although the room is still dark: that is the auto-off. "
                                "The 1N4148 stops pin 2 rising above 9 V when the light is turned on again."),
        ("h", "Circuit Diagram"), ("image", cimg(out, light=True), 170, None),
        ("table", "Room light vs trigger (sample values)", ["Before switch-off", "LDR", "Node (V)", "Pin 2 dips to (V)", "Lamp"], ROWS, None,
         f"LDR dark value taken as 1 MΩ. Trigger needs pin 2 < 3 V, i.e. room-light LDR below ≈ {R_MAX / 1e3:.1f} kΩ. Real LDRs vary; measure yours with a multimeter."),
        ("table", "Choosing the ON time (T = 1.1 R C)", ["R", "C", "T (s)", "T (min)"], TROWS, None, "Electrolytic capacitors are typically ±20 %; trim with R if you need an exact time."),
        ("h", "Graph"), ("image", graph(out, light=True), 165),
        ("h", "Calculations"), ("bullets", [f"Node: room 9 × 10/12 = {node(R_LIGHT):.2f} V; dark 9 × 10/1010 = {node(R_DARK):.3f} V",
                                           f"Pin 2 dip: 9 − ({node(R_LIGHT):.2f} − {node(R_DARK):.2f}) = {V_PIN2:.2f} V < 3 V → triggers",
                                           f"ON time: T = 1.1 × 1 MΩ × 220 µF = {T_ON:.0f} s (exact RC·ln3 = {T_EXACT:.1f} s)",
                                           f"LED current: (9 − 1.7 − 3.0) / 220 = {I_LED * 1e3:.1f} mA each, {I_LAMP * 1e3:.0f} mA total (555 limit 200 mA)",
                                           f"Energy: all night 8 h × {I_LAMP * 1e3:.0f} mA = {MAH_NIGHT:.0f} mAh (≈ a whole 9 V battery of ≈ 500 mAh); one 4-min glow = {MAH_TIMER:.1f} mAh"]),
        ("h", "Precautions"), ("bullets", ["Point the LDR away from the LEDs, or the lamp re-triggers itself every time it switches off.",
                                          "Use the capacitor coupling; LDR directly on pin 2 keeps the lamp ON for the whole dark period.",
                                          "Tie RESET (pin 4) to +9 V and decouple pin 5 with 10 nF to ground.",
                                          "Observe electrolytic polarity (+ towards pin 6/7 for the 220 µF).",
                                          "A bipolar NE555 draws a few mA continuously; for battery use pick a CMOS TLC555/7555 or use a 9 V adaptor."]),
        ("h", "Viva Questions"), ("qa", [("Why is the LDR placed on top of the divider?", "So darkness gives a LOW node voltage, which the active-low trigger needs."),
                                        ("Why is the 10 µF coupling capacitor used?", "It passes only the sudden change, so the lamp turns off after T even if the room stays dark."),
                                        ("At what voltage does the 555 trigger and reset?", "Triggers below Vcc/3 (3 V); output ends when the capacitor reaches 2/3 Vcc (6 V)."),
                                        ("Where does 1.1 in T = 1.1RC come from?", "Charging from 0 to 2/3 Vcc takes RC·ln 3 = 1.0986 RC."),
                                        ("How can you double the ON time?", "Double R or C, e.g. 1 MΩ with 470 µF gives ≈ 517 s.")]),
    ]
