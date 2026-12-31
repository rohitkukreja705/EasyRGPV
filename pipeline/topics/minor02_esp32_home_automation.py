"""Minor Project 02: ESP32 home automation — phone browser → Wi-Fi → ESP32 web server → GPIO26/27 → BC547 + 5 V relays → 230 V bulb & fan;
state saved in flash (survives a power cut), relay contact rating vs load current, isolation between 5 V and mains."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Minor02_ESP32_Home_Automation",
    tag="MINOR PROJECTS  •  02  •  ESP32 HOME AUTOMATION",
    stag="MINOR PROJECT • 02",
    pdf_title="Minor Project 02: ESP32 Home Automation (Phone Web App + Relays for a Bulb and a Fan)",
    pdf_sub="EasyRGPV • Minor Projects • Theory notes",
)

# ---------- data
VGPIO, VBE, RB = 3.3, 0.7, 1e3
I_B = (VGPIO - VBE) / RB
R_COIL, VRELAY, BETA_MIN = 70.0, 5.0, 100
I_COIL = VRELAY / R_COIL
I_B_NEED = I_COIL / BETA_MIN
MARGIN = I_B / I_B_NEED
I_ESP = 0.24                                    # ESP32 Wi-Fi transmit peak
I_5V = I_ESP + 2 * I_COIL
V_MAINS, RATING, DERATE = 230, 10.0, 0.8        # SRD-05VDC type contact: 10 A 250 VAC; keep ≤ 80 %
SAFE_A = RATING * DERATE
SAFE_W = SAFE_A * V_MAINS
LOADS = [("9 W LED bulb", 9), ("75 W fan", 75), ("1,000 W heater", 1000), ("1,500 W iron", 1500), ("2,000 W geyser", 2000)]
LOAD_A = [(n, w, w / V_MAINS) for n, w in LOADS]
IP = "192.168.1.50"

EVENTS = [("Power on", "—"), ("Tap Light ON", "/L1/on"), ("Tap Fan ON", "/L2/on"), ("Tap Light OFF", "/L1/off"),
          ("Power cut, back", "saved state"), ("Tap All OFF", "/all/off")]


def run_events():
    l1 = l2 = False; saved = (False, False); rows = []
    for name, url in EVENTS:
        if url == "/L1/on": l1 = True
        elif url == "/L1/off": l1 = False
        elif url == "/L2/on": l2 = True
        elif url == "/all/off": l1 = l2 = False
        elif url == "saved state": l1, l2 = saved
        saved = (l1, l2)
        rows.append([name, url, "HIGH" if l1 else "LOW", "HIGH" if l2 else "LOW", "ON" if l1 else "OFF", "ON" if l2 else "OFF"])
    return rows


ROWS = run_events()


def selfcheck():
    assert abs(I_B - 2.6e-3) < 1e-9 and abs(I_COIL - 0.0714) < 1e-3 and 3.5 < MARGIN < 3.8
    assert 0.35 < I_5V < 0.4 and SAFE_A == 8.0 and SAFE_W == 1840
    a = {n: x for n, _, x in LOAD_A}
    assert a["9 W LED bulb"] < 0.04 and a["75 W fan"] < 0.33 and a["1,500 W iron"] < SAFE_A < a["2,000 W geyser"] < RATING
    assert ROWS[4][4:] == ["OFF", "ON"] and ROWS[2][4:] == ["ON", "ON"] and ROWS[-1][4:] == ["OFF", "OFF"]


# ---------- circuit
SPOTS = {"esp": (190, 280, 125), "rb1": (375, 230, 45), "q1": (455, 230, 60), "relay1": (455, 110, 45), "d1": (395, 110, 40),
         "q2": (685, 370, 60), "relay2": (685, 180, 45), "contact1": (890, 110, 45), "lamp": (890, 280, 50), "fan": (1010, 370, 50),
         "iso": (800, 270, 70), "phone": (110, 250, 95), "router": (330, 250, 95), "server": (560, 250, 100), "gpio": (790, 250, 95)}


def draw(sc, l1=True, l2=False, stage="circuit", label=True):
    if stage == "net":
        for x, (t, sub, c) in zip((30, 250, 470, 700, 920), [("Phone", "browser, no app", "fg"), ("Wi-Fi router", "home network", "fg"),
                                                             ("ESP32", "web server", "acc"), ("GPIO26", "goes HIGH", "acc"), ("Relay", "bulb ON", "grn")]):
            sc.box(x, 200, 160 if x < 920 else 150, 100, t, sub=sub, color=c)
        for a, b in ((190, 250), (410, 470), (630, 700), (860, 920)): sc.arrow((a, 250), (b, 250), "acc")
        sc.text(550, 120, f"Tap a button → browser asks  http://{IP}/L1/on", 22, "acc", "mm", "Bold")
        sc.text(550, 380, "ESP32 matches the path /L1/on → runs your code → digitalWrite(26, HIGH)", 17, "fg", "mm")
        sc.text(550, 420, "then sends back the page with the new state", 15, "mut", "mm")
        if label: sc.text(30, 545, "Same Wi-Fi only; for control from anywhere, add a cloud service (MQTT / Blynk)", 17, "acc")
        return
    sc.wire((50, 60), (760, 60), color="red"); sc.text(50, 40, "+5 V (adaptor ≥ 1 A)", 15, "red")
    ep = sc.ic(80, 130, 220, 300, "ESP32", pins_l=[("VIN", 40), ("GND", 260)], pins_r=[("GPIO26", 100), ("GPIO27", 240)])
    sc.text(190, 320, f"web page {IP}", 11, "mut", "mm")
    sc.wire(ep["VIN"], (50, 60)); sc.wire(ep["GND"], (50, 440)); sc.gnd(50, 440)
    # channel 1
    sc.resistor_h(330, 420, 230, "1 kΩ"); c1, e1 = sc.npn(420, 230, "Q1"); sc.gnd(*e1)
    sc.relay(455, 60, 160, 890, on=l1, label="Relay 1"); sc.wire((455, 160), c1); sc.dot(455, 160)
    sc.wire((455, 160), (395, 160)); sc.diode((395, 160), (395, 60)); sc.dot(395, 60); sc.dot(455, 60); sc.text(383, 110, "1N4007", 11, "mut", "rm")
    # channel 2
    sc.wire(ep["GPIO27"], (560, 370)); sc.resistor_h(560, 650, 370, "1 kΩ"); c2, e2 = sc.npn(650, 370, "Q2"); sc.gnd(*e2)
    sc.relay(685, 60, 300, 1010, on=l2, label="Relay 2"); sc.wire((685, 300), c2); sc.dot(685, 300)
    sc.wire((685, 300), (620, 300)); sc.diode((620, 300), (620, 60)); sc.dot(620, 60); sc.dot(685, 60)
    # isolation line
    for y in range(30, 500, 24): sc.wire((800, y), (800, y + 12), color="red")
    sc.text(620, 495, "5 V side", 15, "mut", "mm"); sc.text(955, 495, "230 V AC: DANGER", 15, "red", "mm", "Bold")
    # mains side
    sc.wire((850, 30), (1060, 30), color="red"); sc.text(1060, 15, "L  230 V AC", 13, "red", "rm")
    sc.switch_v(890, 30, 190, closed=l1); sc.wire((890, 30), (890, 30)); sc.lamp_v(890, 190, 370, on=l1, label="Bulb")
    sc.switch_v(1010, 30, 330, closed=l2); sc.motor_v(1010, 330, 420, on=l2, label="Fan")
    sc.wire((890, 370), (890, 450)); sc.wire((1010, 420), (1010, 450)); sc.wire((850, 450), (1060, 450)); sc.text(1060, 467, "N", 13, "fg", "rm")
    if label:
        msg = (f"/L1/on → GPIO26 HIGH → Q1 ON → relay 1 closes → bulb ON" if l1 and not l2 else
               "Both relays ON: bulb + fan" if l1 and l2 else "Fan only: GPIO27 HIGH → relay 2" if l2 else "All OFF: both GPIOs LOW")
        sc.text(30, 545, msg, 17, "acc")


def cimg(out, hl=None, zoom=False, light=False, label=True, l1=True, l2=False, stage="circuit"):
    tag = f"{stage}_{hl}_{int(zoom)}_{int(light)}_{int(label)}_{int(l1)}{int(l2)}"
    return schem.render(draw, f"{out}/circ_{tag}.png", SPOTS, hl=hl, zoom=zoom, light=light, label=label, l1=l1, l2=l2, stage=stage)


def graph(out, light=False, size=(11, 5)):
    p = MPL_LIGHT if light else MPL_DARK
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    names = [n for n, _, _ in LOAD_A]; amps = [a for _, _, a in LOAD_A]
    cols = [p["line"] if a <= SAFE_A else p["red"] for a in amps]
    ax.barh(names, amps, color=cols)
    for i, a in enumerate(amps): ax.text(a + 0.12, i, f"{a:.2f} A", va="center", color=p["fg"], fontsize=12)
    ax.axvline(RATING, color=p["red"], lw=1.5, ls="--"); ax.axvline(SAFE_A, color=p["acc"], lw=1.5, ls="--")
    ax.text(RATING + 0.1, -0.75, "contact rating 10 A", color=p["red"], fontsize=11, ha="left")
    ax.text(SAFE_A - 0.1, -0.75, f"safe ≤ 8 A (≈ {SAFE_W:,.0f} W)", color=p["acc"], fontsize=11, ha="right")
    ax.set_xlabel("Current at 230 V  (I = P / V)"); ax.set_xlim(0, 12.5); ax.set_ylim(-1.1, 4.6)
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


CODE = ["WiFi.begin(SSID, PASS);              // join home Wi-Fi",
        'server.on("/L1/on",  []{ set(26, HIGH); });',
        'server.on("/L1/off", []{ set(26, LOW);  });',
        'server.on("/L2/on",  []{ set(27, HIGH); });',
        "server.begin();     // page at http://" + IP,
        "loop(): server.handleClient();",
        'set(): digitalWrite + prefs.putBool("L1", s)'
        ]


# ---------- long video
def long(v, out):
    v.free("Tap a button on your phone, and a real bulb across the room turns on. No app store, no paid service, just an E S P thirty two and two relays. "
           "By the end you will have the wiring, the web logic, a test table, the safety numbers and the viva answers.", [
        Frame(texts=[T("Phone tap → bulb ON", 70, 200, 64, "acc")], image=(cimg(out), 820, 300, 1060)),
        Frame(texts=[T("Phone tap → fan ON", 70, 200, 64, "fg"), T("ESP32 • 2 relays • Wi-Fi web page", 70, 310, 44, "mut")],
              image=(cimg(out, l1=True, l2=True), 820, 300, 1060), weight=1.3)])
    v.focus("Here is the path. Your phone's browser opens the E S P's address on the home Wi-Fi. Tapping Light ON asks for the page slash L one slash on. "
            "The E S P thirty two runs a small web server. It matches that path, sets G P I O twenty six high, and sends the page back.",
            "Phone → Wi-Fi → ESP32 → Relay", [
        (cimg(out, "phone", stage="net"), "!The 'app' is just a web page in the phone browser"),
        (cimg(out, "router", stage="net"), f"Router gives the ESP32 an address, e.g. {IP}"),
        (cimg(out, "server", stage="net"), "!Web server: path /L1/on → your function runs"),
        (cimg(out, "gpio", stage="net"), "GPIO26 HIGH → relay driver")])
    v.focus("Each channel is a B C five four seven driving a five volt relay through one kilo ohm. The diode across each coil catches the spike when it switches off. "
            "The relay contact is on the other side of the red line, switching two hundred thirty volts for the bulb and the fan.",
            "Two Relay Channels", [
        (cimg(out, "rb1"), f"GPIO26 → 1 kΩ → base current {I_B * 1e3:.1f} mA"),
        (cimg(out, "q1"), f"!Q1 switches the {I_COIL * 1e3:.0f} mA coil (a GPIO can't)"),
        (cimg(out, "d1"), "1N4007 across each coil → kills the turn-off spike"),
        (cimg(out, "iso"), "!Red line = isolation: 5 V side never touches 230 V"),
        (cimg(out, "fan", l2=True), "GPIO27 → Q2 → relay 2 → fan")])
    v.reveal("You need an E S P thirty two board, two B C five four seven drivers with relays, or a ready two channel relay module, a five volt one ampere adaptor, "
             "a bulb holder, and a small fan. For your first test, switch a twelve volt L E D strip instead of mains.", "Components (≈ ₹700)", [
        "!ESP32 dev board (Wi-Fi built in)", "2 × (BC547 + 1 kΩ + 1N4007 + 5 V relay) — or a 2-channel relay module",
        f"5 V adaptor ≥ 1 A (needs ≈ {I_5V:.2f} A)", "Bulb holder + 9 W LED bulb, small fan, enclosure, fuse",
        "!First test: switch a 12 V LED strip, not 230 V"], size=33)
    v.free("The code is short. Join the Wi-Fi. Tell the server which path runs which function. Start it. Then in the loop, keep answering requests. "
           "Each set function also saves the state in flash, so after a power cut the lights come back the way you left them.", [
        Frame(texts=[T("The code (Arduino IDE)", 70, 150, 54, "acc")] + [T(l, 90, 250 + i * 76, 34, "fg", weight="Medium") for i, l in enumerate(CODE[:5])]),
        Frame(texts=[T("The code (Arduino IDE)", 70, 150, 54, "acc")] + [T(l, 90, 250 + i * 76, 34, "acc" if i >= 5 else "fg", weight="Medium") for i, l in enumerate(CODE)]
              + [T("flash = survives power cut", 1250, 870, 38, "acc")], weight=1.4)])
    v.table("Test it like this. At power on both pins are low and everything is off. Light on makes G P I O twenty six high. Fan on adds G P I O twenty seven. "
            "Light off drops only twenty six. After a power cut, the saved state brings the fan back. All off clears both.",
            "Observation Table (sample test)", ["Action", "Request", "GPIO26", "GPIO27", "Bulb", "Fan"], ROWS,
            foot=f"Phone and ESP32 on the same Wi-Fi • address {IP} is an example", size=29)
    v.image("Now the safety number. Current equals power divided by voltage. A nine watt bulb takes only thirty nine milliamperes, and the fan about a third of an ampere. "
            "The relay says ten amperes, but stay under eight. So a two thousand watt geyser, at eight point seven amperes, is too much for this relay.",
            "Can this relay switch it?", graph(out), box=(140, 200, 1640))
    v.reveal("The driver numbers. Three point three volts minus zero point seven, over one kilo ohm, gives two point six milliamperes. "
             "The coil needs seventy one milliamperes, so with a gain of a hundred we need just zero point seven one. That is almost four times margin. "
             "Both coils plus Wi-Fi need under half an ampere.", "Calculation", [
        f"!I_B = (3.3 − 0.7) / 1 kΩ = {I_B * 1e3:.1f} mA", f"I_coil = 5 V / 70 Ω = {I_COIL * 1e3:.0f} mA → need ≥ {I_B_NEED * 1e3:.2f} mA",
        f"Margin = {MARGIN:.1f}× → transistor fully ON", f"5 V supply: {I_ESP} + 2 × {I_COIL:.3f} = {I_5V:.2f} A → use ≥ 1 A",
        f"!Relay: 8 A × 230 V ≈ {SAFE_W:,.0f} W max (geyser {2000 / V_MAINS:.1f} A → no)"], size=32)
    v.reveal("Common mistakes. Touching the mains side while it is plugged in. Using a ready relay module that is active low, so it turns on when the pin goes low. "
             "Using pins like G P I O zero, two, twelve or fifteen, which disturb boot. Forgetting the fuse. And expecting it to work from outside your Wi-Fi.", "Common Mistakes", [
        "!Working on 230 V while plugged in → unplug, use an enclosure + fuse",
        "Many relay modules are active-LOW → LOW = ON; set the pin HIGH at start",
        "GPIO 0, 2, 12, 15 are boot pins → relay clicks or board won't boot",
        "No diode across the coil → transistor dies", "!Local IP works only on the same Wi-Fi"], size=30)
    v.reveal("Viva questions. What protocol does the phone use? H T T P over Wi-Fi. Why a transistor? The coil needs seventy one milliamperes. "
             "Why the diode? It absorbs the back E M F. What does the relay give you? Isolation between five volts and mains. And how does it remember? Flash memory, using Preferences.", "Viva Questions", [
        "Q1. Phone ↔ ESP32? → HTTP requests over Wi-Fi (web server)", f"Q2. Why BC547? → coil {I_COIL * 1e3:.0f} mA ≫ safe GPIO current",
        "Q3. Why 1N4007? → absorbs back-EMF at turn-off", "Q4. Why a relay? → isolation between 5 V and 230 V",
        "!Q5. After a power cut? → state saved in flash (Preferences)"], size=32)
    v.outro("If your minor project review is coming up, subscribe, there is a new working build every day. "
            "Next up: a smart dustbin that opens its lid when your hand comes close, using an ultrasonic sensor. The link is on screen.",
            "Ultrasonic Smart Dustbin", "hand near → lid opens • no touch")


# ---------- Short
def short(v, out):
    v.free("Tap your phone, and this bulb turns on. No app store, just a web page.", [
        Frame(texts=[T("PHONE TAP", 540, 330, 120, "fg", "mm"), T("BULB ON", 540, 480, 130, "acc", "mm")],
              image=(cimg(out, label=False), 20, 760, 1040))])
    v.focus("The E S P thirty two runs a tiny web server. The tap asks for slash L one slash on, pin twenty six goes high, a transistor clicks the relay.",
            None, [(cimg(out, "server", stage="net", zoom=True, label=False), "!ESP32 = web server"),
                   (cimg(out, "q1", zoom=True, label=False), "!/L1/on → GPIO26 HIGH"),
                   (cimg(out, "relay1", zoom=True, label=False), "!Transistor → relay"),
                   (cimg(out, "lamp", zoom=True, label=False), "!Relay → 230 V bulb")], size=52)
    v.free("But keep it under eight amperes, so no geyser on this relay. Full video and free PDF on the channel, subscribe. Now tap again…", [
        Frame(texts=[T("Relay: 10 A", 540, 600, 96, "fg", "mm"), T("Use ≤ 8 A", 540, 780, 110, "acc", "mm"),
                     T("geyser 8.7 A = NO", 540, 950, 76, "red", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "Aim"), ("p", "To build a two-channel home automation system in which an ESP32 web server, opened in a phone browser on the home Wi-Fi, switches a "
                            "230 V bulb and a fan through transistor-driven relays, and remembers the last state after a power cut."),
        ("h", "Components"), ("bullets", ["ESP32 dev board (DevKit V1)", "2 × BC547, 2 × 1 kΩ, 2 × 1N4007, 2 × 5 V relays (10 A 250 VAC contacts) — or a 2-channel relay module",
                                         "5 V, ≥ 1 A adaptor", "Bulb holder with 9 W LED bulb, small fan, 2 A fuse, insulated enclosure, terminal blocks",
                                         "For bench testing: 12 V LED strip and 12 V adaptor instead of mains"]),
        ("h", "Working"), ("p", f"The ESP32 joins the home Wi-Fi and gets an IP address (here {IP}). It runs a web server that serves a page with buttons. "
                                "Tapping a button makes the browser send an HTTP GET request such as /L1/on. The server matches the path and calls a handler, which "
                                "writes GPIO26 HIGH. Through the 1 kΩ resistor the BC547 saturates, the relay coil energises and its contact closes, completing the "
                                "230 V circuit to the bulb. GPIO27 drives the second channel for the fan. The 1N4007 across each coil absorbs the back-EMF at turn-off. "
                                "The relay provides galvanic isolation: the 5 V control side and the mains side share no electrical connection. Each handler also stores "
                                "the state in flash using the Preferences library, so after a power cut the outputs are restored. A local IP address works only on the "
                                "same network; control from outside needs a cloud broker such as MQTT or a service such as Blynk."),
        ("h", "Circuit Diagram"), ("image", cimg(out, light=True), 170, None),
        ("h", "Block Diagram"), ("image", cimg(out, light=True, stage="net"), 170, None),
        ("h", "Program outline (Arduino IDE)"), ("bullets", [l.replace("<", "&lt;") for l in CODE]),
        ("table", "Observation table (sample test)", ["Action", "Request", "GPIO26", "GPIO27", "Bulb", "Fan"], ROWS, None,
         "Sample test sequence. With an active-LOW relay module the GPIO levels are inverted."),
        ("h", "Load current vs relay rating"), ("image", graph(out, light=True), 165),
        ("h", "Calculations"), ("bullets", [f"Base current: (3.3 − 0.7) V / 1 kΩ = {I_B * 1e3:.1f} mA",
                                           f"Coil current: 5 V / 70 Ω = {I_COIL * 1e3:.1f} mA; with β ≥ 100 the base needs ≥ {I_B_NEED * 1e3:.2f} mA → margin {MARGIN:.1f}×",
                                           f"5 V supply: {I_ESP} A (Wi-Fi peak) + 2 × {I_COIL:.3f} A = {I_5V:.2f} A → use ≥ 1 A",
                                           "Load current I = P / V: " + "; ".join(f"{n} → {a:.2f} A" for n, _, a in LOAD_A),
                                           f"Keep ≤ 80 % of the 10 A rating = {SAFE_A:.0f} A ≈ {SAFE_W:,.0f} W resistive; larger loads need a contactor"]),
        ("h", "Precautions"), ("bullets", ["Unplug before touching any wiring; put the mains side in a closed, insulated box with a fuse.",
                                          "Test first with a 12 V load; move to 230 V only under supervision.",
                                          "Check whether your relay module is active-LOW; set the pin to its OFF level before pinMode(OUTPUT).",
                                          "Avoid boot-strapping pins (GPIO 0, 2, 12, 15) and flash pins (GPIO 6–11) for relays.",
                                          "Fit the flyback diode with its band towards +5 V.", "Motors and fans draw a higher starting current; derate the contacts."]),
        ("h", "Viva Questions"), ("qa", [("How does the phone talk to the ESP32?", "The browser sends HTTP GET requests over Wi-Fi to the ESP32's web server."),
                                        ("Why is a transistor needed?", f"The coil needs about {I_COIL * 1e3:.0f} mA, far more than a GPIO pin should supply."),
                                        ("What does the flyback diode do?", "It gives the coil current a path at turn-off and clamps the back-EMF spike."),
                                        ("What is galvanic isolation?", "No direct electrical path between control and load circuits; the relay couples them magnetically."),
                                        ("How is the state kept after a power cut?", "It is saved in the ESP32's flash (Preferences / NVS) and read back at start-up."),
                                        ("Can it work from outside the home?", "Not with a local IP; it needs a cloud broker (MQTT) or a remote service.")]),
    ]
