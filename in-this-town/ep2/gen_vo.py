"""Kokoro (local, 0 credits) voice for In This Town #2. Usage: python3 gen_vo.py <kokoro_dir> <out_dir> [voice]"""
import subprocess
import sys

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

KD, OUT = sys.argv[1], sys.argv[2]
VOICE = sys.argv[3] if len(sys.argv) > 3 else "am_michael"
SEGS = {
    "A": [("In this town, if you stop moving after midnight...", 0.25), ("you get replaced.", 0.55),
          ("I should know.", 0.35), ("I'm the one who replaced him.", 0.6),
          ("Now I live in his room.", 0.3), ("Gaming.", 0.25), ("All night.", 0.5),
          ("His mom says I'm a way better son.", 0.6),
          ("But every night, he runs past my window.", 0.0)],
    "B": [("Waiting for me to stop.", 0.6), ("Tonight, the power went out.", 0.5),
          ("The whole town stopped moving.", 0.0)],
    "C": [("He wasn't the only one waiting.", 0.6), ("Now I'm the one outside.", 0.55),
          ("And his mom wants the tall one back.", 0.0)],
}
k = Kokoro(KD + "/kokoro-v1.0.onnx", KD + "/voices-v1.0.bin")
for name, lines in SEGS.items():
    parts = []
    for text, gap in lines:
        a, sr = k.create(text, voice=VOICE, speed=1.0, lang="en-us")
        a = np.asarray(a, np.float32)
        # trim leading/trailing silence so the gaps are ours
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
