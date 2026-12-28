# Mini Project 10 — Door-Open Burglar Alarm (Reed Switch + 555 Astable)

Files: Mini10_Door_Alarm_long.mp4, Mini10_Door_Alarm_short.mp4, Thumb_Mini10_Door_Alarm.jpg
Playlist: Mini Projects for Engineering Students — https://www.youtube.com/playlist?list=PLdvY641kfM4c

---

## LONG VIDEO

### Title
Door Open Alarm Project | Reed Switch + 555 Burglar Alarm Circuit

### Description
Door open alarm project with a reed switch and a 555 timer: a magnet on the door keeps a reed switch closed, which holds the 555's RESET pin at 0 V, so it stays silent. Open the door and a 10 kΩ pull-up lifts pin 4, the 555 astable starts, and the buzzer beeps about 1.9 times a second. Cut the wire and it still rings (fail-safe). Full circuit, beep-rate calculation (0.693 R C), sample readings, battery-life maths and viva answers. 🚪🔔

📄 Free Theory PDF (circuit, working, observation table, beep-rate table, waveform, calculations, precautions, viva):
https://github.com/rohitkukreja705/EasyRGPV/blob/main/04-Mini-Projects/Mini10-Door-Alarm.pdf

⏱️ Chapters
0:00 Door opens → it beeps
0:17 Magnet + Reed Switch
0:35 Door Opens: Pin 4 Goes HIGH
0:51 555 Astable → Beeps
1:11 Components
1:31 Observation Table
1:50 Output Waveform
2:10 Calculation (1.9 Hz)
2:30 Common Mistakes
2:53 Viva Questions
3:18 Next Project

✅ What you'll learn:
• How a reed switch and magnet sense an open door
• Why the reed goes on pin 4 (RESET is active-LOW) and why a pull-up is a must
• 555 astable timing: t_HIGH = 0.693 (R1+R2) C, t_LOW = 0.693 R2 C, f ≈ 1.9 Hz
• Why the very first beep is longer (the capacitor starts at 0 V)
• Fail-safe design, and why a CMOS 555 lasts weeks on a battery instead of days

⚠️ Note: Readings are sample values. NE555 idle current (≈ 6 mA at 9 V) and buzzer current (≈ 25 mA) are typical figures; check your parts' datasheets. Use a normally open (NO) reed switch and keep the magnet within its rated gap.

▶️ Next: Mini Projects 11 – Automatic Plant Watering without a Microcontroller (soil probe + 2 transistors + pump)
📚 Full playlist (Mini Projects for Engineering Students): https://www.youtube.com/playlist?list=PLdvY641kfM4c

🔔 Mini project file due soon? Subscribe — a new build every day!

#MiniProject #555Timer #BurglarAlarm
#ReedSwitch #DoorAlarm #Electronics #ECE #NoCode

### Tags (Show more → Tags)
door open alarm project, reed switch alarm circuit, 555 burglar alarm, door alarm using 555 timer, reed switch 555 circuit, 555 astable buzzer, security alarm mini project, electronics mini project, rgpv mini project, mini project for engineering students, ece mini project, 555 reset pin, magnetic door sensor circuit, burglar alarm without arduino

### Settings
• Audience: No, it's not made for kids
• Category: Education
• Language: English
• Altered or synthetic content: Yes — AI voice clone of the creator's own voice
• Thumbnail: upload Thumb_Mini10_Door_Alarm.jpg
• End screen: Subscribe + "Best for viewer" video (use "Import from video")
• Playlist: Mini Projects for Engineering Students (https://www.youtube.com/playlist?list=PLdvY641kfM4c)

---

## SHORT

### Title
Door Opens, Alarm Beeps: The Magnet Trick 🚪 #shorts #electronics

### Description
A magnet keeps a reed switch closed while the door is shut, and that holds the 555's RESET pin at 0 V. Open the door, pin 4 goes HIGH, and the 555 beeps about twice a second. Cut the wire? It still beeps.
Full circuit + free theory PDF on the channel 👆
📄 PDF: https://github.com/rohitkukreja705/EasyRGPV/blob/main/04-Mini-Projects/Mini10-Door-Alarm.pdf

#shorts #Electronics #555Timer #MiniProject #ReedSwitch

### Settings
• Related video (in Short's upload screen): link the long "Door Open Alarm Project | Reed Switch + 555 Burglar Alarm Circuit" video
• Altered or synthetic content: Yes
• Playlist: Mini Projects for Engineering Students (https://www.youtube.com/playlist?list=PLdvY641kfM4c)
