"""A person in grey, from the kit alone: walks up, slows, turns his back to a bench, feels for it, sits down, leans back. Movement stage only (numpy), no Blender.
    python two_legs.py out_folder [age] [film]      -> strip.jpg, sit.jpg, walk.mp4 (with ffmpeg), the checks in the terminal. age 0 = young, 1 = old
Read it for the ORDER: way -> steps by hand where the feet matter -> weight over the feet -> pelvis -> trunk, head -> arms from what they are for -> what hangs -> picture -> checks.
Sitting down is a fall that is caught late: the trunk goes forward so that the weight stays over the feet, the seat goes back and down, slowly at first, and the last hand's breadth is dropped; then the trunk comes up. Nobody sits down upright."""
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image  # noqa: E402

from kit import act, grey, move  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
AGE = float(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].replace(".", "").isdigit() else 0.
FPS, SEAT = 24, .45
THIGH, SHANK, ANKLE, FOOT, BACK, NECK, UPPER, FORE = .43, .42, .08, .19, .50, .24, .29, .26      # metres, a person of 1.75
c = move.Clock(7.6 + 2.4 * AGE, FPS)
t, n = c.t, len(c.t)
ss = lambda a, b: np.clip((t - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((t - a) / (b - a), 0, 1))
up = np.array([0, 0, 1.])

# ---- the feet, step by step: (lands at, x, y, heading of the foot). Old: shorter, wider, slower, turned out, longer on both feet
step, pace, wide, out = .66 - .18 * AGE, .53 + .08 * AGE, .08 + .03 * AGE, 6 + 7 * AGE
took = pace * (.80 - .15 * AGE)                                                          # the time a foot is in the air
falls = {0: [], 1: []}                                                                  # 0 left, 1 right; he walks along +x, the bench stands behind him once he has turned to -y
lengths = [step * q for q in (1., .98, 1., 1.03, .97, 1., .86, .62)]                             # the last two are shorter: a stop is prepared, the body must not run past its feet
x, at, k = -sum(lengths), .15 - 2 * pace, 0                              # he was walking before the film began
r = np.random.default_rng(3)
falls[1].append((-9., x, -wide, -out)), falls[0].append((-9., x - step * .5, wide, out))
for far in lengths:
    x += far
    side = 1 - k % 2
    falls[side].append((at + took, x, wide if side == 0 else -wide, out if side == 0 else -out))
    at, k = at + pace * r.uniform(.96, 1.05), k + 1
at -= .10 * pace
walk_end = at
side = 1 - k % 2                                                                        # the turn: three or four small steps, each foot turned further, never a spin on the spot
for q, (fx, fy, fa) in enumerate(((.10, -.05, -40), (-.06, -.02, -70), (.14, .03, -92), (-.09, .05, -86))):
    s_ = side if q % 2 == 0 else 1 - side
    X, Y = (.11, -.02) if s_ == 0 else (-.11, .0)
    falls[s_].append((at + took * .95, X + .03 * fx, Y + fy + (.10 if q > 1 else 0), fa + (8 if s_ == 0 else -8)))
    at += pace * (.92 if q < 3 else 1.)
stand_at = at - .1


def foot(side):
    L = falls[side]
    F, on, hd = np.zeros((n, 3)), np.ones(n), np.zeros(n)
    F[:], hd[:] = (*L[0][1:3], 0), L[0][3]
    for (a0, x0, y0, h0), (a1, x1, y1, h1) in zip(L, L[1:]):
        go = took * np.clip(np.hypot(x1 - x0, y1 - y0) / step, .55, 1.0)
        w = np.clip((t - (a1 - go)) / go, 0, 1)
        m = w ** 1.12
        m = m * m * (3 - 2 * m)
        far = np.hypot(x1 - x0, y1 - y0)
        on = np.where((w > 0) & (w < 1), 0., on)
        F = np.where((w > 0)[:, None], np.stack([x0 + (x1 - x0) * m, y0 + (y1 - y0) * m, (.018 + .03 * min(far, 1)) * np.sin(np.pi * w) ** 1.5], 1), F)
        hd = np.where(w > 0, h0 + (h1 - h0) * m, hd)
    return F, on, np.radians(hd)


feet = [foot(s) for s in (0, 1)]
quick = np.clip((walk_end - t) / .4, 0, 1)                                              # the heel strike belongs to walking on, not to shuffling round
sole = []
for F, on, hd in feet:
    a1, b1, d1 = move.soles(c, F, on, hd, FOOT, stand=25, peel=68 - 20 * AGE, hang=6, reach=6 + 9 * AGE, off=.55 - .1 * AGE)
    a2, b2, d2 = move.soles(c, F, on, hd, FOOT, stand=25, peel=38, hang=0, reach=22, off=.3)
    sole.append((a2 + (a1 - a2) * quick[:, None], b2 + (b1 - b2) * quick[:, None]))

# ---- the weight goes over the foot that stands, a little before it is alone
w = np.stack([on for _, on, _ in feet], 1)
w = np.stack([np.convolve(np.pad(w[:, k], 40, "edge"), np.hanning(81) / np.hanning(81).sum(), "valid") for k in (0, 1)], 1) + .02
w /= w.sum(1, keepdims=True)
foot_mid = np.stack([.5 * (f[0] + s[0]) for f, s in zip(feet, sole)], 1)
def even(x, wide):
    k = int(wide / c.dt)
    m = np.hanning(2 * k + 3)[1:-1]
    return np.stack([np.convolve(np.pad(x[:, j], k, "reflect", reflect_type="odd"), m / m.sum(), "valid") for j in range(x.shape[1])], 1)


between = even(foot_mid.mean(1)[:, :2], .8 * pace)                                       # ahead it goes almost evenly (a walker's speed changes by a tenth within a step, not by half): between its feet, not from foot to foot
heading = move.spring(np.unwrap(np.stack([f[2] for f in feet], 1).mean(1))[:, None], c.dt, 1.8, .9)[:, 0]
d = lambda a, e=0.: np.stack([np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.sin(e) + 0 * a], -1)

across = d(heading + np.pi / 2)[:, :2]
to_side = (((foot_mid * w[..., None]).sum(1)[:, :2] - between) * across).sum(1)
over = between + across * move.shift(move.spring(.45 * to_side[:, None], c.dt, 1.8, .9), c.dt, -.12)      # to the side it goes over the foot that carries, and gets there a little early

# ---- sitting down
SIT, SITS = stand_at + .02 + .35 * AGE, .85 + .45 * AGE                                   # begins, takes
q = np.clip((t - SIT) / SITS, 0, 1)
down = np.where(q < .86, .84 * (q / .86) ** 1.75 / 1., .84 + .16 * np.clip((q - .86) / .14, 0, 1) ** 1.2)      # slowly, faster, then the last centimetres are let go
hit = SIT + SITS
give = move.spring((.022 * np.exp(-np.maximum(t - hit, 0) / .10) * (t > hit))[:, None], c.dt, 7, .6)[:, 0]      # flesh and seat give, once
stoop = 4 + 16 * AGE
bow = move.follow(c, move.trace(c, {0: 0., SIT - .18: 0., SIT + .45 * SITS: 34. + 8 * AGE, SIT + .92 * SITS: 36. + 6 * AGE, hit + .55 + .3 * AGE: 4., hit + 1.1: -9., 11: -7.}), 1., 0, 3.5, 1.)
ground = np.minimum(sole[0][0][:, 2], sole[1][0][:, 2])
reach = np.stack([np.sqrt(np.maximum((THIGH + SHANK - .001 - .022 * AGE) ** 2 - ((s[0][:, :2] - over + 0) ** 2).sum(1), .1)) + s[0][:, 2] for s in sole], 1)
stand_h = np.where(np.stack([f[1] for f in feet], 1) > .5, reach, 9.).min(1)
stand_h = np.where(stand_h > 2, .9, stand_h)
stand_h = move.spring(np.minimum(stand_h, .93)[:, None], c.dt, 3.6, .8)[:, 0]
at_seat = np.r_[feet[0][0][-1, :2] * .5 + feet[1][0][-1, :2] * .5] - d(heading[-1:])[0, :2] * .47
seat_z = SEAT + .10
pel = np.c_[over + (at_seat - over) * (down ** .8)[:, None], stand_h + (seat_z - stand_h) * down - give]
sway = move.spring((w[:, 0] - w[:, 1])[:, None], c.dt, 2.2, .8)[:, 0] * (1 - down)
hip_yaw = heading + move.follow(c, ((foot_mid[:, 0] - foot_mid[:, 1]) * d(heading)).sum(1), -.16 * (1 - .5 * AGE), 0, 3.) * (1 - down)
drop = -.03 * sway                                                                      # the side in the air hangs a little lower
settle_back = move.trace(c, {0: 0., hit + .5: 0., hit + 1.3: 1., 11: 1.})
pel = pel - d(heading) * (.05 * settle_back)[:, None]

# ---- trunk, head: the look goes first. To the bench, over the shoulder while he turns, down to the seat, then up and away
gaze = move.trace(c, {0: 0., .7: -6., walk_end - 1.2: 14., walk_end - .5: 4., walk_end + .2: -40., stand_at - .5: -24., stand_at + .05: 46., SIT + .1: 50., SIT + .5: 12., hit + .2: 0., hit + 1.: -22., hit + 1.7: -16., hit + 2.1: 12., 11: 8.})
nod = move.trace(c, {0: 4., walk_end - 1.2: 14., walk_end + .2: 12., stand_at + .05: 26., SIT + .2: 24., SIT + .6 * SITS: 8., hit + .3: 6., hit + 1.: 0., hit + 1.9: 5., 11: 2.}) + 1.6 * move.unrest(t, 5, 1, .6)
br = np.sin(2 * np.pi * np.cumsum(.27 + .1 * ss(hit, hit + .4) * (1 - ss(hit + .8, 9))) * c.dt)
lean = np.radians(stoop + 3 * quick + bow + .5 * br)
tw = -(hip_yaw - heading) * .9 + np.radians(.22 * gaze)                                  # shoulders against the hips
side_ = lambda a: d(a + np.pi / 2)
chest_yaw = heading + tw
mid = pel + .5 * BACK * (d(heading) * np.sin(.75 * lean)[:, None] + up * np.cos(.75 * lean)[:, None])
top = mid + .5 * BACK * (d(chest_yaw) * np.sin(1.15 * lean)[:, None] + up * np.cos(1.15 * lean)[:, None]) + (.02 * sway)[:, None] * side_(heading) + (.004 * br)[:, None] * up
face_yaw = heading + np.radians(gaze)
nk = np.radians(.55 * np.degrees(lean) + 8 * AGE + .25 * nod)
head = top + NECK * (d(chest_yaw + np.radians(.4 * gaze)) * np.sin(nk)[:, None] + up * np.cos(nk)[:, None])
face = head + .11 * d(face_yaw, -np.radians(nod))

# ---- legs, arms
tall = np.full(n, 9.)                                                                   # never higher than the standing legs allow, however the springs would have it
for s, (F, on, hd) in enumerate(feet):
    h = pel + side_(hip_yaw) * (1 - 2 * s) * .095
    far = np.linalg.norm((sole[s][0] - h)[:, :2], axis=1)
    leaves = np.r_[on[int(.09 / c.dt):], np.ones(int(.09 / c.dt))] > .5                  # in its last tenth of a second a foot only rolls off over the toes: it follows the body, the body does not wait for it
    tall = np.minimum(tall, np.where((on > .5) & leaves, np.sqrt(np.maximum((THIGH + SHANK - .001) ** 2 - far ** 2, .04)) + sole[s][0][:, 2], 9.))
cut = np.maximum(pel[:, 2] - tall, 0)
wide_ = int(.12 / c.dt)
cut = np.array([cut[max(0, i - wide_):i + wide_ + 1].max() for i in range(n)])
cut = np.convolve(np.pad(cut, wide_, "edge"), np.hanning(2 * wide_ + 1) / np.hanning(2 * wide_ + 1).sum(), "valid")
for q_ in (pel, mid, top, head, face):
    q_[:, 2] -= cut
print(f"the hips had to come down for the legs by {cut.max() * 100:.1f} cm at most")
legs, J = [], dict(pelvis=pel, chest=top, head=head, face=face)
for s, (F, on, hd) in enumerate(feet):
    sg = 1 if s == 0 else -1
    h = pel + side_(hip_yaw) * sg * .095 + (drop * sg)[:, None] * up
    gap = sole[s][0] - h                                                                # a foot in the air is pulled along when the leg is stretched out
    long_ = np.linalg.norm(gap, axis=1)
    pull = -gap * (np.maximum(long_ - (THIGH + SHANK - .002), 0) / long_)[:, None]
    sole[s] = (sole[s][0] + pull, sole[s][1] + pull * (on < .5)[:, None])
    K = np.array([act.elbow(h[i], sole[s][0][i], THIGH, SHANK, d(hd)[i] * 1. + side_(hd)[i] * sg * (.10 + .15 * down[i]))[0] for i in range(n)])
    legs.append((h, K, *sole[s]))
    J.update({f"knee{s}": K, f"foot{s}": sole[s][1]})
arms = []
feel = move.trace(c, {0: 0., SIT - .1: 0., SIT + .45 * SITS: 1., hit + .15: 1., hit + .7: 0., 11: 0.})      # one hand goes back for the seat, takes weight, and is the last to leave
for s in (0, 1):
    sg = 1 if s == 0 else -1
    sh = top + side_(chest_yaw) * sg * .185 - .03 * up
    swing = move.follow(c, ((foot_mid[:, 1 - s] - pel) * d(heading)).sum(1), .42 * (1 - .4 * AGE), .05, 2., .7) * (1 - ss(walk_end - .2, walk_end + .5))
    hang = sh + d(heading) * (swing + .05 + .10 * np.sin(lean) + .02 * move.unrest(t, 20 + s, 1, .5))[:, None] - up * (UPPER + FORE - .035 - .16 * swing ** 2)[:, None] + side_(heading) * sg * .05
    knee_top = legs[s][1] * .72 + legs[s][0] * .28 + .075 * up
    lap = np.clip((t - SIT - (.05 if s else .5 * SITS)) / (.6 * SITS), 0, 1)
    lap = (lap * lap * (3 - 2 * lap))[:, None]
    W = hang * (1 - lap) + (knee_top + d(heading) * (.05 * np.sin(np.pi * lap[:, 0]))[:, None]) * lap        # the other hand slides along the thigh and carries part of the way
    if s == 0:
        on_seat = np.r_[at_seat, SEAT + .04] + side_(heading) * .30 - d(heading) * .02
        W = W * (1 - feel[:, None]) + on_seat * feel[:, None]
    W = move.spring(W, c.dt, 5., .8)
    W = move.shift(W, c.dt, -.05)
    if s == 0:
        W = W + (on_seat - W) * (feel[:, None] > .97) * 1.
    E = np.array([act.elbow(sh[i], W[i], UPPER, FORE, -d(chest_yaw)[i] + side_(chest_yaw)[i] * sg * .35)[0] for i in range(n)])
    arms.append((sh, E, W))
    J.update({f"elbow{s}": E, f"hand{s}": W})
X = {k: c.frames(v) for k, v in J.items()}
LG, AR = [[c.frames(q) for q in l] for l in legs], [[c.frames(q) for q in a] for a in arms]
HD = [c.frames(f[2][:, None])[:, 0] for f in feet]
YAW, FY, ND = (c.frames(q[:, None])[:, 0] for q in (chest_yaw, face_yaw, nod))
bx, by = at_seat
BENCH = [grey.tube((bx - .7, by + dy, SEAT), (bx + .7, by + dy, SEAT), .022, n=900, tone=.4) for dy in np.linspace(-.12, .24, 5)] + [grey.tube((bx - .7, by + .30, SEAT + dz), (bx + .7, by + .30, SEAT + dz), .022, n=900, tone=.4) for dz in (.18, .3, .42)]
BENCH += [grey.tube((bx + dx, by + dy, 0), (bx + dx, by + dy, z), .025, n=300, tone=.36) for dx in (-.62, .62) for dy, z in ((-.1, SEAT), (.30, SEAT + .45))]


def picture(i, size=(480, 300), eye=(1.0, -5.6, 1.35), aim=(-1.0, 0, .82), lens=38):
    g = lambda k: X[k][i]
    s = np.r_[np.cos(YAW[i] + np.pi / 2), np.sin(YAW[i] + np.pi / 2), 0]
    G = list(BENCH) + [grey.tube(g("pelvis") - s * .05, g("pelvis") + s * .05, .125, n=900), grey.tube(g("pelvis"), .5 * (g("pelvis") + g("chest")), .125, .125, n=1200), grey.tube(.5 * (g("pelvis") + g("chest")), g("chest") - .1 * up, .125, .14, n=1200)]
    G += [grey.tube(g("chest") - s * .14 - .05 * up, g("chest") + s * .14 - .05 * up, .07, n=700), grey.tube(g("chest"), g("head"), .055, .055, n=300), grey.ball(.105, g("head") + .02 * up, 900, .9), grey.ball(.022, g("face"), 120, .5)]
    for k, (l, a) in enumerate(zip(LG, AR)):
        tn = .8 if k == 0 else .55
        h, kn, an, ba = (q[i] for q in l)
        toe = ba + .07 * np.r_[np.cos(HD[k][i]), np.sin(HD[k][i]), 0]
        heel = an - .055 * np.r_[np.cos(HD[k][i]), np.sin(HD[k][i]), 0] - .035 * up * 1.
        G += [grey.tube(h, kn, .08, .055, 700, tn), grey.tube(kn, an, .055, .036, 600, tn), grey.tube(an, ba + .03 * up, .042, .034, 300, tn * .7), grey.tube(ba + .03 * up, toe + .028 * up, .034, .026, 200, tn * .7), grey.tube(heel, ba + .03 * up, .04, .034, 200, tn * .7)]
        sh, e, w_ = (q[i] for q in a)
        G += [grey.tube(sh, e, .05, .038, 500, tn), grey.tube(e, w_, .038, .026, 450, tn), grey.ball(.042, w_ + .05 * act.unit(w_ - e), 200, .95)]
    return grey.Look(eye, aim, lens=lens, size=size, ground=0.)(G, text=str(i))


def sheet(pick, name, cols=5, **k):
    W = Image.new("RGB", (cols * 480, -(-len(pick) // cols) * 300))
    for q_, i in enumerate(pick):
        W.paste(picture(i, **k).convert("RGB"), (q_ % cols * 480, q_ // cols * 300))
    W.save(os.path.join(OUT, name), quality=88)


os.makedirs(OUT, exist_ok=True)
N = len(X["pelvis"])
a = int(SIT * FPS)
fr = c.frames
print(f"walks to {walk_end:.1f} s, stands with his back to it at {stand_at:.1f}, sits {SIT:.1f} to {hit:.1f}")
walk = slice(0, int(walk_end * FPS))
for name, s0, s1 in (("the walk", 0, int(walk_end * FPS)), ("the turn and the seat", int(walk_end * FPS), int((hit + 1.2) * FPS))):
    print(name)
    if s0 == 0:
        move.walks(X["pelvis"][:s1 - 8], fr(np.stack([f[1] for f in feet], 1))[:s1 - 8], FPS, THIGH + SHANK + ANKLE)
    move.audit({k: v[s0:s1 + 1] for k, v in X.items()}, FPS, middle=("pelvis", "chest"), planted={f"foot{k}": (fr(sole[k][1])[s0:s1 + 1], ((fr(feet[k][1][:, None])[:, 0] > .999) * (fr(sole[k][1])[:, 2] < .001))[s0:s1 + 1]) for k in (0, 1)}, first=s0, hits=[round(hit * FPS)])
short = np.stack([np.linalg.norm(np.linalg.norm(l[1] - l[2], axis=1)[:, None] - SHANK, axis=1) for l in legs], 1)
print("legs keep their length:", "ok" if short.max() < .015 else f"MEND {short.max() * 100:.0f} cm at frame {short.max(1).argmax() // c.sub}")
sheet(range(0, N, 8), "strip.jpg")
sheet(range(20, 40), "steps.jpg", eye=(X["pelvis"][30][0] + .3, -4.6, 1.), aim=(X["pelvis"][30][0], 0, .85), lens=62)
sheet(range(a - 6, a - 6 + 40, 2), "sit.jpg", eye=(3.6, -2.6, 1.2), aim=(bx, by - .2, .82), lens=50)
if "film" in sys.argv:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "960x600", "-r", str(FPS), "-i", "-", "-pix_fmt", "yuv420p", "-crf", "18", os.path.join(OUT, "walk.mp4")], stdin=subprocess.PIPE)
    for i in range(N):
        p.stdin.write(picture(i, (960, 600)).convert("RGB").tobytes())
    p.stdin.close()
    p.wait()
