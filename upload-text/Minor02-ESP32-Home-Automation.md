# Minor Project 02 — ESP32 Home Automation (Phone Web App + 2 Relays for a Bulb and a Fan)

Files: Minor02_ESP32_Home_Automation_long.mp4, Minor02_ESP32_Home_Automation_short.mp4, Thumb_Minor02_ESP32_Home_Automation.jpg
Playlist: Minor Projects (ESP32 / Arduino / IoT) — https://www.youtube.com/playlist?list=PLUpC1EKNpjfs

---

## LONG VIDEO

### Title
ESP32 Home Automation Using Relay & Phone | Minor Project

### Description
ESP32 home automation project where a tap on your phone switches a real bulb and a fan — no app store, no paid cloud, just a web page served by the ESP32 itself. We follow the request from the phone browser over Wi-Fi to the ESP32 web server (/L1/on), wire two BC547 relay drivers with 1N4007 diodes on GPIO26 and GPIO27, keep the 5 V side isolated from 230 V, save the state in flash so the lights come back after a power cut, and check which loads the 10 A relay can really handle. Includes the code outline, a test table, the calculations and the viva answers. 💡📱

📄 Free Theory PDF (circuit, block diagram, working, code outline, test table, load-current chart, calculations, precautions, viva):
https://github.com/rohitkukreja705/EasyRGPV/blob/main/05-Minor-Projects/Minor02-ESP32-Home-Automation.pdf

⏱️ Chapters
0:00 Phone tap → bulb ON
0:18 Phone → Wi-Fi → ESP32 → Relay
0:38 Two Relay Channels
0:56 Components
1:13 The Code (Arduino IDE)
1:33 Observation Table
1:55 Can This Relay Switch It?
2:17 Calculation
2:40 Common Mistakes
3:02 Viva Questions
3:27 Next Video

✅ What you'll learn:
• How a phone browser talks to an ESP32 web server with simple HTTP paths
• Why a BC547 is needed: 2.6 mA base current vs a 71 mA relay coil (3.7× margin)
• What the flyback diode and 5 V / 230 V isolation protect
• Saving relay states in flash (Preferences) so they survive a power cut
• I = P / V: why a 2,000 W geyser (8.7 A) is too much for a 10 A relay kept under 8 A

⚠️ Note: The IP address, coil resistance and currents are sample values. 230 V mains can kill — test first with a 12 V LED strip, use an enclosure and a fuse, and work on mains only under supervision.

▶️ Next: Minor Projects 03 – Ultrasonic Smart Dustbin: the lid opens when your hand comes near
📚 Full playlist (Minor Projects (ESP32 / Arduino / IoT)): https://www.youtube.com/playlist?list=PLUpC1EKNpjfs

🔔 Minor project review coming up? Subscribe — a new working build with code, maths and viva every day!

#ESP32 #HomeAutomation #MinorProject
#IoT #Relay #ArduinoIDE #ECE #EngineeringProjects

### Tags (Show more → Tags)
esp32 home automation, home automation using esp32, esp32 relay control, esp32 web server relay, control light with phone esp32, iot home automation project, minor project for engineering students, rgpv minor project, esp32 project for beginners, 2 channel relay esp32, smart home project, esp32 wifi switch, ece minor project, iot minor project

### Settings
• Audience: No, it's not made for kids
• Category: Education
• Language: English
• Altered or synthetic content: Yes — AI voice clone of the creator's own voice
• Thumbnail: upload Thumb_Minor02_ESP32_Home_Automation.jpg
• End screen: Subscribe + "Best for viewer" video (use "Import from video")
• Playlist: Minor Projects (ESP32 / Arduino / IoT) (https://www.youtube.com/playlist?list=PLUpC1EKNpjfs)

---

## SHORT

### Title
Phone Tap = Bulb ON 💡 ESP32 Home Automation #shorts #esp32

### Description
The ESP32 runs a tiny web server. Tapping Light ON makes your phone ask for /L1/on, GPIO26 goes HIGH, a BC547 clicks the relay and the 230 V bulb lights. Keep the load under 8 A — a 2,000 W geyser (8.7 A) is too much for this 10 A relay.
Full video + free PDF on the channel 👆
📄 PDF: https://github.com/rohitkukreja705/EasyRGPV/blob/main/05-Minor-Projects/Minor02-ESP32-Home-Automation.pdf

#shorts #ESP32 #HomeAutomation #IoT #MinorProject

### Settings
• Related video (in Short's upload screen): link the long "ESP32 Home Automation Using Relay & Phone | Minor Project" video
• Altered or synthetic content: Yes
• Playlist: Minor Projects (ESP32 / Arduino / IoT) (https://www.youtube.com/playlist?list=PLUpC1EKNpjfs)
