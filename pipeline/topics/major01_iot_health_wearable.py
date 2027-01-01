"""Major Project 01: IoT health monitoring wearable — ESP32 + MAX30102 (PPG: HR & SpO2) + MPU6050 (fall) + MLX90614 (skin temp) + OLED
on one I2C bus (4.7k pull-ups), LiPo 500 mAh + TP4056 + AP2112K 3.3 V LDO, Wi-Fi MQTT alerts, duty-cycled deep sleep.
HR = 60000 / IBI, SpO2 ≈ 110 − 25·R (common empirical fit), fall = |a| < 0.5 g then > 2.5 g within 1 s. Student project, not a medical device."""
import math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Major01_IoT_Health_Wearable",
    tag="MAJOR PROJECTS  •  01  •  IoT HEALTH MONITORING WEARABLE",
    stag="MAJOR PROJECT • 01",
    pdf_title="Major Project 01: IoT Health Monitoring Wearable (ESP32 + MAX30102 + MPU6050, Heart Rate, SpO2 & Fall Alert)",
    pdf_sub="EasyRGPV • Major Projects • Theory notes",
)

# ---------- data
def hr(ibi_ms): return 60000 / ibi_ms
def spo2(r): return 110 - 25 * r
def mag(ax, ay, az): return math.sqrt(ax * ax + ay * ay + az * az)


FS, WIN_S = 100, 10                             # MAX30102 samples/s, measuring window
ADDR = {"MAX30102": 0x57, "MPU6050": 0x68, "MLX90614": 0x5A, "OLED": 0x3C}
SPO2_ALERT, FREE_G, IMPACT_G = 92, 0.5, 2.5
R_PULL, C_BUS = 4.7e3, 100e-12
T_RISE_NS = 0.8473 * R_PULL * C_BUS * 1e9       # I2C 30→70 % rise time ≈ 398 ns (limit 1000 ns at 100 kHz)
BAT_MAH, USABLE = 500, 0.8
DUTY = [("Measure 10 s", 10, 40), ("Wi-Fi send 2 s", 2, 150), ("Deep sleep 48 s", 48, 0.15)]   # (phase, s, mA) per 60 s
I_AVG = sum(s * ma for _, s, ma in DUTY) / sum(s for _, s, _ in DUTY)
LIFE_DUTY = BAT_MAH * USABLE / I_AVG
LIFE_ON = BAT_MAH * USABLE / 100                # Wi-Fi always on ≈ 100 mA
LDO_DROP, AMS_DROP = 0.25, 1.1
FALL = (0.1, 0.2, 0.2); IMPACT = (1.8, 2.1, 1.2)

TESTS = [("Sitting, rest", 810, 0.56, 1.02), ("After 2 floors", 520, 0.58, 1.35), ("Loose strap", None, None, 1.6),
         ("Alert test (R = 0.76)", 800, 0.76, 1.01), ("Fall on mattress", 780, 0.57, mag(*IMPACT))]


def result(ibi, r, g):
    if ibi is None: return "No reading"
    if g > IMPACT_G: return "FALL alert"
    if spo2(r) < SPO2_ALERT: return "SpO₂ alert"
    return "OK"


ROWS = [[n, f"{i}" if i else "—", f"{hr(i):.0f}" if i else "—", f"{spo2(r):.1f}" if r else "—", f"{g:.2f}", result(i, r, g)] for n, i, r, g in TESTS]


def selfcheck():
    assert len(set(ADDR.values())) == len(ADDR)                       # one bus, no address clash
    assert abs(hr(810) - 74.07) < 0.01 and abs(hr(520) - 115.38) < 0.01
    assert spo2(0.56) == 96.0 and spo2(0.76) == 91.0 < SPO2_ALERT
    assert 390 < T_RISE_NS < 400 < 1000
    assert abs(I_AVG - 11.79) < 0.01 and 33 < LIFE_DUTY < 34.5 and LIFE_ON == 4.0
    assert 3.3 + AMS_DROP > 4.2 and 3.3 + LDO_DROP < 3.7             # AMS1117 can't run from a LiPo, AP2112K can
    assert mag(*FALL) < FREE_G and 3.0 < mag(*IMPACT) < 3.02
    assert [r[-1] for r in ROWS] == ["OK", "OK", "No reading", "SpO₂ alert", "FALL alert"]
    assert FS * WIN_S == 1000


