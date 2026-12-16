"""Kokoro (local, Apache-2.0): the donation robot's lines + a synthetic reference voice for Milo. /root/cbx/bin/python vo_kok.py <kokoro_dir> <out_dir>"""
import sys, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro(sys.argv[1] + "/kokoro-v1.0.onnx", sys.argv[1] + "/voices-v1.0.bin")
D = {"D1": "Bro. Forty-one has legs.", "D2": "Do not flip the camera.", "D3": "You said, you don't own a tree.", "D4": "Forty-two has a hat."}
for n, t in D.items():
    a, sr = k.create(t, voice="bm_lewis", speed=1.0, lang="en-gb")
    sf.write(f"{sys.argv[2]}/{n}.wav", a, sr); print(n, round(len(a) / sr, 2))
for v in ("am_puck", "am_fenrir"):
    a, sr = k.create("What is up, chat! We are live, it's freezing out here, and I'm having the best night of my life! Okay, okay, hold on, let me fix the camera. Are you guys seeing this?",
                     voice=v, speed=1.08, lang="en-us")
    sf.write(f"{sys.argv[2]}/ref_{v}.wav", a, sr); print(v, round(len(a) / sr, 2))
