# Minor Project 03 — Ultrasonic Smart Dustbin (HC-SR04 + Arduino + SG90 Servo)

Files: Minor03_Ultrasonic_Smart_Dustbin_long.mp4, Minor03_Ultrasonic_Smart_Dustbin_short.mp4, Thumb_Minor03_Ultrasonic_Smart_Dustbin.jpg
Playlist: Minor Projects (ESP32 / Arduino / IoT) — https://www.youtube.com/playlist?list=PLUpC1EKNpjfs

---

## LONG VIDEO

### Title
Ultrasonic Smart Dustbin Project (HC-SR04 + Servo) | Minor Project

### Description
Ultrasonic smart dustbin project: bring your hand within 25 cm and the lid lifts by itself, take it away and it closes 3 seconds later. We see how the HC-SR04 measures distance (10 µs trigger, 8 pulses at 40 kHz, echo pulse width), use d = v × t / 2 with 343 m/s at 20 °C (58.2 µs per cm), wire it to an Arduino Uno and an SG90 servo with a 470 µF capacitor, and write the code with a two-reading check so the lid never flaps. Includes a sample observation table, the echo-time graph, the servo pulse maths, common mistakes and viva answers. 🗑️🖐️

📄 Free Theory PDF (circuit, HC-SR04 timing, working, code, observation table, graph, calculations, precautions, viva):
https://github.com/rohitkukreja705/EasyRGPV/blob/main/05-Minor-Projects/Minor03-Ultrasonic-Smart-Dustbin.pdf

⏱️ Chapters
0:00 Lid opens by itself
0:15 How the HC-SR04 Measures
0:36 Circuit
0:57 Components
1:10 Theory: d = v × t / 2
1:32 The Code (Arduino IDE)
1:51 Observation Table
2:14 Echo Time vs Distance
2:32 Calculation
2:51 Common Mistakes
3:13 Viva Questions
3:38 Next Video

✅ What you'll learn:
• How an ultrasonic sensor turns an echo into distance (and why you divide by 2)
• Why 40 kHz: inaudible, 8.6 mm wavelength, narrow beam
• Converting echo time to cm: 58.2 µs per cm, 25 cm ↔ 1,456 µs
• Servo control: 544–2400 µs pulses every 20 ms (100° → 1,575 µs)
• Why the servo needs its own supply + 470 µF, and how temperature shifts readings (~2.6 % at 35 °C)

⚠️ Note: The echo times in the table are sample readings at 20 °C. Real readings vary a little with hand angle, surface and temperature — test with your own bin and adjust the 25 cm threshold.

▶️ Next: Trending Tech 24 – One login, Gemini 4 code copied: how passwords, 2FA and passkeys really work
📚 Full playlist (Minor Projects (ESP32 / Arduino / IoT)): https://www.youtube.com/playlist?list=PLUpC1EKNpjfs

🔔 Want projects that impress at the viva? Subscribe — a new build every day!

#Arduino #SmartDustbin #MinorProject
#Ultrasonic #HCSR04 #Servo #ECE #EngineeringProjects

### Tags (Show more → Tags)
ultrasonic smart dustbin, smart dustbin project, automatic dustbin using arduino, hc-sr04 arduino project, touchless dustbin, sg90 servo arduino, arduino minor project, minor project for engineering students, rgpv minor project, ultrasonic sensor distance formula, arduino project for beginners, smart dustbin using ultrasonic sensor, ece minor project

### Settings
• Audience: No, it's not made for kids
• Category: Education
• Language: English
• Altered or synthetic content: Yes — AI voice clone of the creator's own voice
• Thumbnail: upload Thumb_Minor03_Ultrasonic_Smart_Dustbin.jpg
• End screen: Subscribe + "Best for viewer" video (use "Import from video")
• Playlist: Minor Projects (ESP32 / Arduino / IoT) (https://www.youtube.com/playlist?list=PLUpC1EKNpjfs)

---

## SHORT

### Title
58 µs Per Centimetre: Touch-Free Smart Dustbin 🗑️ #shorts #arduino

### Description
The HC-SR04 shouts 8 pulses at 40 kHz and times the echo — 58 µs for every centimetre, there and back. Under 25 cm the Arduino moves the SG90 servo and the lid opens. Distance = speed × time ÷ 2.
Full video + free PDF on the channel 👆
📄 PDF: https://github.com/rohitkukreja705/EasyRGPV/blob/main/05-Minor-Projects/Minor03-Ultrasonic-Smart-Dustbin.pdf

#shorts #Arduino #SmartDustbin #Ultrasonic #MinorProject

### Settings
• Related video (in Short's upload screen): link the long "Ultrasonic Smart Dustbin Project (HC-SR04 + Servo) | Minor Project" video
• Altered or synthetic content: Yes
• Playlist: Minor Projects (ESP32 / Arduino / IoT) (https://www.youtube.com/playlist?list=PLUpC1EKNpjfs)
