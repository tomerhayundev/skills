"""A hand that takes something, uses it and puts it back, in grey, from the kit alone: somebody at a table reaches for a cup, closes the fingers one after another, lifts, drinks twice, sets it down, lets go. Movement stage only.
    python one_hand.py out_folder [film]      -> strip.jpg, grip.jpg (the touch, large, every frame), drink.mp4, the checks in the terminal
Read it for the ORDER: the thing first (where it stands, how it is held) -> the grip, solved once on the thing -> the way of the thing while it is held -> the way of the hand to it and from it -> trunk and head that come to meet it
-> shoulder, elbow -> fingers in time -> the other hand -> picture -> checks. While something is held, the THING has the movement and the hand hangs on it; nothing can slide then."""
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image  # noqa: E402

from kit import act, grey, move  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
FPS, UP = 24, np.array([0, 0, 1.])
c = move.Clock(8.6, FPS)
t, n = c.t, len(c.t)
TABLE, UPPER, FORE, BACK, NECK = .73, .29, .255, .47, .20                                 # metres; the person sits at y 0 and looks along -y, the right hand is on -x
R_, H_ = .040, .092                                                                      # the cup

# ---- the hand in its own directions: x wrist to knuckles, y to the thumb's side, z out of the BACK of the right hand (the palm faces -z)
FING = [((.092, .030, 0), (.044, .026, .022), .0085), ((.096, .010, .002), (.049, .030, .023), .0088), ((.091, -.010, .001), (.045, .028, .022), .0082), ((.083, -.028, -.003), (.036, .021, .020), .0074)]
THUMB = ((.026, .026, -.012), (.044, .033, .027), .0100)
D, O = np.array([1., 0, 0]), np.array([0, 1., 0])
AT = np.array([.080, 0, -(R_ + .013)])                                                   # the cup's middle, seen from the wrist: it lies against the root of the fingers, never in the middle of an empty hand


def finger(k, bend, thumb=False):
    """Joint places of one finger for three bends (degrees), in the hand's directions."""
    base, bones, r = THUMB if thumb else FING[k]
    p, out, a = np.array(base), [np.array(base)], 0.
    if thumb:                                                                            # it lies across on the other side of the thing and bends towards the fingers
        lay = act.unit(np.array([-.30, .22, -1.]))
        for b, q in zip(bones, bend):
            a += q
            p = p + b * act.unit(lay * np.cos(np.radians(a)) + D * np.sin(np.radians(a)))
            out.append(p)
    else:
        for b, q in zip(bones, bend):
            a += q
            p = p + b * np.array([np.cos(np.radians(a)), 0, -np.sin(np.radians(a))])
            out.append(p)
    return out


def close(k, thumb=False):
    """From the root outwards: a joint bends until its own bone touches the cup, then the next one goes on. So every finger ends at angles of its own."""
    r, got = (THUMB if thumb else FING[k])[2], [0., 0., 0.]
    for j, most in enumerate((45, 50, 60) if thumb else (85, 100, 75)):
        for q in np.arange(-25 if thumb and j == 0 else 0, most, .5):
            got[j] = q
            a, b = finger(k, got, thumb)[j:j + 2]
            line = a + np.linspace(0.3 if j == 0 else .1, 1, 12)[:, None] * (b - a)
            if (np.hypot(line[:, 0] - AT[0], line[:, 2] - AT[2]) - R_ - r).min() < -.0008:       # .8 mm: the pad gives, the cup does not
                break
    return got


GRIP = [close(k) for k in range(4)]
GRIP_T = close(0, True)
gap = [min(np.hypot(*(p[[0, 2]] - AT[[0, 2]])) - R_ - FING[k][2] for p in np.linspace(*finger(k, GRIP[k])[2:4], 9)) * 1000 for k in range(4)]
print("the grip: " + ", ".join(f"{'/'.join(f'{q:.0f}' for q in g)}" for g in GRIP + [GRIP_T]) + " degrees; end joints from the cup, mm: " + " ".join(f"{g:.1f}" for g in gap))
OPEN = [(14 + 3 * k, 20 + 3 * k, 12) for k in range(4)]                                   # opened for it: a little wider than the cup, not flat
REST = [(24 + 6 * k, 34 + 5 * k, 20 + 2 * k) for k in range(4)]                           # at rest half closed, more from finger to finger
OPEN_T, REST_T = (-4, 24, 22), (34, 22, 18)                                             # the thumb is never a pole: open it is still bent at both joints, at rest it lies along the first finger

