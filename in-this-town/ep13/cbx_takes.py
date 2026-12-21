"""Voice takes with Chatterbox (Resemble AI, MIT licence; local, 0 credits), led by a SYNTHETIC reference voice (Kokoro am_liam, made by vo_kok.py): a new loud
character without copying any real person. Usage: /root/cbx/bin/python cbx_takes.py <out_dir> <ref.wav> <seed,seed,..> [chunk,chunk]"""
import json, os, sys
import numpy as np, soundfile as sf, torch
from chatterbox.tts import ChatterboxTTS
CH = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "vo_lines.json")))
out, ref, seeds = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(",")]
only = sys.argv[4].split(",") if len(sys.argv) > 4 else None
torch.set_num_threads(2)
m = ChatterboxTTS.from_pretrained(device="cpu")
for sd in seeds:
    for k, c in CH.items():
        if only and k not in only:
            continue
        torch.manual_seed(sd)
        a = m.generate(" ".join(c["lines"]), audio_prompt_path=ref, exaggeration=c["ex"], cfg_weight=0.45, temperature=0.75).squeeze(0).numpy()
        sf.write(f"{out}/{k}_{sd}.wav", a / (np.abs(a).max() + 1e-6) * 0.8, m.sr)
        print("TAKE", k, sd, round(len(a) / m.sr, 2), flush=True)
