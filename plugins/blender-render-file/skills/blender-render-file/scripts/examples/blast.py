"""Worked example: somebody gathers fire between the hands, throws it, and it hits. Body, gas, light, pieces, ground, lens: one clock, and every one of them answers the one before.
    python blast.py [out folder] [on]        numpy only: a grey film with the fire in it, a strip and the checks; it draws for 50 s, call it again with 'on' until it says the film is written.
What decides whether it looks real, in any style: 1 it begins while the fire is already growing; 2 the body coils round it, weight on the back foot, and goes a little deeper just before; 3 hips, chest, arms, in that order, front foot down before the hands arrive;
4 the throw costs something: it is pushed back; 5 the hit is light first, then ball, then smoke, then sound and wind; 6 the one who threw it has to live with it: shields the eyes, steps back, looks again."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import blaze, grey, move, person

SEC, FPS = 6.5, 24
OUT, FLY, FAR = 2.15, 15., 4.6                                                        # second it leaves the hands, its speed, where the rock stands
ROCK = np.array([FAR, .05, .0])


def act(tall=1.75, heads=8., c=None):
    c = c or move.Clock(SEC)
    p = person.Person(tall=tall, heads=heads, shoulders=1.12)
    t, k = c.t, p.k
    wob = lambda rate, much, seed, d=1: much * move.unrest(t, seed, d, rate).squeeze()
    tr = lambda notes, soft=6: move.trace(c, {-1.: list(notes.values())[0], **notes, SEC + 1: list(notes.values())[-1]}, begin=-1, soft=soft).squeeze()
    hit = OUT + (FAR - .95) / FLY
    # 1 feet: wide, the right one behind; the left steps in before the throw; two steps back when the wind arrives
    falls = {0: [(0, .20, .15, 6), (OUT - .10, .52, .13, 2), (hit + .62, .20, .19, 14)], 1: [(0, -.34, -.17, -48), (hit + .95, -.56, -.15, -44)]}
    falls = {s: [(a, x * k, y * k, h) for a, x, y, h in f] for s, f in falls.items()}
    G = person.feet(c, falls, p.foot, took=.34, step=.5 * k, lift=.05 * k)
    mid = .5 * (G["ankle"][0] + G["ankle"][1])
    along = G["ankle"][0][:, :2] - G["ankle"][1][:, :2]
    # 2 weight: back while it gathers, deeper just before, through to the front foot with the throw, thrown back, back once more by the wind, then up
    front = tr({0: .38, .45: .24, .85: .33, 1.3: .20, OUT - .46: .10, OUT - .22: .40, OUT + .02: .80, OUT + .22: .60, OUT + .5: .50, hit + .30: .44, hit + .62: .34, hit + 1.0: .46, 4.2: .50, 5.4: .47, 6.5: .5}, 7)
    sink = tr({0: .09, .5: .135, .95: .10, 1.35: .15, OUT - .36: .185, OUT - .02: .13, OUT + .2: .115, hit + .2: .10, hit + .5: .15, hit + 1.05: .13, 4.2: .07, 5.3: .035, 6.5: .03}, 6) * k
    grow = np.clip(t / OUT, 0, 1)
    shiver = np.clip((t - .5) / 1.2, 0, 1) * (t < OUT)
    P = np.c_[G["ankle"][1][:, :2] + along * move.spring(front, c.dt, 2.6, .75)[:, None], p.stand - .012 * k - move.spring(sink, c.dt, 2.8, .7) + .012 * k * np.sin(2 * np.pi * t / 1.9) * (t > 3.6) * .4]
    P = P + np.c_[wob(.6, .008, 1), wob(.6, .008, 2), 0 * t] * k
    # 3 turning: hips first, chest after them, head never leaves the target until the light forces it to
    hy = tr({0: -34, .9: -40, OUT - .40: -50, OUT - .20: -28, OUT: 8, OUT + .2: 14, OUT + .6: 4, hit + .6: -8, 4.: -10, 6.5: -6}, 8)
    cy = tr({0: -48, .45: -62, .9: -55, 1.35: -68, OUT - .32: -78, OUT - .12: -46, OUT + .06: 12, OUT + .24: 20, OUT + .6: 8, hit + .45: -20, hit + 1.: -26, 4.2: -14, 6.5: -8}, 9)
    lean = tr({0: 16, .9: 19, OUT - .34: 24, OUT + .04: 27, OUT + .22: 12, OUT + .45: 9, hit + .16: 7, hit + .42: -9, hit + .85: 8, 3.9: 16, 4.8: 7, 6.5: 4}, 8)
    breath = 1.6 * np.sin(2 * np.pi * t / (1.35 + .1 * t)) * np.clip((t - 3.4) / .5, 0, 1)
    Rh = person.turn(hy, .35 * lean + wob(.5, 1., 3), wob(.5, 1., 4))
    Rc = person.turn(cy + wob(.7, 1.2, 5), lean + breath + wob(.6, 1., 6), tr({0: -5, OUT - .3: -9, OUT + .1: 3, hit + .5: -5, 4.: 0, 6.5: 0}, 7))
    dy = tr({0: -12, .35: -22, .7: -8, .95: -3, OUT + .3: 0, hit + .06: 0, hit + .28: -38, hit + .9: -30, 3.55: -6, 3.9: 2, 5.: 5, 5.4: -4, 6.5: 0}, 9)
    dp = tr({0: 22, .35: 28, .7: 8, OUT - .3: 7, OUT: 10, OUT + .3: 3, hit + .06: 2, hit + .28: 24, hit + .9: 20, 3.55: 6, 3.9: -2, 5.: -7, 6.5: -3}, 9)
    Rd = person.turn(dy + wob(.7, 1.5, 7), dp + wob(.7, 1.5, 8), tr({0: 4, OUT: 0, hit + .3: 9, 3.6: 3, 6.5: 0}, 7))
    sh = P + p.trunk * .96 * Rc[:, :, 2]
    # 4 the fire between the hands, and the hands round it
    ap = person.ap
    pull = tr({0: 0, .5: .3, .95: -.1, 1.35: .35, OUT - .62: .2, OUT - .30: 1, OUT - .1: .6, 6.5: 0}, 7)[:, None]                   # it is drawn back once more before it goes
    by_hip = P + ap(Rh, np.array([.16, -.25, .16]) * k) + pull * ap(Rh, np.array([-.40, -.06, .07]) * k) + np.c_[wob(6., .006, 9, 3)] * shiver[:, None] * k
    ahead = sh + np.array([.56, .02, -.10]) * k
    go = np.clip((t - (OUT - .22)) / .22, 0, 1)[:, None]
    go = go ** 1.9 * (1.9 - .9 * go)
    ball = by_hip + (ahead - by_hip) * go
    r = .035 + .13 * grow ** 1.4
    apart = (.045 + r * 1.02)[:, None] * k
    churn = 1.1 * np.sin(2 * np.pi * (.42 * t + .10 * t * t)) * (1 - go[:, 0])                                              # the hands go round it, quicker and quicker: they hold it in
    gather = np.stack([.15 + .55 * np.sin(churn), .30 + .25 * np.cos(1.7 * churn), .94 + 0 * t], 1)
    gather /= np.linalg.norm(gather, axis=1, keepdims=True)
    over, under = ball + gather * apart, ball - gather * apart + np.array([-.02, 0, 0])
    flat0, flat1 = ball + np.array([-.10, .055, .02]) * k, ball + np.array([-.10, -.055, -.02]) * k
    W = {0: over + (flat0 - over) * go, 1: under + (flat1 - under) * go}
    after = tr({0: 0, OUT + .16: 0, OUT + .52: 1, 6.5: 1}, 8)[:, None]
    shield = tr({0: 0, hit + .06: 0, hit + .32: 1, hit + 1.0: .95, 3.75: .3, 4.2: 0, 6.5: 0}, 8)[:, None]
    hang = {s: sh + ap(Rc, np.array([.14, (1 - 2 * s) * .30, -.42]) * k) + np.c_[wob(.8, .02, 20 + s, 3)] * k for s in (0, 1)}
    face = sh + p.neck * Rc[:, :, 2] + ap(Rd, np.array([.24, .02, .13]) * k)
    low = sh + ap(Rc, np.array([.22, -.24, -.20]) * k)
    for s, other in ((0, face), (1, low)):
        W[s] = W[s] + (hang[s] - W[s]) * after
        W[s] = W[s] + (other - W[s]) * shield * (1. if s == 0 else .6)
    W = {s: move.shift(move.spring(W[s], c.dt, 6.5, .72), c.dt, -.035) for s in W}
    to = {s: ball - W[s] for s in W}
    ahead_ = np.array([1., 0, .25])
    palm = {s: person._u(to[s]) * (1 - go) + ahead_ * go * (1 - after) + after * (1 - shield) * -ap(Rc, np.array([0, (1 - 2 * s) * 1., 0])) + shield * ap(Rd, np.array([.9, .1, .3])) for s in W}
    curl = {s: .30 - .22 * go[:, 0] * (1 - after[:, 0]) + .12 * after[:, 0] for s in W}
    pose = lambda Q: p.solve(Q, Rh, Rc, Rd, G["ankle"], G["ball"], G["way"], W, palm=palm, curl=curl, out=.10, knees=.12)
    P = person.within(c, P, pose)
    J = pose(P)
    ball = .5 * (J["wrist0"] + J["wrist1"]) + (ball - .5 * (W[0] + W[1]))                    # where the hands really are
    return c, p, J, dict(G=G, ball=ball, r=r * k, hit=hit)


def fire(c, S, step=.075, sub=2, seed=2):
    """The gas, fed by the hands, then by its own flight, then by the hit. Returns fields for every film frame (half precision), and the gas (its box)."""
    g = blaze.Gas((-.9, -1.25, 0), (FAR + 1.5, 1.25, 3.7), step, rise=9, ground=0., curl=.4, cools=1.7, fades=.22, seed=seed)
    n, F = int(SEC * FPS), []
    B = c.frames(S["ball"])
    for i in range(n):
        for q in range(sub):
            t = (i + q / sub) / FPS
            h, swell = 1 / FPS / sub, 0.
            j = min(int(t * FPS + .5), n - 1)
            if t < OUT:
                r = float(np.interp(t, c.t, S["r"]))
                b = [np.interp(t, c.t, S["ball"][:, u]) for u in range(3)]
                v = (B[min(j + 1, n - 1)] - B[max(j - 1, 0)]) * FPS / 2
                g.hold(b, max(r, step * .9), v, .8 + .45 * t / OUT, .12, h=1 / FPS / sub * 14, licks=1.6 + 2 * (t > OUT - .3), spin=1.5 + 2 * t / OUT)
            elif t < S["hit"]:
                a = B[int(OUT * FPS)] + np.array([.1, 0, 0])
                for u in np.linspace(0, 1, 4):
                    g.hold(a + (ROCK + (-.5, 0, 1.0) - a) * np.clip((t - OUT + u * h) / (S["hit"] - OUT), 0, 1), .19, (.8 * FLY, 0, 0), 1.25, .3, h=.2, licks=.7)
            elif t < S["hit"] + .11:
                g.feed(ROCK + (-.25, 0, .9), .30 + 2. * (t - S["hit"]), 1.4, 1., push=(-3, 0, 2.), burst=10, rough=.75, h=.9)
                swell = 9.
            g.go(h, swell=swell)
        F.append(g.F.astype(np.float16))
    return np.array(F), g


if __name__ == "__main__":
    out = next((a for a in sys.argv[1:] if a != "on"), ".")
    os.makedirs(out, exist_ok=True)
    c, p, J, S = act()
    fps, k, hit = FPS, p.k, S["hit"]
    fr = {q: c.frames(J[q]) for q in ("chest", "nose", "wrist0", "wrist1", "knee0", "knee1")}
    planted = person.planted(c, J, S["G"])
    move.audit(fr, fps, middle=("chest",), planted=planted)
    move.big_act(.5 * (fr["wrist0"] + fr["wrist1"]), c.frames(J["pelvis"]), OUT * fps, fps, "the throw", windup=2.2)
    print("blast: short reach", {q: "%.0f mm" % (1000 * v.max()) for q, v in J["short"].items() if v.max() > .004} or "none")
    if "check" in sys.argv:
        sys.exit()
    keep = os.path.join(out, "gas.npy")
    if "on" in sys.argv and os.path.exists(keep):
        F, low, step = np.load(keep, mmap_mode="r"), np.array([-.9, -1.25, 0.]), .075
    else:
        F, g = fire(c, S)
        np.save(keep, F)
        low, step = g.low, g.step
    v, f, w, rest = p.skin()
    V = p.dress(person.frames(c, J), v, f, w, rest)
    D = blaze.throw(ROCK + (-.3, 0, .8), 90, 8.5, SEC, fps, away=(-.7, 0, .8), wide=62, size=(.012, .11), seed=5)
    r = np.random.default_rng(1)
    X = r.normal(size=(26000, 3))
    X /= np.linalg.norm(X, axis=1, keepdims=True)
    lump = 1 + .16 * np.sin(X @ r.normal(size=3) * 3 + 1) + .10 * np.sin(X @ r.normal(size=3) * 6)
    rock = (X * lump[:, None] * (.52, .60, .85) + ROCK + (.25, 0, .55), X, np.full(len(X), .55))
    i0 = int(np.ceil(hit * fps))
    t = np.arange(len(V)) / fps
    eye0 = np.array([1.9, -6.0, 1.25])
    jolt = blaze.shake(t, [(hit, ROCK, 1.6)], eye0)
    drift = np.c_[np.interp(t, [0, OUT, 3.2, SEC], [-.25, 0, .35, .2]), 0 * t, 0 * t]
    drift = move.operator(drift, fps, f=1.1)

    def draw(i):
        aim = np.array([1.95, 0, 1.12]) + drift[i]
        eye = eye0 + .55 * drift[i]
        d = aim - eye
        aim = aim + np.array([np.radians(jolt[i, 0]) * np.linalg.norm(d), 0, np.radians(jolt[i, 1]) * np.linalg.norm(d)])
        L = grey.Look(eye, aim, lens=30, size=(960, 540), ground=0., back=.5, light=(-.4, -.7, .8))
        shapes = [grey.mesh(V[i], f, step=.0075), rock]
        if i >= i0:
            m = i - i0
            shapes += [grey.place(grey.ball(1., n=60, tone=.6), D["R"][m, q] * D["size"][q] * .5, D["P"][m, q]) for q in range(len(D["size"]))]
        im = L(shapes)
        b = max(0., 1 - (i - i0) / 2) if i >= i0 else 0.
        return blaze.over(im, L, np.asarray(F[i], np.float32), low, step, night=.34, flash=b)
    pics = grey.film(draw, len(V), os.path.join(out, "frames"), os.path.join(out, "blast.mp4"), fresh="on" not in sys.argv, secs=45 if "on" in sys.argv else 5)
    if pics:
        grey.strip(pics, os.path.join(out, "strip.jpg"), every=5, cols=8, width=300)
