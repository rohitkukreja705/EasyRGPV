# Mini Project 06 — Clap Switch (mic + BC547 + CD4027 flip-flop + relay, no code)

Files: Mini06_Clap_Switch_long.mp4, Mini06_Clap_Switch_short.mp4, Thumb_Mini06_Clap_Switch.jpg
Playlist: Mini Projects for Engineering Students — https://www.youtube.com/playlist?list=PLdvY641kfM4c

---

## LONG VIDEO

### Title
Clap Switch Circuit Without Arduino | CD4027 + BC547 + Relay

### Description
Clap switch circuit without Arduino or code: clap once and the lamp turns ON, clap again and it turns OFF. An electret mic picks up the clap, a BC547 turns it into a clean pulse, a CD4027 JK flip-flop in toggle mode remembers ON/OFF, and a second BC547 drives a 12 V relay. We work out every value: 11.3 µA bias, a 1.4 V idle collector, a gain of about 76, the ~92 mV trigger level, and the 1.13 mA base drive that saturates the relay transistor. 👏

📄 Free Theory PDF (circuit, working, sound vs trigger table, toggle sequence, waveforms, calculations, viva):
https://github.com/rohitkukreja705/EasyRGPV/blob/main/04-Mini-Projects/Mini06-Clap-Switch.pdf

⏱️ Chapters
0:00 Clap on, clap off
0:19 The Microphone
0:36 Q1: Clap → Pulse
0:59 Flip-Flop = Memory
1:21 Relay Driver
1:42 Components
2:00 Sound vs Trigger Table
2:22 Waveforms: Talk vs Clap
2:39 Calculation
3:05 Common Mistakes
3:26 Viva Questions
3:50 Next Project

✅ What you'll learn:
• How an electret mic and a 1 µF capacitor pass only the clap
• Why Q1 is biased ON (1 MΩ) so a clap gives a rising edge at the collector
• How a JK flip-flop with J = K = 1 toggles on every clock edge
• Why 10 kΩ gives Q2 about 3.8× the base current the relay needs
• Why the 1N4007 flyback diode and a 12 V test lamp keep you safe

⚠️ Note: Mic levels and the gain in the table are sample values from a simple transistor model. Real mic output depends on the mic, the distance and the room, so expect a different trigger distance on your board.

▶️ Next: Mini Projects 07 – Touch-Free Hand Sanitizer (IR + 555 + relay pump)
📚 Full playlist (Mini Projects for Engineering Students): https://www.youtube.com/playlist?list=PLdvY641kfM4c

🔔 Building a mini project for your practical file? Subscribe — a new working circuit every day!

#MiniProject #ClapSwitch #Electronics
#CD4027 #FlipFlop #BC547 #RelayCircuit #NoArduino

### Tags (Show more → Tags)
clap switch, clap switch circuit, clap switch without arduino, cd4027 flip flop, jk flip flop toggle, bc547 relay driver, electret mic circuit, mini project for engineering students, electronics mini project, rgpv mini project, relay flyback diode, sound activated switch, no code electronics project, ece mini project

### Settings
• Audience: No, it's not made for kids
• Category: Education
• Language: English
• Altered or synthetic content: Yes — AI voice clone of the creator's own voice
• Thumbnail: upload Thumb_Mini06_Clap_Switch.jpg
• End screen: Subscribe + "Best for viewer" video (use "Import from video")
• Playlist: Mini Projects for Engineering Students (https://www.youtube.com/playlist?list=PLdvY641kfM4c)

---

## SHORT

### Title
Clap Once ON, Clap Again OFF 👏 One Chip Remembers #shorts #electronics

### Description
The mic hears the clap, a BC547 makes a sharp pulse, and a CD4027 flip-flop flips: 0 → 1 → 0. Talking gives about 10 mV, a clap gives hundreds, and the trigger needs about 92 mV.
Full circuit + free theory PDF on the channel 👆
📄 PDF: https://github.com/rohitkukreja705/EasyRGPV/blob/main/04-Mini-Projects/Mini06-Clap-Switch.pdf

#shorts #Electronics #ClapSwitch #MiniProject #FlipFlop

### Settings
• Related video (in Short's upload screen): link the long "Clap Switch Circuit Without Arduino | CD4027 + BC547 + Relay" video
• Altered or synthetic content: Yes
• Playlist: Mini Projects for Engineering Students (https://www.youtube.com/playlist?list=PLdvY641kfM4c)
