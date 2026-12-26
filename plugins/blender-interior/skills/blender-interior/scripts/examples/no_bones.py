"""Arms without bones, in grey: an elephant at the water. Its trunk reaches down, feels about, drinks, curls up into the mouth, pours, goes down again; ears that flap, a tail that swings, weight that moves over four pillars.
    python no_bones.py OUT          checks, strip.jpg, lift.jpg
    python no_bones.py OUT film     drink.mp4 as well (run it in the background)
What is general in it: act.muscle has four things to steer (where it leaves the body, where its end is, which way the end points, how long it is) and each gets its own clock. To lift, the END curls first, then it travels, the root comes last;
to go down the ROOT opens first and the end uncurls last. That order is what makes a trunk, a tentacle, a tongue or a grasping tail look like muscle and not like a bent pipe. The head and the body work with it: down to the water, up to pour.
Read off footage of real ones at a water hole: in the water about 6 s, lift 1.3 to 1.5 s, in the mouth 2 to 2.5 s, down again 1.2 s; ears flap out in .4 s and back in .5, 1 to 3 s apart, never together to the frame."""
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import act, grey, move

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
os.makedirs(OUT, exist_ok=True)
FPS = 24
c = move.Clock(12.5, FPS)
t, n = c.t, len(c.t)
X, Y, Z = np.eye(3)
v3 = lambda *q: np.stack([np.broadcast_to(np.asarray(k, float), (n,)) for k in q], 1)
REACH, WET, LIFT, POUR, LOWER, WET2 = .7, 1.75, 5.30, 6.65, 8.75, 10.6                       # the story of the tip


def go(*steps, start=0., over=.04, skew=.42):
    q = move.Track(start, lambda d: .5, skew=skew, over=over)
    for at, to, took in steps:
        q.go(to, begin=at, took=took)
    return q(t)


# ---- the body: five tons over four feet. The weight goes to one side, THEN the free foot is set anew; the way to the water and back to the mouth starts here, before the trunk
shift = go((.9, -.07, 1.3), (3.1, .08, 1.5), (4.9, .03, 1.), (7.3, -.09, 1.6), (9.8, .06, 1.4), over=.08) + .012 * move.unrest(t, 1, 1, .3)
rock = go((REACH - .25, .11, 1.2), (3.4, .07, 1.2), (LIFT - .3, -.10, 1.5), (LOWER - .2, .10, 1.4), over=.08) + .010 * move.unrest(t, 2, 1, .3)
breath = .5 - .5 * np.cos(2 * np.pi * (t / 4.7 + .04 * move.unrest(t, 3, 1, .2)))
HOME = np.array([(.95, .46), (.95, -.46), (-1.05, .48), (-1.05, -.48)])                     # front left, front right, back left, back right
foot = np.repeat(np.r_["1", HOME, np.zeros((4, 1))][None], n, 0)
load = np.ones((n, 4))
for k, at, took, dx, dy in ((0, 1.9, .85, .24, .02), (3, 4.15, .75, .20, -.02), (2, 8.3, .8, .16, .03)):
    w = np.clip((t - at) / took, 0, 1)
    foot[:, k] += (w * w * (3 - 2 * w))[:, None] * (dx, dy, 0) + (.11 * np.sin(np.pi * w) ** 1.5)[:, None] * Z
    load[(w > 0) & (w < 1), k] = 0
mean = foot[:, :, 0].mean(1) + rock
hang = np.stack([v3(mean + (.90 if k < 2 else -1.0), shift + HOME[k][1] * .88, 2.02 if k < 2 else 2.10) for k in range(4)], 1)      # where each leg hangs on the body
BONES = [(.92, .90)] * 2 + [(1.02, .88)] * 2
hang[..., 2] += move.tall(foot + .12 * Z, load, hang, [.988 * sum(b) for b in BONES], c.dt, still=.3)[:, None]       # pillars: it stands as tall as its legs allow, and sinks a little when they spread
base = hang.mean(1)
sho, hip = base + (.98, 0, .50), base + (-1.0, 0, .42)
mid = (sho + hip) / 2 + v3(0, 0, -.24 + .02 * breath)
knees = [np.array([act.elbow(hang[i, k], foot[i, k] + .12 * Z, *BONES[k], (-1. if k < 2 else 1., 0, 0)) for i in range(n)]) for k in range(4)]

