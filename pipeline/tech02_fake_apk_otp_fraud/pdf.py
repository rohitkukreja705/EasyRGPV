from common import (circuit, graph, ARRESTS, N_ARREST, N_STATES, N_LOC, PHONES, LAPTOPS, APK_COMPLAINTS, APK_LOSS, AVG_LOSS, SIDELOAD_PCT, RISKY, OTP_SPACE, TRIES, GUESS_P, NUMBERS)
from reportlab.lib.pagesizes import A4
from reportlab.platypus import KeepTogether, SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, ListFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

pdfmetrics.registerFont(TTFont("DV", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
import os
O = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(O, exist_ok=True)
circuit(f"{O}/circuit_light.png", fg=(20, 30, 50), accent=(200, 110, 0), bg=(255, 255, 255, 255), meter_c=(31, 111, 209), red=(200, 40, 40), green=(110, 200, 140), fill=(248, 249, 252, 255))
graph(f"{O}/graph_light.png", dark=False)

ss = getSampleStyleSheet()
body = ParagraphStyle("b", parent=ss["BodyText"], fontName="DV", fontSize=10.5, leading=15)
h1 = ParagraphStyle("h1", parent=body, fontName="DVB", fontSize=18, leading=23, spaceAfter=4)
h2 = ParagraphStyle("h2", parent=body, fontName="DVB", fontSize=13, leading=18, spaceBefore=10, spaceAfter=4, textColor=colors.HexColor("#C2410C"))
cell = ParagraphStyle("c", parent=body, fontSize=8.5, leading=11)
sub = ParagraphStyle("s", parent=body, textColor=colors.HexColor("#555555"))

def bl(items): return ListFlowable([Paragraph(t, body) for t in items], bulletType="bullet", leftIndent=14)
def nl(items): return ListFlowable([Paragraph(t, body) for t in items], bulletType="1", leftIndent=16)

def tbl(head, rows, cw):
    t = Table([head] + rows, colWidths=cw)
    t.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), "DV"), ("FONTNAME", (0, 0), (-1, 0), "DVB"), ("FONTNAME", (-1, 1), (-1, -1), "DVB"),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#FDE8D7")), ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                           ("ALIGN", (0, 0), (-1, -1), "CENTER"), ("FONTSIZE", (0, 0), (-1, -1), 9)]))
    return t





SRC = [("I4C Arrests 49 in ₹133 Crore Fake Government Android App Cybercrime Syndicate — Sentinel Assam, 12 Dec 2026", "https://www.sentinelassam.com/north-east-india-news/assam-news/i4c-arrests-49-in-133-crore-fake-government-android-app-cybercrime-syndicate"),
       ("Fraud Alert: Fake APK Files Disguised as Govt Apps Can Empty Your Bank Account — Moneylife, 11 Dec 2026", "https://www.moneylife.in/article/fraud-alert-fake-apk-files-disguised-as-govt-apps-can-empty-your-bank-account/82431.html"),
       ("49 Held Across 8 States in Cybercrime Crackdown on Fake Govt Apps — Republic World (ANI), 10 Dec 2026", "https://www.republicworld.com/india/49-held-across-8-states-in-cybercrime-crackdown-on-fake-govt-apps-amit-shah-appeals-to-citizens-over-cyber-safety-2026-12-10-142972"),
       ("MHA Cracks Down On Cybercrime Syndicate, 49 Arrested Across 8 States — Inc42, 11 Dec 2026", "https://inc42.com/buzz/mha-cracks-down-on-cybercrime-syndicate-49-arrested-across-8-states/"),
       ("Launching enhanced fraud protection pilot in India — Google India Blog, 3 Oct 2024", "https://blog.google/intl/en-in/products/launching-enhanced-fraud-protection-pilot-in-india/"),
       ("Google pilots blocking some sideloaded apps in India — TechCrunch, 3 Oct 2024", "https://techcrunch.com/2024/10/03/google-pilots-blocking-some-sideloaded-apps-in-india"),
       ("Restricted Settings in Android 13 and 14 — Kaspersky blog", "https://kaspersky.com/blog/android-restricted-settings/49991")]
