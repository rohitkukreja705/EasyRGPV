import sys
"""YouTube thumbnail (1280x720) for EasyRGPV videos.  python3 thumbnail.py <out_dir>"""
import os, sys, importlib.util
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/thumbs"; os.makedirs(OUT, exist_ok=True)
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
ARCH = "/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf"
YEL, RED, WHT, GRN, BLK = (255, 214, 0), (235, 36, 36), (255, 255, 255), (40, 200, 110), (0, 0, 0)
W, H = 1280, 720


def F(p, s): return ImageFont.truetype(p, s)


def load(folder):
    """folder = old pipeline folder (has common.py with circuit()), or an engine topic file like
    "topics/mini04_rain_alarm.py" (uses its draw() + SPOTS via engine/schem.py)."""
    if folder.endswith(".py"):
        sys.path.insert(0, f"{ROOT}/engine")
        import schem
        spec = importlib.util.spec_from_file_location("t", f"{ROOT}/{folder}")
        t = importlib.util.module_from_spec(spec); spec.loader.exec_module(t)
        class A:  # adapter with the old circuit(path, scale=..., **kw) shape; ring drawn by make()
            @staticmethod
            def circuit(path, scale=1.0, **kw):
                schem._cache.clear(); schem.render(t.draw, path, getattr(t, "SPOTS", {}), scale=scale, **kw)
        return A
    spec = importlib.util.spec_from_file_location("c", f"{ROOT}/{folder}/common.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def bg():
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):  # deep navy -> near black diagonal-ish gradient
        t = y / H; d.line([(0, y), (W, y)], fill=(int(18 - 10 * t), int(30 - 18 * t), int(70 - 45 * t)))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
    g.ellipse([620, 60, 1320, 760], fill=(255, 196, 61, 70))
    im.paste(glow.filter(ImageFilter.GaussianBlur(120)), (0, 0), glow.filter(ImageFilter.GaussianBlur(120)))
    return im


def text(d, xy, s, f, fill, stroke=8, anchor="la"):
    d.text(xy, s, font=f, fill=fill, stroke_width=stroke, stroke_fill=BLK, anchor=anchor)


def pill(d, xy, s, f, fill, fg=WHT, pad=(22, 10), anchor_right=False):
    x, y = xy; w = d.textlength(s, font=f); h = f.size
    if anchor_right: x -= w + 2 * pad[0]
    d.rounded_rectangle([x, y, x + w + 2 * pad[0], y + h + 2 * pad[1] + 6], 14, fill=fill, outline=BLK, width=4)
    d.text((x + pad[0], y + pad[1]), s, font=f, fill=fg)


def arrow(d, a, b, color=RED, w=16):
    import math
    d.line([a, b], fill=BLK, width=w + 10); d.line([a, b], fill=color, width=w)
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); L = 46
    p = [b, (b[0] - L * math.cos(ang - 0.5), b[1] - L * math.sin(ang - 0.5)),
         (b[0] - L * math.cos(ang + 0.5), b[1] - L * math.sin(ang + 0.5))]
    d.polygon(p, fill=color, outline=BLK)


