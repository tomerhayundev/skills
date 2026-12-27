"""Worked example: somebody runs into birds that are feeding, and they burst up. Two characters that answer each other: the runner is the cause, the flock the effect, and the flock changes what the runner does.
    python flock.py [out folder] [on]        numpy only, a grey film; it works and draws for 50 s, call it again with 'on' until it says the film is written.
Read it for the ORDER: the runner's way -> where the birds stand (never evenly) -> who notices and when each goes (group.alarm) -> how they fly (birds.Flock) -> then back to the runner: slows down because the birds are up, looks where they are
-> clothes last -> a lens that knows where the picture will be. Another ask (a dog and gulls, a car and crows, a gust and leaves) keeps the order and changes the two parts."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import birds, grey, group, move, person, wear

SEC, FPS = 5., 24
c = move.Clock(SEC, FPS)
t = c.t


def runner():
    pace = move.trace(c, {0.: 2.7, 1.2: 2.9, 1.9: 2.5, 2.8: 1.2, 3.7: .75, 5.2: .55}, soft=6.)
    x = np.cumsum(pace) * c.dt - 4.6
    return np.stack([x, .10 * np.sin(x * .8)], 1)


def flock(way, n=38, seed=4):
    r = np.random.default_rng(seed)
    keep = []
    for q in np.concatenate([r.normal(0, 1, (300, 2)) * (.9, .65) + (-.7, -.1), r.normal(0, 1, (300, 2)) * (.8, .6) + (1.5, .5)])[r.permutation(600)]:      # two loose heaps that touch, and some on their own
        if all(np.hypot(*(q - k)) > .30 for k in keep) and len(keep) < n:
            keep.append(q)
    P = np.array(keep)
    at = lambda s: way[min(max(int(s / c.dt), 0), len(way) - 1)]
    saw, go = group.alarm(P, at, SEC, near=2.1, sees=5., copies=1.1, slow=.07, bold=.28, seed=seed)
    return birds.Flock(P, go, SEC, FPS, kind="pigeon", away=at, notices=saw, wheel=4.5, height=(2.6, 4.6), speed=.55, seed=seed)


def hair(p, J, JF):
    """A cap of hair and a tail of it: the tail hangs on the back of the head and is the last thing to know that the head went up, turned or stopped."""
    q = p.head / .226
    up = J["crown"] - J["head"]
    up /= np.linalg.norm(up, axis=1, keepdims=True)
    side = J["side"]["head"]
    side = side - up * (side * up).sum(1, keepdims=True)
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    fw = np.cross(side, up)
    fw *= np.sign((fw * np.r_[np.diff(J["head"], axis=0), [[1, 0, 0]]]).sum(1).mean())
    root = J["head"] + q * (.105 * up - .090 * fw)
    m = np.hanning(int(.6 / c.dt) | 1)
    even = np.stack([np.convolve(np.pad(J["head"][:, k], len(m) // 2, "reflect", reflect_type="odd"), m / m.sum(), "valid") for k in range(3)], 1)      # the way without its shaking: hair lags behind the shaking, not behind the journey
    blown = np.clip(np.linalg.norm(np.gradient(even, c.dt, axis=0), axis=1) / 3, 0, 1)[:, None]
    X = [root]
    for k in range(1, 5):                                                                # each piece follows the one before it a little later, falls, and leans back in its own wind
        want = X[-1] + q * .055 * ((.30 + .55 * blown) * -fw + np.array([0, 0, -1.]))
        x = even + move.spring(want - even, c.dt, 3.6 - .4 * k, .4)
        x = X[-1] + q * .062 * (x - X[-1]) / np.linalg.norm(x - X[-1], axis=1, keepdims=True)      # it swings, it does not stretch
        X.append(x)
    f = lambda x: x[::c.sub][:int(SEC * FPS)]
    return dict(cap=f(J["head"] + q * (.108 * up - .016 * fw)), axes=f(np.stack([fw, side, up], 2)), tail=f(np.stack(X, 1)), q=q)


def make(out):
    way = runner()
    B = flock(way)
    go = np.sort(B.goes[np.isfinite(B.goes)])
    print(f"flock: first leaves at {go[0]:.2f} s, half are up at {np.median(go):.2f}, last {go[-1]:.2f};", "MEND " + "; ".join(B.check()) if B.check() else "ok")
    p = person.Person(tall=1.12, heads=5.7)
    up = float(np.quantile(go, .4))
    mid = B.P.mean(1)                                                                    # where the birds are, seen from the runner: the head follows them, late and not all the way
    head = np.c_[way[::c.sub][:len(mid)], np.full(len(mid), 1.0)]
    d = mid - head
    yaw = np.degrees(np.arctan2(d[:, 1], np.maximum(d[:, 0], .6)))
    tilt = -np.degrees(np.arctan2(d[:, 2], np.maximum(np.hypot(d[:, 0], d[:, 1]), 1.2)))
    s = np.arange(len(mid)) / FPS
    k = np.clip((s - up - .15) / .5, 0, 1)
    goal = np.stack([np.clip(yaw, -55, 55) * .8 * k, 6 * (1 - k) + np.clip(tilt, -42, 10) * .85 * k], 1)
    look = move.spring(np.stack([np.interp(t, s, goal[:, q]) for q in (0, 1)], 1), c.dt, 1.6, .8)
    J, G = person.go(c, p, way, mood=.9, look=look, seed=2)
    JF = person.frames(c, J)
    print("runner:", end=" ")
    move.audit({q: JF[q] for q in ("pelvis", "head", "wrist0", "wrist1")}, FPS, middle=("pelvis",))
    O = wear.clothe(p, JF, [dict(kind="trousers", legs=1.05, slack=.08), dict(kind="top", sleeves=.6, down=.05, slack=.08)], FPS, quick=True)
    np.savez(os.path.join(out, "runner.npz"), f=O["body"][1], V=O["body"][2].astype(np.float32), **hair(p, J, JF), **{q + e: x for q in ("trousers", "top") for e, x in (("_f", O[q][1]), ("_P", O[q][2].astype(np.float32)))})


def main():
    out = next((a for a in sys.argv[1:] if a != "on"), ".")
    os.makedirs(out, exist_ok=True)
    keep = os.path.join(out, "runner.npz")
    if "on" not in sys.argv or not os.path.exists(keep):
        make(out)
        if "on" not in sys.argv:
            for f in os.listdir(os.path.join(out, "frames")) if os.path.isdir(os.path.join(out, "frames")) else ():
                os.remove(os.path.join(out, "frames", f))
        return print("flock: ready to draw, call it again with 'on'")
    D = dict(np.load(keep))
    B = flock(runner())
    s = np.arange(len(B.P)) / FPS
    cx = move.spring(np.interp(s, [0, 1.6, 3., SEC], [-1.5, -.3, .4, .7]), 1 / FPS, .8, .9)
    cz = move.spring(np.interp(s, [0, .8, 1.7, SEC], [.66, .95, 1.75, 1.95]), 1 / FPS, 1.1, .85)
    w = move.unrest(s, 5, 3, .5)

    def draw(i):
        aim = np.array([cx[i], 0, cz[i]]) + .015 * w[i]
        eye = np.array([cx[i] * .55 + .9, -6.3, .80]) + .01 * w[i]
        L = grey.Look(eye, aim, lens=27, size=(960, 540), ground=0.)
        V = D["V"][i]
        G = [grey.mesh(V, D["f"], .0055, .66)]
        G += [grey.hollow(grey.mesh(D[q + "_P"][i], D[q + "_f"], .006, tone)) for q, tone in (("trousers", .45), ("top", .88))]
        G += [grey.place(grey.ball((.099 * D["q"], .081 * D["q"], .082 * D["q"]), (0, 0, 0), 5000, .30), D["axes"][i], D["cap"][i]), grey.hose(D["tail"][i], .021 * D["q"], .006 * D["q"], .30)]
        return L(G + B.shapes(i, eye, lens=27))
    pics = grey.film(draw, len(B.P), os.path.join(out, "frames"), os.path.join(out, "flock.mp4"), secs=45)
    if pics:
        grey.strip(pics, os.path.join(out, "strip.jpg"), every=5, cols=6, width=400)


main()
