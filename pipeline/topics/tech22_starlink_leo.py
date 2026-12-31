"""Trending Tech 22 [ECE]: Starlink's India licence confirmed in Rajya Sabha (24 Dec 2026) but spectrum still pending — how low-orbit satellite internet works
(LEO 550 km vs GEO 35,786 km, light-time latency, orbital speed & handover, phased-array dish beam steering, path loss, why thousands of satellites)."""
import math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import schem
from video import T, Frame
from theme import MPL_DARK, MPL_LIGHT, mpl_style

META = dict(
    name="Tech22_Starlink_LEO",
    tag="TRENDING TECH  •  22  •  ECE  •  SATELLITE INTERNET",
    stag="TRENDING TECH • 22",
    pdf_title="Trending Tech 22: Starlink Has a Licence but No Spectrum Yet — How Low-Orbit Satellite Internet Works",
    pdf_sub="EasyRGPV • Trending Tech (ECE) • Explainer notes",
)

# ---------- facts (Rajya Sabha written reply 24 Dec 2026 — Gizbot 31 Dec 2026; The Tech Portal 30 Dec 2026; Deccan Herald)
TERM_LO, TERM_HI = 20000, 50000          # TRAI estimate of one-time dish + router cost (₹)
# ---------- physics
C_KM = 299792.458                         # km/s
RE, MU = 6371.0, 398600.4418              # km, km^3/s^2
H_LEO, H_HI, H_GEO = 550.0, 1200.0, 35786.0
F_KU = 12e9


def one_way_ms(h): return 2 * h / C_KM * 1e3          # dish → satellite → gateway, satellite straight overhead
def rtt_ms(h): return 2 * one_way_ms(h)                 # request + reply


def v_orbit(h): return math.sqrt(MU / (RE + h))
def period_min(h): return 2 * math.pi * (RE + h) / v_orbit(h) / 60


RATIO = H_GEO / H_LEO
LOSS_DB = 20 * math.log10(RATIO)
LOSS_X = RATIO ** 2
V_LEO, P_LEO, P_GEO = v_orbit(H_LEO), period_min(H_LEO), period_min(H_GEO)
EL_MIN = 25.0                             # illustration: dish uses satellites at least 25° above the horizon
LAM = math.degrees(math.acos(RE * math.cos(math.radians(EL_MIN)) / (RE + H_LEO))) - EL_MIN
COVER_R = math.radians(LAM) * RE          # km on the ground
GROUND_V = V_LEO * RE / (RE + H_LEO)
PASS_MIN = 2 * COVER_R / GROUND_V / 60
EARTH_A = 4 * math.pi * RE ** 2
MIN_SATS = EARTH_A / (math.pi * COVER_R ** 2)
WAVE_CM = C_KM * 1e5 / F_KU               # cm
STEER = 30.0
PHASE_STEP = 360 * 0.5 * math.sin(math.radians(STEER))   # element spacing λ/2

LAT_ROWS = [[f"LEO {H_LEO:,.0f} km", f"{one_way_ms(H_LEO):.1f} ms", f"{rtt_ms(H_LEO):.1f} ms", f"{period_min(H_LEO):.0f} min", "switches sats"],
            [f"Higher LEO {H_HI:,.0f} km", f"{one_way_ms(H_HI):.1f} ms", f"{rtt_ms(H_HI):.1f} ms", f"{period_min(H_HI):.0f} min", "switches sats"],
            [f"GEO {H_GEO:,.0f} km", f"{one_way_ms(H_GEO):.0f} ms", f"{rtt_ms(H_GEO):.0f} ms", "1 day", "fixed (DTH)"]]


def selfcheck():
    assert abs(one_way_ms(H_LEO) - 3.67) < 0.01 and abs(rtt_ms(H_GEO) - 477.5) < 0.5
    assert abs(RATIO - 65.07) < 0.01 and abs(LOSS_DB - 36.27) < 0.01 and 4200 < LOSS_X < 4260
    assert abs(V_LEO - 7.59) < 0.01 and 95 < P_LEO < 96
    assert abs(P_GEO / 60 - 23.93) < 0.02                        # GEO = one sidereal day → stays over one spot
    assert 900 < COVER_R < 980 and 4 < PASS_MIN < 5 and 150 < MIN_SATS < 220
    assert abs(WAVE_CM - 2.50) < 0.01 and abs(PHASE_STEP - 90) < 1e-9


