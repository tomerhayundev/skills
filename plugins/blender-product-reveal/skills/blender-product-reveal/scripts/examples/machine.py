"""A machine that works, in grey, from the kit alone: an excavator bites, curls, lifts and swings at once, dumps, comes back. Movement stage only.
    python machine.py out_folder [film]      -> strip.jpg, dig.jpg, dig.mp4, the checks in the terminal
Read it for the ORDER: what the tool does to the stuff -> handles that a driver has (reach, height, bucket, swing), moved by motors (ramp=, steady in between) and overlapping -> the joints solved from them -> the cylinders and the small linkage
solved last from their pins, never moved -> the frame that answers the load -> the stuff itself -> picture -> checks. Nothing here eases in and out over its whole way: that is what makes a machine look like a toy."""
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image  # noqa: E402

from kit import act, grey, move  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
FPS, UP = 24, np.array([0, 0, 1.])
c = move.Clock(14.5, FPS)
t, n = c.t, len(c.t)
BOOM, STICK, TIP = 5.7, 2.9, 1.45                                                         # metres, a digger of twenty tons: boom foot to stick pin, stick pin to bucket pin, bucket pin to teeth
FOOT = np.array([.25, 0, 1.95])                                                          # where the boom hangs on the house

# ---- the handles. Reach and height of the bucket's pin, the way the teeth point (degrees: 0 ahead, -90 down, -180 back to the machine), the swing
rz = move.Track((7.9, 1.75), skew=.5)
for b, k, v in ((.35, .9, (7.95, 1.02)), (1.15, 1.7, (6.5, .80)), (2.7, 1.55, (5.05, 1.02)), (4.0, 2.1, (5.0, 3.55)), (5.5, 1.5, (6.3, 3.95)), (7.75, 1.3, (6.7, 3.3)), (8.5, 2.2, (7.7, 1.55)), (10.75, .9, (7.8, .98)), (11.6, 2.4, (6.0, .82))):
    rz.go(v, begin=b, took=k, ramp=.32)                                                  # the next lever is pulled before the last one is back: only so it is one driver and not a lesson
bk = move.Track(-62., skew=.5)
for b, k, v in ((1.5, 1.3, -92.), (2.75, 1.35, -188.), (4.05, .7, -204.), (6.65, .95, -76.), (7.72, .22, -92.), (8.0, .22, -72.), (9.2, 1.2, -60.), (12.1, 1.6, -96.)):      # the two short ones: it shakes out what sticks
    bk.go(v, begin=b, took=k, ramp=.18)
sw = move.Track(4., skew=.5)
sw.go(-72., begin=4.35, took=2.75, ramp=.8)                                              # the swing starts when the bucket is clear of the ground, and is slow to stop: twenty tons turn with it
sw.go(-3., begin=8.05, took=2.75, ramp=.8)
rz, bk, yaw = rz(t), bk(t), sw(t)

# ---- the load: in the ground, in the bucket, gone
depth = -(rz[:, 1] + TIP * np.sin(np.radians(bk)))                                         # how deep the teeth are
inside = (depth > 0) & (np.abs(np.gradient(yaw, c.dt)) < 2)
vr = np.gradient(rz[:, 0], c.dt)
bite = move.spring((np.clip(depth, 0, .7) * np.clip(-vr, 0, 1.2))[:, None], c.dt, 2.5, .7)[:, 0]                # what the ground answers
fill = np.clip(np.cumsum(np.clip(depth, 0, 1) * np.clip(-vr, 0, 2) * c.dt * (t < 5)) / .55, 0, 1)
out = np.clip((-bk - 172) / -46., 0, 1) * (t > 6.4) * (t < 10)                       # it slides out as the bucket opens
gone = np.maximum.accumulate(np.where(t < 10, out, 1.))
load = fill * (1 - gone)

# ---- the frame answers: pulled down in front while it digs, the tracks lift a little, it nods when the load leaves, leans against the start and the stop of the swing, and it hums
d_ = lambda x: np.gradient(x, c.dt)
nod = move.follow(c, bite, 2.6, .04, 1.5, .28) + move.follow(c, load * (rz[:, 0] - 3) / 3, .55, .03, 1.3, .25) + move.follow(c, d_(d_(rz[:, 1])), .16, .02, 1.6, .22)
roll = move.follow(c, d_(d_(yaw)), .010, .04, 1.1, .22)
hum = move.unrest(t, 3, 3, 4.5) * np.array([.0020, .0020, .0035]) * (1 + 1.5 * np.clip(bite, 0, 1))[:, None]

