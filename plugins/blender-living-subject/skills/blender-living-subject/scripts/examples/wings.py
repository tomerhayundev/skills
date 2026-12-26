"""A bird that sits, leaves, flies and lands, in grey, from the kit alone: from one post to the next, take-off, a few beats, a glide, the brake, the landing, the wings put away. Movement stage only.
    python wings.py out_folder [film]      -> strip.jpg, leave.jpg, land.jpg (every frame of the two moments that matter), fly.mp4, the checks in the terminal
Read it for the ORDER: the way through the air first, with a pace of its own -> how the body stands in the air (it follows from the pace: slow = upright, fast = flat) -> how often it beats (much when it must rise or brake, nothing when it glides) -> the wings
-> what each beat does to the body -> the legs -> the head, which stays level and quiet through all of it -> tail -> picture -> checks. The sizes are a gull's; a smaller bird beats quicker (hertz go with 1 / the square root of the wing's length, or faster)."""
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image  # noqa: E402

from kit import act, grey, move  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
FPS, UP = 24, np.array([0, 0, 1.])
c = move.Clock(8.4, FPS)
t, n = c.t, len(c.t)
BONES = (.125, .150, .30)                                                                # metres: upper arm, forearm, hand with its feathers
SHANK, FOOT = .075, .060                                                                 # the leg that is seen; its thigh is inside the body
A, B = np.array([-5.6, 0, 1.0]), np.array([5.4, .5, 1.12])                                # the tops of the two posts
SET, OFF, TOUCH = 1.80, 2.04, 4.98                                                       # it sinks into its legs, the feet leave, the feet arrive
tr = lambda d, soft=12.: move.trace(c, d, soft=soft)

# ---- the way: how fast, how high, how far aside. The pace is scaled so that the way ends on the post
pace = np.maximum(tr({0: 0., OFF - .10: 0., OFF: 1.6, OFF + .35: 3.6, OFF + .9: 6.0, OFF + 1.3: 6.5, 3.9: 6.2, 4.25: 5.3, 4.6: 3.0, 4.85: 1.2, TOUCH: .45, TOUCH + .12: 0., 9.: 0.}, 9.), 0) * (t < TOUCH + .2)
way = np.cumsum(pace) * c.dt
way /= way[-1]
rise = tr({0: 0., OFF: .02, OFF + .12: .10, OFF + .3: .24, OFF + .7: .62, OFF + 1.2: .88, 3.75: .84, 4.1: .50, 4.4: .16, 4.65: .02, 4.85: .05, TOUCH: .012, TOUCH + .1: 0., 9.: 0.}, 9.)      # it comes in BELOW the post and rises onto it: the last speed is spent on height
aside = -1.15 * np.sin(np.pi * way) ** 2 * (1 - .35 * way)
P = A + (B - A) * way[:, None] + np.stack([0 * t, aside, rise], 1)
V = np.gradient(P, c.dt, axis=0)
flying = np.clip((t - OFF) / .10, 0, 1) * np.clip((TOUCH + .02 - t) / .10, 0, 1)
v = np.linalg.norm(V, axis=1)
head_to = np.where(v[:, None] > 1., V, 0)
yaw0 = np.degrees(np.arctan2(V[:, 1], np.maximum(V[:, 0], .3)))
yaw = move.follow(c, yaw0 * flying, 1., 0., 2.5, .9) + tr({0: 24., .9: 24., 1.25: 4., SET: 0., 3: 0., TOUCH: 0., 5.7: 0., 6.2: -14., 7.4: -16., 7.7: -34., 9: -34.})
turn = np.gradient(np.unwrap(np.arctan2(V[:, 1], np.maximum(V[:, 0], .3))), c.dt) * v * flying
bank = move.follow(c, np.degrees(np.arctan2(turn, 9.81)), 1., -.08, 3., .8)                 # it leans into the bend, a moment before it turns

# ---- how it stands in the air: slow is upright, fast is flat; the brake is the most upright of all
perch = 22.
pitch = tr({0: perch, 1.2: perch + 5, SET: 8., SET + .12: 4., OFF: 46., OFF + .25: 42., OFF + .8: 16., OFF + 1.3: 6., 3.9: 3., 4.2: 10., 4.45: 34., 4.7: 58., TOUCH - .03: 54., TOUCH + .16: 14., TOUCH + .42: 30., TOUCH + .8: 19., 6.6: perch, 7.4: perch + 7, 9: perch}, 10.)

