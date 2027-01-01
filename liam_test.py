"""Record the same W-E-Pod passage with the current and the lighter voice software. Never publishes."""
import json, subprocess, sys, time, wave
from pathlib import Path
import numpy as np
from speech_prep import prepare_speech

RATE = 24_000
DATA = json.loads(Path("episodes/2027-01-01.json").read_text(encoding="utf-8"))
FULL = [DATA["intro"], *(s["narration"] for s in DATA["stories"]), DATA["outro"]]
PASSAGE = [DATA["stories"][4]["narration"], DATA["stories"][18]["narration"]]


def lines(block):
    for paragraph in block.split("\n\n"):
        if paragraph.strip():
            yield [line for line in prepare_speech(paragraph).split("\n") if line.strip()]


def record(blocks, say, name):
    start, raw = time.time(), Path(name + ".wav")
    with wave.open(str(raw), "wb") as audio:
        audio.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        for block in blocks:
            for paragraph in lines(block):
                for line in paragraph:
                    for values in say(line):
                        if not values.size or not np.isfinite(values).all():
                            raise ValueError("Bad audio")
                        audio.writeframes((np.clip(values, -1, 1) * 32767).astype("<i2").tobytes())
                audio.writeframes(bytes(int(RATE * 0.2) * 2))
            audio.writeframes(bytes(int(RATE * 0.5) * 2))
        seconds = audio.getnframes() / RATE
    took = time.time() - start
    print(f"RESULT {name}: {seconds:.0f} s of audio in {took:.0f} s ({took / seconds * 60:.1f} s per minute of audio)", flush=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", "loudnorm=I=-19:TP=-2:LRA=7",
                    "-ar", str(RATE), "-ac", "1", "-codec:a", "libmp3lame", "-b:a", "64k", name + ".mp3"], check=True)
    raw.unlink()


if sys.argv[1] == "light":
    from kokoro_onnx import Kokoro
    from misaki import en, espeak
    voice = Kokoro("models/kokoro-v1.0.onnx", "models/voices-v1.0.bin")
    g2p = en.G2P(trf=False, british=False, fallback=espeak.EspeakFallback(british=False))
    sounds = [g2p(l)[0] for b in FULL for p in lines(b) for l in p]
    say = lambda line: [np.asarray(voice.create(g2p(line)[0], voice="am_liam", speed=1.0, is_phonemes=True, trim=False)[0])]
    record(PASSAGE, say, "liam-lighter")
    record(FULL, say, "liam-lighter-full")
else:
    import torch
    from kokoro import KPipeline
    torch.set_num_threads(4)
    pipe = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M")
    sounds = [pipe.g2p(l)[0] for b in FULL for p in lines(b) for l in p]
    say = lambda line: [s.detach().cpu().numpy() for _, _, s in pipe(line, voice="am_liam", speed=1.0) if s is not None]
    record(PASSAGE, say, "liam-current")
Path(f"sounds-{sys.argv[1]}.json").write_text(json.dumps(sounds, ensure_ascii=False))
