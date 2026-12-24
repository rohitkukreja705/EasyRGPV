from common import *
from reportlab.lib.pagesizes import A4
from reportlab.platypus import KeepTogether, SimpleDocTemplate, Paragraph, Image, Table, TableStyle, ListFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

pdfmetrics.registerFont(TTFont("DV", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
import os
O = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(O, exist_ok=True)
ss = getSampleStyleSheet()
body = ParagraphStyle("b", parent=ss["BodyText"], fontName="DV", fontSize=10.5, leading=15)
h1 = ParagraphStyle("h1", parent=body, fontName="DVB", fontSize=18, leading=23, spaceAfter=4)
h2 = ParagraphStyle("h2", parent=body, fontName="DVB", fontSize=13, leading=18, spaceBefore=10, spaceAfter=4, textColor=colors.HexColor("#C2410C"))
sub = ParagraphStyle("s", parent=body, textColor=colors.HexColor("#555555"))
small = ParagraphStyle("sm", parent=body, fontSize=8.5, leading=11.5)

def bl(items): return ListFlowable([Paragraph(t, body) for t in items], bulletType="bullet", leftIndent=14)
def nl(items): return ListFlowable([Paragraph(t, body) for t in items], bulletType="1", leftIndent=16)

def tbl(head, rows, cw):
    t = Table([head] + rows, colWidths=cw)
    t.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), "DV"), ("FONTNAME", (0, 0), (-1, 0), "DVB"), ("FONTNAME", (-1, 1), (-1, -1), "DVB"),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#FDE8D7")), ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                           ("ALIGN", (0, 0), (-1, -1), "CENTER"), ("FONTSIZE", (0, 0), (-1, -1), 9)]))
    return t


SOURCES = [
    ("Inc42, 21 Dec 2026 — UPI frauds cross FY26 tally in eight months of FY27", "https://inc42.com/buzz/upi-frauds-cross-fy26-tally-in-eight-months-of-fy27/"),
    ("Free Press Journal (IANS), 21 Dec 2026 — UPI fraud cases surge eightfold to 19.45 lakh, amount involved crosses ₹1,700 crore in FY27", "https://freepressjournal.in/tech/upi-fraud-cases-surge-eightfold-to-1945-lakh-amount-involved-crosses-1700-crore-in-fy27"),
    ("The420.in — UPI fraud cases hit a record high in India", "https://the420.in/upi-fraud-cases-record-high-india/"),
    ("Aaj Tak, 22 Dec 2026 — Fake UPI payment app scam (Hindi)", "https://www.aajtak.in/technology/tech-news/story/fake-upi-payment-app-scam-upi-lite-1000-cyber-fraud-ttecm-dskc-2728059-2026-12-22"),
    ("NPCI — UPI Safety Shield: enter UPI PIN only to deduct money; UPI PIN is not required for receiving money", "https://npci.org.in/what-we-do/upi/upi-safety-shield"),
    ("PhonePe — How safe are UPI payments? (device binding, UPI PIN, two factors)", "https://www.phonepe.com/blog/trust-and-safety/how-safe-are-upi-payments"),
]

LIGHT = dict(fg=(20, 30, 50), accent=(200, 70, 10), bg=(255, 255, 255, 255), meter_c=(31, 111, 209), red=(201, 42, 42), green=(43, 138, 62), fill=(245, 247, 250, 255))
circuit(f"{O}/locks_light.png", **LIGHT); circuit(f"{O}/trick_light.png", mode="trick", **LIGHT)
graph(f"{O}/graph_light.png", dark=False)
K = list(FY)
def frow(k): return [k.replace("\n", " "), f"{FY[k][0]:.2f}", f"{FY[k][1]:,.2f}", str(DAYS[k]), f"{PER_DAY[k]:,.0f}", f"{FY[k][1] * 1e7 / (FY[k][0] * 1e5):,.0f}"]

