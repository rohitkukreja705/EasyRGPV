"""Minor Project 03: Ultrasonic smart dustbin — HC-SR04 (10 µs TRIG, 8 × 40 kHz burst, ECHO width) + Arduino Uno + SG90 servo lid.
d = v·t/2 with v = 331.3 + 0.606·T, open below 25 cm on 2 readings in a row, hold 3 s, servo pulse 544–2400 µs, 470 µF across servo supply."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Minor03_Ultrasonic_Smart_Dustbin",
    tag="MINOR PROJECTS  •  03  •  ULTRASONIC SMART DUSTBIN",
    stag="MINOR PROJECT • 03",
    pdf_title="Minor Project 03: Ultrasonic Smart Dustbin (HC-SR04 + Arduino + SG90 Servo, Touch-Free Lid)",
    pdf_sub="EasyRGPV • Minor Projects • Theory notes",
)

# ---------- data
def v_sound(tc): return 331.3 + 0.606 * tc       # m/s


V20 = v_sound(20)                                # 343.4 m/s
US_PER_CM = 2 / (V20 * 100) * 1e6                # round-trip µs per cm ≈ 58.2
OPEN_CM, HOLD_S, CYCLE_MS = 25, 3, 60
F_US = 40e3
WAVELEN_MM = V20 / F_US * 1e3                    # ≈ 8.6 mm
BURST_US = 8 / F_US * 1e6                        # 200 µs
T_OPEN_US = OPEN_CM * US_PER_CM
SERVO_MIN, SERVO_MAX = 544, 2400                 # Arduino Servo library defaults (µs)
def servo_us(deg): return SERVO_MIN + (SERVO_MAX - SERVO_MIN) * deg / 180


LID_OPEN, LID_SHUT = 100, 0
ERR35 = v_sound(35) / V20 - 1                    # reading error if a 20 °C formula is used at 35 °C
MAX_CM = 400
T_MAX_MS = MAX_CM * US_PER_CM / 1000

ECHO = [("No hand (wall)", 6470), ("Hand far", 2920), ("Hand at 30 cm", 1760), ("Hand at 20 cm", 1170), ("Hand at 10 cm", 590), ("Hand removed", 6470)]


def dist(us, tc=20): return us * 1e-6 * v_sound(tc) / 2 * 100


def lid_rows():
    rows, near_count = [], 0
    for name, us in ECHO:
        d = dist(us); near_count = near_count + 1 if d < OPEN_CM else 0
        lid = "OPEN" if near_count >= 1 or (rows and rows[-1][3] == "OPEN" and d >= OPEN_CM and name == "Hand removed") else "CLOSED"
        act = "open (2 reads)" if d < OPEN_CM else ("close after 3 s" if name == "Hand removed" else "stay shut")
        rows.append([name, f"{us:,}", f"{d:.1f}", lid, act])
    return rows


ROWS = lid_rows()


def selfcheck():
    assert abs(V20 - 343.42) < 0.01 and 58.0 < US_PER_CM < 58.5 and abs(T_OPEN_US - 1456) < 3
    assert abs(WAVELEN_MM - 8.59) < 0.02 and BURST_US == 200
    assert abs(servo_us(90) - 1472) < 0.5 and abs(servo_us(LID_OPEN) - 1575.1) < 0.2
    assert 0.025 < ERR35 < 0.028 and 23 < T_MAX_MS < 24
    st = [r[3] for r in ROWS]; assert st == ["CLOSED", "CLOSED", "CLOSED", "OPEN", "OPEN", "OPEN"]
    assert abs(dist(1170) - 20.1) < 0.1 and dist(1760) > OPEN_CM


# ---------- circuit
SPOTS = {"sensor": (135, 270, 100), "waves": (135, 115, 60), "trig": (315, 250, 40), "echo": (315, 300, 40), "ard": (540, 280, 130),
         "pwm": (760, 210, 40), "servo": (945, 215, 90), "cap": (740, 110, 45), "lid": (930, 400, 95),
         "t_trig": (230, 150, 70), "t_burst": (310, 270, 80), "t_echo": (560, 400, 120)}


def draw(sc, hand=20, stage="circuit", label=True):
    near = hand is not None and hand < OPEN_CM
    if stage == "timing":
        us = (hand or 20) * US_PER_CM; w = us / 1500 * 420
        sc.text(60, 150, "TRIG", 18, "acc", "lm", "Bold"); sc.wire((150, 170), (210, 170), (210, 130), (250, 130), (250, 170), (1050, 170), color="acc")
        sc.text(230, 110, "10 µs", 14, "acc", "mm")
        sc.text(60, 270, "Burst", 18, "fg", "lm", "Bold"); sc.wire((150, 290), (260, 290))
        pts = [(260 + i * 12.5, 255 if i % 2 else 290) for i in range(17)]; sc.wire(*pts); sc.wire((460, 290), (1050, 290))
        sc.text(360, 235, "8 × 40 kHz = 200 µs", 14, "fg", "mm")
        sc.text(60, 400, "ECHO", 18, "grn", "lm", "Bold"); x0 = 470
        sc.wire((150, 420), (x0, 420), (x0, 380), (x0 + w, 380), (x0 + w, 420), (1050, 420), color="grn")
        sc.text(x0 + w / 2, 360, f"t = {us:,.0f} µs", 16, "grn", "mm", "Bold")
        if label: sc.text(30, 545, f"d = 343 m/s × t / 2 = {dist(us):.0f} cm   (÷ 2: sound goes there and back)", 17, "acc")
        return
    sc.wire((300, 60), (1060, 60), color="red"); sc.text(1060, 40, "+5 V (adaptor ≥ 2 A)", 15, "red", "rm")
    sp = sc.ic(60, 170, 150, 200, "HC-SR04", pins_r=[("VCC", 30), ("TRIG", 80), ("ECHO", 130), ("GND", 180)])
    for j in range(3):
        sc.d.arc([*sc.P(105 - j * 18, 130 - j * 14), *sc.P(165 + j * 18, 170 + j * 14)], 200, 340, fill=sc.c("acc" if near else "mut"), width=3)
    sc.text(135, 75, f"hand {hand} cm" if hand else "no hand", 15, "acc" if near else "mut", "mm", "Bold")
    ar = sc.ic(420, 130, 240, 300, "Arduino Uno", pins_l=[("5V", 40), ("D9", 120), ("D10", 170), ("GND", 260)], pins_r=[("D6 PWM", 80)])
    sc.wire(sp["VCC"], (300, 200), (300, 60)); sc.wire(ar["5V"], (390, 60)); sc.dot(390, 60); sc.dot(300, 60)
    sc.wire(sp["TRIG"], ar["D9"]); sc.wire(sp["ECHO"], ar["D10"])
    sc.text(315, 238, "TRIG", 11, "mut", "mm"); sc.text(315, 288, "ECHO", 11, "mut", "mm")
    sc.wire(sp["GND"], (270, 350), (270, 420)); sc.gnd(270, 420); sc.wire(ar["GND"], (390, 440)); sc.gnd(390, 440)
    sv = sc.ic(860, 140, 170, 150, "SG90 servo", pins_l=[("+5V", 30), ("SIG", 70), ("GND", 120)])
    sc.wire(ar["D6 PWM"], sv["SIG"]); sc.wire(sv["+5V"], (790, 170), (790, 60)); sc.dot(790, 60)
    sc.wire(sv["GND"], (815, 260), (815, 330)); sc.gnd(815, 330)
    sc.capacitor_v(740, 60, 150, "470 µF"); sc.dot(740, 60); sc.gnd(740, 150)
    # bin + lid
    sc.d.rectangle([*sc.P(865, 430), *sc.P(1000, 520)], outline=sc.c("fg"), width=sc.lw)
    if near: sc.wire((865, 430), (865 + 140 * np.cos(np.radians(60)), 430 - 140 * np.sin(np.radians(60))), color="acc")
    else: sc.wire((860, 428), (1005, 428), color="fg")
    sc.text(1010, 480, "bin", 13, "mut", "lm")
    if label:
        msg = (f"Hand {hand} cm < {OPEN_CM} cm → D6 pulse {servo_us(LID_OPEN):.0f} µs → servo {LID_OPEN}° → lid OPEN" if near else
               f"Nothing within {OPEN_CM} cm → servo 0° ({SERVO_MIN} µs) → lid closed")
        sc.text(30, 545, msg, 17, "acc" if near else "fg")


def cimg(out, hl=None, zoom=False, light=False, label=True, hand=20, stage="circuit"):
    tag = f"{stage}_{hl}_{int(zoom)}_{int(light)}_{int(label)}_{hand}"
    return schem.render(draw, f"{out}/circ_{tag}.png", SPOTS, hl=hl, zoom=zoom, light=light, label=label, hand=hand, stage=stage)


def graph(out, light=False, size=(11, 5)):
    p = MPL_LIGHT if light else MPL_DARK
    d = np.linspace(2, 60, 100)
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    ax.plot(d, d * US_PER_CM, color=p["line"], lw=2.5, label="20 °C (343 m/s)")
    ax.plot(d, d * 2 / (v_sound(40) * 100) * 1e6, color=p["acc"], lw=2, ls="--", label="40 °C (355 m/s)")
    ax.axvline(OPEN_CM, color=p["red"], lw=1.3, ls=":"); ax.axhline(T_OPEN_US, color=p["red"], lw=1.3, ls=":")
    ax.text(OPEN_CM + 1, 300, f"open below {OPEN_CM} cm\n= echo < {T_OPEN_US:,.0f} µs", color=p["red"], fontsize=12)
    for name, us in ECHO[2:5]: ax.plot(dist(us), us, "o", color=p["fg"], ms=7)
    ax.set_xlabel("Distance to hand (cm)"); ax.set_ylabel("Echo pulse width (µs)")
    ax.legend(facecolor=p["bg"], labelcolor=p["fg"], edgecolor=p["fg"], loc="upper left")
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


CODE = ["digitalWrite(9, HIGH); delayMicroseconds(10); digitalWrite(9, LOW);",
        "long t = pulseIn(10, HIGH, 30000);     // echo width, µs",
        "float d = t * 0.0343 / 2;               // cm",
        f"if (d > 0 && d < {OPEN_CM}) near++; else near = 0;",
        f"if (near >= 2) {{ lid.write({LID_OPEN}); last = millis(); }}",
        f"if (millis() - last > {HOLD_S * 1000}) lid.write({LID_SHUT});",
        f"delay({CYCLE_MS});                             // ≥ 60 ms between pings"]


# ---------- long video
def long(v, out):
    v.free("Bring your hand near this dustbin and the lid lifts by itself. Take it away, and three seconds later it closes. "
           "By the end you will know how sound measures distance, the wiring, the code, a test table and the viva answers.", [
        Frame(texts=[T("No hand → lid shut", 70, 200, 64, "fg")], image=(cimg(out, hand=None), 820, 300, 1060)),
        Frame(texts=[T("Hand 20 cm → lid OPEN", 70, 200, 64, "acc"), T("HC-SR04 • Arduino • SG90 servo", 70, 310, 44, "mut")],
              image=(cimg(out), 820, 300, 1060), weight=1.3)])
    v.focus("The sensor is an H C S R zero four. One round can is a speaker, the other a microphone. Pin D nine sends a ten microsecond trigger, "
            "the sensor shouts eight pulses at forty kilohertz, too high for us to hear, and the echo pin stays high until the sound comes back.",
            "How the HC-SR04 Measures", [
        (cimg(out, "t_trig", stage="timing"), "!TRIG: 10 µs HIGH from Arduino D9"),
        (cimg(out, "t_burst", stage="timing"), f"Sensor sends 8 cycles of 40 kHz (λ ≈ {WAVELEN_MM:.1f} mm)"),
        (cimg(out, "t_echo", stage="timing"), "!ECHO stays HIGH for the round-trip time t"),
        (cimg(out, "t_echo", stage="timing", hand=10), "Hand at 10 cm → shorter pulse")])
    v.focus("Now the wiring. Trigger and echo go to D nine and D ten. The servo's signal wire goes to D six, a P W M pin. "
            "The servo takes a big current when it starts, so it gets the five volt supply directly, with a four seventy microfarad capacitor beside it.",
            "Circuit", [
        (cimg(out, "sensor"), "HC-SR04: VCC 5 V, TRIG → D9, ECHO → D10, GND"),
        (cimg(out, "ard"), "!Arduino times the echo with pulseIn()"),
        (cimg(out, "pwm"), "D6 → servo signal (50 Hz pulses)"),
        (cimg(out, "cap"), "!470 µF across the supply → no reset when the servo kicks"),
        (cimg(out, "lid"), f"Servo arm lifts the lid to {LID_OPEN}°")])
    v.reveal("You need an Arduino Uno, an H C S R zero four, an S G ninety servo, a four seventy microfarad capacitor, a five volt two ampere adaptor and a dustbin with a hinged lid.",
             "Components (≈ ₹600)", [
        "!Arduino Uno (or Nano)", "HC-SR04 ultrasonic sensor (2–400 cm)", "SG90 micro servo + stiff wire / ice-cream stick link",
        "470 µF 16 V capacitor", "!5 V ≥ 2 A adaptor (servo start current)", "Dustbin with a light hinged lid"], size=34)
    v.reveal("Distance is speed times time, divided by two, because the sound travels to the hand and back. At twenty degrees, sound moves at three hundred forty three metres per second. "
             "That makes fifty eight microseconds of echo for every centimetre. So twenty five centimetres is an echo of about one thousand four hundred fifty six microseconds.",
             "Theory: d = v × t / 2", [
        f"!v = 331.3 + 0.606 × T  →  {V20:.1f} m/s at 20 °C", "d = v × t / 2   (÷ 2: there and back)",
        f"1 cm ↔ {US_PER_CM:.1f} µs of echo", f"!{OPEN_CM} cm ↔ t = {T_OPEN_US:,.0f} µs",
        f"Max 400 cm ↔ {T_MAX_MS:.1f} ms → wait ≥ {CYCLE_MS} ms between pings"], size=34)
    v.free("Here is the code. Pulse the trigger, measure the echo width, convert to centimetres. If two readings in a row are under twenty five centimetres, open the lid. "
           "Three seconds after the last near reading, close it. Two readings, not one, so a stray echo doesn't flap the lid.", [
        Frame(texts=[T("The code (Arduino IDE)", 70, 150, 54, "acc")] + [T(l, 80, 250 + i * 80, 31, "fg", weight="Medium") for i, l in enumerate(CODE[:3])]),
        Frame(texts=[T("The code (Arduino IDE)", 70, 150, 54, "acc")] + [T(l, 80, 250 + i * 80, 31, "acc" if i in (3, 4, 5) else "fg", weight="Medium") for i, l in enumerate(CODE)]
              + [T("2 reads in a row = no false open", 1080, 900, 38, "acc")], weight=1.4)])
    v.table("Sample readings. The wall gives six thousand four hundred seventy microseconds, a hundred eleven centimetres, so the lid stays shut. "
            "At thirty centimetres it is still shut. At twenty, the echo is one thousand one hundred seventy microseconds, so it opens. When the hand leaves, it waits three seconds and closes.",
            "Observation Table (sample readings)", ["Condition", "Echo t (µs)", "d (cm)", "Lid", "Action"], ROWS,
            foot="Sample values at 20 °C • d = t × 0.0343 / 2", size=29)
    v.image("The graph is a straight line: echo time grows fifty eight microseconds per centimetre. On a hot forty degree day sound is faster, the dashed line, "
            "so the same hand gives a shorter echo. Using the twenty degree formula at thirty five degrees reads about two point six percent short.",
            "Echo Time vs Distance", graph(out), box=(140, 200, 1640))
    v.reveal("The servo numbers. The servo wants one pulse every twenty milliseconds. The library maps zero degrees to five hundred forty four microseconds and one eighty to two thousand four hundred. "
             "So one hundred degrees is a pulse of about one thousand five hundred seventy five microseconds.", "Calculation", [
        f"!Servo pulse = 544 + (2400 − 544) × θ / 180", f"θ = 90° → {servo_us(90):.0f} µs   •   θ = {LID_OPEN}° → {servo_us(LID_OPEN):.0f} µs",
        f"Burst = 8 / 40 kHz = {BURST_US:.0f} µs   •   λ = 343 / 40 000 = {WAVELEN_MM:.1f} mm",
        f"Hand at 20 cm: t = {20 * US_PER_CM:,.0f} µs", f"!Hot day: 35 °C formula error ≈ {ERR35 * 100:.1f} %"], size=33)
    v.reveal("Common mistakes. Powering the servo from the Arduino's five volt pin, which makes the board reset. Pinging faster than every sixty milliseconds, so old echoes confuse it. "
             "Forgetting the divide by two. Mounting the sensor where the lid itself blocks it. And soft surfaces like cloth, which absorb sound.", "Common Mistakes", [
        "!Servo on the Arduino 5 V pin → brown-out reset → use the adaptor + 470 µF",
        f"Pings closer than {CYCLE_MS} ms → old echo read as new", "Forgot ÷ 2 → distance doubled",
        "Sensor behind the lid's path → it sees the lid", "!Cloth / angled hand absorbs or deflects sound → no echo"], size=30)
    v.reveal("Viva questions. Why forty kilohertz? Above human hearing, and a short wavelength. Why divide by two? The sound goes there and back. "
             "What is pulseIn? It measures how long a pin stays high. How is a servo controlled? By pulse width every twenty milliseconds. And the minimum range? About two centimetres.", "Viva Questions", [
        f"Q1. Why 40 kHz? → inaudible, λ ≈ {WAVELEN_MM:.1f} mm, small beam", "Q2. Why t / 2? → round trip",
        "Q3. pulseIn()? → time a pin stays HIGH, in µs", "Q4. Servo control? → 50 Hz PWM, pulse width = angle",
        "!Q5. Range? → about 2 cm to 400 cm"], size=32)
    v.outro("If you want projects that impress at the viva, subscribe, there is a new one every day. "
            "Next up: a hacker copied Google's Gemini code using one employee's login, so how do passwords, two factor and passkeys really protect an account? The link is on screen.",
            "How One Login Got Hacked", "passwords → OTP → passkeys")


# ---------- Short
def short(v, out):
    v.free("Fifty eight microseconds. That is how long sound takes to reach your hand and back, for every centimetre.", [
        Frame(texts=[T("58 µs", 540, 330, 170, "acc", "mm"), T("PER CENTIMETRE", 540, 480, 80, "fg", "mm")],
              image=(cimg(out, label=False), 20, 760, 1040))])
    v.focus("This dustbin shouts at forty kilohertz and times the echo. Under twenty five centimetres, the servo lifts the lid.",
            None, [(cimg(out, "waves", zoom=True, label=False), "!40 kHz ping"),
                   (cimg(out, "t_echo", stage="timing", zoom=True, label=False), "!Echo time → distance"),
                   (cimg(out, "lid", zoom=True, label=False), "!< 25 cm → lid OPEN")], size=52)
    v.free("Distance is speed times time divided by two. Full video and free PDF on the channel, subscribe. Every centimetre, fifty eight microseconds…", [
        Frame(texts=[T("d = v × t / 2", 540, 640, 110, "acc", "mm"), T("there AND back", 540, 820, 80, "fg", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "Aim"), ("p", f"To build a touch-free dustbin whose lid opens automatically when a hand comes within {OPEN_CM} cm, using an HC-SR04 ultrasonic sensor, "
                            "an Arduino Uno and an SG90 servo motor, and to verify the distance formula d = v·t / 2."),
        ("h", "Components"), ("bullets", ["Arduino Uno (or Nano) with USB cable", "HC-SR04 ultrasonic distance sensor (5 V, 40 kHz, 2–400 cm)",
                                         "SG90 micro servo motor (4.8–6 V) with a wire or stick linkage to the lid", "470 µF 16 V electrolytic capacitor",
                                         "5 V, ≥ 2 A adaptor", "Dustbin with a light hinged lid, jumper wires, double-sided tape"]),
        ("h", "Working"), ("p", f"The Arduino holds TRIG (D9) HIGH for 10 µs. The sensor then transmits 8 cycles of 40 kHz ultrasound ({BURST_US:.0f} µs) and raises ECHO. "
                                "When the reflected sound returns to the receiver, ECHO goes LOW, so the ECHO pulse width equals the round-trip time t. pulseIn() on D10 measures it. "
                                f"Distance d = v·t / 2, where v = 331.3 + 0.606·T m/s ({V20:.1f} m/s at 20 °C), i.e. {US_PER_CM:.1f} µs of echo per cm. "
                                f"When two consecutive readings are below {OPEN_CM} cm, the Arduino sends the servo a {servo_us(LID_OPEN):.0f} µs pulse every 20 ms, turning it to "
                                f"{LID_OPEN}° and lifting the lid. {HOLD_S} s after the last near reading it returns to 0°. Readings are taken every {CYCLE_MS} ms so that "
                                "echoes from the previous ping have died out. The servo is fed from the adaptor with a 470 µF capacitor so its start current does not reset the Arduino."),
        ("h", "Circuit Diagram"), ("image", cimg(out, light=True), 170, None),
        ("h", "HC-SR04 Timing"), ("image", cimg(out, light=True, stage="timing"), 170, None),
        ("h", "Program logic (Arduino IDE)"), ("bullets", [l.replace("<", "&lt;").replace(">", "&gt;") for l in CODE]),
        ("table", "Observation table (sample readings)", ["Condition", "Echo t (µs)", "d (cm)", "Lid", "Action"], ROWS, None,
         "Sample readings at 20 °C. Hand-held readings vary by a few mm; hard flat surfaces reflect best."),
        ("h", "Graph"), ("image", graph(out, light=True), 165),
        ("h", "Calculations"), ("bullets", [f"v at 20 °C = 331.3 + 0.606 × 20 = {V20:.2f} m/s",
                                           f"Echo per cm = 2 / (v × 100) = {US_PER_CM:.2f} µs; {OPEN_CM} cm → {T_OPEN_US:,.0f} µs",
                                           f"Example: t = 1,170 µs → d = 1,170 × 0.0343 / 2 = {dist(1170):.1f} cm",
                                           f"Wavelength λ = v / f = {V20:.1f} / 40,000 = {WAVELEN_MM:.2f} mm; burst = 8 / 40 kHz = {BURST_US:.0f} µs",
                                           f"Servo pulse = 544 + 1,856 × θ / 180 µs: 90° → {servo_us(90):.0f} µs, {LID_OPEN}° → {servo_us(LID_OPEN):.0f} µs",
                                           f"Temperature error: speed at 35 °C is {ERR35 * 100:.1f} % higher than at 20 °C, so a fixed 20 °C formula reads short",
                                           f"Echo for 400 cm = {T_MAX_MS:.1f} ms, so a ping every {CYCLE_MS} ms is safe"]),
        ("h", "Precautions"), ("bullets", ["Power the servo from the adaptor, not the Arduino 5 V pin; join all grounds.",
                                          "Fit the 470 µF capacitor with the correct polarity close to the servo.",
                                          f"Keep at least {CYCLE_MS} ms between pings; use a timeout in pulseIn().",
                                          "Mount the sensor facing up/out, clear of the lid's swing path.",
                                          "Keep the lid light; a heavy lid stalls the SG90 and heats it.", "Keep the electronics away from wet waste."]),
        ("h", "Viva Questions"), ("qa", [("Why is the distance divided by two?", "The echo time is for the sound going to the object and coming back."),
                                        ("Why 40 kHz?", f"It is above human hearing and its short wavelength ({WAVELEN_MM:.1f} mm) gives a narrow beam."),
                                        ("How does temperature affect the reading?", "Sound speed rises about 0.6 m/s per °C, so readings drift unless compensated."),
                                        ("What does pulseIn() return?", "The time in microseconds that a pin stays at the given level."),
                                        ("How is a servo's angle set?", "By the width of a pulse repeated every 20 ms (about 0.5–2.4 ms)."),
                                        ("Why two readings before opening?", "To ignore a single false echo so the lid does not flap.")]),
    ]
