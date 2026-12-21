# English narration (owner's cloned voice via voice_clone.py when VOICE_REF is set).
LONG = [
"Your phone charger and your Arduino need a steady five volts. The wall socket gives two hundred and thirty volts AC. Today we build a five volt regulated power supply. This is Basic Circuits, part eight.",
"Aim. Build a five volt regulated supply from two hundred and thirty volts AC, and measure the ripple and the output up to five hundred milliamperes. Apparatus. A nine volt transformer with a fuse, four one N four zero zero seven diodes, a twenty two hundred microfarad capacitor, a seven eight zero five with a heat sink, an LED, load resistors, a multimeter and a CRO.",
"Theory. There are four stages. The transformer gives nine volts RMS, with a peak of about twelve point seven volts. In the bridge, two diodes conduct in each half cycle, so the peak DC is about ten point nine volts. The capacitor charges at every peak and feeds the load in between. The dip is the ripple: load current divided by two f C, at one hundred hertz. Finally, the seven eight zero five holds five volts, as long as its input stays above seven volts.",
"Circuit. Fuse, transformer, the diode bridge, then C one. The diode cathodes meet at plus, and the anodes meet at minus. The plus lead of C one goes to the plus rail. Seen from the front, the seven eight zero five pins are input, ground and output. Small capacitors at its input and output keep it stable. Voltmeter one reads the input, voltmeter two reads the output, and the ammeter is in series with the load.",
"Procedure. Build with the mains off, insulate every mains joint, and fit the fuse. Check the diode bands and the capacitor polarity. Switch on with no load and note both voltmeters. Then add one hundred, forty seven, twenty two and ten ohm loads. Note the current, the output and the ripple on the CRO. Discharge C one before you change any wire.",
"Sample readings. At no load, only the LED draws about nine milliamperes, and the output is five point zero three volts. At five hundred and ten milliamperes, the ripple across C one is two point three two volts, but the output is still five point zero one volts. The input ripple grew more than fifty times. The output moved only twenty millivolts.",
"The graph. On the left, yellow is the capacitor voltage with its saw tooth ripple, and green is the flat five volt output. On the right, with twenty two hundred microfarads, the lowest input stays well above seven volts. With one thousand microfarads, it falls below seven volts at about four hundred milliamperes.",
"Calculation. At five hundred and ten milliamperes, the ripple is zero point five one, divided by two times fifty times zero point zero zero two two. That is two point three two volts. The lowest input is eight point six one volts, so it is safe. With one thousand microfarads, the input falls to five point eight volts and the output dips. We need about thirteen hundred microfarads, so we use twenty two hundred. The regulator heat is about two point four watts, and the efficiency is only about fifty one percent.",
"Common mistakes. Bare mains joints. Two hundred and thirty volts can kill, so use a fuse and cover them. A small filter capacitor, so the output dips. The electrolytic fitted backwards, or rated only ten volts. The regulator pins swapped. No heat sink, so it overheats and shuts down. And no small capacitors near its pins, so it can oscillate.",
"Viva. Why a bridge? Both halves are used, so the ripple is half. The dropout voltage of the seven eight zero five? About two volts. The peak inverse voltage on each diode? About twelve point seven volts. Why only about fifty percent efficiency? The extra voltage becomes heat. And a seven nine zero five? A minus five volt regulator.",
"The full theory PDF is in the description. If this supply gave your project a clean five volts, subscribe. A new circuit comes out every day. Next up: an automatic street light with an LDR, which switches on by itself when it gets dark. The link is on screen.",
]
SHORT = [
"Two hundred and thirty volts in, a steady five volts out. What removes the ripple?",
"Ripple is load current over two f C. And the seven eight zero five needs at least seven volts in.",
"Transformer, bridge, a big capacitor, then the regulator.",
"At five hundred milliamperes, the ripple is two point three volts. The output stays at five.",
"Yellow ripples. Green stays flat.",
"Twenty two hundred microfarads: eight point six volts minimum. One thousand microfarads: five point eight, and the output dips.",
"Viva. Dropout of the seven eight zero five? About two volts.",
"Full video and free PDF on the channel. Subscribe!",
]