# ---- the times. What is asked for has fixed moments; everything else is worked out from them
TOUCH, LIFT, LIPS, OFF, DOWN, FREE = 1.98, 2.22, 3.22, 5.30, 6.14, 6.42                   # first pad on it, leaves the table, at the lips, away from them, stands again, the last pad leaves
cup0, cup1 = np.array([-.13, -.44, TABLE]), np.array([-.17, -.40, TABLE])                 # it is never put back on the same spot

# ---- trunk and head: they come to meet the cup, and they are not still in between
life = move.life(c, 5, 1., busy=[(TOUCH - .3, LIPS), (OFF, DOWN)])
lean = move.follow(c, move.trace(c, {-.4: -2., .35: 5., 1.0: 3., 1.7: 15., 2.2: 15., 2.9: 6., LIPS: 4., 3.9: 0., OFF: 2., 5.8: 11., DOWN: 13., 6.9: 3., 7.5: -5., 8.1: -1., 8.8: -4.}), 1., 0., 2.6, .85) + 1.2 * life["breath"]
yaw = move.follow(c, move.trace(c, {0: 6., .9: 4., 1.7: -9., 2.3: -11., LIPS: -2., OFF: -3., DOWN: -10., 7.0: 5., 7.8: 11., 8.7: 4.}), 1., 0., 2.4, .9)
side = 1.5 * move.unrest(t, 3, 1, .4) + move.trace(c, {0: -2., 1.2: -2., 2.0: 3., 3.: 1., DOWN: 3., 7.2: -4., 9: -3.})
seat = np.c_[.10 * life["seat"][:, 0], .05 + .10 * life["seat"][:, 1], .46 + 0 * t]
lk = move.Track((26., 2.), move.law((45, .26), .6), skew=.38, over=.04)                    # where the face looks: yaw, down
for b, v in ((.62, (-12, 34)), (2.46, (-4, 16)), (LIPS + .55, (22, -2)), (4.15, (8, 4)), (OFF + .10, (-14, 30)), (6.62, (18, 6)), (7.45, (36, 0)), (8.05, (22, 7))):      # to the cup BEFORE the hand goes; away while it drinks; to the table before it is set down
    lk.go(v, begin=b)
lk = move.spring(lk(t) + .5 * life["look"][:, :2] * (1, .6), c.dt, 5., .85)
SIP = [(LIPS + .10, 3.95, 22., 30.), (4.28, 5.10, 30., 44.)]                              # from, to, tilt at the first drop, tilt at the end: the emptier, the further
tip = move.trace(c, {0: 0., LIFT: 0., LIFT + .3: -4., LIPS - .25: 6., SIP[0][0]: 21., SIP[0][1] - .1: 29., SIP[0][1] + .15: 12., SIP[1][0]: 27., SIP[1][1] - .1: 43., SIP[1][1] + .12: 16., OFF + .3: 1., DOWN - .2: -3., DOWN: 0., 9: 0.}, soft=9.)
back = np.interp(t, [LIPS - .3, SIP[0][0], SIP[0][1], SIP[1][0], SIP[1][1], OFF + .25], [0, .22, .3, .2, .42, 0])     # the head goes back with the cup, by a share of its tilt
ln, yw, sd = np.radians(lean), np.radians(-yaw), np.radians(side)
fwd = np.stack([np.sin(yw), -np.cos(yw), 0 * t], 1)
rgt = np.stack([-np.cos(yw), -np.sin(yw), 0 * t], 1)                                      # to the person's right
chest = seat + BACK * (fwd * np.sin(ln)[:, None] + rgt * np.sin(sd)[:, None] + UP * np.cos(ln)[:, None]) + .004 * life["breath"][:, None] * UP
fy, fp = np.radians(-lk[:, 0]), np.radians(lk[:, 1] - back * tip)
look = np.stack([np.sin(fy) * np.cos(fp), -np.cos(fy) * np.cos(fp), -np.sin(fp)], 1)
flat = np.stack([np.sin(fy), -np.cos(fy), 0 * t], 1)
crown = np.stack([np.cross(np.cross(l, UP) / np.linalg.norm(np.cross(l, UP)), l) for l in look])
head = chest + NECK * (fwd * np.sin(.8 * ln + .10)[:, None] + UP * np.cos(.8 * ln + .10)[:, None]) + .03 * (flat * np.sin(np.clip(fp, -.3, .9))[:, None])
mouth = head + .098 * look - .062 * crown