# ---- the joints from the handles, in the plane of the boom (x ahead, z up), then turned by the house
pin = np.c_[rz[:, 0], 0 * t, rz[:, 1]]
top = np.array([act.elbow(FOOT, p, BOOM, STICK, UP)[0] for p in pin])                       # stick pin: the knee of the arm, always upwards
reach = np.array([np.linalg.norm(p - FOOT) for p in pin])
kr = np.radians(bk)
way = np.c_[np.cos(kr), 0 * t, np.sin(kr)]                                                # bucket: from its pin to its teeth
nrm = np.c_[-np.sin(kr), 0 * t, np.cos(kr)]                                               # and out of its back
unit = lambda v: v / np.linalg.norm(v, axis=-1, keepdims=True)
bd, sd = unit(top - FOOT), unit(pin - top)
bn = np.c_[-bd[:, 2], 0 * t, bd[:, 0]]                                                    # above the boom
sn = np.c_[-sd[:, 2], 0 * t, sd[:, 0]]                                                    # ahead of the stick
bend = FOOT + bd * 2.7 + bn * .95                                                        # the boom is not straight: its knee
tail = top - sd * .75 + sn * .10                                                          # the stick goes on behind its pin: there its cylinder pushes
house_pin = np.tile(FOOT + (.55, 0, -.62), (n, 1))
boom_pin = FOOT + bd * 2.35 + bn * .42
stick_pin = FOOT + bd * 2.5 + bn * 1.30
buck_pin = top + sd * .45 + sn * .42
rock = pin - sd * .42 + sn * .06                                                          # the small linkage: a rocker on the stick, a link to the bucket's ear; two bars, solved from their lengths
ear = pin - way * .10 + nrm * .42
ROCK, LINK = .62, .60
knee = np.array([act.elbow(rock[i], ear[i], ROCK, LINK, sn[i] - .2 * sd[i])[0] for i in range(n)])
P = dict(foot=np.tile(FOOT, (n, 1)), bend=bend, top=top, tail=tail, pin=pin, teeth=pin + way * TIP, house_pin=house_pin, boom_pin=boom_pin, stick_pin=stick_pin, buck_pin=buck_pin, rock=rock, knee=knee, ear=ear, heel=pin + way * .55 + nrm * -.02,
         back=pin + way * .62 + nrm * .62, cab=np.tile((.9, .75, 2.75), (n, 1)), weight=np.tile((-2.3, 0, 1.7), (n, 1)))
base = np.array([1.0, 0, .55])                                                            # it tips about the front of its tracks
cy, sy = np.cos(np.radians(yaw)), np.sin(np.radians(yaw))


def world(q):
    """From the house's own directions into the scene: tipped by the load, turned by the swing."""
    q = np.asarray(q, float)
    a, b = np.radians(nod), np.radians(roll)
    x, y, z = (q[..., k].copy() for k in range(3))
    x, z = x + a * (z - base[2]), z - a * (x - base[0])                                    # a nod is under a degree or two: small angles are enough
    y, z = y - b * (z - base[2]), z + b * y
    return np.stack([x * cy - y * sy, x * sy + y * cy, z], -1) + hum


W = {k: world(v) for k, v in P.items()}

# ---- what is moved: it lies in the bucket, slides out over the teeth, falls, and lies on the heap
r = np.random.default_rng(2)
K = 260
leave = np.sort(np.interp(r.uniform(.02, .98, K), *np.unique(np.c_[np.maximum.accumulate(gone + np.arange(n) * 1e-9), t], axis=0).T))
seat = np.c_[r.uniform(.15, 1.25, K), r.uniform(-.5, .5, K), -r.uniform(.05, .55, K)]
size = .03 + .09 * r.uniform(0, 1, K) ** 2.5
side = np.stack([-sy, cy, 0 * t], 1)
at0 = np.array([[np.interp(q, t, (W["pin"] + (W["teeth"] - W["pin"]) * .9)[:, k]) for k in range(3)] for q in leave]) + np.stack([np.interp(leave, t, side[:, k]) for k in range(3)], 1) * seat[:, 1:2] + r.normal(0, .10, (K, 3)) * (1, 1, .6)
v0 = np.stack([np.interp(leave, t, np.gradient(W["teeth"][:, k], c.dt)) for k in range(3)], 1) * .5 + r.normal(0, .25, (K, 3))
mid = at0[:, :2].mean(0)
heap = lambda xy, m: np.maximum(0, .95 * m ** (1 / 3) - .62 * np.linalg.norm(xy - mid, axis=-1))    # it lies at 32 degrees and grows with the third root of what is in it
rest = np.zeros((K, 3))
for k in range(K):
    xy = at0[k, :2] + v0[k, :2] * .75
    z = heap(xy, (k + 1) / K)
    rest[k] = (*xy, z)