# ---------- diagrams
SPOTS = {"dish": (130, 170, 95), "sat": (420, 170, 100), "gw": (700, 170, 100), "net": (970, 170, 90),
         "leo": (270, 300, 160), "geo": (820, 300, 160), "arr": (550, 420, 200), "beam": (640, 220, 110),
         "lic": (175, 280, 120), "spec": (550, 280, 120), "price": (925, 280, 120)}


def draw(sc, stage="path", label=True):
    if stage == "path":
        for x, (t, sub, c) in zip((40, 320, 600, 880), [("Dish", "+ Wi-Fi router", "acc"), ("Satellite", f"≈ {H_LEO:.0f} km up", "fg"),
                                                         ("Gateway", "in India", "fg"), ("Internet", "fibre", "fg")]):
            sc.box(x, 110, 190 if x < 880 else 180, 120, t, sub=sub, color=c)
        for a, b in ((230, 320), (510, 600), (790, 880)): sc.arrow((a, 170), (b, 170), "acc")
        sc.text(275, 250, "radio (Ku-band)", 14, "mut", "mm"); sc.text(555, 250, "radio", 14, "mut", "mm"); sc.text(835, 250, "fibre", 14, "mut", "mm")
        sc.text(550, 340, f"Light needs only {one_way_ms(H_LEO):.1f} ms for dish → satellite → gateway", 22, "acc", "mm", "Bold")
        sc.text(550, 400, f"Indian users' data must go through gateways in India (licence condition)", 16, "mut", "mm")
    elif stage == "orbit":
        for x, (t, rows, c) in zip((60, 610), [(f"LEO ≈ {H_LEO:.0f} km", [f"{V_LEO:.1f} km/s, one orbit {P_LEO:.0f} min", f"over you only ≈ {PASS_MIN:.0f} min",
                                                                         f"round trip {rtt_ms(H_LEO):.1f} ms", "needs thousands of satellites"], "acc"),
                                                (f"GEO {H_GEO:,.0f} km", ["fixed in the sky", "your DTH dish never moves",
                                                                         f"round trip {rtt_ms(H_GEO):.0f} ms", "3 satellites see most of Earth"], "fg")]):
            sc.box(x - 20, 130, 470, 340, "", color=c); sc.text(x + 215, 175, t, 26, c, "mm", "Bold")
            for i, r in enumerate(rows): sc.text(x + 5, 250 + i * 55, "• " + r, 16, "fg", "lm")
        sc.text(550, 100, f"{RATIO:.0f}× closer", 24, "acc", "mm", "Bold")
    elif stage == "array":
        for i in range(8):
            x = 270 + i * 80; sc.box(x, 440, 50, 50, "", color="acc"); sc.text(x + 25, 520, f"{(i * PHASE_STEP) % 360:.0f}°", 14, "mut", "mm")
        sc.text(850, 470, "spaced λ/2 = 1.25 cm", 15, "fg", "lm")
        sc.arrow((550, 430), (550 + 300 * math.sin(math.radians(STEER)), 430 - 300 * math.cos(math.radians(STEER))), "acc")
        sc.wire((550, 430), (550, 140), color="mut"); sc.text(600, 190, f"beam tilted {STEER:.0f}°", 18, "acc", "lm", "Bold")
        sc.text(80, 160, "No motor:", 22, "fg", "lm", "Bold"); sc.text(80, 205, "change the delay", 18, "fg", "lm"); sc.text(80, 240, "(phase) per antenna", 18, "fg", "lm")
        sc.text(80, 275, "→ beam moves in µs", 18, "acc", "lm")
    else:
        for x, (t, sub, c) in zip((60, 435, 810), [("Licence ✓", "June 2025 (GMPCS)", "grn"), ("Spectrum ✗", "needs Cabinet nod", "red"), ("Price ✗", "not announced", "red")]):
            sc.box(x, 230, 230, 100, t, sub=sub, color=c)
        sc.text(550, 400, "Security checks: compliance shown  •  Jio Satellite & OneWeb: same status", 17, "mut", "mm")
        sc.text(550, 450, f"Dish + router: ₹{TERM_LO:,}–{TERM_HI:,} one-time (TRAI estimate)", 19, "acc", "mm", "Bold")
    if label:
        msg = {"path": "Satellite internet = radio to space and back down to a ground station, then normal internet",
               "orbit": "Closer satellites = less delay, but they race across the sky",
               "array": "A phased array steers its beam electronically to follow each satellite",
               "rules": "Rajya Sabha reply, 24 Dec 2026: licensed, but no airwaves assigned yet"}[stage]
        sc.text(30, 545, msg, 17, "acc")