# ---- the head: down with the reach, up to pour (this tips the water in), heavy: slow, and after the body
nod = go((REACH - .1, -15., 1.3), (3.2, -12., 1.0), (LIFT + .15, 4., 1.0), (POUR - .15, 20., 1.0), (7.9, 16., .8), (LOWER + .1, -12., 1.4), (11.3, -15., .9), start=-5.) + .8 * move.unrest(t, 4, 1, .5)
turn = go((1.1, -5., 1.4), (3.6, 3., 1.2), (LIFT, -4., 1.2), (7.2, -12., 1.3), (LOWER, 2., 1.5), (11., -4., 1.), start=3.) + .7 * move.unrest(t, 5, 1, .4)
R = np.stack([act.rot(Z, turn[i]) @ act.rot(-Y, nod[i]) for i in range(n)])
piv = sho + v3(.60, 0, .22 + .004 * nod)
on_head = lambda p: piv + R @ np.asarray(p, float)
root, mouth = on_head((.66, 0, -.16)), on_head((.44, -.03, -.76))

# ---- the trunk
pool = np.array([3.15, -.05, .03])
feel = v3(.09 * move.unrest(t, 6, 1, .9), .10 * move.unrest(t, 7, 1, .8), .015 * move.unrest(t, 8, 1, 1.4))                # in the water and in the air the tip never holds still: it feels
low = root + v3(.42 + .10 * np.sin(1.5 * t), .06 * np.sin(1.1 * t + 1), -2.12)                                     # where it hangs when it has nothing to do
down = lambda lead: go((REACH + lead, 1., WET - REACH), start=0.)
up = lambda lead, back: np.clip(go((LIFT + lead, 1., POUR - LIFT), (LOWER + back, 0., 1.35)), 0, 1.02)
a, b = down(0.), up(0., 0.)
tip = low + (pool - low) * a[:, None] + feel * (1 - .9 * np.clip(b, 0, 1))[:, None]
tip = tip + (mouth - tip) * b[:, None] + (4 * b * (1 - b))[:, None] * (.34, -.10, .05)                                     # it goes round: out and up, never straight through its own arm
b1 = up(-.16, .22)                                                                       # the way the end points: starts before the end travels, and on the way down it stays curled longest
aim = act.unit((v3(.35, 0, -1) * (1 - a)[:, None] + v3(.55, 0, -1) * a[:, None]) * (1 - b1)[:, None] + (R @ np.array([-1., .02, .45])) * b1[:, None] + (4 * np.clip(b1, 0, 1) * (1 - np.clip(b1, 0, 1)))[:, None] * (-.75, 0, -.55))
b2 = up(.20, -.16)                                                                       # the root: last up, first down
leave = act.unit((R @ np.array([.42, 0, -1.])) * (1 - b2)[:, None] + (R @ np.array([1., 0, -.50])) * b2[:, None])
fr = c.frames
trunk, miss = act.muscle(fr(root), fr(leave), fr(tip), fr(aim), (1.62, 2.75), curl=fr(.5 + .12 * b1), n=26)
long = np.linalg.norm(np.diff(trunk, axis=1), axis=2).sum(1)
sip = np.clip((t - WET - .2) / .3, 0, 1) * np.clip((LIFT - .1 - t) / .3, 0, 1) * np.maximum(np.sin(2 * np.pi * 1.1 * t + 2 * move.unrest(t, 9, 1, .4)), 0)       # the pull that draws water in runs up the trunk as a small swelling