def make(name, folder, badge, line1, line2, hook, corner, callout, ring=None, cx=670, s1=140, ckw=None):
    ckw = ckw or {}
    m = load(folder)
    cpath = f"{OUT}/{name}_circ.png"; m.circuit(cpath, scale=1.0, **ckw)
    bw, bh = Image.open(cpath).size
    scale = min((W - cx - 60 - 40) / bw, 440 / bh)
    m.circuit(cpath, scale=scale, **ckw)
    ch = int(bh * scale) + 40
    cy = 110 + (480 - ch) // 2
    im = bg(); circ = Image.open(cpath).convert("RGBA")
    # white backing card so the circuit pops
    card = Image.new("RGBA", (circ.width + 40, circ.height + 40), (10, 18, 36, 235))
    cd = ImageDraw.Draw(card); cd.rounded_rectangle([0, 0, card.width - 1, card.height - 1], 26, outline=YEL, width=6)
    card.paste(circ, (20, 20), circ); card = card.rotate(-3, expand=True, resample=Image.BICUBIC)
    im.paste(card, (cx, cy), card)
    d = ImageDraw.Draw(im)
    pill(d, (36, 30), badge, F(ARCH, 34), RED)
    text(d, (36, 108 + (140 - s1) // 2), line1, F(ANTON, s1), YEL, 10)
    text(d, (40, 290), line2, F(ANTON, 110), WHT, 9)
    pill(d, (40, 470), hook, F(ANTON, 72), RED, pad=(26, 8))
    pill(d, (W - 36, 30), corner, F(ARCH, 34), GRN, fg=BLK, anchor_right=True)
    if ring:
        rx, ry, r = ring
        X, Y = cx + 20 + rx * scale, cy + 20 + ry * scale
        for k, c in [(14, BLK), (8, RED)]:
            d.ellipse([X - r, Y - r, X + r, Y + r], outline=c, width=k)
        arrow(d, callout[1], (X - r * 0.7, Y + r * 0.7))
    t, (tx, ty) = callout[0], callout[2]
    text(d, (tx, ty), t, F(ANTON, 64), WHT, 8)
    im.save(f"{OUT}/{name}.jpg", quality=92); os.remove(cpath)
    return f"{OUT}/{name}.jpg"


if __name__ == "__main__":
    print(make("Thumb_Exp01_Ohms_Law", "exp01_ohms_law", "RGPV LAB • EXP 1",
               "OHM'S LAW", "PRACTICAL", "4 MIN ME SAMJHO!", "VIVA + FREE PDF",
               ("SERIES ME LAGAO!", (860, 615), (690, 615)), ring=(300, 110, 52)))
    print(make("Thumb_Exp02_KVL_KCL", "exp02_kvl_kcl", "RGPV LAB • EXP 2",
               "KVL & KCL", "VERIFIED", "SIRF 4 MIN ME!", "VIVA + FREE PDF",
               ("ΣV = 0   ΣI = 0", None, (720, 615))))
    print(make("Thumb_Exp03_Superposition", "exp03_superposition", "RGPV LAB • EXP 3",
               "SUPERPOSITION", "THEOREM", "EK-EK SOURCE SE!", "VIVA + FREE PDF",
               ("SOURCE HATAO = SHORT!", (840, 625), (640, 620)), ring=(230, 380, 50), s1=104))
    print(make("Thumb_Exp04_Thevenin", "exp04_thevenin", "RGPV LAB • EXP 4",
               "THEVENIN'S", "THEOREM", "1 SOURCE + 1 R!", "VIVA + FREE PDF",
               ("A–B PE Vth NAAPO!", (860, 625), (680, 620)), ring=(720, 200, 50)))
    print(make("Thumb_Exp05_Norton", "exp05_norton", "RGPV LAB • EXP 5",
               "NORTON'S", "THEOREM", "IN + PARALLEL RN!", "VIVA + FREE PDF",
               ("A–B SHORT = IN!", (860, 625), (700, 620)), ring=(962, 425, 50), ckw={"mode": "short"}))
    print(make("Thumb_Exp06_Max_Power", "exp06_max_power", "RGPV LAB • EXP 6",
               "MAX POWER", "TRANSFER", "KAUN SA LOAD BEST?", "VIVA + FREE PDF",
               ("RL = Rs PE MAX!", (850, 625), (700, 620)), ring=(800, 395, 60), s1=128))
    print(make("Thumb_Exp07_RLC_Series", "exp07_rlc_series", "RGPV LAB • EXP 7",
               "R-L-C SERIES", "AC CIRCUIT", "Z + POWER FACTOR", "VIVA + FREE PDF",
               ("COIL PE 106 V?!", (850, 625), (700, 620)), ring=(722, 186, 52), s1=118))
    print(make("Thumb_Exp08_Transformer", "exp08_transformer", "RGPV LAB • EXP 8",
               "TRANSFORMER", "EFFICIENCY", "KITNA % MILA?", "VIVA + FREE PDF",
               ("NO LOAD W1 = IRON LOSS", (820, 625), (620, 620)), ring=(192, 262, 50), s1=108))
    print(make("Thumb_Exp09_Star_Delta", "exp09_star_delta", "RGPV LAB • EXP 9",
               "STAR & DELTA", "LINE vs PHASE", "√3 KA KHEL!", "VIVA + FREE PDF",
               ("400 V → 230 V!", (850, 625), (690, 620)), ring=(472, 148, 50), s1=112, ckw={"mode": "star"}))
    print(make("Thumb_Exp10_PN_Diode", "exp10_pn_diode", "RGPV LAB • EXP 10",
               "PN DIODE", "V-I CURVE", "KNEE KAHAN HAI?", "VIVA + FREE PDF",
               ("0.6 V PE ON!", (850, 625), (700, 620)), ring=(515, 338, 55), ckw={"mode": "forward"}))
    print(make("Thumb_Exp11_Zener", "exp11_zener", "RGPV LAB • EXP 11",
               "ZENER DIODE", "REGULATOR", "5 V FIX RAHEGA!", "VIVA + FREE PDF",
               ("REVERSE ME LAGAO!", (850, 625), (660, 620)), ring=(320, 325, 55), s1=124, ckw={"mode": "reg"}))
    print(make("Thumb_Exp12_Half_Wave", "exp12_half_wave", "RGPV LAB • EXP 12",
               "HALF-WAVE", "RECTIFIER", "12 V AC → 5 V DC?!", "VIVA + FREE PDF",
               ("BAND LOAD KI TARAF!", (1010, 610), (600, 620)), ring=(470, 140, 55), cx=650, s1=118, ckw={"label": False}))
    print(make("Thumb_Exp13_Bridge", "exp13_bridge", "RGPV LAB • EXP 13",
               "BRIDGE", "RECTIFIER", "DC 5 V → 9.45 V!", "VIVA + FREE PDF",
               ("CATHODES = (+) OUT", (1010, 610), (600, 620)), ring=(655, 335, 55), cx=650, s1=140, ckw={"label": False}))
    print(make("Thumb_Exp14_Transistor_CE", "exp14_transistor_ce", "RGPV LAB • EXP 14",
               "TRANSISTOR", "CE CURVES", "20 µA → 4.21 mA!", "VIVA + FREE PDF",
               ("RB ZAROORI LAGAO!", (860, 620), (640, 620)), ring=(195, 215, 60), cx=650, s1=118, ckw={"label": False}))
    print(make("Thumb_Exp15_Logic_Gates", "exp15_logic_gates", "RGPV LAB • EXP 15",
               "LOGIC GATES", "TRUTH TABLE", "6 GATES, 6 ICs!", "VIVA + FREE PDF",
               ("PIN 14 = +5 V!", (1170, 610), (640, 620)), ring=(735, 155, 55), cx=650, s1=124, ckw={"label": False}))
    print(make("Thumb_Comp01_Resistor", "comp01_resistor", "COMPONENTS • 01",
               "RESISTOR", "COLOUR CODE", "4 RANG = 470 Ω!", "VIVA + FREE PDF",
               ("GOLD HAMESHA RIGHT!", (760, 610), (620, 620)), ring=(382, 270, 55), cx=650, s1=140, ckw={"label": False}))
    print(make("Thumb_Comp02_Capacitor", "comp02_capacitor", "COMPONENTS • 02",
               "CAPACITOR", "CHARGING", "R × C = 47 SEC!", "VIVA + FREE PDF",
               ("+ LEG SUPPLY KI TARAF!", (800, 615), (580, 620)), ring=(860, 300, 60), cx=650, s1=140, ckw={"label": False}))
    print(make("Thumb_Comp03_Inductor", "comp03_inductor", "COMPONENTS • 03",
               "INDUCTOR", "L = 1.2 H", "6 V DC = 60 V AC?!", "VIVA + FREE PDF",
               ("DC PE SIRF 38 Ω!", (820, 615), (640, 620)), ring=(710, 310, 70), cx=650, s1=140, ckw={"label": False}))
    print(make("Thumb_Comp04_Diode_LED_Zener", "comp04_diode_led_zener", "COMPONENTS • 04",
               "DIODE, LED", "& ZENER", "5 V PE KITNA R?", "VIVA + FREE PDF",
               ("220 Ω ZAROORI!", (820, 615), (640, 620)), ring=(555, 150, 70), cx=650, s1=130, ckw={"label": False}))
    print(make("Thumb_Comp05_BJT_Switch", "comp05_bjt_switch", "COMPONENTS • 05",
               "TRANSISTOR", "AS SWITCH", "4 mA → 100 mA!", "VIVA + FREE PDF",
               ("BASE PE RB LAGAO!", (760, 615), (600, 620)), ring=(430, 250, 70), cx=650, s1=124, ckw={"label": False}))
    print(make("Thumb_Comp06_MOSFET", "comp06_mosfet", "COMPONENTS • 06",
               "MOSFET", "AS SWITCH", "1 A LOAD, 25 mW!", "VIVA + FREE PDF",
               ("PULL-DOWN LAGAO!", (760, 615), (600, 620)), ring=(470, 365, 70), cx=650, s1=140, ckw={"label": False}))
    print(make("Thumb_Comp07_Relay", "comp07_relay", "COMPONENTS • 07",
               "RELAY", "DRIVER", "COIL 71 mA, PIN 40!", "VIVA + FREE PDF",
               ("FLYBACK DIODE ZAROORI!", (760, 615), (560, 620)), ring=(460, 250, 70), cx=650, s1=140, ckw={"label": False}))
    print(make("Thumb_Comp08_OpAmp", "comp08_opamp", "COMPONENTS • 08",
               "OP-AMP 741", "BASICS", "GAIN 2 LAKH → 11?", "VIVA + FREE PDF",
               ("Rf SE GAIN 11!", (820, 615), (640, 620)), ring=(835, 470, 58), cx=650, s1=130, ckw={"label": False}))
    print(make("Thumb_Comp09_555_Timer", "comp09_555_timer", "COMPONENTS • 09",
               "555 TIMER", "ANDAR SE", "6 V OFF, 3 V ON!", "VIVA + FREE PDF",
               ("2/3 VCC PE LOW!", (800, 615), (620, 620)), ring=(510, 195, 70), cx=650, s1=140, ckw={"label": False}))
    print(make("Thumb_Comp10_Voltage_Regulators", "comp10_voltage_regulators", "COMPONENTS • 10",
               "7805 & LM317", "REGULATOR", "20 V IN, 5 V OUT!", "VIVA + FREE PDF",
               ("R2 SE VOLTAGE BADLO!", (800, 615), (600, 620)), ring=(905, 445, 58), cx=650, s1=124, ckw={"label": False}))
    print(make("Thumb_Comp11_Sensors", "comp11_sensors", "COMPONENTS • 11",
               "5 SENSORS", "1 ARDUINO", "LDR SE SONAR TAK!", "VIVA + FREE PDF",
               ("10k SE DIVIDER BANAO!", (800, 615), (600, 620)), ring=(150, 222, 60), cx=650, s1=140, ckw={"label": False}))
    print(make("Thumb_Ckt01_Voltage_Divider", "ckt01_voltage_divider", "BASIC CIRCUITS • 01",
               "VOLTAGE", "DIVIDER", "3.84 V → 2.91 V?!", "VIVA + FREE PDF",
               ("LOAD LAGA = V GIRA!", (800, 615), (600, 620)), ring=(955, 450, 72), cx=650, s1=140, ckw={"label": False}))
    print(make("Thumb_Tech01_Phone_Charger_SMPS", "tech01_phone_charger_smps", "INTERESTING TECH • 01",
               "230 V → 5 V", "KAISE?", "CHARGER KA RAAZ!", "SMPS + FREE PDF",
               ("1 SEC ME 65,000 BAAR!", (800, 615), (590, 620)), ring=(690, 245, 75), cx=650, s1=124, ckw={"label": False}))
    print(make("Thumb_Ckt02_RC_Filter", "ckt02_rc_filter", "BASIC CIRCUITS • 02",
               "RC FILTER", "LOW & HIGH", "1592 Hz PE -3 dB!", "BODE + FREE PDF",
               ("OUTPUT C KE ACROSS!", (800, 615), (600, 620)), ring=(410, 350, 48), cx=760, s1=140, ckw={"label": False, "mode": "lp"}))
    print(make("Thumb_Tech02_Fake_APK_OTP_Fraud", "tech02_fake_apk_otp_fraud", "INTERESTING TECH • 02",
               "FAKE APK", "OTP CHORI!", "49 ARREST, 8 STATES", "SAFETY + FREE PDF",
               ("SMS PERMISSION = KHATRA!", (800, 615), (560, 620)), ring=(935, 215, 72), cx=650, s1=140, ckw={"label": False}))
    print(make("Thumb_Ckt03_Transistor_Relay", "ckt03_transistor_relay", "BASIC CIRCUITS • 03",
               "3.3 V → 12 V", "RELAY", "SIRF 1 BC547!", "RB CALC + FREE PDF",
               ("BAND +12 V KI TARAF!", (800, 615), (590, 620)), ring=(460, 250, 62), cx=650, s1=124, ckw={"label": False}))
    print(make("Thumb_Tech03_HTTPS_Encryption_PQC", "tech03_https_encryption_pqc", "INTERESTING TECH • 03",
               "HTTPS LOCK", "KHATRE ME?", "AI NE KAMZORI DHOONDHI", "PQC + FREE PDF",
               ("P-256 CA: 15 MAR SE OUT!", (800, 615), (560, 620)), ring=(550, 385, 60), cx=650, s1=130, ckw={"label": False}))
    print(make("Thumb_Ckt04_555_Astable", "ckt04_555_astable", "BASIC CIRCUITS • 04",
               "555 LED", "BLINKER", "BINA CODE, 1 Hz!", "DESIGN + FREE PDF",
               ("RB = 68k → 1 BLINK/SEC", (800, 615), (560, 620)), ring=(320, 320, 62), cx=650, s1=140, ckw={"label": False}))
    print(make("Thumb_Tech04_AI_Memory_Crunch", "tech04_ai_memory_crunch", "INTERESTING TECH • 04",
               "AI NE RAM", "KHA LI?", "PHONE MEHENGA KYU?", "DRAM + HBM + PDF",
               ("HBM = 3× WAFER PER GB!", (800, 615), (560, 620)), ring=(920, 225, 75), cx=650, s1=140, ckw={"label": False}))
    print(make("Thumb_Ckt05_555_Monostable", "ckt05_555_monostable", "BASIC CIRCUITS • 05",
               "555 TIMER", "MONOSTABLE", "1 PRESS = 10 SEC!", "DESIGN + FREE PDF",
               ("R = 91k → 10 SEC", (800, 615), (620, 620)), ring=(235, 180, 62), cx=650, s1=140, ckw={"label": False}))
    print(make("Thumb_Tech05_SIM_Binding", "tech05_sim_binding", "INTERESTING TECH • 05",
               "1 JAN SE", "SIM ZAROORI", "WHATSAPP NIYAM!", "OTP vs SIM + PDF",
               ("OTP AB KAAFI NAHI!", (800, 615), (600, 620)), ring=(145, 495, 72), cx=650, s1=140, ckw={"label": False}))
    print(make("Thumb_Ckt06_OpAmp_Amplifier", "ckt06_opamp_amplifier", "BASIC CIRCUITS • 06",
               "OP-AMP", "AMPLIFIER", "SAME R, ALAG GAIN!", "741 + FREE PDF",
               ("PIN 2 PE INPUT = ULTA!", (800, 615), (580, 620)), ring=(170, 255, 62), cx=650, s1=140, ckw={"label": False}))
    print(make("Thumb_Tech06_App_Outage", "tech06_app_outage", "INTERESTING TECH • 06",
               "WHATSAPP", "BAND KYUN?", "14 DEC KA OUTAGE", "DNS + BGP + PDF",
               ("12,000+ SHIKAYATEIN!", (800, 615), (590, 620)), ring=(380, 135, 70), cx=650, s1=140, ckw={"label": False, "mode": "shared"}))
    print(make("Thumb_Ckt07_HBridge_Motor", "ckt07_hbridge_motor", "BASIC CIRCUITS • 07",
               "H-BRIDGE", "L293D", "MOTOR ULTI GHUMAO!", "TRUTH TABLE + PDF",
               ("S1 + S4 = FORWARD!", (800, 615), (600, 620)), ring=(260, 355, 70), cx=650, s1=140, ckw={"label": False}))
    print(make("Thumb_Tech07_Chip_Design", "tech07_chip_design", "INTERESTING TECH • 07",
               "CHIP DESIGN", "KAISE?", "10 DESI CHIPS!", "RTL → GDS + PDF",
               ("TARGET: 40% DESIGNERS", (800, 615), (560, 620)), ring=(407, 327, 75), cx=650, s1=124, ckw={"label": False}))
    print(make("Thumb_Ckt08_5V_Power_Supply", "ckt08_5v_power_supply", "BASIC CIRCUITS • 08",
               "230 V → 5 V", "POWER SUPPLY", "RIPPLE 2.3 V → 0.7 mV", "7805 + FREE PDF",
               ("2200 µF, NOT 1000!", (800, 615), (600, 620)), ring=(580, 335, 62), cx=650, s1=124, ckw={"label": False}))
    print(make("Thumb_Tech08_Bank_Outage_UPI", "tech08_bank_outage_upi", "INTERESTING TECH • 08",
               "BANK DOWN", "UPI STUCK?", "14 DEC: KOTAK PAUSED", "UPI FLOW + PDF",
               ("NO DEBIT = NO PAYMENT", (800, 615), (560, 620)), ring=(960, 138, 75), cx=650, s1=140, ckw={"label": False, "mode": "down"}))
    print(make("Thumb_Mini01_Street_Light", "mini01_street_light", "MINI PROJECTS • 01",
               "STREET LIGHT", "AUTO ON / OFF", "ON AT 8 LUX!", "LDR + FREE PDF",
               ("DARK = HIGH R", (800, 615), (600, 620)), ring=(110, 200, 70), cx=650, s1=124, ckw={"label": False}))
    print(make("Thumb_Tech09_MoE_Mistral5", "tech09_moe_mistral5", "INTERESTING TECH • 09",
               "422B AI MODEL", "USES ONLY 6%?", "MISTRAL 5: 17 DEC", "MoE + FREE PDF",
               ("ONLY 24B WORKS!", (800, 615), (590, 620)), ring=(605, 202, 62), cx=650, s1=124, ckw={"label": False, "mode": "full"}))
    print(make("Thumb_Mini02_Water_Level", "mini02_water_level", "MINI PROJECTS • 02",
               "WATER LEVEL", "INDICATOR", "TANK FULL = BEEP!", "NO CODE + FREE PDF",
               ("COM WIRE AT THE BOTTOM", (800, 615), (560, 620)), ring=(60, 400, 60), cx=650, s1=130, ckw={"label": False, "level": 39}))
    print(make("Thumb_Tech10_Quantum_Chip", "tech10_quantum_chip", "INTERESTING TECH • 10",
               "INDIA'S FIRST", "QUANTUM CHIP", "COLDER THAN SPACE!", "10 QUBITS + PDF",
               ("THIS MAKES A QUBIT", (800, 615), (590, 620)), ring=(455, 302, 58), cx=650, s1=124, ckw={"label": False, "mode": "jj"}))
    print(make("Thumb_Mini03_Fire_Alarm", "mini03_fire_alarm", "MINI PROJECTS • 03",
               "FIRE ALARM", "THERMISTOR", "BEEPS AT 57.7 °C!", "NO CODE + FREE PDF",
               ("HOT = LOW R!", (800, 615), (600, 620)), ring=(150, 145, 66), cx=650, s1=140, ckw={"label": False, "temp": 60}))
    print(make("Thumb_Tech11_UPI_Fraud_Locks", "tech11_upi_fraud_locks", "INTERESTING TECH • 11",
               "UPI FRAUD", "₹1,701 CRORE", "IN JUST 8 MONTHS!", "3 LOCKS + PDF",
               ("NO PIN TO RECEIVE!", (800, 615), (560, 620)), ring=(512, 290, 64), cx=650, s1=140, ckw={"label": False}))
    print(make("Thumb_Mini04_IR_Obstacle", "topics/mini04_ir_obstacle.py", "MINI PROJECTS • 04",
               "IR SENSOR", "OBSTACLE ALARM", "NO CODE, NO ARDUINO!", "FREE PDF",
               ("POT = RANGE!", (800, 615), (600, 620)), ring=(540, 350, 70), cx=650, s1=140, ckw={"label": False}))
    print(make("Thumb_Tech12_Azure_IndiGo", "topics/tech12_azure_indigo.py", "TRENDING TECH • CSE",
               "287 FLIGHTS", "CANCELLED", "BY ONE CLOUD GLITCH", "HOW + FIX",
               ("STORAGE DOWN!", (800, 615), (590, 620)), ring=(825, 160, 115), cx=650, s1=140, ckw={"label": False, "stage": "outage"}))
    print(make("Thumb_Mini05_Rain_Alarm", "topics/mini05_rain_alarm.py", "MINI PROJECTS • 05",
               "RAIN ALARM", "1 TRANSISTOR", "3 DROPS = BEEP!", "FREE PDF",
               ("DON'T SKIP 1 kΩ!", (800, 615), (600, 620)), ring=(440, 330, 60), cx=650, s1=140, ckw={"label": False}))
    print(make("Thumb_Tech13_Bird_On_Wire", "topics/tech13_bird_on_wire.py", "INTERESTING TECH • ECE",
               "11,000 VOLTS", "BIRD IS FINE?", "BUT ONE TOUCH = DEAD", "WHY?",
               ("SAME WIRE!", (800, 615), (560, 620)), ring=(500, 200, 110), cx=650, s1=140, ckw={"label": False}))
    print(make("Thumb_Mini06_Clap_Switch", "topics/mini06_clap_switch.py", "MINI PROJECTS • 06",
               "CLAP SWITCH", "NO CODE", "1 CLAP ON, 1 CLAP OFF", "FREE PDF",
               ("FLIP-FLOP = MEMORY!", (800, 615), (600, 620)), ring=(585, 230, 125), cx=650, s1=140, ckw={"label": False}))
    print(make("Thumb_Mini07_Touchfree_Sanitizer", "topics/mini07_touchfree_sanitizer.py", "MINI PROJECTS • 07",
               "TOUCH-FREE", "SANITIZER", "1 HAND = 1 SPRAY", "FREE PDF",
               ("10 nF = 1 DOSE!", (800, 615), (600, 620)), ring=(520, 270, 50), cx=650, s1=140, ckw={"label": False}))
    print(make("Thumb_Tech14_Network_Outage_TRAI", "topics/tech14_network_outage_trai.py", "TRENDING TECH • IT",
               "NO NETWORK?", "GET DAYS BACK", "TRAI RULE FROM 1 JAN", "HOW?",
               ("1 FIBRE CUT!", (800, 615), (600, 620)), ring=(565, 255, 105), cx=650, s1=140, ckw={"label": False, "stage": "fibre"}))
    print(make("Thumb_Tech15_Storage_GB_GiB", "topics/tech15_storage_gb_gib.py", "TRENDING TECH • CSE",
               "64 GB PHONE", "ONLY ~52 GB?", "NOBODY STOLE IT", "WHY?",
               ("1000 vs 1024!", (800, 615), (600, 620)), ring=(560, 250, 120), cx=650, s1=140, ckw={"label": False, "view": "units"}))
    print(make("Thumb_Mini08_Night_Lamp_Timer", "topics/mini08_night_lamp_timer.py", "MINI PROJECTS • 08",
               "NIGHT LAMP", "AUTO-OFF", "LIGHT OFF → 4 MIN GLOW", "FREE PDF",
               ("10 µF = AUTO-OFF!", (800, 615), (600, 620)), ring=(260, 230, 50), cx=650, s1=140, ckw={"label": False}))
    print(make("Thumb_Mini09_9V_Mobile_Charger", "topics/mini09_9v_mobile_charger.py", "MINI PROJECTS • 09",
               "9V BATTERY", "PHONE CHARGER", "ONLY ~11% CHARGE?", "FREE PDF",
               ("2 W OF HEAT!", (800, 615), (600, 620)), ring=(530, 120, 110), cx=650, s1=140, ckw={"label": False, "hot": True}))
    print(make("Thumb_Tech16_Chip_Exports_ATMP", "topics/tech16_chip_exports_atmp.py", "TRENDING TECH • ECE",
               "CHIP EXPORTS", "UP 7X", "BUT NO SILICON MADE?", "HOW?",
               ("WAFERS: ABROAD!", (800, 615), (600, 620)), ring=(135, 140, 125), cx=690, s1=112, ckw={"label": False}))
    print(make("Thumb_Tech17_Fraud_Compensation_1930", "topics/tech17_fraud_compensation_1930.py", "TRENDING TECH • IT",
               "FRAUD? GET", "₹25,000 BACK", "REPORT IN 5 DAYS", "1 JAN",
               ("FREEZE IT FAST!", (800, 615), (600, 620)), ring=(380, 140, 90), cx=650, s1=140, ckw={"label": False, "stage": "hold"}))
    print(make("Thumb_Mini10_Door_Alarm", "topics/mini10_door_alarm.py", "MINI PROJECTS • 10",
               "DOOR OPEN?", "IT BEEPS!", "MAGNET + 555, NO CODE", "FREE PDF",
               ("REED ON PIN 4!", (800, 615), (600, 620)), ring=(190, 330, 65), cx=650, s1=140, ckw={"label": False}))
    print(make("Thumb_Mini11_Plant_Watering", "topics/mini11_plant_watering.py", "MINI PROJECTS • 11",
               "POT WATERS", "ITSELF", "NO ARDUINO, NO CODE", "FREE PDF",
               ("DRY SOIL = PUMP ON", (800, 615), (600, 620)), ring=(150, 125, 65), cx=650, s1=140, ckw={"label": False}))
    print(make("Thumb_Tech18_PyMilvus_Supply_Chain", "topics/tech18_pymilvus_supply_chain.py", "TRENDING TECH • CSE",
               "PIP INSTALL", "STOLE KEYS?", "OFFICIAL PACKAGE, 30 MIN", "22 DEC",
               ("IMPORT = RUN CODE!", (800, 615), (600, 620)), ring=(680, 270, 85), cx=650, s1=130, ckw={"label": False}))
    print(make("Thumb_Tech19_LED_vs_Bulb", "topics/tech19_led_vs_bulb.py", "TRENDING TECH • ECE",
               "9 W = 60 W?", "SAME LIGHT", "92% OF BULB = HEAT", "HOW?",
               ("NO HOT WIRE!", (800, 615), (600, 620)), ring=(620, 330, 85), cx=650, s1=125, ckw={"label": False}))
    print(make("Thumb_Mini12_Gas_Leak_Alarm", "topics/mini12_gas_leak_alarm.py", "MINI PROJECTS • 12",
               "GAS LEAK", "ALARM", "0.46 V → 2.84 V = BEEP", "FREE PDF",
               ("GAS → Rs DROPS!", (800, 615), (600, 620)), ring=(290, 145, 70), cx=650, s1=140, ckw={"label": False, "gas": True}))
    print(make("Thumb_Mini13_Line_Follower", "topics/mini13_line_follower.py", "MINI PROJECTS • 13",
               "LINE FOLLOWER", "NO CODE", "JUST 2 TRANSISTORS", "FREE PDF",
               ("LINE = WHEEL STOPS", (800, 615), (600, 620)), ring=(100, 295, 55), cx=650, s1=120, ckw={"label": False, "left": "BLACK"}))
    print(make("Thumb_Tech20_Jio_Bank_IMPS", "topics/tech20_jio_bank_imps.py", "TRENDING TECH • IT",
               "₹3.6 CRORE", "IN 110 IMPS", "NO PASSWORD GUESSED", "19 DEC",
               ("VENDOR HACKED!", (800, 615), (600, 620)), ring=(330, 90, 105), cx=650, s1=130, ckw={"label": False, "stage": "attack"}))
    print(make("Thumb_Tech21_Ransomware_Rajasthan", "topics/tech21_ransomware_rajasthan.py", "TRENDING TECH • CSE",
               "100+ GOVT SITES", "SWITCHED OFF", "SUSPECTED RANSOMWARE", "WHY?",
               ("PULL THE PLUG!", (800, 615), (600, 620)), ring=(550, 280, 110), cx=650, s1=110, ckw={"label": False, "stage": "contain"}))
    print(make("Thumb_Mini14_Smart_Doorbell", "topics/mini14_smart_doorbell.py", "MINI PROJECTS • 14",
               "SMART DOORBELL", "1 TAP = 10 s", "ONE 555, NO CODE", "FREE PDF",
               ("T = 1.1 RC!", (800, 615), (600, 620)), ring=(740, 290, 60), cx=650, s1=104, ckw={"label": False, "mode": "press"}))
    print(make("Thumb_Minor01_ESP32_Plant_Watering", "topics/minor01_esp32_plant_watering.py", "MINOR PROJECTS • 01",
               "ESP32 PLANT", "WATERING", "WATERS ITSELF + WI-FI", "FREE PDF",
               ("ADC1 PIN: GPIO34!", (800, 615), (600, 620)), ring=(320, 232, 55), cx=650, s1=112, ckw={"label": False}))
    print(make("Thumb_Tech22_Starlink_LEO", "topics/tech22_starlink_leo.py", "TRENDING TECH • ECE",
               "STARLINK", "65X CLOSER", "NO SPECTRUM YET", "24 DEC",
               ("UP + DOWN: 3.7 ms", (800, 615), (600, 620)), ring=(420, 170, 100), cx=650, s1=130, ckw={"label": False, "stage": "path"}))
    print(make("Thumb_Tech23_Crypto_Trail_Blockchain", "topics/tech23_crypto_trail_blockchain.py", "TRENDING TECH • IT",
               "₹8,000 CRORE", "CRYPTO TRAIL", "CRYPTO IS NOT ANONYMOUS", "30 DEC",
               ("EXIT = KYC!", (800, 615), (600, 620)), ring=(900, 450, 110), cx=650, s1=100, ckw={"label": False, "stage": "trace"}))
    print(make("Thumb_Minor02_ESP32_Home_Automation", "topics/minor02_esp32_home_automation.py", "MINOR PROJECTS • 02",
               "ESP32 HOME", "AUTOMATION", "PHONE TAP = BULB ON", "FREE PDF",
               ("RELAY: KEEP ≤ 8 A!", (800, 615), (600, 620)), ring=(455, 110, 55), cx=650, s1=118, ckw={"label": False}))
    print(make("Thumb_Minor03_Ultrasonic_Smart_Dustbin", "topics/minor03_ultrasonic_dustbin.py", "MINOR PROJECTS • 03",
               "SMART DUSTBIN", "NO TOUCH", "HAND NEAR = LID OPENS", "FREE PDF",
               ("58 µs PER cm!", (800, 615), (600, 620)), ring=(135, 200, 100), cx=650, s1=112, ckw={"label": False}))
    print(make("Thumb_Tech24_Gemini_Login_Passkeys", "topics/tech24_gemini_login_passkeys.py", "TRENDING TECH • CSE",
               "ONE LOGIN", "GEMINI CODE", "OTP CAN BE PHISHED", "24-25 DEC",
               ("PASSKEY STOPS THIS", (800, 615), (600, 620)), ring=(550, 390, 120), cx=650, s1=130, ckw={"label": False, "stage": "phish"}))
    print(make("Thumb_Tech25_Power_Bank_mAh", "topics/tech25_power_bank_mah.py", "TRENDING TECH • ECE",
               "10,000 mAh", "= 1.5 CHARGES?", "20% LOST AS HEAT", "WHY?",
               ("3.7 V → 5 V BOOST", (800, 615), (600, 620)), ring=(330, 230, 100), cx=650, s1=125, ckw={"label": False}))
    print(make("Thumb_Major01_IoT_Health_Wearable", "topics/major01_iot_health_wearable.py", "MAJOR PROJECTS • 01",
               "IoT HEALTH", "WEARABLE", "HEART RATE FROM LIGHT", "FREE PDF",
               ("4 SENSORS, 2 WIRES", (800, 615), (600, 620)), ring=(540, 405, 70), cx=650, s1=130, ckw={"label": False}))
    print(make("Thumb_Major02_Smart_Lane_Traffic", "topics/major02_smart_traffic_lanes.py", "MAJOR PROJECTS • 02",
               "SMART TRAFFIC", "SIGNAL", "WAIT 102 s → 45 s", "FREE PDF",
               ("10 CARS = 22 s GREEN", (800, 615), (600, 620)), ring=(580, 110, 110), cx=650, s1=98, ckw={"label": False}))
    print(make("Thumb_Tech26_No_SMS_Under_500", "topics/tech26_sms_alerts_500.py", "TRENDING TECH • IT",
               "NO SMS", "UNDER ₹500", "RBI RULE FROM 1 JAN", "1 JAN",
               ("TURN APP ALERTS ON", (800, 615), (600, 620)), ring=(300, 330, 140), cx=650, s1=130, ckw={"label": False, "stage": "rule"}))
    print(make("Thumb_Tech27_Where_Your_AI_Prompt_Goes", "topics/tech27_ai_prompt_where.py", "TRENDING TECH • CSE",
               "YOUR AI PROMPT", "GOES HERE", "HTTPS IS NOT ENOUGH", "30 DEC",
               ("SERVER READS IT", (800, 615), (600, 620)), ring=(600, 160, 110), cx=650, s1=96, ckw={"label": False, "stage": "cloud"}))
