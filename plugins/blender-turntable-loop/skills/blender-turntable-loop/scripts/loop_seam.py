"""Does a clip that should loop show a seam?  python loop_seam.py <clip or folder of frames>   (exit 1: seam)

The step from the last frame to the first is compared with the clip's own ordinary steps:
  jump    the seam step is much larger than the steps beside it
  double  the seam step is near zero while the steps beside it move (first frame repeated at the end)
  speed   the average speed before the seam differs from the one after it
  turn    the picture goes back the way it came at the seam (a hard bounce)
Needs numpy, PIL (folders) and ffmpeg (clips). A cut planned at the seam will also be reported.
"""
import os
import subprocess
import sys

import numpy as np

SIZE, EPS = 160, 0.2          # work size; EPS in grey levels (0-255), so codec noise on a still part is not a ratio
MOVES = 0.5                   # a step under this many grey levels is too small to call a fault


def _blur(a):
    for ax in (1, 2):
        a = (np.roll(a, 1, ax) + a + np.roll(a, -1, ax)) / 3
    return a


def load(path):
    if os.path.isdir(path):
        from PIL import Image
        names = sorted(f for f in os.listdir(path) if f.lower().endswith((".png", ".jpg", ".jpeg")))
        a = [np.asarray(Image.open(os.path.join(path, f)).convert("L").resize((SIZE, SIZE), Image.BOX)) for f in names]
    else:
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-map", "0:v:0", "-vf", f"scale={SIZE}:{SIZE}:flags=area,format=gray",
                            "-fps_mode", "passthrough", "-f", "rawvideo", "-"], capture_output=True)
        if r.returncode:
            raise SystemExit("ffmpeg could not read " + path + ": " + r.stderr.decode(errors="replace")[-300:])
        a = np.frombuffer(r.stdout, np.uint8).reshape(-1, SIZE, SIZE)
    if len(a) < 12:
        raise SystemExit(f"loop_seam: {len(a)} frames, at least 12 are needed")
    return _blur(np.asarray(a, np.float32))


def judge(f):
    n = len(f)
    d = np.array([np.abs(f[(i + 1) % n] - f[i]).mean() for i in range(n)])      # d[n-1] is the seam step
    s, k = n - 1, min(6, (n - 2) // 2)
    if np.median(d) < 0.05 and d.max() < MOVES:
        return dict(verdict="PASS", faults=[], note="nothing moves", seam_step=float(d[s]))
    at = lambda i, lo, hi: d[[(i + o) % n for o in range(lo, hi + 1) if o]]
    far = lambda w: [i for i in range(n) if min((s - i) % n, (i - s) % n) > w] or list(range(n - 1))
    step = lambda i: d[i] / (np.median(at(i, -k, k)) + EPS)
    speed = lambda i: abs(np.log((at(i, 1, 3).mean() + EPS) / (at(i, -3, -1).mean() + EPS)))
    # how much of the way just made is taken back at frame j, in ordinary steps: near 0 going on, about 1 at a hard bounce
    back = np.array([max(0.0, d[j - 1] + d[j] - np.abs(f[(j + 1) % n] - f[j - 1]).mean()) for j in range(n)]) / (2 * np.median(d) + EPS)
    top = lambda fn, w: float(np.percentile([fn(i) for i in far(w)], 98))
    near = float(np.median(at(s, -k, k)))
    seam_turn = float(max(back[0], back[s]))                                    # the two frames that touch the seam
    ord_turn = float(np.percentile(back[1:s], 98))
    vals = dict(jump=(float(step(s)), max(1.4, 1.3 * top(step, k))), double=(float(step(s)), min(0.6, 0.7 * float(np.percentile([step(i) for i in far(k)], 2)))),
                speed=(float(speed(s)), max(float(np.log(1.5)), 1.3 * top(speed, 3))), turn=(seam_turn, max(0.35, 1.5 * ord_turn)))
    faults = []
    if vals["jump"][0] > vals["jump"][1] and d[s] - near > MOVES:
        faults.append("jump")
    sides = min(np.median(at(s, -k, -1)), np.median(at(s, 1, k)))                # the slower side, so an ease is not called a double
    if vals["double"][0] < vals["double"][1] and d[s] < 0.35 * sides and near > MOVES:
        faults.append("double")
    if vals["speed"][0] > vals["speed"][1] and near > MOVES:
        faults.append("speed")
    if vals["turn"][0] > vals["turn"][1] and max(d[s], near) > MOVES:
        faults.append("turn")
    note = "many ordinary steps are zero (held frames): judge by eye too" if (d[:s] < 0.05).mean() > 0.3 else ""
    return dict(verdict="FAIL" if faults else "PASS", faults=faults, note=note, seam_step=float(d[s]), near_step=near,
                values={k_: (round(a, 3), round(b, 3)) for k_, (a, b) in vals.items()})


def check(path):
    r = judge(load(path))
    print(f"loop_seam: {r['verdict']} {', '.join(r['faults'])} (seam step {r['seam_step']:.2f}, beside it {r.get('near_step', 0):.2f}) {r['note']}")
    for k, (v, limit) in r.get("values", {}).items():
        print(f"  {k:6s} {v:7.3f}  {'under' if k == 'double' else 'over'} {limit:.3f} fails{'  <-' if k in r['faults'] else ''}")
    return r


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    sys.exit(0 if check(sys.argv[1])["verdict"] == "PASS" else 1)
