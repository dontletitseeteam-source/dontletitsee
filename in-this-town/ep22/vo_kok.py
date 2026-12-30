"""Kokoro (local, Apache-2.0): the teacher (af_sarah) and Leo (am_puck). python3 vo_kok.py <kokoro_dir> <out_dir>
(the thing's "Here." is the kid's own "here" from C4, re-pitched in build.py: it answers in MY voice)"""
import sys, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro(sys.argv[1] + "/kokoro-v1.0.onnx", sys.argv[1] + "/voices-v1.0.bin")
for n, t, v, sp, lg in (("T1", "Leo?", "af_sarah", 0.95, "en-us"),
                        ("T2", "And... number twenty-five?", "af_sarah", 0.92, "en-us"),
                        ("L1", "Yo, did anyone say here for me?", "am_puck", 1.05, "en-us")):
    a, sr = k.create(t, voice=v, speed=sp, lang=lg)
    sf.write(f"{sys.argv[2]}/{n}_{v}.wav", a, sr); print(n, v, round(len(a) / sr, 2))