# ---- ears: moved from the root, the rim late; each its own times. The tail hangs and is flicked
EAR = np.array([(0, .46, .55), (0, .32, .95), (0, .12, 1.14), (0, -.10, 1.18), (0, -.32, 1.02), (0, -.50, .72), (0, -.60, .36)])             # along the hinge: height, and how wide the ear is there
ears = []
for s, late in ((1, .07), (-1, 0.)):
    d = go((1.5 + late, 46, .42), (1.96 + late, 22, .6), (3.7 + 2 * late, 48, .5), (4.3 + late, 19, .7), (7.35 + late, 78, .40), (7.80 + late, 24, .5), (8.55 + late, 64, .42), (9.05, 18, .55), (11.2 - late, 52, .42), (11.7, 21, .6), start=22.) + 1.8 * move.unrest(t, 20 + s, 1, .5)
    hinge = np.stack([on_head((.10, s * .47, h)) for _, h, w in EAR], 1)
    ears.append(act.flap(fr(hinge), fr(R @ np.array([-.86, s * .30, -.42])), fr(R @ np.array([.10, s * 1., -.05])), EAR[:, 2], fr(d), rows=8, dt=1 / FPS, late=.11, soft=.30))
flick = move.trace(c, {0: 0, 1.2: 0, 1.55: .8, 2.0: -.25, 2.6: 0, 5.7: 0, 6.1: -.7, 6.5: .5, 7.2: 0, 9.6: 0, 9.95: .6, 10.4: -.5, 11: 0, 12.5: .1}, soft=6)
tail = move.chain(c, hip + (-.70, 0, .10), [.3] * 5, lambda i: act.unit(np.c_[np.full(5, -.16), (flick[i] + .1) * np.arange(1, 6) / 5, -np.ones(5)]), stiff=.09, air=2.5)

# ---------------------------------------------------------------- frames, checks
fr3 = {k: fr(q) for k, q in dict(sho=sho, hip=hip, mid=mid, piv=piv, R=R, tail=tail, root=root, mouth=mouth, breath=breath, sip=sip, foot=foot, load=load, hang=hang, tip=tip, turn=turn).items()}
kn = [fr(q) for q in knees]
N = len(trunk)
F = lambda s: int(round(s * FPS))
ok = lambda n_, good, x="": print(f"{n_}: {'ok' if good else 'MEND'} {x}")
in_mouth = np.linalg.norm(trunk[F(POUR) + 3:F(LOWER) - 2, -1] - fr3["mouth"][F(POUR) + 3:F(LOWER) - 2], axis=1)
ok("tip in the mouth while it pours", in_mouth.max() < .12, f"{in_mouth.max() * 100:.0f} cm off at most")
wet = trunk[F(WET) + 4:F(LIFT) - 2, -1, 2]
ok("tip in the water while it drinks", wet.max() < .08 and wet.min() > -.12, f"{wet.min() * 100:.0f} to {wet.max() * 100:.0f} cm")
ok("the trunk reaches everything it is sent to", miss.max() < .02, f"{miss.max() * 100:.0f} cm short at most; {long.min():.2f} to {long.max():.2f} m long")
ok("nothing in the ground", trunk[..., 2].min() > -.12, f"lowest {trunk[..., 2].min():.2f}")
bend = np.degrees(np.arccos(np.clip((act.unit(np.diff(trunk, axis=1))[:, 1:] * act.unit(np.diff(trunk, axis=1))[:, :-1]).sum(2), -1, 1)))
starts = [np.flatnonzero(x_ > .15)[0] / FPS for x_ in (np.degrees(np.arccos(np.clip((fr(aim)[F(LIFT) - 5:F(POUR)] * fr(aim)[F(LIFT) - 5]).sum(1), -1, 1))) / 90, np.linalg.norm(trunk[F(LIFT) - 5:F(POUR), -1] - trunk[F(LIFT) - 5, -1], axis=1) / 1.8, np.degrees(np.arccos(np.clip((fr(leave)[F(LIFT) - 5:F(POUR)] * fr(leave)[F(LIFT) - 5]).sum(1), -1, 1))) / 45)]
ok("to lift, the end turns first, then travels, the root last", starts[0] < starts[1] < starts[2], " ".join(f"{s:.2f}" for s in starts) + f" s; sharpest bend {bend.max():.0f} degrees between two of 25 stretches")
short = np.array([np.linalg.norm(fr3["hang"][:, k] - fr3["foot"][:, k] - .12 * Z, axis=1) - sum(BONES[k]) for k in range(4)]).T * (fr3["load"] > .5)
ok("standing legs reach their feet", short.max() < .01, f"{short.max() * 100:.1f} cm short")
tusk = [np.array([(1 - u) ** 2 * np.array([.48, s * .22, -.45]) + 2 * u * (1 - u) * np.array([.92, s * .36, -1.22]) + u * u * np.array([1.44, s * .25, -.92]) for u in np.linspace(0, 1, 10)]) for s in (1, -1)]
thick_ = np.interp(np.linspace(0, 1, 26), [0, .2, .55, 1], [.25, .19, .125, .075])
things = {f"tusk {k}": ([fr3["piv"] + np.einsum("nij,j->ni", fr3["R"], q) for q in tk], np.linspace(.085, .035, 10)) for k, tk in enumerate(tusk)}
things.update({f"front leg {k}": ([fr3["hang"][:, k], kn[k][:, 0], fr3["foot"][:, k] + .16 * Z], (.40, .27, .22)) for k in (0, 1)})
for name, (pts, rad) in things.items():                                                  # what goes round must never go through: every stretch of the trunk against every stretch of the thing
    gap = np.array([move.apart(trunk[:, u], trunk[:, u + 1], pts[v], pts[v + 1]) - .8 * (thick_[u] + rad[v + 1]) for u in range(3, 25) for v in range(len(pts) - 1)]).min(0)
    ok(f"trunk against {name}", gap.min() > 0, f"nearest {gap.min() * 100:.0f} cm at frame {gap.argmin()}")
