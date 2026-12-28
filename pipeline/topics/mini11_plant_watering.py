"""Mini Project 11: Automatic plant watering without a microcontroller (soil probe divider + 2 × BC547 + relay + 5 V pump)."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Mini11_Plant_Watering",
    tag="MINI PROJECTS  •  11  •  AUTO PLANT WATERING",
    stag="MINI PROJECT • 11",
    pdf_title="Mini Project 11: Automatic Plant Watering without a Microcontroller (Soil Probe + 2 Transistors + Pump)",
    pdf_sub="EasyRGPV • Mini Projects • Theory notes",
)

# ---------- data
VCC, VBE, VCE_SAT = 9.0, 0.65, 0.2
R_S1, R_P = 1e3, 4.7e3                   # series protection + preset (set to 4.7 kΩ) from base to ground
R_C1, R_B2 = 10e3, 4.7e3                 # Q1 collector pull-up, Q2 base resistor
BETA_MIN, BETA = 110, 200                # BC547: hFE 110 (A grade) … 200+ typical
R_COIL = 400; I_COIL = VCC / R_COIL      # typical 9 V relay coil
I_PUMP = 0.2                             # typical 3–6 V mini submersible pump (check yours)


def vdiv(rs, rp=R_P): return VCC * rp / (rp + rs + R_S1)                   # open-circuit base divider
def r_threshold(rp=R_P): return rp * (VCC / VBE - 1) - R_S1                # soil R where the divider reaches VBE


def pump_on(rs, rp=R_P, beta=BETA):
    """transistor model: Q1 on with wet soil pulls Q2's base low; pump runs when Q2 can carry the relay coil"""
    vth, rth = vdiv(rs, rp), rp * (rs + R_S1) / (rp + rs + R_S1)
    ib1 = max(0.0, (vth - VBE) / rth)
    x0 = (VCC * R_B2 + VBE * R_C1) / (R_C1 + R_B2)                        # Q1 off: node set by pull-up + Q2 base
    x = max(VCE_SAT, x0 - beta * ib1 * R_C1 * R_B2 / (R_C1 + R_B2))
    ib2 = max(0.0, (x - VBE) / R_B2)
    return beta * ib2 >= I_COIL


R_TH = r_threshold()
IB2 = (VCC - VBE) / (R_C1 + R_B2)        # Q2 base current with Q1 off (dry soil)
IB2_NEED = I_COIL / BETA_MIN
IC1 = (VCC - VCE_SAT) / R_C1; IB1_NEED = IC1 / BETA_MIN
CASES = [("Just watered", 5e3), ("Moist", 20e3), ("Drying", 50e3), ("Dry", 100e3), ("Very dry", 300e3)]
ROWS = [[n, f"{r / 1e3:.0f} kΩ", f"{vdiv(r):.2f} V", "ON" if vdiv(r) > VBE else "OFF", "ON" if pump_on(r) else "OFF"] for n, r in CASES]
PRESETS = [2.2e3, 4.7e3, 10e3]
PROWS = [[f"{p / 1e3:.1f} kΩ", f"{r_threshold(p) / 1e3:.0f} kΩ", s] for p, s in zip(PRESETS, ["waters only when very dry (cactus)", "this build (most pot plants)", "keeps soil wetter (seedlings)"])]


def selfcheck():
    assert 58e3 < R_TH < 61e3
    assert [r[4] for r in ROWS] == ["OFF", "OFF", "OFF", "ON", "ON"]
    assert [r[3] for r in ROWS] == ["ON", "ON", "ON", "OFF", "OFF"]
    for b in (BETA_MIN, BETA, 400):                     # switching point barely depends on the transistor's gain
        lo = min(r for r in np.geomspace(1e3, 1e6, 2000) if pump_on(r, beta=b))
        assert abs(lo - R_TH) / R_TH < 0.06, (b, lo)
    assert IB2 > 2.5 * IB2_NEED                         # Q2 saturates with margin
    assert vdiv(5e3) > VBE and (vdiv(5e3) - VBE) / (R_P * 6e3 / 10.7e3) > 10 * IB1_NEED
    assert abs(I_COIL - 0.0225) < 1e-9


# ---------- circuit
SPOTS = {"probe": (150, 125, 65), "rp": (150, 365, 60), "q1": (325, 300, 75), "pull1": (335, 130, 55), "q2": (585, 300, 75),
         "rb2": (475, 300, 55), "coil": (595, 140, 60), "diode": (520, 140, 45), "contact": (880, 140, 50), "pump": (880, 290, 60)}


