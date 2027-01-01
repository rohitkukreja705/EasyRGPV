# Major Project 01 — IoT Health Monitoring Wearable (ESP32 + MAX30102 + MPU6050)

Files: Major01_IoT_Health_Wearable_long.mp4, Major01_IoT_Health_Wearable_short.mp4, Thumb_Major01_IoT_Health_Wearable.jpg
Playlist: Major Projects for Final Year — https://www.youtube.com/playlist?list=PLaPZQ8qGm54E

---

## LONG VIDEO

### Title
IoT Health Monitoring System Using ESP32 & MAX30102 | Major Project

### Description
IoT health monitoring system using ESP32 and MAX30102: a wrist wearable that reads heart rate and blood oxygen (SpO₂) with light, detects a fall with an MPU6050 and sends the readings and alerts to a phone over Wi-Fi (MQTT). We build the full block diagram with four modules sharing one I²C bus (SDA GPIO21, SCL GPIO22, 4.7 kΩ pull-ups), explain photoplethysmography (red 660 nm + IR 880 nm), turn an 810 ms beat gap into 74 bpm, get SpO₂ from the ratio R (110 − 25R), detect a fall (< 0.5 g, then > 2.5 g), and stretch a 500 mAh LiPo from about 4 hours to about 34 with deep sleep. Sample test table, common mistakes and viva answers included. ❤️📡

📄 Free Theory PDF (problem statement, circuit, PPG & SpO₂ working, fall detection, software flow, test table, calculations, presentation tips, viva):
https://github.com/rohitkukreja705/EasyRGPV/blob/main/06-Major-Projects/Major01-IoT-Health-Wearable.pdf

⏱️ Chapters
0:00 Heart rate, SpO₂ & fall alert
0:17 Circuit & Block Diagram
0:40 Problem & Components
0:54 Theory: PPG
1:14 PPG Signal → Heart Rate
1:32 Theory: SpO₂ from Ratio R
1:55 Fall Detection
2:13 Software Flow
2:31 Observation Table
2:52 Calculation: Battery Life
3:12 Common Mistakes
3:33 Viva Questions
3:59 Next Video

✅ What you'll learn:
• How light measures your pulse (photoplethysmography) and why one dip = one beat
• Heart rate from the beat gap: 60000 ÷ 810 ms = 74 bpm
• SpO₂ from the red/IR ratio R: R = 0.56 → 96 %, alert below 92 %
• Four sensors on two wires: I²C addresses 0x57, 0x68, 0x5A, 0x3C
• Battery maths: 11.8 mA average with deep sleep → ≈ 34 h on 500 mAh, and why an AMS1117 fails on a LiPo

⚠️ Note: The table shows sample readings; the low-SpO₂ row is an alert test with R injected in code. This is a student monitoring project, not a medical device — never use it for diagnosis.

▶️ Next: Major Project 02 – Smart lane-based traffic signal: more green time for the busier lane
📚 Full playlist (Major Projects for Final Year): https://www.youtube.com/playlist?list=PLaPZQ8qGm54E

🔔 Final year project still undecided? Subscribe — a full build with all the maths every day!

#IoT #MajorProject #ESP32
#MAX30102 #HealthMonitoring #FinalYearProject #Arduino #ECE #EngineeringProjects

### Tags (Show more → Tags)
iot health monitoring system, esp32 health monitoring, max30102 esp32, heart rate and spo2 sensor project, iot based health monitoring system project, major project for ece, final year project iot, fall detection mpu6050, wearable health monitor project, rgpv major project, pulse oximeter arduino project, esp32 mqtt project, iot projects for engineering students

### Settings
• Audience: No, it's not made for kids
• Category: Education
• Language: English
• Altered or synthetic content: Yes — AI voice clone of the creator's own voice
• Thumbnail: upload Thumb_Major01_IoT_Health_Wearable.jpg
• End screen: Subscribe + "Best for viewer" video (use "Import from video")
• Playlist: Major Projects for Final Year (https://www.youtube.com/playlist?list=PLaPZQ8qGm54E)

---

## SHORT

### Title
Heart Rate From a Tiny Red Light? 74 bpm ❤️ #shorts #iot

### Description
Each heartbeat pushes a little more blood under your skin, so a little more light is absorbed — the MAX30102 sees one dip per beat. 810 ms between dips → 60000 ÷ 810 = 74 bpm. Part of our ESP32 health wearable major project.
Full video + free PDF on the channel 👆
📄 PDF: https://github.com/rohitkukreja705/EasyRGPV/blob/main/06-Major-Projects/Major01-IoT-Health-Wearable.pdf

#shorts #IoT #ESP32 #MajorProject #HeartRate

### Settings
• Related video (in Short's upload screen): link the long "IoT Health Monitoring System Using ESP32 & MAX30102 | Major Project" video
• Altered or synthetic content: Yes
• Playlist: Major Projects for Final Year (https://www.youtube.com/playlist?list=PLaPZQ8qGm54E)
