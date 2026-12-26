"""Owner's cloned voice (Chatterbox, CPU) for EasyRGPV narration.

Usage from a topic's build.py:
    from voice_clone import synth_scenes
    durs = synth_scenes(LONG_TEXTS, out_prefix=f"{OUT}/{name}_v")   # writes <prefix>00.wav ... returns seconds per scene

Env:
    VOICE_REF  path to ref15.wav (owner-approved 15 s clip, 24 kHz mono) from the private repo
               rohitkukreja705/EasyRGPV-voice (never commit it to this public repo)
Text: plain English in normal Latin spelling. Write numbers/units in words.
"""
import os, re, subprocess, tempfile
import numpy as np, soundfile as sf

# Owner-approved settings (2026-12-25: "Voice A is clear and can be used"). Do not change without the owner.
SPEED = 0.85          # 0.85x via ffmpeg atempo (pitch kept)
EXAGGERATION = 0.5
CFG_WEIGHT = 0.5
TEMPERATURE = 0.8
GAP_S = 0.25          # pause between sentences
PAD_S = 0.5           # silence at scene start/end
CLEAN = "loudnorm=I=-16:TP=-1.5"
_model = None


def _load():
    global _model
    if _model is None:
        from chatterbox.tts import ChatterboxTTS
        _model = ChatterboxTTS.from_pretrained(device="cpu")
    return _model


def _sentences(text, maxlen=260):
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    out = []
    for p in parts:
        while len(p) > maxlen:  # split long sentences at a comma near the limit
            cut = p.rfind(",", 0, maxlen); cut = cut if cut > 40 else maxlen
            out.append(p[:cut + 1].strip()); p = p[cut + 1:].strip()
        if p: out.append(p)
    return out


def synth(text, path, ref=None):
    ref = ref or os.environ.get("VOICE_REF")
    if not ref or not os.path.exists(ref):
        raise SystemExit("VOICE_REF is not set or missing: the owner's cloned voice is required, no fallback voice allowed")
    m = _load(); sr = m.sr
    chunks = []
    for s in _sentences(text):
        import torch
        with torch.inference_mode():
            w = m.generate(s, audio_prompt_path=ref, exaggeration=EXAGGERATION, cfg_weight=CFG_WEIGHT,
                       temperature=TEMPERATURE).squeeze(0).numpy()
        chunks += [w, np.zeros(int(sr * GAP_S), dtype=w.dtype)]
    raw = np.concatenate(chunks[:-1]) if chunks else np.zeros(sr, dtype=np.float32)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        sf.write(tf.name, raw, sr)
    pad = f"adelay={int(PAD_S*1000)}:all=1,apad=pad_dur={PAD_S}"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tf.name, "-af", f"atempo={SPEED},{CLEAN},{pad}",
                    "-ar", "44100", "-ac", "1", path], check=True)
    os.remove(tf.name)
    return sf.info(path).duration


def synth_scenes(texts, out_prefix, ref=None):
    """Resumable: a scene whose wav already exists (and whose .txt matches) is reused, so a crashed or killed
    run can simply be started again. Frees memory after each scene (long runs otherwise grow until killed)."""
    import gc
    durs = []
    for i, t in enumerate(texts):
        path, tp = f"{out_prefix}{i:02d}.wav", f"{out_prefix}{i:02d}.txt"
        if os.path.exists(path) and os.path.exists(tp) and open(tp).read() == t:
            durs.append(sf.info(path).duration); continue
        durs.append(synth(t, path, ref)); open(tp, "w").write(t)
        gc.collect()
        try:
            import torch; torch.cuda.empty_cache() if torch.cuda.is_available() else None
        except Exception: pass
    return durs


if __name__ == "__main__":
    import sys
    print(synth(sys.argv[1], sys.argv[2]))


# ---------- Hindi audio track (YouTube "multi-language audio"), owner approved 2026-12-26
_mtl = None


def synth_hi_fit(text, path, target_s, ref=None):
    """Hindi/Hinglish narration (Devanagari) in the owner's cloned voice, fitted to exactly target_s seconds
    so it lines up with the English video's scene. Speed is nudged (0.8x–1.3x, pitch kept) and then padded/trimmed."""
    global _mtl
    ref = ref or os.environ.get("VOICE_REF")
    if not ref or not os.path.exists(ref):
        raise SystemExit("VOICE_REF is not set or missing: the owner's cloned voice is required")
    import torch, gc
    if _mtl is None:
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        _mtl = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    sr = _mtl.sr; chunks = []
    for s in _sentences(text.replace("।", ".")):
        with torch.inference_mode():
            w = _mtl.generate(s, language_id="hi", audio_prompt_path=ref, exaggeration=EXAGGERATION, cfg_weight=CFG_WEIGHT).squeeze(0).numpy()
        chunks += [w, np.zeros(int(sr * GAP_S), dtype=w.dtype)]
    raw = np.concatenate(chunks[:-1]); gc.collect()
    raw_s = len(raw) / sr * (1 / SPEED)                     # length after the usual 0.85x
    room = max(target_s - 2 * PAD_S, 1.0)
    tempo = SPEED * min(max(raw_s / room, 0.8), 1.3)        # fit into the scene
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        sf.write(tf.name, raw, sr)
    af = f"atempo={tempo:.4f},{CLEAN},adelay={int(PAD_S * 1000)}:all=1,apad,atrim=duration={target_s:.3f}"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tf.name, "-af", af, "-ar", "44100", "-ac", "1", path], check=True)
    os.remove(tf.name)
    return sf.info(path).duration
