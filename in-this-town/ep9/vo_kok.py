"""Grandma reads her tag: Kokoro (local, Apache-2.0), slowed, aged (thin, trembling, a small speaker far away). python3 vo_kok.py <kokoro_dir> <out_dir> [voice]"""
import json, os, subprocess, sys
import soundfile as sf
from kokoro_onnx import Kokoro
HERE = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(sys.argv[1] + "/kokoro-v1.0.onnx", sys.argv[1] + "/voices-v1.0.bin")
out, v = sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else "bf_emma")
line = json.load(open(HERE + "/vo_lines.json"))["G1"][1][0]
a, sr = k.create(line, voice=v, speed=0.86, lang="en-gb" if v[0] == "b" else "en-us")
sf.write(out + "/g.wav", a, sr)
af = (f"asetrate={sr}*0.94,aresample=44100,vibrato=f=5.6:d=0.22,tremolo=f=5.1:d=0.18,highpass=f=170,lowpass=f=7000,acompressor=threshold=-22dB:ratio=3:attack=5:release=90:makeup=2.5,"
      "aecho=0.85:0.5:38|83:0.22|0.12,alimiter=limit=0.85")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out + "/g.wav", "-af", af, "-ar", "44100", "-ac", "1", f"{out}/G1_{v}.wav"], check=True)
b, s2 = sf.read(f"{out}/G1_{v}.wav"); print(v, round(len(b) / s2, 2))
