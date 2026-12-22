# English narration (owner's cloned voice via voice_clone.py when VOICE_REF is set).
LONG = [
"At about eight lux, this lamp switches on by itself. At about thirteen lux, it switches off again. By the end, you will have the full circuit, the threshold calculation, and five viva answers. This is Mini Projects, part one.",
"Here is the circuit. The LDR senses the light. The LM358 compares two voltages. The BC547 drives the relay, and the relay switches the lamp. Everything runs on one twelve volt adapter.",
"Aim. Build a street light that turns on at dusk and off at dawn, with no flicker. Components. An LDR, an LM358, a BC547, a twelve volt relay, a one N four zero zero seven diode, five resistors, and a twelve volt lamp.",
"Theory. An LDR is a light dependent resistor. In bright light, it is about two kilo ohms. In the dark, it rises to tens of kilo ohms. The LDR and R one form a divider. So as it gets dark, the voltage at point A falls.",
"The LM358 works as a comparator. Point A goes to the minus input. Point B is a fixed voltage from R A and R B, and it goes to the plus input. When A falls below B, the output goes high.",
"R F feeds the output back to point B. When the lamp is off, B is four point four seven volts. When the lamp turns on, B jumps to five point three volts. Two thresholds mean the lamp cannot flicker at dusk. This is called hysteresis.",
"The op-amp output cannot drive a relay coil directly. So it drives the BC547 through four point seven kilo ohms. The transistor turns fully on, and the relay clicks. The diode across the coil absorbs the voltage spike when the relay turns off.",
"Procedure. Build the circuit and check the transistor pins and the diode band. Power it from twelve volts. Cover the LDR slowly with your hand, and measure A and B with a multimeter. Then uncover it slowly, and note when the lamp turns off.",
"Sample readings. In the evening, at ten lux, the lamp is still off. At seven lux, it turns on. In the morning, at ten and eleven lux, it stays on. Only at sixteen lux does it turn off. Same light, different state. That is hysteresis.",
"The graph. On the left, the LDR resistance rises as the light falls. On the right, the lamp turns on at eight point three lux going down, and turns off at thirteen point three lux going up. The green band is the dead zone.",
"Calculation. With the lamp off, R B and R F are in parallel, so B is four point four seven volts. The LDR must rise to sixteen point eight kilo ohms to switch on. With the lamp on, B is five point three volts, so it switches off below twelve point six kilo ohms.",
"The base current is ten point five minus zero point seven, over four point seven kilo ohms. That is two point one milliamperes. The coil needs twenty nine point five milliamperes, so the forced gain is only fourteen. Result: on at eight point three lux, off at thirteen point three lux.",
"Common mistakes. The lamp shines on the LDR, so the light keeps turning itself off. Point the LDR away from the lamp. No feedback resistor, so the relay chatters at dusk. No diode across the coil, so the transistor fails. And the BC547 pins swapped.",
"Viva. What is an LDR made of? Cadmium sulphide. Why a comparator? It gives a clean on or off output. What is hysteresis? Two different switching levels. Why the diode? To absorb the coil spike. How do you change the switching level? Replace R B with a preset.",
"The full PDF, with the table and all the viva answers, is in the description. If this saved you time on your mini project, subscribe. A new project comes every day. Next up: a water level indicator that shows how full a tank is. The link is on screen.",
]
SHORT = [
"This lamp turns on by itself at eight lux. No switch. No code.",
"An LDR's resistance rises in the dark, from two kilo ohms to sixty kilo ohms.",
"An LM358 compares it with a fixed voltage, and drives a relay.",
"Feedback gives two thresholds. On at eight lux, off at thirteen. So it never flickers.",
"Full circuit and free PDF on the channel, subscribe! So, how does this lamp turn on by itself?",
]

