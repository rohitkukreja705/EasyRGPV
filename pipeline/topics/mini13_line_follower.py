"""Mini Project 13: Line-follower robot without code (2 IR reflective sensors + 2 TIP122 Darlington drivers + 2 BO motors)."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Mini13_Line_Follower",
    tag="MINI PROJECTS  •  13  •  LINE FOLLOWER (NO CODE)",
    stag="MINI PROJECT • 13",
    pdf_title="Mini Project 13: Line-Follower Robot without Code (2 IR Sensors + 2 Transistors + 2 Motors)",
    pdf_sub="EasyRGPV • Mini Projects • Theory notes",
)

# ---------- data
VCC, VBE_D, VF_IR = 6.0, 1.4, 1.2         # 4 × AA; TIP122 (Darlington) base-emitter ≈ 1.4 V; IR LED forward drop
R_IR, R_E, R_B = 220, 10e3, 1e3           # IR LED resistor, phototransistor load, TIP122 base resistor
BETA_D = 1000                             # TIP122 hFE ≥ 1000
I_MOTOR = 0.15                            # typical 6 V BO motor running current (check yours)
I_IR = (VCC - VF_IR) / R_IR
I_WHITE, I_BLACK = 0.5e-3, 0.02e-3        # sample phototransistor currents over white floor / black tape


def node(i_ph):
    """phototransistor = current source into R_E, with the TIP122 base path (via R_B) in parallel above 1.4 V"""
    v = i_ph * R_E
    if v <= VBE_D: return v, 0.0
    v = (i_ph + VBE_D / R_B) / (1 / R_E + 1 / R_B)
    return v, (v - VBE_D) / R_B


def motor_on(i_ph): return BETA_D * node(i_ph)[1] >= I_MOTOR


I_TH = VBE_D / R_E                        # photocurrent where the base just starts to conduct
V_W, IB_W = node(I_WHITE); V_B, _ = node(I_BLACK)
IC_MAX_W = BETA_D * IB_W
I_ON = next(i for i in np.linspace(0, 1e-3, 100001) if motor_on(i))   # photocurrent for a full-speed motor
CASES = [("On the line (centred)", "white", "white", "Forward"), ("Drifted right", "BLACK", "white", "Turns left"),
         ("Drifted left", "white", "BLACK", "Turns right"), ("Cross line / finish", "BLACK", "BLACK", "Stops")]
def run(s): return "ON" if motor_on(I_WHITE if s == "white" else I_BLACK) else "OFF"
ROWS = [[p, l, r, run(l), run(r), m] for p, l, r, m in CASES]
PROWS = [[n, f"{i * 1e3:.2f} mA", f"{node(i)[0]:.2f} V", f"{node(i)[1] * 1e3:.2f} mA", "full speed" if motor_on(i) else ("slow" if node(i)[1] > 0 else "OFF")]
         for n, i in [("Black tape", I_BLACK), ("Grey / dusty", 0.15e-3), ("Edge of line", 0.25e-3), ("White floor", I_WHITE)]]


def selfcheck():
    assert abs(I_IR - 0.0218) < 1e-4
    assert abs(I_TH - 0.14e-3) < 1e-9 and V_B < VBE_D               # black: base below 1.4 V → motor OFF
    assert 1.7 < V_W < 1.75 and 0.32e-3 < IB_W < 0.33e-3
    assert IC_MAX_W > 2 * I_MOTOR                                   # white: TIP122 can pass > 2× the motor current
    assert [r[3] for r in ROWS] == ["ON", "OFF", "ON", "OFF"] and [r[4] for r in ROWS] == ["ON", "ON", "OFF", "OFF"]
    assert 0.30e-3 < I_ON < 0.31e-3


# ---------- circuit (two identical channels; left sensor drives the left motor)
SPOTS = {"ir": (60, 200, 60), "photo": (170, 150, 65), "floor": (100, 295, 55), "re": (185, 330, 60), "rb": (240, 250, 50),
         "tip": (315, 250, 75), "motor": (345, 120, 65), "diode": (420, 120, 50), "rmotor": (885, 120, 65), "rfloor": (640, 295, 55)}


def channel(sc, ox, surface, name):
    white = surface == "white"; on = white
    sc.resistor_v(ox + 40, 60, 160, None); sc.text(ox + 52, 84, "220 Ω", 11, "fg"); sc.led((ox + 40, 160), (ox + 40, 230), on=True); sc.wire((ox + 40, 230), (ox + 40, 420)); sc.gnd(ox + 40, 420)
    sc.wire((ox + 165, 60), (ox + 165, 80)); c, e = sc.npn(ox + 130, 150, ""); sc.text(ox + 182, 100, "IR photo-", 12, "mut"); sc.text(ox + 182, 118, "transistor", 12, "mut")
    fl = (235, 235, 235) if white else (15, 15, 15)
    sc.d.rectangle([*sc.P(ox + 60, 280), *sc.P(ox + 140, 310)], fill=fl, outline=sc.c("mut"))
    sc.text(ox + 100, 330, "white floor" if white else "BLACK line", 12, "fg" if white else "red", "mt")
    sc.arrow((ox + 60, 235), (ox + 85, 278), "red")
    sc.arrow((ox + 115, 278), (ox + 135, 175), "red" if white else "mut")
    sc.wire(e, (ox + 165, 250)); sc.dot(ox + 165, 250); sc.resistor_v(ox + 165, 250, 400, "10 kΩ"); sc.gnd(ox + 165, 400)
    sc.resistor_h(ox + 190, ox + 270, 250, "1 kΩ"); sc.wire((ox + 165, 250), (ox + 190, 250)); sc.wire((ox + 270, 250), (ox + 290, 250))
    c2, e2 = sc.npn(ox + 290, 250, "TIP122"); sc.wire(e2, (ox + 325, 420)); sc.gnd(ox + 325, 420)
    sc.motor_v(ox + 325, 60, c2[1], on=on, label=""); sc.text(ox + 345, 222, f"{name} motor", 13, "acc" if on else "mut", "lm")
    sc.wire(c2, (ox + 325, 180)); sc.wire((ox + 325, 175), (ox + 420, 175)); sc.diode((ox + 420, 175), (ox + 420, 60)); sc.dot(ox + 420, 60); sc.dot(ox + 325, 175)
    sc.text(ox + 432, 118, "1N4007", 11, "mut")
    v = node(I_WHITE if white else I_BLACK)[0]
    sc.text(ox + 175, 232, f"{v:.2f} V", 12, "acc" if on else "meter", "lb")
    sc.text(ox + 230, 470, f"{name.upper()}: {'ON' if on else 'OFF'}", 20, "acc" if on else "red", "mm", "Bold")


def draw(sc, left="white", right="white", label=True):
    sc.wire((20, 60), (1080, 60), color="red"); sc.text(20, 40, "+6 V (4 × AA)", 15, "red")
    channel(sc, 20, left, "Left"); channel(sc, 560, right, "Right")
    sc.wire((545, 75), (545, 500), color="mut")
    if label:
        msg = {("white", "white"): "Both sensors on white → both motors ON → straight ahead",
               ("BLACK", "white"): "Left sensor on the black line → left motor stops → robot turns LEFT back onto the line",
               ("white", "BLACK"): "Right sensor on the line → right motor stops → robot turns RIGHT",
               ("BLACK", "BLACK"): "Both on black (cross line / finish) → both motors stop"}[(left, right)]
        sc.text(30, 535, msg, 17, "acc")


def cimg(out, hl=None, zoom=False, light=False, label=True, left="white", right="white"):
    tag = f"{hl}_{int(zoom)}_{int(light)}_{int(label)}_{left}_{right}"
    return schem.render(draw, f"{out}/circ_{tag}.png", SPOTS, hl=hl, zoom=zoom, light=light, label=label, left=left, right=right)


def graph(out, light=False, size=(11, 5)):
    p = MPL_LIGHT if light else MPL_DARK
    i = np.linspace(0, 0.7e-3, 400); ic = np.array([min(BETA_D * node(x)[1], 0.5) for x in i])
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    ax.plot(i * 1e3, ic * 1e3, color=p["acc"], lw=3, label="TIP122 current it can pass (mA)")
    ax.axhline(I_MOTOR * 1e3, color=p["red"], lw=2, ls="--", label="motor needs ≈ 150 mA")
    for x, t in ((I_BLACK, "black"), (I_TH, "turn-on 0.14"), (I_WHITE, "white")):
        ax.axvline(x * 1e3, color=p["fg"], ls=":", lw=1.4); ax.text(x * 1e3 + 0.008, 470, t, color=p["fg"], fontsize=12)
    ax.set_ylim(0, 520); ax.set_xlabel("Phototransistor current (mA)"); ax.set_ylabel("Motor current available (mA)")
    ax.legend(facecolor=p["bg"], labelcolor=p["fg"], edgecolor=p["fg"], loc="center right", fontsize=11)
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


# ---------- long video
def long(v, out):
    v.free("This robot follows a black line on the floor, and there is no Arduino and not a single line of code inside it. Just two I R sensors and two transistors. "
           "By the end you will know exactly why it steers itself, with the numbers, a truth table and the viva answers.", [
        Frame(texts=[T("Follows the line", 70, 200, 64, "acc"), T("ZERO code", 70, 300, 60, "fg")], image=(cimg(out), 820, 320, 1060)),
        Frame(texts=[T("Line under LEFT sensor", 70, 200, 52, "red"), T("→ left wheel stops", 70, 290, 52, "fg")],
              image=(cimg(out, left="BLACK"), 820, 320, 1060), weight=1.3)])
    v.focus("Each sensor is an infrared L E D and a phototransistor side by side, looking down. White floor reflects the infrared light back, so the phototransistor conducts. "
            "Black tape absorbs it, so almost no current flows.", "The IR Sensor", [
        (cimg(out, "ir"), f"!IR LED: (6 − 1.2) / 220 Ω = {I_IR * 1e3:.1f} mA, always on"),
        (cimg(out, "floor"), "White reflects IR • black absorbs it"),
        (cimg(out, "photo"), f"!Phototransistor: ≈ {I_WHITE * 1e3:.1f} mA on white, ≈ {I_BLACK * 1e3:.2f} mA on black")])
    v.focus("The phototransistor current flows through a ten kilo ohm resistor. On black, that is only zero point two volts, too low for the T I P one two two, which needs about one point four volts. "
            "On white, the node climbs to about one point seven volts and the T I P one two two switches on.", "Sensor → Driver", [
        (cimg(out, "re", left="BLACK"), f"!Black: 0.02 mA × 10 kΩ = {V_B:.1f} V < 1.4 V → OFF"),
        (cimg(out, "rb"), f"White: node ≈ {V_W:.2f} V → {IB_W * 1e3:.2f} mA into the base"),
        (cimg(out, "tip"), f"!TIP122 Darlington, gain ≥ 1000 → can pass {IC_MAX_W:.2f} A"),
        (cimg(out, "motor"), "Motor ON • 1N4007 kills the motor's switch-off spike")])
    v.focus("Now the clever part. Each sensor drives the motor on its own side. If the robot drifts right, the line moves under the left sensor, the left wheel stops, "
            "and the right wheel swings the robot back to the left. The same happens the other way. That feedback is the whole program.", "Why It Steers Itself", [
        (cimg(out, "floor", left="BLACK"), "!Drift right → line under the LEFT sensor"),
        (cimg(out, "motor", left="BLACK"), "Left motor stops, right keeps going"),
        (cimg(out, "rmotor", left="BLACK"), "!Robot pivots left → back on the line"),
        (cimg(out, "rfloor", right="BLACK"), "Drift left → right motor stops → turns right")])
    v.reveal("You need two I R sensor pairs like the T C R T five thousand, two two hundred and twenty ohm and two ten kilo ohm resistors, two one kilo ohm base resistors, "
             "two T I P one two two transistors, two one N four double zero seven diodes, two six volt B O motors with wheels, a castor wheel, a chassis and four double A cells.",
             "Components (≈ ₹400)", [
        "!2 × IR LED + phototransistor (e.g. TCRT5000)", "2 × 220 Ω • 2 × 10 kΩ • 2 × 1 kΩ", "!2 × TIP122 Darlington + 2 × 1N4007",
        "2 × 6 V BO motors + wheels + castor", "Chassis • 4 × AA (6 V) • switch", "Black insulation tape on a white chart/floor"], size=33)
    v.table("The truth table. Centred, both sensors see white and both motors run. Drifted right, the left sensor is on black, so the left motor stops and the robot turns left. "
            "Drifted left, it turns right. On a cross line, both stop.", "Truth Table (sample behaviour)", ["Position", "L sensor", "R sensor", "L motor", "R motor", "Robot"], ROWS,
            foot="Each sensor controls the motor on its OWN side: line under a sensor → that wheel stops", size=27)
    v.image("This graph shows how much current the T I P one two two can pass for each sensor current. Below zero point one four milliamps it is zero, the transistor is off. "
            "It reaches the motor's hundred and fifty milliamps at about zero point three milliamps, well below the white floor value, so white always means full speed.",
            "Sensor Current vs Motor Drive", graph(out), box=(140, 210, 1640))
    v.reveal("The calculation. The base starts conducting when the sensor current times ten kilo ohms reaches one point four volts, that is zero point one four milliamps. "
             "On white, solving the node gives one point seven three volts and zero point three three milliamps of base current. Times a gain of a thousand, that is over twice the motor's current.",
             "Calculation", [
        f"!Threshold: I × 10 kΩ = 1.4 V → I = {I_TH * 1e3:.2f} mA",
        f"White node: (0.5 mA + 1.4 V/1 kΩ) / (1/10k + 1/1k) = {V_W:.2f} V",
        f"Base: ({V_W:.2f} − 1.4) / 1 kΩ = {IB_W * 1e3:.2f} mA",
        f"!× β 1000 = {IC_MAX_W:.2f} A > 0.15 A motor → {IC_MAX_W / I_MOTOR:.1f}× margin",
        f"Black: 0.02 mA × 10 kΩ = {V_B:.1f} V → OFF"], size=31)
    v.reveal("Common mistakes. Swapping the motors makes the robot run away from the line. Mount the sensors about a centimetre above the floor, too high and they see nothing. "
             "Sunlight is full of infrared, so test indoors. Weak cells make it crawl. And a B C five four seven cannot carry the motor current, which is why we use a Darlington.",
             "Common Mistakes", [
        "!Motors swapped L ↔ R → robot runs AWAY from the line", "Sensors too high (> ≈ 1–2 cm) → no reflection → never starts",
        "Sunlight = strong IR → test indoors", "Weak AA cells → slow, misses sharp turns", "!BC547 for the motor → 100 mA max → it burns: use TIP122"], size=31)
    v.reveal("Viva questions. Why does white give more current? It reflects infrared, black absorbs it. Why a Darlington? It has a gain over a thousand, so a small sensor current runs the motor. "
             "Why does each sensor drive its own side? Stopping the wheel on the line's side turns the robot back. Why the diode? To absorb the motor's spike.", "Viva Questions", [
        "Q1. White vs black? → white reflects IR, black absorbs it", "Q2. Why TIP122? → Darlington, β ≥ 1000: 0.33 mA base runs a 0.15 A motor",
        "Q3. Why same-side wiring? → stopping that wheel turns the robot back", f"Q4. Switching point? → I × 10 kΩ = 1.4 V → {I_TH * 1e3:.2f} mA",
        "!Q5. Diode across the motor? → absorbs the back-EMF spike"], size=31)
    v.outro("If you want a robot for your project day that works without coding, subscribe, a new build lands here daily. "
            "Next up: a smart doorbell with an L E D, a buzzer and a ten second timer using a five five five. The link is on screen.", "Smart Doorbell", "555 monostable • 10 s LED + buzzer")


# ---------- Short
def short(v, out):
    v.free("This robot follows a line, with zero lines of code.", [
        Frame(texts=[T("Follows a line", 540, 330, 110, "fg", "mm"), T("ZERO code", 540, 480, 130, "acc", "mm")],
              image=(cimg(out, left="BLACK", label=False), 20, 760, 1040))])
    v.focus("White floor reflects infrared, so the sensor turns its motor on. When the line slides under the left sensor, the left wheel stops and the robot swings back. Feedback is the program.",
            None, [(cimg(out, "floor", zoom=True, label=False), "!White = reflects"),
                   (cimg(out, "tip", zoom=True, label=False), "!Motor ON"),
                   (cimg(out, "floor", zoom=True, label=False, left="BLACK"), "!Line = absorbs"),
                   (cimg(out, "motor", zoom=True, label=False, left="BLACK"), "!That wheel stops")], size=52)
    v.free("Wire each sensor to its own side, or it runs away. Full video and free PDF on the channel, subscribe! And it follows a line with zero code.", [
        Frame(texts=[T("Left sensor →", 540, 600, 90, "fg", "mm"), T("LEFT motor", 540, 780, 130, "acc", "mm"),
                     T("2 transistors", 540, 950, 84, "mut", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "Aim"), ("p", "To build a robot that follows a black line on a white surface using two infrared reflective sensors and two transistor motor drivers, without any microcontroller or code."),
        ("h", "Components"), ("bullets", ["2 × IR reflective sensor (IR LED + phototransistor, e.g. TCRT5000)", "2 × 220 Ω (IR LEDs), 2 × 10 kΩ (sensor load), 2 × 1 kΩ (base)",
                                         "2 × TIP122 NPN Darlington, 2 × 1N4007", "2 × 6 V BO gear motors with wheels, 1 castor wheel, chassis",
                                         "4 × AA cells (6 V) with holder and switch", "Black insulation tape (≈ 18 mm) on white chart paper or a light floor"]),
        ("h", "Working"), ("p", f"Each IR LED is driven at (6 − 1.2) / 220 Ω = {I_IR * 1e3:.1f} mA and shines on the floor. White surfaces reflect infrared, so the phototransistor beside it conducts "
                                "(sample ≈ 0.5 mA); black tape absorbs it (≈ 0.02 mA). The phototransistor current flows into a 10 kΩ resistor; that node feeds the TIP122's base through 1 kΩ. "
                                "A Darlington needs ≈ 1.4 V at the base, so on black (0.2 V) the motor is off and on white the motor runs. "
                                "Each sensor drives the motor on its own side. If the robot drifts right, the line comes under the left sensor, the left wheel stops and the right wheel turns the robot back left; "
                                "the opposite happens when it drifts left. This negative feedback keeps the line between the sensors."),
        ("h", "Circuit Diagram"), ("image", cimg(out, light=True, left="BLACK"), 170, "Both channels; here the left sensor is over the line"),
        ("table", "Truth table", ["Position", "L sensor", "R sensor", "L motor", "R motor", "Robot"], ROWS, None, "Line under a sensor → that side's motor stops."),
        ("table", "Observation table (sample readings)", ["Surface", "Sensor current", "Node voltage", "TIP122 base", "Motor"], PROWS, None,
         "Sample currents; they depend on the sensor, height above the floor and ambient light. Measure the node voltage with a multimeter."),
        ("h", "Graph"), ("image", graph(out, light=True), 165),
        ("h", "Calculations"), ("bullets", [f"Switch-on point: I × 10 kΩ = 1.4 V → I = {I_TH * 1e3:.2f} mA",
                                           f"White: V = (I + 1.4/1 kΩ) / (1/10 kΩ + 1/1 kΩ) = {V_W:.3f} V; I<sub>B</sub> = (V − 1.4)/1 kΩ = {IB_W * 1e3:.3f} mA",
                                           f"TIP122 capability: β × I<sub>B</sub> = 1000 × {IB_W * 1e3:.3f} mA = {IC_MAX_W:.2f} A > {I_MOTOR} A motor ({IC_MAX_W / I_MOTOR:.1f}× margin)",
                                           f"Full-speed point: sensor current ≥ ≈ {I_ON * 1e3:.2f} mA",
                                           f"Black: 0.02 mA × 10 kΩ = {V_B:.2f} V < 1.4 V → motor OFF"]),
        ("h", "Precautions"), ("bullets", ["Each sensor must drive the motor on its own side; swapped motors make the robot leave the line.",
                                          "Mount sensors ≈ 0.5–1 cm above the floor, a little wider apart than the line.",
                                          "Avoid direct sunlight and bright lamps; they contain infrared.", "Fit a 1N4007 across each motor (cathode to +6 V).",
                                          "Do not use a BC547 for the motor (100 mA max); use a TIP122 or similar.", "Use fresh cells; at low voltage the robot overshoots on curves."]),
        ("h", "Viva Questions"), ("qa", [("Why does the sensor give more current on white?", "White reflects infrared light back to the phototransistor; black absorbs it."),
                                        ("Why is a Darlington (TIP122) used?", "Its gain (≥ 1000) lets a sub-milliampere sensor current switch a 0.15 A motor."),
                                        ("Why does each sensor control the motor on its own side?", "Stopping the wheel on the side of the line turns the robot back toward it."),
                                        ("What sets the switching point?", f"The 10 kΩ load and the 1.4 V base voltage: I = 1.4 V / 10 kΩ = {I_TH * 1e3:.2f} mA."),
                                        ("Why the 1N4007 across each motor?", "It absorbs the back-EMF spike when the transistor turns the motor off."),
                                        ("What does the robot do when both sensors see black?", "Both motors stop, e.g. at a cross line or the finish strip.")]),
    ]
