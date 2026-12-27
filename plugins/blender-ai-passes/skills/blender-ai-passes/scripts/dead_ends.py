"""Does every shot leave while something still happens, and does its pace go on over the cut? Reads a draft or a finished film, finds its cuts, and measures what moves by itself in each shot (the camera's own drift taken out).
    python dead_ends.py film.mp4 [sheet.jpg]
Prints per shot when its action runs; LOOK where the numbers cannot tell; MEND where it has been over for more than .35 s before the cut, or has not begun .5 s after it. The last shot may rest. Then every cut: how fast the whole picture changes (action, light and camera together) in the .6 s before and after it. MEND where a fast shot drops into one that is more than 6 times slower: it feels like a jolt, however good both shots are.
Needs ffmpeg, numpy, PIL. A slow bright film with faint action (steam, dust) can fall under the limit: look at the sheet before you believe it."""
import subprocess
import sys

import numpy as np

W = 160


def frames(path):
    q = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip().split(",")
    w, h = int(q[0]), int(q[1])
    a, b = q[2].split("/")
    H = int(round(W * h / w / 2)) * 2
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32), int(a) / int(b)


def own(a, b):
    """What changed between two pictures that a camera cannot have done: the picture's shift, growth, turn and change of light are fitted and taken out. Returns the mean of the strongest hundredth of what is left."""
    g = (a + b) / 2
    gy, gx = np.gradient(g)
    y, x = np.mgrid[-1:1:g.shape[0] * 1j, -1:1:g.shape[1] * 1j]
    A = np.stack([gx, gy, gx * x, gy * y, gx * y, gy * x, g, np.ones_like(g)], -1).reshape(-1, 8)
    d = (b - a).ravel()
    k = np.ones(len(d), bool)
    for _ in range(3):                                                                  # what moves by itself must not pull the fit
        s = np.linalg.lstsq(A[k], d[k], rcond=None)[0]
        r = np.abs(d - A @ s)
        k = r <= max(np.percentile(r, 85), 1e-3)
    r = r.reshape(g.shape)
    edge = 1 + .25 * np.hypot(gx, gy)                                                   # an edge leaves a little even when the fit is good
    r = r / edge
    r = (r[:-1, :-1] + r[1:, :-1] + r[:-1, 1:] + r[1:, 1:]) / 4
    return float(np.sort(r.ravel())[-r.size // 100:].mean())


def main(path, sheet=None):
    F, fps = frames(path)
    step = max(1, int(round(fps / 12)))
    raw = np.abs(np.diff(F, axis=0)).mean((1, 2))
    med = np.array([np.median(raw[max(0, i - 8):i + 9]) for i in range(len(raw))])
    cuts = [i + 1 for i in range(len(raw)) if raw[i] > 7 and raw[i] > 5 * med[i] + 2]
    ends = [0] + cuts + [len(F)]
    bad = 0
    for n, (a, b) in enumerate(zip(ends[:-1], ends[1:])):
        at = np.arange(a, b - step, step)
        if len(at) < 6:
            continue
        m = np.array([own(F[i], F[i + step]) for i in at])
        s = np.convolve(np.pad(m, 1, "edge"), np.ones(3) / 3, "valid")
        base, high = np.percentile(s, 5), np.percentile(s, 80)
        lim = max(base + .25 * (high - base), .9)
        on = np.flatnonzero(s > lim)
        clear = high > 2.2 * base                                                       # a burst against a quiet rest; otherwise it acts all the time, or hardly at all, and only an eye can tell
        first, last = (at[on[0]] - a) / fps, (b - at[on[-1]] - step) / fps
        say = []
        if not clear:
            top = at[int(s.argmax())]
            print(f"shot {n + 1}  {a / fps:5.1f} to {b / fps:5.1f} s   even from end to end (most at {(top - a) / fps:.1f} s): it acts all the time, or not at all. LOOK at its last half second")
            continue
        if first > .5 and n:
            say.append(f"nothing yet for {first:.1f} s: begin the action earlier")
        if last > .35 and n < len(ends) - 2:
            say.append(f"over for {last:.1f} s before the cut: leave earlier, or stretch the action (a shadow or a light that slides over the whole picture is taken for the camera: compare the last frame with the one half a second earlier by eye)")
        bad += bool(say)
        print(f"shot {n + 1}  {a / fps:5.1f} to {b / fps:5.1f} s   acts from {first:.1f} to {(b - a) / fps - last:.1f} of {(b - a) / fps:.1f}   " + ("MEND: " + "; ".join(say) if say else "ok"))
    for n, c in enumerate(cuts):
        h = int(.6 * fps)
        change = lambda i0, i1: float(np.median([np.abs(F[i + step] - F[i]).mean() * fps / step for i in range(i0, max(i1 - step, i0 + 1))]))
        a, b = change(max(ends[n], c - h), c), change(c, min(ends[n + 2], c + h))
        r = a / max(b, 1.)
        jolt = r > 6 and a > 40
        bad += jolt
        print(f"cut {n + 1}   at {c / fps:5.1f} s   the picture changes {a:.0f} before, {b:.0f} after   " + (f"MEND: {r:.0f} times slower at once: start the first shot in the middle of its movement and slower, or let the second go on with it" if jolt
              else f"LOOK: {r:.0f} times slower after it" if r > 3 and a > 40 else f"LOOK: {1 / r:.0f} times faster after it, right only if the action begins there on purpose" if r < 1 / 12 and b > 40 else "ok"))
    print("dead_ends:", "FAIL" if bad else "PASS")
    if sheet:
        from PIL import Image
        rows = [[F[min(max(a, b - 1 - int(q * fps)), b - 1)] for q in (1.25, 1., .75, .5, .25, 0)] for a, b in zip(ends[:-1], ends[1:])]
        Image.fromarray(np.concatenate([np.concatenate(r, 1) for r in rows]).astype(np.uint8)).save(sheet)
    return bad


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
