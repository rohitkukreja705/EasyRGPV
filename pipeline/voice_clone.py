"""Owner's cloned voice (Chatterbox, CPU) for EasyRGPV narration.

Usage from a topic's build.py:
    from voice_clone import synth_scenes
    durs = synth_scenes(LONG_TEXTS, out_prefix=f"{OUT}/{name}_v")   # writes <prefix>00.wav ... returns seconds per scene

Env:
    VOICE_REF  path to the owner's reference clip (24 kHz mono wav, ~15 s), from the private repo
               rohitkukreja705/EasyRGPV-voice (never commit it to this public repo)
Text: plain English in normal Latin spelling. Write numbers/units in words.
"""
import os, re, subprocess, tempfile
import numpy as np, soundfile as sf

SPEED = 0.85          # owner chose 0.85x (pitch kept, via ffmpeg atempo)
GAP_S = 0.25          # pause between sentences
PAD_S = 0.5           # silence at scene start/end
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
    ref = ref or os.environ["VOICE_REF"]
    m = _load(); sr = m.sr
    chunks = []
    for s in _sentences(text):
        w = m.generate(s, audio_prompt_path=ref, exaggeration=0.5, cfg_weight=0.5).squeeze(0).numpy()
        chunks += [w, np.zeros(int(sr * GAP_S), dtype=w.dtype)]
    raw = np.concatenate(chunks[:-1]) if chunks else np.zeros(sr, dtype=np.float32)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        sf.write(tf.name, raw, sr)
    pad = f"adelay={int(PAD_S*1000)}:all=1,apad=pad_dur={PAD_S}"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tf.name, "-af", f"atempo={SPEED},{pad}",
                    "-ar", "44100", "-ac", "1", path], check=True)
    os.remove(tf.name)
    return sf.info(path).duration


def synth_scenes(texts, out_prefix, ref=None):
    return [synth(t, f"{out_prefix}{i:02d}.wav", ref) for i, t in enumerate(texts)]


if __name__ == "__main__":
    import sys
    print(synth(sys.argv[1], sys.argv[2]))