s = [Paragraph("Interesting Tech 11: UPI Fraud Hits ₹1,701 Crore in 8 Months — How UPI's 3 Security Locks Work (and How Scammers Get Around Them)", h1),
     Paragraph("EasyRGPV  •  Trending Tech (IT)  •  Theory notes  •  News peg: Finance Ministry reply in the Lok Sabha, 21 Dec 2026", sub),
     Paragraph("The news (facts from the sources below)", h2),
     bl([f"On Monday, 21 December 2026, Minister of State for Finance Pankaj Chaudhary gave Finance Ministry data on UPI fraud in a written reply in the Lok Sabha.",
         f"<b>April–November 2026 (first 8 months of FY 2026-27): {C27} lakh UPI fraud cases involving ₹{A27:,.2f} crore.</b>",
         f"Whole of FY 2025-26: {C26} lakh cases, ₹{A26:,.2f} crore. FY 2024-25: {FY['FY25'][0]} lakh cases, ₹{FY['FY25'][1]:,.2f} crore. So eight months of this year have already passed the full previous year.",
         "Safeguards mentioned in the reply: device binding between the mobile number and the device, two-factor authentication through the UPI PIN, daily transaction limits, and NPCI's AI/ML-based fraud monitoring that flags and declines suspicious transactions; plus awareness campaigns (SMS, radio, RBI's e-BAAT programmes)."]),
     KeepTogether([Paragraph("The numbers, calculated", h2),
     tbl(["Period", "Cases\n(lakh)", "Amount\n(₹ crore)", "Days", "Cases\nper day", "₹ per\ncase"], [frow(k) for k in K], [30 * mm, 24 * mm, 30 * mm, 16 * mm, 28 * mm, 24 * mm]),
     Paragraph(f"Average per case (Apr–Nov 2026) = ₹{A27:,.2f} × 10<super>7</super> ÷ {C27 * 1e5:,.0f} ≈ <b>₹{AVG_CASE:,.0f}</b>. Cases per day = {C27 * 1e5:,.0f} ÷ 244 days ≈ <b>{PER_DAY27:,.0f}</b>. Compared with all of FY26, the eight months have {MORE_CASES:.1f} % more cases and {MORE_AMT:.1f} % more money. (Per-day and per-case values are our calculations from the reported totals.)", body)]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph("Left: amount involved in UPI fraud by period. Right: fraud cases per day, calculated as cases ÷ days in the period.", body)]),
     KeepTogether([Paragraph("The technology: three locks on every UPI payment", h2), Image(f"{O}/locks_light.png", width=170 * mm, height=83.5 * mm)]),
     bl(["<b>Lock 1 — device binding (something you have):</b> when you register a UPI app, it sends an SMS containing a one-time token from the SIM in your phone. The app provider's server checks that the SMS really came from your registered mobile number and then binds the app to this device (a device fingerprint is stored). Changing the phone means binding again. So knowing your number or password is not enough to pay from another phone.",
         "<b>Lock 2 — UPI PIN (something you know):</b> the PIN is entered in a secure screen, encrypted on the phone, and checked only by your own bank (the remitter bank). The registered phone (have) plus the PIN (know) make <b>two-factor authentication</b>. NPCI's rule: <b>enter the UPI PIN only to send money; it is never needed to receive money.</b>",
         "<b>Lock 3 — risk check (pattern):</b> NPCI runs an AI/ML fraud-monitoring solution that sends alerts on suspicious transactions so banks can decline them. Such systems score each payment from signals such as a new device, a new payee, an unusual amount or time, or a payee reported by others. Above a threshold the payment is held, challenged or declined. (The scores in the video are a toy illustration; real models are learned from data and are not public.)",
         "Only when the payment passes these checks does the payer's bank debit the account and the payee's bank credit it."]),
     KeepTogether([Paragraph("Why fraud still happens: social engineering", h2), Image(f"{O}/trick_light.png", width=170 * mm, height=83.5 * mm),
     Paragraph("The locks are hard to break, so scammers trick the user into opening them: the payment is made from the victim's own registered phone with the victim's own PIN, so to the system it looks like a normal payment.", body)]),
     Paragraph("Three common tricks and the rule that beats each", h2),
     nl(["<b>\"Enter your PIN to receive money\":</b> a fake buyer (often on a selling app) sends a collect request and asks you to enter your PIN to \"receive\" the money. Entering the PIN approves a payment <i>out of</i> your account. <b>Rule:</b> receiving money never needs a PIN — not for a refund, a prize or a cashback.",
         "<b>Fake payment screen:</b> a customer scans the shop's QR code and shows a lookalike \"payment successful\" screen from a fake or modified app, or an edited screenshot. No money moved. <b>Rule:</b> shopkeepers should confirm the credit in their own bank account, merchant app or soundbox before handing over goods.",
         "<b>Fake APK / screen-sharing app:</b> a link on WhatsApp or Telegram (\"KYC update\", \"delivery\", \"refund\", \"hospital appointment\") installs an app that asks for SMS, notification, screen-control or accessibility permission. It can then read OTPs and watch you type your PIN — both factors. <b>Rule:</b> install apps only from the official app store, refuse these permissions to unknown apps, and never share your screen while paying."]),
     Paragraph("Myths vs facts", h2),
     bl(["<b>Myth:</b> UPI itself was hacked. <b>Fact:</b> in these scams the security checks worked; a person was tricked into approving the payment.",
         "<b>Myth:</b> a refund or prize needs my PIN. <b>Fact:</b> money comes in without any PIN.",
         "<b>Myth:</b> reporting is useless. <b>Fact:</b> report quickly on the national cybercrime helpline <b>1930</b> or at <b>cybercrime.gov.in</b>, and inform your bank and UPI app at once.",
         "No bank, UPI app or police officer ever asks for your UPI PIN or OTP."]),
     Paragraph("For IT &amp; CSE students", h2),
     bl(["<b>Authentication factors:</b> possession (registered device + SIM), knowledge (PIN), and inherence (biometrics) — UPI combines the first two.",
         "<b>Device binding:</b> tying a credential to one device using a channel the attacker does not control (an SMS sent from the user's own SIM).",
         "<b>Fraud detection:</b> real-time risk scoring with machine learning; the challenge is to stop fraud without blocking genuine payments (false positives) and to answer within milliseconds.",
         "<b>Social engineering:</b> the weakest link is often the human, so security design includes warnings, limits and cooling-off steps, not only cryptography.",
         "Career paths: fraud analytics, payments security, security operations (SOC), mobile app security."]),
     KeepTogether([Paragraph("Quick Quiz", h2),
     nl(["<b>Do you need a UPI PIN to receive money?</b> — No, never.",
         "<b>Who checks your UPI PIN?</b> — Only your own (remitter) bank.",
         "<b>What are the two factors in a UPI payment?</b> — The registered phone/SIM (have) and the UPI PIN (know).",
         "<b>Why does device binding send an SMS from your SIM?</b> — To prove the app is on the phone that holds your registered number.",
         "<b>A customer shows a \"payment successful\" screen. Is that proof?</b> — No; check your own bank account, merchant app or soundbox."])]),
     Paragraph("Sources", h2),
     ListFlowable([Paragraph(f'{t}<br/><font size="7.5">{u}</font>', small) for t, u in SOURCES], bulletType="bullet", leftIndent=12)]

SimpleDocTemplate(f"{O}/Tech11_UPI_Fraud_Locks_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Interesting Tech 11 - UPI fraud and the 3 locks of UPI security").build(s)
print("ok")
