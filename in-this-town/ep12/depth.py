"""Depth maps for 2.5D camera moves and for painting things BEHIND people (Depth Anything V2 Small, Apache-2.0, CPU, a few seconds each).
Usage: python3 depth.py <img_dir> <out_dir> [stem,stem]     out: <stem>.png, 8-bit, white = near"""
import glob, os, sys
import cv2, numpy as np, torch
from PIL import Image
from transformers import AutoImageProcessor, AutoModelForDepthEstimation
R = "depth-anything/Depth-Anything-V2-Small-hf"
proc = AutoImageProcessor.from_pretrained(R); m = AutoModelForDepthEstimation.from_pretrained(R).eval()
os.makedirs(sys.argv[2], exist_ok=True)
only = sys.argv[3].split(",") if len(sys.argv) > 3 else None
for f in sorted(glob.glob(sys.argv[1] + "/*.png") + glob.glob(sys.argv[1] + "/*.jpg")):
    k = os.path.splitext(os.path.basename(f))[0]
    if only and k not in only:
        continue
    im = Image.open(f).convert("RGB")
    with torch.no_grad():
        d = m(**proc(images=im, return_tensors="pt")).predicted_depth[0].float().numpy()
    d = (d - d.min()) / (d.max() - d.min() + 1e-6)
    d = cv2.resize(d, im.size, interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(f"{sys.argv[2]}/{k}.png", (np.clip(d, 0, 1) * 255).astype(np.uint8)); print(k, flush=True)
