# EasyRGPV — how to make the daily videos

Channel: RGPV lab practical explainers in **English** (switched from Hinglish on 2026-12-21; all new videos, PDFs and upload text are English), then components → circuits → projects, plus Trending Tech (latest in Electronics, IT & CSE).
Owner reviews, uploads to YouTube, and handles comments. Claude makes everything else.

## Each daily run
Make **two topics per run** (2 per day), picked by the **Schedule rule** at the top of `plan/content-plan.md`: 2 Electronic Components topics until that section is done, then 1 regular topic (sections 3→6) + 1 Trending Tech topic (section 7: latest trends in Electronics, IT & CSE, rotating). Do steps 1–10 fully for each topic. Each topic gets its own pipeline folder, PDF, README row, upload-text file and commits.

1. Open `plan/content-plan.md` and pick the topic per the Schedule rule. For section 7, follow its "How to pick the trending topic" steps: research what is trending in the last 14 days, verify facts in 2+ sources, explain the technology underneath, and list sources in the description.
2. Copy `pipeline/exp01_ohms_law/` to `pipeline/<slug>/` and rewrite it for the new topic:
   - `common.py`: the topic's circuit drawing (PIL), graph (matplotlib) and sample data. Sample readings must be physically correct; compute derived values in code, never by hand.
   - `build.py`: scenes (title, aim & apparatus, theory, circuit, procedure, observation table, graph, calculation & result, precautions & common mistakes, viva, outro) and the Short (hook, formula, circuit, readings, graph, result, viva Q, CTA). Update `TAG` and the "Next:" line.
   - `narration.py`: one narration per scene, same count as scenes. **Simple, clear English** for Indian engineering students (short sentences, no slang), in normal Latin spelling. Write numbers and units in words ("fifty nine point seven milliamperes", "one hundred ohms"). On-screen captions are English too.
   - `pdf.py`: theory notes in English: aim, apparatus, theory, circuit, procedure, observation table (marked as sample readings), graph, calculation, result, precautions, viva Q&A.
3. Voice: the **owner's own cloned voice** (owner approved 2026-12-21), English. Since 2026-12-25 (viewer complaints about irritating audio): no time-stretching; slower, calmer pacing comes from the model settings and pauses in `voice_clone.py`, plus a voice cleanup chain. Don't change those settings without the owner.
   - Model: Chatterbox (`pip install --break-system-packages chatterbox-tts`; downloads from huggingface.co on first use, CPU is fine, ~9 s of compute per 1 s of audio).
   - Reference clip: `ref15_clean.wav` from the **private** repo `rohitkukreja705/EasyRGPV-voice` (attach it with add_repo, read access). Set `VOICE_REF=<path to ref15_clean.wav>`. Never copy the clip into this public repo, a commit, a PDF or any file sent anywhere except the private repo.
   - Use `pipeline/voice_clone.py`: `from voice_clone import synth_scenes`, `durs = synth_scenes(texts, out_prefix=f"{OUT}/{name}_v")`. It splits sentences, adds pauses, cleans up the voice and pads each scene. Scene lengths come from these durations.
   - Fallback only if the private repo or the model can't be reached: Kokoro `hm_omega`, `lang="hi"`, with the English narration written in Devanagari (e.g. "Connect the ammeter in series" → "कनेक्ट द एमीटर इन सीरीज़"), setup: `pip install --break-system-packages kokoro-onnx soundfile` and the two model files from `https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/`. Tell the owner the fallback was used.
