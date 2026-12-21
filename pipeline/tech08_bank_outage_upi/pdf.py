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
LIGHT = dict(fg=(20, 30, 50), accent=(200, 70, 10), bg=(255, 255, 255, 255), meter_c=(31, 111, 209), red=(201, 42, 42), green=(43, 138, 62), fill=(245, 247, 250, 255))
circuit(f"{O}/flow_light.png", **LIGHT); circuit(f"{O}/down_light.png", mode="down", **LIGHT)
graph(f"{O}/graph_light.png", dark=False)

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
    ("Business Today, 14 Dec 2026 — Hours of disruption, failed UPI payments: what went wrong at Kotak Bank", "https://www.businesstoday.in/industry/banks/story/hours-of-disruption-failed-upi-payments-what-went-wrong-at-kotak-bank-573241-2026-12-14"),
    ("Inc42, 14 Dec 2026 — Kotak Mahindra Bank outage hits UPI payments, digital banking", "https://inc42.com/buzz/kotak-mahindra-bank-outage-hits-upi-payments-digital-banking/"),
    ("Trak.in, 15 Dec 2026 — Kotak Mahindra Bank restores UPI, digital apps after cloud security scare", "https://trak.in/stories/kotak-mahindra-bank-restores-upi-digital-apps-cloud-security-scare/"),
    ("YourStory, 14 Dec 2026 — Kotak Mahindra Bank services disrupted nationwide", "https://yourstory.com/2026/12/kotak-mahindra-bank-services-disrupted-nationwide"),
    ("The Week, 14 Dec 2026 — Kotak Bank outage crosses 16 hours", "https://www.theweek.in/news/biz-tech/2026/12/14/kotak-bank-outage-crosses-16-hours-when-will-upi-and-mobile-banking-be-back.html"),
    ("Business Today, 1 Dec 2026 — UPI in November: about 9,500 payments every second and a record 824 million a day", "https://www.businesstoday.in/latest/trends/photo/upi-in-november-about-9500-payments-every-second-and-a-record-824-million-a-day-570538-2026-12-01"),
    ("Free Press Journal — India's UPI transactions surge 21 % to 24.72 billion in November", "https://www.freepressjournal.in/tech/scan-pay-repeat-indias-upi-transactions-surge-21-to-2472-billion-in-november"),
    ("DD India, 1 Dec 2026 — UPI transactions ease from festive high to Rs 31.13 lakh crore in November", "https://ddindia.co.in/2026/12/upi-transactions-ease-from-festive-high-to-rs-31-13-lakh-crore-in-november/"),
    ("RBI FAQ — Harmonisation of TAT and customer compensation for failed transactions", "https://www.rbi.org.in/commonperson/English/Scripts/FAQs.aspx?Id=3074"),
    ("NPCI circular OC-93 (2019) — Harmonisation of TAT and compensation for failed transactions", "https://www.npci.org.in/PDF/npci/imps/circular/2019/IMPS-UPI-I-OC-93-I-FY-19-20-I-Harmonisation-of-Turn-Around-Time(TAT)-and-customer-compensation-for-failed-transaction.pdf"),
]

