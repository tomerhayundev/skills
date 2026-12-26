"""kit.finish: what a lens, a sensor and a hand add. Run on finished frames; never on data passes.

develop(path) gives a render the small faults of a photograph: light that bleeds round highlights, the
sharpening of a picture shrunk from a big sensor, grain that lives in the mid-tones, corners a little darker. Strength 1 is meant not to be noticed.
"""
import os

import bpy
import numpy as np


def _blur(a, s):
    """Gaussian blur by FFT; s in pixels."""
    h, w = a.shape[:2]
    p = int(min(max(4 * s, 4), h - 1, w - 1))
    b = np.pad(a, ((p, p), (p, p), (0, 0)), mode="reflect")
    fy, fx = np.fft.fftfreq(b.shape[0])[:, None], np.fft.rfftfreq(b.shape[1])[None]
    g = np.exp(-2 * (np.pi * s) ** 2 * (fx ** 2 + fy ** 2))[..., None]
    return np.fft.irfft2(np.fft.rfft2(b, axes=(0, 1)) * g, s=b.shape[:2], axes=(0, 1))[p:p + h, p:p + w]


_Y = np.array([0.2126, 0.7152, 0.0722])


def _load(path):
    img = bpy.data.images.load(os.path.abspath(path), check_existing=False)
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    return img, a.reshape(h, w, 4).astype(np.float64)


# a real room lit by one sun through its window: keep its blacks and its warmth, add only what the glass and the film add
ROOM = dict(white=0, neutral=0, crisp=0, soft=0.55, halation=0.05, grain=0.0045, vignette=0.16)


def look(path):
    """What `develop` would set for this picture: {'gain', 'balance'}. For a clip measure ONE well lit frame and pass it to
    every frame (develop(..., look=L)), or brightness and colour breathe from frame to frame."""
    img, a = _load(path)
    bpy.data.images.remove(img)
    return _measure(a[..., :3])


def _measure(c):
    lum = c @ _Y
    top = np.percentile(lum, 99)
    pale = (lum > 0.25) & (lum < 0.97) & ((c.max(-1) - c.min(-1)) < 0.30 * c.max(-1) + 0.02)
    bal = np.ones(3)
    if pale.mean() > 0.03:  # only surfaces that are near grey may vote on what grey is
        m = c[pale].mean(0)
        bal = (m @ _Y) / m
    return {"gain": float(np.clip(0.93 / max(top, 1e-3), 1.0, 1.35)), "balance": bal}