4. Before the full render, draw preview frames of the busiest scenes and look at them.
5. Render: `OUT=<dir> TTS=<dir> python3 build.py` and `python3 pdf.py`. Check both videos have audio (volumedetect) and that audio and video lengths match.
6. Push the PDF to the right playlist folder (e.g. `01-Lab-Practicals/BT-104/Exp02-KVL-KCL.pdf`), add a row to README, tick the plan, commit the pipeline folder. Do **not** commit videos or model files.
7. Write `upload-text/<ExpNN-Topic>.md` following `upload-text/Exp01-Ohms-Law.md` exactly (same sections, emoji style, length). Required: keyword-first English title (<70 chars, topic + RGPV + subject code where relevant), description opening with the main keyword in the first line, PDF link, **chapters computed from the narration wav durations** (first chapter 0:00), "What you'll learn" bullets, sample-readings note, Next topic, 3 hashtags on one line (they show above the title) + up to 7 more (max 10 total), 12-16 tags, settings block (include "Altered or synthetic content: Yes — AI voice clone of the creator's own voice"); Short block with title containing #shorts, description, related-video note. Vary wording from previous files; no copy-paste.
8. Commit the upload-text file, then send the owner both MP4s and the PDF, and in the message paste the upload text (or point to the file in the repo). The owner uploads weekly in batches and schedules: long videos 6:00 PM and 8:00 PM, Shorts 1:00 PM and 4:00 PM.
9. Playlists: every section has its own playlist. Exact titles and links are in `upload-text/00-Channel-Setup.md`; put the topic's playlist title and link in the "Full playlist" line and Settings → Playlist of both the long video and the Short.
   1 Labs → RGPV Labs Explanation https://www.youtube.com/playlist?list=PLBS53UKzgkro
   2 Components → https://www.youtube.com/playlist?list=PLDy8zszPBgGk
   3 Basic Circuits → https://www.youtube.com/playlist?list=PLYOzxCC8eyPc
   4 Mini Projects → https://www.youtube.com/playlist?list=PLdvY641kfM4c
   5 Minor Projects → https://www.youtube.com/playlist?list=PLUpC1EKNpjfs
   6 Major Projects → https://www.youtube.com/playlist?list=PLaPZQ8qGm54E
   7 Interesting Tech → https://www.youtube.com/playlist?list=PLEtuzjdbBOVM
10. Thumbnail: add a `make(...)` call for the topic in `pipeline/thumbnail.py` (yellow topic name, white second line, red hook box, red ring + arrow on the key part of the circuit with a short callout like "SERIES ME LAGAO!"; only call something a "galti" if the ring is on a wrong connection), render 1280x720 JPG, look at it, and send it with the videos. Hooks must be true to the video: no fake claims.
11. Ending CTA (owner approved 2026-12-11): the outro narration of every long video must (a) ask viewers to subscribe with a reason tied to the topic (e.g. "If this helped with your practical file, subscribe, there's a new video every day"), and (b) name the next video's topic and say its link is on screen ("Next up: …, the link is on screen"). The outro slide shows the next topic and a "Subscribe" box in its lower-right area, kept clear for YouTube's end screen (outro scene ≥ 8 s, which suits the 5–20 s end-screen window). Shorts end with one line, e.g. "Full video and free PDF on the channel, subscribe!". Vary the wording every video; don't reuse the same sentence.

12. Retention rules (from analytics 2026-12-22: Shorts = 86% of views but viewers stay only ~7 s of ~55 s; long videos lose most viewers in the first ~50 s):
   - **Short (25–40 s, not 55+)**: no title card. Second 0–2 = the payoff on screen + spoken: the surprising number/result or the question ("Twelve volts in, three point eight four out, with just two resistors"). Then the shortest path to the answer, one idea only, big on-screen text, a visual change every 2–3 s. Last line flows back into the first so it loops. CTA is one short spoken line at the very end.
   - **Long video, first 20 s**: open with the result and why it matters ("By the end you'll have the full observation table and the five viva questions examiners ask"), then the circuit. Move "Aim & Apparatus" after the circuit, as one quick slide. Keep scenes ≤ 20 s and change something on screen every ~5 s (bullet reveal, highlight, zoom on the circuit part being discussed).
   - Long-video titles: the exact phrase students type in search first ("Ohm's Law Practical", "Zener Diode Voltage Regulator Experiment"), then RGPV + code. No Hinglish words.
## Quality rules (YouTube "inauthentic content" policy)
- Each video must fully solve one specific topic: real circuit, correct values, calculation, common mistakes, viva. No filler, no copy-paste narration between topics.
- Vary the hook and examples between videos.
- If a topic can't be done well, skip it and say why rather than posting a weak video.
