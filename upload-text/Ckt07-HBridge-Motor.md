# Basic Circuits 07 — H-Bridge Motor Driver (L293D): forward, reverse, brake, coast

Files: Ckt07_HBridge_Motor_long.mp4, Ckt07_HBridge_Motor_short.mp4
Playlist: Basic Electronic Circuits (Hinglish) — https://www.youtube.com/playlist?list=PLYOzxCC8eyPc

---

## LONG VIDEO

### Title
H-Bridge Motor Driver L293D: Motor Ulta Kaise? | RGPV BT104 Hinglish

### Description
H-bridge motor driver ka poora practical, L293D IC ke saath, aur ek sawaal se shuru: battery ulti kiye bina DC motor ulta kaise ghoome? Pehle 4-switch concept: S1 + S4 ON = forward, S3 + S2 ON = reverse, aur S1 + S2 saath ON = shoot-through short. Phir asli circuit: IN1 (pin 2), IN2 (pin 7), EN1 (pin 1, PWM), motor pin 3 aur 6 ke beech, pin 8 pe 9 V motor supply, pin 16 pe 5 V logic. 9 V supply pe motor ko +6.6 V / −6.6 V mila, current 120 mA (sample readings) — yaani 2.4 V L293D ke andar hi chala gaya. Brake vs coast ka farak, back EMF se speed (~3525 rpm), stall current 0.83 A kyun 600 mA rating se zyada hai, aur woh galtiyan jo motor ko random chalaati hain (common GND, Arduino 5 V pin, 5 V supply pe sirf 2.6 V). ⚙️

📄 Free Theory PDF (circuit, truth table, observation table, graphs, calculation, 9 viva Q&A):
https://github.com/rohitkukreja705/EasyRGPV/blob/main/03-Basic-Circuits/Ckt07-HBridge-Motor.pdf

⏱️ Chapters
0:00 Intro – battery wahi, motor ulti
0:15 Aim & Apparatus
0:40 Theory – 4 switch, shoot-through, truth table
1:20 Circuit – L293D pin connections
1:46 Procedure
2:11 Observation Table – forward, reverse, brake, coast
2:37 Graph – direction sequence + supply vs motor V
3:00 Calculation – 6.6 V, 3525 rpm, stall 0.83 A
3:33 Common Mistakes
4:05 Viva Questions
4:35 Next Topic

✅ Is video me aap seekhoge:
• H-bridge ke 4 switch se motor ki direction kaise badalti hai
• L293D ke pins aur IN1/IN2/EN ka truth table
• Brake aur coast me asli farak
• L293D ka 2.4 V drop aur motor ko kitna voltage milta hai
• Stall current, shoot-through aur common GND wali galtiyan

⚠️ Note: Video aur PDF ki readings sample hain (small 9 V hobby motor) — practical file me apni lab ki readings likho.

▶️ Next: Basic Circuits 08 – 5 V Regulated Power Supply
📚 Full playlist (Basic Electronic Circuits): https://www.youtube.com/playlist?list=PLYOzxCC8eyPc

🔔 Robot car ya project me motor aage-peeche chal gayi? Subscribe kar lo — har circuit yahan asli values ke saath aata hai!

#RGPV #HBridge #L293D
#MotorDriver #Arduino #ElectronicsInHindi #BasicCircuits

### Tags (Show more → Tags)
h bridge motor driver, l293d motor driver, l293d pin diagram, dc motor direction control, h bridge circuit hindi, l293d arduino, motor driver ic practical, brake vs coast motor, shoot through h bridge, l293d truth table, rgpv basic circuits, robot car motor driver, electronics hinglish, engineering electronics practical

### Settings
• Audience: No, it's not made for kids
• Category: Education
• Language: Hindi
• Altered or synthetic content: read YouTube's help text on this toggle. The narrator is an AI voice that doesn't imitate any real person, and nothing realistic is faked
• Thumbnail: upload Thumb_Ckt07_HBridge_Motor.jpg (sent with the videos)
• End screen: Subscribe + "Best for viewer" video (outro is ~22 s, Subscribe box lower-right)
• Playlist: Basic Electronic Circuits (Hinglish) (https://www.youtube.com/playlist?list=PLYOzxCC8eyPc)

---

## SHORT

### Title
Battery Wahi, Motor Ulti! H-Bridge L293D #shorts #arduino

### Description
4 switch ka khel: S1 + S4 ON = forward, S3 + S2 ON = reverse, S1 + S2 = short! L293D me IN1 = 1, IN2 = 0 → +6.6 V, ulta karo → −6.6 V (9 V supply, sample). Brake me motor turant rukti, coast me dheere. ⚙️
Poora video + free theory PDF channel pe 👆
📄 PDF: https://github.com/rohitkukreja705/EasyRGPV/blob/main/03-Basic-Circuits/Ckt07-HBridge-Motor.pdf

#shorts #RGPV #HBridge #L293D #Arduino #Electronics

### Settings
• Related video (in Short's upload screen): link the long H-Bridge Motor Driver L293D video
• Playlist: Basic Electronic Circuits (Hinglish) (https://www.youtube.com/playlist?list=PLYOzxCC8eyPc)

---

## Weekly scheduling tip
2 topics per day: long videos at 6:00 PM and 8:00 PM, Shorts at 1:00 PM and 4:00 PM. Upload with Visibility → Schedule, and add both the long video and the Short to the playlist.
