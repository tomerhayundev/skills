"""Somebody on something that moves, in grey, from the kit alone: round a corner, round a hole in the road, stops at the kerb with a foot down. Movement stage only (numpy).
    python rider.py out_folder [film]      -> strip.jpg, stop.jpg, ride.mp4 (with ffmpeg), the checks in the terminal
Read it for the ORDER: way and speed of the WEIGHT -> machine under it (move.balance) -> springs -> trunk by what it feels (move.carried) -> where the eyes are -> hands and feet on the machine, in its frame -> the foot that takes the load -> what hangs -> picture -> checks.
A horse, a boat, a board: another machine frame, the same rider."""
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import act, grey, move  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
os.makedirs(OUT, exist_ok=True)
FPS = 24
c = move.Clock(8., FPS)
t, dt = c.t, c.dt
ss = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
sp = lambda x, f, z: move.spring(x, dt, f, z)


def turn(axis, a):
    """(n, 3, 3) turns about x, y or z."""
    a = np.broadcast_to(a, t.shape)
    k, s, o, i = np.cos(a), np.sin(a), np.zeros(len(t)), np.ones(len(t))
    m = dict(x=(i, o, o, o, k, -s, o, s, k), y=(k, o, s, o, i, o, -s, o, k), z=(k, -s, o, s, k, o, o, o, i))[axis]
    return np.stack(m, 1).reshape(-1, 3, 3)


# ---- 1. way and speed of the weight. The hole is dodged by a hand's breadth, and the brake is one long squeeze with the last metre rolled out
STOP, DODGE = 5.95, 3.35
v = np.interp(t, [0, .6, 1.3, 2.4, 3.2, 3.9, 4.4, 5.1, 5.6, STOP, 8], [5.6, 5.0, 4.7, 5.3, 5.2, 5.0, 4.4, 2.2, .8, 0, 0])
v = np.where(t < STOP, np.maximum(sp(v, 1.6, 1.), .0) * ss(STOP, STOP - .5, t), 0)
s = 2.4 + np.cumsum(v) * dt                                                             # the film begins as the front wheel comes round the wall: nobody films an empty street
u = np.arange(-1, s[-1] + 2, .02)
bend = -np.pi / 2 + np.pi / 2 * ss(1.2, 11.5, u)                                          # a corner is a clothoid, not an arc: it tightens, then opens
road = np.cumsum(np.c_[np.cos(bend), np.sin(bend)], 0) * .02
sd = np.interp(DODGE, t, s)
side = np.c_[-np.sin(bend), np.cos(bend)]
way = road + side * (.50 * np.exp(-((u - sd) / 2.4) ** 2) - .55 * ss(s[-1] - 7, s[-1] - .5, u))[:, None]
W = np.stack([np.interp(s, u, way[:, k]) for k in (0, 1)], 1)
W -= W[-1]                                                                               # the stop is the origin
hole = np.array([np.interp(sd, u, road[:, k]) - np.interp(s[-1], u, way[:, k]) for k in (0, 1)] + [0.]) + (.15, .24, 0)

# ---- 2. the machine goes under it; a foot takes over at the end
BASE, WHEEL = 1.28, .22
LAND, LIFT = STOP - .06, STOP - .80
held = np.radians(-7.5) * sp(ss(LAND, LAND + .4, t), 1.6, .6) - np.radians(2.) * sp(ss(7.2, 7.8, t), 1.6, .7) + np.radians(1.3) * move.unrest(t, 9, 1, 1.1) * ss(2.2, .6, v) * (1 - .55 * ss(LAND, LAND + .3, t))      # slow, it wobbles
b = move.balance(c, W, BASE, .72, ahead=.52, held=held)
at, R = b["at"], b["R"]
brake = np.maximum(-np.gradient(sp(v, 4, 1.), dt), 0)
nose = sp(np.radians(1.1) * brake, 2.1, .28) + .0035 * move.unrest(t, 21, 1, 5) * ss(0, 3, v)                 # the fork: down with the brake, up again and a little past at the stop
steer = b["steer"] + np.radians(-10) * sp(ss(LAND, LAND + .5, t), 1.5, .6) + np.radians(5) * move.unrest(t, 5, 1, 1.4) * ss(2, .5, v) * ss(LAND + .1, LAND - .2, t)
at = at + R[:, :, 0] * (-.035 * sp(ss(STOP, STOP + .25, t), 1.8, .45))[:, None]            # and it rolls back a finger
S = R @ turn("y", nose)                                                                  # the sprung part, about the rear axle
AX = np.array([0, 0, WHEEL])
sat = at + np.einsum("nij,j->ni", R, AX) - np.einsum("nij,j->ni", S, AX)
B = lambda *p: move.on(sat, S, p)                                                        # a place on the machine -> in the world
HEAD, STEM = np.array([1.02, 0, .84]), act.unit(np.array([-.42, 0, 1.]))
Q = np.stack([act.rot(STEM, np.degrees(a)) for a in steer])
BAR = lambda *p: move.on(sat, S, HEAD + np.einsum("nij,j->ni", Q, np.asarray(p, float) - HEAD))