P = dict(body=fr3["mid"], shoulders=fr3["sho"], head=fr3["piv"], brow=fr(on_head((.6, 0, .3))), trunk_mid=trunk[:, 13], trunk_tip=trunk[:, -1], ear_left=ears[0][:, 2, -1], ear_right=ears[1][:, 2, -1], tail=fr3["tail"][:, -1])
for name, i, j in (("reaches and drinks", 0, F(LIFT) - 6), ("lifts, pours", F(LIFT) - 6, F(LOWER)), ("goes down again", F(LOWER), N)):
    print(name, end=": ")
    move.audit({k: x_[i:j] for k, x_ in P.items()}, FPS, middle=("body",), first=i, passive=("tail",), grips={"trunk_tip": [(F(WET), F(LIFT)), (F(POUR), F(LOWER))]}, still=.2)

# ---------------------------------------------------------------- the picture
hits = [(WET - .05 + .55 * k + .1 * np.sin(5 * k), None, .8 - .05 * k) for k in range(7)] + [(10.45 + .5 * k, None, .8) for k in range(4)]
hits = [(s, trunk[min(F(s), N - 1), -1, :2], m) for s, _, m in hits]
drips = [s for s in np.arange(LIFT + .10, POUR + .3, .055) if s * 7.3 % 1 < .8]
hits += [(s + .75, trunk[F(s), -1, :2], .18) for s in drips[:8]]
TRI = [(q_, q_ + 1, q_ + 9, q_ + 8) for i in range(len(EAR) - 1) for q_ in range(8 * i, 8 * i + 7)]