s = [Paragraph("Interesting Tech 08: A Bank Went Down for a Day — How Does a UPI Payment Really Work?", h1),
     Paragraph("EasyRGPV  •  Trending Tech (IT)  •  Theory notes  •  News peg: Kotak Mahindra Bank outage, 14 Dec 2026", sub),
     Paragraph("The news (facts from the sources below)", h2),
     bl(["Customers of Kotak Mahindra Bank began reporting failed payments late on Sunday night, 13 December 2026.",
         "Affected: " + ", ".join(SERVICES) + f". Over {DD_MORNING} Downdetector reports by about 8:30 AM on 14 December; about {DD_APP_PCT} % of complaints were about the app and {DD_TRANSFER_PCT} % about fund transfers.",
         "Cause given by the bank: its security monitoring identified suspicious activity in parts of its cloud infrastructure; it worked with its cloud provider and temporarily suspended certain services as a precaution.",
         f"All affected services were restored by {RESTORED} on 14 December. The bank said its assessment so far found no customer data compromise or financial loss.",
         f"Scale of UPI: in November 2026 UPI handled {UPI_NOV_TXN_BN} billion payments worth ₹{UPI_NOV_LAKH_CR} lakh crore, with a record {UPI_PEAK_DAY_M} million payments in a single day (NPCI data)."]),
     Paragraph("The technology: five players", h2),
     KeepTogether([Image(f"{O}/flow_light.png", width=165 * mm, height=81 * mm)]),
     bl(["<b>PSP app</b> (your UPI app): reads the QR code or UPI ID (VPA), creates the request with a unique reference ID, and encrypts your UPI PIN. It never holds your money.",
         "<b>PSP bank</b>: the app's partner bank, which connects the app to NPCI.",
         "<b>NPCI switch</b>: the central hub. Its <i>mapper</i> resolves a VPA (like shop@bank) to the bank and account. It routes the debit and credit and waits for both confirmations.",
         "<b>Remitter bank</b> (your bank): its core banking system (CBS) verifies the PIN, checks the balance and debits your account. Only this bank can verify your PIN.",
         "<b>Beneficiary bank</b> (shop's bank): credits the payee's account in its CBS."]),
     Paragraph("Step by step: paying ₹500 at a shop", h2),
     nl(["The app reads the QR code → payee VPA; it builds a payment request (payer VPA, payee VPA, amount, unique reference ID).",
         "App → PSP bank → NPCI. NPCI's mapper finds the payee's bank and account.",
         "You enter your UPI PIN; it travels encrypted, and only your bank can verify it.",
         "Your bank's CBS verifies the PIN and balance and debits ₹500, then confirms to NPCI.",
         "NPCI asks the shop's bank to credit ₹500; the shop's bank confirms.",
         "With both confirmations NPCI marks the payment successful; both apps show the result, usually within seconds."]),
     KeepTogether([Paragraph("Why only one bank's customers were affected", h2),
                   Image(f"{O}/down_light.png", width=165 * mm, height=81 * mm),
                   Paragraph("The debit step needs the payer's own bank systems, and the credit step needs the payee's bank systems. When one bank pauses its systems, payments from it and into it cannot complete. A payment between two other banks does not need that bank, so it can go through. This is a <i>single point of failure</i> for that bank's customers, not for UPI as a whole.", body)]),
     Paragraph("Money debited, payment failed: the RBI rule", h2),
     Paragraph("If the credit confirmation does not arrive, the debit is reversed. Under the RBI's harmonised turnaround-time (TAT) rules, for a UPI fund transfer where your account is debited but the beneficiary is not credited, the amount must be reversed latest by <b>T + 1 day</b> (T = day of the transaction). If it is later, the bank must pay <b>₹100 per day</b> of delay beyond T + 1. Compensation does not apply to wrong credits or fraud.", body),
     tbl(["Money back on", "Days late", "Compensation"],
         [[f"T + {k}", max(0, k - 1), f"₹{compensation(k)}"] for k in range(1, 6)], [45 * mm, 35 * mm, 40 * mm]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph(f"Left: compensation owed against the day the money comes back. Right (example, not news data): if each bank is down {EX_DOWN_H} hours a year and the two banks fail independently, one linked bank means {EX_DOWN_H} hours a year without UPI ({AVAIL_1 * 100:.2f} % availability), while two linked banks mean both are down together only about {BOTH_DOWN_MIN:.0f} minutes a year ({AVAIL_2 * 100:.4f} %).", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"Load on the record day: {UPI_PEAK_DAY_M} × 10<super>6</super> / 86,400 s = <b>{PER_SEC:,.0f} payments per second</b> (average over the day; peaks are higher).", body),
     Paragraph(f"Average payment in November 2026: ₹{UPI_NOV_LAKH_CR} lakh crore / {UPI_NOV_TXN_BN} billion = <b>₹{AVG_TXN:,.0f}</b>.", body),
     Paragraph(f"Late refund: paid 14 Dec (T), back 18 Dec = T + 4 → 3 days beyond T + 1 → 3 × ₹100 = <b>₹{EX_COMP}</b>.", body),
     Paragraph(f"Backup bank (example): P(one bank down) = {EX_DOWN_H}/{HRS_YEAR} = {EX_DOWN_H / HRS_YEAR:.5f}; P(both down) = {(EX_DOWN_H / HRS_YEAR) ** 2:.2e} → {BOTH_DOWN_MIN:.1f} minutes a year.", body),
     Paragraph("Why shut down on purpose? (incident response)", h2),
     Paragraph("Security teams trade some availability for safety. A typical response: <b>detect</b> unusual activity through monitoring → <b>contain</b> it by isolating systems and pausing channels that move money → <b>investigate</b> and fix with the cloud provider → <b>restore</b> step by step while watching closely. A planned pause of a few hours costs less than an attacker moving money or data.", body),
     Paragraph("Myths vs facts, and staying safe", h2),
     bl(["<b>Myth:</b> bank down means my money is gone. <b>Fact:</b> your balance is a record in the bank's core system; failed debits are reversed under the T + 1 rule.",
         "<b>Myth:</b> UPI itself was down. <b>Fact:</b> the bank said the issue was in parts of its own cloud infrastructure.",
         "<b>Myth:</b> customer support needs my UPI PIN or OTP to fix the problem. <b>Fact:</b> no bank or app ever asks for them. Outages are a common time for fake helpline numbers; use only the official app or website.",
         "Do not repeat a payment in a panic: check the transaction status first, then raise a complaint in the app.",
         "Link a second bank account in your UPI app as a backup."]),
     Paragraph("For IT &amp; CSE students", h2),
     bl(["<b>Idempotency:</b> the unique reference ID means a retried request is recognised, so it is never paid twice.",
         "<b>Timeouts and reversal:</b> a payment is complete only when both the debit and the credit are confirmed; otherwise the debit is undone.",
         "<b>Single point of failure and monitoring:</b> each bank's CBS sits in the path of its own customers; monitoring and incident response keep downtime short.",
         "Career paths: payments backend engineering, site reliability engineering (SRE), security operations (SOC), cloud security."]),
     KeepTogether([Paragraph("Quick Quiz", h2),
     nl(["<b>Who verifies your UPI PIN?</b> — Only your own (remitter) bank.",
         "<b>What does NPCI's mapper do?</b> — Resolves a VPA to a bank and account.",
         "<b>Account debited, payment failed: deadline for reversal?</b> — T + 1 day; ₹100 per day of delay after that.",
         "<b>Why does each payment carry a unique reference ID?</b> — Idempotency: a retry cannot pay twice.",
         "<b>Why can customers of other banks still pay when one bank is down?</b> — Their payments need only their own banks and NPCI."])]),
     Paragraph("Sources", h2),
     ListFlowable([Paragraph(f'{t}<br/><font size="7.5">{u}</font>', small) for t, u in SOURCES], bulletType="bullet", leftIndent=12)]

SimpleDocTemplate(f"{O}/Tech08_Bank_Outage_UPI_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Interesting Tech 08 - Bank outage and how UPI works").build(s)
print("ok")