# ---- 3. the trunk: moved by what it feels, with its own reasons on top
SEAT = np.array([.36, 0, .80])
T, tilt = move.carried(c, sat, S, SEAT, tall=.5)
on_foot = sp(ss(LAND, LAND + .45, t), 1.5, .7)                                           # how much of the weight is on the foot
settle = move.Track((0., 0.), lambda d: .5)
for a, g_ in ((LAND + .75, (-.05, -.03)), (7.25, (-.02, -.065))):                         # arrived: he slides back on the seat, then hangs over to the side he looks at
    settle.go(g_, begin=a, took=.6, skew=.4)
SWAY = np.array([.016, .008]) * move.unrest(t, 31, 2, .45) * on_foot[:, None] + settle(t)[:, ::-1]                    # standing on one leg is never quiet
bump = .010 * move.unrest(t, 3, 1, 4) * ss(.3, 4, v)
hips = move.on(sat, S, np.c_[SEAT[0] + SWAY[:, 1] + .07 * on_foot + .03 * sp(brake / 4, 1.8, .6), -.085 * on_foot + .10 * sp(b["lean"] * (1 - on_foot), 1.6, .8) + SWAY[:, 0], SEAT[2] - .035 * on_foot - .02 * np.exp(-((t - LAND - .16) / .12) ** 2) + bump])
stoop = move.trace(c, {0: 17, 1.4: 21, 2.4: 15, 3.1: 22, 3.9: 16, 5.0: 13, 5.8: 19, 6.5: 13, 7.2: 18, 8: 17}, soft=4)          # crouches a little for the bend and the dodge, sits up when it is over
twist = move.trace(c, {0: 10, 1.4: 14, 2.6: 2, 3.3: 6, 4.4: -4, 5.6: -12, 6.3: -3, 6.95: -18, 7.5: -22, 8: -20}, soft=3)               # shoulders go with the look, less and later
breath = np.sin(2 * np.pi * np.cumsum(np.where(t < STOP, .30, .42)) * dt)
T = T @ turn("x", np.radians(7) * on_foot) @ turn("z", np.radians(twist)) @ turn("y", np.radians(stoop + .5 * breath))
chest = hips + T[:, :, 2] * .50
FLAT = turn("z", b["heading"])

# ---- 4. the eyes: ahead of the way, at the hole before the dodge, at the place of the stop, down at the foot, then the door
k1 = int(1.0 / dt)
ahead = np.c_[W[np.minimum(np.arange(len(t)) + k1, len(t) - 1)], 0 * t + .7] + FLAT[:, :, 0] * 2.2
foot_at = np.array([.17, -.53, .12])                                                     # where the foot will stand: on the kerb
goals = [(0, ahead), (1.05, ahead + FLAT[:, :, 1] * 1.6 + (0, 0, .4)), (1.55, ahead), (DODGE - 1.15, hole), (DODGE - .35, ahead), (4.35, np.array([1.2, -.5, .1])), (5.0, ahead + (3, 0, .3)), (LIFT + .12, foot_at), (LAND + .30, np.array([4., -1.5, .9])), (6.75, np.array([1.5, -4.5, 1.7])), (7.55, np.array([.6, -5., 2.3]))]
look = np.zeros((len(t), 3))
for a, g in goals:
    look = np.where((t >= a)[:, None], g, look)
