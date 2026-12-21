# English narration (owner's cloned voice via voice_clone.py when VOICE_REF is set).
LONG = [
"On fourteen December, customers of one big bank could not pay with UPI for most of the day. So what really happens inside a UPI payment, and why did only one bank stop? This is Interesting Tech, part eight.",
"The news. Late on Sunday night, thirteen December, Kotak Mahindra Bank customers began reporting failed payments. UPI, net banking and both bank apps were hit. By about eight thirty in the morning, there were over six hundred reports on Downdetector. The bank said its security monitoring found suspicious activity in parts of its cloud infrastructure, so it paused services as a precaution. Everything was back by seven forty four PM, and the bank said no data or money loss had been found so far.",
"Every UPI payment has five players. Your app. The app's partner bank. The NPCI switch in the middle. Your own bank. And the shop's bank. In November twenty twenty six, it handled twenty four point seven two billion payments, and on its record day, about nine and a half thousand every second.",
"Let's follow a five hundred rupee payment. The app reads the shop's QR code and builds a request with a unique reference ID. NPCI's mapper finds which bank and account the shop's UPI ID belongs to. You type your PIN. It is encrypted on the phone, and only your own bank can check it. Your bank's core banking system checks the PIN and the balance, and debits five hundred rupees. Then the shop's bank credits it. When NPCI gets both OKs, both phones show success.",
"Now the outage makes sense. The debit step needs your own bank's systems. If they are paused, NPCI never gets a debit, so the payment fails. Money coming into that bank needs its systems too. But a payment between two other banks never touches them.",
"What if money is debited but the payment fails? If the credit OK does not arrive in time, NPCI tells your bank to reverse the debit. The RBI rule says the money must come back by the next day. If it is late, the bank owes you one hundred rupees for every extra day. So don't pay again in a panic. Check the status first, then complain in the app.",
"The graph. On the left, a refund on day T plus one costs nothing. Every day after that adds one hundred rupees. On the right is an example. If each bank has one bad day a year, one linked bank leaves you stuck for twenty four hours. Two linked banks, failing independently, leave you stuck for only about four minutes a year.",
"Calculation. Eight hundred twenty four million payments divided by eighty six thousand four hundred seconds is about nine thousand five hundred and thirty seven every second. A refund that comes back on eighteen December, for a payment on fourteen December, is three days late, so you are owed three hundred rupees.",
"Why would a bank shut down on purpose? Because a short stop is cheaper than letting an attacker move money or data. Security teams follow four steps. Detect the unusual activity. Contain it, by isolating the systems and pausing anything that touches money. Investigate and fix. Then restore, step by step.",
"Myths and facts. Myth: bank down means my money is gone. Fact: failed debits are reversed. Myth: UPI itself was down. Fact: the issue was inside one bank. And the dangerous one: support needs my PIN or OTP. No bank ever asks for them. Outages bring fake helplines.",
"For IT and CSE students, this is real system design. The unique reference ID gives idempotency, so a retry never pays twice. A payment is done only when both the debit and the credit are confirmed. And every system needs monitoring. These ideas lead to jobs in payments backends, site reliability, and security operations.",
"Quick quiz. Who checks your UPI PIN? Only your own bank. What does NPCI's mapper do? It turns a UPI ID into a bank and an account. Money debited but failed, by when must it return? By the next day, or one hundred rupees per day.",
"The theory PDF and all sources are in the description. If you now understand what your phone does in those few seconds, subscribe for a new topic every day. Next up: an automatic street light with an LDR, which turns on by itself at night. The link is on screen.",
]
SHORT = [
"A bank was down for a day. Why did only its UPI stop?",
"On fourteen December, Kotak Mahindra Bank paused UPI after suspicious activity in its cloud setup.",
"Your app, its partner bank, NPCI, then your bank debits, and the shop's bank credits.",
"If your bank is offline, there is no debit. No debit, no payment.",
"Debited but failed? It must come back by the next day, or you get one hundred rupees a day.",
"Link a second bank. Then one bad day becomes about four minutes.",
"Quiz. Who checks your UPI PIN? Only your bank. Never share it.",
"Full video and free PDF on the channel. Subscribe!",
]