fall = (v0[:, 2] + np.sqrt(np.maximum(v0[:, 2] ** 2 + 2 * 9.81 * (at0[:, 2] - rest[:, 2]), 0))) / 9.81
X = {k: c.frames(v) for k, v in W.items()}
S = {k: c.frames(v[:, None])[:, 0] for k, v in dict(yaw=yaw, load=load, gone=gone, depth=depth, t=t, bite=bite).items()}
N = len(X["pin"])
sidef = c.frames(side)


def picture(i, size_=(480, 300), eye=(5.5, -17.5, 3.6), aim=(3.0, 0, 2.2), lens=42):
    g, s, T = (lambda k: X[k][i]), sidef[i], S["t"][i]
    o = lambda a, b, ra, rb=None, m=600, tn=.75: grey.tube(a, b, ra, rb, m, tn)
    G = []
    for y in (-1.15, 1.15):                                                              # the tracks stand on the ground and do not turn with the house
        G += [grey.box((3.9, .55, .55), (0, y, .42), .06, .38), o((-1.95, y - .25, .42), (-1.95, y + .25, .42), .36, None, 300, .3), o((1.95, y - .25, .42), (1.95, y + .25, .42), .36, None, 300, .3)]
    G.append(o((0, 0, .7), (0, 0, 1.0), .75, None, 500, .35))
    a, b = np.radians(S["yaw"][i]), X["cab"][i]
    R = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1.]])
    lift = X["weight"][i] - R @ np.array([-2.3, 0, 1.7])
    lean = X["cab"][i] - R @ np.array([.9, .75, 2.75])
    G += [grey.place(grey.box((2.6, 2.4, 1.15), (0, 0, 0), .07, .62), R, R @ np.array([-1.5, 0, 1.65]) + .7 * lift + .3 * lean), grey.place(grey.box((1.0, 2.5, 1.25), (0, 0, 0), .07, .42), R, R @ np.array([-2.75, 0, 1.68]) + lift),
          grey.place(grey.box((1.75, 1.0, 1.75), (0, 0, 0), .07, .85), R, R @ np.array([.45, .78, 2.05]) + lean), grey.place(grey.box((1.0, 1.3, .7), (0, 0, 0), .07, .55), R, R @ np.array([.3, -.5, 1.4]) + lean)]
    G += [o(g("foot"), g("bend"), .26, .36, 1500, .78), o(g("bend"), g("top"), .36, .20, 1700, .78), o(g("tail"), g("top"), .16, .27, 400, .70), o(g("top"), g("pin"), .27, .15, 1300, .70)]
    for a_, b_, part in (("house_pin", "boom_pin", .55), ("stick_pin", "tail", .6), ("buck_pin", "knee", .6)):      # a cylinder: a thick sleeve of fixed length, a thin rod for the rest
        u = act.unit(g(b_) - g(a_))
        L0 = CYL[(a_, b_)] * part
        for q in ((-.32, .32) if a_ == "house_pin" else (0,)):
            G += [o(g(a_) + q * s, g(a_) + u * L0 + q * s, .095, None, 400, .45), o(g(a_) + u * L0 + q * s, g(b_) + q * s, .05, None, 260, .95)]
    G += [o(g("rock"), g("knee"), .06, None, 160, .4), o(g("knee"), g("ear"), .06, None, 160, .4)]
    pn, th, hl, bkp = g("pin"), g("teeth"), g("heel"), g("back")
    for q in np.linspace(-.55, .55, 7):                                                    # the bucket: a bent plate, drawn as ribs
        G += [o(pn + q * s, bkp + q * s, .10, .10, 160, .5), o(g("ear") + .4 * q * s, bkp + .4 * q * s, .07, .09, 90, .45), o(g("ear") + .4 * q * s, pn + .4 * q * s, .07, .09, 90, .45), o(bkp + q * s, .35 * bkp + .65 * th + (bkp - hl) * .42 + q * s, .10, .09, 160, .5), o(.35 * bkp + .65 * th + (bkp - hl) * .42 + q * s, th + q * s, .09, .035, 160, .5)]
    if S["load"][i] > .03:
        m = (.5 * hl + .3 * th + .2 * bkp)
        G.append(grey.tube(m - .42 * s, m + .42 * s, .16 + .34 * S["load"][i] ** .5, None, 900, .22))
    fallen = T > leave
    for k in np.nonzero(fallen)[0]:
        w = min(T - leave[k], fall[k])
        p = at0[k] + v0[k] * w - .5 * 9.81 * w * w * UP
        G.append(grey.ball(size[k], (p if w < fall[k] else rest[k]) + size[k] * .4 * UP, 26, .24))
    m = float(np.mean(T > leave + fall))
    if m > .02:
        h = .95 * m ** (1 / 3)
        q = np.sqrt(np.random.default_rng(1).uniform(0, 1, 2600)) * h / .62
        w = np.random.default_rng(3).uniform(0, 2 * np.pi, 2600)
        pts = np.c_[mid[0] + q * np.cos(w), mid[1] + q * np.sin(w), h - .62 * q]
        G.append((pts, np.c_[np.cos(w) * .53, np.sin(w) * .53, 0 * w + .85], np.full(len(q), .26)))
    return grey.Look(eye, aim, lens=lens, size=size_, ground=0.)(G, text=str(i))