# Same English, written in Devanagari for the Kokoro fallback (hm_omega, lang="hi"), CLAUDE.md step 3.
LONG_DV = [
"योर फ़ोन चार्जर एंड योर आर्डुइनो नीड अ स्टेडी फ़ाइव वोल्ट्स। द वॉल सॉकेट गिव्स टू हंड्रेड एंड थर्टी वोल्ट्स ए सी। टुडे वी बिल्ड अ फ़ाइव वोल्ट रेगुलेटेड पावर सप्लाई। दिस इज़ बेसिक सर्किट्स, पार्ट एट।",
"एम। बिल्ड अ फ़ाइव वोल्ट रेगुलेटेड सप्लाई फ़्रॉम टू हंड्रेड एंड थर्टी वोल्ट्स ए सी, एंड मेज़र द रिपल एंड द आउटपुट अप टू फ़ाइव हंड्रेड मिलीएम्पियर्स। अपरेटस। अ नाइन वोल्ट ट्रांसफ़ॉर्मर विद अ फ़्यूज़, फ़ोर वन एन फ़ोर ज़ीरो ज़ीरो सेवन डायोड्स, अ ट्वेंटी टू हंड्रेड माइक्रोफ़ैरड कपैसिटर, अ सेवन एट ज़ीरो फ़ाइव विद अ हीट सिंक, एन एल ई डी, लोड रेज़िस्टर्स, अ मल्टीमीटर एंड अ सी आर ओ।",
"थियरी। देयर आर फ़ोर स्टेजेस। द ट्रांसफ़ॉर्मर गिव्स नाइन वोल्ट्स आर एम एस, विद अ पीक ऑफ़ अबाउट ट्वेल्व पॉइंट सेवन वोल्ट्स। इन द ब्रिज, टू डायोड्स कंडक्ट इन ईच हाफ़ साइकल, सो द पीक डी सी इज़ अबाउट टेन पॉइंट नाइन वोल्ट्स। द कपैसिटर चार्जेस एट एवरी पीक एंड फ़ीड्स द लोड इन बिटवीन। द डिप इज़ द रिपल: लोड करंट डिवाइडेड बाय टू एफ़ सी, एट वन हंड्रेड हर्ट्ज़। फ़ाइनली, द सेवन एट ज़ीरो फ़ाइव होल्ड्स फ़ाइव वोल्ट्स, ऐज़ लॉन्ग ऐज़ इट्स इनपुट स्टेज़ अबव सेवन वोल्ट्स।",
"सर्किट। फ़्यूज़, ट्रांसफ़ॉर्मर, द डायोड ब्रिज, देन सी वन। द डायोड कैथोड्स मीट एट प्लस, एंड द एनोड्स मीट एट माइनस। द प्लस लीड ऑफ़ सी वन गोज़ टू द प्लस रेल। सीन फ़्रॉम द फ़्रंट, द सेवन एट ज़ीरो फ़ाइव पिन्स आर इनपुट, ग्राउंड एंड आउटपुट। स्मॉल कपैसिटर्स एट इट्स इनपुट एंड आउटपुट कीप इट स्टेबल। वोल्टमीटर वन रीड्स द इनपुट, वोल्टमीटर टू रीड्स द आउटपुट, एंड द एमीटर इज़ इन सीरीज़ विद द लोड।",
"प्रोसीजर। बिल्ड विद द मेन्स ऑफ़, इंसुलेट एवरी मेन्स जॉइंट, एंड फ़िट द फ़्यूज़। चेक द डायोड बैंड्स एंड द कपैसिटर पोलैरिटी। स्विच ऑन विद नो लोड एंड नोट बोथ वोल्टमीटर्स। देन ऐड वन हंड्रेड, फ़ोर्टी सेवन, ट्वेंटी टू एंड टेन ओम लोड्स। नोट द करंट, द आउटपुट एंड द रिपल ऑन द सी आर ओ। डिस्चार्ज सी वन बिफ़ोर यू चेंज एनी वायर।",
"सैंपल रीडिंग्स। एट नो लोड, ओनली द एल ई डी ड्रॉज़ अबाउट नाइन मिलीएम्पियर्स, एंड द आउटपुट इज़ फ़ाइव पॉइंट ज़ीरो थ्री वोल्ट्स। एट फ़ाइव हंड्रेड एंड टेन मिलीएम्पियर्स, द रिपल अक्रॉस सी वन इज़ टू पॉइंट थ्री टू वोल्ट्स, बट द आउटपुट इज़ स्टिल फ़ाइव पॉइंट ज़ीरो वन वोल्ट्स। द इनपुट रिपल ग्रू मोर दैन फ़िफ़्टी टाइम्स। द आउटपुट मूव्ड ओनली ट्वेंटी मिलीवोल्ट्स।",
"द ग्राफ़। ऑन द लेफ़्ट, येलो इज़ द कपैसिटर वोल्टेज विद इट्स सॉ टूथ रिपल, एंड ग्रीन इज़ द फ़्लैट फ़ाइव वोल्ट आउटपुट। ऑन द राइट, विद ट्वेंटी टू हंड्रेड माइक्रोफ़ैरड्स, द लोएस्ट इनपुट स्टेज़ वेल अबव सेवन वोल्ट्स। विद वन थाउज़ेंड माइक्रोफ़ैरड्स, इट फ़ॉल्स बिलो सेवन वोल्ट्स एट अबाउट फ़ोर हंड्रेड मिलीएम्पियर्स।",
"कैलकुलेशन। एट फ़ाइव हंड्रेड एंड टेन मिलीएम्पियर्स, द रिपल इज़ ज़ीरो पॉइंट फ़ाइव वन, डिवाइडेड बाय टू टाइम्स फ़िफ़्टी टाइम्स ज़ीरो पॉइंट ज़ीरो ज़ीरो टू टू। दैट इज़ टू पॉइंट थ्री टू वोल्ट्स। द लोएस्ट इनपुट इज़ एट पॉइंट सिक्स वन वोल्ट्स, सो इट इज़ सेफ़। विद वन थाउज़ेंड माइक्रोफ़ैरड्स, द इनपुट फ़ॉल्स टू फ़ाइव पॉइंट एट वोल्ट्स एंड द आउटपुट डिप्स। वी नीड अबाउट थर्टीन हंड्रेड माइक्रोफ़ैरड्स, सो वी यूज़ ट्वेंटी टू हंड्रेड। द रेगुलेटर हीट इज़ अबाउट टू पॉइंट फ़ोर वॉट्स, एंड द एफ़िशिएंसी इज़ ओनली अबाउट फ़िफ़्टी वन परसेंट।",
"कॉमन मिस्टेक्स। बेयर मेन्स जॉइंट्स। टू हंड्रेड एंड थर्टी वोल्ट्स कैन किल, सो यूज़ अ फ़्यूज़ एंड कवर देम। अ स्मॉल फ़िल्टर कपैसिटर, सो द आउटपुट डिप्स। द इलेक्ट्रोलिटिक फ़िटेड बैकवर्ड्स, ऑर रेटेड ओनली टेन वोल्ट्स। द रेगुलेटर पिन्स स्वैप्ड। नो हीट सिंक, सो इट ओवरहीट्स एंड शट्स डाउन। एंड नो स्मॉल कपैसिटर्स नियर इट्स पिन्स, सो इट कैन ऑसिलेट।",
"वाइवा। व्हाई अ ब्रिज? बोथ हाव्स आर यूज़्ड, सो द रिपल इज़ हाफ़। द ड्रॉपआउट वोल्टेज ऑफ़ द सेवन एट ज़ीरो फ़ाइव? अबाउट टू वोल्ट्स। द पीक इनवर्स वोल्टेज ऑन ईच डायोड? अबाउट ट्वेल्व पॉइंट सेवन वोल्ट्स। व्हाई ओनली अबाउट फ़िफ़्टी परसेंट एफ़िशिएंसी? द एक्स्ट्रा वोल्टेज बिकम्स हीट। एंड अ सेवन नाइन ज़ीरो फ़ाइव? अ माइनस फ़ाइव वोल्ट रेगुलेटर।",
"द फ़ुल थियरी पी डी एफ़ इज़ इन द डिस्क्रिप्शन। इफ़ दिस सप्लाई गेव योर प्रोजेक्ट अ क्लीन फ़ाइव वोल्ट्स, सब्सक्राइब। अ न्यू सर्किट कम्स आउट एवरी डे। नेक्स्ट अप: एन ऑटोमैटिक स्ट्रीट लाइट विद एन एल डी आर, विच स्विचेज़ ऑन बाय इटसेल्फ़ व्हेन इट गेट्स डार्क। द लिंक इज़ ऑन स्क्रीन।",
]
SHORT_DV = [
"टू हंड्रेड एंड थर्टी वोल्ट्स इन, अ स्टेडी फ़ाइव वोल्ट्स आउट। व्हाट रिमूव्ज़ द रिपल?",
"रिपल इज़ लोड करंट ओवर टू एफ़ सी। एंड द सेवन एट ज़ीरो फ़ाइव नीड्स एट लीस्ट सेवन वोल्ट्स इन।",
"ट्रांसफ़ॉर्मर, ब्रिज, अ बिग कपैसिटर, देन द रेगुलेटर।",
"एट फ़ाइव हंड्रेड मिलीएम्पियर्स, द रिपल इज़ टू पॉइंट थ्री वोल्ट्स। द आउटपुट स्टेज़ एट फ़ाइव।",
"येलो रिपल्स। ग्रीन स्टेज़ फ़्लैट।",
"ट्वेंटी टू हंड्रेड माइक्रोफ़ैरड्स: एट पॉइंट सिक्स वोल्ट्स मिनिमम। वन थाउज़ेंड माइक्रोफ़ैरड्स: फ़ाइव पॉइंट एट, एंड द आउटपुट डिप्स।",
"वाइवा। ड्रॉपआउट ऑफ़ द सेवन एट ज़ीरो फ़ाइव? अबाउट टू वोल्ट्स।",
"फ़ुल वीडियो एंड फ़्री पी डी एफ़ ऑन द चैनल। सब्सक्राइब!",
]
