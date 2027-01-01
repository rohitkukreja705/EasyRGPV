# Content plan

Two topics per day (from 2026-12-03). Each topic → 1 long video (3–5 min, 1920x1080) + 1 Short (≤60 s, 1080x1920) + 1 theory PDF.
**Schedule rule (owner decision 2026-12-26):**
- **Until 2027-01-03 (IST) — 4 topics per run:** the next two **regular** topics (next unchecked in sections 3 → 4 → 5 → 6; all of section 4 Mini Projects first) + two **Trending Tech** topics (section 7, two different areas in the ECE → IT → CSE rotation).
- **From 2027-01-04 — 1 topic per run:** alternate. If the most recent topic committed to `pipeline/topics/` is a Trending Tech topic (`tech*`), make a regular one; otherwise make Trending Tech.

**Update 2026-12-23 (owner):** Mini-project Shorts and the Kotak bank/UPI outage video performed best. So: finish all of section 4 (Mini Projects, now 14 topics) before minor/major projects, and in section 7 prefer stories that touch students' money, phone or safety (UPI/banking, scams, phone prices, app outages) when choosing between trends of similar size.

Work top to bottom. Mark `[x]` when the PDF is pushed and videos are delivered.
Before starting a new lab, check the current RGPV syllabus list for that subject and adjust.

## 1. Lab Practicals — BT-104 Basic Electrical & Electronics Engg.
- [x] 01 Verification of Ohm's Law
- [x] 02 Verification of KVL & KCL
- [x] 03 Verification of Superposition Theorem
- [x] 04 Verification of Thevenin's Theorem
- [x] 05 Verification of Norton's Theorem
- [x] 06 Maximum Power Transfer Theorem
- [x] 07 R-L-C series AC circuit: impedance & power factor
- [x] 08 Single-phase transformer: turns ratio / efficiency
- [x] 09 Star & delta connection: line vs phase voltage/current
- [x] 10 PN junction diode V-I characteristics
- [x] 11 Zener diode characteristics & voltage regulator
- [x] 12 Half-wave rectifier
- [x] 13 Full-wave bridge rectifier (with/without filter)
- [x] 14 Transistor CE configuration characteristics
- [x] 15 Logic gates verification (AND, OR, NOT, NAND, NOR, XOR)

## 2. Electronic Components
- [x] Resistor (colour code, power rating)
- [x] Capacitor (types, charging/discharging)
- [x] Inductor
- [x] Diode / LED / Zener
- [x] BJT (NPN/PNP as switch)
- [x] MOSFET
- [x] Relay
- [x] Op-amp basics
- [x] 555 timer IC
- [x] Voltage regulators (7805, LM317)
- [x] Sensors: LDR, thermistor, IR, ultrasonic, soil moisture

## 3. Basic Circuits
- [x] Voltage divider
- [x] RC low-pass / high-pass filter
- [x] Transistor switch driving a relay
- [x] 555 astable LED blinker
- [x] 555 monostable timer
- [x] Op-amp inverting / non-inverting amplifier
- [x] H-bridge motor driver
- [x] 5 V regulated power supply

## 4. Mini Projects
- [x] Automatic street light (LDR)
- [x] Water level indicator
- [x] Fire alarm (thermistor)
- [x] IR obstacle detector
- [x] Rain alarm (water sensor + BC547 + buzzer)
- [x] Clap switch (mic + transistor + relay)
- [x] Touch-free hand sanitizer / tap (IR + relay pump)
- [x] Dark-activated night lamp with auto-off timer (LDR + 555)
- [x] Mobile charger from 9 V battery (7805, heat & current limits)
- [x] Burglar / door-open alarm (reed switch + 555)
- [x] Automatic plant watering without microcontroller (soil probe + transistor + pump)
- [x] Gas leak alarm (MQ-2 + comparator + buzzer)
- [x] Line-follower robot without code (2 IR + 2 transistors + motors)
- [x] Smart doorbell with LED + buzzer and 10 s timer (555 monostable)

## 5. Minor Projects
- [x] ESP32 automatic plant watering system
- [x] Arduino/ESP32 home automation (relay + app)
- [x] Ultrasonic smart dustbin

## 6. Major Projects
- [x] IoT health monitoring wearable
- [x] Smart lane-based traffic management

## 7. Trending Tech — Electronics, IT & CSE (1 per day after components are done)
**Trend-first (owner decision, 2026-12-15).** Each run picks a topic from what is trending *right now* in that day's area, rotating ECE → IT → CSE (continue from the last `[x]` entry's area).