# ---- the cup: stands, is carried by its own way, stands again
pour = np.stack([act.rot((1, 0, 0), -q) for q in tip])                                    # its top goes towards the face
rim = np.stack([m @ np.array([0, R_ - .004, H_]) for m in pour])
held = np.clip((t - LIFT) / .12, 0, 1) * (t < DOWN)
at_lips = mouth - rim
i_up, i_off, i_dn = (int(q / c.dt) for q in (LIFT, OFF, DOWN))


def between(a, b, i0, i1, hump, skew):
    """From one moving place to another moving place: the share between them has the pace, the hump is the way round what stands in between."""
    q = np.clip((np.arange(n) - i0) / max(i1 - i0, 1), 0, 1)
    k = move._shape(skew, 0.)
    k = np.interp(q, *k)
    return a * (1 - k)[:, None] + b * k[:, None] + (4 * k * (1 - k))[:, None] * np.asarray(hump, float)


cup = between(np.tile(cup0, (n, 1)), at_lips, i_up, int(LIPS / c.dt), (-.03, -.05, .015), .40)
cup = np.where((t > OFF)[:, None], between(at_lips, np.tile(cup1, (n, 1)), i_off, i_dn, (-.02, -.045, .03), .38), cup)
cup[:, 2] = np.maximum(cup[:, 2], TABLE)
cup[t >= DOWN] = cup1
spin = move.trace(c, {0: 0., LIFT: 0., LIFT + .3: 12., LIPS - .1: 58., 4.1: 63., OFF: 58., OFF + .3: 30., DOWN - .1: 6., DOWN: 6., 9: 6.}, soft=7.)      # at the table the hand comes from behind the cup, at the mouth from its side: the cup turns with it, or the wrist has to break

# ---- the hand: on the cup it hangs on the cup; before and after it has a way of its own that ends and begins there
aim_d = np.array([.30, -1, -.04])                                                        # the way the hand points when it holds the cup
HOLD = act.hold(UP, aim_d, O, D)
onto = np.stack([pour[i] @ act.rot((0, 0, 1), spin[i]) @ HOLD for i in range(n)])
grip_w = np.stack([cup[i] + pour[i] @ np.array([0, 0, .50 * H_]) - onto[i] @ AT for i in range(n)])
FLAT = act.hold((.75, .1, .65), (.35, -1, -.10), O, D)                                    # at rest on the table: on its outer edge, half turned over
rest_w = np.array([-.24, -.17, TABLE + .036])
in_, out_ = np.clip((t - 1.02) / (TOUCH - .02 - 1.02), 0, 1), np.clip((t - FREE + .02) / .92, 0, 1)
k_in, k_out = np.interp(in_, *move._shape(.36, 0.)), np.interp(out_, *move._shape(.42, 0.))
near = np.where(t < 4, k_in, 1 - k_out)
turn = np.clip(np.where(t < 4, np.interp(in_, *move._shape(.30, 0.)), 1 - np.interp(out_, *move._shape(.5, 0.))), 0, 1)     # it has turned to fit before it is there
round_ = np.where((t < 4)[:, None], (-.062, .030, .012), (-.055, .035, .016))              # low, from behind and from outside, the open side first: a hand that comes down from above has to go through the thing
fid = .5 * move.unrest(t, 9, 3, .5) * np.array([.012, .010, .003]) * (1 - near)[:, None]
fid[:, 2] = np.abs(fid[:, 2])
rest1 = np.where((t < 4)[:, None], rest_w, rest_w + np.array([.045, .02, 0]))
W = rest1 * (1 - near)[:, None] + grip_w * near[:, None] + (4 * near * (1 - near))[:, None] * round_ + fid


def slerp(A, B, k):
    q = A.T @ B
    a = np.arccos(np.clip((np.trace(q) - 1) / 2, -1, 1))
    return A if a < 1e-5 else A @ act.rot([q[2, 1] - q[1, 2], q[0, 2] - q[2, 0], q[1, 0] - q[0, 1]], np.degrees(a) * k)