def cimg(out, hl=None, zoom=False, light=False, label=True, stage="path"):
    tag = f"{hl}_{int(zoom)}_{int(light)}_{int(label)}_{stage}"
    return schem.render(draw, f"{out}/circ_{tag}.png", SPOTS, hl=hl, zoom=zoom, light=light, label=label, stage=stage)


def graph(out, light=False, size=(11, 5)):
    p = MPL_LIGHT if light else MPL_DARK
    hs = [H_LEO, H_HI, H_GEO]; vals = [rtt_ms(h) for h in hs]
    fig, ax = plt.subplots(figsize=size, dpi=150); fig.patch.set_facecolor(p["bg"]); mpl_style(ax, p)
    bars = ax.bar([f"LEO {H_LEO:.0f} km", f"LEO {H_HI:,.0f} km", f"GEO {H_GEO:,.0f} km"], vals, color=[p["acc"], p["line"], p["red"]])
    ax.set_yscale("log"); ax.set_ylim(1, 2000)
    for b, val in zip(bars, vals): ax.text(b.get_x() + b.get_width() / 2, val * 1.15, f"{val:.1f} ms" if val < 100 else f"{val:.0f} ms", color=p["fg"], ha="center", fontsize=14)
    ax.set_ylabel("Minimum round trip (ms, log scale)"); ax.set_title("Light-travel time only (satellite overhead); real ping adds routing + processing", color=p["fg"], fontsize=12)
    path = f"{out}/graph_{'light' if light else 'dark'}.png"; fig.tight_layout(); fig.savefig(path, facecolor=p["bg"]); plt.close(fig)
    return path


