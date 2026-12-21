# Interesting Tech 08 — Bank down for a day: how does a UPI payment really work?

Files: Tech08_Bank_Outage_UPI_long.mp4, Tech08_Bank_Outage_UPI_short.mp4
Playlist: Interesting Tech: Electronics, IT & CSE — https://www.youtube.com/playlist?list=PLEtuzjdbBOVM

---

## LONG VIDEO

### Title
Kotak Bank Down: How Does a UPI Payment Really Work?

### Description
How a UPI payment really works, explained through the Kotak Mahindra Bank outage of 14 December 2026. Late on Sunday night (13 Dec), Kotak customers began reporting failed UPI payments; net banking and the bank's apps were hit too, with over 600 Downdetector reports by about 8:30 AM. The bank said its security monitoring found suspicious activity in parts of its cloud infrastructure, paused services as a precaution, restored everything by 7:44 PM IST, and found no customer data compromise or financial loss so far. We open up a ₹500 UPI payment: your app, its PSP bank, the NPCI switch and mapper (UPI ID → account), your bank's core banking debit with an encrypted PIN, and the shop's bank credit. Then: why one bank's outage stops only its own customers, the RBI rule for "money debited, payment failed" (back by T+1, else ₹100 a day), why a bank shuts down on purpose, and why a second linked bank cuts one bad day to about four minutes (example). 💳

📄 Free Theory PDF (UPI flow diagram, RBI refund table, calculations, quiz, sources):
https://github.com/rohitkukreja705/EasyRGPV/blob/main/07-Interesting-Tech/Tech08-Bank-Outage-UPI.pdf

⏱️ Chapters
0:00 Intro – one bank down, UPI stuck
0:16 The News – 14 Dec 2026
0:52 The 5 Players of UPI
1:13 Step by Step – a ₹500 payment
1:48 Why Only One Bank Was Hit
2:07 Money Debited, Payment Failed – RBI T+1 rule
2:30 Graph – refund delay + second bank
2:52 Calculation – 9,537 payments per second
3:14 Why Shut Down on Purpose?
3:36 Myths vs Facts
3:57 For IT & CSE Students
4:20 Quick Quiz
4:39 Next Topic

✅ What you'll learn:
• The five systems every UPI payment passes through
• Who checks your UPI PIN, and why the app never sees your money
• Why a single bank's outage blocks only payments from or into that bank
• The RBI refund deadline and the ₹100-a-day compensation
• Idempotency, timeouts and incident response, in plain words

⚠️ Note: The news facts come from the sources below. The "one bad day a year" backup-bank numbers are a worked example, not news data. No bank or app ever asks for your UPI PIN or OTP.

📰 Sources
• Business Today (14 Dec 2026) – Hours of disruption, failed UPI payments: what went wrong at Kotak Bank: https://www.businesstoday.in/industry/banks/story/hours-of-disruption-failed-upi-payments-what-went-wrong-at-kotak-bank-573241-2026-12-14
• Inc42 (14 Dec 2026) – Kotak Mahindra Bank outage hits UPI payments, digital banking: https://inc42.com/buzz/kotak-mahindra-bank-outage-hits-upi-payments-digital-banking/
• Trak.in (15 Dec 2026) – Kotak Mahindra Bank restores UPI, digital apps after cloud security scare: https://trak.in/stories/kotak-mahindra-bank-restores-upi-digital-apps-cloud-security-scare/
• YourStory (14 Dec 2026) – Kotak Mahindra Bank services disrupted nationwide: https://yourstory.com/2026/12/kotak-mahindra-bank-services-disrupted-nationwide
• The Week (14 Dec 2026) – Kotak Bank outage crosses 16 hours: https://www.theweek.in/news/biz-tech/2026/12/14/kotak-bank-outage-crosses-16-hours-when-will-upi-and-mobile-banking-be-back.html
• Business Today (1 Dec 2026) – UPI in November: a record 824 million a day: https://www.businesstoday.in/latest/trends/photo/upi-in-november-about-9500-payments-every-second-and-a-record-824-million-a-day-570538-2026-12-01
• Free Press Journal – UPI transactions 24.72 billion in November: https://www.freepressjournal.in/tech/scan-pay-repeat-indias-upi-transactions-surge-21-to-2472-billion-in-november
• DD India (1 Dec 2026) – UPI Rs 31.13 lakh crore in November: https://ddindia.co.in/2026/12/upi-transactions-ease-from-festive-high-to-rs-31-13-lakh-crore-in-november/
• RBI FAQ – TAT and compensation for failed transactions: https://www.rbi.org.in/commonperson/English/Scripts/FAQs.aspx?Id=3074
• NPCI circular OC-93 – TAT and customer compensation for failed transactions: https://www.npci.org.in/PDF/npci/imps/circular/2019/IMPS-UPI-I-OC-93-I-FY-19-20-I-Harmonisation-of-Turn-Around-Time(TAT)-and-customer-compensation-for-failed-transaction.pdf

▶️ Next: Mini Projects 01 – Automatic Street Light (LDR)
📚 Full playlist (Interesting Tech: Electronics, IT & CSE): https://www.youtube.com/playlist?list=PLEtuzjdbBOVM

🔔 Now you know what your phone does in those few seconds. Subscribe — a new tech topic, explained properly, every day!

#UPI #KotakBank #HowUPIWorks
#NPCI #DigitalPayments #SystemDesign #CyberSafety #TechExplained

### Tags (Show more → Tags)
how upi works, upi payment flow, kotak bank outage, kotak mahindra bank down, upi not working, npci switch explained, upi pin security, upi failed transaction refund, rbi t+1 rule upi, upi system design, idempotency explained, bank outage cloud security, digital payments india, upi for engineering students

### Settings
• Audience: No, it's not made for kids
• Category: Education
• Language: English
• Altered or synthetic content: Yes — AI voice clone of the creator's own voice (this render used the Kokoro AI voice fallback; still set this to Yes)
• Thumbnail: upload Thumb_Tech08_Bank_Outage_UPI.jpg (sent with the videos)
• End screen: Subscribe + "Best for viewer" video (outro is ~20 s, Subscribe box lower-right)
• Playlist: Interesting Tech: Electronics, IT & CSE (https://www.youtube.com/playlist?list=PLEtuzjdbBOVM)

---

## SHORT

### Title
Bank Down, UPI Stuck: Why Only One Bank? #shorts #upi

### Description
On 14 Dec 2026, Kotak Mahindra Bank paused UPI after suspicious activity in its cloud setup. Why only its customers? Your bank must DEBIT you, and if its systems are offline, there's no debit and no payment. Debited but failed? It must come back by T+1, or you get ₹100 a day (RBI rule). 💳
Full video + free theory PDF on the channel 👆
📄 PDF: https://github.com/rohitkukreja705/EasyRGPV/blob/main/07-Interesting-Tech/Tech08-Bank-Outage-UPI.pdf

#shorts #UPI #KotakBank #NPCI #TechExplained #DigitalPayments

### Settings
• Related video (in Short's upload screen): link the long "Kotak Bank Down: How Does a UPI Payment Really Work?" video
• Playlist: Interesting Tech: Electronics, IT & CSE (https://www.youtube.com/playlist?list=PLEtuzjdbBOVM)

---

## Weekly scheduling tip
2 topics per day: long videos at 6:00 PM and 8:00 PM, Shorts at 1:00 PM and 4:00 PM. Upload with Visibility → Schedule, and add both the long video and the Short to the playlist.
