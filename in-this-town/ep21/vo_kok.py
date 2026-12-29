"""Kokoro (local, Apache-2.0): Dad, Mom and the thing (pitched down later in build.py). python3 vo_kok.py <kokoro_dir> <out_dir>"""
import sys, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro(sys.argv[1] + "/kokoro-v1.0.onnx", sys.argv[1] + "/voices-v1.0.bin")
for n, t, v, sp, lg in (("D1", "More time with family!", "am_michael", 1.0, "en-us"),
                        ("M1", "Less clutter.", "af_bella", 0.92, "en-us"),
                        ("M2", "Aww. At least somebody's sticking to theirs!", "af_bella", 0.95, "en-us"),
                        ("V1", "Join a family.", "bm_fable", 1.0, "en-gb")):
    a, sr = k.create(t, voice=v, speed=sp, lang=lg)
    sf.write(f"{sys.argv[2]}/{n}_{v}.wav", a, sr); print(n, v, round(len(a) / sr, 2))