# ---- how often and how wide it beats; between the beats it holds its wings and lets go of height
hz = tr({0: 0., OFF - .16: 0., OFF - .12: 4.6, OFF + .5: 4.4, OFF + 1.0: 3.4, OFF + 1.35: 2.9, OFF + 1.45: 0., 4.32: 0., 4.38: 4.8, TOUCH: 5., TOUCH + .06: 3., TOUCH + .16: 0., 9: 0.}, 30.)
ph = np.cumsum(np.maximum(hz, 0)) * c.dt
wide = tr({0: 120., OFF + .4: 132., OFF + .9: 84., OFF + 1.35: 62., OFF + 1.6: 10., 4.15: 10., 4.40: 96., 4.8: 108., TOUCH: 70., TOUCH + .16: 14., 9: 14.})
middle = tr({0: 14., OFF + .5: 14., OFF + 1.3: 10., OFF + 1.6: 7., 4.1: 9., 4.35: 22., TOUCH: 34., TOUCH + .14: 62., TOUCH + .5: 58., TOUCH + 1.: 34., TOUCH + 1.5: 10., 9: 0.})
lean = tr({0: 34., OFF + .5: 30., OFF + 1.1: 8., 3.9: 4., 4.35: 20., TOUCH: 34., 9: 20.})                             # the stroke's own slant against the body: forwards and down at the start
shut = {s: tr({0: 1., OFF - .24 + d: 1., OFF - .10: .06, OFF: 0., TOUCH + .14 + d: 0., TOUCH + .40 + d: .36, TOUCH + .66 + d: .48, TOUCH + 1.02 + d: .80, TOUCH + 1.20: .97, TOUCH + 1.34: .92, TOUCH + 1.5 + d: 1., 9: 1.}, 16.) for s, d in (("R", 0.), ("L", .05))}      # opened in an eighth of a second, put away in four times as long, from above: they stay up over the back and sink last, one side a moment after the other
shut = {s: np.clip(q, 0, 1) for s, q in shut.items()}

# ---- what a beat does to the body: up and nose down while the wings go down, sinking while they come up. In flight only
beat = np.cos(2 * np.pi * (ph - .30)) * np.clip(hz / 3., 0, 1) * flying
lift = move.spring(beat, c.dt, 6., .8)
P = P + (.016 * lift * (4.6 / np.maximum(hz, 2.6)) ** 1.5)[:, None] * UP
pitch = pitch - 3.5 * lift

# ---- the frame of the body
life = move.life(c, 11, 2., busy=[(SET - .1, TOUCH + .9)])
yw, pt, bk = np.radians(yaw + 5 * life["seat"][:, 0] * 10), np.radians(pitch), np.radians(bank)
fw0 = np.stack([np.cos(yw), np.sin(yw), 0 * t], 1)
sd0 = np.stack([np.sin(yw), -np.cos(yw), 0 * t], 1)                                       # to its right
fw = fw0 * np.cos(pt)[:, None] + UP * np.sin(pt)[:, None]
up0 = UP * np.cos(pt)[:, None] - fw0 * np.sin(pt)[:, None]
sd = sd0 * np.cos(bk)[:, None] + up0 * np.sin(bk)[:, None]
up = up0 * np.cos(bk)[:, None] - sd0 * np.sin(bk)[:, None]