HR = np.stack([slerp(FLAT, onto[i], turn[i]) for i in range(n)])

# ---- the fingers in time: open on the way, widest at two thirds, first pad thumb, then one after the other, then the squeeze; opened from the tips when it stands
fing = np.zeros((n, 5, 3))
for k in range(5):
    late = (0, .035, .055, .095, .015)[k]                                                 # index, middle, ring, little finger, thumb
    r0, o0, g0 = (REST_T, OPEN_T, GRIP_T) if k == 4 else (REST[k], OPEN[k], GRIP[k])
    for j in range(3):
        jl = late + .03 * j
        op = 1.10 if k == 4 else 1.
        keys = {0: r0[j], 1.05 + jl: r0[j], 1.70 + .5 * jl: o0[j] * op, TOUCH - .10 + jl: o0[j] + .12 * (g0[j] - o0[j]), TOUCH + .06 + jl: g0[j], DOWN + .06 + .03 * (2 - j) + .3 * late: g0[j],
                FREE - .02 + .3 * late: g0[j] + .55 * (o0[j] - g0[j]), FREE + .22: o0[j], FREE + .75 + late: r0[j] * .9, 7.7 + late: r0[j] * 1.08, 9.: r0[j]}
        fing[:, k, j] = move.trace(c, keys)
fing[:, :4] += (move.unrest(t, 12, 4, .7) * 2.2 * (1 - near)[:, None])[:, :, None] * np.array([1, .7, .4])

# ---- nothing in the way: where a finger would go through the cup, the whole hand steps aside, out of its back, and comes in again
def through(i, w):
    """How deep the deepest finger is in the cup with the wrist at w, sample i, metres."""
    m = np.concatenate([p + np.linspace(0, 1, 5)[:, None] * (q - p) for k in range(5) for p, q in zip(finger(k % 4, fing[i, k], k == 4)[:-1], finger(k % 4, fing[i, k], k == 4)[1:])])
    m = (w + m @ HR[i].T - cup[i]) @ pour[i]
    return (np.where((m[:, 2] > -.005) & (m[:, 2] < H_ + .01), R_ + .012 - np.hypot(m[:, 0], m[:, 1]), 0)).max()


need = np.zeros(n)
for i in np.nonzero(near < .985)[0][::3]:
    need[i:i + 3] = next((q for q in np.arange(0, .12, .004) if through(i, W[i] + q * HR[i][:, 2]) <= 0), .12)
print(f"the hand steps aside by {need.max() * 100:.1f} cm at most")
W = W + move.give_way(need, c.dt, .14)[:, None] * HR[:, :, 2] * np.clip((1 - near) / .04, 0, 1)[:, None]

# ---- shoulders, elbows; the shoulder comes along with a far reach
sh_r = chest + .185 * rgt - .035 * UP + .035 * near[:, None] * (fwd * (1 - np.clip((t - LIFT) / .6, 0, 1) * (t < OFF + .3))[:, None]) + .012 * np.clip(back * 3, 0, 1)[:, None] * UP
sh_l = chest - .185 * rgt - .035 * UP
raise_ = move.follow(c, np.clip((W[:, 2] - TABLE - .06) / .24, 0, 1), 1., 0, 4., .9)
raise_ = move.shift(raise_, c.dt, -.10)                                                  # the elbow leaves first: it brings the hand up, it is not dragged along by it
EL, WR = np.zeros((n, 3)), np.zeros((n, 3))
for i in range(n):
    EL[i], WR[i] = act.elbow(sh_r[i], W[i], UPPER, FORE, -1. * UP + rgt[i] * (.38 + .42 * raise_[i]) - (.35 - .45 * raise_[i]) * fwd[i])
far = np.linalg.norm(W - WR, axis=1)
for i in range(n):                                                                       # what holds nothing falls into line with the forearm; what holds, holds
    HR[i] = slerp(HR[i], act.ease_to(HR[i], D, W[i] - EL[i], 14., 30.), float(np.clip(1.6 * (1 - near[i]), 0, 1)))