link = ParagraphStyle("l", parent=body, fontSize=9, leading=12)
s = [Paragraph("Interesting Tech 02: Fake APK se bank account khaali kaise hota hai? (Android permissions &amp; OTP chori)", h1),
     Paragraph("EasyRGPV  •  IT / Cyber safety (trend: I4C crackdown, Dec 2026)  •  Theory notes (Hinglish)", sub),
     Paragraph("Khabar (news peg)", h2),
     bl([f"1–3 December 2026: I4C (Indian Cyber Crime Coordination Centre, Home Ministry) aur state police ne <b>{N_LOC} locations, {N_STATES} states/UTs</b> me raids kiye; 10 Dec 2026 ko announce hua.",
         f"<b>{N_ARREST} arrest</b>: " + ", ".join(f"{k} {v}" for k, v in ARRESTS.items()) + f". {PHONES} mobile phones, {LAPTOPS} laptops/computers aur SIM cards zabt.",
         "Network fake Android APK banata aur failata tha — sarkari service/scheme, bill payment, messaging/video-call ya 'update' ke naam par. Layers: app developers, technical suppliers, distributors, money-mule facilitators.",
         f"2026 me National Cyber Crime Reporting Portal (NCRP) par malicious APK se judi <b>{APK_COMPLAINTS:,} complaints</b>, reported loss lagbhag <b>₹133 crore</b>."]),
     Paragraph("APK kya hai?", h2),
     Paragraph("APK (Android Package) Android app ki install file hai — andar se ek ZIP archive: <b>AndroidManifest.xml</b> (app ka naam aur maangi gayi permissions), <b>classes.dex</b> (compiled code), <b>res/ assets/</b> (icon, screens) aur <b>META-INF/</b> (developer ka digital signature). Play Store se aayi app Google pehle check karta hai; browser, WhatsApp/Telegram ya file manager se seedha install karna <b>sideloading</b> kehlata hai — yahan store ki checks skip ho jaati hain.", body),
     KeepTogether([Paragraph("Fraud ka flow (diagram)", h2), Image(f"{O}/circuit_light.png", width=165 * mm, height=90 * mm),
                   Paragraph("Laal boxes: jahan nuksaan hota hai. Hare tags: har step par chain todne ka tareeka.", body)]),
     KeepTogether([Paragraph("OTP chori: technology kaise kaam karti hai", h2),
     nl(["<b>SMS permission (RECEIVE_SMS / READ_SMS):</b> naya SMS aate hi Android permission wali apps ko bhi deliver karta hai. Malicious app message me 6-digit number (OTP) dhoondh leti hai.",
         "<b>Chupke se upload:</b> app OTP ko internet se fraudster ke server par bhej deti hai; screen par kuch nahi dikhta.",
         "<b>Notification access:</b> dusre apps ke notifications (jisme OTP bhi ho sakta hai) padh sakti hai.",
         "<b>Accessibility service:</b> screen ka content padh sakti hai aur khud tap/type kar sakti hai — sabse powerful, isliye sabse khatarnak.",
         "Fraudster in OTPs ko churaaye hue credentials ke saath use karke paisa transfer karta hai, phir money-mule accounts se aage ghumata hai."])]),
     Paragraph("Android/Google ki suraksha layers", h2),
     bl([f"<b>Google Play Protect — India pilot (Oct 2024 se):</b> browser, messaging app ya file manager se sideload ki gayi app agar {', '.join(RISKY)} maange, to install block. Google ke analysis me badi fraud-malware families ke &gt;{SIDELOAD_PCT} % installs aise internet-sideloading sources se aaye.",
         "<b>Restricted settings (Android 13+):</b> sideloaded app ke liye Accessibility aur Notification Listener by default band; user khud 'Allow restricted settings' dabaye tabhi khulta hai — isliye yeh option kabhi kisi ke kehne par mat dabao. (Note: yeh perfect nahi hai, malware ise bypass karne ki koshish karte hain.)"]),
     KeepTogether([Paragraph("Real numbers (news reports)", h2),
     tbl(["Kya", "Number"], [[a, b] for a, b in NUMBERS], [70 * mm, 100 * mm])]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph(f"Left: state-wise arrests (total {N_ARREST}). Right: Google ke mutabik badi fraud-malware families ke &gt;{SIDELOAD_PCT} % installs internet sideloading se.", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"Average reported loss per APK complaint = ₹133 crore ÷ {APK_COMPLAINTS:,} = ₹{APK_LOSS:,.0f} ÷ {APK_COMPLAINTS:,} ≈ <b>₹{round(AVG_LOSS, -2):,.0f}</b> (simple average; asli cases me kam-zyada).", body),
     Paragraph(f"6-digit OTP: 10⁶ = <b>{OTP_SPACE:,}</b> combinations. Maan lo bank {TRIES} try deta hai → random guess se sahi hone ka chance = {TRIES}/{OTP_SPACE:,} = <b>{GUESS_P * 100:.4f} %</b>. Isliye fraudster OTP guess nahi karta, use churata hai (malicious app ya phone call par pooch kar).", body),
     Paragraph("Myths vs Sach", h2),
     bl(["<b>Myth:</b> OTP kisi ko bataya nahi to safe. <b>Sach:</b> SMS permission wali app khud padh leti hai.",
         "<b>Myth:</b> sarkari logo wala app asli hota hai. <b>Sach:</b> naam/logo copy karna aasaan hai; official website se verify karo.",
         "<b>Myth:</b> document/photo dekhne ke liye app install karni padti hai. <b>Sach:</b> 'Invitation.apk' jaisi file document nahi, app hai.",
         "<b>Myth:</b> sirf naye users fanste hain. <b>Sach:</b> urgent deadline wale messages sabko target karte hain."]),
     Paragraph("Kaise bachein", h2),
     bl(["Apps sirf Google Play / official website se; 'Install unknown apps' OFF rakho.",
         "SMS, Notification access, Accessibility jaisi permissions sirf tab do jab app ko sach me zaroorat ho.",
         "'Allow restricted settings' kisi ke kehne par mat dabao; Play Protect aur Android updates ON rakho.",
         "OTP, UPI PIN, password kabhi share nahi — bank ya sarkari officer kabhi nahi maangta.",
         "Fraud ho jaaye: turant <b>1930</b> par call karo ya <b>cybercrime.gov.in</b> par report karo, bank ko inform karo, screenshots/transaction details sambhal ke rakho."]),
     KeepTogether([Paragraph("Quick Quiz", h2),
     nl(["<b>APK andar se kya hai?</b> — ZIP archive: manifest, dex code, resources, signature.",
         "<b>Sideloading kya hai?</b> — Official app store ke bahar se app install karna.",
         "<b>OTP chori ke liye common permissions?</b> — RECEIVE_SMS / READ_SMS, notification access.",
         "<b>Sabse khatarnak permission kaun si aur kyun?</b> — Accessibility: screen padh bhi sakti hai, tap bhi kar sakti hai.",
         "<b>Cyber fraud helpline?</b> — 1930, portal cybercrime.gov.in."])]),
     Paragraph("Sources", h2)] + [Paragraph(f'{t}<br/><link href="{u}" color="blue">{u}</link>', link) for t, u in SRC]

SimpleDocTemplate(f"{O}/Tech02_Fake_APK_OTP_Fraud_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Interesting Tech 02 - Fake APK and OTP fraud").build(s)
print("ok")