neck = chest + T[:, :, 2] * .10
d = look - (neck + (0, 0, .12))
yaw = np.unwrap(np.arctan2(d[:, 1], d[:, 0])) - b["heading"]
yaw = (yaw + np.pi) % (2 * np.pi) - np.pi
nod = np.arctan2(-d[:, 2], np.linalg.norm(d[:, :2], axis=1))
yaw, nod = sp(np.clip(yaw, -1.2, 1.2), 2.4, .75), sp(np.clip(nod * .9, -.3, .7), 2.2, .8)
Hd = FLAT @ turn("z", yaw) @ turn("x", .33 * sp(b["lean"] * -1, 2, .9) * -1 * -1) @ turn("y", nod)
head = neck + act.unit(T[:, :, 2] * .6 + Hd[:, :, 2] * .5) * .17
face = head + Hd[:, :, 0] * .12

# ---- 5. hands and feet: places in the machine's frame, until one of them has another reason
SH = {q: chest + np.einsum("nij,j->ni", T, np.array([.0, q * .185, -.05])) for q in (1, -1)}
GRIP = {q: BAR(.80, q * .30, 1.03) for q in (1, -1)}
off_ = move.Track(0., lambda d: .55)
off_.go(1., begin=STOP + .62, took=.55, skew=.42)                                        # the right hand lets go of the brake and comes to rest on its thigh
rest = off_(t)
HIP = {q: hips + np.einsum("nij,j->ni", S, np.array([.02, q * .10, -.02])) for q in (1, -1)}
BOARD = {q: B(.80, q * .14, .38) for q in (1, -1)}
near = move.on(sat, FLAT, (.62, -.45, .25))                                              # out to the side and low while it still rolls
out_, down = ss(LIFT, LIFT + .42, t)[:, None], ss(LAND - .26, LAND, t)[:, None]
stand_ = foot_at + (0, 0, .075)
foot = {1: BOARD[1], -1: (BOARD[-1] * (1 - out_) + near * out_ + (0, 0, .07) * np.sin(np.pi * out_)) * (1 - down) + stand_ * down}
KNEE, ANK, ELB, HAND = {}, {}, {}, {}
for q in (1, -1):
    pole = np.einsum("nij,nj->ni", S, np.c_[1 + 0 * t, q * (.25 + .35 * on_foot * (q < 0)), .3 + 0 * t])
    KNEE[q], ANK[q] = map(np.array, zip(*[act.elbow(*a, .43, .43, p) for *a, p in zip(HIP[q], foot[q], pole)]))
lap = HIP[-1] + (KNEE[-1] - HIP[-1]) * .55 + (0, 0, .10)
for q in (1, -1):
    goal = GRIP[q] if q > 0 else GRIP[q] * (1 - rest[:, None]) + lap * rest[:, None] + np.array([0, -.05, .09]) * np.sin(np.pi * np.clip(rest, 0, 1))[:, None]
    pole = np.einsum("nij,j->ni", T, np.array([-.35, q * .8, -.6]))
    ELB[q], HAND[q] = map(np.array, zip(*[act.elbow(*a, .30, .29, p) for *a, p in zip(SH[q], goal, pole)]))
toes = {1: act.unit(S[:, :, 0] + .15 * S[:, :, 1]), -1: act.unit((S[:, :, 0] - .15 * S[:, :, 1]) * (1 - down) + (np.array([.93, -.36, 0])) * down + np.array([0, 0, .35]) * np.sin(np.pi * down))}

# ---- 6. what hangs: the box on the rack is heavy and a little loose
box = B(-.16, 0, 1.10)
loose = np.clip(np.einsum("nji,nj->ni", S, sp(box, 4.5, .2) - box), -.03, .03) * (1, 1, .6)
box = box + np.einsum("nij,nj->ni", S, loose)
BOX = S @ turn("x", -1.5 * loose[:, 1]) @ turn("y", 1.5 * loose[:, 0])

F = {k: c.frames(x) for k, x in dict(hips=hips, chest=chest, head=head, face=face, box=box, neck=neck, bars=BAR(.95, 0, 1.02), front=b["front"], at=at, sat=sat, R=R, S=S, T=T, Hd=Hd, BOX=BOX, Q=Q, roll=b["way"] / WHEEL, lean=b["lean"], tilt=tilt, v=v).items()}
for nm, G in dict(sh=SH, hip=HIP, knee=KNEE, foot=ANK, elbow=ELB, hand=HAND, toe=toes, grip=GRIP).items():
    F[nm + "L"], F[nm + "R"] = c.frames(G[1]), c.frames(G[-1])
N = len(F["hips"])