def develop(path, out=None, strength=1.0, bloom=0.10, soft=0.0, crisp=0.7, grain=0.0022, vignette=0.10, seed=0, white=1.0, neutral=0.45, look=None, halation=0.0, ev=0.0, cool=0.0, warm=0.0):
    """bloom: share of light above ~70% that spreads (warm, wide). soft: lens blur in px at 1080 wide, for a
    vintage lens only. crisp: the sharpening every camera and photo editor applies when a big sensor is shrunk to a
    post; a render without it measures at half the fine detail of a photograph. 0 when frames are scaled later. grain: standard
    deviation in the mid-tones. vignette: darkening in the far corners. Pass a new seed for every frame of a clip.
    white 0-1: brings the light end up to where a camera puts it (near 93%); 0 for a picture meant to be dim.
    neutral 0-1: how much of a colour cast on the near-grey surfaces is taken out; 0 keeps a sunset orange.
    halation (0.1-0.25): the red rim old film puts round a lamp or a bright edge against dark; 0 on white grounds.
    ev, cool (blue into the shadows), warm (amber into the lights), 0.02-0.05: a step of grade for one act of a film. Change one at a
    time, and only at a cut."""
    img, a = _load(path)
    h, w = a.shape[:2]
    c = a[..., :3]
    q = look or _measure(c)
    if neutral:
        c = np.clip(c * (1 + (np.asarray(q["balance"]) - 1) * neutral), 0, 1)
    if white:  # AgX stops short of white; photographs do not. Lift the light end only, keep the hue
        lum = c @ _Y
        t = np.clip((lum - 0.18) / 0.62, 0, 1)
        up = 1 + (q["gain"] - 1) * white * t * t * (3 - 2 * t)
        c = c * up[..., None]
        over = np.clip(c.max(-1) - 1, 0, None)[..., None]
        c = np.clip(c + over * 0.5 * (1 - np.clip(c, 0, 1)), 0, 1)
    if ev:
        c = np.clip(c * 2 ** (ev / 2.2), 0, 1)
    if cool or warm:
        lum = (c @ _Y)[..., None]
        c = np.clip(c + cool * (1 - lum) ** 2 * lum ** 0.35 * np.array([-0.5, 0.05, 1.0]) + warm * lum ** 2 * np.array([1.0, 0.35, -0.8]), 0, 1)
    if halation:
        lum = c @ _Y
        hot = np.clip((lum - 0.72) / 0.28, 0, 1)[..., None]
        rim = np.clip(_blur(hot, 16 * w / 1080) - 0.7 * hot, 0, 1)  # the edge, not the lamp itself
        c = 1 - (1 - c) * (1 - np.clip(rim * np.array([1.0, 0.28, 0.0]) * halation * 7, 0, 1))
    if soft:
        b = _blur(c, max(0.2, soft * w / 1080))
        c = b + (c - b) * 0.15
    if crisp:
        d = (c - _blur(c, 0.8 * w / 1080)) @ np.array([0.2126, 0.7152, 0.0722])
        c = np.clip(c + np.clip(d * crisp * strength, -0.06, 0.06)[..., None], 0, 1)  # capped: no halo on hard edges
    if bloom:
        lum = c @ np.array([0.2126, 0.7152, 0.0722])
        hot = c * np.clip((lum - 0.68) / 0.32, 0, 1)[..., None] ** 1.5
        glow = 0.6 * _blur(hot, 9 * w / 1080) + 0.4 * _blur(hot, 42 * w / 1080)
        c = 1 - (1 - c) * (1 - np.clip(glow * np.array([1.0, 0.90, 0.80]) * bloom * 2.2 * strength, 0, 1))
    if vignette:
        y, x = np.mgrid[0:h, 0:w]
        r2 = ((x / w - 0.5) ** 2 + (y / h - 0.5) ** 2) / 0.5
        c = c * (1 - vignette * strength * r2 ** 1.4)[..., None]
    if grain:
        rng = np.random.default_rng(seed)
        n = rng.normal(size=(h, w, 1)) + rng.normal(size=(h, w, 3)) * 0.12
        n = _blur(n, 0.55 * w / 1080 + 0.05)
        n /= n.std()
        lum = np.clip(c.mean(-1, keepdims=True), 0, 1)
        c = c + n * grain * strength * (0.30 + 2.8 * lum * (1 - lum)) * np.clip(lum * 12, 0, 1)
    a[..., :3] = np.clip(c, 0, 1)
    img.pixels.foreach_set(a.astype(np.float32).ravel())
    img.filepath_raw = os.path.abspath(out or path)
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)
    return out or path


def clip(folder, best=None, out=None, **settings):
    """Develop a whole PNG sequence with ONE look, measured on the best lit frame, so nothing breathes; the grain changes on every
    frame. best: that frame's file name or path (default: the last one, where a reveal has arrived). out: another
    folder; without it the frames are replaced, so run it once. Then encode with scripts/encode.py."""
    names = sorted(n for n in os.listdir(folder) if n.lower().endswith(".png") and n[:-4].isdigit())
    if not names:
        raise FileNotFoundError(f"no numbered PNG frames in {folder}")
    best = best or names[-1]
    q = look(best if os.path.isabs(best) else os.path.join(folder, best))
    if out:
        os.makedirs(out, exist_ok=True)
    for i, n in enumerate(names):
        develop(os.path.join(folder, n), os.path.join(out, n) if out else None, seed=i + 1, look=q, **settings)
    return len(names)