wl = move.Track((.20, -.27, TABLE + .034), move.law((.10, .42), .5), over=.03)                # the other hand lies on the table and has a life of its own: it moves up, taps, comes along
for b, v in ((.55, (.17, -.29, TABLE + .034)), (2.5, (.12, -.24, TABLE + .034)), (4.4, (.16, -.30, TABLE + .034)), (6.9, (.05, -.25, TABLE + .034)), (7.9, (.09, -.22, TABLE + .034))):
    wl.go(v, begin=b, arc=.25)
wl = wl(t)
EL2 = np.array([act.elbow(sh_l[i], wl[i], UPPER, FORE, -.8 * UP - rgt[i] * .5 - .3 * fwd[i])[0] for i in range(n)])

X = {k: c.frames(v) for k, v in dict(seat=seat, chest=chest, head=head, face=head + .1 * look, elbow=EL, hand=W, cup=cup + .5 * H_ * UP, elbow_left=EL2, hand_left=wl).items()}
F = {k: c.frames(v) for k, v in dict(sr=sh_r, sl=sh_l, look=look, crown=crown, rgt=rgt, cup=cup, mouth=mouth).items()}
pick = lambda A: A[::c.sub][:len(X["hand"])]
RH, PO, FI = pick(HR), pick(pour), pick(fing)
N = len(X["hand"])


def digits(i):
    """Every joint of the hand in the scene, frame i: five lists of four places."""
    return [[X["hand"][i] + RH[i] @ p for p in finger(k if k < 4 else 0, FI[i, k], k == 4)] for k in range(5)]


def picture(i, size=(480, 300), eye=(1.05, -1.75, 1.22), aim=(-.02, -.12, .92), lens=44, fine=.012):
    g, s = (lambda k: X[k][i]), F["rgt"][i]
    G = [grey.box((1.5, .8, .03), (0, -.52, TABLE - .015), fine, .5)]
    G += [grey.tube(g("seat") - .06 * s, g("seat") + .06 * s, .13, n=700, tone=.6), grey.tube(g("seat"), g("chest") - .1 * UP, .125, .135, 5200, .7), grey.tube(g("chest") - .14 * s - .05 * UP, g("chest") + .14 * s - .05 * UP, .072, n=3400, tone=.7)]
    G += [grey.tube(g("chest"), g("head") - .03 * F["crown"][i], .052, .050, 400), grey.ball(.098, g("head") + .03 * F["crown"][i], 1500, .85), grey.tube(g("head") - .01 * F["look"][i], F["mouth"][i] - .035 * F["look"][i], .062, .045, 700, .85),
          grey.tube(g("head") + .088 * F["look"][i] + .035 * F["crown"][i], g("head") + .114 * F["look"][i] + .008 * F["crown"][i], .011, .015, 160, .85)]
    G += [grey.tube(F["sr"][i], g("elbow"), .050, .038, 2200, .8), grey.tube(g("elbow"), g("hand"), .038, .025, 700, .8), grey.tube(F["sl"][i], g("elbow_left"), .050, .038, 600, .55), grey.tube(g("elbow_left"), g("hand_left"), .038, .025, 500, .55)]
    dl = act.unit(g("hand_left") - g("elbow_left")) * (1, 1, 0) + (-.25, 0, -.03)
    G += [grey.tube(g("hand_left") + .01 * dl, g("hand_left") + .085 * dl, .024, .026, 300, .75)] + [grey.tube(g("hand_left") + .085 * dl + (q, -.004, 0), g("hand_left") + .16 * dl + (1.2 * q, 0, -.018), .0095, .008, 90, .75) for q in (-.028, -.010, .010, .028)]
    M, w = RH[i], g("hand")
    G += [grey.tube(w + M @ np.array([.012, y, -.004]), w + M @ np.array([.088, 1.25 * y, 0]), .0145, .0125, 260, .95) for y in (-.022, -.008, .008, .022)] + [grey.tube(w + M @ np.array([.006, .010, -.006]), w + M @ np.array(THUMB[0]), .017, .017, 160, .95)]
    for k, q in enumerate(digits(i)):
        r = (THUMB if k == 4 else FING[k])[2]
        fat = (1.55, 1.12, 1.) if k == 4 else (1., 1., 1.)                                # the ball of the thumb
        G += [grey.tube(a, b, r * (1.08 - .08 * j) * fat[j], r * (1. - .08 * j) * (fat[j] + fat[min(j + 1, 2)]) / 2, 170, .95) for j, (a, b) in enumerate(zip(q[:-1], q[1:]))]
    a, b = F["cup"][i], F["cup"][i] + PO[i] @ np.array([0, 0, H_])
    G += [grey.tube(a, b, R_, R_, 2600, .30, caps=False), grey.tube(a, a + (b - a) * .04, R_ * .7, R_ * .7, 300, .30, caps=False)]
    return grey.Look(eye, aim, lens=lens, size=size, ground=0.)(G, text=str(i))


