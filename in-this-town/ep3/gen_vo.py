"""Kokoro (local, 0 credits) voice for In This Town #3. Usage: python3 gen_vo.py <kokoro_dir> <out_dir> [voice]"""
import subprocess
import sys

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

KD, OUT = sys.argv[1], sys.argv[2]
VOICE = sys.argv[3] if len(sys.argv) > 3 else "am_michael"
SEGS = {
    "A": [("In this town, Christmas week, you keep the fire burning all night.", 0.35),
          ("Because what comes down the chimney... isn't Santa.", 0.4), ("It's taller.", 0.55),
          ("We take shifts.", 0.25), ("Last night, the four o'clock shift was mine.", 0.35),
          ("Easy.", 0.15), ("I'd just game till sunrise.", 0.4),
          ("Then my controller died.", 0.3), ("So I closed my eyes.", 0.25), ("One second.", 0.5),
          ("The fire went out.", 0.0)],
    "B": [("Something was squeezing down the chimney.", 0.6), ("In the morning, Dad was gone.", 0.45),
          ("But we had a new one.", 0.6), ("Mom says he doesn't even need a ladder for the star.", 0.0)],
}
k = Kokoro(KD + "/kokoro-v1.0.onnx", KD + "/voices-v1.0.bin")
for name, lines in SEGS.items():
    parts = []
    for text, gap in lines:
        a, sr = k.create(text, voice=VOICE, speed=1.0, lang="en-us")
        a = np.asarray(a, np.float32)
        env = np.abs(a) > 0.01
        idx = np.nonzero(env)[0]
        a = a[max(0, idx[0] - 240):idx[-1] + 1200]
        parts += [a, np.zeros(int(gap * sr), np.float32)]
    raw = np.concatenate(parts)
    sf.write(f"{OUT}/seg{name}_raw.wav", raw, sr)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{OUT}/seg{name}_raw.wav", "-af",
                    f"asetrate={sr}*1.06,aresample=44100,atempo=1.18", "-ar", "44100", "-ac", "1",
                    f"{OUT}/seg{name}.wav"], check=True)
    print(name, round(len(raw) / sr, 2), "s raw")