# ---------- long video
def long(v, out):
    v.free("Starlink's satellites fly about sixty five times closer to you than the satellite your D T H dish points at. That is the whole trick behind fast internet from space. "
           "On December twenty fourth, the government told the Rajya Sabha that Starlink has its licence, but still no spectrum. Let's see how it works, and why you can't buy it yet.", [
        Frame(texts=[T(f"{RATIO:.0f}× closer", 70, 220, 96, "acc"), T("than a DTH satellite", 70, 340, 52, "fg")], image=(cimg(out, stage="orbit"), 820, 320, 1060)),
        Frame(texts=[T("Licence ✓  Spectrum ✗", 70, 220, 66, "fg"), T("Rajya Sabha, 24 Dec 2026", 70, 330, 46, "mut")],
              image=(cimg(out, stage="rules"), 820, 320, 1060), weight=1.3)])
    v.focus("The path is simple. A flat dish on your roof talks by radio to a satellite overhead. The satellite sends it down to a gateway, a ground station, and from there it is normal fibre internet. "
            "India's permit says the gateways must be in India.",
            "How the Signal Travels", [
        (cimg(out, "dish"), "!Dish + Wi-Fi router at home"),
        (cimg(out, "sat"), f"Satellite ≈ {H_LEO:.0f} km up (low Earth orbit)"),
        (cimg(out, "gw"), "!Gateway in India → no data routed abroad"),
        (cimg(out, "net"), "Then the normal internet")])
    v.focus("Why does height matter? Radio travels at the speed of light, three lakh kilometres per second. Up five fifty and down five fifty takes under four milliseconds. "
            "A geostationary satellite sits at thirty five thousand seven hundred eighty six kilometres, so the same trip takes about a quarter of a second, and a round trip nearly half a second.",
            "Low Orbit vs Geostationary", [
        (cimg(out, "leo", stage="orbit"), f"!LEO round trip ≈ {rtt_ms(H_LEO):.1f} ms (light time only)"),
        (cimg(out, "geo", stage="orbit"), f"GEO round trip ≈ {rtt_ms(H_GEO):.0f} ms → laggy video calls, games")])
    v.image("Here are the numbers as a chart. On a log scale, low orbit is about seven milliseconds, a higher low orbit around sixteen, and geostationary almost five hundred. "
            "Real ping is higher, because routing and processing add time, but the gap stays huge.", "Minimum Delay vs Height", graph(out), box=(140, 210, 1640))
    v.reveal("But low satellites have a catch. At five fifty kilometres a satellite must move at seven point six kilometres per second to stay up, and it circles Earth about every ninety six minutes. "
             "It is above you for only about four minutes. So the dish keeps switching to the next satellite, and you need thousands of them.", "The Catch: They Move", [
        f"!v = √(GM / r) = {V_LEO:.2f} km/s → one orbit every {P_LEO:.0f} min",
        f"Visible above 25°: ground circle ≈ {COVER_R:,.0f} km radius → ≈ {PASS_MIN:.1f} min per pass",
        f"Just to cover Earth once: 4πR² / πr² ≈ {MIN_SATS:.0f} satellites",
        "!For capacity + every spot covered all the time → thousands",
        f"GEO period = {P_GEO / 60:.2f} h = Earth's spin → never moves"], size=32)
    v.focus("So how does a flat dish follow a satellite racing across the sky, with no motor? It is a phased array, hundreds of tiny antennas. "
            "If each antenna sends the same signal a little later than its neighbour, the waves add up in a tilted direction. Change the delays, and the beam moves in microseconds.",
            "Phased-Array Dish", [
        (cimg(out, "arr", stage="array"), f"!Ku-band ≈ 12 GHz → λ = {WAVE_CM:.1f} cm, antennas λ/2 apart"),
        (cimg(out, "beam", stage="array"), f"Phase step {PHASE_STEP:.0f}° per antenna → beam tilts {STEER:.0f}°"),
        (cimg(out, "arr", stage="array"), "!Electronic steering → switch satellites without moving")])
    v.reveal("There is one more bonus of being close. Signal power falls with the square of distance. Sixty five times closer means about four thousand times stronger, thirty six decibels. "
             "That is why a pizza-box sized dish is enough.", "Why a Small Dish Works", [
        f"!Free-space loss ∝ d²  →  ({H_GEO:,.0f} / {H_LEO:.0f})² ≈ {LOSS_X:,.0f}×",
        f"20 log₁₀({RATIO:.1f}) = {LOSS_DB:.1f} dB stronger signal", "Small flat dish, no giant reflector",
        "!Weather (heavy rain) still weakens Ku-band signals"], size=34)
    v.focus("Now the news. In a written reply in the Rajya Sabha on December twenty fourth, the minister of state for communications confirmed licences for Starlink, Jio Satellite and OneWeb. "
            "All three have shown security compliance. But no spectrum has been assigned. It will be given administratively, not auctioned, and the framework still needs Cabinet approval. No launch date, no price.",
            "Why You Can't Buy It Yet", [
        (cimg(out, "lic", stage="rules"), "!Licence: June 2025 • security compliance shown"),
        (cimg(out, "spec", stage="rules"), "Spectrum: administrative assignment, needs Cabinet approval"),
        (cimg(out, "price", stage="rules"), f"!No price yet • dish ₹{TERM_LO // 1000}k–{TERM_HI // 1000}k (TRAI estimate)")])
    v.table("Here is the comparison you can write in an exam. Height, one way delay, round trip, orbit time, and what the dish has to do.",
            "LEO vs GEO (computed, light time only)", ["Orbit", "One way", "Round trip", "Orbit time", "Dish"], LAT_ROWS,
            foot="One way = dish → satellite → gateway, satellite overhead • real latency is higher", size=28)
    v.reveal("Myths. Your phone will not connect to Starlink directly, you use the dish and its Wi-Fi router. It will not replace cheap mobile data in cities, the dish alone may cost twenty to fifty thousand rupees. "
             "Its real job is villages, hills, ships and disaster zones, where no fibre or tower reaches.", "Myths vs Facts", [
        "!Myth: phone connects directly → Fact: dish + Wi-Fi router", "Myth: cheaper than Jio/Airtel → Fact: dish ₹20–50k, price unknown",
        "Myth: already launched → Fact: spectrum still pending", "!Fact: best for villages, hills, ships, disaster zones"], size=33)
    v.reveal("Quick quiz. One. Why is low orbit faster than geostationary? Two. Why must the dish switch satellites every few minutes? Three. How does a flat dish point without a motor? "
             "The answers are in the free P D F.", "Quick Quiz", [
        "Q1. Why is LEO lower latency than GEO?", "Q2. Why does the dish keep switching satellites?",
        "Q3. How does a phased array steer its beam?", "!Answers in the free PDF (link in description)"], size=36)
    v.outro("If you like knowing the engineering behind the headlines, subscribe, there is a new explainer every day. "
            "Next up: police followed an eight thousand crore rupee crypto trail, so how does a blockchain record every single transfer? The link is on screen.", "₹8,000 Crore Crypto Trail", "How police track USDT on the blockchain")