def sheet(which, name, cols=5, **k):
    S = Image.new("RGB", (cols * 480, -(-len(which) // cols) * 300))
    for q, i in enumerate(which):
        S.paste(picture(i, **k).convert("RGB"), (q % cols * 480, q // cols * 300))
    S.save(os.path.join(OUT, name), quality=88)


os.makedirs(OUT, exist_ok=True)
print("the arm reaches everything:", "ok" if far.max() < .004 else f"MEND {far.max() * 100:.1f} cm short at frame {far.argmax() // c.sub}")
fa = np.stack([act.unit(X["hand"][i] - X["elbow"][i]) for i in range(N)])
wrist = np.degrees(np.arccos(np.clip((np.stack([m @ D for m in RH]) * fa).sum(1), -1, 1)))
FR = lambda q: round(q * FPS)
move.audit(X | {"fingers": np.stack([digits(i)[1][3] - X["hand"][i] for i in range(N)]), "thumb": np.stack([digits(i)[4][3] - X["hand"][i] for i in range(N)])}, FPS, middle=("chest",), passive=("cup",), hits=[FR(DOWN), FR(LIFT)],
           grips={"cup": [(0, FR(LIFT)), (FR(DOWN), N)], "hand_left": [(0, N)], "seat": [(0, N)], "elbow_left": [(0, N)]}, angles={"wrist": dict(deg=wrist, easy=(0, 40), most=(0, 70), free=pick(near[:, None])[:, 0] < .5)})
slip = max(np.ptp([RH[i].T @ (X["cup"][i] * 0 + F["cup"][i] + PO[i] @ np.array([0, 0, .5 * H_]) - X["hand"][i]) for i in range(FR(TOUCH) + 1, FR(DOWN))], axis=0)) * 1000
deep = np.zeros(N)
for i in range(N):                                                                       # nothing goes through the thing on the way to it: every finger, every frame
    for k, q in enumerate(digits(i)):
        for a, b in zip(q[:-1], q[1:]):
            m = (a + np.linspace(0, 1, 8)[:, None] * (b - a) - F["cup"][i]) @ PO[i]
            inside = (m[:, 2] > 0) & (m[:, 2] < H_)
            deep[i] = max(deep[i], *(np.where(inside, R_ + (THUMB if k == 4 else FING[k])[2] - np.hypot(m[:, 0], m[:, 1]), 0) * 1000))
print("fingers through the cup:", "none ok" if deep.max() < 3 else f"MEND {deep.max():.0f} mm, frames {np.nonzero(deep > 3)[0][[0, -1]]}")
print("the cup in the hand slides:", f"{slip:.1f} mm", "ok" if slip < 2 else "MEND")
move.hovers({"hand": np.stack([[X["hand"][i]] + [q[3] for q in digits(i)[:4]] for i in range(N)])}, [("table", np.tile((-.6, -.5, TABLE - .02), (N, 1)), np.tile((.6, -.5, TABLE - .02), (N, 1)), .36)], FPS, .5, works={"hand": (FR(1.0), FR(7.3))})
sheet(range(0, N, 8), "strip.jpg")
sheet(range(FR(1.35), FR(1.35) + 25), "grip.jpg", eye=(.42, -1.02, 1.12), aim=(-.14, -.36, .79), lens=62, fine=.0045)
if "film" in sys.argv:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "960x600", "-r", str(FPS), "-i", "-", "-pix_fmt", "yuv420p", "-crf", "18", os.path.join(OUT, "drink.mp4")], stdin=subprocess.PIPE)
    for i in range(N):
        p.stdin.write(picture(i, (960, 600)).convert("RGB").tobytes())
    p.stdin.close()
    p.wait()
