"""Build one topic from its single spec file.

    OUT=/tmp/out VOICE_REF=.../ref15.wav python3 pipeline/engine/run.py pipeline/topics/mini04_rain_alarm.py [what]

what (default: all):  preview   – last frame of every scene as JPG (no audio, seconds)
                      hindi     – Hindi audio track for the long video (needs `long` done first and HINDI = [...] in the topic)
                      pdf       – theory PDF only
                      long | short | all  – full renders (cloned voice; slow)
Env: REUSE_AUDIO=1 reuses voice wavs already in OUT (re-render after a visual fix without re-voicing).
     DRY_AUDIO=1 silent placeholder audio, for testing only — never deliver those videos.
Writes OUT/<NAME>_chapters.json with each long-video scene start time (seconds) for the upload text.
"""
import importlib.util, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from video import Video
from pdfdoc import build_pdf

topic_path = sys.argv[1]; what = sys.argv[2] if len(sys.argv) > 2 else "all"
OUT = os.environ.get("OUT", "/tmp/easyrgpv_out"); os.makedirs(OUT, exist_ok=True)
spec = importlib.util.spec_from_file_location("topic", topic_path); t = importlib.util.module_from_spec(spec)
sys.path.insert(0, os.path.dirname(os.path.abspath(topic_path)))
t.OUT = OUT
spec.loader.exec_module(t)
M = t.META
if hasattr(t, "selfcheck"): t.selfcheck()          # topic's own physics/number checks

if what in ("pdf", "all", "preview"):
    p = build_pdf(f"{OUT}/{M['name']}_Theory.pdf", M["pdf_title"], M["pdf_sub"], t.pdf(OUT))
    print("pdf:", p)

if what in ("preview", "long", "short", "all"):
    vl = Video(M["tag"], M["stag"]); t.long(vl, OUT)
    vs = Video(M["tag"], M["stag"], vertical=True); t.short(vs, OUT)
    words = lambda v: sum(len(n.split()) for n, _ in v.scenes)
    est = lambda v: words(v) / 2.4 / 0.85 + 0.8 * len(v.scenes)
    print(f"long: {len(vl.scenes)} scenes, ~{est(vl):.0f} s   short: {len(vs.scenes)} scenes, ~{est(vs):.0f} s")
    if what == "preview":
        for p in vl.preview(f"{OUT}/preview", "long") + vs.preview(f"{OUT}/preview", "short"): print(p)
    if what in ("long", "all"):
        f, starts = vl.render(OUT, f"{M['name']}_long"); print("long:", f)
        json.dump(starts, open(f"{OUT}/{M['name']}_chapters.json", "w"))
    if what in ("short", "all"):
        f, _ = vs.render(OUT, f"{M['name']}_short"); print("short:", f)

if what == "hindi":
    import subprocess, soundfile as sf
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from voice_clone import synth_hi_fit
    vl = Video(M["tag"], M["stag"]); t.long(vl, OUT)
    assert len(t.HINDI) == len(vl.scenes), f"HINDI has {len(t.HINDI)} lines, long video has {len(vl.scenes)} scenes"
    fps = 30; parts = []
    for i in range(len(vl.scenes)):
        d = sf.info(f"{OUT}/{M['name']}_long_v{i:02d}.wav").duration
        total = round(max(d + 0.3, 3) * fps) / fps          # same scene length the long video used
        p = f"{OUT}/{M['name']}_hi_v{i:02d}.wav"
        if not (os.path.exists(p) and abs(sf.info(p).duration - total) < 0.05):
            synth_hi_fit(t.HINDI[i], p, total)
        parts.append(p)
    lst = f"{OUT}/{M['name']}_hi.txt"
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    track = f"{OUT}/{M['name']}_Hindi_audio.m4a"
    vd = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                               f"{OUT}/{M['name']}_long.mp4"], capture_output=True, text=True).stdout)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-ac", "2", "-ar", "44100",
                    "-af", f"loudnorm=I=-16:TP=-1.5,apad,atrim=duration={vd:.3f}", "-c:a", "aac", "-b:a", "160k", track], check=True)
    print("hindi track:", track)
