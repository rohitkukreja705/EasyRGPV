# English narration (owner's cloned voice via voice_clone.py when VOICE_REF is set).
LONG = [
"Four LEDs, one buzzer, and not a single line of code. This tank shows twenty five, fifty and seventy five percent, and it beeps when it is full. By the end, you will have the full circuit, the current calculation, and five viva answers. This is Mini Projects, part two.",
"Here is the circuit. Five bare wires hang in the tank. The longest one, called common, sits at the bottom and goes to plus nine volts. The other four end at twenty five, fifty, seventy five percent, and full. Each one drives its own BC547 and LED.",
"Aim. Show a tank's water level in four steps, with a buzzer when it is full. Components. Four BC547 transistors, four one kilo ohm and four four hundred seventy ohm resistors, four LEDs, a nine volt buzzer, a nine volt battery, and five probe wires.",
"Theory. Pure water is a very poor conductor. But tap water has dissolved salts, so it conducts a little. Between a probe and the common wire, it acts like a resistor. In our sample, it is about fifteen kilo ohms. So when water touches a probe, a small current can flow.",
"That small current flows through the one kilo ohm resistor into the base of the BC547. The transistor turns fully on, like a closed switch. Now a bigger current flows from plus nine volts, through the four hundred seventy ohm resistor and the LED. The LED glows.",
"Each probe has its own transistor and LED. At twelve centimetres, only probe one is under water, so only the red LED glows. As the water rises, it covers probe two, then three, then four. So the number of glowing LEDs shows the level.",
"The buzzer sits in parallel with the full LED, on transistor four. When the water reaches the top probe, the blue LED glows and the buzzer sounds. That is your signal to switch off the pump. This stage carries the most current, about thirty two milliamperes.",
"Procedure. Fix the five probes at their heights, with the common wire at the bottom. Check the transistor pins and the LED legs. Connect the battery. Fill the tank slowly, and note which LEDs glow at each level. Then empty it, and check that they turn off in reverse order.",
"Sample readings. At zero and six centimetres, nothing glows. At twelve and seventeen, one LED. At twenty three and twenty seven, two. At thirty three, three. At thirty nine centimetres, all four glow and the buzzer sounds. The battery current is now seventy seven milliamperes.",
"The graph. On the left, the LEDs rise in steps, one step at each probe. On the right is the base current against water resistance. The LED stages work up to about sixty two kilo ohms. The buzzer stage needs more current, so it works only up to about twenty seven kilo ohms.",
"Calculation. The base current is eight point three volts over sixteen kilo ohms. That is about zero point five two milliamperes. The red LED needs fourteen point five milliamperes. So the forced gain is only twenty eight, far below one hundred ten. The transistor is fully saturated.",
"Transistor four carries thirty two milliamperes, so its forced gain is sixty two. Above twenty seven kilo ohms of water, this stage fails first. A full tank draws seventy seven milliamperes, so a nine volt battery lasts only about six hours. Result: four clear levels and a full tank alarm.",
"Common mistakes. The common wire is not at the bottom, so no LED glows. No base resistor, so if two probes touch, a huge current hits the transistor. Testing with distilled water, which hardly conducts. And plain iron wire, which rusts in days. Use stainless steel probes.",
"Viva. Why does tap water conduct? Dissolved salts. Why a transistor? The water current is too small for an LED. Why the one kilo ohm resistor? It protects the base if probes touch. Why four hundred seventy ohms? It limits the LED current. Why do probes corrode? Direct current causes electrolysis.",
"The PDF, with the circuit, the table and all the viva answers, is linked in the description. If this helped you choose a mini project, subscribe, there is a new one every day. Next up: a fire alarm with a thermistor, which beeps when it gets hot. The link is on screen.",
]
SHORT = [
"Four transistors, zero code, and this tank tells you when it is full.",
"Tap water conducts a little. About fifteen kilo ohms between two wires.",
"That tiny current, half a milliampere, switches on a BC547, and its LED glows.",
"Four probes at four heights, so four LEDs. The top one also sounds a buzzer.",
"Full circuit and free PDF on the channel, subscribe! So, how does this tank know it is full?",
]

