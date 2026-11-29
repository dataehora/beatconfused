"""Brilho dos LEDs só nas posições deles (câmera ortográfica 80 mm, centro x 36, y 4)."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
src, dst = sys.argv[1], sys.argv[2]
im = np.asarray(Image.open(src).convert("RGB")).astype(np.float32) / 255
H, W = im.shape[:2]
k = W / 80.0
def px(x, y): return ((x - 36) * k + W / 2, H / 2 + (y - 4) * k)
m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
for x in [15.92, 19.57, 23.22, 26.88, 30.53, 34.18, 37.82, 41.48, 45.12, 48.78, 52.43, 56.08]:
    cx, cy = px(x, 17.2); d.rectangle([cx - 1.0 * k, cy - 0.63 * k, cx + 1.0 * k, cy + 0.63 * k], fill=255)
cx, cy = px(38, 7.0); d.rectangle([cx - 0.4 * k, cy - 0.8 * k, cx + 0.4 * k, cy + 0.8 * k], fill=255)
mk = np.asarray(m).astype(np.float32) / 255
srcl = im * mk[..., None] * np.clip((im.max(2)[..., None] - 0.35) / 0.4, 0, 1)
b = np.zeros_like(im)
for r, w in ((k * 0.17, 0.55), (k * 0.47, 0.45), (k * 1.17, 0.30)):
    b += np.asarray(Image.fromarray((srcl * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * w
out = 1 - (1 - im) * (1 - np.clip(b, 0, 1))
Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(dst)
