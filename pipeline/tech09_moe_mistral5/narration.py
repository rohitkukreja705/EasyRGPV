# English narration (owner's cloned voice via voice_clone.py when VOICE_REF is set).
LONG = [
"Four hundred and twenty two billion parameters. But for each word, only about twenty four billion do any work. That is under six percent. By the end, you will know how a router picks experts, why the model still needs eight GPUs, and three myths.",
"The news. On seventeen December, Mistral AI released previews of Mistral five Flash and Mistral five Nano. Both are open weight, mixture of experts models, built together with NVIDIA. Both can read up to one million tokens.",
"Flash has four hundred and twenty two billion parameters in total, and twenty four point one billion active per token. Nano has ninety five billion in total, and six point seven billion active. So how can most of a model sit idle?",
"First, a normal dense transformer. Each layer has attention, then a feed forward network, the F F N. In a dense model, every weight in the F F N works on every token. The cost is about two operations per weight, per token.",
"A mixture of experts replaces that one big F F N with many smaller ones, called experts. A small router network looks at each token, and gives every expert a score.",
"Here is one token. The router's softmax gives expert three zero point four six, and expert six zero point two three. We keep only the top two, and rescale them to zero point six seven and zero point three three. The output is the weighted sum. The other six experts do nothing.",
"On the left, total versus active parameters. Flash uses five point seven percent of its weights per token, and Nano about seven percent. On the right are the router scores for our token, with the top two in green.",
"Compute follows the active parameters. A dense model with four hundred and twenty two billion weights needs about eight hundred and forty four billion operations per token. Flash needs about forty eight billion. That is about seventeen times less work.",
"But memory follows the total. All the experts must sit in GPU memory, because the next token may need any of them. At sixteen bits, the weights alone are eight hundred and forty four gigabytes. At eight bits, four hundred and twenty two. So Flash needs eight H one hundred GPUs, or four H two hundreds.",
"Two more details. Routing happens for every token, in every layer, so neighbouring words can use different experts. And during training, an extra balancing loss stops the router from sending every token to the same few experts.",
"Myths versus facts. Myth: a four hundred and twenty two billion model does that much work for every word. Fact: only twenty four point one billion are active. Myth: each expert is a subject expert, like maths or Hindi. Fact: research on the Mixtral model found no clear topic experts.",
"One more myth: open weights means no rules. Fact: the licence is a modified M I T licence, and companies with more than one billion dollars of revenue need a separate agreement. You can download the weights, but read the licence.",
"What it means for you. Prices are per token. Flash costs twenty one cents per million input tokens, and cached input is about eight times cheaper. Nano costs exactly half, and runs on a single data centre GPU, so teams can host it themselves.",
"Quick quiz. A model has sixty four experts per layer, and uses the top two. What fraction of the expert weights runs for each token? Pause now. The answer is two out of sixty four, about three percent.",
"The free PDF has the diagrams, the numbers and all the sources. If this made AI models less of a black box, subscribe. There is a new tech explainer every day. Next up: a water level indicator for your mini project. The link is on screen.",
]
SHORT = [
"Four hundred and twenty two billion parameters, but only twenty four billion work on each word.",
"It is a mixture of experts. A router scores every expert, for every token.",
"In this example, only the top two run, mixed zero point six seven and zero point three three.",
"It computes like a small model, but stores all four hundred and twenty two billion.",
"Full video and free PDF on the channel, subscribe! So, how does a giant model use under six percent?",
]

