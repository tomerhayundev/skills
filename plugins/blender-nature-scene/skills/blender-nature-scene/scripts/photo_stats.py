"""Compare stills with real photographs in numbers.

    python photo_stats.py <real photos: files or a folder> --ours <stills: files or a folder>

Every picture is brought to 1350 px on its long side first. Columns: d.5 to d16 are the contrast of detail about that
many pixels wide, at the sharpest places; noise and cnoise are grain in the calmest tenth, in light and in colour; L1,
L50, L99 lightness percentiles (0-100); Cmean and C98 colourfulness; hue is the spread of hue in radians.
"""
import argparse
import glob
import os

import cv2
import numpy as np

NAMES = "d.5 d1 d2 d4 d8 d16 noise cnoise L1 L50 L99 Cmean C98 hue".split()


def blur(a, s):
    return cv2.GaussianBlur(a, (0, 0), s)


def stats(path):
    im = cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_COLOR)
    s = 1350 / max(im.shape[:2])
    if s < 1:
        im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    L, A, B = cv2.split(cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2LAB))
    detail = [np.percentile(np.abs(blur(L, r) - blur(L, r * 2)), 98) for r in (0.5, 1, 2, 4, 8, 16)]
    calm = [np.percentile(np.sqrt(blur((c - blur(c, 1.2)) ** 2, 6)), 10) for c in (L, A)]
    C = np.hypot(A, B)
    hue = np.std(np.arctan2(B, A)[C > 8]) if (C > 8).any() else 0
    return [*detail, *calm, *np.percentile(L, [1, 50, 99]), C.mean(), np.percentile(C, 98), hue]


def files(args):
    for a in args:
        yield from sorted(f for f in glob.glob(os.path.join(a, "*")) if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))) if os.path.isdir(a) else [a]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("real", nargs="+")
    ap.add_argument("--ours", nargs="+", default=[])
    o = ap.parse_args()
    if not o.ours:
        print("No --ours given: the pictures below are only measured, not compared with anything.")
    print(" " * 24 + " ".join(f"{n:>6}" for n in NAMES))
    for title, group in (("REAL median", o.real), ("OURS median", o.ours)):
        rows = []
        for f in files(group):
            rows.append(stats(f))
            print(f"{os.path.basename(f)[:23]:24}" + " ".join(f"{x:6.2f}" for x in rows[-1]))
        if rows:
            print(f"{title:24}" + " ".join(f"{x:6.2f}" for x in np.median(rows, 0)) + "\n")
