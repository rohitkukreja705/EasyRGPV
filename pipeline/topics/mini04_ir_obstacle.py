"""Mini Project 04: IR obstacle detector (IR LED + photodiode + LM358 comparator + indicator LED)."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Mini04_IR_Obstacle",
    tag="MINI PROJECTS  •  04  •  IR OBSTACLE DETECTOR",
    stag="MINI PROJECT • 04",
    pdf_title="Mini Project 04: IR Obstacle Detector",
    pdf_sub="EasyRGPV • Mini Projects • Theory notes",
)

# ---------- data: simple reflected-IR model (sample values; real range depends on surface and pot setting)
VCC, R_LOAD, V_TH = 5.0, 47e3, 0.60          # photodiode load 47 kΩ, comparator threshold set by the 10 kΩ pot
R_IR, VF_IR = 220, 1.2
I_IR = (VCC - VF_IR) / R_IR                   # IR LED current
VOH, VF_LED, R_LED = 3.5, 2.0, 330            # LM358 output high ≈ Vcc − 1.5 V
I_LED = (VOH - VF_LED) / R_LED


def i_pd(d_cm):            # µA: 2 µA ambient + reflected part falling with distance²
    return 2 + 1500 / d_cm ** 2


def v_a(d_cm): return min(i_pd(d_cm) * 1e-6 * R_LOAD, VCC - 0.2)


D_RANGE = float(np.sqrt(1500 / (V_TH / R_LOAD * 1e6 - 2)))   # distance where V_A = V_TH
DIST = [5, 10, 12, 15, 20, 30]
ROWS = [[d, f"{i_pd(d):.1f}", f"{v_a(d):.2f}", "ON" if v_a(d) > V_TH else "OFF"] for d in DIST]


def selfcheck():
    assert 10 < D_RANGE < 15, D_RANGE
    assert 0.015 < I_IR < 0.02 and 0.003 < I_LED < 0.006
    assert v_a(10) > V_TH > v_a(15)


# ---------- circuit
SPOTS = {"ir": (120, 300, 70), "pd": (340, 230, 70), "pot": (540, 350, 75), "op": (720, 300, 95), "led": (980, 330, 70)}
XA, YA, YB = 340, 330, 380


def draw(sc, obstacle=True, label=True):
    on = obstacle
    # rail
    sc.wire((120, 70), (980, 70), color="red"); sc.vcc(120, 70, "+5 V")
    # IR LED branch
    sc.wire((120, 70), (120, 110)); sc.resistor_v(120, 110, 230, "220 Ω"); sc.led((120, 250), (120, 350), "red", on=True)
    sc.text(178, 300, "IR LED", 14, "acc"); sc.wire((120, 350), (120, 470)); sc.gnd(120, 470)
    # photodiode: cathode to +5 V (reverse biased), anode to node A, 47k to GND
    sc.wire((340, 70), (340, 170)); sc.diode((340, 290), (340, 170), "acc" if on else "fg")
    for j in (0, 1): sc.arrow((260 + j * 14, 190 + j * 16), (300 + j * 14, 214 + j * 16), "acc" if on else "mut")
    sc.text(370, 220, "Photodiode", 14); sc.wire((340, 290), (340, YA)); sc.dot(340, YA)
    sc.resistor_v(340, YA + 20, 450, "47 kΩ"); sc.wire((340, YA), (340, YA + 20)); sc.gnd(340, 450)
    sc.text(325, YA - 8, "A", 17, "meter", "rb", "Bold")
    # pot divider -> B
    sc.wire((540, 70), (540, 300)); sc.resistor_v(540, 300, YB - 10, "VR 10k"); sc.dot(540, YB)
    sc.wire((540, YB - 10), (540, YB)); sc.resistor_v(540, YB, 470, None, side="l"); sc.gnd(540, 470)
    sc.text(525, YB - 8, "B", 17, "meter", "rb", "Bold")
    # comparator
    yt, yb, (xo, yo) = sc.opamp(660, 240, 420, "LM358")
    sc.wire((340, YA), (420, YA), (420, 285), color="meter"); sc.hop(420, 660, 285, 540, color="meter")
    sc.wire((540, YB), (600, YB), (600, 375), (660, 375), color="meter")
    # output LED
    sc.wire((xo, yo), (900, yo)); sc.resistor_h(900, 980, yo, None); sc.text(940, yo - 30, "330 Ω", 13, "fg", "mm")
    sc.wire((980, yo), (980, 300)); sc.led((980, 300), (980, 400), "grn", on=on); sc.wire((980, 400), (980, 470)); sc.gnd(980, 470)
    sc.text(1030, 350, "LED", 14, "grn")
    if label:
        d = 10 if on else 20
        sc.text(30, 530, f"Obstacle at {d} cm:  V_A = {v_a(d):.2f} V  vs  V_B = {V_TH:.2f} V  →  LED " + ("ON" if on else "OFF"),
                17, "acc" if on else "meter")


def cimg(out, hl=None, zoom=False, light=False, label=True, obstacle=True):
    tag = f"{hl}_{int(zoom)}_{int(light)}_{int(label)}_{int(obstacle)}"
    return schem.render(draw, f"{out}/circ_{tag}.png", SPOTS, hl=hl, zoom=zoom, light=light, label=label, obstacle=obstacle)


def graph(out, light=False, size=(11, 5)):
    p = MPL_LIGHT if light else MPL_DARK
    d = np.linspace(4, 35, 200); va = [v_a(x) for x in d]
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    ax.plot(d, va, color=p["line"], lw=3, label="V_A (photodiode node)")
    ax.axhline(V_TH, color=p["acc"], lw=2, ls="--", label=f"V_B threshold = {V_TH} V")
    ax.axvline(D_RANGE, color=p["red"], lw=1.5, ls=":")
    ax.text(D_RANGE + 0.5, 2.0, f"detects up to ≈{D_RANGE:.0f} cm", color=p["red"], fontsize=13)
    ax.set_xlabel("Obstacle distance (cm)"); ax.set_ylabel("Voltage (V)"); ax.set_ylim(0, 3.2)
    ax.legend(facecolor=p["bg"], labelcolor=p["fg"], edgecolor=p["fg"])
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


# ---------- long video
def long(v, out):
    v.free("Put your hand ten centimetres in front of it, and the LED turns on. Move it away, and it turns off. No microcontroller, no code. "
           "By the end, you will know every part, the exact values, and the viva answers.", [
        Frame(texts=[T("Hand at 10 cm → LED ON", 70, 200, 76, "grn")], image=(cimg(out), 820, 320, 1060)),
        Frame(texts=[T("Hand at 20 cm → LED OFF", 70, 200, 76, "red"), T("No code. No Arduino.", 70, 320, 56, "fg")],
              image=(cimg(out, obstacle=False), 820, 320, 1060), weight=1.4)])
    v.focus("The IR LED sends invisible infrared light forward. A two hundred twenty ohm resistor keeps its current near seventeen milliamperes. "
            "When an object is close, the light bounces back onto the photodiode.", "How It Senses", [
        (cimg(out, "ir"), f"!IR LED: (5 − 1.2) / 220 ≈ {I_IR * 1000:.0f} mA, invisible light"),
        (cimg(out, "pd"), "!Photodiode is reverse biased: more IR → more current")])
    v.focus("The photodiode current flows through the forty seven kilo ohm resistor, so node A rises when light comes back. "
            "The pot sets node B, the threshold, at zero point six volts. The L M three five eight compares them. "
            "If A is higher than B, the output goes high and the green LED glows.", "The Decision", [
        (cimg(out, "pd"), "V_A = I × 47 kΩ (more reflection → higher V_A)"),
        (cimg(out, "pot"), f"!Pot sets threshold V_B = {V_TH} V (this sets the range)"),
        (cimg(out, "op"), "!LM358 comparator: V_A > V_B → output HIGH"),
        (cimg(out, "led"), f"Output LED via 330 Ω ≈ {I_LED * 1000:.1f} mA")])
    v.reveal("Here is what you need. An IR LED and a photodiode, or a ready IR pair. An L M three five eight, a ten kilo ohm pot, "
             "resistors of two hundred twenty ohms, forty seven kilo ohms and three hundred thirty ohms, one LED, and a five volt supply.",
             "Components (≈ ₹60)", ["IR LED + photodiode (or an IR transmitter–receiver pair)", "LM358 op-amp IC  •  10 kΩ preset (pot)",
                                   "Resistors: 220 Ω, 47 kΩ, 330 Ω  •  1 LED", "!5 V supply (USB or 7805 from a 9 V battery)",
                                   "Breadboard + jumper wires"], size=38)
    v.table("These are sample readings from a simple model. At five centimetres, node A is near three volts. At twelve centimetres it falls "
            "to about the threshold. Beyond that the LED stays off. Your real range depends on the surface and the pot.",
            "Distance vs Output (sample readings)", ["Distance (cm)", "I_pd (µA)", "V_A (V)", "LED"], ROWS,
            foot=f"Threshold V_B = {V_TH} V  →  range ≈ {D_RANGE:.0f} cm")
    v.image("The blue curve is node A. Where it crosses the yellow threshold line, about twelve centimetres, is your detection range. "
            "Turn the pot down to lower the threshold, and the range increases.", "Range = where V_A crosses V_B", graph(out), box=(140, 210, 1640))
    v.reveal("Common mistakes. Photodiode connected the wrong way round. Sunlight or a tube light falling on the sensor. "
             "No barrier between the IR LED and photodiode, so light leaks sideways. And black objects, which absorb infrared and are hard to detect.",
             "Common Mistakes", ["!Photodiode forward biased: it must be reverse biased", "Sunlight / tube light on the sensor (ambient IR)",
                                 "No black tube between IR LED and photodiode: side leakage", "Black surfaces absorb IR: shorter range"], size=38)
    v.reveal("Viva questions. Why reverse bias the photodiode? Its current then depends on light. What does the pot do? It sets the threshold, "
             "so the range. Why can't we see the IR LED? Its light is around nine hundred forty nanometres, beyond red. "
             "Tip: your phone camera can see it glow.", "Viva Questions", [
        "Q1. Why is the photodiode reverse biased? → current depends on the light falling on it", "Q2. What does the 10 kΩ pot do? → sets V_B, i.e. the range",
        "Q3. Role of LM358 here? → comparator, not amplifier", "Q4. Why is IR invisible? → ≈940 nm, beyond red (~700 nm)",
        "!Tip: point a phone camera at the IR LED: you'll see it glow"], size=34)
    v.outro("If this helps you build your mini project, subscribe. A new project comes every day. Next up: a rain alarm, "
            "with one transistor and a buzzer. The link is on screen.", "Rain Alarm", "One transistor, one buzzer, zero code")


# ---------- Short
def short(v, out):
    v.free("Hand at ten centimetres, LED on. At twenty, off. No code.", [
        Frame(texts=[T("10 cm → ON", 540, 360, 110, "grn", "mm"), T("20 cm → OFF", 540, 500, 110, "red", "mm")],
              image=(cimg(out, label=False), 20, 760, 1040))])
    v.focus("The IR LED shines. The photodiode catches the bounce. The L M three five eight compares it with the pot.", None, [
        (cimg(out, "ir", zoom=True), "!IR LED shines"), (cimg(out, "pd", zoom=True), "!Photodiode catches the bounce"),
        (cimg(out, "op", zoom=True), "!LM358 compares with the pot")], size=52)
    v.free("Turn the pot, and you change the range. Full circuit and free PDF on the channel. Hand at ten centimetres…", [
        Frame(texts=[T("Pot = Range", 540, 650, 130, "acc", "mm"), T(f"≈ {D_RANGE:.0f} cm here", 540, 830, 80, "fg", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "Aim"), ("p", "To build an IR obstacle detector that turns an LED on when an object comes within a set distance, without a microcontroller."),
        ("h", "Components"), ("bullets", ["IR LED + photodiode (or IR transmitter–receiver pair)", "LM358 dual op-amp IC", "10 kΩ preset (pot)",
                                         "Resistors: 220 Ω, 47 kΩ, 330 Ω", "LED (any colour)", "5 V supply, breadboard, wires"]),
        ("h", "Working"), ("p", f"The IR LED emits ≈940 nm infrared light; its current is (5 − 1.2) / 220 ≈ {I_IR * 1000:.0f} mA. "
                                "Light reflected by a nearby object falls on the reverse-biased photodiode, whose current rises with the light. "
                                "That current through 47 kΩ sets the voltage at node A. The 10 kΩ pot sets a reference V<sub>B</sub>. "
                                "The LM358 works as a <b>comparator</b>: when V<sub>A</sub> &gt; V<sub>B</sub> its output goes high and lights the LED."),
        ("h", "Circuit Diagram"), ("image", cimg(out, light=True), 170, None),
        ("table", "Distance vs Output (sample readings, simple model)", ["Distance (cm)", "I_pd (µA)", "V_A (V)", "LED"], ROWS, None,
         f"Model: I = 2 + 1500/d² µA. Threshold V_B = {V_TH} V gives a range of about {D_RANGE:.0f} cm. Real range depends on surface colour and pot setting."),
        ("h", "Graph"), ("image", graph(out, light=True), 165),
        ("h", "Calculations"), ("bullets", [f"IR LED current = (5 − 1.2) / 220 = {I_IR * 1000:.1f} mA", f"Output LED current = (3.5 − 2.0) / 330 = {I_LED * 1000:.1f} mA",
                                           f"Range: V_A = V_B → I = {V_TH} / 47 kΩ = {V_TH / R_LOAD * 1e6:.1f} µA → d ≈ {D_RANGE:.1f} cm"]),
        ("h", "Precautions"), ("bullets", ["Keep the photodiode reverse biased (cathode to +5 V).", "Shield the sensor from sunlight and tube lights.",
                                          "Put a small black tube or tape between IR LED and photodiode.", "Adjust the pot slowly while testing with your hand."]),
        ("h", "Viva Questions"), ("qa", [("Why is the photodiode reverse biased?", "In reverse bias its current is set by the light falling on it."),
                                        ("What is the role of the LM358?", "It works as a comparator: output high when V_A exceeds V_B."),
                                        ("How do you change the range?", "Turn the pot to change V_B; lower V_B means a longer range."),
                                        ("Why can't we see IR light?", "Its wavelength (~940 nm) is longer than red (~700 nm)."),
                                        ("Why are black objects hard to detect?", "They absorb most of the infrared instead of reflecting it.")]),
    ]


# ---------- Hindi audio track (one line per long-video scene, Devanagari Hinglish, same meaning, similar length)
HINDI = [
    "हाथ को दस सेंटीमीटर पर लाओ, और एल ई डी जल जाएगी। हाथ हटाओ, तो बुझ जाएगी। ना माइक्रोकंट्रोलर, ना कोड। "
    "इस वीडियो के आखिर तक आपको हर पार्ट, सही वैल्यूज़, और वाइवा के जवाब पता होंगे।",
    "आई आर एल ई डी आगे की तरफ इनविज़िबल इन्फ्रारेड लाइट भेजती है। दो सौ बीस ओम का रेज़िस्टर करंट को लगभग सत्रह मिलीएम्पियर रखता है। "
    "जब कोई चीज़ पास होती है, तो लाइट टकरा कर फोटोडायोड पर वापस आती है।",
    "फोटोडायोड का करंट सैंतालीस किलो ओम रेज़िस्टर से बहता है, तो लाइट वापस आने पर नोड ए का वोल्टेज बढ़ता है। "
    "पॉट से नोड बी, यानी थ्रेशोल्ड, शून्य दशमलव छह वोल्ट पर सेट होता है। एल एम तीन पांच आठ दोनों को कंपेयर करता है। "
    "अगर ए, बी से ज़्यादा है, तो आउटपुट हाई होता है और हरी एल ई डी जलती है।",
    "आपको चाहिए: एक आई आर एल ई डी और फोटोडायोड, या रेडी आई आर पेयर। एक एल एम तीन पांच आठ, दस किलो ओम का पॉट, "
    "दो सौ बीस ओम, सैंतालीस किलो ओम और तीन सौ तीस ओम के रेज़िस्टर, एक एल ई डी, और पांच वोल्ट सप्लाई।",
    "ये एक सिंपल मॉडल से सैंपल रीडिंग्स हैं। पांच सेंटीमीटर पर नोड ए लगभग तीन वोल्ट है। बारह सेंटीमीटर पर ये थ्रेशोल्ड के आसपास आ जाता है। "
    "उसके आगे एल ई डी बंद रहती है। असली रेंज सरफेस और पॉट पर डिपेंड करती है।",
    "नीली लाइन नोड ए है। जहां ये पीली थ्रेशोल्ड लाइन को काटती है, लगभग बारह सेंटीमीटर, वही आपकी रेंज है। "
    "पॉट से थ्रेशोल्ड कम करोगे, तो रेंज बढ़ जाएगी।",
    "कॉमन गलतियां। फोटोडायोड उल्टा लगा देना। सेंसर पर धूप या ट्यूबलाइट पड़ना। आई आर एल ई डी और फोटोडायोड के बीच कोई बैरियर ना होना, "
    "तो लाइट साइड से लीक होती है। और काली चीज़ें, जो इन्फ्रारेड सोख लेती हैं, मुश्किल से डिटेक्ट होती हैं।",
    "वाइवा सवाल। फोटोडायोड रिवर्स बायस क्यों? तब इसका करंट लाइट पर डिपेंड करता है। पॉट क्या करता है? थ्रेशोल्ड सेट करता है, यानी रेंज। "
    "आई आर एल ई डी दिखती क्यों नहीं? इसकी लाइट लगभग नौ सौ चालीस नैनोमीटर है, लाल से आगे। "
    "टिप: फोन कैमरा से देखो, ये चमकती दिखेगी।",
    "अगर इससे आपका मिनी प्रोजेक्ट बनाने में मदद मिली, तो सब्सक्राइब करो। रोज़ नया प्रोजेक्ट आता है। "
    "अगला वीडियो: रेन अलार्म, एक ट्रांज़िस्टर और बज़र के साथ। लिंक स्क्रीन पर है।",
]
