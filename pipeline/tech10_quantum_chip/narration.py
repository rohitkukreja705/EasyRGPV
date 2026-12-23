# English narration (owner's cloned voice via voice_clone.py when VOICE_REF is set).
LONG = [
"This chip has to be colder than outer space to work. On twenty one December, India unveiled its first homegrown ten qubit quantum chip. By the end, you will know what a qubit really is, why it needs millikelvin cold, and why ten qubits is only the start.",
"The news. On twenty one December, in Vijayawada, a ten qubit superconducting processor was unveiled. It was designed and packaged in India, by Srsti Quantum and SRM Institute. Cryogenic wiring made in Amaravati was also flagged off for export.",
"First, a normal bit. It is either zero or one. A qubit can be in a mix of both, written alpha zero plus beta one. When you measure it, you get only zero or one. Alpha squared and beta squared are the chances of each answer.",
"Example. A qubit with a seventy percent chance of zero, measured one thousand times. Our simulation gave six hundred ninety six zeros. Now the big idea. Ten qubits need one thousand and twenty four numbers to describe. Each extra qubit doubles that.",
"So how do you build a qubit? Start with a tiny LC circuit on a chip, a capacitor and an inductor. With ten nano henry and one hundred femto farad, it rings at about five gigahertz. But a plain LC circuit has equal energy steps.",
"Equal steps are a problem. A pulse for zero to one also drives one to two. So the inductor is replaced by a Josephson junction: two aluminium layers with a very thin oxide between them. Now the steps are unequal, so we use only the bottom two.",
"Why so cold? One qubit step at five gigahertz is a tiny energy. At room temperature, heat is about twelve hundred times bigger, so the qubit gets scrambled. At ten millikelvin, a heat jump becomes about one in thirty one billion. And aluminium superconducts only below one point two kelvin.",
"That cold comes from a dilution refrigerator, with stages from three hundred kelvin down to ten millikelvin. The chip sits at the bottom. Cryogenic wires carry microwave pulses down, and weak readout signals back up. Amaravati is now exporting this kind of wiring.",
"The graph. On the left, heat error against temperature. Even outer space, at two point seven kelvin, gives almost fifty percent. Only near ten millikelvin is it tiny. On the right, the memory to copy n qubits on a normal computer. Fifty qubits need eighteen petabytes.",
"How does it compute? A microwave pulse at the qubit's frequency rotates its state. A short pulse makes a fifty fifty mix. A pulse twice as long flips zero to one. To read the answer, a small resonator next to the qubit shifts its frequency, depending on zero or one.",
"The hard part is errors. A typical qubit keeps its state for about one hundred microseconds, and one operation takes about fifty nanoseconds. So only about two thousand operations. Error correction uses many physical qubits for one reliable qubit. India's mission targets fifty to one thousand physical qubits in eight years.",
"Myth one. A quantum computer tries every answer and picks the best. Fact. Measurement gives one answer. Interference makes the right answer more likely. Myth two. This ten qubit chip can break bank passwords. Fact. Ten qubits is tiny. A laptop simulates it with sixteen kilobytes.",
"What does this mean for you? A quantum computer is mostly electronics. Microwave and RF design, cryogenic wiring, low noise amplifiers, FPGA control boards and power supplies. A homegrown control system and power systems were shown too. ECE students, these are your skills.",
"Quick quiz. How many numbers do you need to describe twenty qubits on a normal computer? Pause now. The answer is two to the power twenty, which is one million, forty eight thousand, five hundred seventy six.",
"The free PDF, with diagrams, calculations and sources, is in the description. If you like tech news explained down to the physics, subscribe, a new video comes every day. Next up: a fire alarm with a thermistor. The link is on screen.",
]
SHORT = [
"This chip must be colder than outer space. Why?",
"Each qubit is a tiny superconducting circuit that rings at about five gigahertz.",
"At room temperature, heat is twelve hundred times bigger than one qubit step. Even space is too warm.",
"At ten millikelvin, a heat error drops to about one in thirty one billion.",
"India just unveiled its first ten qubit chip like this. Full video and free PDF on the channel, subscribe! So, why must it be colder than space?",
]

