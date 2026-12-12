"""Kokoro (local, 0 credits) voice for In This Town #4. Usage: python3 gen_vo.py <kokoro_dir> <out_dir> [voice]"""
import subprocess
import sys

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

KD, OUT = sys.argv[1], sys.argv[2]
VOICE = sys.argv[3] if len(sys.argv) > 3 else "am_michael"
SEGS = {
    "A": [("In this town, you never build a snowman taller than you.", 0.35),
          ("Because they don't stay in the yard.", 0.5),
          ("But the biggest snowman won five hundred bucks.", 0.3), ("So I got a ladder.", 0.3),
          ("Ten feet.", 0.2), ("Coal eyes.", 0.12), ("Coal smile.", 0.55),
          ("That night, I woke up at three.", 0.35), ("My room was dark.", 0.3),
          ("Something tall was blocking the window.", 0.45), ("Breathing.", 0.0)],
    "B": [("By morning, it was back in the yard.", 0.4), ("Same smile.", 0.25), ("Just... taller than the house.", 0.6),
          ("Anyway, I won the five hundred bucks.", 0.45), ("It wants half.", 0.0)],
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