# ---- picture
EYE = np.array([5.6, -2.9, 1.35])
AIM = move.operator((F["hips"] + F["chest"]) / 2 * (1, 1, 0) + (0, 0, .80), FPS, hand=.02)
LENS = 22 * np.linalg.norm(AIM - EYE, axis=1) ** .55
box_ = lambda x0, x1, y0, y1, z, tone, step=.05: grey.box((x1 - x0, y1 - y0, z), ((x0 + x1) / 2, (y0 + y1) / 2, z / 2), step=step, tone=tone)
SET = [box_(-9, 9, -3.4, -.42, .12, .74, .03), grey.tube((-9, -.42, .10), (9, -.42, .10), .03, tone=1.15, n=5000), box_(-13.5, -8.2, 2.6, 9, 3., .58),
       grey.ball((.40, .27, .006), hole + (0, 0, .002), 2500, .08), grey.hose(hole + np.c_[.42 * np.cos(np.linspace(0, 6.3, 30)), .29 * np.sin(np.linspace(0, 6.3, 30)), 0 * np.linspace(0, 1, 30)], .018, tone=.5)]


def picture(i, size=(640, 360)):
    f = lambda k: F[k][i]
    M = lambda *p: f("sat") + f("S") @ np.asarray(p, float)
    H_ = lambda *p: M(*(HEAD + f("Q") @ (np.asarray(p, float) - HEAD)))
    tb = lambda a, b_, r, r2=None, tone=.62: grey.tube(a, b_, r, r2, n=900, tone=tone)
    G = list(SET)
    fr = f("at") + f("R") @ (BASE, 0, WHEEL)
    for m, r in ((f("at") + f("R") @ AX, f("R")), (fr, f("R") @ f("Q"))):
        a = np.linspace(0, 2 * np.pi, 22)
        G.append(grey.hose(m + (np.c_[np.cos(a), 0 * a, np.sin(a)] * (WHEEL - .05)) @ r.T, .05, tone=.2))
        G += [tb(m, m + r @ (.17 * np.cos(q - f("roll")), 0, .17 * -np.sin(q - f("roll")) * -1), .02, tone=.95) for q in (0, 2.09, 4.19)]
    G += [tb(fr, H_(1.10, 0, .62), .05, .06), tb(H_(1.10, 0, .60), H_(.96, 0, 1.0), .06, .05), tb(H_(.80, -.36, 1.03), H_(.80, .36, 1.03), .022, tone=.3), grey.ball((.08, .12, .07), H_(1.02, 0, 1.0), tone=.75),
          grey.place(grey.box((.09, .40, .54), tone=.72), f("S") @ act.rot((0, 1, 0), -20), M(1.0, 0, .58)), grey.place(grey.box((.46, .34, .07), tone=.5), f("S"), M(.78, 0, .30)),
          tb(M(.52, 0, .42), M(-.05, 0, .52), .17, .13, .66), tb(M(.52, 0, .70), M(-.05, 0, .74), .11, .11, .3), grey.place(grey.box((.52, .26, .30), tone=.6), f("S"), M(.28, 0, .54)), grey.place(grey.box((.42, .44, .40), tone=.85), f("BOX"), f("box"))]
    p, h = f("hips"), f("head")
    y = f("T")[:, 1]
    G += [tb(p - y * .07, p + y * .07, .125, tone=.42), tb(p, (p + f("chest")) / 2, .125, .135, .92), tb((p + f("chest")) / 2, f("chest") - f("T")[:, 2] * .07, .135, .15, .92), tb(f("shL"), f("shR"), .072, tone=.92), tb(f("chest"), h, .05, tone=.7),
          grey.place(grey.ball((.142, .124, .128), tone=.5), f("Hd"), h + f("Hd") @ (0, 0, .03)), tb(h + f("Hd") @ (.12, -.07, .02), h + f("Hd") @ (.12, .07, .02), .034, tone=.12)]
    for q in "LR":
        G += [tb(f("sh" + q), f("elbow" + q), .058, .046, .9), tb(f("elbow" + q), f("hand" + q), .046, .032, .9), grey.ball((.045, .045, .045), f("hand" + q), 400, .25), tb(f("hip" + q), f("knee" + q), .09, .062, .42),
              tb(f("knee" + q), f("foot" + q), .06, .043, .42), tb(f("foot" + q) - (0, 0, .035) - f("toe" + q) * .06, f("foot" + q) - (0, 0, .035) + f("toe" + q) * .15, .042, .036, .15)]
    return grey.Look(EYE, AIM[i], lens=LENS[i], size=size, ground=0.)(G, text=str(i))