# Same English, written in Devanagari for the Kokoro fallback (hm_omega, lang="hi"), CLAUDE.md step 3.
LONG_DV = [
"दिस चिप हैज़ टू बी कोल्डर दैन आउटर स्पेस टू वर्क। ऑन ट्वेंटी वन डिसेंबर, इंडिया अनवेल्ड इट्स फ़र्स्ट होमग्रोन टेन क्यूबिट क्वांटम चिप। बाय द एंड, यू विल नो व्हाट अ क्यूबिट रियली इज़, व्हाई इट नीड्स मिलीकेल्विन कोल्ड, एंड व्हाई टेन क्यूबिट्स इज़ ओनली द स्टार्ट।",
"द न्यूज़। ऑन ट्वेंटी वन डिसेंबर, इन विजयवाड़ा, अ टेन क्यूबिट सुपरकंडक्टिंग प्रोसेसर वॉज़ अनवेल्ड। इट वॉज़ डिज़ाइन्ड एंड पैकेज्ड इन इंडिया, बाय सृष्टि क्वांटम एंड एस आर एम इंस्टिट्यूट। क्रायोजेनिक वायरिंग मेड इन अमरावती वॉज़ ऑल्सो फ़्लैग्ड ऑफ़ फ़ॉर एक्सपोर्ट।",
"फ़र्स्ट, अ नॉर्मल बिट। इट इज़ ईदर ज़ीरो ऑर वन। अ क्यूबिट कैन बी इन अ मिक्स ऑफ़ बोथ, रिटन अल्फ़ा ज़ीरो प्लस बीटा वन। व्हेन यू मेज़र इट, यू गेट ओनली ज़ीरो ऑर वन। अल्फ़ा स्क्वेयर्ड एंड बीटा स्क्वेयर्ड आर द चांसेज़ ऑफ़ ईच आन्सर।",
"एग्ज़ाम्पल। अ क्यूबिट विद अ सेवन्टी परसेंट चांस ऑफ़ ज़ीरो, मेज़र्ड वन थाउज़ेंड टाइम्स। आवर सिमुलेशन गेव सिक्स हंड्रेड नाइन्टी सिक्स ज़ीरोज़। नाउ द बिग आइडिया। टेन क्यूबिट्स नीड वन थाउज़ेंड एंड ट्वेंटी फ़ोर नंबर्स टू डिस्क्राइब। ईच एक्स्ट्रा क्यूबिट डबल्स दैट।",
"सो हाउ डू यू बिल्ड अ क्यूबिट? स्टार्ट विद अ टाइनी एल सी सर्किट ऑन अ चिप, अ कैपेसिटर एंड एन इंडक्टर। विद टेन नैनो हेनरी एंड वन हंड्रेड फ़ेम्टो फ़ैरड, इट रिंग्स एट अबाउट फ़ाइव गीगाहर्ट्ज़। बट अ प्लेन एल सी सर्किट हैज़ ईक्वल एनर्जी स्टेप्स।",
"ईक्वल स्टेप्स आर अ प्रॉब्लम। अ पल्स फ़ॉर ज़ीरो टू वन ऑल्सो ड्राइव्स वन टू टू। सो द इंडक्टर इज़ रिप्लेस्ड बाय अ जोसेफ़सन जंक्शन: टू एल्युमिनियम लेयर्स विद अ वेरी थिन ऑक्साइड बिटवीन देम। नाउ द स्टेप्स आर अनईक्वल, सो वी यूज़ ओनली द बॉटम टू।",
"व्हाई सो कोल्ड? वन क्यूबिट स्टेप एट फ़ाइव गीगाहर्ट्ज़ इज़ अ टाइनी एनर्जी। एट रूम टेम्परेचर, हीट इज़ अबाउट ट्वेल्व हंड्रेड टाइम्स बिगर, सो द क्यूबिट गेट्स स्क्रैम्बल्ड। एट टेन मिलीकेल्विन, अ हीट जम्प बिकम्स अबाउट वन इन थर्टी वन बिलियन। एंड एल्युमिनियम सुपरकंडक्ट्स ओनली बिलो वन पॉइंट टू केल्विन।",
"दैट कोल्ड कम्स फ़्रॉम अ डाइल्यूशन रेफ़्रिजरेटर, विद स्टेजेज़ फ़्रॉम थ्री हंड्रेड केल्विन डाउन टू टेन मिलीकेल्विन। द चिप सिट्स एट द बॉटम। क्रायोजेनिक वायर्स कैरी माइक्रोवेव पल्सेज़ डाउन, एंड वीक रीडआउट सिग्नल्स बैक अप। अमरावती इज़ नाउ एक्सपोर्टिंग दिस काइंड ऑफ़ वायरिंग।",
"द ग्राफ़। ऑन द लेफ़्ट, हीट एरर अगेंस्ट टेम्परेचर। ईवन आउटर स्पेस, एट टू पॉइंट सेवन केल्विन, गिव्स ऑलमोस्ट फ़िफ़्टी परसेंट। ओनली नियर टेन मिलीकेल्विन इज़ इट टाइनी। ऑन द राइट, द मेमोरी टू कॉपी एन क्यूबिट्स ऑन अ नॉर्मल कंप्यूटर। फ़िफ़्टी क्यूबिट्स नीड एटीन पेटाबाइट्स।",
"हाउ डज़ इट कम्प्यूट? अ माइक्रोवेव पल्स एट द क्यूबिट्स फ़्रीक्वेंसी रोटेट्स इट्स स्टेट। अ शॉर्ट पल्स मेक्स अ फ़िफ़्टी फ़िफ़्टी मिक्स। अ पल्स ट्वाइस ऐज़ लॉन्ग फ़्लिप्स ज़ीरो टू वन। टू रीड द आन्सर, अ स्मॉल रेज़ोनेटर नेक्स्ट टू द क्यूबिट शिफ़्ट्स इट्स फ़्रीक्वेंसी, डिपेंडिंग ऑन ज़ीरो ऑर वन।",
"द हार्ड पार्ट इज़ एरर्स। अ टिपिकल क्यूबिट कीप्स इट्स स्टेट फ़ॉर अबाउट वन हंड्रेड माइक्रोसेकंड्स, एंड वन ऑपरेशन टेक्स अबाउट फ़िफ़्टी नैनोसेकंड्स। सो ओनली अबाउट टू थाउज़ेंड ऑपरेशन्स। एरर करेक्शन यूज़ेज़ मेनी फ़िज़िकल क्यूबिट्स फ़ॉर वन रिलायबल क्यूबिट। इंडियाज़ मिशन टार्गेट्स फ़िफ़्टी टू वन थाउज़ेंड फ़िज़िकल क्यूबिट्स इन एट इयर्स।",
"मिथ वन। अ क्वांटम कंप्यूटर ट्राइज़ एवरी आन्सर एंड पिक्स द बेस्ट। फ़ैक्ट। मेज़रमेंट गिव्स वन आन्सर। इंटरफ़ियरेंस मेक्स द राइट आन्सर मोर लाइकली। मिथ टू। दिस टेन क्यूबिट चिप कैन ब्रेक बैंक पासवर्ड्स। फ़ैक्ट। टेन क्यूबिट्स इज़ टाइनी। अ लैपटॉप सिमुलेट्स इट विद सिक्सटीन किलोबाइट्स।",
"व्हाट डज़ दिस मीन फ़ॉर यू? अ क्वांटम कंप्यूटर इज़ मोस्टली इलेक्ट्रॉनिक्स। माइक्रोवेव एंड आर एफ़ डिज़ाइन, क्रायोजेनिक वायरिंग, लो नॉइज़ एम्प्लिफ़ायर्स, एफ़ पी जी ए कंट्रोल बोर्ड्स एंड पावर सप्लाइज़। अ होमग्रोन कंट्रोल सिस्टम एंड पावर सिस्टम्स वर शोन टू। ई सी ई स्टूडेंट्स, दीज़ आर योर स्किल्स।",
"क्विक क्विज़। हाउ मेनी नंबर्स डू यू नीड टू डिस्क्राइब ट्वेंटी क्यूबिट्स ऑन अ नॉर्मल कंप्यूटर? पॉज़ नाउ। द आन्सर इज़ टू टू द पावर ट्वेंटी, विच इज़ वन मिलियन, फ़ोर्टी एट थाउज़ेंड, फ़ाइव हंड्रेड सेवन्टी सिक्स।",
"द फ़्री पी डी एफ़, विद डायग्राम्स, कैलकुलेशन्स एंड सोर्सेज़, इज़ इन द डिस्क्रिप्शन। इफ़ यू लाइक टेक न्यूज़ एक्सप्लेन्ड डाउन टू द फ़िज़िक्स, सब्सक्राइब, अ न्यू वीडियो कम्स एवरी डे। नेक्स्ट अप: अ फ़ायर अलार्म विद अ थर्मिस्टर। द लिंक इज़ ऑन स्क्रीन।",
]
SHORT_DV = [
"दिस चिप मस्ट बी कोल्डर दैन आउटर स्पेस। व्हाई?",
"ईच क्यूबिट इज़ अ टाइनी सुपरकंडक्टिंग सर्किट दैट रिंग्स एट अबाउट फ़ाइव गीगाहर्ट्ज़।",
"एट रूम टेम्परेचर, हीट इज़ ट्वेल्व हंड्रेड टाइम्स बिगर दैन वन क्यूबिट स्टेप। ईवन स्पेस इज़ टू वॉर्म।",
"एट टेन मिलीकेल्विन, अ हीट एरर ड्रॉप्स टू अबाउट वन इन थर्टी वन बिलियन।",
"इंडिया जस्ट अनवेल्ड इट्स फ़र्स्ट टेन क्यूबिट चिप लाइक दिस। फ़ुल वीडियो एंड फ़्री पी डी एफ़ ऑन द चैनल, सब्सक्राइब! सो, व्हाई मस्ट इट बी कोल्डर दैन स्पेस?",
]
