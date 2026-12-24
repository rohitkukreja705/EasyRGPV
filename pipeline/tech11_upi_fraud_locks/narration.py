# English narration (owner's cloned voice via voice_clone.py when VOICE_REF is set).
LONG = [
"Nineteen point four five lakh UPI frauds in just eight months. That is already more than the whole of last year. Yet every UPI payment passes three locks. By the end, you will know how each lock works, and the one trick scammers use to get past all three.",
"The news. On twenty first December, the finance ministry told the Lok Sabha: from April to November twenty twenty six, there were nineteen point four five lakh UPI fraud cases, worth one thousand seven hundred one crore rupees. In the whole of last year, it was seventeen point two five lakh cases.",
"Let us do the maths. One thousand seven hundred one crore over nineteen point four five lakh cases is about eight thousand seven hundred fifty rupees per case. April to November is two hundred forty four days. So that is almost eight thousand fraud cases every single day.",
"Every UPI payment must pass three locks. Lock one: your phone and SIM. Lock two: your UPI PIN. Lock three: a risk check by the bank and NPCI. Only after all three does your bank debit the money and the other bank credit it.",
"Lock one is device binding. When you set up a UPI app, it sends an SMS from your SIM. The server checks that it came from your registered number, and links the app to this phone. A new phone means doing it again. So your password alone is useless to a thief.",
"Lock two is the UPI PIN, something you know. It is encrypted on your phone, and only your own bank checks it. The phone is something you have. Together, that is two factor authentication. And the key rule from NPCI: enter your PIN only to send money, never to receive it.",
"Lock three is the risk check. NPCI runs an AI and machine learning system that flags suspicious payments for banks. Think of a simple score. A new phone, a new payee, a huge amount at two in the morning. Each adds points. Above a limit, the payment is held or declined.",
"So how do eight thousand frauds a day get through? The locks are strong, so scammers do not break them. They make you open the locks yourself. On your own phone, with your own PIN, the payment looks normal. Here are three common tricks, and the rule that beats each one.",
"Trick one: I want to pay you. A buyer on a selling app sends a request and says, enter your PIN to receive the money. But a PIN only ever sends money. If you enter it, money leaves your account. Rule: to receive money, you never type a PIN.",
"Trick two, aimed at shopkeepers: a fake payment app. The customer shows a screen that says payment successful, with the right amount and name. But no money moved at all. No lock was even touched. Rule: trust your bank account, merchant app or soundbox, not the customer's screen.",
"Trick three: a fake APK or a screen sharing app, often sent on WhatsApp. If you allow SMS or accessibility access, it can read your OTPs and watch you type your PIN. Now the scammer has both factors. Rule: never install apps from links, and never share your screen during a payment.",
"Myths and facts. Myth: UPI itself got hacked. Fact: in these tricks, the locks worked, but a person was fooled. Myth: a refund needs my PIN. Fact: money comes in without a PIN. Myth: reporting is useless. Fact: report quickly on one nine three zero, or at cybercrime dot gov dot in.",
"For IT students, this is real engineering: device binding, two factor authentication, and fraud models that must score payments in milliseconds. Quick quiz. Do you need a PIN to receive money? No. Who checks your PIN? Only your own bank. Which lock do scammers attack? You.",
"Sources and the free PDF are in the description. If this keeps your money a little safer, subscribe, and send it to someone who just started using UPI. Next up: an IR obstacle detector, a mini project that senses things without touching them. The link is on screen.",
]
SHORT = [
"Nineteen lakh UPI frauds in eight months. Yet UPI has three locks.",
"Your phone and SIM, your PIN, and an AI risk check. Scammers can't break them.",
"So they say, type your PIN to receive money. But a PIN only sends money.",
"Rule: to receive money, you never enter a PIN. Not for a refund, not for a prize.",
"Free PDF on the channel, subscribe! So, how many locks does UPI have?",
]

