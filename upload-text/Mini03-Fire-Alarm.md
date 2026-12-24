# Mini Projects 03 — Fire (Heat) Alarm with NTC Thermistor + LM358 comparator + BC547 buzzer driver

Files: Mini03_Fire_Alarm_long.mp4, Mini03_Fire_Alarm_short.mp4
Playlist: Mini Projects for Engineering Students — https://www.youtube.com/playlist?list=PLdvY641kfM4c

---

## LONG VIDEO

### Title
Fire Alarm Project using Thermistor & LM358 | Mini Project RGPV

### Description
Fire alarm project using a thermistor: a 10 kΩ NTC, one LM358 used as a comparator and one BC547 make a heat alarm that stays quiet at 57 °C and beeps at 58 °C. No Arduino, no code. The NTC sits on top of a 2.7 kΩ resistor, so as it heats up its resistance falls and the voltage on pin 3 rises (2.26 V at 30 °C, 4.69 V at 60 °C). Two 10 kΩ resistors hold pin 2 at 4.5 V. The moment pin 3 crosses 4.5 V, the output jumps to about 7.5 V and the BC547 switches on a buzzer and a red LED (34.5 mA). You will see the one-line trick to set the trip temperature yourself (it trips when R_NTC = R1, here 57.7 °C from the B-equation), the forced-β check (24 vs 110), battery life (1.86 mA standby ≈ 11 days), a sample reading table, and why this is a heat detector, not a smoke detector. 🔥

📄 Free Theory PDF (circuit, B-equation, observation table, graphs, calculation, 9 viva Q&A):
https://github.com/rohitkukreja705/EasyRGPV/blob/main/04-Mini-Projects/Mini03-Fire-Alarm.pdf

⏱️ Chapters
0:00 Result first: quiet at 57 °C, beep at 58 °C
0:17 The Circuit – NTC divider, reference, LM358
0:35 Aim & Components
0:52 Theory 1 – How an NTC thermistor works
1:09 Theory 2 – Divider turns heat into voltage
1:27 Theory 3 – LM358 as a comparator
1:47 Theory 4 – BC547 drives the buzzer
2:06 Procedure – hot water + thermometer test
2:24 Observation Table – temperature vs pin 3
2:43 Graph – resistance curve + clean switching
3:01 Calculation – trip temperature 57.7 °C
3:21 Calculation – transistor current
3:41 Battery life & Result
4:01 Common Mistakes
4:19 Viva Questions
4:39 Next Topic

✅ What you'll learn:
• Why an NTC's resistance drops as it heats up, and how to use the B-equation
• How a voltage divider turns temperature into a voltage you can measure
• How an LM358 with no feedback works as a sharp ON/OFF comparator
• How to pick R1 so the alarm trips exactly where you want
• How to check that the BC547 is saturated, and how long a 9 V battery lasts

⚠️ Note: The readings in the video and PDF are sample values calculated for a 10 kΩ, B = 3950 NTC with R1 = 2.7 kΩ on 9 V. Thermistor tolerance can shift your trip point by a degree or two; write your own lab readings in your practical file. This circuit senses heat only; it does not replace a real smoke detector.

▶️ Next: Mini Projects 04 – IR Obstacle Detector
📚 Full playlist (Mini Projects for Engineering Students): https://www.youtube.com/playlist?list=PLdvY641kfM4c

🔔 Building a mini project for submission? Subscribe — a new working circuit with real values every day!

#RGPV #MiniProject #FireAlarm
#Thermistor #LM358 #Electronics #EngineeringProjects

### Tags (Show more → Tags)
fire alarm project, fire alarm using thermistor, thermistor fire alarm circuit, heat alarm circuit, ntc thermistor circuit, lm358 comparator circuit, lm358 projects, fire alarm circuit without arduino, mini project for engineering students, electronics mini project, rgpv mini project, fire alarm viva questions, temperature sensor alarm, bc547 buzzer circuit

### Settings
• Audience: No, it's not made for kids
• Category: Education
• Language: English
• Altered or synthetic content: Yes — AI voice clone of the creator's own voice (this render used the Kokoro AI voice fallback, because the voice repo was not attached; still set this to Yes)
• Thumbnail: upload Thumb_Mini03_Fire_Alarm.jpg (sent with the videos)
• End screen: Subscribe + "Best for viewer" video (outro is ~18 s, Subscribe box lower-right)
• Playlist: Mini Projects for Engineering Students (https://www.youtube.com/playlist?list=PLdvY641kfM4c)

---

## SHORT

### Title
57 °C Quiet, 58 °C BEEP! Thermistor Fire Alarm 🔥 #shorts #electronics

### Description
A 10 kΩ NTC thermistor drops to 2.7 kΩ near 58 °C. With a 2.7 kΩ resistor under it, the middle point hits exactly 4.5 V, an LM358 flips and a BC547 turns on the buzzer (sample values). No code needed. 🔥
Full video + free theory PDF on the channel 👆
📄 PDF: https://github.com/rohitkukreja705/EasyRGPV/blob/main/04-Mini-Projects/Mini03-Fire-Alarm.pdf

#shorts #RGPV #MiniProject #FireAlarm #Thermistor #Electronics

### Settings
• Related video (in Short's upload screen): link the long Fire Alarm Project video
• Playlist: Mini Projects for Engineering Students (https://www.youtube.com/playlist?list=PLdvY641kfM4c)

---

## Weekly scheduling tip
2 topics per day: long videos at 6:00 PM and 8:00 PM, Shorts at 1:00 PM and 4:00 PM. Upload with Visibility → Schedule, and add both the long video and the Short to the playlist.