# Same English, written in Devanagari for the Kokoro fallback (hm_omega, lang="hi"), CLAUDE.md step 3.
LONG_DV = [
"एट अबाउट एट लक्स, दिस लैम्प स्विचेज़ ऑन बाय इटसेल्फ़। एट अबाउट थर्टीन लक्स, इट स्विचेज़ ऑफ़ अगेन। बाय द एंड, यू विल हैव द फ़ुल सर्किट, द थ्रेशोल्ड कैलकुलेशन, एंड फ़ाइव वाइवा आन्सर्स। दिस इज़ मिनी प्रोजेक्ट्स, पार्ट वन।",
"हियर इज़ द सर्किट। द एल डी आर सेंसेज़ द लाइट। द एल एम थ्री फ़िफ़्टी एट कम्पेयर्स टू वोल्टेजेस। द बी सी फ़ाइव फ़ोर्टी सेवन ड्राइव्स द रिले, एंड द रिले स्विचेज़ द लैम्प। एवरीथिंग रन्स ऑन वन ट्वेल्व वोल्ट अडैप्टर।",
"एम। बिल्ड अ स्ट्रीट लाइट दैट टर्न्स ऑन एट डस्क एंड ऑफ़ एट डॉन, विद नो फ़्लिकर। कम्पोनेंट्स। एन एल डी आर, एन एल एम थ्री फ़िफ़्टी एट, अ बी सी फ़ाइव फ़ोर्टी सेवन, अ ट्वेल्व वोल्ट रिले, अ वन एन फ़ोर ज़ीरो ज़ीरो सेवन डायोड, फ़ाइव रेज़िस्टर्स, एंड अ ट्वेल्व वोल्ट लैम्प।",
"थियरी। एन एल डी आर इज़ अ लाइट डिपेंडेंट रेज़िस्टर। इन ब्राइट लाइट, इट इज़ अबाउट टू किलो ओम्स। इन द डार्क, इट राइज़ेज़ टू टेन्स ऑफ़ किलो ओम्स। द एल डी आर एंड आर वन फ़ॉर्म अ डिवाइडर। सो ऐज़ इट गेट्स डार्क, द वोल्टेज एट पॉइंट ए फ़ॉल्स।",
"द एल एम थ्री फ़िफ़्टी एट वर्क्स ऐज़ अ कम्पेरेटर। पॉइंट ए गोज़ टू द माइनस इनपुट। पॉइंट बी इज़ अ फ़िक्स्ड वोल्टेज फ़्रॉम आर ए एंड आर बी, एंड इट गोज़ टू द प्लस इनपुट। व्हेन ए फ़ॉल्स बिलो बी, द आउटपुट गोज़ हाई।",
"आर एफ़ फ़ीड्स द आउटपुट बैक टू पॉइंट बी। व्हेन द लैम्प इज़ ऑफ़, बी इज़ फ़ोर पॉइंट फ़ोर सेवन वोल्ट्स। व्हेन द लैम्प टर्न्स ऑन, बी जम्प्स टू फ़ाइव पॉइंट थ्री वोल्ट्स। टू थ्रेशोल्ड्स मीन द लैम्प कैननॉट फ़्लिकर एट डस्क। दिस इज़ कॉल्ड हिस्टेरिसिस।",
"द ऑप-एम्प आउटपुट कैननॉट ड्राइव अ रिले कॉइल डायरेक्टली। सो इट ड्राइव्स द बी सी फ़ाइव फ़ोर्टी सेवन थ्रू फ़ोर पॉइंट सेवन किलो ओम्स। द ट्रांज़िस्टर टर्न्स फ़ुली ऑन, एंड द रिले क्लिक्स। द डायोड अक्रॉस द कॉइल एब्ज़ॉर्ब्स द वोल्टेज स्पाइक व्हेन द रिले टर्न्स ऑफ़।",
"प्रोसीजर। बिल्ड द सर्किट एंड चेक द ट्रांज़िस्टर पिन्स एंड द डायोड बैंड। पावर इट फ़्रॉम ट्वेल्व वोल्ट्स। कवर द एल डी आर स्लोली विद योर हैंड, एंड मेज़र ए एंड बी विद अ मल्टीमीटर। देन अनकवर इट स्लोली, एंड नोट व्हेन द लैम्प टर्न्स ऑफ़।",
"सैंपल रीडिंग्स। इन द ईवनिंग, एट टेन लक्स, द लैम्प इज़ स्टिल ऑफ़। एट सेवन लक्स, इट टर्न्स ऑन। इन द मॉर्निंग, एट टेन एंड इलेवन लक्स, इट स्टेज़ ऑन। ओनली एट सिक्सटीन लक्स डज़ इट टर्न ऑफ़। सेम लाइट, डिफ़रेंट स्टेट। दैट इज़ हिस्टेरिसिस।",
"द ग्राफ़। ऑन द लेफ़्ट, द एल डी आर रेज़िस्टेंस राइज़ेज़ ऐज़ द लाइट फ़ॉल्स। ऑन द राइट, द लैम्प टर्न्स ऑन एट एट पॉइंट थ्री लक्स गोइंग डाउन, एंड टर्न्स ऑफ़ एट थर्टीन पॉइंट थ्री लक्स गोइंग अप। द ग्रीन बैंड इज़ द डेड ज़ोन।",
"कैलकुलेशन। विद द लैम्प ऑफ़, आर बी एंड आर एफ़ आर इन पैरेलल, सो बी इज़ फ़ोर पॉइंट फ़ोर सेवन वोल्ट्स। द एल डी आर मस्ट राइज़ टू सिक्सटीन पॉइंट एट किलो ओम्स टू स्विच ऑन। विद द लैम्प ऑन, बी इज़ फ़ाइव पॉइंट थ्री वोल्ट्स, सो इट स्विचेज़ ऑफ़ बिलो ट्वेल्व पॉइंट सिक्स किलो ओम्स।",
"द बेस करंट इज़ टेन पॉइंट फ़ाइव माइनस ज़ीरो पॉइंट सेवन, ओवर फ़ोर पॉइंट सेवन किलो ओम्स। दैट इज़ टू पॉइंट वन मिलीएम्पियर्स। द कॉइल नीड्स ट्वेंटी नाइन पॉइंट फ़ाइव मिलीएम्पियर्स, सो द फ़ोर्स्ड गेन इज़ ओनली फ़ोर्टीन। रिज़ल्ट: ऑन एट एट पॉइंट थ्री लक्स, ऑफ़ एट थर्टीन पॉइंट थ्री लक्स।",
"कॉमन मिस्टेक्स। द लैम्प शाइन्स ऑन द एल डी आर, सो द लाइट कीप्स टर्निंग इटसेल्फ़ ऑफ़। पॉइंट द एल डी आर अवे फ़्रॉम द लैम्प। नो फ़ीडबैक रेज़िस्टर, सो द रिले चैटर्स एट डस्क। नो डायोड अक्रॉस द कॉइल, सो द ट्रांज़िस्टर फ़ेल्स। एंड द बी सी फ़ाइव फ़ोर्टी सेवन पिन्स स्वैप्ड।",
"वाइवा। व्हाट इज़ एन एल डी आर मेड ऑफ़? कैडमियम सल्फ़ाइड। व्हाई अ कम्पेरेटर? इट गिव्स अ क्लीन ऑन ऑर ऑफ़ आउटपुट। व्हाट इज़ हिस्टेरिसिस? टू डिफ़रेंट स्विचिंग लेवल्स। व्हाई द डायोड? टू एब्ज़ॉर्ब द कॉइल स्पाइक। हाउ डू यू चेंज द स्विचिंग लेवल? रिप्लेस आर बी विद अ प्रीसेट।",
"द फ़ुल पी डी एफ़, विद द टेबल एंड ऑल द वाइवा आन्सर्स, इज़ इन द डिस्क्रिप्शन। इफ़ दिस सेव्ड यू टाइम ऑन योर मिनी प्रोजेक्ट, सब्सक्राइब। अ न्यू प्रोजेक्ट कम्स एवरी डे। नेक्स्ट अप: अ वॉटर लेवल इंडिकेटर दैट शोज़ हाउ फ़ुल अ टैंक इज़। द लिंक इज़ ऑन स्क्रीन।",
]
SHORT_DV = [
"दिस लैम्प टर्न्स ऑन बाय इटसेल्फ़ एट एट लक्स। नो स्विच। नो कोड।",
"एन एल डी आर्स रेज़िस्टेंस राइज़ेज़ इन द डार्क, फ़्रॉम टू किलो ओम्स टू सिक्सटी किलो ओम्स।",
"एन एल एम थ्री फ़िफ़्टी एट कम्पेयर्स इट विद अ फ़िक्स्ड वोल्टेज, एंड ड्राइव्स अ रिले।",
"फ़ीडबैक गिव्स टू थ्रेशोल्ड्स। ऑन एट एट लक्स, ऑफ़ एट थर्टीन। सो इट नेवर फ़्लिकर्स।",
"फ़ुल सर्किट एंड फ़्री पी डी एफ़ ऑन द चैनल, सब्सक्राइब! सो, हाउ डज़ दिस लैम्प टर्न ऑन बाय इटसेल्फ़?",
]