How to pick the trending topic each run:
1. WebSearch (standard; extended only if thin) for news from the **last 14 days** in that area, India first, then global. Good sources: The Hindu / ET Tech / Business Standard / Mint / NDTV Gadgets, PIB & MeitY, NPCI, TRAI, ISRO, company blogs/press releases, IEEE Spectrum, The Verge, TechCrunch.
   Areas: ECE = chips & semiconductors (India fabs, new processors), phones & gadgets, EVs & batteries, 5G/6G, satellites, wearables. IT = UPI & fintech, cyber-fraud & scams, cloud/data centres, telecom & internet rules, apps. CSE = AI models & tools, coding tools, big outages/bugs, algorithms in the news, quantum computing.
2. Pick the story an engineering student would most want explained: big, recent, and with real tech underneath. Skip pure business/stock/politics stories, rumours, and anything only one low-quality site reports.
3. The video is not a news read-out. Title (English) = the trend hook (e.g. "India's First Chip Fab: How Is a Chip Actually Made?"), body = **how the underlying technology works** (diagram/flowchart/animation), real numbers from the sources, what it means for students/jobs, myths vs facts, quick quiz.
4. Verify every fact and number in **at least 2 reliable sources**, keep the dates exact, and list the sources (title + link) under "📰 Sources" in the upload-text description. No claims beyond what the sources say. Politics, if a story touches it: facts only, no opinion.
5. Add the chosen topic to the list below as `- [x] [AREA] <title> (trend: <one-line news peg, date>)`.
6. If nothing good is trending in that area, take the next unchecked evergreen topic from the backup list below instead.

Format: same long + Short + PDF + thumbnail. For IT/CSE topics, show ideas with diagrams and step-by-step animations (packets, bits, hashes, tables), not circuits. Security topics stay defensive (how to stay safe), never how to attack. Thumbnail callout states the surprising fact from the news.

