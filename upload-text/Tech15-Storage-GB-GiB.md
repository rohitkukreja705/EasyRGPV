# Interesting Tech 15 (CSE) — Why Does a 64 GB Phone Show Only ~52 GB? (GB vs GiB, system space, blocks)

Files: Tech15_Storage_GB_GiB_long.mp4, Tech15_Storage_GB_GiB_short.mp4, Thumb_Tech15_Storage_GB_GiB.jpg
Playlist: Interesting Tech — https://www.youtube.com/playlist?list=PLEtuzjdbBOVM

---

## LONG VIDEO

### Title
Why 64 GB Phone Shows Only 52 GB? GB vs GiB Explained

### Description
Why does a 64 GB phone show only about 52 GB, and a 64 GB pen drive only 59.6 GB on Windows? Nobody stole your storage. Three reasons, with exact maths: the box counts 1 GB as 1000³ bytes while Windows divides by 1024³ (64,000,000,000 ÷ 1,073,741,824 = 59.6), the operating system and built-in apps take space on phones, and files are stored in 4 KB blocks, so 1,000 tiny files can take 4.1 MB on disk. Plus why computers love 1024 (address lines and 2^n) and why RAM is sold in binary units. 💾

📄 Free Theory PDF (unit maths, box vs Windows table, system space, block allocation, myths, viva):
https://github.com/rohitkukreja705/EasyRGPV/blob/main/07-Interesting-Tech/Tech15-Storage-GB-GiB.pdf

⏱️ Chapters
0:00 64 GB → 52 GB?
0:18 Reason 1: 1000 vs 1024
0:39 Why Computers Like 1024
1:03 Box vs Windows Table
1:19 The Gap Grows
1:32 Reason 2: The System
1:55 Reason 3: 4 KB Blocks
2:14 Calculation
2:34 Myths vs Facts
2:54 Quick Quiz
3:12 Next Video

✅ What you'll learn:
• Decimal GB (10^9) vs binary GiB (2^30), and why Windows shows 59.6 for 64
• Why the gap grows: 2.3% at kilo, 6.9% at giga, 9.1% at tera
• How n address lines select 2^n locations, and the old 4 GiB 32-bit limit
• Where the system partition goes and how to check it in Settings → Storage
• 'Size' vs 'Size on disk': why 4 KB blocks waste space on tiny files

⚠️ Note: The 12 GB system size is an example: it differs by phone and OS version. Most new phones (iPhone, many Android phones) count storage in 1000s, so on them the gap is mainly the system space.

📰 Sources
• Evergreen explainer (no trending CSE story in the last 14 days had enough verified detail). Unit maths is exact arithmetic; binary prefixes KiB/MiB/GiB were standardised by the IEC in 1998.

▶️ Next: Mini Projects 07 – Touch-Free Hand Sanitizer (IR + 555 + relay pump)
📚 Full playlist (Interesting Tech): https://www.youtube.com/playlist?list=PLEtuzjdbBOVM

🔔 Curious what really happens inside your phone? Subscribe — a new explainer every day!

#Storage #ComputerScience #TechExplained
#GBvsGiB #Smartphone #Windows #Binary #CSE

### Tags (Show more → Tags)
why 64gb phone shows less storage, gb vs gib, 64 gb pen drive shows 59.6, 1 tb shows 931 gb, binary vs decimal units, kibibyte gibibyte, phone system storage, size on disk, 4kb block size, cse concepts explained, computer science basics, storage explained, engineering students, tech explained

### Settings
• Audience: No, it's not made for kids
• Category: Education
• Language: English
• Altered or synthetic content: Yes — AI voice clone of the creator's own voice
• Thumbnail: upload Thumb_Tech15_Storage_GB_GiB.jpg
• End screen: Subscribe + "Best for viewer" video (use "Import from video")
• Playlist: Interesting Tech (https://www.youtube.com/playlist?list=PLEtuzjdbBOVM)

---

## SHORT

### Title
64 GB Pen Drive Shows 59.6 GB? Nobody Stole It 💾 #shorts #tech

### Description
The box counts 1 GB as 1000³ bytes, Windows divides by 1024³: 64,000,000,000 ÷ 1,073,741,824 = 59.6. Same bytes, different unit. On phones, the system takes the rest.
Full explainer + free PDF on the channel 👆
📄 PDF: https://github.com/rohitkukreja705/EasyRGPV/blob/main/07-Interesting-Tech/Tech15-Storage-GB-GiB.pdf

#shorts #Storage #ComputerScience #TechExplained #Binary

### Settings
• Related video (in Short's upload screen): link the long "Why 64 GB Phone Shows Only 52 GB? GB vs GiB Explained" video
• Altered or synthetic content: Yes
• Playlist: Interesting Tech (https://www.youtube.com/playlist?list=PLEtuzjdbBOVM)
