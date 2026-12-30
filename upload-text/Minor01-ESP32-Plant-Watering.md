# Minor Project 01 — ESP32 Automatic Plant Watering System (Capacitive Sensor + Relay Pump + Wi-Fi)

Files: Minor01_ESP32_Plant_Watering_long.mp4, Minor01_ESP32_Plant_Watering_short.mp4, Thumb_Minor01_ESP32_Plant_Watering.jpg
Playlist: Minor Projects (ESP32 / Arduino / IoT) — https://www.youtube.com/playlist?list=PLUpC1EKNpjfs

---

## LONG VIDEO

### Title
ESP32 Automatic Plant Watering System | Minor Project

### Description
ESP32 automatic plant watering system that reads a capacitive soil moisture sensor, waters in short 8-second bursts with a 60-second soak, and shows the moisture on your phone over Wi-Fi. We wire the sensor to GPIO34 (ADC1 — the pins that still work with Wi-Fi on), drive a 5 V relay with a BC547 and a 1N4007, calibrate the sensor in air and water, and use two thresholds (35 % ON, 60 % OFF) so the pump never chatters. Includes the 8 lines of logic, a sample observation table, the base-current and power-supply calculations and the viva answers. 🌱💧

📄 Free Theory PDF (circuit, working, program logic, observation table, graph, calculations, precautions, viva):
https://github.com/rohitkukreja705/EasyRGPV/blob/main/05-Minor-Projects/Minor01-ESP32-Plant-Watering.pdf

⏱️ Chapters
0:00 A pot that waters itself
0:16 Capacitive Soil Sensor
0:36 Relay Driver + Pump
0:54 Components
1:11 Calibration
1:32 The Logic (Hysteresis)
1:51 Burst + Soak
2:09 Observation Table
2:30 Moisture vs Time
2:43 Calculation
3:08 Common Mistakes
3:25 Viva Questions
3:53 Next Video

✅ What you'll learn:
• Why a capacitive soil sensor outlasts a two-prong resistive probe
• How to calibrate the ESP32's 12-bit ADC reading into a moisture percentage
• Hysteresis: why separate ON and OFF thresholds stop relay chatter
• Why burst + soak watering prevents an overflowing pot
• Relay driver maths: 2.6 mA base current vs a 71 mA coil, and why you need a 1 A adaptor

⚠️ Note: ADC readings (2950 in air, 1250 in water), the pump flow and currents are sample values for one sensor and pump. Every sensor reads differently — calibrate yours before setting the thresholds.

▶️ Next: Trending Tech 22 – Starlink has a licence but no spectrum yet: how satellite internet really works
📚 Full playlist (Minor Projects (ESP32 / Arduino / IoT)): https://www.youtube.com/playlist?list=PLUpC1EKNpjfs

🔔 Minor project due soon? Subscribe — a new working build, with code and viva, every day!

#ESP32 #MinorProject #IoT
#PlantWatering #SoilMoisture #ArduinoIDE #ECE #EngineeringProjects

### Tags (Show more → Tags)
esp32 automatic plant watering system, esp32 plant watering project, automatic irrigation system using esp32, capacitive soil moisture sensor esp32, esp32 relay pump, iot minor project, minor project for engineering students, rgpv minor project, esp32 project for beginners, smart irrigation project, soil moisture sensor calibration, esp32 adc pins wifi, ece minor project, iot plant monitoring

### Settings
• Audience: No, it's not made for kids
• Category: Education
• Language: English
• Altered or synthetic content: Yes — AI voice clone of the creator's own voice
• Thumbnail: upload Thumb_Minor01_ESP32_Plant_Watering.jpg
• End screen: Subscribe + "Best for viewer" video (use "Import from video")
• Playlist: Minor Projects (ESP32 / Arduino / IoT) (https://www.youtube.com/playlist?list=PLUpC1EKNpjfs)

---

## SHORT

### Title
This Pot Waters Itself 🌱 ESP32 Project #shorts #esp32

### Description
A capacitive sensor tells the ESP32 how wet the soil is. Below 35 % a transistor clicks the relay and the pump runs for 8 seconds, then waits for the water to soak in. It stops at 60 %, not 35 % — that gap (hysteresis) keeps the pump from chattering.
Full build + free theory PDF on the channel 👆
📄 PDF: https://github.com/rohitkukreja705/EasyRGPV/blob/main/05-Minor-Projects/Minor01-ESP32-Plant-Watering.pdf

#shorts #ESP32 #IoT #MinorProject #Electronics

### Settings
• Related video (in Short's upload screen): link the long "ESP32 Automatic Plant Watering System | Minor Project" video
• Altered or synthetic content: Yes
• Playlist: Minor Projects (ESP32 / Arduino / IoT) (https://www.youtube.com/playlist?list=PLUpC1EKNpjfs)
