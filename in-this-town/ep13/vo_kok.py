"""Kokoro (local, Apache-2.0): Mom's line and the thing's "Say cheese." python3 vo_kok.py <kokoro_dir> <out_dir>"""
import sys, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro(sys.argv[1] + "/kokoro-v1.0.onnx", sys.argv[1] + "/voices-v1.0.bin")
for n, t, v, sp, lg in (("M1", "Just say cheese!", "af_bella", 0.92, "en-us"), ("M1", "Just say cheese!", "af_heart", 0.92, "en-us"),
                        ("V1", "Say cheese.", "bm_george", 0.80, "en-gb"), ("V1", "Say cheese.", "am_onyx", 0.80, "en-us"), ("V1", "Say cheese.", "bm_fable", 1.0, "en-gb")):
    a, sr = k.create(t, voice=v, speed=sp, lang=lg)
    sf.write(f"{sys.argv[2]}/{n}_{v}.wav", a, sr); print(n, v, round(len(a) / sr, 2))
