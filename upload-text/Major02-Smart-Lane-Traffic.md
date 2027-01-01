# Major Project 02 — Smart Lane-Based Traffic Management (IR Sensors + Arduino Mega)

Files: Major02_Smart_Lane_Traffic_long.mp4, Major02_Smart_Lane_Traffic_short.mp4, Thumb_Major02_Smart_Lane_Traffic.jpg
Playlist: Major Projects for Final Year — https://www.youtube.com/playlist?list=PLaPZQ8qGm54E

---

## LONG VIDEO

### Title
Smart Traffic Signal Using Arduino & IR Sensors | Major Project

### Description
Smart traffic signal using Arduino and IR sensors: a density-based, lane-wise junction that gives more green to the road with the longer queue and skips empty ones. Three IR sensors per approach (12, 36 and 60 m, scaled on the model) measure the queue, the Arduino Mega turns it into cars (÷ 6 m) and green time (2 s + 2 s per car, 10–40 s), and an RF receiver on D2 gives an ambulance priority. At peak the cycle drops from 132 s to 55 s and the longest red wait from 102 s to 45 s. Wiring, code logic, sample test table, LED current maths, common mistakes and viva answers included. 🚦

📄 Free Theory PDF (problem statement, junction layout, circuit, working, code logic, test table, wait graph, calculations, presentation tips, viva):
https://github.com/rohitkukreja705/EasyRGPV/blob/main/06-Major-Projects/Major02-Smart-Lane-Traffic.pdf

⏱️ Chapters
0:00 102 s wait → 45 s
0:19 Junction & Sensors
0:37 Circuit
0:55 Problem & Components
1:14 Theory: Queue → Green Time
1:32 The Code (Arduino IDE)
1:48 Observation Table
2:09 Fixed vs Smart Wait
2:24 Calculation
2:46 Common Mistakes
3:06 Viva Questions
3:31 Next Video

✅ What you'll learn:
• How three IR sensors per lane measure queue length (and ignore moving cars)
• Queue → cars → green: 60 m ≈ 10 cars → 2 + 2 × 10 = 22 s
• Why minimum (10 s) and maximum (40 s) greens and 3 s amber matter
• Cycle maths: fixed 132 s vs smart 55 s; longest wait 102 s → 45 s
• Why an Arduino Mega (24 I/O pins), LED current 13.6 mA, and the emergency override on D2

⚠️ Note: The test cases are sample results on a tabletop model (1 cm = 1 m). Real junctions also need pedestrian phases and traffic-police approval.

▶️ Next: Trending Tech 26 – No SMS for payments up to ₹500: how bank alerts work and how to still catch fraud
📚 Full playlist (Major Projects for Final Year): https://www.youtube.com/playlist?list=PLaPZQ8qGm54E

🔔 Want major projects that score in the viva? Subscribe — something new every day!

#Arduino #SmartTraffic #MajorProject
#TrafficLight #IRSensor #FinalYearProject #ECE #EngineeringProjects

### Tags (Show more → Tags)
smart traffic signal using arduino, density based traffic light, lane based traffic management system, smart traffic light project, arduino traffic light ir sensor, major project for ece, final year project arduino, traffic density control using arduino, rgpv major project, arduino mega project, emergency vehicle traffic control, iot traffic management project, engineering projects for students

### Settings
• Audience: No, it's not made for kids
• Category: Education
• Language: English
• Altered or synthetic content: Yes — AI voice clone of the creator's own voice
• Thumbnail: upload Thumb_Major02_Smart_Lane_Traffic.jpg
• End screen: Subscribe + "Best for viewer" video (use "Import from video")
• Playlist: Major Projects for Final Year (https://www.youtube.com/playlist?list=PLaPZQ8qGm54E)

---

## SHORT

### Title
10 Cars vs 0 — Why Both Get 30 s Green? 🚦 #shorts #arduino

### Description
Fixed signals give every road the same green, even an empty one. Three IR sensors per lane measure the queue: 60 m ≈ 10 cars → 22 s green, empty road → skipped. Longest wait: 102 s → 45 s.
Full video + free PDF on the channel 👆
📄 PDF: https://github.com/rohitkukreja705/EasyRGPV/blob/main/06-Major-Projects/Major02-Smart-Lane-Traffic.pdf

#shorts #Arduino #SmartTraffic #MajorProject #Engineering

### Settings
• Related video (in Short's upload screen): link the long "Smart Traffic Signal Using Arduino & IR Sensors | Major Project" video
• Altered or synthetic content: Yes
• Playlist: Major Projects for Final Year (https://www.youtube.com/playlist?list=PLaPZQ8qGm54E)