def draw(sc, soil="dry", label=True):
    on = soil == "dry"
    sc.wire((60, 60), (700, 60), color="red"); sc.text(60, 40, "+9 V", 15, "red")
    # soil probe divider into Q1 base
    sc.probe_v(150, 60, 190, wet=not on); sc.resistor_v(150, 190, 280, "1 kΩ", side="l"); sc.wire((150, 280), (150, 300)); sc.dot(150, 300)
    sc.resistor_v(150, 300, 430, "4.7 kΩ", side="l"); sc.text(162, 410, "(10 k preset)", 11, "mut"); sc.gnd(150, 430)
    sc.wire((150, 300), (300, 300)); c1, e1 = sc.npn(300, 300, "Q1"); sc.wire(e1, (335, 400)); sc.gnd(335, 400)
    sc.resistor_v(335, 60, 200, "10 kΩ"); sc.wire((335, 200), c1); sc.dot(335, 200)
    # Q2 relay driver
    sc.wire((335, 200), (400, 200), (400, 300), (420, 300)); sc.resistor_h(420, 530, 300, "4.7 kΩ"); sc.wire((530, 300), (560, 300))
    c2, e2 = sc.npn(560, 300, "Q2"); sc.wire(e2, (595, 400)); sc.gnd(595, 400)
    sc.relay(595, 60, 215, 860, on=on, label="9 V relay"); sc.wire((595, 215), c2); sc.dot(595, 222)
    sc.wire((595, 222), (520, 222)); sc.diode((520, 222), (520, 60)); sc.dot(520, 60); sc.text(508, 120, "1N4007", 12, "mut", "rm")
    # pump on its own 5 V supply through the relay contact
    sc.vcc(880, 90, "+5 V pump supply"); sc.switch_v(880, 90, 190, closed=on); sc.motor_v(880, 190, 380, on=on, label="5 V pump")
    sc.gnd(880, 380); sc.text(930, 290, "water → plant" if on else "pump idle", 14, "acc" if on else "mut")
    if label:
        r = 100e3 if on else 20e3
        msg = (f"Dry soil ≈ 100 kΩ → base {vdiv(r):.2f} V < 0.65 V → Q1 OFF → Q2 ON → relay → pump ON" if on else
               f"Wet soil ≈ 20 kΩ → base divider {vdiv(r):.2f} V → Q1 ON → Q2 OFF → pump OFF")
        sc.text(30, 540, msg, 17, "acc" if on else "meter")


def cimg(out, hl=None, zoom=False, light=False, label=True, soil="dry"):
    tag = f"{hl}_{int(zoom)}_{int(light)}_{int(label)}_{soil}"
    return schem.render(draw, f"{out}/circ_{tag}.png", SPOTS, hl=hl, zoom=zoom, light=light, label=label, soil=soil)


def graph(out, light=False, size=(11, 5)):
    p = MPL_LIGHT if light else MPL_DARK
    rs = np.geomspace(2e3, 1e6, 400)
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    for rp, c in zip(PRESETS, (p["fg"], p["line"], p["acc"])):
        ax.plot(rs / 1e3, vdiv(rs, rp), color=c, lw=3 if rp == R_P else 1.8, label=f"preset {rp / 1e3:.1f} kΩ → pump ON above {r_threshold(rp) / 1e3:.0f} kΩ")
    ax.axhline(VBE, color=p["red"], lw=2, ls="--", label="0.65 V: Q1 switching point")
    ax.axvspan(R_TH / 1e3, 1e3, color=p["red"], alpha=0.10)
    ax.text(150, 2.2, "pump ON\n(this build)", color=p["red"], fontsize=13)
    ax.set_xscale("log"); ax.set_ylim(0, 4.5)
    ax.set_xlabel("Soil resistance between the probes (kΩ, log scale)"); ax.set_ylabel("Base divider voltage (V)")
    ax.legend(facecolor=p["bg"], labelcolor=p["fg"], edgecolor=p["fg"], loc="upper right", fontsize=10)
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