# Same English, written in Devanagari for the Kokoro fallback (hm_omega, lang="hi"), CLAUDE.md step 3.
LONG_DV = [
"ऑन फ़ोर्टीन्थ डिसेंबर, कस्टमर्स ऑफ़ वन बिग बैंक कुड नॉट पे विद यू पी आई फ़ॉर मोस्ट ऑफ़ द डे। सो व्हाट रियली हैपन्स इनसाइड अ यू पी आई पेमेंट, एंड व्हाई डिड ओनली वन बैंक स्टॉप? दिस इज़ इंटरेस्टिंग टेक, पार्ट एट।",
"द न्यूज़। लेट ऑन संडे नाइट, थर्टीन्थ डिसेंबर, कोटक महिंद्रा बैंक कस्टमर्स बिगैन रिपोर्टिंग फ़ेल्ड पेमेंट्स। यू पी आई, नेट बैंकिंग एंड बोथ बैंक ऐप्स वर हिट। बाय अबाउट एट थर्टी इन द मॉर्निंग, देयर वर ओवर सिक्स हंड्रेड रिपोर्ट्स ऑन डाउनडिटेक्टर। द बैंक सेड इट्स सिक्योरिटी मॉनिटरिंग फ़ाउंड सस्पिशस एक्टिविटी इन पार्ट्स ऑफ़ इट्स क्लाउड इन्फ़्रास्ट्रक्चर, सो इट पॉज़्ड सर्विसेज़ ऐज़ अ प्रिकॉशन। एवरीथिंग वॉज़ बैक बाय सेवन फ़ोर्टी फ़ोर पी एम, एंड द बैंक सेड नो डेटा ऑर मनी लॉस हैड बीन फ़ाउंड सो फ़ार।",
"एवरी यू पी आई पेमेंट हैज़ फ़ाइव प्लेयर्स। योर ऐप। द ऐप्स पार्टनर बैंक। द एन पी सी आई स्विच इन द मिडल। योर ओन बैंक। एंड द शॉप्स बैंक। इन नवंबर ट्वेंटी ट्वेंटी सिक्स, इट हैंडल्ड ट्वेंटी फ़ोर पॉइंट सेवन टू बिलियन पेमेंट्स, एंड ऑन इट्स रिकॉर्ड डे, अबाउट नाइन एंड अ हाफ़ थाउज़ेंड एवरी सेकंड।",
"लेट्स फ़ॉलो अ फ़ाइव हंड्रेड रुपी पेमेंट। द ऐप रीड्स द शॉप्स क्यू आर कोड एंड बिल्ड्स अ रिक्वेस्ट विद अ यूनीक रेफ़रेंस आई डी। एन पी सी आईज़ मैपर फ़ाइंड्स विच बैंक एंड अकाउंट द शॉप्स यू पी आई आई डी बिलॉन्ग्स टू। यू टाइप योर पिन। इट इज़ एन्क्रिप्टेड ऑन द फ़ोन, एंड ओनली योर ओन बैंक कैन चेक इट। योर बैंक्स कोर बैंकिंग सिस्टम चेक्स द पिन एंड द बैलेंस, एंड डेबिट्स फ़ाइव हंड्रेड रुपीज़। देन द शॉप्स बैंक क्रेडिट्स इट। व्हेन एन पी सी आई गेट्स बोथ ओकेज़, बोथ फ़ोन्स शो सक्सेस।",
"नाउ द आउटेज मेक्स सेंस। द डेबिट स्टेप नीड्स योर ओन बैंक्स सिस्टम्स। इफ़ दे आर पॉज़्ड, एन पी सी आई नेवर गेट्स अ डेबिट, सो द पेमेंट फ़ेल्स। मनी कमिंग इनटू दैट बैंक नीड्स इट्स सिस्टम्स टू। बट अ पेमेंट बिटवीन टू अदर बैंक्स नेवर टचेज़ देम।",
"व्हाट इफ़ मनी इज़ डेबिटेड बट द पेमेंट फ़ेल्स? इफ़ द क्रेडिट ओके डज़ नॉट अराइव इन टाइम, एन पी सी आई टेल्स योर बैंक टू रिवर्स द डेबिट। द आर बी आई रूल सेज़ द मनी मस्ट कम बैक बाय द नेक्स्ट डे। इफ़ इट इज़ लेट, द बैंक ओज़ यू वन हंड्रेड रुपीज़ फ़ॉर एवरी एक्स्ट्रा डे। सो डोंट पे अगेन इन अ पैनिक। चेक द स्टेटस फ़र्स्ट, देन कम्प्लेन इन द ऐप।",
"द ग्राफ़। ऑन द लेफ़्ट, अ रिफ़ंड ऑन डे टी प्लस वन कॉस्ट्स नथिंग। एवरी डे आफ़्टर दैट ऐड्स वन हंड्रेड रुपीज़। ऑन द राइट इज़ एन एग्ज़ाम्पल। इफ़ ईच बैंक हैज़ वन बैड डे अ ईयर, वन लिंक्ड बैंक लीव्ज़ यू स्टक फ़ॉर ट्वेंटी फ़ोर आवर्स। टू लिंक्ड बैंक्स, फ़ेलिंग इंडिपेंडेंटली, लीव यू स्टक फ़ॉर ओनली अबाउट फ़ोर मिनट्स अ ईयर।",
"कैलकुलेशन। एट हंड्रेड ट्वेंटी फ़ोर मिलियन पेमेंट्स डिवाइडेड बाय एटी सिक्स थाउज़ेंड फ़ोर हंड्रेड सेकंड्स इज़ अबाउट नाइन थाउज़ेंड फ़ाइव हंड्रेड एंड थर्टी सेवन एवरी सेकंड। अ रिफ़ंड दैट कम्स बैक ऑन एटीन्थ डिसेंबर, फ़ॉर अ पेमेंट ऑन फ़ोर्टीन्थ डिसेंबर, इज़ थ्री डेज़ लेट, सो यू आर ओड थ्री हंड्रेड रुपीज़।",
"व्हाई वुड अ बैंक शट डाउन ऑन पर्पस? बिकॉज़ अ शॉर्ट स्टॉप इज़ चीपर दैन लेटिंग एन अटैकर मूव मनी ऑर डेटा। सिक्योरिटी टीम्स फ़ॉलो फ़ोर स्टेप्स। डिटेक्ट द अनयूज़ुअल एक्टिविटी। कंटेन इट, बाय आइसोलेटिंग द सिस्टम्स एंड पॉज़िंग एनीथिंग दैट टचेज़ मनी। इन्वेस्टिगेट एंड फ़िक्स। देन रिस्टोर, स्टेप बाय स्टेप।",
"मिथ्स एंड फ़ैक्ट्स। मिथ: बैंक डाउन मीन्स माय मनी इज़ गॉन। फ़ैक्ट: फ़ेल्ड डेबिट्स आर रिवर्स्ड। मिथ: यू पी आई इटसेल्फ़ वॉज़ डाउन। फ़ैक्ट: द इशू वॉज़ इनसाइड वन बैंक। एंड द डेंजरस वन: सपोर्ट नीड्स माय पिन ऑर ओ टी पी। नो बैंक एवर आस्क्स फ़ॉर देम। आउटेजेस ब्रिंग फ़ेक हेल्पलाइन्स।",
"फ़ॉर आई टी एंड सी एस ई स्टूडेंट्स, दिस इज़ रियल सिस्टम डिज़ाइन। द यूनीक रेफ़रेंस आई डी गिव्स आइडेम्पोटेंसी, सो अ रीट्राई नेवर पेज़ ट्वाइस। अ पेमेंट इज़ डन ओनली व्हेन बोथ द डेबिट एंड द क्रेडिट आर कन्फ़र्म्ड। एंड एवरी सिस्टम नीड्स मॉनिटरिंग। दीज़ आइडियाज़ लीड टू जॉब्स इन पेमेंट्स बैकएंड्स, साइट रिलायबिलिटी, एंड सिक्योरिटी ऑपरेशन्स।",
"क्विक क्विज़। हू चेक्स योर यू पी आई पिन? ओनली योर ओन बैंक। व्हाट डज़ एन पी सी आईज़ मैपर डू? इट टर्न्स अ यू पी आई आई डी इनटू अ बैंक एंड एन अकाउंट। मनी डेबिटेड बट फ़ेल्ड, बाय व्हेन मस्ट इट रिटर्न? बाय द नेक्स्ट डे, ऑर वन हंड्रेड रुपीज़ पर डे।",
"द थियरी पी डी एफ़ एंड ऑल सोर्सेज़ आर इन द डिस्क्रिप्शन। इफ़ यू नाउ अंडरस्टैंड व्हाट योर फ़ोन डज़ इन दोज़ फ़्यू सेकंड्स, सब्सक्राइब फ़ॉर अ न्यू टॉपिक एवरी डे। नेक्स्ट अप: एन ऑटोमैटिक स्ट्रीट लाइट विद एन एल डी आर, विच टर्न्स ऑन बाय इटसेल्फ़ एट नाइट। द लिंक इज़ ऑन स्क्रीन।",
]
SHORT_DV = [
"अ बैंक वॉज़ डाउन फ़ॉर अ डे। व्हाई डिड ओनली इट्स यू पी आई स्टॉप?",
"ऑन फ़ोर्टीन्थ डिसेंबर, कोटक महिंद्रा बैंक पॉज़्ड यू पी आई आफ़्टर सस्पिशस एक्टिविटी इन इट्स क्लाउड सेटअप।",
"योर ऐप, इट्स पार्टनर बैंक, एन पी सी आई, देन योर बैंक डेबिट्स, एंड द शॉप्स बैंक क्रेडिट्स।",
"इफ़ योर बैंक इज़ ऑफ़लाइन, देयर इज़ नो डेबिट। नो डेबिट, नो पेमेंट।",
"डेबिटेड बट फ़ेल्ड? इट मस्ट कम बैक बाय द नेक्स्ट डे, ऑर यू गेट वन हंड्रेड रुपीज़ अ डे।",
"लिंक अ सेकंड बैंक। देन वन बैड डे बिकम्स अबाउट फ़ोर मिनट्स।",
"क्विज़। हू चेक्स योर यू पी आई पिन? ओनली योर बैंक। नेवर शेयर इट।",
"फ़ुल वीडियो एंड फ़्री पी डी एफ़ ऑन द चैनल। सब्सक्राइब!",
]
