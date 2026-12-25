"""Build one topic from its single spec file.

    OUT=/tmp/out VOICE_REF=.../ref15.wav python3 pipeline/engine/run.py pipeline/topics/mini04_rain_alarm.py [what]

what (default: all):  preview   – last frame of every scene as JPG (no audio, seconds)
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
