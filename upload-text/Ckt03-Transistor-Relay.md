# Basic Circuits 03 — Transistor Switch Driving a Relay: 3.3 V ESP32 GPIO se 12 V Relay (RB design, flyback diode)

Files: Ckt03_Transistor_Relay_long.mp4, Ckt03_Transistor_Relay_short.mp4
Playlist: Basic Electronic Circuits (Hinglish) — https://www.youtube.com/playlist?list=PLYOzxCC8eyPc

---

## LONG VIDEO

### Title
Transistor Relay Driver: ESP32 3.3V to 12V | RGPV BT104 Hinglish

### Description
Transistor switch se relay driver — ESP32 ka GPIO sirf 3.3 V deta hai, relay ki coil ko 12 V aur ~30 mA chahiye, to beech me ek BC547 low-side switch. Is video me pura design step by step: IC = (12 − 0.2)/400 = 29.5 mA, hFE(min) 110 se IB(min), 4× overdrive, aur RB = 2.38 kΩ → standard 2.2 kΩ. Worst case bhi check kiya (GPIO 2.64 V, coil −10 %): transistor 94.5 mA tak de sakta hai, coil ko sirf 32.8 mA chahiye. Sample readings me ON state pe VCE sirf 0.08 V (saturation), transistor me heat 2.4 mW, aur input sweep se relay ~0.82 V pe click, ~0.67 V pe release. Saath me 1N4007 flyback diode kyun aur kis direction me, common ground ka raaz, aur 4 common mistakes jo relay ko kabhi click nahi hone deti. ⚡

📄 Free Theory PDF (RB design, 2 observation tables, graph, worst-case check, 8 viva Q&A):
https://github.com/rohitkukreja705/EasyRGPV/blob/main/03-Basic-Circuits/Ckt03-Transistor-Relay.pdf

⏱️ Chapters
0:00 Intro – 3.3 V pin, 12 V relay?
0:19 Aim & Apparatus
0:43 Theory – low-side switch, saturation, flyback
1:26 Circuit – diode direction, common ground
1:50 Procedure
2:14 Observation Table + Vin sweep
2:46 Graph – coil voltage & worst-case margin
3:08 Calculation – IC, IB, RB = 2.2 kΩ
3:46 Common Mistakes
4:10 Viva Questions
4:31 Next Topic

✅ Is video me aap seekhoge:
• GPIO pin relay ko seedha kyun nahi chala sakta (voltage + current dono)
• hFE(min) aur overdrive se RB ki value nikalna
• Saturation me VCE ≈ 0.1 V kyun chahiye aur transistor ki heat kaise nikalein
• Flyback diode ki sahi direction aur common ground ki zaroorat
• Worst case (low GPIO voltage, kam hFE) me design check karna

⚠️ Note: Video aur PDF ki readings sample hain — practical file me apni lab ki readings likho. 230 V load sirf proper wiring aur supervision ke saath.

▶️ Next: Basic Circuits 04 – 555 Astable LED Blinker
📚 Full playlist (Basic Electronic Circuits): https://www.youtube.com/playlist?list=PLYOzxCC8eyPc

🔔 IoT project me relay chal gaya? Subscribe kar lo — har roz ek naya circuit, poori calculation ke saath!

#RGPV #RelayDriver #TransistorSwitch
#ESP32 #BC547 #ElectronicsInHindi #IoTProjects

### Tags (Show more → Tags)
transistor as a switch relay, relay driver circuit hindi, esp32 relay 12v, bc547 relay circuit, base resistor calculation, flyback diode relay, 1n4007 across relay coil, transistor saturation vce sat, 3.3v to 12v relay, relay module kaise kaam karta hai, rgpv basic circuits, iot relay project, engineering electronics hinglish

### Settings
• Audience: No, it's not made for kids
• Category: Education
• Language: Hindi
• Altered or synthetic content: read YouTube's help text on this toggle. The narrator is an AI voice that doesn't imitate any real person, and nothing realistic is faked
• Thumbnail: upload Thumb_Ckt03_Transistor_Relay.jpg (sent with the videos)
• End screen: Subscribe + "Best for viewer" video (outro is ~18 s, Subscribe box lower-right)
• Playlist: Basic Electronic Circuits (Hinglish) (https://www.youtube.com/playlist?list=PLYOzxCC8eyPc)

---

## SHORT

### Title
3.3V Pin se 12V Relay? Sirf 1 BC547! #shorts #esp32

### Description
IC = 11.8/400 = 29.5 mA → IB = 4 × 29.5/110 = 1.07 mA → RB = 2.55 V / 1.07 mA ≈ 2.38k → 2.2 kΩ. Diode ka band +12 V ki taraf, aur ESP32 GND = 12 V ka minus. ON me VCE sirf 0.08 V. Viva: relay ke across diode kyun? ⚡
Poora video + free theory PDF channel pe 👆
📄 PDF: https://github.com/rohitkukreja705/EasyRGPV/blob/main/03-Basic-Circuits/Ckt03-Transistor-Relay.pdf

#shorts #RGPV #RelayDriver #ESP32 #BC547 #Electronics

### Settings
• Related video (in Short's upload screen): link the long Transistor Switch se 12V Relay video
• Playlist: Basic Electronic Circuits (Hinglish) (https://www.youtube.com/playlist?list=PLYOzxCC8eyPc)

---

## Weekly scheduling tip
2 topics per day: long videos at 6:00 PM and 8:00 PM, Shorts at 1:00 PM and 4:00 PM. Upload with Visibility → Schedule, and add both the long video and the Short to the playlist.