# ---------- Short
def short(v, out):
    v.free(f"Starlink satellites are sixty five times closer than your D T H satellite.", [
        Frame(texts=[T(f"{RATIO:.0f}×", 540, 380, 220, "acc", "mm"), T("CLOSER", 540, 560, 110, "fg", "mm")],
              image=(cimg(out, stage="orbit", label=False), 20, 820, 1040))])
    v.free("So a signal goes up and down in under four milliseconds, instead of a quarter second. But they move at seven and a half kilometres a second, so a flat dish steers its beam electronically, no motor.", [
        Frame(texts=[T(f"{one_way_ms(H_LEO):.1f} ms", 540, 500, 150, "acc", "mm"), T(f"vs {one_way_ms(H_GEO):.0f} ms", 540, 680, 110, "fg", "mm")]),
        Frame(texts=[T("7.6 km/s", 540, 500, 150, "red", "mm"), T("dish steers", 540, 680, 100, "fg", "mm"), T("with no motor", 540, 820, 80, "mut", "mm")],
              image=(cimg(out, stage="array", label=False), 20, 980, 1040))])
    v.free("India has given the licence, spectrum is still pending. Full video and free PDF on the channel. Sixty five times closer…", [
        Frame(texts=[T("Licence ✓", 540, 640, 120, "grn", "mm"), T("Spectrum ✗", 540, 820, 120, "red", "mm"), T("Rajya Sabha • 24 Dec", 540, 990, 64, "mut", "mm")])])