# ---------- circuit / diagrams
SPOTS = {"bat": (265, 55, 70), "ldo": (440, 55, 75), "esp": (225, 265, 135), "pull": (570, 205, 60), "bus": (800, 250, 70),
         "max": (540, 405, 70), "mpu": (690, 405, 70), "mlx": (840, 405, 70), "oled": (990, 405, 70), "cloud": (885, 60, 120),
         "led": (300, 215, 110), "pd": (760, 215, 90), "blood": (550, 420, 120),
         "f_read": (230, 100, 120), "f_calc": (560, 100, 110), "f_check": (880, 100, 120), "f_send": (880, 380, 110), "f_sleep": (400, 380, 140)}


def draw(sc, stage="circuit", label=True):
    if stage == "ppg":
        sc.d.rectangle([*sc.P(120, 300), *sc.P(980, 510)], outline=sc.c("mut"), width=sc.lw)
        sc.text(140, 320, "skin + tissue", 14, "mut", "lm")
        sc.d.ellipse([*sc.P(430, 380), *sc.P(670, 460)], outline=sc.c("red"), width=sc.lw + 2)
        sc.text(550, 420, "artery: more blood each beat", 14, "red", "mm", "Bold")
        sc.box(190, 180, 220, 70, "Red LED 660 nm", color="red"); sc.box(190, 90, 220, 70, "IR LED 880 nm", color="acc")
        sc.box(670, 180, 180, 70, "Photodiode", color="grn")
        sc.arrow((330, 250), (500, 390), "red"); sc.arrow((600, 390), (730, 250), "grn")
        sc.text(550, 40, "MAX30102: light in → some absorbed → rest comes back", 17, "fg", "mm")
        if label: sc.text(30, 545, "Each heartbeat pushes more blood → more light absorbed → a small dip in the signal = one beat", 17, "acc")
        return
    if stage == "flow":
        steps = [(60, 60, "Read 10 s", "MAX30102 @ 100 Hz", "acc"), (420, 60, "Find peaks", "HR = 60000 / IBI", "fg"),
                 (740, 60, "Check", "SpO₂ < 92 %? fall?", "red"), (740, 340, "Send MQTT", "Wi-Fi 2 s", "grn"),
                 (260, 340, "Deep sleep 48 s", "≈ 0.15 mA", "mut")]
        for x, y, t, s, c in steps: sc.box(x, y, 300 if x == 260 else 280, 90, t, sub=s, color=c)
        sc.arrow((340, 105), (420, 105)); sc.arrow((700, 105), (740, 105)); sc.arrow((880, 150), (880, 340))
        sc.arrow((740, 385), (560, 385)); sc.wire((260, 385), (200, 385), (200, 200)); sc.arrow((200, 200), (200, 150))
        sc.text(550, 260, "one cycle = 60 s", 18, "acc", "mm", "Bold")
        if label: sc.text(30, 545, f"Average current ≈ {I_AVG:.1f} mA → about {LIFE_DUTY:.0f} h on 500 mAh (vs {LIFE_ON:.0f} h with Wi-Fi always on)", 17, "acc")
        return
    # power chain
    sc.box(30, 20, 130, 70, "TP4056", sub="USB charger"); sc.box(200, 20, 130, 70, "LiPo 3.7 V", sub="500 mAh", color="red")
    sc.box(370, 20, 140, 70, "AP2112K", sub="3.3 V LDO", color="acc")
    sc.arrow((160, 55), (200, 55), "red"); sc.arrow((330, 55), (370, 55), "red")
    sc.box(720, 20, 330, 80, "Phone / cloud dashboard", sub="MQTT • alerts", color="grn")
    sc.arrow((560, 60), (720, 60), "grn"); sc.text(640, 40, "Wi-Fi from ESP32", 13, "grn", "mm")
    esp = sc.ic(120, 110, 210, 310, "ESP32", pins_l=[("GND", 280)], pins_r=[("3V3", 20), ("GPIO21", 110), ("GPIO22", 170)])
    sc.text(225, 300, "Wi-Fi + BLE", 12, "mut", "mm")
    sc.wire(esp["3V3"], (1060, 130), color="red"); sc.text(1060, 118, "3.3 V", 13, "red", "rm")
    sc.wire((440, 90), (440, 130), color="red"); sc.dot(440, 130, "red")
    sc.wire(esp["GND"], (90, 440)); sc.gnd(90, 440)
    sc.wire(esp["GPIO21"], (1060, 220)); sc.wire(esp["GPIO22"], (1060, 280))
    sc.text(1065, 220, "SDA", 12, "mut"); sc.text(1065, 280, "SCL", 12, "mut")
    sc.resistor_v(540, 130, 220, None); sc.resistor_v(600, 130, 280, "4.7k ×2")
    for x, y in ((540, 130), (540, 220), (600, 130), (600, 280)): sc.dot(x, y)
    for x, (n, sub) in zip((480, 630, 780, 930), [("MAX30102", "0x57 HR+SpO₂"), ("MPU6050", "0x68 fall"), ("MLX90614", "0x5A temp"), ("OLED", "0x3C display")]):
        sc.wire((x + 40, 220), (x + 40, 360)); sc.dot(x + 40, 220); sc.wire((x + 80, 280), (x + 80, 360)); sc.dot(x + 80, 280)
        sc.box(x, 360, 120, 90, n, sub=sub, color="acc" if n == "MAX30102" else "fg")
    sc.text(480, 478, "All modules: VCC 3.3 V, GND common • 4 addresses, 2 wires", 13, "mut", "lm")
    if label: sc.text(30, 545, "One I²C bus (SDA GPIO21, SCL GPIO22): every sensor has its own address", 17, "acc")


