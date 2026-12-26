"""Tells flicker from movement in rendered frames. Needs numpy and opencv.

  python flicker.py <folder of numbered frames | video> [more ...] [--skip 4] [--out sheet.jpg]

Film with a camera that stands still, 20 frames or more. For each clip it prints
  noisy    share of points whose brightness changes at all
  linked   does a point's value follow from the frame before? near 1 = smooth movement, near 0 or below = random noise
  jerk     of followed details: change of speed divided by speed. Lower is smoother. Compare two clips, not one alone
and the sheet shows, per clip, the picture beside a map of where the change sits.
Film once with everything that moves switched off: what still changes is noise from light, shadow or sampling, not movement.
"""
import sys, os, glob, argparse
import cv2, numpy as np

def frames(p, skip, most=24):
    if os.path.isdir(p):
        for f in sorted(glob.glob(os.path.join(p, "*.png")) + glob.glob(os.path.join(p, "*.jpg")))[skip:skip + most]:
            yield cv2.imread(f)
    else:
        c = cv2.VideoCapture(p)
        for i in range(skip + most):
            ok, f = c.read()
            if not ok: break
            if i >= skip: yield f

def jerk(G):
    p = cv2.goodFeaturesToTrack(G[0], 300, .02, 20)
    if p is None: return None
    T, ok = [p], np.ones(len(p), bool); k = dict(winSize=(25, 25), maxLevel=3)
    for a, b in zip(G, G[1:]):
        q, s, _ = cv2.calcOpticalFlowPyrLK(a, b, T[-1], None, **k)
        r, _, _ = cv2.calcOpticalFlowPyrLK(b, a, q, None, **k)
        ok &= (s.ravel() == 1) & (np.linalg.norm(r - T[-1], axis=-1).ravel() < 1); T.append(q)
    v = np.diff(np.array(T)[:, ok, 0], axis=0); mv = np.linalg.norm(v, axis=-1).sum(0) > 4
    if mv.sum() < 8: return None
    return np.linalg.norm(np.diff(v, axis=0)[:, mv], axis=-1).mean() / np.linalg.norm(v[:, mv], axis=-1).mean()

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument("clips", nargs="+"); a.add_argument("--skip", type=int, default=4); a.add_argument("--out")
a = a.parse_args(); rows = []
for c in a.clips:
    F = list(frames(c, a.skip))
    if len(F) < 8: print(c, "needs at least 8 frames after the skipped ones, found", len(F)); continue
    U = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in F]; G = np.stack(U).astype("f4"); m = G - G.mean(0); sd = G.std(0); on = sd > 6
    link = float(np.median(((m[1:] * m[:-1]).mean(0) / (sd ** 2 + 1e-3))[on])) if on.any() else 1.0; j = jerk(U)
    print(f"{c}: {len(F)} frames, noisy {100 * on.mean():.1f}%, linked {link:.2f}, jerk {'too little movement to follow' if j is None else round(float(j), 2)}")
    rows.append(np.hstack([cv2.resize(F[0], (960, 540), interpolation=cv2.INTER_AREA),
                           cv2.cvtColor(cv2.resize(np.clip(sd * 8, 0, 255).astype("uint8"), (960, 540), interpolation=cv2.INTER_AREA), cv2.COLOR_GRAY2BGR)]))
if a.out and rows: cv2.imwrite(a.out, np.vstack(rows))