CYL = {k: float(np.linalg.norm(X[k[0]] - X[k[1]], axis=1).min()) for k in (("house_pin", "boom_pin"), ("stick_pin", "tail"), ("buck_pin", "knee"))}


def sheet(which, name, cols=5, **k):
    M = Image.new("RGB", (cols * 480, -(-len(which) // cols) * 300))
    for q, i in enumerate(which):
        M.paste(picture(i, **k).convert("RGB"), (q % cols * 480, q // cols * 300))
    M.save(os.path.join(OUT, name), quality=88)


os.makedirs(OUT, exist_ok=True)
ln = lambda a, b: np.linalg.norm(X[a] - X[b], axis=1)
print("the arm reaches its handle:", "ok" if (reach < BOOM + STICK - .05).all() else "MEND")
for (a, b), lo in CYL.items():
    hi = ln(a, b).max()
    print(f"  cylinder {a} to {b}: {lo:.2f} to {hi:.2f} m", "ok" if hi < 1.75 * lo else "MEND: no cylinder gets longer than about 1.75 times itself")
print("the linkage keeps its bars:", "ok" if max(np.abs(ln("rock", "knee") - ROCK).max(), np.abs(ln("knee", "ear") - LINK).max()) < .02 else f"MEND {max(np.abs(ln('rock', 'knee') - ROCK).max(), np.abs(ln('knee', 'ear') - LINK).max()):.2f} m")
turning = np.abs(np.gradient(S["yaw"], 1 / FPS)) > 2
print("no swing while the teeth are in the ground:", "ok" if not (turning & (S["depth"] > .05)).any() else f"MEND frames {np.nonzero(turning & (S['depth'] > .05))[0][[0, -1]]}")
print(f"teeth {S['depth'].max():.2f} m deep at most, {np.abs(np.gradient(S['yaw'], 1 / FPS)).max():.0f} degrees a second at the quickest swing, tips by {np.degrees(np.radians(nod)).max():.1f} degrees")
move.audit({k: X[k] for k in ("top", "pin", "teeth", "knee", "weight", "cab")}, FPS, alive=False)
sheet(range(0, N, 14), "strip.jpg")
sheet(range(26, 26 + 75, 3), "dig.jpg", eye=(5.5, -9.5, 1.7), aim=(5.9, 0, 1.1), lens=40)
if "film" in sys.argv:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "960x600", "-r", str(FPS), "-i", "-", "-pix_fmt", "yuv420p", "-crf", "18", os.path.join(OUT, "dig.mp4")], stdin=subprocess.PIPE)
    for i in range(N):
        p.stdin.write(picture(i, (960, 600)).convert("RGB").tobytes())
    p.stdin.close()
    p.wait()
