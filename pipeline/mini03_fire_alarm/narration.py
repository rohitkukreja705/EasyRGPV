# English narration (owner's cloned voice via voice_clone.py when VOICE_REF is set).
LONG = [
"Fifty seven point seven degrees. That is exactly where this circuit starts to beep. By the end, you will set the trip temperature yourself, with a full reading table and five viva answers. This is Mini Projects, part three.",
"Here is the circuit. A ten kilo ohm NTC thermistor and a two point seven kilo ohm resistor make a divider. Its middle point goes to pin three of the LM358. Two ten kilo ohm resistors hold pin two at four point five volts.",
"Aim. Build a heat alarm that beeps above a set temperature. Components. A ten kilo ohm NTC thermistor, an LM358, a BC547, a buzzer, a red LED, a nine volt battery, and five resistors.",
"Theory. NTC means negative temperature coefficient. When it gets hotter, its resistance goes down. Ours is ten kilo ohms at twenty five degrees, and about two point five kilo ohms at sixty degrees.",
"The thermistor sits on top of the divider. So when it gets hotter, the top resistance falls, and the voltage at point A rises. At thirty degrees, point A is at two point two six volts. At sixty degrees, it is at four point six nine volts.",
"The LM358 works as a comparator, with no feedback. It asks one question. Is pin three higher than pin two? When pin three goes above four point five volts, the output jumps from almost zero to about seven and a half volts. There is no weak middle state.",
"The output feeds a BC547 through four point seven kilo ohms. The transistor turns fully on, like a closed switch. Now the buzzer and the red LED get current from nine volts. Together, they need about thirty four and a half milliamperes.",
"Procedure. Build the circuit. Pin eight goes to plus nine volts, and pin four to ground. Seal the thermistor legs with heat shrink. Put it in a cup of water with a thermometer. Add hot water slowly, and note pin three and the buzzer at each temperature.",
"Sample readings. At thirty, forty and fifty degrees, pin three is below four point five volts, so it is quiet. At fifty seven degrees, it is four point four four volts, still quiet. At fifty eight degrees, it reaches four point five two volts, and the buzzer sounds.",
"The graph. On the left, the resistance falls with temperature, and crosses the two point seven kilo ohm line at fifty seven point seven degrees. On the right, pin three rises smoothly, but the output jumps in one clean step at four point five volts.",
"Calculation. The alarm trips when pin three equals pin two. That is half of nine volts, so the thermistor must equal R one, two point seven kilo ohms. Put this into the B equation, with B equal to three thousand nine hundred fifty. The trip point is fifty seven point seven degrees.",
"Now the transistor. The base current is six point eight volts over four point seven kilo ohms, about one point four five milliamperes. The load needs thirty four and a half. So the forced gain is about twenty four, far below one hundred ten. The BC547 is fully saturated.",
"In standby, the circuit draws about one point eight six milliamperes, so a nine volt battery lasts about eleven days. During an alarm, it draws about thirty nine milliamperes. Result: the alarm turned on cleanly at fifty seven point seven degrees.",
"Common mistakes. Swapping pins two and three, so it beeps when cold. Putting the thermistor at the bottom of the divider, which also reverses it. Heating it with a soldering iron, which can melt it. And forgetting that this senses heat, not smoke.",
"Viva. What is an NTC? Its resistance falls as temperature rises. Why a comparator? A sharp on or off output. Why four point five volts on pin two? It is the reference. How to change the trip point? Change R one. Why the transistor? The buzzer needs more current.",
"The free PDF is linked below. If you are building a mini project for submission, subscribe, a new working circuit comes out every day. Next up: an IR obstacle detector, which senses things without touching them. The link is on screen.",
]
SHORT = [
"Fifty eight degrees, and it beeps. Fifty seven, and it stays quiet.",
"A thermistor. Hotter means lower resistance. Ten kilo ohms at room temperature, two point seven near fifty eight.",
"Below it, two point seven kilo ohms. When both are equal, the middle is exactly four point five volts.",
"Above four point five volts, the LM358 flips, and a BC547 turns on the buzzer.",
"Free PDF on the channel, subscribe! So why fifty eight, not fifty seven?",
]

