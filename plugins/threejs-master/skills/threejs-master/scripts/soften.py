"""A far background out of focus, from a photographed panorama. Real lenses make discs, not fog: every bright leaf becomes a round spot.
   python soften.py garden.hdr garden.webp --blur 2.2 --top 14 --width 2048
blur: radius of the discs in degrees. top: the sun is cut at this brightness, or one disc covers all.
The picture holds c / (c + 2) as sRGB; in the shader: x = the sample (sRGB texture), light = 2 * x / (1 - x). Needs numpy and Pillow."""
import argparse, numpy as np
from PIL import Image
a = argparse.ArgumentParser(); a.add_argument('src'); a.add_argument('out'); a.add_argument('--blur', type=float, default=2.2); a.add_argument('--top', type=float, default=14); a.add_argument('--width', type=int, default=2048); a = a.parse_args()
b = open(a.src, 'rb').read(); i = b.index(b'\n\n') + 2; j = b.index(b'\n', i); _, H, _, W = b[i:j].split(); H, W = int(H), int(W); d = np.frombuffer(b, np.uint8); raw = np.zeros((H, W, 4), np.uint8); p = j + 1
for y in range(H):
    p += 4
    for c in range(4):
        x = 0
        while x < W:
            n = int(d[p]); p += 1
            if n > 128: raw[y, x:x + n - 128, c] = d[p]; p += 1; x += n - 128
            else: raw[y, x:x + n, c] = d[p:p + n]; p += n; x += n
v = np.minimum(raw[..., :3] * np.exp2(raw[..., 3:].astype(float) - 136), a.top)
w, h = a.width, a.width // 2
v = np.stack([np.asarray(Image.fromarray(v[..., c].astype(np.float32)).resize((w, h), Image.BICUBIC)) for c in range(3)], 2).clip(0)
r = a.blur / 360 * w; Y, X = np.mgrid[-h // 2:h - h // 2, -w // 2:w - w // 2]; q = np.hypot(X, Y)
k = np.clip(r + 0.7 - q, 0, 1) * (0.8 + 0.35 * np.clip(q / r, 0, 1) ** 4); k /= k.sum(); K = np.fft.rfft2(np.fft.ifftshift(k)) # a hair brighter at the rim, as lenses are
v = np.stack([np.fft.irfft2(np.fft.rfft2(v[..., c]) * K, s=(h, w)) for c in range(3)], 2).clip(0)
x = v / (v + 2); x = np.where(x < 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055)
Image.fromarray((x * 255 + np.random.default_rng(1).random(x.shape)).clip(0, 255).astype(np.uint8)).save(a.out, quality=96, method=6) # less and the smooth sky breaks into squares
