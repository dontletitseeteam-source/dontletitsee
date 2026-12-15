"""Voice takes with Chatterbox (Resemble AI, MIT licence, its own built-in voice; local, 0 credits). Short lines on their own come out garbled,
so lines are spoken in pairs; vo_pick.py checks every take with whisper, keeps the best one and sets the pauses.
Usage: /root/cbx/bin/python cbx_takes.py <out_dir> <seed,seed,..> [exaggeration] [cfg] [chunk,chunk]"""
import json, os, sys
import numpy as np, soundfile as sf, torch
from chatterbox.tts import ChatterboxTTS
CH = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "vo_lines.json")))
out, seeds = sys.argv[1], [int(x) for x in sys.argv[2].split(",")]
ex, cfg = float(sys.argv[3]) if len(sys.argv) > 3 else 0.4, float(sys.argv[4]) if len(sys.argv) > 4 else 0.5
only = sys.argv[5].split(",") if len(sys.argv) > 5 else None
m = ChatterboxTTS.from_pretrained(device="cpu")
for sd in seeds:
    for k, c in CH.items():
        if only and k not in only:
            continue
        torch.manual_seed(sd)
        a = m.generate(" ".join(l for l, _ in c["lines"]), exaggeration=ex, cfg_weight=cfg, temperature=0.7).squeeze(0).numpy()
        sf.write(f"{out}/{k}_{sd}.wav", a / (np.abs(a).max() + 1e-6) * 0.8, m.sr)
        print("TAKE", k, sd, round(len(a) / m.sr, 2), flush=True)
