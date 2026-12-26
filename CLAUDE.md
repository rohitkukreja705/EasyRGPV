# EasyRGPV — how to make the daily videos

Channel: RGPV lab practical explainers in **English** (switched from Hinglish on 2026-12-21; all new videos, PDFs and upload text are English), then components → circuits → projects, plus Trending Tech (latest in Electronics, IT & CSE).
Owner reviews, uploads to YouTube, and handles comments. Claude makes everything else.

## Each daily run
Make **ONE topic per run** (1 per day, owner decision 2026-12-26 to cut usage), picked by the **Schedule rule** at the top of `plan/content-plan.md` (alternate regular topic / Trending Tech). Do steps 1–13 fully. The topic gets its own topic file, PDF, README row, upload-text file and commits.

1. Open `plan/content-plan.md` and pick the topic per the Schedule rule. For section 7, follow its "How to pick the trending topic" steps: research what is trending in the last 14 days, verify facts in 2+ sources, explain the technology underneath, and list sources in the description.
2. **Write ONE topic file with the shared engine** (since 2026-12-25; ~5x fewer tokens than the old per-topic folders):
   - Copy `pipeline/topics/example_ohms_law.py` (or the most recent file in `pipeline/topics/`) to `pipeline/topics/<slug>.py` and rewrite it. It holds: `META`, the data (compute every derived number in code), `selfcheck()` (asserts on the physics), `draw(sc, **state)` + `SPOTS` (circuit on the 1100×560 grid with `engine/schem.py` parts, or `sc.box`/`sc.arrow` block diagrams for IT/CSE), `graph()`, `long(v, out)`, `short(v, out)` and `pdf(out)`.
   - Every scene call takes its **narration first** (simple, clear English, Latin spelling, numbers and units in words), so slides and voice stay matched. Scene types: `reveal`, `focus` (moving red ring on the circuit), `table`, `image`, `free` (custom `Frame`/`T` layouts), `outro`.
   - Long video covers: result-first hook, circuit, aim & apparatus/components, theory, procedure, observation table (sample readings), graph, calculation & result, precautions & common mistakes, viva, outro. PDF covers the same in more depth, in English.
   - **Do not open or copy the old `pipeline/<slug>/` folders** — they are the pre-engine format and cost lots of tokens to read. Read only `engine/*.py` docstrings when needed and one recent topic file.
3. Voice: the **owner's own cloned voice is required** (owner approved "Voice A" on 2026-12-25: Chatterbox, `ref15.wav`, exaggeration 0.5, cfg 0.5, 0.85x via atempo, loudness -16 LUFS; all set in `pipeline/voice_clone.py`; don't change them). **There is no fallback voice anymore**: the old Kokoro professor voice was used silently on Dec 21–25 runs and viewers found it irritating.
   - **Preflight, before writing any topic:** (a) add_repo `rohitkukreja705/EasyRGPV-voice` (read), clone it, `export VOICE_REF=<clone>/ref15.wav`, check the file exists; (b) `pip install --break-system-packages chatterbox-tts`; (c) `python3 -c "from chatterbox.tts import ChatterboxTTS; ChatterboxTTS.from_pretrained(device='cpu')"` (downloads from huggingface.co; ~2 min first time). If any step fails, retry it once. If it still fails, **do not render any video**: send Rohit one short message with the exact failing step and error text, and stop.
   - In each topic's `build.py`, generate narration only with `from voice_clone import synth_scenes` (`durs = synth_scenes(texts, out_prefix=f"{OUT}/{name}_v")`); delete any Kokoro / Devanagari code copied from older folders. Narration is English in normal Latin spelling only.
   - Voice generation is slow on CPU (~9 s per 1 s of audio): one topic's long video + Short ≈ 45–60 min. That's expected.