### Done (trend + evergreen)
- [x] [ECE] Phone charger 230 V AC ko 5 V DC kaise banata hai? (SMPS)
- [x] [IT] Fake APK se bank account khaali kaise hota hai? (Android permissions & OTP chori) (trend: I4C raids 1–3 Dec 2026, 49 arrested in 8 states over fake govt-app APK fraud; announced 10 Dec 2026)
- [x] [CSE] HTTPS ka lock khatre me? AI, cryptography ki kamzori aur post-quantum crypto (key exchange, TLS 1.3, ML-KEM hybrid) (trend: OpenAI & Anthropic said on 5 Dec 2026 that AI model testing found weaknesses in some internet cryptography; CERT-In Critical advisory CIAD-2026-0063 on 4 Dec 2026; Chrome distrusts ECDSA P-256 CA keys from 15 Mar 2027)
- [x] [ECE] Phone mehenga kyu? AI ne memory chips kaise kha li (DRAM 1T1C cell & refresh, NAND charge trap, HBM stacking/TSV, wafer trade-off) (trend: AI data-centre HBM demand tightened DRAM/NAND supply; India Jul–Sep 2026 smartphone shipments −20–23 % (IDC −23.3 %), price hikes — Business Standard 16 Dec 2026, BW Businessworld 15 Dec 2026)
- [x] [IT] 1 Jan se WhatsApp bina SIM nahi? SIM binding kaise kaam karti hai (OTP one-time check vs SIM key Ki & challenge-response, SMS-from-SIM + device binding) (trend: Ministry of Communications on 12 Dec 2026 said messaging apps must create new accounts only with SIM binding from 1 Jan 2027; graded checks for existing accounts, web/desktop unaffected — Inc42, FoneArena 12 Dec 2026, Business Today 13 Dec 2026)
- [x] [CSE] WhatsApp, Instagram ek saath band kyun? Bade apps down kaise hote hain (request path DNS → BGP → load balancer → servers → DB, shared infrastructure / single point of failure, 2021 BGP case, retry storm vs exponential backoff, availability 9s) (trend: Meta outage Mon 14 Dec 2026 from ~9:11 AM IST — WhatsApp 12,000+ and Instagram 4,000+ Downdetector India reports, cause not disclosed — YourStory, Gizbot, Telangana Today, Open Magazine 14 Dec 2026)
- [x] [ECE] India ke 10 desi chips: chip design asal me hota kaise hai? (spec → RTL/Verilog → verification → synthesis (AND+OR 12T vs AOI21+INV 8T) → place & route → signoff → tape-out → fab; fabless vs foundry, timing 1/(depth×delay), 2^64 verification, dies per wafer & yield) (trend: MeitY launched Semicon 2.0 Design Pillar on 18 Dec 2026 — ≥200 chip-design companies, 20 % → 40 % of global design workforce by 2032, 10 Indian-designed chips shown — Business Today, All India Radio, ANI 18 Dec 2026; Indian Masterminds 19 Dec 2026)
- [x] [IT] Bank down for a day: how does a UPI payment really work? (PSP app → PSP bank → NPCI switch & mapper (VPA → account) → remitter bank CBS debit with encrypted PIN → beneficiary bank credit; unique reference ID / idempotency, timeout & reversal, RBI TAT T+1 + ₹100/day, precautionary shutdown & incident response, second bank as backup, 824 M/day ≈ 9,537/s) (trend: Kotak Mahindra Bank paused UPI, net banking and its apps on 14 Dec 2026 after suspicious activity in parts of its cloud infrastructure; restored 7:44 PM IST, no data or money loss found so far — Business Today, Inc42, YourStory 14 Dec 2026; Trak.in 15 Dec 2026)
- [x] [CSE] Mistral 5: how can a 422B AI model use only 24B per word? (Mixture of Experts: dense FFN vs experts, router softmax + top-k, weighted sum, compute ∝ active params (≈17.5× less), memory ∝ total params (844 GB bf16 / 422 GB 8-bit → 8×H100), load-balancing loss, per-token pricing, licence myth) (trend: Mistral AI released open-weight MoE previews Mistral 5 Flash (422.1B total / 24.1B active) and Nano (95B / 6.7B), 1M context, on 17 Dec 2026 — Mistral docs release note 17 Dec 2026; DataCamp, InfoWorld, Analytics India Magazine 18 Dec 2026)
- [x] [ECE] India's first quantum chip: how does a superconducting qubit work? (bit vs qubit & measurement, 2^n amplitudes (10 q = 16 KB, 50 q = 18 PB), LC oscillator → Josephson junction transmon (unequal levels, ≈5 GHz), hf vs kT: room heat ≈1,240× a qubit step, 10 mK → ≈1 in 31 billion, dilution fridge & cryogenic wiring, microwave control/readout, coherence ≈2,000 ops & error correction, NQM 50–1000 qubits, myths) (trend: 10-qubit superconducting processor designed & packaged in India by Srsti Quantum + SRMIST, unveiled at Quantum Leap Day, Vijayawada (Amaravati Quantum Valley) on 21 Dec 2026, with control system, power systems and export-bound cryogenic wiring — Business Standard 20 Dec, Business Today & Hans India 21 Dec, Indian Defence News 22 Dec 2026)
- [x] [IT] UPI Fraud ₹1,701 Crore in 8 Months: How UPI Security Works (3 locks: device binding via SMS from own SIM, UPI PIN encrypted & checked by own bank = 2FA, NPCI AI/ML risk check; toy risk score; social engineering: 'enter PIN to receive' collect request, fake payment screen, fake APK/screen-share with SMS/accessibility permission; ₹8,747/case, ≈7,971 cases/day) (trend: Finance Ministry written reply in Lok Sabha, 21 Dec 2026 — 19.45 lakh UPI fraud cases worth ₹1,701.29 crore in Apr–Nov 2026 vs 17.25 lakh / ₹1,300.43 crore in all of FY26 — Inc42, IANS/Free Press Journal 21 Dec 2026, The420, Aaj Tak 22 Dec 2026)
- [x] [CSE] Microsoft Azure outage: why 287 IndiGo flights got cancelled (app → airline systems → cloud storage; copies vs shared failure across regions; uptime nines 99.9% = 8.8 h/yr; two independent systems = 99.9999%; failover & graceful degradation; myths) (trend: Azure Storage issue from ~17:30 UTC 13 Dec 2026 across multiple regions; IndiGo cancelled 287 of 2,253 flights, 812 delayed, ~51,264 passengers on 14 Dec; restored ~6 AM IST — YourStory, IBTimes UK, The News (MoCA), Travel Tomorrow, Newsgram 14 Dec 2026)
- [x] [ECE] Why don't birds on power lines get a shock? (Tech13, evergreen backup: no ECE trend in the last 14 days had enough verified detail; potential difference, R = ρL/A for 50 mm² Al, 23 µΩ / 4.5 mV / 4.5 µA, current divider, 11 kV ÷ √3 = 6.35 kV, live-line bonding, kite-manja safety)
- [x] [IT] No Network for a Day? TRAI's outage rules & how a mobile network works (cell/sector, base station, fibre backhaul, core, handover, NOC; significant outage = district > 4 h or > 10 % of a circle's cells > 4 h continuous; compensation after 24 h; > 12 h in a day = 1 day; prepaid validity + days, postpaid proportional rebate; coverage maps, typical 4G/5G speeds) (trend: TRAI amended QoS rules, reported 2 Dec 2026, effective 1 Jan 2027 (some parts 1 Apr 2027) — Beebom & The Hans India 2 Dec 2026, Gizbot 14 Dec 2026)
- [x] [CSE] Why does a 64 GB phone show only ~52 GB? (Tech15, evergreen backup: no CSE trend in the last 14 days had enough verified detail; 64×10^9 ÷ 2^30 = 59.6, gap 2.3/6.9/9.1 % at K/G/T, 2^n addressing, system partition, 4 KB blocks & size on disk)
- [x] [ECE] India's chip exports jump 7x: how is a memory chip packaged & tested? (ATMP: wafer probe, back-grind & dicing, die attach/stacking, wire bond, mould & mark, final test; known good die: 0.99^8 = 92.3 %, 0.99^16 = 85.1 %; exports ×7.4, memory ×24, ≈ 3 % of electronics exports; myth: not fabricated in India) (trend: semiconductor exports ≈ US$989.7 M in Apr–Sep 2026 vs US$133.6 M a year earlier, memory ICs US$23.1 M → 562.4 M, from assembly/test plants such as Micron Sanand — Lapaas Voice 17 Dec 2026, Dataquest 26 Dec 2026)
- [x] [IT] Online fraud? Up to ₹25,000 back from 1 Jan: RBI's rule & how 1930 freezes the money trail (mule-account layers, 1930/NCRP → CFCFRMS → banks in the trail, lien on remaining balance, speed matters; min(85 % × net loss, ₹25,000), losses ≤ ₹50,000, break-even ₹29,412, once in a lifetime, report to bank + 1930 within 5 calendar days, 45-day settlement; ₹11,158 crore saved in 32.8 lakh complaints to 30 Jun 2026) (trend: RBI customer-protection framework for digital fraud takes effect 1 Jan 2027 — CIOL 22 Dec 2026, Business Today 23 Dec 2026; Inc42 25 Jun 2026; PIB 28 Jul 2026)
- [x] [CSE] The PyMilvus hack: how one pip install can steal your passwords (software supply chain: CI bot account → GitHub release → trusted-publishing workflow → PyPI; pip picks newest match (pymilvus, >=3.0, ~=3.0.5 → 3.0.6; ==3.0.5 safe); import runs __init__.py → hidden thread reads env / cloud / Git / AI-tool keys; two bugs blocked exfiltration; live 26–35 min; ≈ 79 downloads/min → ≈ 2,000 even-spread estimate; SHA-256 hash pins, lockfiles, release age, rotate secrets) (trend: malicious pymilvus 3.0.6 released 07:24 UTC 22 Dec 2026, removed ≈ 07:50–07:59 — StepSecurity 22 Dec 2026, CSO Online 23 Dec 2026, Socket)
- [x] [ECE] Why does a 9 W LED give as much light as a 60 W bulb? (Tech19, evergreen backup: no ECE trend in the last 14 days had enough verified detail; lumens vs watts, ≈ 13 vs ≈ 90 lm/W, 2700 K blackbody → 8.4 % visible (Planck, computed), Wien peak 1,073 nm, InGaN band gap 2.76 eV, phosphor white & Stokes loss, driver, 109.5 vs 16.4 kWh/yr → ≈ ₹650/yr)
- [x] [IT] ₹3.6 crore gone in 110 IMPS transfers: how IMPS works & why a hacked vendor is so dangerous (Tech20; IMPS flow app → bank → NPCI switch → beneficiary bank, ₹5 lakh/txn limit; third-party/vendor risk: trusted channel sends legit-looking orders; ≈ ₹3.3 lakh avg, 18.7 % frozen; per-channel velocity cap illustration ₹20 lakh → trips on transfer 7; least privilege, kill switch, maker-checker; never rent your account = mule) (trend: Jio Payments Bank, 110 unauthorised IMPS transfers ≈ ₹3.63 crore on 19 Dec 2026 via a compromised third-party software vendor serving its BC agents; complaint 24 Dec, Navi Mumbai cyber police, ≈ ₹68 lakh frozen — Digit/The420 26 Dec 2026, Inc42/TOI 27 Dec 2026)
- [x] [CSE] Why Rajasthan switched off 100+ govt websites: how ransomware works (Tech21; way in → foothold → lateral spread → AES file key wrapped by RSA public key → ransom note; 2^128 / 10^12 per s ≈ 1.08 × 10^19 years; doubling-every-10-min illustration 64 vs 8 when shut at 30 min; contain → check → phased restore; patch, segmentation, MFA, 3-2-1 offline backups) (trend: suspected ransomware detected at Bhamashah State Data Centre on 24 Dec 2026; 100+ websites across 58 departments taken offline incl. e-Panjiyan, e-Mitra kept working; minister: no data stolen; linked to global wave on Microsoft-based platforms; phased restoration — Outlook India/PTI 25 Dec, YourStory 26 Dec, The420 26 Dec 2026)
- [x] [ECE] Starlink has a licence but no spectrum yet: how satellite internet works (Tech22; signal path dish → LEO satellite → gateway in India → fibre; light time 2h/c: 3.67 ms at 550 km vs 238.7 ms at 35,786 km, round trip 7.3 vs 477 ms; 65× closer → 36.3 dB / ≈ 4,234× less path loss; v = √(GM/r) = 7.59 km/s, 96 min orbit, ≈ 4.4 min pass above 25°, ≥ ≈ 184 satellites just to cover Earth once; phased array λ = 2.5 cm at 12 GHz, 90° phase step → 30° beam; myths) (trend: Rajya Sabha written reply 24 Dec 2026 by MoS Pemmasani Chandra Sekhar to MP John Brittas — Starlink, Jio Satellite, OneWeb licensed with security compliance, spectrum not assigned, administrative assignment needs Cabinet approval, no price; TRAI dish estimate ₹20,000–50,000 — Gizbot 31 Dec 2026, The Tech Portal 30 Dec 2026, Deccan Herald)
- [x] [IT] The ₹8,000 crore crypto trail: how a blockchain records every transfer (Tech23; mule accounts → layering → cash → USDT → wallets; block + previous-hash chain with real SHA-256, avalanche 116/256 bits for a one-digit change, tamper breaks the next block's prev link; private key signs, public address verifies; pseudonymous not anonymous, exits via KYC exchanges / real-name banks; crypto legal but taxed 30 % + 1 % TDS; never rent your account, 1930) (trend: Delhi Police IFSO arrested 23 across 10 states/UTs over a suspected ≈ ₹8,096 crore (≈ 88 crore USDT) trail from cyber-fraud money, 30 Dec 2026 — PTI/Free Press Journal, Crypto Times, Oneindia 30 Dec 2026)

- [x] [CSE] One employee login, Gemini 4 code copied: how passwords, 2FA & passkeys work (Tech24; credential = know/have/are, 2FA = two kinds; brute force at 10^10 guesses/s: 8 lowercase 21 s, 8 mixed ≈ 7 days, 12 mixed ≈ 1.5 million years; OTP 10^6 space but relayed live by a fake page within 30 s; passkey: challenge + domain signed by private key on phone, public key verifies, fake domain gets nothing; blast radius & least privilege; myths; 5 stay-safe steps) (trend: Google said an attacker exploited a vulnerability involving an employee credential to reach a standalone cloud testing environment and copied code of Gemini 4 Hydrogen and Carbon on 24–25 Dec 2026; no sign of access to customer, user or training data or other models; credential type and weights not disclosed — BleepingComputer, 9to5Google 29 Dec 2026)
- [x] [ECE] Why does a 10,000 mAh power bank charge your phone only ~1.5–2 times? (Tech25, evergreen backup: the only fresh ECE story, MHI's National Battery Roadmap 2047 (Autocar Professional 29 Dec 2026), had a single source; mAh × V = Wh: 37 Wh vs 19.35 Wh, boost 90 %, cable I²R 0.1 Ω → 96 % (0.4 Ω → 84 %), phone IC 92 % → 29.4 Wh ≈ 79.5 %, 1.52 full / 1.90 from 20 %, rated capacity ≈ 6,660 mAh at 5 V, 100 Wh cabin limit ≈ 27,027 mAh)
- [x] [IT] No SMS for payments up to ₹500: how bank alerts work & how to still catch fraud (Tech26; payment → CBS debit → alert engine rule → SMS via aggregator + DLT header/template check + SMSC, push via FCM/APNs, email; SMS required only > ₹500 (₹500 itself optional), email continues if registered, UPI limits/charges unchanged; illustration 20 × ₹499 = ₹9,980 with no SMS required; RBI relief min(85 %, ₹25,000) for ≤ ₹50,000, report within 5 days → ₹8,483; app alerts, email, nightly UPI history, 1930) (trend: RBI Responsible Business Conduct Third Amendment Directions 2026 (24 Jun 2026) — SMS alerts for electronic transactions ≤ ₹500 no longer required from 1 Jan 2027 — Business Today 22 Dec 2026, Telangana Today 30 Dec 2026)
- [x] [CSE] Govt bars sensitive data on unapproved AI: where does your prompt actually go? (Tech27; cloud path device → HTTPS → provider server decrypts → GPUs → history/logs; encryption in transit ≠ secret from the destination; open-weight model downloaded once and self-hosted; memory = params × bits ÷ 8: 7 B 14/7/3.5 GB, 70 B 16-bit 140 GB → 2 × 80 GB GPUs; IndiaAI ₹10,371 cr / 5 yr ≈ ₹2,074 cr/yr; myths: not a ban, open-weight ≠ open-source, local ≠ auto-secure) (trend: MeitY written reply in the Lok Sabha by MoS Jitin Prasada — confidential/sensitive info can't go to unapproved external AI; departments may self-host Indian open-weight models (Sarvam AI, BharatGen, Soket AI…) from AIKosh — BW Businessworld & Elets eGov 30 Dec 2026)

### Backup: evergreen topics (use only when nothing good is trending)
- [ ] [IT] UPI payment 2 second me kaise ho jaata hai?
- [x] [CSE] 64 GB phone me sirf ~52 GB hi kyu dikhta hai? (GB vs GiB, system files) — used as Tech15 on 27 Dec 2026
- [x] [ECE] Bird bijli ke taar pe baithe to current kyu nahi lagta? (done as Tech13, 2026-12-26)
- [ ] [IT] WhatsApp message end-to-end encrypted kaise hota hai?
- [ ] [CSE] Computer sirf 0 aur 1 se photo kaise banata hai? (binary, pixels, RGB)
- [x] [ECE] 9 W LED bulb 60 W jitni roshni kaise deta hai?
- [ ] [IT] India me internet samundar ke neeche cable se kaise aata hai?
- [ ] [CSE] Google 0.5 second me arabon pages kaise search karta hai? (indexing)
- [x] [ECE] 10000 mAh power bank se phone sirf 2 baar hi kyu charge hota hai? — used as Tech25 on 1 Jan 2027
- [ ] [IT] Website ka "https" lock asal me kya karta hai?
- [ ] [CSE] QR code aadha phata ho phir bhi scan kyu ho jaata hai? (error correction)
- [ ] [ECE] Touchscreen ungli ko kaise pehchanti hai? (capacitive sensing)
- [ ] [IT] YouTube video buffer kyu hota hai aur quality khud kaise badalti hai? (adaptive streaming)
- [ ] [CSE] ChatGPT jaisa AI agla shabd kaise predict karta hai?
- [ ] [ECE] Fast charging (65 W) battery ko kaise nahi jalaati?
- [ ] [IT] Incognito mode me sach me koi nahi dekhta?
- [ ] [CSE] 8 GB RAM vs 128 GB storage — dono me farak kya hai?
- [ ] [ECE] Remote ki IR light phone camera me dikhti hai, aankh me kyu nahi?
- [ ] [IT] OTP kaise banta hai aur 5 minute me expire kyu hota hai?
- [ ] [CSE] Strong password kitne saal me crack hoga vs "123456" kitne second me? (hashing, safe passwords)
- [ ] [ECE] Smartwatch heart rate kaise naapti hai? (PPG sensor)
- [ ] [IT] Wi-Fi ki speed router se door jaane pe kyu girti hai?
- [ ] [CSE] Sorting: 1 crore numbers 1 second me kaise sort hote hain? (O(n log n))
- [ ] [ECE] Wireless charging bina taar ke power kaise bhejti hai?
- [ ] [IT] Cloud storage me aapki photo asal me kahan rakhi hoti hai?
- [ ] [CSE] Computer virus khud ko copy kaise karta hai — aur antivirus kaise pakadta hai?
- [ ] [ECE] MCB khud trip kaise ho jaati hai?
- [ ] [IT] Domain name (google.com) se IP address kaise milta hai? (DNS)
- [ ] [CSE] Game 60 FPS pe chalne ka matlab kya hai? (GPU, frame time)
