"""Kokoro (local, Apache-2.0): the donation robot's lines + a synthetic reference voice for Dex. python3 vo_kok.py <kokoro_dir> <out_dir>"""
import sys, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro(sys.argv[1] + "/kokoro-v1.0.onnx", sys.argv[1] + "/voices-v1.0.bin")
D = {"D1": "Bro. Which one, is it?", "D2": "That one, doesn't have a cord.", "D3": "Then where is it going to stand?"}
for n, t in D.items():
    a, sr = k.create(t, voice="bm_lewis", speed=1.0, lang="en-gb")
    sf.write(f"{sys.argv[2]}/{n}.wav", a, sr); print(n, round(len(a) / sr, 2))
for v in ("am_liam", "am_echo"):
    a, sr = k.create("Yo chat, what is up! We are live, it's Christmas Eve, and tonight we're doing the craziest prank ever. No, seriously, look at this street. Okay, okay, hold on, let me fix the camera.",
                     voice=v, speed=1.1, lang="en-us")
    sf.write(f"{sys.argv[2]}/ref_{v}.wav", a, sr); print(v, round(len(a) / sr, 2))