# ---------- PDF
def pdf(out):
    return [
        ("h", "The news"), ("p", "In a written reply in the Rajya Sabha on 24 December 2026, Minister of State for Communications Pemmasani Chandra Sekhar, answering MP John Brittas, "
                                 "confirmed that Starlink, Jio Satellite Communications and OneWeb India hold Unified Licences with GMPCS authorisation and have demonstrated compliance with security conditions. "
                                 "Starlink applied in October 2022 and received its licence in June 2025; IN-SPACe authorised its first-generation constellation in July 2025. "
                                 "No commercial spectrum has been assigned yet: satellite spectrum will be assigned administratively (not auctioned) and the framework still needs Cabinet approval. "
                                 f"No launch date or price has been announced; TRAI has estimated the one-time dish and router cost at ₹{TERM_LO:,}–{TERM_HI:,}. "
                                 "Indian user traffic must pass through gateways in India and must not be routed or mirrored abroad (Gizbot 31 Dec 2026; The Tech Portal 30 Dec 2026)."),
        ("h", "Signal path"), ("steps", ["User terminal: a flat phased-array dish plus Wi-Fi router.", f"Radio link (Ku-band, about 12 GHz) to a satellite in low Earth orbit, about {H_LEO:.0f} km up.",
                                         "Radio link down to a gateway (ground station) in India.", "Gateway connects to the normal fibre internet."]),
        ("image", cimg(out, light=True), 170, None),
        ("h", "Latency: why height matters"), ("p", f"Radio travels at c = {C_KM:,.0f} km/s. With the satellite overhead, dish → satellite → gateway is 2h/c: "
                                                     f"{one_way_ms(H_LEO):.2f} ms at {H_LEO:.0f} km versus {one_way_ms(H_GEO):.1f} ms at the geostationary height of {H_GEO:,.0f} km. "
                                                     f"A request plus reply doubles this: {rtt_ms(H_LEO):.1f} ms versus {rtt_ms(H_GEO):.0f} ms. Real latency is higher because of slant paths, routing and processing."),
        ("table", "LEO vs GEO (computed, light-travel time only)", ["Orbit", "One way", "Round trip", "Orbit time", "Dish"], LAT_ROWS, None, None),
        ("image", graph(out, light=True), 160),
        ("h", "Orbital speed and handover"), ("bullets", [f"Circular orbit: v = √(GM/r), GM = {MU:,.0f} km³/s², r = {RE:,.0f} + {H_LEO:.0f} km → v = {V_LEO:.2f} km/s",
                                                         f"Period T = 2πr / v = {P_LEO:.1f} min; at {H_GEO:,.0f} km T = {P_GEO / 60:.2f} h = one sidereal day, so a GEO satellite stays over one spot",
                                                         f"If the dish uses satellites at least {EL_MIN:.0f}° above the horizon, one satellite covers a ground circle of radius ≈ {COVER_R:,.0f} km "
                                                         f"(central angle {LAM:.2f}°) and passes in at most ≈ {PASS_MIN:.1f} min",
                                                         f"Covering Earth once needs at least 4πR² / πr² ≈ {MIN_SATS:.0f} satellites; capacity and continuous coverage need thousands"]),
        ("image", cimg(out, light=True, stage="orbit"), 160, None),
        ("h", "Phased-array dish"), ("p", f"At 12 GHz the wavelength is λ = c/f = {WAVE_CM:.2f} cm. Hundreds of small antennas are placed about λ/2 apart. "
                                           "If each element's signal is shifted in phase by Δφ = 360° × (d/λ) × sin θ relative to its neighbour, the waves add up in direction θ. "
                                           f"With d = λ/2 and θ = {STEER:.0f}°, Δφ = {PHASE_STEP:.0f}° per element. Changing the phases electronically moves the beam in microseconds, "
                                           "so the dish can track a moving satellite and jump to the next one without any motor."),
        ("image", cimg(out, light=True, stage="array"), 150, None),
        ("h", "Why a small dish is enough"), ("p", f"Free-space path loss grows with distance squared. ({H_GEO:,.0f} / {H_LEO:.0f})² = {LOSS_X:,.0f}, i.e. 20 log₁₀({RATIO:.2f}) = {LOSS_DB:.1f} dB less loss for LEO. "
                                                   "Heavy rain still attenuates Ku-band signals."),
        ("h", "Myths vs facts"), ("bullets", ["A phone does not connect to Starlink broadband directly; it uses the dish and its Wi-Fi router.",
                                             f"It is unlikely to be cheaper than city mobile data: the dish alone may cost ₹{TERM_LO:,}–{TERM_HI:,} (TRAI estimate) and no price is announced.",
                                             "It is not launched in India yet: spectrum is pending Cabinet approval.",
                                             "Its main value is for villages, hills, ships, aircraft and disaster zones without fibre or towers."]),
        ("h", "Quiz answers"), ("qa", [("Why is LEO lower latency than GEO?", f"The signal travels ≈ {RATIO:.0f}× less distance: {rtt_ms(H_LEO):.1f} ms vs {rtt_ms(H_GEO):.0f} ms minimum round trip."),
                                     ("Why does the dish keep switching satellites?", f"A LEO satellite moves at {V_LEO:.1f} km/s and stays in view only a few minutes."),
                                     ("How does a phased array steer its beam?", "By changing the phase (delay) of each antenna element so the waves add up in the wanted direction."),
                                     ("Why does a GEO satellite appear fixed?", "Its orbital period equals one rotation of Earth."),
                                     ("Why do LEO systems need thousands of satellites?", "Each one covers a small, moving patch, so many are needed for continuous coverage and capacity.")]),
        ("h", "Sources"), ("bullets", ["Gizbot, 'Government Confirms Starlink's India Licence: Here Is Why You Still Cannot Buy A Connection', 31 Dec 2026",
                                      "The Tech Portal, 'Starlink, Jio, OneWeb have India licences and security nod, but no airwaves', 30 Dec 2026",
                                      "Deccan Herald, 'Centre grants satellite licences to Starlink, Jio and OneWeb; spectrum still pending'"]),
    ]