# Same English, written in Devanagari for the Kokoro fallback (hm_omega, lang="hi"), CLAUDE.md step 3.
LONG_DV = [
"फ़ोर एल ई डीज़, वन बज़र, एंड नॉट अ सिंगल लाइन ऑफ़ कोड। दिस टैंक शोज़ ट्वेंटी फ़ाइव, फ़िफ़्टी एंड सेवन्टी फ़ाइव परसेंट, एंड इट बीप्स व्हेन इट इज़ फ़ुल। बाय द एंड, यू विल हैव द फ़ुल सर्किट, द करंट कैलकुलेशन, एंड फ़ाइव वाइवा आन्सर्स। दिस इज़ मिनी प्रोजेक्ट्स, पार्ट टू।",
"हियर इज़ द सर्किट। फ़ाइव बेयर वायर्स हैंग इन द टैंक। द लॉन्गेस्ट वन, कॉल्ड कॉमन, सिट्स एट द बॉटम एंड गोज़ टू प्लस नाइन वोल्ट्स। द अदर फ़ोर एंड एट ट्वेंटी फ़ाइव, फ़िफ़्टी, सेवन्टी फ़ाइव परसेंट, एंड फ़ुल। ईच वन ड्राइव्स इट्स ओन बी सी फ़ाइव फ़ोर्टी सेवन एंड एल ई डी।",
"एम। शो अ टैंक्स वॉटर लेवल इन फ़ोर स्टेप्स, विद अ बज़र व्हेन इट इज़ फ़ुल। कम्पोनेंट्स। फ़ोर बी सी फ़ाइव फ़ोर्टी सेवन ट्रांज़िस्टर्स, फ़ोर वन किलो ओम एंड फ़ोर फ़ोर हंड्रेड सेवन्टी ओम रेज़िस्टर्स, फ़ोर एल ई डीज़, अ नाइन वोल्ट बज़र, अ नाइन वोल्ट बैटरी, एंड फ़ाइव प्रोब वायर्स।",
"थियरी। प्योर वॉटर इज़ अ वेरी पुअर कंडक्टर। बट टैप वॉटर हैज़ डिज़ॉल्व्ड सॉल्ट्स, सो इट कंडक्ट्स अ लिटिल। बिटवीन अ प्रोब एंड द कॉमन वायर, इट एक्ट्स लाइक अ रेज़िस्टर। इन आवर सैंपल, इट इज़ अबाउट फ़िफ़्टीन किलो ओम्स। सो व्हेन वॉटर टचेज़ अ प्रोब, अ स्मॉल करंट कैन फ़्लो।",
"दैट स्मॉल करंट फ़्लोज़ थ्रू द वन किलो ओम रेज़िस्टर इनटू द बेस ऑफ़ द बी सी फ़ाइव फ़ोर्टी सेवन। द ट्रांज़िस्टर टर्न्स फ़ुली ऑन, लाइक अ क्लोज़्ड स्विच। नाउ अ बिगर करंट फ़्लोज़ फ़्रॉम प्लस नाइन वोल्ट्स, थ्रू द फ़ोर हंड्रेड सेवन्टी ओम रेज़िस्टर एंड द एल ई डी। द एल ई डी ग्लोज़।",
"ईच प्रोब हैज़ इट्स ओन ट्रांज़िस्टर एंड एल ई डी। एट ट्वेल्व सेंटीमीटर्स, ओनली प्रोब वन इज़ अंडर वॉटर, सो ओनली द रेड एल ई डी ग्लोज़। ऐज़ द वॉटर राइज़ेज़, इट कवर्स प्रोब टू, देन थ्री, देन फ़ोर। सो द नंबर ऑफ़ ग्लोइंग एल ई डीज़ शोज़ द लेवल।",
"द बज़र सिट्स इन पैरेलल विद द फ़ुल एल ई डी, ऑन ट्रांज़िस्टर फ़ोर। व्हेन द वॉटर रीचेज़ द टॉप प्रोब, द ब्लू एल ई डी ग्लोज़ एंड द बज़र साउंड्स। दैट इज़ योर सिग्नल टू स्विच ऑफ़ द पम्प। दिस स्टेज कैरीज़ द मोस्ट करंट, अबाउट थर्टी टू मिलीएम्पियर्स।",
"प्रोसीजर। फ़िक्स द फ़ाइव प्रोब्स एट देयर हाइट्स, विद द कॉमन वायर एट द बॉटम। चेक द ट्रांज़िस्टर पिन्स एंड द एल ई डी लेग्स। कनेक्ट द बैटरी। फ़िल द टैंक स्लोली, एंड नोट विच एल ई डीज़ ग्लो एट ईच लेवल। देन एम्प्टी इट, एंड चेक दैट दे टर्न ऑफ़ इन रिवर्स ऑर्डर।",
"सैंपल रीडिंग्स। एट ज़ीरो एंड सिक्स सेंटीमीटर्स, नथिंग ग्लोज़। एट ट्वेल्व एंड सेवनटीन, वन एल ई डी। एट ट्वेंटी थ्री एंड ट्वेंटी सेवन, टू। एट थर्टी थ्री, थ्री। एट थर्टी नाइन सेंटीमीटर्स, ऑल फ़ोर ग्लो एंड द बज़र साउंड्स। द बैटरी करंट इज़ नाउ सेवन्टी सेवन मिलीएम्पियर्स।",
"द ग्राफ़। ऑन द लेफ़्ट, द एल ई डीज़ राइज़ इन स्टेप्स, वन स्टेप एट ईच प्रोब। ऑन द राइट इज़ द बेस करंट अगेंस्ट वॉटर रेज़िस्टेंस। द एल ई डी स्टेजेज़ वर्क अप टू अबाउट सिक्स्टी टू किलो ओम्स। द बज़र स्टेज नीड्स मोर करंट, सो इट वर्क्स ओनली अप टू अबाउट ट्वेंटी सेवन किलो ओम्स।",
"कैलकुलेशन। द बेस करंट इज़ एट पॉइंट थ्री वोल्ट्स ओवर सिक्सटीन किलो ओम्स। दैट इज़ अबाउट ज़ीरो पॉइंट फ़ाइव टू मिलीएम्पियर्स। द रेड एल ई डी नीड्स फ़ोर्टीन पॉइंट फ़ाइव मिलीएम्पियर्स। सो द फ़ोर्स्ड गेन इज़ ओनली ट्वेंटी एट, फ़ार बिलो वन हंड्रेड टेन। द ट्रांज़िस्टर इज़ फ़ुली सैचुरेटेड।",
"ट्रांज़िस्टर फ़ोर कैरीज़ थर्टी टू मिलीएम्पियर्स, सो इट्स फ़ोर्स्ड गेन इज़ सिक्स्टी टू। अबव ट्वेंटी सेवन किलो ओम्स ऑफ़ वॉटर, दिस स्टेज फ़ेल्स फ़र्स्ट। अ फ़ुल टैंक ड्रॉज़ सेवन्टी सेवन मिलीएम्पियर्स, सो अ नाइन वोल्ट बैटरी लास्ट्स ओनली अबाउट सिक्स आवर्स। रिज़ल्ट: फ़ोर क्लियर लेवल्स एंड अ फ़ुल टैंक अलार्म।",
"कॉमन मिस्टेक्स। द कॉमन वायर इज़ नॉट एट द बॉटम, सो नो एल ई डी ग्लोज़। नो बेस रेज़िस्टर, सो इफ़ टू प्रोब्स टच, अ ह्यूज करंट हिट्स द ट्रांज़िस्टर। टेस्टिंग विद डिस्टिल्ड वॉटर, विच हार्डली कंडक्ट्स। एंड प्लेन आयरन वायर, विच रस्ट्स इन डेज़। यूज़ स्टेनलेस स्टील प्रोब्स।",
"वाइवा। व्हाई डज़ टैप वॉटर कंडक्ट? डिज़ॉल्व्ड सॉल्ट्स। व्हाई अ ट्रांज़िस्टर? द वॉटर करंट इज़ टू स्मॉल फ़ॉर एन एल ई डी। व्हाई द वन किलो ओम रेज़िस्टर? इट प्रोटेक्ट्स द बेस इफ़ प्रोब्स टच। व्हाई फ़ोर हंड्रेड सेवन्टी ओम्स? इट लिमिट्स द एल ई डी करंट। व्हाई डू प्रोब्स कोरोड? डायरेक्ट करंट कॉज़ेज़ इलेक्ट्रोलिसिस।",
"द पी डी एफ़, विद द सर्किट, द टेबल एंड ऑल द वाइवा आन्सर्स, इज़ लिंक्ड इन द डिस्क्रिप्शन। इफ़ दिस हेल्प्ड यू चूज़ अ मिनी प्रोजेक्ट, सब्सक्राइब, देयर इज़ अ न्यू वन एवरी डे। नेक्स्ट अप: अ फ़ायर अलार्म विद अ थर्मिस्टर, विच बीप्स व्हेन इट गेट्स हॉट। द लिंक इज़ ऑन स्क्रीन।",
]
SHORT_DV = [
"फ़ोर ट्रांज़िस्टर्स, ज़ीरो कोड, एंड दिस टैंक टेल्स यू व्हेन इट इज़ फ़ुल।",
"टैप वॉटर कंडक्ट्स अ लिटिल। अबाउट फ़िफ़्टीन किलो ओम्स बिटवीन टू वायर्स।",
"दैट टाइनी करंट, हाफ़ अ मिलीएम्पियर, स्विचेज़ ऑन अ बी सी फ़ाइव फ़ोर्टी सेवन, एंड इट्स एल ई डी ग्लोज़।",
"फ़ोर प्रोब्स एट फ़ोर हाइट्स, सो फ़ोर एल ई डीज़। द टॉप वन ऑल्सो साउंड्स अ बज़र।",
"फ़ुल सर्किट एंड फ़्री पी डी एफ़ ऑन द चैनल, सब्सक्राइब! सो, हाउ डज़ दिस टैंक नो इट इज़ फ़ुल?",
]
