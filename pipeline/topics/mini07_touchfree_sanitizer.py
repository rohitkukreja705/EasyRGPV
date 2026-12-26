"""Mini Project 07: Touch-free hand sanitizer (IR LED + photodiode + LM358 comparator + edge-triggered 555 one-shot + relay pump)."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Mini07_Touchfree_Sanitizer",
    tag="MINI PROJECTS  •  07  •  TOUCH-FREE SANITIZER",
    stag="MINI PROJECT • 07",
    pdf_title="Mini Project 07: Touch-Free Hand Sanitizer (IR + 555 + Relay Pump)",
    pdf_sub="EasyRGPV • Mini Projects • Theory notes",
)

# ---------- data (simple model: reflected IR adds K/d² to an ambient photodiode current)
VCC, VF_IR, R_IR = 12.0, 1.2, 680
I_IR = (VCC - VF_IR) / R_IR                     # 15.9 mA through the IR LED
P_RIR = I_IR ** 2 * R_IR                        # 0.17 W → 1/4 W resistor is enough
RL, I_AMB, K = 100e3, 5e-6, 625e-6             # 100 kΩ load, 5 µA ambient, K in A·cm²
V_REF = 10.5                                    # preset on the − input
R_T, C_T = 100e3, 10e-6
T_ON = 1.1 * R_T * C_T                          # 1.1 s spray
C_K, R_PU = 10e-9, 10e3
TAU_TRIG = C_K * R_PU                           # 0.1 ms trigger pulse
V_SWING = VCC - 1.5                             # LM358 output high ≈ Vcc − 1.5 V
V_PIN2 = VCC - V_SWING                          # pin 2 dips to ≈ 1.5 V
V_TRIG_TH = VCC / 3                             # 555 triggers below 4 V
R_COIL = 400; I_COIL = VCC / R_COIL             # 30 mA, well inside the 555's 200 mA


def i_pd(d): return I_AMB + (0 if d is None else K / d ** 2)
def v_node(d): return max(0.0, VCC - RL * i_pd(d))


I_NEED = (VCC - V_REF) / RL                     # 15 µA
D_MAX = (K / (I_NEED - I_AMB)) ** 0.5           # ≈ 7.9 cm detection range
CASES = [("No hand", None), ("15 cm", 15), ("10 cm", 10), ("7 cm", 7), ("5 cm", 5), ("3 cm", 3)]
ROWS = [[n, f"{i_pd(d) * 1e6:.1f}", f"{v_node(d):.2f}", "1.1 s spray" if v_node(d) < V_REF else "off"] for n, d in CASES]


def selfcheck():
    assert abs(I_IR - 15.88e-3) < 0.05e-3 and P_RIR < 0.25
    assert abs(T_ON - 1.1) < 1e-9 and TAU_TRIG < T_ON / 1000
    assert V_PIN2 < V_TRIG_TH                      # the edge really triggers the 555
    assert abs(I_NEED - 15e-6) < 1e-12 and 7.8 < D_MAX < 8.0
    assert [r[3] for r in ROWS] == ["off", "off", "off", "1.1 s spray", "1.1 s spray", "1.1 s spray"]
    assert I_COIL < 0.2


# ---------- circuit
SPOTS = {"led": (90, 245, 70), "pd": (200, 320, 70), "rl": (200, 130, 55), "ref": (280, 330, 75), "cmp": (405, 270, 95),
         "cap": (520, 270, 50), "pull": (580, 155, 55), "t555": (735, 270, 115), "rc": (880, 205, 70),
         "relay": (900, 390, 70), "diode": (870, 385, 45), "pump": (1030, 300, 95)}


def draw(sc, hand=True, label=True):
    on = hand
    sc.wire((60, 60), (1030, 60), color="red"); sc.text(60, 40, "+12 V", 15, "red")
    # IR LED
    sc.resistor_v(90, 60, 170, "680 Ω", side="l"); sc.led((90, 190), (90, 300), "acc", on=True); sc.wire((90, 170), (90, 190))
    sc.wire((90, 300), (90, 330)); sc.gnd(90, 330); sc.text(60, 245, "IR", 14, "acc", "rm")
    if on:
        sc.text(90, 395, "hand", 14, "grn", "mm", "Bold")
        for j in (0, 1): sc.arrow((128, 262 + j * 22), (170, 300 + j * 22), "grn")
    # photodiode (reverse biased, light current pulls the node down)
    sc.resistor_v(200, 60, 200, "100 kΩ", side="l"); sc.wire((200, 200), (200, 260)); sc.dot(200, 235)
    sc.diode((200, 380), (200, 260), "meter"); sc.wire((200, 380), (200, 400)); sc.gnd(200, 400); sc.text(222, 320, "PD", 13, "meter")
    # comparator with reference
    yt, yb, (xo, yo) = sc.opamp(330, 200, 340, "LM358", plus_top=True)
    sc.hop(200, 330, yt, 280)
    sc.wire((280, 60), (280, 90)); sc.resistor_v(280, 90, 200, "10 kΩ"); sc.wire((280, 200), (280, yb)); sc.dot(280, yb); sc.wire((280, yb), (330, yb))
    sc.resistor_v(280, yb + 15, 440, "preset", side="r"); sc.wire((280, yb), (280, yb + 15)); sc.gnd(280, 440)
    sc.arrow((250, 410), (272, 380), "acc"); sc.text(300, 470, f"V_ref = {V_REF} V", 12, "mut")
    # edge coupling → 555 one-shot
    sc.capacitor_h(xo, 560, yo, "10 nF"); sc.wire((560, yo), (620, yo)); sc.dot(580, yo)
    sc.resistor_v(580, 60, 250, "10 kΩ", side="l"); sc.wire((580, 250), (580, yo))
    pins = sc.ic(650, 150, 170, 240, "NE555", pins_l=[("TRIG", 120)], pins_r=[("THR/DIS", 60), ("OUT", 170)])
    sc.text(735, 300, "one-shot", 12, "mut", "mm")
    sc.wire((735, 60), (735, 150)); sc.wire((735, 390), (735, 420)); sc.gnd(735, 420)
    tx, ty = pins["THR/DIS"]; sc.wire((tx, ty), (880, ty)); sc.dot(880, ty)
    sc.resistor_v(880, 60, 200, "100 kΩ"); sc.wire((880, 200), (880, ty)); sc.capacitor_v(880, ty, 270, "10 µF"); sc.gnd(880, 270)
    ox, oy = pins["OUT"]; sc.wire((ox, oy), (900, oy), (900, 330)); sc.dot(870, oy)
    sc.relay(900, 330, 450, 1030, on=on); sc.wire((900, 450), (900, 470)); sc.gnd(900, 470)
    sc.wire((900, 450), (870, 450)); sc.diode((870, 450), (870, oy))
    # pump circuit through the relay contact
    sc.wire((1030, 60), (1030, 230)); sc.meter(1030, 260, "M"); sc.wire((1030, 290), (1030, 340))
    sc.switch_v(1030, 340, 440, closed=on); sc.wire((1030, 440), (1030, 470)); sc.gnd(1030, 470)
    sc.text(1010, 312, "Pump", 14, "acc" if on else "fg", "rm")
    if label:
        sc.text(30, 530, ("Hand → PD node < 10.5 V → 555 fires → pump ON for 1.1 s" if on else "No hand → node ≈ 11.5 V → pump OFF"),
                17, "acc" if on else "meter")


def cimg(out, hl=None, zoom=False, light=False, label=True, hand=True):
    tag = f"{hl}_{int(zoom)}_{int(light)}_{int(label)}_{int(hand)}"
    return schem.render(draw, f"{out}/circ_{tag}.png", SPOTS, hl=hl, zoom=zoom, light=light, label=label, hand=hand)


def graph(out, light=False, size=(11, 5)):
    p = MPL_LIGHT if light else MPL_DARK
    d = np.linspace(2, 20, 300); vn = [v_node(x) for x in d]
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    ax.plot(d, vn, color=p["line"], lw=3, label="Photodiode node voltage")
    ax.axhline(V_REF, color=p["acc"], lw=2, ls="--", label=f"V_ref = {V_REF} V")
    ax.axvline(D_MAX, color=p["red"], lw=1.5, ls=":")
    ax.fill_between(d, 0, 12, where=d < D_MAX, color=p["red"], alpha=0.12)
    ax.text(4.1, 1.5, f"hand closer than\n≈ {D_MAX:.0f} cm → spray", color=p["red"], fontsize=13)
    ax.set_xlabel("Hand distance from sensor (cm)"); ax.set_ylabel("Node voltage (V)"); ax.set_ylim(0, 12.5)
    ax.legend(facecolor=p["bg"], labelcolor=p["fg"], edgecolor=p["fg"], loc="lower right")
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


# ---------- long video
def long(v, out):
    v.free("Put your hand under it, and you get one short spray, exactly one point one seconds, then it stops even if you keep your hand there. "
           "No touch, no code. By the end you will know how it sees your hand, how it times the spray, and the viva answers.", [
        Frame(texts=[T("Hand → spray", 70, 200, 76, "acc")], image=(cimg(out), 820, 320, 1060)),
        Frame(texts=[T("exactly 1.1 s", 70, 200, 80, "fg"), T("no touch • no code", 70, 320, 54, "mut")],
              image=(cimg(out, hand=False), 820, 320, 1060), weight=1.4)])
    v.focus(f"The infrared L E D shines all the time, with about sixteen milliamperes through the six eighty ohm resistor. You cannot see it, but a phone camera can. "
            f"When your hand comes close, it reflects that infrared light onto the photodiode next to it.", "Seeing the Hand", [
        (cimg(out, "led", hand=False), f"!IR LED: I = (12 − 1.2) / 680 Ω = {I_IR * 1e3:.1f} mA"),
        (cimg(out, "led"), "Hand reflects the invisible IR light back"),
        (cimg(out, "pd"), "!Photodiode (reverse biased): more light → more current")])
    v.focus(f"The photodiode and the hundred kilo ohm resistor form a divider. With no hand, only five microamperes flow, so the node sits at eleven and a half volts. "
            f"A hand at five centimetres pushes thirty microamperes, and the node falls to nine volts.", "Light → Voltage", [
        (cimg(out, "rl", hand=False), f"No hand: 12 − 100 kΩ × 5 µA = {v_node(None):.1f} V"),
        (cimg(out, "rl"), f"!Hand at 5 cm: 12 − 100 kΩ × 30 µA = {v_node(5):.1f} V")])
    v.focus("The L M three five eight compares that node with a reference of ten and a half volts set by the preset. "
            "When the node drops below the reference, the output falls from high to low. That falling edge passes through the ten nanofarad capacitor "
            "as a short negative spike on the five five five trigger pin.", "Comparator + Edge", [
        (cimg(out, "ref"), f"!Preset sets V_ref = {V_REF} V on the − input"),
        (cimg(out, "cmp"), "Node < V_ref → LM358 output goes LOW"),
        (cimg(out, "cap"), f"!10 nF + 10 kΩ → 0.1 ms spike: pin 2 dips to ≈ {V_PIN2:.1f} V (< 4 V)")])
    v.focus("The five five five is wired as a one shot. The spike fires it, and its output stays high for one point one times R times C, "
            "that is one point one seconds. The relay clicks, the pump runs, and then it stops on its own. Keeping your hand there does not give a second spike.",
            "555 One-Shot → Pump", [
        (cimg(out, "t555"), "!NE555 monostable: fires on a falling edge at pin 2"),
        (cimg(out, "rc"), f"T = 1.1 × 100 kΩ × 10 µF = {T_ON:.1f} s"),
        (cimg(out, "relay"), f"Relay coil 12 V / 400 Ω = {I_COIL * 1e3:.0f} mA, straight from the 555"),
        (cimg(out, "pump"), "!Relay contact runs the 12 V pump"), (cimg(out, "diode"), "1N4007 flyback diode across the coil")])
    v.reveal("Components. An infrared L E D and a photodiode, an L M three five eight, an N E five five five timer, a twelve volt relay with a one N four zero zero seven, "
             "a small twelve volt pump, and a handful of resistors and capacitors.", "Components (≈ ₹350 with pump)", [
        "IR LED + IR photodiode (side by side, with a black divider)", "LM358 comparator • 10 kΩ preset",
        "!NE555 timer (monostable)", "12 V relay (≈400 Ω) • 1N4007 diode", "12 V mini pump + tube + nozzle",
        "R: 680 Ω, 100 kΩ ×2, 10 kΩ ×2  •  C: 10 nF, 10 µF"], size=34)
    v.table(f"Sample values from a simple model, where reflected light grows as one over distance squared. The node must fall below ten and a half volts. "
            f"At ten centimetres it stays above, so no spray. At seven centimetres and closer, it sprays. The range works out to about eight centimetres.",
            "Hand Distance vs Pump (sample values)", ["Hand", "I_PD (µA)", "Node (V)", "Pump"], ROWS,
            foot=f"Spray when I_PD > (12 − 10.5) V / 100 kΩ = {I_NEED * 1e6:.0f} µA  →  range ≈ {D_MAX:.1f} cm")
    v.image("The blue curve is the node voltage. Far away it stays near eleven and a half volts. As the hand comes closer than about eight centimetres, "
            "the curve drops under the yellow reference line, and that is where the spray starts. Turn the preset to change this range.",
            "Closer hand → lower voltage", graph(out), box=(140, 210, 1640))
    v.reveal(f"The calculation. The node falls below the reference when the photodiode current is more than one point five volts over a hundred kilo ohms, "
             f"fifteen microamperes. Ambient light gives five, so the hand must add ten, which happens within about eight centimetres. "
             f"The spray lasts one point one times a hundred kilo ohms times ten microfarads, one point one seconds.", "Calculation", [
        f"I_needed = (12 − 10.5) V / 100 kΩ = {I_NEED * 1e6:.0f} µA", f"Hand must add {I_NEED * 1e6 - 5:.0f} µA → d = √(625 / 10) ≈ {D_MAX:.1f} cm",
        f"Spray time T = 1.1 R C = 1.1 × 100 kΩ × 10 µF = {T_ON:.1f} s", f"Trigger spike τ = 10 nF × 10 kΩ = {TAU_TRIG * 1e3:.1f} ms  (much shorter than T ✓)",
        "!Dose = pump flow × T: measure your flow with a cup for 10 s"], size=33)
    v.reveal("Common mistakes. Sunlight is full of infrared, so shade the sensor in a black tube. With no barrier between the L E D and photodiode, the light leaks "
             "straight across. Connecting the comparator directly to pin two keeps the pump running as long as the hand stays. And never run the pump straight from "
             "the five five five: use the relay.", "Common Mistakes", [
        "!Sunlight = lots of IR → false sprays: shade the sensor", "No black barrier between LED and PD → always triggered",
        "Comparator wired straight to pin 2 → pump runs while hand stays", "Pump straight on the 555 → too much current: use the relay",
        "!No flyback diode → spike damages the 555"], size=33)
    v.reveal("Viva questions. Why infrared? It is invisible and less affected by room lights. Why a comparator? It turns a slowly changing voltage into a clean high or low. "
             "Why the ten nanofarad capacitor? It sends only the edge, so you get one fixed dose. What is the formula for the monostable? One point one R C.",
             "Viva Questions", [
        "Q1. Why IR? → invisible, less affected by room light", "Q2. Why a comparator? → analog voltage → clean HIGH / LOW",
        "Q3. Why the 10 nF capacitor? → passes only the edge → one dose per hand", f"Q4. Monostable time? → T = 1.1 R C = {T_ON:.1f} s",
        "!Q5. Photodiode bias? → reverse biased: current rises with light"], size=33)
    v.outro("If this helped you build a working mini project, subscribe for a new one every day. Next up: a night lamp that switches on when it gets dark "
            "and turns itself off after a set time. The link is on screen.", "Auto-Off Night Lamp", "LDR + 555: dark → ON, timer → OFF")


# ---------- Short
def short(v, out):
    v.free("Keep your hand there as long as you want. It sprays for one point one seconds, and stops.", [
        Frame(texts=[T("Hand stays…", 540, 330, 110, "fg", "mm"), T("spray: 1.1 s", 540, 480, 130, "acc", "mm")],
              image=(cimg(out, label=False), 20, 760, 1040))])
    v.focus("The hand reflects infrared onto the photodiode. The comparator flips. A tiny capacitor sends just the edge. The five five five runs the pump for one point one seconds.",
            None, [(cimg(out, "pd", zoom=True, label=False), "!Hand reflects IR"), (cimg(out, "cmp", zoom=True, label=False), "!Comparator flips"),
                   (cimg(out, "cap", zoom=True, label=False), "!10 nF: edge only"), (cimg(out, "t555", zoom=True, label=False), "!555: 1.1 s, then OFF")], size=52)
    v.free("One point one times a hundred kilo ohms times ten microfarads. Full video and free PDF on the channel. Keep your hand there…", [
        Frame(texts=[T("T = 1.1 R C", 540, 600, 120, "acc", "mm"), T("1.1 × 100 kΩ × 10 µF", 540, 780, 76, "fg", "mm"),
                     T("= 1.1 s", 540, 940, 110, "acc", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "Aim"), ("p", "To build a touch-free hand sanitizer dispenser that gives one fixed-time spray when a hand comes near an IR sensor, "
                            "using an LM358 comparator, an NE555 monostable and a relay-driven pump."),
        ("h", "Components"), ("bullets", ["IR LED with 680 Ω resistor, IR photodiode with 100 kΩ load", "LM358 op-amp as comparator, 10 kΩ + 10 kΩ preset reference",
                                         "NE555 timer, 100 kΩ, 10 µF (timing), 10 nF + 10 kΩ (edge trigger)", "12 V relay (≈400 Ω coil), 1N4007 diode",
                                         "12 V mini pump, tube and nozzle, 12 V DC supply"]),
        ("h", "Working"), ("p", "The IR LED shines continuously. A hand reflects IR onto the reverse-biased photodiode, whose current rises with light. "
                                "The photodiode and 100 kΩ resistor form a divider, so the node voltage V = 12 − I<sub>PD</sub> × 100 kΩ falls as the hand comes closer. "
                                "The LM358 compares it with V<sub>ref</sub> = 10.5 V: below the reference its output switches HIGH → LOW. The 10 nF capacitor and 10 kΩ "
                                "pull-up turn this edge into a 0.1 ms negative spike at pin 2 of the 555, which is wired as a <b>monostable</b>. The output goes HIGH for "
                                "T = 1.1 RC and energises the relay; its contact runs the pump. Because only the edge is passed, one hand gives one dose."),
        ("h", "Circuit Diagram"), ("image", cimg(out, light=True), 170, None),
        ("table", "Hand distance vs Pump (sample values, simple model)", ["Hand", "I_PD (µA)", "Node (V)", "Pump"], ROWS, None,
         "Model: I_PD = 5 µA ambient + 625 µA·cm² / d². Real values depend on the LED, photodiode, shielding and skin colour; set the range with the preset."),
        ("h", "Graph"), ("image", graph(out, light=True), 165),
        ("h", "Calculations"), ("bullets", [f"IR LED: I = (12 − 1.2) / 680 = {I_IR * 1e3:.1f} mA; P = I²R = {P_RIR:.2f} W (1/4 W resistor OK)",
                                           f"Threshold: I_PD > (12 − 10.5) / 100 kΩ = {I_NEED * 1e6:.0f} µA → range ≈ √(625/10) = {D_MAX:.1f} cm",
                                           f"Trigger: pin 2 dips to ≈ 12 − 10.5 = {V_PIN2:.1f} V, below Vcc/3 = {V_TRIG_TH:.0f} V; pulse τ = {TAU_TRIG * 1e3:.1f} ms",
                                           f"Spray time: T = 1.1 × 100 kΩ × 10 µF = {T_ON:.1f} s",
                                           f"Relay coil: 12 V / 400 Ω = {I_COIL * 1e3:.0f} mA (555 output can supply up to 200 mA)",
                                           "Dose (mL) = pump flow (mL/s, measured with your nozzle) × T"]),
        ("h", "Precautions"), ("bullets", ["Shade the sensor from sunlight; put a black barrier between the IR LED and photodiode.",
                                          "Use the capacitor-coupled trigger; a direct connection keeps the pump on while the hand stays.",
                                          "Tie 555 RESET (pin 4) to +12 V and decouple pin 5 with 10 nF to ground.",
                                          "Fit the 1N4007 across the relay coil; keep liquid away from the circuit board.",
                                          "Use a pump and tube rated for alcohol-based sanitizer."]),
        ("h", "Viva Questions"), ("qa", [("Why is IR used?", "It is invisible and much less affected by normal room lighting."),
                                        ("Why is the photodiode reverse biased?", "Its reverse current is proportional to light falling on it."),
                                        ("What does the comparator do?", "Converts the slowly changing node voltage into a clean HIGH/LOW signal."),
                                        ("Why use a 10 nF coupling capacitor?", "It passes only the falling edge, so the 555 gives one fixed-time pulse per hand."),
                                        ("Formula for 555 monostable time?", f"T = 1.1 R C; with 100 kΩ and 10 µF, T = {T_ON:.1f} s.")]),
    ]