def cimg(out, hl=None, zoom=False, light=False, label=True, stage="circuit"):
    return schem.render(draw, f"{out}/circ_{stage}_{hl}_{int(zoom)}_{int(light)}_{int(label)}.png", SPOTS, hl=hl, zoom=zoom, light=light, label=label, stage=stage)


def ppg_signal():
    t = np.arange(0, 4, 1 / FS); beats = np.arange(0.3, 4, 0.81)
    y = 1.0 - sum(0.03 * np.exp(-((t - b) / 0.06) ** 2) + 0.012 * np.exp(-((t - b - 0.3) / 0.08) ** 2) for b in beats)
    return t, y, beats


def graph(out, light=False, size=(11, 5), kind="ppg"):
    p = MPL_LIGHT if light else MPL_DARK
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    if kind == "ppg":
        t, y, beats = ppg_signal()
        ax.plot(t, y, color=p["line"], lw=2.2)
        for b in beats[:4]: ax.plot(b, y[int(round(b * FS))], "v", color=p["red"], ms=10)
        ax.annotate("", xy=(beats[2], 0.955), xytext=(beats[1], 0.955), arrowprops=dict(arrowstyle="<->", color=p["acc"], lw=1.8))
        ax.text((beats[1] + beats[2]) / 2, 0.948, "IBI = 810 ms → 74 bpm", color=p["acc"], fontsize=13, ha="center", va="top")
        ax.set_ylim(0.935, 1.005); ax.set_xlabel("Time (s)"); ax.set_ylabel("IR light received (normalised)")
    else:
        t = np.linspace(0, 3, 301); a = np.ones_like(t)
        a[(t > 1.0) & (t < 1.35)] = mag(*FALL); imp = (t >= 1.35) & (t < 1.5); a[imp] = mag(*IMPACT); a[t >= 1.5] = 0.98
        ax.plot(t, a, color=p["line"], lw=2.4)
        ax.axhline(FREE_G, color=p["acc"], ls="--", lw=1.4); ax.axhline(IMPACT_G, color=p["red"], ls="--", lw=1.4)
        ax.text(0.05, FREE_G + 0.08, "free-fall < 0.5 g", color=p["acc"], fontsize=12); ax.text(0.05, IMPACT_G + 0.08, "impact > 2.5 g", color=p["red"], fontsize=12)
        ax.set_xlabel("Time (s)"); ax.set_ylabel("|a| (g)"); ax.set_ylim(0, 3.5)
    path = f"{out}/graph_{kind}_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