# ---- on the post: legs. The body hangs on them before it leaves and falls into them when it arrives
legs = tr({0: .098, 1.2: .101, SET: .096, SET + .15: .052, OFF - .02: .122, OFF + .1: .11, TOUCH - .05: .118, TOUCH + .10: .060, TOUCH + .32: .100, TOUCH + .6: .092, TOUCH + 1.0: .099, TOUCH + 1.24: .093, TOUCH + 1.55: .099, 7.5: .098, 7.8: .090, 9: .092}, 14.)
sit = P + UP * legs[:, None] - fw0 * (.012 + .02 * np.sin(pt))[:, None] + fw0 * tr({0: 0., SET: .0, OFF - .05: .055, OFF + .1: 0., TOUCH - .02: -.035, TOUCH + .14: .035, TOUCH + .42: -.014, TOUCH + .7: .006, TOUCH + 1.05: -.008, TOUCH + 1.3: .007, TOUCH + 1.6: 0., 7.55: 0., 7.9: .012, 9: .009}, 14.)[:, None]     # over its feet, thrown forward, caught, brought back
body = sit + .10 * life["seat"] * (1, 1, 0) + .0022 * life["breath"][:, None] * UP
FEET, KNEE = {}, {}
for s, q in (("R", 1), ("L", -1)):
    post = np.where((t < 3.5)[:, None], A + np.array([0, -.030 * q, 0]), B + np.array([0, -.030 * q, 0]) + np.array([.012 * q, 0, 0]))
    on = np.where(t < 3.5, np.clip((OFF + .02 - t) / .02, 0, 1), np.clip((t - TOUCH + .015 * q) / .02, 0, 1))
    hip = body - fw * .045 + sd * .030 * q - up * .035
    tuck = move.follow(c, tr({0: 0., OFF + .04: 0., OFF + .45: 1., 4.28: 1., 4.62: 0., 9: 0.}), 1., .02 * (q + 1), 5., .8)
    hang = hip + (SHANK + FOOT) * .93 * act.unit(np.array([1., 0, 0])) * 0 + (.93 * (SHANK + FOOT)) * ((1 - tuck)[:, None] * (.55 * fw0 * (t > 3.5)[:, None] - .35 * fw0 * (t < 3.5)[:, None] - .83 * UP) + tuck[:, None] * (-fw * .97 - .12 * up))
    near = move.shift(on, c.dt, 0.)
    g = np.where(t < 3.5, near, np.clip((t - TOUCH + .16) / .16, 0, 1) ** 2)[:, None]      # the last moment before the touch the feet already reach for the post
    foot = hang * (1 - g) + post * g
    X_ = [act.elbow(hip[i], foot[i], SHANK, FOOT, -fw0[i] - .4 * UP) for i in range(n)]
    KNEE[s], FEET[s] = np.stack([x[0] for x in X_]), np.stack([x[1] for x in X_])
    FEET[s + "at"], FEET[s + "on"] = post, on

# ---- head: a bird holds its picture of the world still. In flight level, however the body stands; when it lands the head stays in the air and the body swings under it; sitting it looks in jerks
look = move.Track((-20., 0.), move.law((60, .13), .6), skew=.35)
for b, w in ((.25, (28., -4.)), (.72, (-34., 3.)), (1.05, (6., -7.)), (1.42, (0., 2.)), (SET, (0., 0.)), (5.62, (34., 5.)), (6.02, (-30., -3.)), (6.62, (-48., 6.)), (7.05, (12., -6.)), (7.62, (48., 2.)), (8.06, (20., -4.))):
    look.go(w, begin=b)
lk = move.spring(look(t), c.dt, 11., .8)
neck = body + fw * .105 + up * .035
want = neck + (fw0 * .055 + UP * .062) * 1. + (UP + .5 * fw0) * tr({0: 0., .55: .004, .9: .014, 1.3: .003, SET: 0., TOUCH + .8: 0., 5.98: .020, 6.35: .017, 6.72: .002, 7.3: -.004, 7.55: .012, 8.0: .004, 9: .010})[:, None]
want = want * (1 - flying[:, None] * .6) + (neck + fw0 * .085 + UP * .022) * flying[:, None] * .6
quiet = move.spring(want - P, c.dt, 3.2, .9) + (P - (.016 * lift * (4.6 / np.maximum(hz, 2.6)) ** 1.5)[:, None] * UP * .85)     # it follows the way, not the shaking
head = quiet
hy, hp = np.radians(yaw + lk[:, 0]), np.radians(lk[:, 1])
face = np.stack([np.cos(hy) * np.cos(hp), np.sin(hy) * np.cos(hp), np.sin(hp)], 1)

# ---- tail: spread and pressed down where air has to be held, shut and in line in flight; it balances the landing
fan = tr({0: 7., OFF - .1: 7., OFF + .05: 34., OFF + .6: 22., OFF + 1.2: 10., 3.95: 12., 4.35: 40., TOUCH: 44., TOUCH + .35: 14., TOUCH + .8: 7., 9: 7.})
dip = tr({0: 4., SET + .1: 16., OFF: 22., OFF + .5: 8., OFF + 1.2: 0., 4.2: 4., 4.6: 30., TOUCH: 34., TOUCH + .18: -2., TOUCH + .42: 20., TOUCH + .66: 0., TOUCH + .85: 8., 6.6: 4., 9: 4.}, 14.) + move.drag(c, pitch, 4., .3, .25)
root = body - fw * .125 + up * .005
tail = -fw * np.cos(np.radians(dip))[:, None] - up * np.sin(np.radians(dip))[:, None]