# Same English, written in Devanagari for the Kokoro fallback (hm_omega, lang="hi"), CLAUDE.md step 3.
LONG_DV = [
"फ़िफ़्टी सेवन पॉइंट सेवन डिग्रीज़। दैट इज़ एग्ज़ैक्टली व्हेयर दिस सर्किट स्टार्ट्स टू बीप। बाय द एंड, यू विल सेट द ट्रिप टेम्परेचर योरसेल्फ़, विद अ फ़ुल रीडिंग टेबल एंड फ़ाइव वाइवा आन्सर्स। दिस इज़ मिनी प्रोजेक्ट्स, पार्ट थ्री।",
"हियर इज़ द सर्किट। अ टेन किलो ओम एन टी सी थर्मिस्टर एंड अ टू पॉइंट सेवन किलो ओम रेज़िस्टर मेक अ डिवाइडर। इट्स मिडल पॉइंट गोज़ टू पिन थ्री ऑफ़ द एल एम थ्री फ़िफ़्टी एट। टू टेन किलो ओम रेज़िस्टर्स होल्ड पिन टू एट फ़ोर पॉइंट फ़ाइव वोल्ट्स।",
"एम। बिल्ड अ हीट अलार्म दैट बीप्स अबव अ सेट टेम्परेचर। कम्पोनेंट्स। अ टेन किलो ओम एन टी सी थर्मिस्टर, एन एल एम थ्री फ़िफ़्टी एट, अ बी सी फ़ाइव फ़ोर्टी सेवन, अ बज़र, अ रेड एल ई डी, अ नाइन वोल्ट बैटरी, एंड फ़ाइव रेज़िस्टर्स।",
"थियरी। एन टी सी मीन्स नेगेटिव टेम्परेचर कोएफ़िशिएंट। व्हेन इट गेट्स हॉटर, इट्स रेज़िस्टेंस गोज़ डाउन। आवर्स इज़ टेन किलो ओम्स एट ट्वेंटी फ़ाइव डिग्रीज़, एंड अबाउट टू पॉइंट फ़ाइव किलो ओम्स एट सिक्स्टी डिग्रीज़।",
"द थर्मिस्टर सिट्स ऑन टॉप ऑफ़ द डिवाइडर। सो व्हेन इट गेट्स हॉटर, द टॉप रेज़िस्टेंस फ़ॉल्स, एंड द वोल्टेज एट पॉइंट ए राइज़ेज़। एट थर्टी डिग्रीज़, पॉइंट ए इज़ एट टू पॉइंट टू सिक्स वोल्ट्स। एट सिक्स्टी डिग्रीज़, इट इज़ एट फ़ोर पॉइंट सिक्स नाइन वोल्ट्स।",
"द एल एम थ्री फ़िफ़्टी एट वर्क्स ऐज़ अ कम्पेरेटर, विद नो फ़ीडबैक। इट आस्क्स वन क्वेश्चन। इज़ पिन थ्री हायर दैन पिन टू? व्हेन पिन थ्री गोज़ अबव फ़ोर पॉइंट फ़ाइव वोल्ट्स, द आउटपुट जम्प्स फ़्रॉम ऑलमोस्ट ज़ीरो टू अबाउट सेवन एंड अ हाफ़ वोल्ट्स। देयर इज़ नो वीक मिडल स्टेट।",
"द आउटपुट फ़ीड्स अ बी सी फ़ाइव फ़ोर्टी सेवन थ्रू फ़ोर पॉइंट सेवन किलो ओम्स। द ट्रांज़िस्टर टर्न्स फ़ुली ऑन, लाइक अ क्लोज़्ड स्विच। नाउ द बज़र एंड द रेड एल ई डी गेट करंट फ़्रॉम नाइन वोल्ट्स। टुगेदर, दे नीड अबाउट थर्टी फ़ोर एंड अ हाफ़ मिलीएम्पियर्स।",
"प्रोसीजर। बिल्ड द सर्किट। पिन एट गोज़ टू प्लस नाइन वोल्ट्स, एंड पिन फ़ोर टू ग्राउंड। सील द थर्मिस्टर लेग्स विद हीट श्रिंक। पुट इट इन अ कप ऑफ़ वॉटर विद अ थर्मामीटर। ऐड हॉट वॉटर स्लोली, एंड नोट पिन थ्री एंड द बज़र एट ईच टेम्परेचर।",
"सैंपल रीडिंग्स। एट थर्टी, फ़ोर्टी एंड फ़िफ़्टी डिग्रीज़, पिन थ्री इज़ बिलो फ़ोर पॉइंट फ़ाइव वोल्ट्स, सो इट इज़ क्वाइट। एट फ़िफ़्टी सेवन डिग्रीज़, इट इज़ फ़ोर पॉइंट फ़ोर फ़ोर वोल्ट्स, स्टिल क्वाइट। एट फ़िफ़्टी एट डिग्रीज़, इट रीचेज़ फ़ोर पॉइंट फ़ाइव टू वोल्ट्स, एंड द बज़र साउंड्स।",
"द ग्राफ़। ऑन द लेफ़्ट, द रेज़िस्टेंस फ़ॉल्स विद टेम्परेचर, एंड क्रॉसेज़ द टू पॉइंट सेवन किलो ओम लाइन एट फ़िफ़्टी सेवन पॉइंट सेवन डिग्रीज़। ऑन द राइट, पिन थ्री राइज़ेज़ स्मूदली, बट द आउटपुट जम्प्स इन वन क्लीन स्टेप एट फ़ोर पॉइंट फ़ाइव वोल्ट्स।",
"कैलकुलेशन। द अलार्म ट्रिप्स व्हेन पिन थ्री इक्वल्स पिन टू। दैट इज़ हाफ़ ऑफ़ नाइन वोल्ट्स, सो द थर्मिस्टर मस्ट इक्वल आर वन, टू पॉइंट सेवन किलो ओम्स। पुट दिस इनटू द बी इक्वेशन, विद बी इक्वल टू थ्री थाउज़ेंड नाइन हंड्रेड फ़िफ़्टी। द ट्रिप पॉइंट इज़ फ़िफ़्टी सेवन पॉइंट सेवन डिग्रीज़।",
"नाउ द ट्रांज़िस्टर। द बेस करंट इज़ सिक्स पॉइंट एट वोल्ट्स ओवर फ़ोर पॉइंट सेवन किलो ओम्स, अबाउट वन पॉइंट फ़ोर फ़ाइव मिलीएम्पियर्स। द लोड नीड्स थर्टी फ़ोर एंड अ हाफ़। सो द फ़ोर्स्ड गेन इज़ अबाउट ट्वेंटी फ़ोर, फ़ार बिलो वन हंड्रेड टेन। द बी सी फ़ाइव फ़ोर्टी सेवन इज़ फ़ुली सैचुरेटेड।",
"इन स्टैंडबाय, द सर्किट ड्रॉज़ अबाउट वन पॉइंट एट सिक्स मिलीएम्पियर्स, सो अ नाइन वोल्ट बैटरी लास्ट्स अबाउट इलेवन डेज़। ड्यूरिंग एन अलार्म, इट ड्रॉज़ अबाउट थर्टी नाइन मिलीएम्पियर्स। रिज़ल्ट: द अलार्म टर्न्ड ऑन क्लीनली एट फ़िफ़्टी सेवन पॉइंट सेवन डिग्रीज़।",
"कॉमन मिस्टेक्स। स्वैपिंग पिन्स टू एंड थ्री, सो इट बीप्स व्हेन कोल्ड। पुटिंग द थर्मिस्टर एट द बॉटम ऑफ़ द डिवाइडर, विच ऑल्सो रिवर्सेज़ इट। हीटिंग इट विद अ सोल्डरिंग आयरन, विच कैन मेल्ट इट। एंड फ़ॉरगेटिंग दैट दिस सेंसेज़ हीट, नॉट स्मोक।",
"वाइवा। व्हाट इज़ एन एन टी सी? इट्स रेज़िस्टेंस फ़ॉल्स ऐज़ टेम्परेचर राइज़ेज़। व्हाई अ कम्पेरेटर? अ शार्प ऑन ऑर ऑफ़ आउटपुट। व्हाई फ़ोर पॉइंट फ़ाइव वोल्ट्स ऑन पिन टू? इट इज़ द रेफ़रेंस। हाउ टू चेंज द ट्रिप पॉइंट? चेंज आर वन। व्हाई द ट्रांज़िस्टर? द बज़र नीड्स मोर करंट।",
"द फ़्री पी डी एफ़ इज़ लिंक्ड बिलो। इफ़ यू आर बिल्डिंग अ मिनी प्रोजेक्ट फ़ॉर सबमिशन, सब्सक्राइब, अ न्यू वर्किंग सर्किट कम्स आउट एवरी डे। नेक्स्ट अप: एन आई आर ऑब्स्टेकल डिटेक्टर, विच सेंसेज़ थिंग्स विदाउट टचिंग देम। द लिंक इज़ ऑन स्क्रीन।",
]
SHORT_DV = [
"फ़िफ़्टी एट डिग्रीज़, एंड इट बीप्स। फ़िफ़्टी सेवन, एंड इट स्टेज़ क्वाइट।",
"अ थर्मिस्टर। हॉटर मीन्स लोअर रेज़िस्टेंस। टेन किलो ओम्स एट रूम टेम्परेचर, टू पॉइंट सेवन नियर फ़िफ़्टी एट।",
"बिलो इट, टू पॉइंट सेवन किलो ओम्स। व्हेन बोथ आर इक्वल, द मिडल इज़ एग्ज़ैक्टली फ़ोर पॉइंट फ़ाइव वोल्ट्स।",
"अबव फ़ोर पॉइंट फ़ाइव वोल्ट्स, द एल एम थ्री फ़िफ़्टी एट फ़्लिप्स, एंड अ बी सी फ़ाइव फ़ोर्टी सेवन टर्न्स ऑन द बज़र।",
"फ़्री पी डी एफ़ ऑन द चैनल, सब्सक्राइब! सो व्हाई फ़िफ़्टी एट, नॉट फ़िफ़्टी सेवन?",
]