# ---------- long video
def long(v, out):
    v.free("This wrist band reads your heart rate and blood oxygen with light, spots a fall, and sends an alert to a phone. "
           "By the end you will have the full block diagram, the wiring, the maths, a test table and the viva answers for your final year project.", [
        Frame(texts=[T("74 bpm • 96 % SpO₂", 70, 200, 70, "acc"), T("light + ESP32 + Wi-Fi", 70, 310, 44, "mut")], image=(cimg(out, label=False), 820, 300, 1060)),
        Frame(texts=[T("Fall? → phone alert", 70, 200, 70, "red"), T("Major project, full build", 70, 310, 44, "mut")], image=(cimg(out, "cloud", label=False), 820, 300, 1060), weight=1.2)])
    v.focus("Here is the circuit. An E S P thirty two is the brain. Four modules share just two wires, the I two C bus, on G P I O twenty one and twenty two, "
            "with four point seven kilo ohm pull ups. A five hundred milliamp hour Li Po cell, a T P four zero five six charger and a three point three volt regulator power it all.",
            "Circuit & Block Diagram", [
        (cimg(out, "esp"), "!ESP32: reads sensors, runs the logic, sends over Wi-Fi"),
        (cimg(out, "bus"), "I²C: SDA GPIO21, SCL GPIO22 shared by all modules"),
        (cimg(out, "pull"), "4.7 kΩ pull-ups to 3.3 V on SDA and SCL"),
        (cimg(out, "max"), "!MAX30102 0x57 • MPU6050 0x68 • MLX90614 0x5A • OLED 0x3C"),
        (cimg(out, "ldo"), "LiPo → TP4056 charger • AP2112K 3.3 V low-dropout regulator")])
    v.reveal("The problem: elderly patients and people living alone need someone to know when something goes wrong. "
             "Parts cost about fifteen hundred rupees: the E S P thirty two, the four modules, the battery, the charger and the regulator.",
             "Problem Statement & Components (≈ ₹1,500)", [
        "!Problem: nobody knows when a patient's SpO₂ drops or they fall", "ESP32 dev board (Wi-Fi + BLE)",
        "MAX30102 pulse-oximeter • MPU6050 accelerometer", "MLX90614 IR temperature • 0.96\" OLED",
        "!LiPo 3.7 V 500 mAh + TP4056 + AP2112K 3.3 V"], size=34)
    v.focus("How does light measure a pulse? The MAX three zero one zero two shines red and infrared light into the skin and a photodiode measures what comes back. "
            "With every heartbeat the artery fills with a little more blood, which absorbs more light, so the signal dips once per beat.",
            "Theory: Photoplethysmography (PPG)", [
        (cimg(out, "led", stage="ppg"), "!Red 660 nm + IR 880 nm LEDs into the skin"),
        (cimg(out, "blood", stage="ppg"), "Each beat → more blood → more light absorbed"),
        (cimg(out, "pd", stage="ppg"), "!Photodiode sees one dip per beat")])
    v.image("Here is the infrared signal, one hundred samples a second. The code marks each dip. The gap between two beats, the inter beat interval, is eight hundred ten milliseconds, "
            "so heart rate is sixty thousand divided by eight ten, about seventy four beats per minute.", "PPG Signal → Heart Rate", graph(out), box=(140, 200, 1640))
    v.reveal("Oxygen uses both colours. Blood full of oxygen absorbs less red light than blood without it. So we compare the pulsing part of red and infrared, the ratio R. "
             "A common calibration is S P O two equals one hundred ten minus twenty five R. R of zero point five six gives ninety six percent.",
             "Theory: SpO₂ from the Ratio R", [
        "!R = (AC_red / DC_red) ÷ (AC_ir / DC_ir)", "Oxygen-rich blood absorbs less red → smaller R",
        f"!SpO₂ ≈ 110 − 25 × R   →   R = 0.56 → {spo2(0.56):.0f} %", f"R = 0.76 → {spo2(0.76):.0f} %  → below {SPO2_ALERT} % → alert",
        "Real oximeters use a calibrated curve; ours is a student estimate"], size=33)
    v.image("Fall detection uses the M P U six zero five zero. Standing still it reads one g. In a fall the wrist is nearly weightless, under half a g, "
            "and then the hit spikes above two and a half g within one second. Both together means a fall.", "Fall Detection: |a| Pattern", graph(out, kind="fall"), box=(140, 200, 1640))
    v.focus("The software loop. Wake up, read for ten seconds, find the peaks, work out heart rate and oxygen, check for a fall or low oxygen, "
            "send the readings over M Q T T, then deep sleep for forty eight seconds. Sleeping most of the time is what makes the battery last.",
            "Software Flow (every 60 s)", [
        (cimg(out, "f_read", stage="flow"), "Read 10 s = 1,000 samples at 100 Hz"),
        (cimg(out, "f_calc", stage="flow"), "Peaks → IBI → HR; red/IR → R → SpO₂"),
        (cimg(out, "f_check", stage="flow"), "!SpO₂ < 92 % or fall → alert now"),
        (cimg(out, "f_sleep", stage="flow"), "!Deep sleep 48 s → battery lasts")])
    v.table("Sample test results. Sitting, the interval is eight ten milliseconds, seventy four beats, ninety six percent. After climbing stairs, one hundred fifteen beats. "
            "A loose strap gives no valid reading, which is correct. An injected low R triggers the oxygen alert, and a fall on a mattress peaks at three g.",
            "Observation Table (sample readings)", ["Test", "IBI (ms)", "HR (bpm)", "SpO₂ (%)", "|a| (g)", "Result"], ROWS,
            foot="Sample values • HR = 60000 / IBI • SpO₂ ≈ 110 − 25R • fall = < 0.5 g then > 2.5 g", size=28)
    v.reveal("Now the battery. Measuring draws about forty milliamps for ten seconds, Wi-Fi about one fifty for two seconds, deep sleep almost nothing. "
             "The average is about eleven point eight milliamps, so eighty percent of five hundred milliamp hours lasts about thirty four hours, instead of four with Wi-Fi always on.",
             "Calculation: Battery Life", [
        "I_avg = (10 × 40 + 2 × 150 + 48 × 0.15) ÷ 60", f"!I_avg ≈ {I_AVG:.1f} mA",
        f"Life = 0.8 × 500 mAh ÷ {I_AVG:.1f} mA ≈ {LIFE_DUTY:.0f} h", f"Wi-Fi always on (≈ 100 mA) → {LIFE_ON:.0f} h",
        f"!I²C rise time = 0.847 × 4.7 kΩ × 100 pF ≈ {T_RISE_NS:.0f} ns (< 1 µs ✓)"], size=33)
    v.reveal("Common mistakes. Using an A M S eleven seventeen regulator: it needs about four point four volts in, more than a full Li Po gives. Forgetting the pull ups. "
             "Reading while the hand moves. A loose strap that lets room light in. And calling it a medical device, which it is not.", "Common Mistakes", [
        f"!AMS1117 drops {AMS_DROP} V → needs 4.4 V > LiPo 4.2 V → use a low-dropout LDO",
        "No pull-ups on SDA / SCL → I²C scanner finds nothing", "Measuring during movement → fake peaks",
        "Loose strap / room light → junk signal", "!It is a student monitor, not a certified medical device"], size=31)
    v.reveal("Viva questions. What is P P G? Measuring blood volume changes with light. Why two wavelengths? Oxygen changes red absorption much more than infrared. "
             "How do four sensors share two wires? Each has its own I two C address. Why deep sleep? Battery life. How is a fall detected? Free fall, then an impact.", "Viva Questions", [
        "Q1. PPG? → blood-volume change measured with light", "Q2. Why red + IR? → oxygen changes red absorption far more",
        "Q3. 4 sensors, 2 wires? → unique I²C addresses", "Q4. Why deep sleep? → ≈ 12 mA avg, ≈ 34 h",
        "!Q5. Fall? → < 0.5 g free-fall then > 2.5 g impact within 1 s"], size=32)
    v.outro("If your final year project is still undecided, subscribe, we build a full major project with all the maths. "
            "Next up: a smart traffic signal that gives more green time to the busier lane. The link is on screen.",
            "Smart Lane-Based Traffic Signal", "green time from the queue length")