def figure(i, coarse=1.):
    m, s_, h_, p, r_ = fr3["mid"][i], fr3["sho"][i], fr3["hip"][i], fr3["piv"][i], fr3["R"][i]
    k_ = lambda q_: int(q_ * coarse)
    G = [grey.ball((1.28, .82 + .02 * fr3["breath"][i], .88 + .02 * fr3["breath"][i]), m, k_(9000)), grey.ball((.72, .70, .90), s_ + (-.05, 0, -.30), k_(5000)), grey.ball((.76, .72, .80), h_ + (-.12, 0, -.14), k_(5000)),
         grey.tube(s_ + (0, 0, .30), m + (.1, 0, .66), .27, .28, k_(1800)), grey.tube(m + (.1, 0, .66), h_ + (-.1, 0, .42), .28, .24, k_(1800)), grey.tube(s_ + (.05, 0, -.10), p + r_ @ (-.05, 0, -.05), .64, .48, k_(4000))]
    H = [grey.ball((.54, .45, .56), (.18, 0, .05), k_(5000)), grey.ball((.35, .40, .30), (.32, 0, .36), k_(2000)), grey.ball((.25, .20, .38), (.42, .17, -.20), k_(1500)), grey.ball((.25, .20, .38), (.42, -.17, -.20), k_(1500)), grey.ball((.25, .16, .13), (.36, 0, -.64), k_(900), .62)]
    H += [grey.ball((.055, .04, .045), (.65, s * .335, .02), 150, .05) for s in (1, -1)] + [grey.hose(q_, .085, .035, 1.15, k_(900)) for q_ in tusk]
    G += [grey.place(h, r_, p) for h in H]
    thick = (2.6 / long[i]) ** .5 * np.interp(np.linspace(0, 1, 26), [0, .2, .55, 1], [.25, .19, .125, .075])
    run = np.exp(-((np.linspace(1, 0, 26) - (i / FPS * 1.1) % 1) / .12) ** 2) * fr3["sip"][i]
    G.append(grey.hose(trunk[i], thick * (1 + .10 * run), n=k_(6500)))
    for E in ears:
        G.append(grey.mesh(E[i].reshape(-1, 3), TRI, step=.020 / coarse ** .5, tone=.60, both=True))
    for k in range(4):
        r1, r2, r3 = (.40, .27, .22) if k < 2 else (.47, .29, .21)
        f_ = fr3["foot"][i, k]
        G += [grey.tube(fr3["hang"][i, k], kn[k][i, 0], r1, r2, k_(1800)), grey.tube(kn[k][i, 0], f_ + .16 * Z, r2 * .96, r3, k_(1500)), grey.tube(f_ + .17 * Z, f_, .245, .285, k_(800), .62, caps=False)]
    return G + [grey.hose(fr3["tail"][i], .085, .03, n=k_(900)), grey.tube(fr3["tail"][i][-1], fr3["tail"][i][-1] * 1.9 - fr3["tail"][i][-2] * .9, .07, .02, 250, .2)]


def world(i):
    s, G = i / FPS, [grey.water((pool[0] + .55, 0, .01), (1.75, 2.5), i / FPS, hits, step=.026)]
    for j, b_ in enumerate(drips):
        a_ = s - b_
        k = min(F(b_), N - 2)
        if a_ > 0:
            p = trunk[k, -1] + (trunk[k + 1, -1] - trunk[k, -1]) * FPS * a_ * .5 + (.03 * np.sin(7 * j), .03 * np.cos(5 * j), -4.905 * a_ * a_)
            if p[2] > .02:
                G.append(grey.ball(.020 + .012 * (j % 3 == 0), p, 40, 1.2))
    return G


def look(size=(480, 300), near=False):
    at = np.array([1.7, 0, 1.35]) if near else np.array([.75, 0, 1.55])
    az = np.radians(42)
    return grey.Look(at + (7.6 if near else 13.2) * np.array([np.sin(az), -np.cos(az), .09]), at, lens=52, size=size, ground=0.)


def sheet(frames, name, near=False, size=(480, 300)):
    cam = look(size, near)
    grey.strip([cam(figure(i, .5) + world(i), text=i) for i in frames], os.path.join(OUT, name), every=1, cols=5, width=size[0])


if "quick" in sys.argv:
    sys.exit()
sheet(range(0, N, 12), "strip.jpg")
sheet(range(F(LIFT) - 6, F(LIFT) - 6 + 40, 2), "lift.jpg", near=True)
if "film" in sys.argv:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "960x600", "-r", str(FPS), "-i", "-", "-pix_fmt", "yuv420p", "-crf", "18", os.path.join(OUT, "drink.mp4")], stdin=subprocess.PIPE)
    cam = look((960, 600))
    for i in range(N):
        p.stdin.write(np.asarray(cam(figure(i) + world(i)).convert("RGB")).tobytes())
    p.stdin.close()
    p.wait()
