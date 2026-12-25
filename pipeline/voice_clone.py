"""Owner's cloned voice (Chatterbox, CPU) for EasyRGPV narration.

Usage from a topic's build.py:
    from voice_clone import synth_scenes
    durs = synth_scenes(LONG_TEXTS, out_prefix=f"{OUT}/{name}_v")   # writes <prefix>00.wav ... returns seconds per scene

Env:
    VOICE_REF  path to ref15_clean.wav (denoised 15 s clip, 24 kHz mono) from the private repo
               rohitkukreja705/EasyRGPV-voice (never commit it to this public repo)
Text: plain English in normal Latin spelling. Write numbers/units in words.
"""
import os, re, subprocess, tempfile
import numpy as np, soundfile as sf

# 2026-12-25: viewers found the voice irritating. Time-stretching (atempo) caused warble, so pacing now
# comes from the model (low cfg_weight = slower, calmer delivery) plus longer pauses. No stretching.
EXAGGERATION = 0.45
CFG_WEIGHT = 0.3
TEMPERATURE = 0.7
GAP_S = 0.35          # pause between sentences
# Voice cleanup: denoise, rumble cut, less mud, a bit of presence, de-ess, gentle compression, YouTube loudness
CLEAN = ("afftdn=nf=-30,highpass=f=80,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3000:t=q:w=1:g=2,"
         "deesser=i=0.4,acompressor=threshold=-20dB:ratio=3:attack=10:release=200,loudnorm=I=-14:TP=-1.5")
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
        w = m.generate(s, audio_prompt_path=ref, exaggeration=EXAGGERATION, cfg_weight=CFG_WEIGHT,
                       temperature=TEMPERATURE).squeeze(0).numpy()
        chunks += [w, np.zeros(int(sr * GAP_S), dtype=w.dtype)]
    raw = np.concatenate(chunks[:-1]) if chunks else np.zeros(sr, dtype=np.float32)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        sf.write(tf.name, raw, sr)
    pad = f"adelay={int(PAD_S*1000)}:all=1,apad=pad_dur={PAD_S}"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tf.name, "-af", f"{CLEAN},{pad}",
                    "-ar", "44100", "-ac", "1", path], check=True)
    os.remove(tf.name)
    return sf.info(path).duration


def synth_scenes(texts, out_prefix, ref=None):
    return [synth(t, f"{out_prefix}{i:02d}.wav", ref) for i, t in enumerate(texts)]


if __name__ == "__main__":
    import sys
    print(synth(sys.argv[1], sys.argv[2]))