# ---------- Short
def short(v, out):
    v.free("Your heart rate, read with a tiny red light. No needle, no strap on the chest.", [
        Frame(texts=[T("74 bpm", 540, 330, 170, "acc", "mm"), T("FROM LIGHT", 540, 480, 80, "fg", "mm")],
              image=(cimg(out, "max", label=False), 20, 760, 1040))])
    v.focus("Each heartbeat pushes a little more blood under the skin, so a little more light is absorbed. One dip, one beat.",
            None, [(cimg(out, "led", stage="ppg", label=False), "!Red + IR light in"),
                   (cimg(out, "blood", stage="ppg", zoom=True, label=False), "!More blood = dip")], size=52)
    v.free("Eight hundred ten milliseconds between dips. Sixty thousand divided by eight ten is seventy four. Full build and free PDF on the channel, subscribe. That tiny red light…", [
        Frame(texts=[T("60000 ÷ 810", 540, 600, 110, "acc", "mm"), T("= 74 bpm", 540, 780, 110, "fg", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "Problem Statement"), ("p", "Elderly patients and people who live alone often have nobody nearby when their blood oxygen drops or they fall. "
                                         "The aim is a low-cost wrist wearable that measures heart rate (HR), blood-oxygen saturation (SpO<sub>2</sub>) and skin temperature, "
                                         "detects falls, shows readings on an OLED and sends them and any alert to a phone over Wi-Fi (MQTT). It is a student monitoring project, not a certified medical device."),
        ("h", "Components"), ("bullets", ["ESP32 development board (Wi-Fi + BLE, deep sleep)", "MAX30102 pulse-oximeter module (red 660 nm + IR 880 nm LEDs, photodiode), I²C 0x57",
                                         "MPU6050 3-axis accelerometer + gyro, I²C 0x68", "MLX90614 IR temperature sensor, I²C 0x5A", "0.96\" SSD1306 OLED, I²C 0x3C",
                                         "LiPo 3.7 V 500 mAh, TP4056 USB charger/protection, AP2112K-3.3 low-dropout regulator", "2 × 4.7 kΩ pull-up resistors, strap and enclosure"]),
        ("h", "Block / Circuit Diagram"), ("image", cimg(out, light=True), 170, None),
        ("h", "Working: Heart Rate (PPG)"), ("p", f"The MAX30102 shines light into the skin and its photodiode measures the light that returns, {FS} samples per second. "
                                                 "Each heartbeat increases the blood volume in the artery, which absorbs more light, so the received signal dips once per beat. "
                                                 "The code finds the dips, measures the inter-beat interval (IBI) and computes HR = 60000 / IBI (ms)."),
        ("image", graph(out, light=True), 160),
        ("h", "Working: SpO<sub>2</sub>"), ("p", "Oxygen-rich haemoglobin absorbs less red light than oxygen-poor haemoglobin, while infrared absorption changes much less. "
                                                "The ratio of ratios R = (AC<sub>red</sub>/DC<sub>red</sub>) / (AC<sub>IR</sub>/DC<sub>IR</sub>) therefore falls as SpO<sub>2</sub> rises. "
                                                "A widely used empirical fit is SpO<sub>2</sub> ≈ 110 − 25R; commercial oximeters use a curve calibrated against blood samples."),
        ("h", "Working: Fall Detection"), ("p", f"The MPU6050 gives ax, ay, az; |a| = √(ax² + ay² + az²) is about 1 g at rest. A fall shows free-fall (|a| &lt; {FREE_G} g) "
                                               f"followed within 1 s by an impact (|a| &gt; {IMPACT_G} g). Both together raise a FALL alert."),
        ("image", graph(out, light=True, kind="fall"), 150),
        ("h", "Software Flow"), ("image", cimg(out, light=True, stage="flow"), 165, None),
        ("table", "Observation table (sample readings)", ["Test", "IBI (ms)", "HR (bpm)", "SpO₂ (%)", "|a| (g)", "Result"], ROWS, None,
         "Sample values. The alert test injects R = 0.76 in code; never try to lower your own oxygen to test it."),
        ("h", "Calculations"), ("bullets", [f"HR = 60000 / 810 = {hr(810):.1f} bpm; 60000 / 520 = {hr(520):.1f} bpm",
                                           f"SpO₂ = 110 − 25 × 0.56 = {spo2(0.56):.1f} %; R = 0.76 → {spo2(0.76):.1f} % (&lt; {SPO2_ALERT} % → alert)",
                                           f"Fall: |a| = √(0.1² + 0.2² + 0.2²) = {mag(*FALL):.2f} g, impact √(1.8² + 2.1² + 1.2²) = {mag(*IMPACT):.2f} g",
                                           f"Average current = (10 × 40 + 2 × 150 + 48 × 0.15) / 60 = {I_AVG:.2f} mA",
                                           f"Battery life = 0.8 × 500 / {I_AVG:.2f} = {LIFE_DUTY:.1f} h (Wi-Fi always on: {LIFE_ON:.0f} h)",
                                           f"I²C rise time = 0.8473 × 4.7 kΩ × 100 pF = {T_RISE_NS:.0f} ns (standard-mode limit 1000 ns)",
                                           f"LDO: AP2112K needs ≥ 3.3 + {LDO_DROP} = {3.3 + LDO_DROP:.2f} V; AMS1117 needs ≈ 4.4 V, more than a full LiPo (4.2 V)"]),
        ("h", "Precautions"), ("bullets", ["Keep the sensor flat and snug on the skin, shielded from room light; stay still while measuring.",
                                          "Use a low-dropout 3.3 V regulator; join all grounds; check addresses with an I²C scanner first.",
                                          "Use a protected LiPo and the TP4056's protection; never short or puncture the cell.",
                                          "Show results as a trend and alert a caregiver; do not use it to diagnose or replace a medical device."]),
        ("h", "Presentation Tips (Major Project)"), ("bullets", ["Start with the problem and who it helps; show the block diagram before the code.",
                                                                "Demo live: HR on the OLED, then a fall on a pillow triggering the phone alert.",
                                                                "Show the battery-life calculation and a table compared against a commercial oximeter.",
                                                                "Future scope: BLE to phone, ECG module, ML-based fall detection, cloud history."]),
        ("h", "Viva Questions"), ("qa", [("What is photoplethysmography?", "Measuring changes in blood volume in tissue using light."),
                                        ("Why two wavelengths for SpO₂?", "Oxygenated and deoxygenated haemoglobin absorb red light very differently, IR much less, so their ratio tracks oxygen."),
                                        ("How can four sensors share two wires?", "I²C: each device has a unique 7-bit address; pull-ups hold the open-drain lines high."),
                                        ("Why deep sleep?", f"It cuts the average current to about {I_AVG:.0f} mA, stretching battery life from about 4 h to about 34 h."),
                                        ("How is a fall detected?", "Free-fall below 0.5 g followed within 1 s by an impact above 2.5 g."),
                                        ("What limits accuracy?", "Motion, poor contact, ambient light, cold fingers and skin differences; a medical device is calibrated and certified.")]),
    ]
