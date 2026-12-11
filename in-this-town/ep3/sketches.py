"""Rough colour layouts for img2img (composition control the text prompt alone cannot give). python3 sketches.py outdir"""
import sys, os, cv2, numpy as np
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
W, H = 768, 1344
rng = np.random.default_rng(1)

def grad(top, bot):
    t = np.linspace(0, 1, H)[:, None, None]
    return (np.array(top, np.float32) * (1 - t) + np.array(bot, np.float32) * t) * np.ones((H, W, 3), np.float32)

# hook: snowy house with Christmas lights; a too-tall grey thing crouched on the roof, arm down the chimney
im = grad((60, 25, 15), (90, 50, 35))  # BGR night sky
for _ in range(90):
    cv2.circle(im, (int(rng.uniform(0, W)), int(rng.uniform(0, 500))), 1, (230, 230, 240), -1)
cv2.circle(im, (620, 170), 55, (215, 230, 240), -1)  # moon
house = np.array([[40, 1344], [40, 900], [384, 620], [728, 900], [728, 1344]], np.int32)
cv2.fillPoly(im, [house], (70, 85, 120))
roof = np.array([[0, 930], [384, 590], [768, 930], [768, 975], [384, 640], [0, 975]], np.int32)
cv2.fillPoly(im, [roof], (235, 235, 240))  # snow on the roof edges
cv2.fillPoly(im, [np.array([[60, 900], [384, 640], [708, 900]], np.int32)], (215, 215, 225))
for x0, y0 in ((110, 1050), (300, 1050), (500, 1050), (620, 1180), (130, 1200)):
    cv2.rectangle(im, (x0, y0), (x0 + 120, y0 + 140), (90, 200, 255), -1)  # warm windows
cols = [(60, 60, 255), (60, 220, 60), (40, 200, 255), (255, 120, 40), (230, 80, 230)]
for i in range(40):  # bulbs along the eaves
    u = i / 39
    x = int(u * 768); y = int(975 + (-335 if x < 384 else -335) * (1 - abs(x - 384) / 384) + 5)
    cv2.circle(im, (x, y), 9, cols[i % 5], -1)
cv2.rectangle(im, (520, 560), (610, 760), (45, 60, 130), -1)  # brick chimney
cv2.rectangle(im, (510, 545), (620, 575), (220, 220, 230), -1)
g = (150, 150, 150)  # the thing: grey, thin, crouched behind the chimney, head far above it
cv2.ellipse(im, (450, 330), (42, 78), 8, 0, 360, (225, 225, 228), -1)  # long smooth blank face
cv2.line(im, (455, 405), (430, 620), g, 34)  # neck/torso bent
cv2.line(im, (430, 470), (330, 640), g, 18); cv2.line(im, (330, 640), (300, 760), g, 14)  # far arm on the roof
cv2.line(im, (445, 470), (540, 470), g, 18); cv2.line(im, (540, 470), (565, 560), g, 14)  # near arm into the chimney
cv2.line(im, (430, 620), (360, 720), g, 22); cv2.line(im, (360, 720), (420, 790), g, 18)  # folded legs
cv2.imwrite(f"{out}/hook_sketch.png", cv2.GaussianBlur(im, (0, 0), 3).astype(np.uint8))

# chimney: looking up a brick flue; a blank white face and long fingers coming down at us
im = np.zeros((H, W, 3), np.float32) + (20, 22, 28)
for k in range(14):  # converging brick rings
    s = 1 - k / 15
    w2, h2 = int(W / 2 * s), int(H / 2 * s)
    c = (30 + 40 * s, 40 + 45 * s, 70 + 70 * s)
    cv2.rectangle(im, (W // 2 - w2, H // 2 - 120 - h2), (W // 2 + w2, H // 2 - 120 + h2), c, 6)
cv2.ellipse(im, (W // 2, 560), (120, 200), 0, 0, 360, (215, 215, 220), -1)  # the face, upside down-ish, filling the flue
for dx in (-230, -180, 180, 230):  # fingers gripping the bricks
    cv2.line(im, (W // 2 + dx, 360), (W // 2 + int(dx * 1.4), 760), (170, 170, 175), 16)
cv2.imwrite(f"{out}/chim_sketch.png", cv2.GaussianBlur(im, (0, 0), 4).astype(np.uint8))
print("ok")