# ---- the wings
WX, WF = {}, {}
for s, q in (("R", 1), ("L", -1)):
    S = body + fw * .055 + sd * .040 * q + up * .030
    got = [act.wing(S[i], ph[i], *BONES, out=sd[i] * q, front=fw[i], up=up[i], amp=wide[i], mid=middle[i], fold=.52 * min(1, hz[i] / 3.) if hz[i] > 0 else 0., shut=shut[s][i], tilt=lean[i] * (1 - shut[s][i])) for i in range(0, n)]
    WX[s], WF[s] = np.stack([x[0] for x in got]), np.stack([x[1] for x in got])

X = {k: c.frames(x) for k, x in dict(body=body, head=head, tail=root + .15 * tail, tip_right=WX["R"][:, 3], tip_left=WX["L"][:, 3], wrist_right=WX["R"][:, 2], foot_right=FEET["R"], foot_left=FEET["L"]).items()}
pick = lambda q: q[::c.sub][:len(X["body"])]
Q = {k: pick(x) for k, x in dict(fw=fw, up=up, sd=sd, face=face, neck=neck, root=root, tail=tail, fan=fan, kR=KNEE["R"], kL=KNEE["L"], hR=body - fw * .045 + sd * .030 - up * .035, hL=body - fw * .045 - sd * .030 - up * .035, WR=WX["R"], WL=WX["L"], FR=WF["R"], FL=WF["L"], P=P, v=v, hz=hz, ph=ph).items()}
N = len(X["body"])
w = np.hanning(int(.7 / c.dt) | 1)
cam = c.frames(np.stack([np.convolve(np.pad(P[:, k], len(w) // 2, mode="edge"), w / w.sum(), mode="valid") for k in range(3)], 1) * (1, .4, .85) + (0, 0, .22))      # an operator who knows the bird: a little early, a little late, never tied to it


def feathers(W, F, tone):
    """The wing as a sheet: the front edge along the bones, the back edge where the feathers end."""
    front, rear = [], []
    for j in range(3):
        for u in np.linspace(0, 1, 6)[(1 if j else 0):]:
            d = F[j] if j == 2 else act.unit(F[j] * (1 - .5 * u) + F[j + 1] * .5 * u)
            chord = (.135 + .02 * u, .155 - .015 * u, .14 * (1 - u ** 1.8) + .012)[j]
            if j == 2:
                d = act.unit(d * (1 - .8 * u) + act.unit(W[3] - W[2]) * .8 * u)
            p = W[j] + (W[j + 1] - W[j]) * u
            front.append(p)
            rear.append(p + d * chord)
    m = len(front)
    return grey.mesh(np.array(front + rear), [[a, a + 1, m + a + 1, m + a] for a in range(m - 1)], .0065, tone, both=True)


def picture(i, size=(480, 300), lens=50, far=2.9, eye=None, aim=None):
    g, q = (lambda k: X[k][i]), (lambda k: Q[k][i])
    G = [grey.tube(p * (1, 1, 0), p - .012 * UP, .045, .045, 2200, .42, caps=False) for p in (A, B)]
    b, f, u = g("body"), q("fw"), q("up")
    R = np.stack([f, q("sd"), u], 1)
    G += [grey.place(grey.ball((.150, .066, .068), (-.005, 0, 0), 2600, .82), R, b), grey.tube(b + .09 * f + .02 * u, g("head") - .02 * q("face"), .046, .032, 700, .86), grey.ball(.036, g("head"), 700, .9)]
    G += [grey.tube(g("head") + .026 * q("face") - .004 * UP, g("head") + .080 * q("face") - .012 * UP, .011, .004, 160, .3), grey.ball(.0065, g("head") + .022 * q("face") + .026 * np.cross(UP, q("face")) + .010 * UP, 60, .05), grey.ball(.0065, g("head") + .022 * q("face") - .026 * np.cross(UP, q("face")) + .010 * UP, 60, .05)]
    e = np.radians(q("fan")) * np.linspace(-1, 1, 7)
    edge = [q("root") + .165 * (q("tail") * np.cos(a) + q("sd") * np.sin(a)) for a in e]
    G.append(grey.mesh(np.array([q("root") - .02 * q("sd"), q("root") + .02 * q("sd")] + edge), [[0, 2 + k, 3 + k] for k in range(3)] + [[1, 2 + k, 3 + k] for k in range(3, 6)] + [[0, 1, 5]], .006, .8, both=True))
    G += [feathers(Q["W" + s][i], Q["F" + s][i], .62) for s in "RL"]
    for s in "RL":
        W = Q["W" + s][i]
        G += [grey.tube(a, d, r, r * .7, 240, .7) for a, d, r in zip(W[:-1], W[1:], (.017, .012, .008))]
        ft = g("foot_right" if s == "R" else "foot_left")
        G += [grey.tube(q("h" + s), q("k" + s), .010, .006, 90, .35), grey.tube(q("k" + s), ft, .005, .005, 90, .35)]
        toes = act.unit(f * (1, 1, .2)) if Q["v"][i] < 1.2 else act.unit(ft - q("k" + s))
        G += [grey.tube(ft, ft + .036 * toes + w * q("sd") * .016, .004, .003, 40, .35) for w in (-1, 0, 1)]
    e_, a_ = (cam[i] + np.array([.35, -far, .15]), cam[i] - (0, 0, .06)) if eye is None else (np.asarray(eye, float), np.asarray(aim, float))
    return grey.Look(e_, a_, lens=lens, size=size, ground=0.)(G, text=str(i))


def sheet(which, name, cols=5, **k):
    M = Image.new("RGB", (cols * 480, -(-len(which) // cols) * 300))
    for a, i in enumerate(which):
        M.paste(picture(i, **k).convert("RGB"), (a % cols * 480, a // cols * 300))
    M.save(os.path.join(OUT, name), quality=88)


os.makedirs(OUT, exist_ok=True)
FR = lambda s: round(s * FPS)
air = slice(FR(OFF) + 2, FR(TOUCH) - 1)
short = max(np.linalg.norm(X["foot_right" if s == "R" else "foot_left"][k] - (A if k < N // 2 else B) - (0, -.03 * q, 0)) for s, q in (("R", 1), ("L", -1)) for k in list(range(0, FR(OFF) - 1)) + list(range(FR(TOUCH) + 2, N))) * 100
print("feet on the post while it sits:", "ok" if short < 1.6 else f"MEND {short:.1f} cm off")
low = min(Q["W" + s][air][:, :, 2].min() for s in "RL")
print(f"wing tips above the ground: {low:.2f} m", "ok" if low > .05 else "MEND")
glide = Q["hz"] < .3
sink = np.gradient(X["body"][:, 2], 1 / FPS)
gl = np.zeros(N, bool)
gl[air] = glide[air]
print(f"no beat, no height: while it glides it sinks {-sink[gl].mean():.2f} m a second", "ok" if sink[gl][3:].max() < .25 else "MEND: it rises without beating")
beats = Q["ph"][-1]
print(f"{beats:.1f} beats; at its fastest {Q['v'].max():.1f} m a second; leans up to {np.abs(bank).max():.0f} degrees in the bend")
hv = np.abs(np.diff(X["head"], 2, axis=0)).sum(1)[air].mean() / np.abs(np.diff(X["body"], 2, axis=0)).sum(1)[air].mean()
print(f"the head shakes {hv:.2f} times as much as the body", "ok" if hv < .8 else "MEND: a bird keeps its head still")
for name, a, b in (("sits", 0, FR(SET)), ("leaves, flies, lands", FR(SET) + 5, FR(TOUCH) + 3), ("settles and sits", FR(TOUCH) + 3, N)):      # act by act: beside a flight every small act would count as standing still
    print(name, end=": ")
    move.audit({k: X[k][a:b] for k in ("body", "head", "tail")}, FPS, middle=("body",), first=a, hits=[q - a for q in (FR(OFF), FR(TOUCH), FR(TOUCH) + 1)], passive=("tail",))
sheet(range(0, N, 8), "strip.jpg")
sheet(range(FR(SET), FR(SET) + 20), "leave.jpg", far=1.9)
sheet(range(FR(4.25), FR(4.25) + 30), "land.jpg", far=1.9)
if "film" in sys.argv:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "960x600", "-r", str(FPS), "-i", "-", "-pix_fmt", "yuv420p", "-crf", "18", os.path.join(OUT, "fly.mp4")], stdin=subprocess.PIPE)
    for i in range(N):
        p.stdin.write(picture(i, (960, 600)).convert("RGB").tobytes())
    p.stdin.close()
    p.wait()
