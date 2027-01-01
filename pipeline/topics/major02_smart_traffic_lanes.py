"""Major Project 02: Smart lane-based traffic management — 4-way junction model, 3 IR sensors per approach (12 / 36 / 60 m scaled),
Arduino Mega sets each green from the queue: cars = metres / 6, green = max(10, 2 + 2·cars) s (≤ 40), amber 3 s, empty lanes skipped,
emergency override on D2. Compared with a fixed 30 s plan (cycle 132 s). LED 220 Ω → 13.6 mA."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Major02_Smart_Lane_Traffic",
    tag="MAJOR PROJECTS  •  02  •  SMART LANE-BASED TRAFFIC MANAGEMENT",
    stag="MAJOR PROJECT • 02",
    pdf_title="Major Project 02: Smart Lane-Based Traffic Management (Density-Based Signal with IR Sensors + Arduino Mega)",
    pdf_sub="EasyRGPV • Major Projects • Theory notes",
)

# ---------- data
SENS_M = (12, 36, 60)                 # sensor distance from stop line (m, model scaled 1 cm = 1 m)
CAR_M, HEADWAY, LOST = 6, 2, 2        # m per queued car, s per car crossing, start-up lost time (s)
G_MIN, G_MAX, AMBER, FIXED = 10, 40, 3, 30
LANES = "NESW"
def cars(level): return 0 if level == 0 else SENS_M[level - 1] // CAR_M
def green(level): return min(G_MAX, max(G_MIN, LOST + HEADWAY * cars(level)))


def plan(levels):
    """levels per lane N,E,S,W → (greens dict, cycle). Empty lanes skipped; all empty → every lane gets G_MIN."""
    if not any(levels): g = {l: G_MIN for l in LANES}
    else: g = {l: green(v) for l, v in zip(LANES, levels) if v}
    return g, sum(g.values()) + AMBER * len(g)


FIX_CYCLE = 4 * (FIXED + AMBER)
PEAK = (3, 1, 0, 2)
PG, PC = plan(PEAK)
WAIT = {l: PC - PG[l] for l in PG}    # longest red for a served lane
V_LED, R_LED = 2.0, 220
I_LED = (5 - V_LED) / R_LED * 1000
CASES = [("Peak, N heavy", PEAK), ("Night, all empty", (0, 0, 0, 0)), ("All full", (3, 3, 3, 3)), ("Light traffic", (1, 1, 1, 1))]


def gtxt(g): return " / ".join(str(g[l]) if l in g else "–" for l in LANES)


ROWS = [[n, "-".join(map(str, lv)), gtxt(plan(lv)[0]), plan(lv)[1], FIX_CYCLE] for n, lv in CASES]


def selfcheck():
    assert [cars(i) for i in range(4)] == [0, 2, 6, 10] and [green(i) for i in (1, 2, 3)] == [10, 14, 22]
    assert PG == {"N": 22, "E": 10, "W": 14} and PC == 55 and FIX_CYCLE == 132
    assert WAIT == {"N": 33, "E": 45, "W": 41} and FIX_CYCLE - FIXED == 102
    assert plan((0, 0, 0, 0))[1] == 52 and plan((3, 3, 3, 3))[1] == 100 and plan((1, 1, 1, 1))[1] == 52
    assert abs(I_LED - 13.64) < 0.01 and 4 * I_LED < 200        # one lit LED per head, well under the Mega's 200 mA total
    assert all(green(l) <= G_MAX for l in range(4))


# ---------- drawings
SPOTS = {"mega": (550, 280, 140), "ir": (150, 200, 90), "heads": (950, 250, 100), "emg": (150, 470, 70), "led": (950, 400, 70),
         "j_n": (580, 110, 110), "j_w": (370, 250, 110), "j_e": (730, 310, 90), "j_s": (520, 450, 80), "j_sig": (490, 220, 50)}


def draw(sc, stage="junction", levels=PEAK, active="N", label=True):
    if stage == "circuit":
        sc.wire((420, 60), (1060, 60), color="red"); sc.text(1060, 42, "+5 V (adaptor 2 A)", 14, "red", "rm")
        mega = sc.ic(420, 100, 260, 360, "Arduino Mega", pins_l=[(f"D{22 + 3 * i}–{24 + 3 * i}", 50 + 70 * i) for i in range(4)] + [("D2", 330)],
                     pins_r=[(f"D{34 + 3 * i}–{36 + 3 * i}", 50 + 70 * i) for i in range(4)])
        sc.wire((550, 60), (550, 100), color="red"); sc.dot(550, 60, "red")
        for i, l in enumerate(LANES):
            y = 150 + 70 * i
            sc.box(60, y - 28, 220, 56, f"IR × 3  lane {l}", color="acc" if l == active else "fg")
            sc.wire((280, y), mega[f"D{22 + 3 * i}–{24 + 3 * i}"])
            sc.box(840, y - 28, 220, 56, f"R Y G  head {l}", color="grn" if l == active else "fg")
            sc.wire(mega[f"D{34 + 3 * i}–{36 + 3 * i}"], (840, y))
        sc.box(60, 402, 220, 56, "Emergency RF rx", color="red"); sc.wire((280, 430), mega["D2"])
        sc.text(950, 440, "each LED: 220 Ω → 13.6 mA", 13, "mut", "mm")
        sc.text(150, 110, "LOW when a car is in front", 13, "mut", "mm")
        if label: sc.text(30, 545, "12 sensor inputs + 12 LED outputs → Arduino Mega (an Uno has too few pins)", 17, "acc")
        return
    road = sc.c("mut")
    sc.d.rectangle([*sc.P(0, 220), *sc.P(1100, 340)], outline=road, width=2); sc.d.rectangle([*sc.P(490, 0), *sc.P(610, 560)], outline=road, width=2)
    for seg in (((0, 280), (490, 280)), ((610, 280), (1100, 280)), ((550, 0), (550, 220)), ((550, 340), (550, 560))): sc.wire(*seg, color="mut")
    k = 200 / 60                       # px per metre
    geo = {"N": ((580, 220), (0, -1)), "S": ((520, 340), (0, 1)), "W": ((490, 250), (-1, 0)), "E": ((610, 310), (1, 0))}
    for (l, ((x0, y0), (dx, dy))), lv in zip(geo.items(), [levels[LANES.index(c)] for c in geo]):
        for m in SENS_M:
            ox, oy = {"N": (30, 0), "S": (-30, 0), "W": (0, -26), "E": (0, 26)}[l]
            sc.dot(x0 + dx * m * k + ox, y0 + dy * m * k + oy, "red")
        for j in range(cars(lv)):
            a = 4 + j * CAR_M * k; b = a + 4.5 * k
            p0 = (x0 + dx * a, y0 + dy * a); p1 = (x0 + dx * b, y0 + dy * b)
            if dx == 0: sc.d.rectangle([*sc.P(x0 - 12, min(p0[1], p1[1])), *sc.P(x0 + 12, max(p0[1], p1[1]))], fill=sc.c("acc" if l == active else "fg"))
            else: sc.d.rectangle([*sc.P(min(p0[0], p1[0]), y0 - 12), *sc.P(max(p0[0], p1[0]), y0 + 12)], fill=sc.c("acc" if l == active else "fg"))
        g = plan(levels)[0].get(l)
        sx, sy = x0 + (-30 if l == "N" else 30 if l == "S" else 0), y0 + (30 if l == "W" else -30 if l == "E" else 0)
        X, Y = sc.P(sx, sy); r = sc.s(11); sc.d.ellipse([X - r, Y - r, X + r, Y + r], fill=sc.c("grn" if l == active else "red"))
        tx, ty = {"N": (700, 60), "S": (330, 500), "W": (120, 190), "E": (900, 380)}[l]
        sc.text(tx, ty, f"{l}: {cars(lv)} cars → " + (f"{g} s" if g else "skip"), 17, "acc" if l == active else "fg", "mm", "Bold")
    if label: sc.text(30, 545, "Red dots = IR sensors at 12 / 36 / 60 m • queue length → cars ÷ 6 m → green time", 17, "acc")


def cimg(out, hl=None, zoom=False, light=False, label=True, stage="junction", levels=PEAK, active="N"):
    tag = f"{stage}_{hl}_{int(zoom)}_{int(light)}_{int(label)}_{''.join(map(str, levels))}_{active}"
    return schem.render(draw, f"{out}/circ_{tag}.png", SPOTS, hl=hl, zoom=zoom, light=light, label=label, stage=stage, levels=levels, active=active)


def graph(out, light=False, size=(11, 5)):
    p = MPL_LIGHT if light else MPL_DARK
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    x = np.arange(3); lanes = ["N (10 cars)", "E (2 cars)", "W (6 cars)"]
    fix = [FIX_CYCLE - FIXED] * 3; sm = [WAIT[l] for l in "NEW"]
    b1 = ax.bar(x - 0.2, fix, 0.38, color=p["red"], label=f"Fixed 30 s plan (cycle {FIX_CYCLE} s)")
    b2 = ax.bar(x + 0.2, sm, 0.38, color=p["line"], label=f"Smart plan (cycle {PC} s)")
    for b in list(b1) + list(b2): ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 2, f"{b.get_height():.0f} s", ha="center", color=p["fg"], fontsize=12)
    ax.set_xticks(x); ax.set_xticklabels(lanes); ax.set_ylabel("Longest red wait (s)"); ax.set_ylim(0, 125)
    ax.legend(facecolor=p["bg"], labelcolor=p["fg"], edgecolor=p["fg"])
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


CODE = ["for (lane = 0; lane < 4; lane++) {",
        "  lvl = blocked2s(s1) + blocked2s(s2) + blocked2s(s3);  // 0–3",
        "  n = (lvl == 0) ? 0 : dist[lvl-1] / 6;                  // cars",
        f"  g = constrain(2 + 2*n, {G_MIN}, {G_MAX});  if (n == 0) continue;",
        f"  greenFor(lane, g);  amber({AMBER});                   // others red",
        "}   // D2 interrupt: emergency lane → amber now, then green"]


# ---------- long video
def long(v, out):
    v.free("North has ten cars waiting, South has none. A normal signal still gives both thirty seconds. This one gives North twenty two and skips South, "
           "so the longest wait drops from one hundred two seconds to forty five. By the end you'll have the model, the wiring, the code and the viva answers.", [
        Frame(texts=[T("Fixed timer: 102 s wait", 70, 200, 62, "red"), T("every lane 30 s, even empty ones", 70, 300, 40, "mut")], image=(cimg(out, label=False), 820, 300, 1060)),
        Frame(texts=[T("Smart: max 45 s", 70, 200, 62, "acc"), T("green time from the queue", 70, 300, 40, "mut")], image=(cimg(out, "j_n", label=False), 820, 300, 1060), weight=1.3)])
    v.focus("This is the junction model. Each approach has three I R sensors, at twelve, thirty six and sixty metres from the stop line, scaled down on the model. "
            "If only the first sensor is blocked, the queue is short. If all three are blocked, it stretches back sixty metres.", "The Junction & Sensors", [
        (cimg(out, "j_n"), "!North: all 3 sensors blocked → 60 m → 10 cars"),
        (cimg(out, "j_w"), "West: 2 sensors → 36 m → 6 cars"),
        (cimg(out, "j_e"), "East: 1 sensor → 12 m → 2 cars"),
        (cimg(out, "j_s"), "!South: no sensor blocked → skip this lane")])
    v.focus("The wiring. Twelve sensors and twelve signal lamps need twenty four pins, more than an Uno has, so we use an Arduino Mega. "
            "Sensors go to D twenty two to D thirty three, lamps to D thirty four onwards, and an emergency receiver to D two.", "Circuit", [
        (cimg(out, "ir", stage="circuit"), "!3 IR modules per lane → D22–D33 (LOW = car present)"),
        (cimg(out, "mega", stage="circuit"), "Arduino Mega runs the timing logic"),
        (cimg(out, "heads", stage="circuit"), "R-Y-G LEDs per lane → D34–D45 via 220 Ω"),
        (cimg(out, "emg", stage="circuit"), "!Emergency RF receiver → D2 interrupt")])
    v.reveal("The problem: fixed timers waste green time on empty roads while busy roads pile up. Parts cost about twelve hundred rupees: "
             "an Arduino Mega, twelve I R modules, twelve L E Ds with resistors, an R F module and a five volt adaptor.", "Problem & Components (≈ ₹1,200)", [
        "!Problem: fixed 30 s greens ignore how many cars are waiting", "Arduino Mega 2560 (54 digital pins)", "12 × IR obstacle modules (3 per lane)",
        "12 LEDs (R, Y, G × 4) + 220 Ω resistors", "433 MHz RF pair for the emergency override • 5 V 2 A adaptor"], size=34)
    v.reveal("The theory. A queued car takes about six metres of road. Once the light turns green, cars cross about one every two seconds, after a two second start up delay. "
             "So green time is two plus two times the number of cars, at least ten seconds and at most forty.", "Theory: Queue → Green Time", [
        f"!Cars waiting ≈ queue length ÷ {CAR_M} m", f"Green = {LOST} s start-up + {HEADWAY} s × cars", f"Limits: {G_MIN} s ≤ green ≤ {G_MAX} s • amber {AMBER} s",
        f"12 m → 2 cars → {green(1)} s  •  36 m → 6 → {green(2)} s", f"!60 m → 10 cars → {green(3)} s  •  empty lane → skipped"], size=34)
    v.free("The code loops through the four lanes. A sensor counts only if it stays blocked for two seconds, so a moving car is ignored. "
           "Then it turns the level into cars and green time, skips empty lanes, and the emergency input can cut in at any moment.", [
        Frame(texts=[T("The code (Arduino IDE)", 70, 150, 54, "acc")] + [T(l, 80, 250 + i * 80, 30, "fg", weight="Medium") for i, l in enumerate(CODE[:3])]),
        Frame(texts=[T("The code (Arduino IDE)", 70, 150, 54, "acc")] + [T(l, 80, 250 + i * 80, 30, "acc" if i in (1, 3, 5) else "fg", weight="Medium") for i, l in enumerate(CODE)]
              + [T("blocked ≥ 2 s = queued, not passing", 1000, 900, 38, "acc")], weight=1.4)])
    v.table("Test results. At peak, North twenty two, East ten, South skipped, West fourteen: a fifty five second cycle instead of one thirty two. "
            "At night with every lane empty, each still gets ten seconds, in case a sensor misses a car. With every lane full, the cycle is one hundred seconds.",
            "Observation Table (sample test cases)", ["Case", "Queue N-E-S-W", "Green N/E/S/W (s)", "Cycle (s)", "Fixed (s)"], ROWS,
            foot="Queue level 0–3 = sensors blocked • cycle = greens + 3 s amber per served lane", size=29)
    v.image("Here is the real gain, the longest red wait. With fixed timers every lane can wait one hundred two seconds. With the smart plan at peak, "
            "North waits thirty three, East forty five and West forty one.", "Longest Red Wait: Fixed vs Smart", graph(out), box=(140, 200, 1640))
    v.reveal("The calculations. Fixed cycle is four times thirty three, one hundred thirty two seconds. The smart cycle adds twenty two, ten and fourteen, plus three ambers, fifty five. "
             "Each lamp takes five minus two volts over two twenty ohms, about thirteen point six milliamps, and only four lamps are on at once.", "Calculation", [
        f"Fixed cycle = 4 × ({FIXED} + {AMBER}) = {FIX_CYCLE} s → wait {FIX_CYCLE - FIXED} s",
        f"!Smart cycle = 22 + 10 + 14 + 3 × {AMBER} = {PC} s", f"Wait N = {PC} − 22 = {WAIT['N']} s • E = {WAIT['E']} s • W = {WAIT['W']} s",
        f"LED current = (5 − 2) / 220 = {I_LED:.1f} mA", f"!4 lamps lit → {4 * I_LED:.1f} mA (Mega pin ≤ 20 mA each)"], size=33)
    v.reveal("Common mistakes. Counting a moving car as a queue, so add the two second check. Letting one lane keep the green forever, so cap it at forty. "
             "Skipping a lane forever when its sensor fails. Powering twelve sensors from the board's regulator. And sunlight blinding the I R modules.", "Common Mistakes", [
        "!No 2 s check → every passing car looks like a queue", f"No {G_MAX} s cap → one busy road starves the rest",
        "Stuck sensor never reports → lane skipped forever → add a max-skip rule", "12 IR modules on the Mega's 5 V pin → use the adaptor",
        "!Direct sunlight blinds IR modules → shade them / use break-beam"], size=31)
    v.reveal("Viva questions. Why an Arduino Mega? Twenty four input output pins. Why three sensors per lane? Three queue levels. Why a minimum green? Pedestrians and missed cars. "
             "Why a maximum? Fairness to other roads. How does the emergency override work? An interrupt on D two.", "Viva Questions", [
        "Q1. Why Mega, not Uno? → 12 inputs + 12 outputs", "Q2. Why 3 sensors? → 3 queue levels: 12 / 36 / 60 m",
        f"Q3. Why min {G_MIN} s? → safety, missed cars, pedestrians", f"Q4. Why max {G_MAX} s? → other lanes don't starve",
        "!Q5. Emergency? → RF receiver on D2 interrupt → amber, then green"], size=32)
    v.outro("If this saved your major project, subscribe, there's a new build or tech story every day. "
            "Next up: from January, your bank may stop sending an S M S for payments up to five hundred rupees, so how do you still catch fraud? The link is on screen.",
            "No SMS Under ₹500?", "how bank alerts work + staying safe")


# ---------- Short
def short(v, out):
    v.free("Ten cars waiting. Zero on the other road. Why do both get thirty seconds?", [
        Frame(texts=[T("10 cars vs 0", 540, 330, 150, "acc", "mm"), T("SAME 30 s GREEN?", 540, 480, 78, "red", "mm")],
              image=(cimg(out, label=False), 20, 760, 1040))])
    v.focus("Three sensors per road measure the queue. Sixty metres means about ten cars, so North gets twenty two seconds. South is empty, so it's skipped.",
            None, [(cimg(out, "j_n", zoom=True, label=False), "!60 m → 10 cars → 22 s"),
                   (cimg(out, "j_s", zoom=True, label=False), "!Empty → skip")], size=52)
    v.free("Longest wait: one hundred two seconds down to forty five. Full build and free PDF on the channel, subscribe. Ten cars waiting…", [
        Frame(texts=[T("102 s → 45 s", 540, 640, 120, "acc", "mm"), T("longest red wait", 540, 820, 70, "fg", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "Problem Statement"), ("p", f"Fixed-time signals give every approach the same green (here {FIXED} s) whether ten cars are waiting or none. "
                                         "This project builds a junction model whose Arduino Mega measures the queue on each approach with three IR sensors and "
                                         "sets each green time from the queue, skips empty approaches and lets an emergency vehicle take priority."),
        ("h", "Components"), ("bullets", ["Arduino Mega 2560", "12 × IR obstacle-sensor modules (3 per approach; output LOW when an object is in front)",
                                         "4 signal heads: red, yellow, green LEDs with 220 Ω resistors", "433 MHz RF transmitter/receiver pair (emergency override on D2)",
                                         "5 V 2 A adaptor, junction model board, toy cars"]),
        ("h", "Junction Layout"), ("image", cimg(out, light=True), 165, None),
        ("h", "Circuit / Block Diagram"), ("image", cimg(out, light=True, stage="circuit"), 165, None),
        ("h", "Working"), ("p", f"Sensors sit {SENS_M[0]}, {SENS_M[1]} and {SENS_M[2]} m (scaled) from each stop line. A sensor counts only if it stays blocked for 2 s, "
                                f"so a moving car is ignored. The number of blocked sensors (0–3) gives the queue length; at about {CAR_M} m per queued car this is 0, 2, 6 or 10 cars. "
                                f"Cars discharge about one per {HEADWAY} s after a {LOST} s start-up loss, so green = {LOST} + {HEADWAY} × cars, limited to {G_MIN}–{G_MAX} s. "
                                f"Each green is followed by {AMBER} s amber. Empty approaches are skipped; if all are empty every approach gets {G_MIN} s so a missed car is never stranded. "
                                "The RF receiver drives an interrupt on D2: the current green goes amber and the emergency approach turns green."),
        ("h", "Program logic"), ("bullets", [l.replace("<", "&lt;").replace(">", "&gt;").replace("&&", "&amp;&amp;") for l in CODE]),
        ("table", "Observation table (sample test cases)", ["Case", "Queue N-E-S-W", "Green N/E/S/W (s)", "Cycle (s)", "Fixed (s)"], ROWS, None,
         "Queue level = number of sensors blocked ≥ 2 s. Sample model results."),
        ("h", "Graph: longest red wait"), ("image", graph(out, light=True), 160),
        ("h", "Calculations"), ("bullets", [f"Fixed cycle = 4 × ({FIXED} + {AMBER}) = {FIX_CYCLE} s; longest red = {FIX_CYCLE} − {FIXED} = {FIX_CYCLE - FIXED} s",
                                           f"Peak (N 10, E 2, S 0, W 6 cars): greens = {green(3)}, {green(1)}, skip, {green(2)} s",
                                           f"Smart cycle = 22 + 10 + 14 + 3 × {AMBER} = {PC} s ({(1 - PC / FIX_CYCLE) * 100:.0f} % shorter)",
                                           f"Longest red: N {WAIT['N']} s, E {WAIT['E']} s, W {WAIT['W']} s",
                                           f"LED current = (5 − {V_LED}) / {R_LED} = {I_LED:.1f} mA; 4 lamps lit = {4 * I_LED:.1f} mA"]),
        ("h", "Precautions"), ("bullets", ["Power the 12 IR modules from the adaptor, not the Mega's regulator; common ground.",
                                          "Shade the IR modules from sunlight and set each module's sensitivity potentiometer.",
                                          f"Always enforce minimum ({G_MIN} s) and maximum ({G_MAX} s) greens and an amber after every green.",
                                          "Add a rule that no lane is skipped more than a few cycles in a row (a stuck or dead sensor).",
                                          "Never show two conflicting greens: switch the old lane to red before the new green."]),
        ("h", "Presentation Tips (Major Project)"), ("bullets", ["Demo the same traffic twice: fixed timer, then smart plan, and time the waits.",
                                                                "Show the queue → cars → green formula and the wait graph.",
                                                                "Future scope: camera + vehicle counting, linking nearby junctions (green wave), cloud dashboard."]),
        ("h", "Viva Questions"), ("qa", [("Why an Arduino Mega?", "12 sensor inputs and 12 LED outputs need 24 I/O pins; an Uno has 20."),
                                        ("How is queue length measured?", "By how many of the three sensors on an approach stay blocked for at least 2 s."),
                                        ("Why minimum and maximum green?", "Minimum for safety and missed vehicles; maximum so other approaches are not starved."),
                                        ("What is start-up lost time?", "The delay before the first cars react and accelerate after green, about 2 s here."),
                                        ("How does the emergency override work?", "An RF signal triggers an interrupt on D2; the current green ends with amber and the emergency lane gets green."),
                                        ("What if a sensor fails?", "A max-skip rule and the all-empty fallback give every lane at least a minimum green.")]),
    ]