# ---- checks: in the machine's frame, or every rider passes
near_ = lambda x: move.off(F["sat"], F["S"], x)
n0 = int(LAND * FPS) + 1
print(f"lean {np.degrees(F['lean']).min():.0f} to {np.degrees(F['lean']).max():.0f} deg, trunk against the machine: fore {np.degrees(F['tilt'][:, 0]).min():.0f} to {np.degrees(F['tilt'][:, 0]).max():.0f}, sideways {np.degrees(F['tilt'][:, 1]).min():.0f} to {np.degrees(F['tilt'][:, 1]).max():.0f}")
way_ = np.minimum(np.linalg.norm((F["at"] - hole)[:, :2] / (.40, .27), axis=1), np.linalg.norm((F["front"] - hole)[:, :2] / (.40, .27), axis=1)).min()
print(f"tyres pass the hole at {way_:.2f} of its size", "ok" if 1.1 < way_ < 1.9 else "  MEND: into it, or so far off that it is no dodge")
print("left hand on its grip, worst %.1f mm; foot on its place, worst %.1f mm" % (1e3 * np.linalg.norm(F["handL"] - F["gripL"], axis=1).max(), 1e3 * np.linalg.norm(F["footR"][n0:] - stand_, axis=1).max()))
parts = {k: F[k] for k in ("hips", "chest", "head", "face", "box", "bars", "kneeL", "kneeR", "elbowL", "elbowR", "handL", "handR", "footL", "footR")}
mine = {k: near_(x) for k, x in parts.items()}
move.audit(parts, FPS, middle=("hips", "chest"), planted=dict(footR=(F["footR"], (np.arange(N) >= n0) * 1.)), grips={k: [(0, N - 1)] for k in ("handL", "footL", "bars")}, passive=("box", "bars"), holds=[(int((STOP + .4) * FPS), N - 1)], hits=[int(LAND * FPS), int(STOP * FPS)])
move.turns(dict(head=F["Hd"], trunk=F["T"], machine=F["S"]), FPS)
# they sit, so the hips stay on the seat, sliding with every bend and brake; a head that looks round turns more than it travels
move.stays({k: mine[k] for k in ("hips", "chest", "head", "handL", "handR", "footL", "footR")}, FPS, .5, near=.12, most=dict(hips=.85, chest=.6, head=.5), long=dict(hips=6.6), rests=("handL", "footL", "handR", "footR"))
g = [("board", near_(c.frames(B(.6, 0, .30))), near_(c.frames(B(.95, 0, .30))), .2), ("bar", near_(F["gripL"]), near_(F["gripR"]), .03), ("thigh", near_(F["hipR"]), near_(F["kneeR"]), .09)]
move.hovers({k: mine[k] for k in ("handL", "handR", "footL", "footR")}, g, FPS, .25, works=dict(footR=(int(LIFT * FPS), N)))
move.through({f"{k}{q}": (F[a + q], F[b_ + q], r) for q in "LR" for k, a, b_, r in (("forearm", "elbow", "hand", .035), ("shin", "knee", "foot", .045))}, {"trunk": (F["hips"], F["chest"] - F["T"][:, :, 2] * .1, .12), "head": (F["head"], F["head"] + (0, 0, .01), .12)}, FPS)
np.savez_compressed(os.path.join(OUT, "ride.npz"), **F)

if "quick" not in sys.argv:
    from PIL import Image  # noqa: E402

    def sheet(frames, cols, name, size):
        P = [picture(i, size) for i in frames]
        s_ = Image.new("RGB", (cols * size[0], -(-len(P) // cols) * size[1]))
        for k, p in enumerate(P):
            s_.paste(p, (k % cols * size[0], k // cols * size[1]))
        s_.save(os.path.join(OUT, name), quality=88)
    sheet(range(0, N, 12), 4, "strip.jpg", (480, 270))
    sheet(range(int(LIFT * FPS) - 2, int(LIFT * FPS) + 46, 4), 4, "stop.jpg", (480, 270))
    if "film" in sys.argv:
        os.makedirs(os.path.join(OUT, "frames"), exist_ok=True)
        for i in range(N):
            picture(i).save(os.path.join(OUT, "frames", f"{i:04d}.png"))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(OUT, "frames", "%04d.png"), "-pix_fmt", "yuv420p", "-crf", "18", os.path.join(OUT, "ride.mp4")])