# Same English, written in Devanagari for the Kokoro fallback (hm_omega, lang="hi"), CLAUDE.md step 3.
LONG_DV = [
"नाइनटीन पॉइंट फ़ोर फ़ाइव लाख यू पी आई फ़्रॉड्स इन जस्ट एट मंथ्स। दैट इज़ ऑलरेडी मोर दैन द होल ऑफ़ लास्ट ईयर। येट एवरी यू पी आई पेमेंट पासेज़ थ्री लॉक्स। बाय द एंड, यू विल नो हाउ ईच लॉक वर्क्स, एंड द वन ट्रिक स्कैमर्स यूज़ टू गेट पास्ट ऑल थ्री।",
"द न्यूज़। ऑन ट्वेंटी फ़र्स्ट दिसंबर, द फ़ाइनेंस मिनिस्ट्री टोल्ड द लोक सभा: फ़्रॉम अप्रैल टू नवंबर ट्वेंटी ट्वेंटी सिक्स, देयर वर नाइनटीन पॉइंट फ़ोर फ़ाइव लाख यू पी आई फ़्रॉड केसेज़, वर्थ वन थाउज़ेंड सेवन हंड्रेड वन करोड़ रुपीज़। इन द होल ऑफ़ लास्ट ईयर, इट वॉज़ सेवनटीन पॉइंट टू फ़ाइव लाख केसेज़।",
"लेट अस डू द मैथ्स। वन थाउज़ेंड सेवन हंड्रेड वन करोड़ ओवर नाइनटीन पॉइंट फ़ोर फ़ाइव लाख केसेज़ इज़ अबाउट एट थाउज़ेंड सेवन हंड्रेड फ़िफ़्टी रुपीज़ पर केस। अप्रैल टू नवंबर इज़ टू हंड्रेड फ़ोर्टी फ़ोर डेज़। सो दैट इज़ ऑलमोस्ट एट थाउज़ेंड फ़्रॉड केसेज़ एवरी सिंगल डे।",
"एवरी यू पी आई पेमेंट मस्ट पास थ्री लॉक्स। लॉक वन: योर फ़ोन एंड सिम। लॉक टू: योर यू पी आई पिन। लॉक थ्री: अ रिस्क चेक बाय द बैंक एंड एन पी सी आई। ओनली आफ़्टर ऑल थ्री डज़ योर बैंक डेबिट द मनी एंड द अदर बैंक क्रेडिट इट।",
"लॉक वन इज़ डिवाइस बाइंडिंग। व्हेन यू सेट अप अ यू पी आई ऐप, इट सेंड्स एन एस एम एस फ़्रॉम योर सिम। द सर्वर चेक्स दैट इट केम फ़्रॉम योर रजिस्टर्ड नंबर, एंड लिंक्स द ऐप टू दिस फ़ोन। अ न्यू फ़ोन मीन्स डूइंग इट अगेन। सो योर पासवर्ड अलोन इज़ यूज़लेस टू अ थीफ़।",
"लॉक टू इज़ द यू पी आई पिन, समथिंग यू नो। इट इज़ एन्क्रिप्टेड ऑन योर फ़ोन, एंड ओनली योर ओन बैंक चेक्स इट। द फ़ोन इज़ समथिंग यू हैव। टुगेदर, दैट इज़ टू फ़ैक्टर ऑथेंटिकेशन। एंड द की रूल फ़्रॉम एन पी सी आई: एंटर योर पिन ओनली टू सेंड मनी, नेवर टू रिसीव इट।",
"लॉक थ्री इज़ द रिस्क चेक। एन पी सी आई रन्स एन ए आई एंड मशीन लर्निंग सिस्टम दैट फ़्लैग्स सस्पिशस पेमेंट्स फ़ॉर बैंक्स। थिंक ऑफ़ अ सिंपल स्कोर। अ न्यू फ़ोन, अ न्यू पेयी, अ ह्यूज अमाउंट एट टू इन द मॉर्निंग। ईच ऐड्स पॉइंट्स। अबव अ लिमिट, द पेमेंट इज़ हेल्ड ऑर डिक्लाइंड।",
"सो हाउ डू एट थाउज़ेंड फ़्रॉड्स अ डे गेट थ्रू? द लॉक्स आर स्ट्रॉन्ग, सो स्कैमर्स डू नॉट ब्रेक देम। दे मेक यू ओपन द लॉक्स योरसेल्फ़। ऑन योर ओन फ़ोन, विद योर ओन पिन, द पेमेंट लुक्स नॉर्मल। हियर आर थ्री कॉमन ट्रिक्स, एंड द रूल दैट बीट्स ईच वन।",
"ट्रिक वन: आई वॉन्ट टू पे यू। अ बायर ऑन अ सेलिंग ऐप सेंड्स अ रिक्वेस्ट एंड सेज़, एंटर योर पिन टू रिसीव द मनी। बट अ पिन ओनली एवर सेंड्स मनी। इफ़ यू एंटर इट, मनी लीव्स योर अकाउंट। रूल: टू रिसीव मनी, यू नेवर टाइप अ पिन।",
"ट्रिक टू, एम्ड एट शॉपकीपर्स: अ फ़ेक पेमेंट ऐप। द कस्टमर शोज़ अ स्क्रीन दैट सेज़ पेमेंट सक्सेसफ़ुल, विद द राइट अमाउंट एंड नेम। बट नो मनी मूव्ड एट ऑल। नो लॉक वॉज़ ईवन टच्ड। रूल: ट्रस्ट योर बैंक अकाउंट, मर्चेंट ऐप ऑर साउंडबॉक्स, नॉट द कस्टमर्स स्क्रीन।",
"ट्रिक थ्री: अ फ़ेक ए पी के ऑर अ स्क्रीन शेयरिंग ऐप, ऑफ़न सेंट ऑन व्हाट्सऐप। इफ़ यू अलाउ एस एम एस ऑर एक्सेसिबिलिटी एक्सेस, इट कैन रीड योर ओ टी पीज़ एंड वॉच यू टाइप योर पिन। नाउ द स्कैमर हैज़ बोथ फ़ैक्टर्स। रूल: नेवर इंस्टॉल ऐप्स फ़्रॉम लिंक्स, एंड नेवर शेयर योर स्क्रीन ड्यूरिंग अ पेमेंट।",
"मिथ्स एंड फ़ैक्ट्स। मिथ: यू पी आई इटसेल्फ़ गॉट हैक्ड। फ़ैक्ट: इन दीज़ ट्रिक्स, द लॉक्स वर्क्ड, बट अ पर्सन वॉज़ फ़ूल्ड। मिथ: अ रिफ़ंड नीड्स माय पिन। फ़ैक्ट: मनी कम्स इन विदाउट अ पिन। मिथ: रिपोर्टिंग इज़ यूज़लेस। फ़ैक्ट: रिपोर्ट क्विकली ऑन वन नाइन थ्री ज़ीरो, ऑर एट साइबरक्राइम डॉट गव डॉट इन।",
"फ़ॉर आई टी स्टूडेंट्स, दिस इज़ रियल इंजीनियरिंग: डिवाइस बाइंडिंग, टू फ़ैक्टर ऑथेंटिकेशन, एंड फ़्रॉड मॉडल्स दैट मस्ट स्कोर पेमेंट्स इन मिलीसेकंड्स। क्विक क्विज़। डू यू नीड अ पिन टू रिसीव मनी? नो। हू चेक्स योर पिन? ओनली योर ओन बैंक। विच लॉक डू स्कैमर्स अटैक? यू।",
"सोर्सेज़ एंड द फ़्री पी डी एफ़ आर इन द डिस्क्रिप्शन। इफ़ दिस कीप्स योर मनी अ लिटिल सेफ़र, सब्सक्राइब, एंड सेंड इट टू समवन हू जस्ट स्टार्टेड यूज़िंग यू पी आई। नेक्स्ट अप: एन आई आर ऑब्स्टेकल डिटेक्टर, अ मिनी प्रोजेक्ट दैट सेंसेज़ थिंग्स विदाउट टचिंग देम। द लिंक इज़ ऑन स्क्रीन।",
]
SHORT_DV = [
"नाइनटीन लाख यू पी आई फ़्रॉड्स इन एट मंथ्स। येट यू पी आई हैज़ थ्री लॉक्स।",
"योर फ़ोन एंड सिम, योर पिन, एंड एन ए आई रिस्क चेक। स्कैमर्स कांट ब्रेक देम।",
"सो दे से, टाइप योर पिन टू रिसीव मनी। बट अ पिन ओनली सेंड्स मनी।",
"रूल: टू रिसीव मनी, यू नेवर एंटर अ पिन। नॉट फ़ॉर अ रिफ़ंड, नॉट फ़ॉर अ प्राइज़।",
"फ़्री पी डी एफ़ ऑन द चैनल, सब्सक्राइब! सो, हाउ मेनी लॉक्स डज़ यू पी आई हैव?",
]