# Same English, written in Devanagari for the Kokoro fallback (hm_omega, lang="hi"), CLAUDE.md step 3.
LONG_DV = [
"फ़ोर हंड्रेड एंड ट्वेंटी टू बिलियन पैरामीटर्स। बट फ़ॉर ईच वर्ड, ओनली अबाउट ट्वेंटी फ़ोर बिलियन डू एनी वर्क। दैट इज़ अंडर सिक्स परसेंट। बाय द एंड, यू विल नो हाउ अ राउटर पिक्स एक्सपर्ट्स, व्हाई द मॉडल स्टिल नीड्स एट जी पी यूज़, एंड थ्री मिथ्स।",
"द न्यूज़। ऑन सेवेंटीन डिसेंबर, मिस्ट्रल ए आई रिलीज़्ड प्रीव्यूज़ ऑफ़ मिस्ट्रल फ़ाइव फ़्लैश एंड मिस्ट्रल फ़ाइव नैनो। बोथ आर ओपन वेट, मिक्सचर ऑफ़ एक्सपर्ट्स मॉडल्स, बिल्ट टुगेदर विद एनविडिया। बोथ कैन रीड अप टू वन मिलियन टोकन्स।",
"फ़्लैश हैज़ फ़ोर हंड्रेड एंड ट्वेंटी टू बिलियन पैरामीटर्स इन टोटल, एंड ट्वेंटी फ़ोर पॉइंट वन बिलियन एक्टिव पर टोकन। नैनो हैज़ नाइंटी फ़ाइव बिलियन इन टोटल, एंड सिक्स पॉइंट सेवन बिलियन एक्टिव। सो हाउ कैन मोस्ट ऑफ़ अ मॉडल सिट आइडल?",
"फ़र्स्ट, अ नॉर्मल डेंस ट्रांसफ़ॉर्मर। ईच लेयर हैज़ अटेंशन, देन अ फ़ीड फ़ॉरवर्ड नेटवर्क, द एफ़ एफ़ एन। इन अ डेंस मॉडल, एवरी वेट इन द एफ़ एफ़ एन वर्क्स ऑन एवरी टोकन। द कॉस्ट इज़ अबाउट टू ऑपरेशन्स पर वेट, पर टोकन।",
"अ मिक्सचर ऑफ़ एक्सपर्ट्स रिप्लेसेज़ दैट वन बिग एफ़ एफ़ एन विद मेनी स्मॉलर वन्स, कॉल्ड एक्सपर्ट्स। अ स्मॉल राउटर नेटवर्क लुक्स एट ईच टोकन, एंड गिव्स एवरी एक्सपर्ट अ स्कोर।",
"हियर इज़ वन टोकन। द राउटर्स सॉफ़्टमैक्स गिव्स एक्सपर्ट थ्री ज़ीरो पॉइंट फ़ोर सिक्स, एंड एक्सपर्ट सिक्स ज़ीरो पॉइंट टू थ्री। वी कीप ओनली द टॉप टू, एंड रीस्केल देम टू ज़ीरो पॉइंट सिक्स सेवन एंड ज़ीरो पॉइंट थ्री थ्री। द आउटपुट इज़ द वेटेड सम। द अदर सिक्स एक्सपर्ट्स डू नथिंग।",
"ऑन द लेफ़्ट, टोटल वर्सेज़ एक्टिव पैरामीटर्स। फ़्लैश यूज़ेज़ फ़ाइव पॉइंट सेवन परसेंट ऑफ़ इट्स वेट्स पर टोकन, एंड नैनो अबाउट सेवन परसेंट। ऑन द राइट आर द राउटर स्कोर्स फ़ॉर अवर टोकन, विद द टॉप टू इन ग्रीन।",
"कम्प्यूट फ़ॉलोज़ द एक्टिव पैरामीटर्स। अ डेंस मॉडल विद फ़ोर हंड्रेड एंड ट्वेंटी टू बिलियन वेट्स नीड्स अबाउट एट हंड्रेड एंड फ़ोर्टी फ़ोर बिलियन ऑपरेशन्स पर टोकन। फ़्लैश नीड्स अबाउट फ़ोर्टी एट बिलियन। दैट इज़ अबाउट सेवेंटीन टाइम्स लेस वर्क।",
"बट मेमोरी फ़ॉलोज़ द टोटल। ऑल द एक्सपर्ट्स मस्ट सिट इन जी पी यू मेमोरी, बिकॉज़ द नेक्स्ट टोकन मे नीड एनी ऑफ़ देम। एट सिक्सटीन बिट्स, द वेट्स अलोन आर एट हंड्रेड एंड फ़ोर्टी फ़ोर गीगाबाइट्स। एट एट बिट्स, फ़ोर हंड्रेड एंड ट्वेंटी टू। सो फ़्लैश नीड्स एट एच वन हंड्रेड जी पी यूज़, ऑर फ़ोर एच टू हंड्रेड्स।",
"टू मोर डिटेल्स। राउटिंग हैपन्स फ़ॉर एवरी टोकन, इन एवरी लेयर, सो नेबरिंग वर्ड्स कैन यूज़ डिफ़रेंट एक्सपर्ट्स। एंड ड्यूरिंग ट्रेनिंग, एन एक्स्ट्रा बैलेंसिंग लॉस स्टॉप्स द राउटर फ़्रॉम सेंडिंग एवरी टोकन टू द सेम फ़्यू एक्सपर्ट्स।",
"मिथ्स वर्सेज़ फ़ैक्ट्स। मिथ: अ फ़ोर हंड्रेड एंड ट्वेंटी टू बिलियन मॉडल डज़ दैट मच वर्क फ़ॉर एवरी वर्ड। फ़ैक्ट: ओनली ट्वेंटी फ़ोर पॉइंट वन बिलियन आर एक्टिव। मिथ: ईच एक्सपर्ट इज़ अ सब्जेक्ट एक्सपर्ट, लाइक मैथ्स ऑर हिंदी। फ़ैक्ट: रिसर्च ऑन द मिक्सट्रल मॉडल फ़ाउंड नो क्लियर टॉपिक एक्सपर्ट्स।",
"वन मोर मिथ: ओपन वेट्स मीन्स नो रूल्स। फ़ैक्ट: द लाइसेंस इज़ अ मॉडिफ़ाइड एम आई टी लाइसेंस, एंड कंपनीज़ विद मोर दैन वन बिलियन डॉलर्स ऑफ़ रेवेन्यू नीड अ सेपरेट एग्रीमेंट। यू कैन डाउनलोड द वेट्स, बट रीड द लाइसेंस।",
"व्हाट इट मीन्स फ़ॉर यू। प्राइसेज़ आर पर टोकन। फ़्लैश कॉस्ट्स ट्वेंटी वन सेंट्स पर मिलियन इनपुट टोकन्स, एंड कैश्ड इनपुट इज़ अबाउट एट टाइम्स चीपर। नैनो कॉस्ट्स एग्ज़ैक्टली हाफ़, एंड रन्स ऑन अ सिंगल डेटा सेंटर जी पी यू, सो टीम्स कैन होस्ट इट देमसेल्व्ज़।",
"क्विक क्विज़। अ मॉडल हैज़ सिक्सटी फ़ोर एक्सपर्ट्स पर लेयर, एंड यूज़ेज़ द टॉप टू। व्हाट फ़्रैक्शन ऑफ़ द एक्सपर्ट वेट्स रन्स फ़ॉर ईच टोकन? पॉज़ नाउ। द आन्सर इज़ टू आउट ऑफ़ सिक्सटी फ़ोर, अबाउट थ्री परसेंट।",
"द फ़्री पी डी एफ़ हैज़ द डायग्राम्स, द नंबर्स एंड ऑल द सोर्सेज़। इफ़ दिस मेड ए आई मॉडल्स लेस ऑफ़ अ ब्लैक बॉक्स, सब्सक्राइब। देयर इज़ अ न्यू टेक एक्सप्लेनर एवरी डे। नेक्स्ट अप: अ वॉटर लेवल इंडिकेटर फ़ॉर योर मिनी प्रोजेक्ट। द लिंक इज़ ऑन स्क्रीन।",
]
SHORT_DV = [
"फ़ोर हंड्रेड एंड ट्वेंटी टू बिलियन पैरामीटर्स, बट ओनली ट्वेंटी फ़ोर बिलियन वर्क ऑन ईच वर्ड।",
"इट इज़ अ मिक्सचर ऑफ़ एक्सपर्ट्स। अ राउटर स्कोर्स एवरी एक्सपर्ट, फ़ॉर एवरी टोकन।",
"इन दिस एग्ज़ाम्पल, ओनली द टॉप टू रन, मिक्स्ड ज़ीरो पॉइंट सिक्स सेवन एंड ज़ीरो पॉइंट थ्री थ्री।",
"इट कम्प्यूट्स लाइक अ स्मॉल मॉडल, बट स्टोर्स ऑल फ़ोर हंड्रेड एंड ट्वेंटी टू बिलियन।",
"फ़ुल वीडियो एंड फ़्री पी डी एफ़ ऑन द चैनल, सब्सक्राइब! सो, हाउ डज़ अ जायंट मॉडल यूज़ अंडर सिक्स परसेंट?",
]
