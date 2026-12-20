"""Kokoro (local, Apache-2.0): the donation robot's lines + synthetic reference voices for Pip. python3 vo_kok.py <kokoro_dir> <out_dir>"""
import sys, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro(sys.argv[1] + "/kokoro-v1.0.onnx", sys.argv[1] + "/voices-v1.0.bin")
D = {"D1": "Pip. There are legs, in your chimney.", "D2": "It's not eating the cookies.", "D3": "Why is the viewer count going down?", "D4": "Still. Hungry."}
for n, t in D.items():
    a, sr = k.create(t, voice="bm_lewis", speed=1.0, lang="en-gb")
    sf.write(f"{sys.argv[2]}/{n}.wav", a, sr); print(n, round(len(a) / sr, 2))
for v in ("af_bella", "af_sky", "af_nova"):
    a, sr = k.create("Hi chat! Okay, we are live, it's Christmas Eve, the fire is going, and I'm so excited right now! Wait, wait, hold on, let me fix the camera. Can you guys see the cookies?",
                     voice=v, speed=1.08, lang="en-us")
    sf.write(f"{sys.argv[2]}/ref_{v}.wav", a, sr); print(v, round(len(a) / sr, 2))