# ---------- long video
def long(v, out):
    v.free("When the soil in this pot gets dry, the pump switches on by itself, and it stops as soon as the water reaches the probe. No Arduino, just two transistors. "
           "By the end you will have the circuit, the threshold calculation, a sample table and the viva answers.", [
        Frame(texts=[T("Soil dry → pump ON", 70, 200, 64, "acc")], image=(cimg(out), 820, 320, 1060)),
        Frame(texts=[T("Soil wet → pump OFF", 70, 200, 64, "fg"), T("2 × BC547 • no code", 70, 310, 52, "mut")],
              image=(cimg(out, soil="wet"), 820, 320, 1060), weight=1.3)])
    v.focus("The sensor is just two metal probes pushed into the soil. Water carries current, so wet soil has low resistance, maybe twenty kilo ohms, "
            "and dry soil has high resistance, a hundred kilo ohms or more. The probe sits on top of a divider with a four point seven kilo ohm preset.",
            "Soil Probe = Resistor", [
        (cimg(out, "probe", soil="wet"), "!Wet soil: ions carry current → LOW resistance (≈ 20 kΩ)"),
        (cimg(out, "probe"), "Dry soil: few ions → HIGH resistance (≈ 100 kΩ +)"),
        (cimg(out, "rp", soil="wet"), f"!Divider: V = 9 × 4.7k / (4.7k + 1k + R_soil) → {vdiv(20e3):.2f} V when moist")])
    v.focus("Transistor Q one turns on when its base reaches about zero point six five volts. With moist soil the divider is well above that, so Q one conducts and pulls its collector "
            "almost to zero. That steals the base current of Q two, so Q two is off and the relay stays off.", "Wet Soil → Pump OFF", [
        (cimg(out, "q1", soil="wet"), "!Divider > 0.65 V → Q1 ON (saturated)"),
        (cimg(out, "pull1", soil="wet"), "Q1 pulls the 10 kΩ node down to ≈ 0.2 V"),
        (cimg(out, "q2", soil="wet"), "Q2 gets no base current → relay OFF → pump OFF")])
    v.focus("As the soil dries, the divider falls below zero point six five volts. Q one switches off, the ten kilo ohm resistor now feeds Q two's base, "
            "and Q two energises the relay. Its contact connects the five volt pump. The diode across the coil absorbs the voltage spike when the relay switches off.",
            "Dry Soil → Pump ON", [
        (cimg(out, "q1"), f"!Dry: divider {vdiv(100e3):.2f} V < 0.65 V → Q1 OFF"),
        (cimg(out, "rb2"), f"10 kΩ + 4.7 kΩ feed Q2: {IB2 * 1e3:.2f} mA base current"),
        (cimg(out, "coil"), f"Q2 ON → relay coil 9 V / 400 Ω = {I_COIL * 1e3:.1f} mA"),
        (cimg(out, "pump"), "!Relay contact → 5 V pump runs → water reaches the probe → OFF again"),
        (cimg(out, "diode"), "1N4007 across the coil: kills the switch-off spike")])
    v.reveal("You need two stainless steel probes, a one kilo ohm resistor and a ten kilo ohm preset, two B C five four seven transistors, ten kilo ohm and four point seven kilo ohm resistors, "
             "a nine volt relay with a one N four double zero seven diode, a small five volt submersible pump with tubing, and two supplies.",
             "Components (≈ ₹250)", [
        "!2 stainless-steel probes (or nails) in the soil", "1 kΩ + 10 kΩ preset (set ≈ 4.7 kΩ)", "2 × BC547 • 10 kΩ • 4.7 kΩ",
        "9 V relay + 1N4007 flyback diode", "!3–6 V submersible pump + tube + water tank", "9 V for the circuit • 5 V USB for the pump"], size=34)
    v.table("Sample readings. Just watered, moist and even drying soil keep the divider above zero point six five volts, so the pump stays off. "
            "At a hundred kilo ohms it falls to zero point four volts, Q one turns off and the pump runs. The switching point is near sixty kilo ohms.",
            "Observation Table (sample readings)", ["Soil", "R between probes", "Base divider", "Q1", "Pump"], ROWS,
            foot=f"Pump starts when R_soil > ≈ {R_TH / 1e3:.0f} kΩ  •  real values depend on soil and probe gap: measure yours", size=30)
    v.image("This graph shows why the preset matters. Each curve is the divider voltage for one preset setting. Where it crosses the red line at zero point six five volts, the pump switches. "
            "A smaller preset waters only very dry soil, a bigger one keeps the soil wetter.", "Setting the Dryness Level", graph(out), box=(140, 210, 1640))
    v.reveal("The calculation. The pump starts when the divider just falls to zero point six five volts. Rearranging gives R soil equals R p times nine over zero point six five minus one, "
             "minus one kilo ohm, about fifty nine kilo ohms. Q two gets zero point five seven milliamperes of base current, nearly three times what the relay needs.", "Calculation", [
        "!Switch point: 9 × Rp / (Rp + 1k + Rs) = 0.65 V",
        f"!Rs = Rp (9 / 0.65 − 1) − 1 kΩ = 4.7k × 12.85 − 1k = {R_TH / 1e3:.1f} kΩ",
        f"Q2 base: (9 − 0.65) / (10k + 4.7k) = {IB2 * 1e3:.2f} mA",
        f"Needed: {I_COIL * 1e3:.1f} mA / β(110) = {IB2_NEED * 1e3:.2f} mA → {IB2 / IB2_NEED:.1f}× margin, Q2 saturates",
        "Gain hardly matters: β 110 → 400 moves the switch point < 6 %"], size=31)
    v.reveal("Common mistakes. Plain iron nails rust within weeks, because direct current slowly eats one probe, so use stainless steel. Never run the pump dry. "
             "Put the probe near the plant roots, not right under the water outlet. Leave out the diode and the coil spike kills Q two. "
             "And if the probe is pulled out, the soil looks bone dry, so the pump never stops.", "Common Mistakes", [
        "!Iron nails + DC → electrolysis → rust in weeks: use stainless steel", "Pump running with an empty tank → burnt pump",
        "Probe right under the outlet → stops too early; too far → floods", "No 1N4007 → coil spike kills Q2",
        "!Probe pulled out = 'very dry' → pump never stops: keep it fixed"], size=31)
    v.reveal("Viva questions. Why does wet soil have lower resistance? Dissolved salts give ions that carry current. "
             "Why two transistors? Q one alone would switch the pump on for wet soil, Q two inverts it. Why the diode? To absorb the coil's spike. "
             "How do you change the dryness level? Turn the preset.", "Viva Questions", [
        "Q1. Why is wet soil a low resistance? → dissolved ions carry current", "Q2. Why two transistors? → Q2 inverts Q1: DRY = pump ON",
        f"Q3. Switching point? → divider = 0.65 V → Rs ≈ {R_TH / 1e3:.0f} kΩ", "Q4. Why a diode across the relay? → absorbs the back-EMF spike",
        "!Q5. Why a relay? → pump needs ≈ 0.2 A on a separate supply, isolated from the logic"], size=32)
    v.outro("If you want your plants alive after the semester break, subscribe, a new project lands here every day. "
            "Next up: a gas leak alarm using an M Q two sensor and a comparator. The link is on screen.", "Gas Leak Alarm", "MQ-2 sensor + comparator + buzzer")


