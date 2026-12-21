# Basic Circuits 08 — 5 V Regulated Power Supply (transformer, bridge, filter, 7805)

Files: Ckt08_5V_Power_Supply_long.mp4, Ckt08_5V_Power_Supply_short.mp4
Playlist: Basic Electronic Circuits (Hinglish) — https://www.youtube.com/playlist?list=PLYOzxCC8eyPc

---

## LONG VIDEO

### Title
5V Regulated Power Supply with 7805: 230 V AC to 5 V DC | RGPV

### Description
5 V regulated power supply, built stage by stage: 230 V AC mains in, a steady 5 V DC out. A 230 V / 9 V transformer steps the voltage down (peak 12.73 V), a 1N4007 bridge rectifies it (peak DC about 10.93 V), a 2200 µF capacitor smooths it, and a 7805 regulator holds the output at 5 V. With sample readings from no load to 510 mA, the ripple across the capacitor grows from 0.04 V to 2.32 V, yet the output only moves from 5.03 V to 5.01 V (0.4 % load regulation). You will also see why 1000 µF is too small for a 500 mA load (the input falls to 5.8 V, below the 7805's 7 V minimum), how to calculate the capacitor you need (about 1300 µF), and why the 7805 needs a heat sink (2.4 W of heat, about 51 % efficiency). 🔌

📄 Free Theory PDF (circuit, observation table, waveforms, calculation, 9 viva Q&A):
https://github.com/rohitkukreja705/EasyRGPV/blob/main/03-Basic-Circuits/Ckt08-5V-Power-Supply.pdf

⏱️ Chapters
0:00 Intro – 230 V AC to 5 V DC
0:16 Aim & Apparatus
0:41 Theory – 4 stages, ripple Vr = I / 2fC
1:14 Circuit – bridge, C1 polarity, 7805 pins
1:40 Procedure
2:03 Observation Table – no load to 510 mA
2:26 Graph – waveforms + 2200 µF vs 1000 µF
2:48 Calculation – ripple, C needed, heat, regulation
3:26 Common Mistakes
3:49 Viva Questions
4:13 Next Topic

✅ What you'll learn:
• The four stages of a linear power supply and what each one fixes
• How to calculate full-wave ripple and pick the filter capacitor
• Why the 7805 needs at least 7 V at its input (dropout)
• How to measure load regulation and regulator heat
• The wiring and safety mistakes that make a 5 V supply fail

⚠️ Note: The readings in the video and PDF are sample values. Write your own lab readings in your practical file. Mains 230 V is dangerous: use a fuse and insulate every joint.

▶️ Next: Mini Projects 01 – Automatic Street Light (LDR)
📚 Full playlist (Basic Electronic Circuits): https://www.youtube.com/playlist?list=PLYOzxCC8eyPc

🔔 Need clean 5 V for your Arduino or lab project? Subscribe — a new circuit with real values every day!

#RGPV #PowerSupply #7805
#VoltageRegulator #BridgeRectifier #Electronics #BasicCircuits

### Tags (Show more → Tags)
5v regulated power supply, 7805 power supply circuit, 230v ac to 5v dc, bridge rectifier with capacitor filter, ripple voltage calculation, filter capacitor selection, 7805 dropout voltage, load regulation practical, linear power supply, 7805 pin diagram, rgpv basic circuits, electronics practical english, power supply viva questions, 1n4007 bridge rectifier

### Settings
• Audience: No, it's not made for kids
• Category: Education
• Language: English
• Altered or synthetic content: Yes — AI voice clone of the creator's own voice (this render used the Kokoro AI voice fallback; still set this to Yes)
• Thumbnail: upload Thumb_Ckt08_5V_Power_Supply.jpg (sent with the videos)
• End screen: Subscribe + "Best for viewer" video (outro is ~20 s, Subscribe box lower-right)
• Playlist: Basic Electronic Circuits (Hinglish) (https://www.youtube.com/playlist?list=PLYOzxCC8eyPc)

---

## SHORT

### Title
230 V to 5 V: Why 2200 µF, Not 1000? #shorts #electronics

### Description
Four stages: transformer, bridge, a big capacitor, then the 7805. At 500 mA the ripple is 2.3 V, but the output stays at 5 V. With 1000 µF the input dips to 5.8 V, below the 7805's 7 V minimum (sample readings). 🔌
Full video + free theory PDF on the channel 👆
📄 PDF: https://github.com/rohitkukreja705/EasyRGPV/blob/main/03-Basic-Circuits/Ckt08-5V-Power-Supply.pdf

#shorts #RGPV #PowerSupply #7805 #Electronics #EngineeringStudents

### Settings
• Related video (in Short's upload screen): link the long 5V Regulated Power Supply video
• Playlist: Basic Electronic Circuits (Hinglish) (https://www.youtube.com/playlist?list=PLYOzxCC8eyPc)

---

## Weekly scheduling tip
2 topics per day: long videos at 6:00 PM and 8:00 PM, Shorts at 1:00 PM and 4:00 PM. Upload with Visibility → Schedule, and add both the long video and the Short to the playlist.
