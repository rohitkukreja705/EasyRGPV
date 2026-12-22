# Mini Projects 01 — Automatic Street Light (LDR + LM358 comparator with hysteresis)

Files: Mini01_Street_Light_long.mp4, Mini01_Street_Light_short.mp4
Playlist: Mini Projects for Engineering Students — https://www.youtube.com/playlist?list=PLdvY641kfM4c

---

## LONG VIDEO

### Title
Automatic Street Light using LDR: Mini Project with Circuit | RGPV

### Description
Automatic street light using an LDR: a mini project that switches a lamp ON at dusk and OFF at dawn, with no switch and no code. An LDR and a 10 kΩ resistor sense the light, an LM358 compares that voltage with a fixed reference, and a BC547 drives a 12 V relay that switches the lamp. A 47 kΩ feedback resistor adds hysteresis, so there are two switching levels: the lamp turns ON at about 8.3 lux (LDR ≈ 16.8 kΩ) and OFF only at about 13.3 lux (LDR ≈ 12.6 kΩ). That is why it never flickers at dusk. You will see the full threshold calculation (4.47 V and 5.30 V at the reference), the transistor drive (2.09 mA base current for a 29.5 mA relay coil), a sample evening-and-morning reading table, and the mistakes that make this project fail in the lab. 💡

📄 Free Theory PDF (circuit, observation table, graphs, calculation, 9 viva Q&A):
https://github.com/rohitkukreja705/EasyRGPV/blob/main/04-Mini-Projects/Mini01-Automatic-Street-Light.pdf

⏱️ Chapters
0:00 Result first: ON at 8.3 lux, OFF at 13.3 lux
0:17 The Circuit – LDR, LM358, BC547, relay
0:33 Aim & Components
0:53 Theory 1 – LDR + voltage divider
1:11 Theory 2 – LM358 as a comparator
1:27 Theory 3 – Hysteresis with RF
1:45 Driver – transistor, relay, flyback diode
2:04 Procedure – evening and morning test
2:22 Observation Table – same 10 lux, two states
2:40 Graph – LDR curve + hysteresis loop
2:57 Calculation – switching levels
3:16 Calculation – base current & result
3:36 Common Mistakes
3:55 Viva Questions
4:15 Next Topic

✅ What you'll learn:
• How an LDR and a resistor turn light level into a voltage
• How an LM358 works as a comparator (no negative feedback)
• How positive feedback creates two thresholds (Schmitt trigger) and stops flicker
• How to size the base resistor so the BC547 saturates and drives a relay
• Why the flyback diode and the LDR's position decide whether the project works

⚠️ Note: The readings in the video and PDF are sample values calculated from a typical GL5528 LDR. Your LDR may switch at a slightly different light level; write your own lab readings in your practical file. If you switch a 230 V lamp, use an insulated relay module and a fuse.

▶️ Next: Mini Projects 02 – Water Level Indicator
📚 Full playlist (Mini Projects for Engineering Students): https://www.youtube.com/playlist?list=PLdvY641kfM4c

🔔 Building a mini project for submission? Subscribe — a new project with real values and viva answers every day!

#RGPV #MiniProject #StreetLight
#LDR #LM358 #Electronics #EngineeringProjects

### Tags (Show more → Tags)
automatic street light using ldr, automatic street light project, ldr circuit, lm358 comparator circuit, dark sensor circuit, mini project for engineering students, ldr relay circuit, schmitt trigger hysteresis, bc547 relay driver, electronics mini project, rgpv mini project, street light circuit diagram, mini project viva questions, light sensor project

### Settings
• Audience: No, it's not made for kids
• Category: Education
• Language: English
• Altered or synthetic content: Yes — AI voice clone of the creator's own voice (this render used the Kokoro AI voice fallback, because the voice repo was not attached; still set this to Yes)
• Thumbnail: upload Thumb_Mini01_Street_Light.jpg (sent with the videos)
• End screen: Subscribe + "Best for viewer" video (outro is ~19 s, Subscribe box lower-right)
• Playlist: Mini Projects for Engineering Students (https://www.youtube.com/playlist?list=PLdvY641kfM4c)

---

## SHORT

### Title
This Lamp Turns ON by Itself at 8 Lux 💡 #shorts #electronics

### Description
No switch, no code: an LDR's resistance rises in the dark, an LM358 compares it with a fixed voltage and a relay switches the lamp. Feedback gives two thresholds, ON at about 8 lux and OFF at about 13 lux, so it never flickers (sample values). 💡
Full video + free theory PDF on the channel 👆
📄 PDF: https://github.com/rohitkukreja705/EasyRGPV/blob/main/04-Mini-Projects/Mini01-Automatic-Street-Light.pdf

#shorts #RGPV #MiniProject #LDR #Electronics #EngineeringStudents

### Settings
• Related video (in Short's upload screen): link the long Automatic Street Light using LDR video
• Playlist: Mini Projects for Engineering Students (https://www.youtube.com/playlist?list=PLdvY641kfM4c)

---

## Weekly scheduling tip
2 topics per day: long videos at 6:00 PM and 8:00 PM, Shorts at 1:00 PM and 4:00 PM. Upload with Visibility → Schedule, and add both the long video and the Short to the playlist.