# ---------- Short
def short(v, out):
    v.free("This pot waters itself, with no Arduino, just two transistors.", [
        Frame(texts=[T("Pot waters", 540, 330, 110, "fg", "mm"), T("ITSELF", 540, 480, 130, "acc", "mm")],
              image=(cimg(out, label=False), 20, 760, 1040))])
    v.focus("Wet soil conducts, so Q one stays on and the pump stays off. When the soil dries, its resistance rises, Q one switches off, Q two fires the relay, and the pump runs until the probe is wet again.",
            None, [(cimg(out, "probe", zoom=True, label=False, soil="wet"), "!Wet = low resistance"),
                   (cimg(out, "q1", zoom=True, label=False, soil="wet"), "!Q1 ON → pump OFF"),
                   (cimg(out, "probe", zoom=True, label=False), "!Dry → Q1 OFF"),
                   (cimg(out, "pump", zoom=True, label=False), "!Pump ON")], size=52)
    v.free("The switch point is about sixty kilo ohms. Full video and free PDF on the channel. And yes, this pot waters itself.", [
        Frame(texts=[T("Pump starts at", 540, 600, 84, "fg", "mm"), T("≈ 60 kΩ", 540, 780, 150, "acc", "mm"),
                     T("of dry soil", 540, 950, 84, "mut", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "Aim"), ("p", "To build a plant-watering system that switches a small pump ON when the soil becomes dry and OFF when it is wet again, "
                            "using a resistive soil probe, two BC547 transistors and a relay, without any microcontroller."),
        ("h", "Components"), ("bullets", ["Two stainless-steel probes ≈ 2–3 cm apart", "1 kΩ series resistor, 10 kΩ preset (set to 4.7 kΩ)",
                                         "2 × BC547 NPN, 10 kΩ (Q1 collector), 4.7 kΩ (Q2 base)", "9 V relay (≈ 400 Ω coil) + 1N4007 flyback diode",
                                         "3–6 V mini submersible pump (≈ 0.2 A), tube, water container", "9 V supply for the circuit, 5 V USB supply for the pump"]),
        ("h", "Working"), ("p", "Dissolved salts make moist soil a conductor, so the probe acts as a resistor R<sub>s</sub>: roughly 5–20 kΩ when wet and 100 kΩ or more when dry "
                                "(sample values; it depends on soil and probe gap). R<sub>s</sub> + 1 kΩ and the preset R<sub>p</sub> form a divider feeding Q1's base. "
                                "While the divider is above V<sub>BE</sub> ≈ 0.65 V, Q1 is saturated and holds its collector near 0.2 V, so Q2 gets no base current and the relay is off. "
                                "As the soil dries, the divider drops below 0.65 V, Q1 turns off, and current flows through 10 kΩ + 4.7 kΩ into Q2's base. Q2 saturates and energises the relay, "
                                "whose contact connects the 5 V pump. Water reaches the probe, R<sub>s</sub> falls, Q1 turns on again and the pump stops. "
                                "Q2 is an inverter: without it the pump would run for wet soil. The 1N4007 absorbs the coil's back-EMF when Q2 switches off."),
        ("h", "Circuit Diagram"), ("image", cimg(out, light=True), 170, None),
        ("table", "Observation table (sample readings)", ["Soil", "R between probes", "Base divider", "Q1", "Pump"], ROWS, None,
         "Base divider = open-circuit value 9 × 4.7k / (4.7k + 1k + Rs); when it exceeds 0.65 V, Q1's base clamps it to ≈ 0.65 V."),
        ("table", "Setting the dryness level with the preset", ["Preset Rp", "Pump starts above", "Use"], PROWS, None,
         "Turn the preset slowly with the probe in soil that is just dry enough, until the relay clicks."),
        ("h", "Graph"), ("image", graph(out, light=True), 165),
        ("h", "Calculations"), ("bullets", ["Switching point: 9 × Rp / (Rp + 1 kΩ + Rs) = 0.65 V",
                                           f"Rs = Rp (9/0.65 − 1) − 1 kΩ = 4.7 kΩ × 12.85 − 1 kΩ = {R_TH / 1e3:.1f} kΩ",
                                           f"Relay coil: 9 V / 400 Ω = {I_COIL * 1e3:.1f} mA; Q2 needs ≥ {IB2_NEED * 1e3:.2f} mA base (β = 110)",
                                           f"Q2 base with Q1 off: (9 − 0.65) / 14.7 kΩ = {IB2 * 1e3:.3f} mA → {IB2 / IB2_NEED:.1f}× margin",
                                           f"Q1 must sink (9 − 0.2) / 10 kΩ = {IC1 * 1e3:.2f} mA → needs ≥ {IB1_NEED * 1e6:.0f} µA base; moist soil gives far more",
                                           "The threshold is set by the divider, not by β: β from 110 to 400 shifts it by less than 6 %"]),
        ("h", "Precautions"), ("bullets", ["Use stainless-steel probes; DC causes electrolysis and plain iron nails corrode within weeks.",
                                          "Never run the pump without water; keep the tank topped up (or add a float switch).",
                                          "Fix the probe near the roots, not directly under the water outlet.",
                                          "Always fit the 1N4007 across the relay coil, cathode to +9 V.",
                                          "Keep the pump on its own supply through the relay contact; do not drive it from a BC547 directly (100 mA max).",
                                          "Near the switch point the relay may chatter; a comparator with hysteresis (LM358) fixes this in an upgrade."]),
        ("h", "Viva Questions"), ("qa", [("Why does moist soil conduct better than dry soil?", "Water dissolves salts into ions, which carry current."),
                                        ("Why are two transistors used?", "Q1 turns on for wet soil; Q2 inverts that so the pump runs only when the soil is dry."),
                                        ("How is the switching point calculated?", f"When 9 × Rp / (Rp + 1k + Rs) = 0.65 V, i.e. Rs ≈ {R_TH / 1e3:.0f} kΩ for Rp = 4.7 kΩ."),
                                        ("What is the purpose of the 1N4007?", "It gives the coil current a path at switch-off and clamps the back-EMF spike that would destroy Q2."),
                                        ("Why use a relay instead of driving the pump from Q2?", "The pump needs ≈ 0.2 A on its own 5 V supply; the relay isolates it and handles the current."),
                                        ("What happens if the probe is pulled out of the soil?", "It reads as infinite resistance (very dry), so the pump keeps running.")]),
    ]
