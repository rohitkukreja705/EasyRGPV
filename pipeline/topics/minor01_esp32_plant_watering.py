"""Minor Project 01: ESP32 automatic plant watering — capacitive soil sensor on ADC (GPIO34), calibrated moisture %, hysteresis 35 % / 60 %,
8 s pump bursts with 60 s soak, BC547 + 5 V relay + 1N4007 on GPIO26, Wi-Fi status page."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Minor01_ESP32_Plant_Watering",
    tag="MINOR PROJECTS  •  01  •  ESP32 PLANT WATERING",
    stag="MINOR PROJECT • 01",
    pdf_title="Minor Project 01: ESP32 Automatic Plant Watering System (Capacitive Sensor + Relay Pump + Wi-Fi)",
    pdf_sub="EasyRGPV • Minor Projects • Theory notes",
)

# ---------- data (sample calibration of one sensor; every sensor must be calibrated)
DRY_RAW, WET_RAW, ADC_MAX = 2950, 1250, 4095      # 12-bit ADC, sensor in air / in a glass of water
ON_PCT, OFF_PCT = 35, 60                          # hysteresis band
BURST_S, SOAK_S = 8, 60
VGPIO, VBE, RB = 3.3, 0.7, 1e3
I_B = (VGPIO - VBE) / RB
R_COIL, VRELAY = 70.0, 5.0                        # typical 5 V relay coil
I_COIL = VRELAY / R_COIL
BETA_MIN = 100
I_B_NEED = I_COIL / BETA_MIN
OVERDRIVE = I_B / I_B_NEED
I_ESP_PEAK, I_PUMP = 0.24, 0.20                   # ESP32 Wi-Fi transmit peak, small 5 V pump (sample)
I_TOTAL = I_ESP_PEAK + I_COIL + I_PUMP
FLOW_ML_S = 20                                    # ≈ 1.2 L/min sample pump
ML_BURST = FLOW_ML_S * BURST_S


def pct(raw): return max(0.0, min(100.0, (DRY_RAW - raw) / (DRY_RAW - WET_RAW) * 100))
def raw_at(p): return round(DRY_RAW - p / 100 * (DRY_RAW - WET_RAW))


RAW_ON, RAW_OFF = raw_at(ON_PCT), raw_at(OFF_PCT)
SAMPLES = [("Sensor in air (calibrate)", 2950), ("Dry soil", 2420), ("After burst 1 + soak", 2270), ("After burst 2 + soak", 2080),
           ("After burst 3 + soak", 1880), ("Wet soil (next day)", 2010), ("Sensor in water (calibrate)", 1250)]


def state_rows():
    rows, pump = [], False
    for name, r in SAMPLES:
        m = pct(r)
        if "calibrate" in name: rows.append([name, str(r), f"{m:.0f} %", "—", "calibration"]); continue
        if m < ON_PCT: pump = True
        elif m >= OFF_PCT: pump = False
        rows.append([name, str(r), f"{m:.0f} %", "ON" if pump else "OFF", f"{BURST_S} s burst" if pump else "off"])
    return rows


ROWS = state_rows()


def sim(hours=72, dt=0.05, start=50.0, dry_rate=1.0):
    t, m, out, pump = 0.0, start, [], False
    while t <= hours:
        if m < ON_PCT: pump = True
        if pump:
            m += 9.0; t += (BURST_S + SOAK_S) / 3600
            if m >= OFF_PCT: pump = False
        else:
            m -= dry_rate * dt; t += dt
        out.append((t, m))
    return np.array(out)


def selfcheck():
    assert pct(DRY_RAW) == 0 and pct(WET_RAW) == 100 and RAW_ON == 2355 and RAW_OFF == 1930
    st = [r[3] for r in ROWS if r[3] != "—"]
    assert st == ["ON", "ON", "ON", "OFF", "OFF"]                 # hysteresis: 56 % keeps running, 52 % next day stays off
    assert abs(I_B - 2.6e-3) < 1e-9 and abs(I_COIL - 0.0714) < 1e-3 and OVERDRIVE > 3
    assert I_B < 0.02                                            # well inside ESP32 GPIO comfort limit
    assert 0.45 < I_TOTAL < 0.6 and ML_BURST == 160
    s = sim(); assert s[:, 1].min() > ON_PCT - 2 and s[:, 1].max() < OFF_PCT + 10


# ---------- circuit
SPOTS = {"sensor": (145, 245, 95), "aout": (320, 232, 40), "esp": (530, 280, 130), "rb": (730, 280, 50), "q": (835, 280, 60),
         "relay": (835, 130, 55), "diode": (770, 130, 45), "pump": (980, 285, 70), "vin": (700, 115, 45)}


def draw(sc, dry=True, label=True):
    sc.wire((60, 60), (900, 60), color="red"); sc.text(60, 40, "+5 V (USB adaptor, ≥ 1 A)", 15, "red")
    # capacitive soil sensor
    sp = sc.ic(80, 170, 130, 150, "Soil sensor", pins_r=[("VCC", 25), ("AOUT", 75), ("GND", 125)])
    sc.text(145, 270, "capacitive", 11, "mut", "mm")
    sc.d.rectangle([*sc.P(95, 330), *sc.P(195, 370)], fill=(92, 64, 40) if dry else (40, 70, 120))
    sc.text(145, 385, "dry soil" if dry else "wet soil", 12, "acc" if dry else "meter", "mm")
    # ESP32
    ep = sc.ic(430, 130, 200, 300, "ESP32", pins_l=[("3V3", 40), ("GPIO34", 90), ("GND", 260)], pins_r=[("VIN", 40), ("GPIO26", 150), ("GND", 260)])
    sc.text(530, 310, "Wi-Fi page", 12, "mut", "mm")
    sc.wire(sp["VCC"], (320, 195), (320, 170), ep["3V3"]); sc.wire(sp["AOUT"], (340, 245), (340, 220), ep["GPIO34"])
    sc.wire(sp["GND"], (270, 295), (270, 330)); sc.gnd(270, 330)
    sc.wire(ep["GND"], (380, 390), (380, 420)); sc.gnd(380, 420)
    rg = ep["GND"]; sc.wire((660, 390), (690, 390), (690, 420)); sc.gnd(690, 420)
    sc.wire(ep["VIN"], (700, 170), (700, 60)); sc.dot(700, 60)
    # relay driver
    sc.resistor_h(660, 790, 280, "1 kΩ"); sc.wire((790, 280), (800, 280))
    c, e = sc.npn(800, 280, "BC547"); sc.wire(e, (835, 370)); sc.gnd(835, 370)
    sc.relay(835, 60, 200, 980, on=dry, label="5 V relay"); sc.wire((835, 200), c); sc.dot(835, 205)
    sc.wire((835, 205), (770, 205)); sc.diode((770, 205), (770, 60)); sc.dot(770, 60); sc.text(758, 120, "1N4007", 12, "mut", "rm")
    # pump
    sc.vcc(980, 90, "+5 V"); sc.switch_v(980, 90, 190, closed=dry); sc.motor_v(980, 190, 380, on=dry, label=None); sc.text(1018, 285, "Pump", 14, "acc" if dry else "fg"); sc.gnd(980, 380)
    if label:
        r = 2420 if dry else 1880
        msg = (f"Dry: ADC {r} → {pct(r):.0f} % < {ON_PCT} % → GPIO26 HIGH → relay → pump {BURST_S} s" if dry else
               f"Wet: ADC {r} → {pct(r):.0f} % ≥ {OFF_PCT} % → GPIO26 LOW → pump OFF")
        sc.text(30, 540, msg, 17, "acc" if dry else "meter")


def cimg(out, hl=None, zoom=False, light=False, label=True, dry=True):
    tag = f"{hl}_{int(zoom)}_{int(light)}_{int(label)}_{int(dry)}"
    return schem.render(draw, f"{out}/circ_{tag}.png", SPOTS, hl=hl, zoom=zoom, light=light, label=label, dry=dry)


def graph(out, light=False, size=(11, 5)):
    p = MPL_LIGHT if light else MPL_DARK
    s = sim()
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    ax.axhspan(ON_PCT, OFF_PCT, color=p["acc"], alpha=0.10)
    ax.axhline(ON_PCT, color=p["red"], lw=1.2, ls="--"); ax.axhline(OFF_PCT, color=p["acc"], lw=1.2, ls="--")
    ax.text(0.5, ON_PCT - 4, f"pump ON below {ON_PCT} %", color=p["red"], fontsize=12)
    ax.text(0.5, OFF_PCT + 2, f"pump OFF at {OFF_PCT} %", color=p["acc"], fontsize=12)
    ax.plot(s[:, 0], s[:, 1], color=p["line"], lw=2.5, label="soil moisture (sample)")
    ax.set_xlabel("Time (hours)  •  soil dries ≈ 1 % per hour, each jump = 8 s burst + 60 s soak"); ax.set_ylabel("Moisture (%)")
    ax.set_ylim(20, 75); ax.legend(facecolor=p["bg"], labelcolor=p["fg"], edgecolor=p["fg"], loc="upper right")
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


CODE = ["int raw = analogRead(34);            // 0 … 4095",
        f"int pct = map(raw, {DRY_RAW}, {WET_RAW}, 0, 100);",
        f"if (pct < {ON_PCT}) pumping = true;",
        f"if (pct >= {OFF_PCT}) pumping = false;",
        "if (pumping) {",
        f"  digitalWrite(26, HIGH); delay({BURST_S * 1000});",
        f"  digitalWrite(26, LOW);  delay({SOAK_S * 1000});   // soak",
        "}"]


# ---------- long video
def long(v, out):
    v.free("This pot checks its own soil, waters itself in short bursts, and shows the moisture on your phone over Wi-Fi. "
           "By the end you will have the wiring, the calibration, the eight lines of logic, a sample table and the viva answers.", [
        Frame(texts=[T("Dry soil → pump ON", 70, 200, 64, "acc")], image=(cimg(out), 820, 320, 1060)),
        Frame(texts=[T("Wet soil → pump OFF", 70, 200, 64, "fg"), T("ESP32 • capacitive sensor • relay", 70, 310, 46, "mut")],
              image=(cimg(out, dry=False), 820, 320, 1060), weight=1.3)])
    v.focus("The sensor is a capacitive soil sensor. Its two copper areas are sealed under a coating, so nothing corrodes. "
            "Wet soil raises the capacitance, and its analog output voltage falls. That output goes to G P I O thirty four, an analog input of the E S P thirty two.",
            "Capacitive Soil Sensor", [
        (cimg(out, "sensor"), "!No bare metal in the soil → no corrosion (unlike a 2-prong probe)"),
        (cimg(out, "aout"), "AOUT → GPIO34 (ADC, input only)"),
        (cimg(out, "esp"), "!12-bit ADC: 0 … 4095 • wetter = LOWER number")])
    v.focus("The E S P thirty two cannot drive a relay coil directly, so G P I O twenty six drives a B C five four seven through one kilo ohm. "
            "The transistor switches the five volt relay, the diode catches the coil's voltage spike, and the relay contact runs the pump.",
            "Relay Driver + Pump", [
        (cimg(out, "rb"), f"GPIO26 HIGH (3.3 V) → 1 kΩ → base {I_B * 1e3:.1f} mA"),
        (cimg(out, "q"), f"!BC547 switches the {I_COIL * 1e3:.0f} mA relay coil"),
        (cimg(out, "diode"), "1N4007 across the coil → protects transistor + ESP32"),
        (cimg(out, "pump"), "!Relay contact → 5 V pump ON")])
    v.reveal("You need an E S P thirty two board, a capacitive soil sensor, a B C five four seven relay driver or a relay module, a small five volt pump, and a one ampere, five volt adaptor. About five to six hundred rupees.",
             "Components (≈ ₹500–600)", [
        "!ESP32 dev board (Wi-Fi + 12-bit ADC)", "Capacitive soil moisture sensor (v1.2 type)",
        "BC547 + 1 kΩ + 1N4007 + 5 V relay (or a relay module)", "5 V mini submersible pump + pipe",
        f"!5 V adaptor ≥ 1 A (peak ≈ {I_TOTAL:.2f} A)"], size=34)
    v.reveal("Calibrate first. Hold the sensor in air and note the reading, about two nine five zero here. Then dip it in water up to the line, about one two five zero. "
             "Moisture percent is dry minus reading, divided by dry minus wet. Every sensor is different, so never copy these numbers blindly.", "Calibration", [
        f"!Air (0 %) → {DRY_RAW}   •   Water (100 %) → {WET_RAW}",
        f"Moisture % = ({DRY_RAW} − raw) / ({DRY_RAW} − {WET_RAW}) × 100",
        f"Example: raw 2420 → {pct(2420):.0f} %   •   raw 1880 → {pct(1880):.0f} %",
        f"!{ON_PCT} % ↔ raw {RAW_ON}   •   {OFF_PCT} % ↔ raw {RAW_OFF}"], size=34)
    v.free("Here is the logic. Read the A D C, convert it to percent. Below thirty five percent, start watering. At sixty percent or more, stop. "
           "Between the two, keep doing whatever you were doing. That gap is hysteresis, and it stops the pump from clicking on and off.", [
        Frame(texts=[T("The logic (Arduino IDE)", 70, 150, 54, "acc")] + [T(l, 90, 260 + i * 78, 36, "fg", weight="Medium") for i, l in enumerate(CODE[:4])]),
        Frame(texts=[T("The logic (Arduino IDE)", 70, 150, 54, "acc")] + [T(l, 90, 260 + i * 78, 36, "acc" if i in (2, 3) else "fg", weight="Medium") for i, l in enumerate(CODE)]
              + [T(f"Gap {ON_PCT} → {OFF_PCT} % = hysteresis", 1180, 330, 40, "acc")], weight=1.4)])
    v.reveal("Why bursts? Water takes time to reach the sensor. If the pump ran until the sensor read wet, the pot would overflow. "
             "So it pumps eight seconds, about one hundred sixty millilitres, then waits sixty seconds to soak, then checks again.", "Burst + Soak", [
        f"!Pump {BURST_S} s → ≈ {ML_BURST} mL (sample pump ≈ 1.2 L/min)", f"Wait {SOAK_S} s → water spreads to the sensor",
        "Read again → repeat until 60 %", "!Prevents overflow + flooding", "Add a max of 5 bursts per day as a safety limit"], size=34)
    v.table("Sample readings. In dry soil the reading is two four two zero, thirty one percent, so the pump starts. After two bursts it is fifty one percent, still inside the band, so it keeps going. "
            "After the third, sixty three percent, it stops. Next day at fifty five percent it stays off, thanks to hysteresis.",
            "Observation Table (sample readings)", ["Condition", "ADC raw", "Moisture", "Pumping", "Action"], ROWS,
            foot="Sample values for one sensor • calibrate yours in air and water", size=28)
    v.image("Over three days, the moisture slowly falls about one percent an hour. Each time it touches thirty five percent, the pump gives a few bursts up past sixty, and then it rests for about a day.",
            "Moisture vs Time", graph(out), box=(140, 210, 1640))
    v.reveal("The numbers. G P I O at three point three volts through one kilo ohm gives two point six milliamperes of base current. "
             "The coil needs seventy one milliamperes, so with a gain of a hundred we need only zero point seven, almost four times margin. The whole board peaks near half an ampere, so use a one ampere adaptor.", "Calculation", [
        f"!I_B = (3.3 − 0.7) / 1 kΩ = {I_B * 1e3:.1f} mA", f"I_coil = 5 V / 70 Ω = {I_COIL * 1e3:.0f} mA → need ≥ {I_B_NEED * 1e3:.2f} mA (β ≥ 100)",
        f"Margin = {OVERDRIVE:.1f}× → transistor fully ON", f"!Supply: {I_ESP_PEAK} + {I_COIL:.2f} + {I_PUMP} = {I_TOTAL:.2f} A → use ≥ 1 A"], size=33)
    v.reveal("Common mistakes. Using an A D C two pin, like G P I O four, which stops working when Wi-Fi is on. Running the pump from the three volt pin. No diode. No calibration. And pushing the sensor in past its line.", "Common Mistakes", [
        "!ADC2 pins (GPIO 0, 2, 4, 12–15, 25–27) can't read analog with Wi-Fi on → use ADC1 (GPIO 32–39)",
        "Pump on the 3V3 pin → ESP32 resets", "No 1N4007 across the coil → transistor dies",
        "No calibration → wrong %", "!Sensor pushed in past its line → electronics get wet"], size=30)
    v.reveal("Viva questions. Why capacitive and not resistive? No corrosion. Why G P I O thirty four? It is on A D C one, which works with Wi-Fi. "
             "What is hysteresis? Two thresholds so the pump doesn't chatter. Why a transistor? The pin gives only milliamperes. And why the diode? To absorb the coil's back E M F.", "Viva Questions", [
        "Q1. Capacitive vs resistive? → no exposed metal, no corrosion", "Q2. Why GPIO34? → ADC1 works while Wi-Fi is on",
        f"Q3. Hysteresis? → ON < {ON_PCT} %, OFF ≥ {OFF_PCT} %, no chatter", "Q4. Why BC547? → coil 71 mA ≫ safe GPIO current",
        "!Q5. Why 1N4007? → absorbs back-EMF when the coil turns off"], size=32)
    v.outro("If you need a minor project that actually works on demo day, subscribe, there is a new build every day. "
            "Next up: Starlink just got its licence confirmed in India, so how does satellite internet from space really work? The link is on screen.",
            "How Starlink Works", "550 km vs 35,786 km • phased-array dish")


# ---------- Short
def short(v, out):
    v.free("This pot waters itself, and you can check it from your phone.", [
        Frame(texts=[T("POT WATERS", 540, 330, 120, "fg", "mm"), T("ITSELF", 540, 480, 130, "acc", "mm")],
              image=(cimg(out, label=False), 20, 760, 1040))])
    v.focus("A capacitive sensor gives the E S P thirty two a number. Below thirty five percent, a transistor clicks the relay and the pump runs for eight seconds.",
            None, [(cimg(out, "sensor", zoom=True, label=False), "!Sensor → moisture %"),
                   (cimg(out, "esp", zoom=True, label=False), "!< 35 % → GPIO26 HIGH"),
                   (cimg(out, "q", zoom=True, label=False), "!Transistor → relay"),
                   (cimg(out, "pump", zoom=True, label=False), "!Pump 8 s, then soak")], size=52)
    v.free("It stops at sixty, not thirty five, so it never chatters. Full video and free PDF on the channel. And the pot is drying again…", [
        Frame(texts=[T("ON below 35 %", 540, 600, 96, "red", "mm"), T("OFF at 60 %", 540, 780, 110, "acc", "mm"),
                     T("= hysteresis", 540, 950, 76, "mut", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "Aim"), ("p", "To build an automatic plant watering system that measures soil moisture with a capacitive sensor and an ESP32, waters the plant "
                            "in short pump bursts with hysteresis, and shows the moisture on a phone over Wi-Fi."),
        ("h", "Components"), ("bullets", ["ESP32 dev board (DevKit V1)", "Capacitive soil moisture sensor (v1.2 type, 3.3–5 V)",
                                         "BC547 NPN transistor, 1 kΩ base resistor, 1N4007 diode, 5 V relay (or a ready relay module)",
                                         "5 V mini submersible pump with silicone pipe", "5 V, ≥ 1 A USB adaptor; jumper wires"]),
        ("h", "Working"), ("p", "The sensor's copper areas form a capacitor with the soil as part of the dielectric. Water has a much higher dielectric constant than dry soil, "
                                "so wetter soil raises the capacitance and the sensor's analog output voltage falls. The ESP32 reads it on GPIO34 (ADC1, 12-bit, 0–4095). "
                                f"After a two-point calibration (air = {DRY_RAW}, water = {WET_RAW}) the reading is converted to a percentage. "
                                f"Below {ON_PCT} % the firmware starts watering: GPIO26 goes HIGH, the BC547 saturates and energises the relay, and the pump runs for {BURST_S} s. "
                                f"It then waits {SOAK_S} s for the water to spread and reads again, repeating until the moisture reaches {OFF_PCT} %. "
                                "Two different thresholds (hysteresis) stop the pump from switching rapidly near one value. The 1N4007 across the coil absorbs the "
                                "back-EMF when the relay turns off. A small web server on the ESP32 shows the moisture and last watering time on any phone on the same Wi-Fi."),
        ("h", "Circuit Diagram"), ("image", cimg(out, light=True), 170, None),
        ("h", "Program logic (Arduino IDE)"), ("bullets", [l.replace("<", "&lt;") for l in CODE]),
        ("table", "Observation table (sample readings)", ["Condition", "ADC raw", "Moisture", "Pumping", "Action"], ROWS, None,
         "Sample values for one sensor. Readings differ between sensors, soils and supply voltages, so calibrate each sensor."),
        ("h", "Graph"), ("image", graph(out, light=True), 165),
        ("h", "Calculations"), ("bullets", [f"Moisture % = ({DRY_RAW} − raw) / ({DRY_RAW} − {WET_RAW}) × 100; e.g. raw 2420 → {pct(2420):.1f} %",
                                           f"Thresholds in raw counts: {ON_PCT} % → {RAW_ON}, {OFF_PCT} % → {RAW_OFF}",
                                           f"Base current: (3.3 − 0.7) V / 1 kΩ = {I_B * 1e3:.1f} mA",
                                           f"Coil current: 5 V / 70 Ω = {I_COIL * 1e3:.1f} mA; with β ≥ 100 the base needs ≥ {I_B_NEED * 1e3:.2f} mA → margin {OVERDRIVE:.1f}×",
                                           f"Water per burst: {FLOW_ML_S} mL/s × {BURST_S} s = {ML_BURST} mL (sample pump)",
                                           f"Supply: Wi-Fi peak {I_ESP_PEAK} A + coil {I_COIL:.3f} A + pump {I_PUMP} A ≈ {I_TOTAL:.2f} A → use ≥ 1 A"]),
        ("h", "Precautions"), ("bullets", ["Use an ADC1 pin (GPIO32–39); ADC2 pins cannot be read while Wi-Fi is active.",
                                          "Never power the pump or relay from the 3V3 pin; use the 5 V supply.",
                                          "Fit the flyback diode with its band towards +5 V.",
                                          "Insert the sensor only up to its marked line; seal the top edge with hot glue or nail polish.",
                                          "Keep the pump fully under water; running dry damages it.",
                                          "Add a maximum number of bursts per day so a failed sensor cannot flood the pot."]),
        ("h", "Viva Questions"), ("qa", [("Why a capacitive sensor instead of a two-prong resistive probe?", "No exposed metal in the soil, so it does not corrode and the reading stays stable."),
                                        ("Why GPIO34 for the sensor?", "It is on ADC1, which keeps working when Wi-Fi is on; ADC2 is used by the Wi-Fi driver."),
                                        ("What is hysteresis here?", f"Separate ON ({ON_PCT} %) and OFF ({OFF_PCT} %) thresholds that prevent rapid relay chatter."),
                                        ("Why water in bursts?", "Water takes time to reach the sensor; continuous pumping would overshoot and overflow."),
                                        ("Why is a transistor needed to drive the relay?", f"The coil needs about {I_COIL * 1e3:.0f} mA, far more than a GPIO should supply."),
                                        ("What is the ADC resolution of the ESP32?", "12 bits, i.e. 4096 levels (0–4095).")]),
    ]