4. Preview (seconds, no audio): `OUT=<dir> python3 pipeline/engine/run.py pipeline/topics/<slug>.py preview` → it also builds the PDF. Combine the preview JPGs into **one contact sheet** and look at that single image (not each frame), fix layout problems, repeat at most twice.
5. Render with the voice, **one video per process** (the voice model's memory grows and the 7 GB workspace can kill a long run): `run.py <topic> long`, then `run.py <topic> short`, then `run.py <topic> pdf`, each with `OUT=<dir> VOICE_REF=<ref15.wav>`. If a step is killed, just run the same command again: finished voice scenes are reused automatically. After a visual-only fix, re-render with `REUSE_AUDIO=1` (never re-generate the voice). Check both videos have audio (volumedetect) and the expected length. Chapter start times are in `OUT/<NAME>_chapters.json`. Never deliver anything rendered with `DRY_AUDIO=1` (testing only).
6. Push the PDF to the right playlist folder (e.g. `01-Lab-Practicals/BT-104/Exp02-KVL-KCL.pdf`), add a row to README, tick the plan, commit the pipeline folder. Do **not** commit videos or model files.
7. Write `upload-text/<ExpNN-Topic>.md` following `upload-text/Exp01-Ohms-Law.md` exactly (same sections, emoji style, length). Required: keyword-first English title (<70 chars, topic + RGPV + subject code where relevant), description opening with the main keyword in the first line, PDF link, **chapters computed from the narration wav durations** (first chapter 0:00), "What you'll learn" bullets, sample-readings note, Next topic, 3 hashtags on one line (they show above the title) + up to 7 more (max 10 total), 12-16 tags, settings block (include "Altered or synthetic content: Yes — AI voice clone of the creator's own voice"); Short block with title containing #shorts, description, related-video note. Vary wording from previous files; no copy-paste.
8. Commit the upload-text file, then send the owner the MP4s, PDF and thumbnail, and **always** send one message per topic in exactly this layout (owner request 2026-12-26: never point to the file instead, never skip the chapters). Each block is a separate copy-paste code block:
   ```
   ## <Topic name>
   **Long video title:**        ``` <title> ```
   **Long video description:**  ``` <full description: opening paragraph, 📄 PDF link, ⏱️ Chapters (every chapter line, first 0:00), ✅ What you'll learn, ⚠️ Note, 📰 Sources (Trending Tech), ▶️ Next, 📚 Full playlist, 🔔 subscribe line, hashtags> ```
   **Short title:**             ``` <title with #shorts> ```
   **Short description:**       ``` <full Short description with PDF link and hashtags> ```
   Voice: Rohit's cloned voice ✅  •  Set "Altered or synthetic content" to Yes  •  Tags/settings: upload-text/<file>.md
   ```
   The description in the message must be identical to the one in the upload-text file. The owner uploads weekly in batches and schedules: long videos 6:00 PM and 8:00 PM, Shorts 1:00 PM and 4:00 PM.
9. Playlists: every section has its own playlist. Exact titles and links are in `upload-text/00-Channel-Setup.md`; put the topic's playlist title and link in the "Full playlist" line and Settings → Playlist of both the long video and the Short.
   1 Labs → RGPV Labs Explanation https://www.youtube.com/playlist?list=PLBS53UKzgkro
   2 Components → https://www.youtube.com/playlist?list=PLDy8zszPBgGk
   3 Basic Circuits → https://www.youtube.com/playlist?list=PLYOzxCC8eyPc
   4 Mini Projects → https://www.youtube.com/playlist?list=PLdvY641kfM4c
   5 Minor Projects → https://www.youtube.com/playlist?list=PLUpC1EKNpjfs
   6 Major Projects → https://www.youtube.com/playlist?list=PLaPZQ8qGm54E
   7 Interesting Tech → https://www.youtube.com/playlist?list=PLEtuzjdbBOVM
10. Thumbnail: add a `make(...)` call for the topic in `pipeline/thumbnail.py`, passing the topic file as the folder (e.g. `"topics/mini04_rain_alarm.py"`, ring = a SPOTS entry) (yellow topic name, white second line, red hook box, red ring + arrow on the key part of the circuit with a short callout like "SERIES ME LAGAO!"; only call something a "galti" if the ring is on a wrong connection), render 1280x720 JPG, look at it, and send it with the videos. Hooks must be true to the video: no fake claims.
11. Ending CTA (owner approved 2026-12-11): the outro narration of every long video must (a) ask viewers to subscribe with a reason tied to the topic (e.g. "If this helped with your practical file, subscribe, there's a new video every day"), and (b) name the next video's topic and say its link is on screen ("Next up: …, the link is on screen"). The outro slide shows the next topic and a "Subscribe" box in its lower-right area, kept clear for YouTube's end screen (outro scene ≥ 8 s, which suits the 5–20 s end-screen window). Shorts end with one line, e.g. "Full video and free PDF on the channel, subscribe!". Vary the wording every video; don't reuse the same sentence.

12. Retention rules (from analytics 2026-12-22: Shorts = 86% of views but viewers stay only ~7 s of ~55 s; long videos lose most viewers in the first ~50 s):
   - **Short (25–40 s, not 55+)**: no title card. Second 0–2 = the payoff on screen + spoken: the surprising number/result or the question ("Twelve volts in, three point eight four out, with just two resistors"). Then the shortest path to the answer, one idea only, big on-screen text, a visual change every 2–3 s. Last line flows back into the first so it loops. CTA is one short spoken line at the very end.
   - **Long video, first 20 s**: open with the result and why it matters ("By the end you'll have the full observation table and the five viva questions examiners ask"), then the circuit. Move "Aim & Apparatus" after the circuit, as one quick slide. Keep scenes ≤ 20 s and change something on screen every ~5 s (bullet reveal, highlight, zoom on the circuit part being discussed).
   - Long-video titles: the exact phrase students type in search first ("Ohm's Law Practical", "Zener Diode Voltage Regulator Experiment"), then RGPV + code. No Hinglish words.
13. Hindi audio track (owner approved 2026-12-26): add `HINDI = [...]` at the end of the topic file, one line per long-video scene (same count), in Devanagari Hinglish, same meaning and about the same length as the English line (technical terms transliterated: एल ई डी, रेज़िस्टर, ट्रांज़िस्टर; numbers in words). After `long` is rendered, run `run.py <topic> hindi` (own process, ~25 min; re-run if killed). It writes `OUT/<NAME>_Hindi_audio.m4a`, timed scene by scene to the English video. Send it with the videos and add to the message: "Hindi audio: Studio → Languages → Add language → Hindi → Audio → upload <NAME>_Hindi_audio.m4a". No Hindi track for Shorts.

## Cost rules (owner wants low token use)
- Keep each topic file around 10–15 KB. Reuse engine scene types; don't write custom drawing code unless the topic needs a new part (then add it to `engine/schem.py` once, for all topics).
- Trending Tech research: at most ~6 searches + ~4 page fetches per topic.
- Look at one preview contact sheet per video, one thumbnail check. No other screenshots.
- Don't re-read files you just wrote; don't print large files.

## Quality rules (YouTube "inauthentic content" policy)
- Each video must fully solve one specific topic: real circuit, correct values, calculation, common mistakes, viva. No filler, no copy-paste narration between topics.
- Vary the hook and examples between videos.
- If a topic can't be done well, skip it and say why rather than posting a weak video.
