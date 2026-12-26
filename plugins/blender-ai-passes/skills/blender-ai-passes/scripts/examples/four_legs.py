"""A four-legged runner in grey, from the kit alone: gallop, brake with a skid, a short walk, a turn, a trot. Movement stage only (numpy), no Blender.
    python four_legs.py out_folder          -> strip.jpg, run.mp4 (with ffmpeg), the checks in the terminal
Read it for the ORDER, not for the dog: way and speed -> gaits -> feet -> the last piece of each leg -> trunk riding on them -> legs solved between trunk and feet -> what hangs -> picture -> checks.
Another animal: other bones (read off a side photo of it standing), other gaits and speeds, other angles in soles(). What acts, looks, sniffs, carries comes on top: experts/motion/README.md."""
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image  # noqa: E402

from kit import act, grey, move  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
FPS, LEG = 24, .52                                                                      # height of the hips, metres
c = move.Clock(8, FPS)
t, n = c.t, len(c.t)

# the way: speed over time, then the turn. It brakes BEFORE it turns
v = move.spring(np.interp(t, [0, 2.4, 3.1, 4.3, 5.2, 8], [6.3, 6.3, .9, .9, 2.6, 2.6])[:, None], c.dt, 2.5, 1.)[:, 0]
turn = move.trace(c, {0: 0., 3.2: 0., 3.9: 70., 4.6: 150., 5.2: 180., 8: 184.})
h = np.radians(turn)
way = np.c_[np.cumsum(np.c_[np.cos(h), np.sin(h)] * v[:, None], 0) * c.dt, 0 * t, h]

# the feet: one list of gaits for legs and trunk alike
GAITS = [(0, "gallop"), (2.6, "walk"), (4.7, "trot")]
gal = np.clip((2.9 - t) / .5, 0, 1)
stride = np.interp(v, [0, 1, 2.6, 6.3], [.5, .75, 1.2, 2.35])
HOME = [(.27, .1), (.27, -.1), (-.29, .1), (-.29, -.1)]                                 # front left, front right, back left, back right
F, on, P = move.gait(c, way, HOME, stride, GAITS, leg=LEG, lift=.16, trail=[.1, .1, .8, .8], past=[.12, .12, 0, 0], skids=[(0, 2.75, .45, .3), (1, 2.8, .35, .3)], uneven=.04)
FRONT = dict(stand=60, peel=100, hang=60, reach=25, off=.45, heel=False)
BACK = dict(stand=40, peel=85, hang=35, reach=25, off=.45, heel=False)
paws = [move.soles(c, F[:, k], on[:, k], h, .09, **(FRONT if k < 2 else BACK)) for k in range(4)]

# the trunk rides on them. The brake: weight back, rump down, chest after it
T = move.trunk(c, P, LEG, GAITS)
low = move.trace(c, {0: 0., 2.4: 0., 2.75: 1., 3.05: .8, 3.4: .1, 3.8: 0., 8: 0.})
lean = move.follow(c, np.gradient(v, c.dt), -.012, 0, 2.2, .8)                          # it leans against what slows it
bank = move.spring((v * np.gradient(h, c.dt) / 9.81)[:, None], c.dt, 2., .9)[:, 0]
look = move.trace(c, {0: 0., 2.9: 0., 3.2: 38., 3.9: 42., 4.6: 24., 5.2: 0., 6: -14., 6.5: -10., 7: 16., 7.5: 5., 8: 0.})       # the head turns before the body does
nod = 24 + 6 * move.unrest(t, 5, 1, .6) - 14 * low - 10 * gal
back_yaw = move.shift(h[:, None], c.dt, .16)[:, 0]                                      # the rump follows the shoulders round


def d(yaw, el):
    return np.stack([np.cos(yaw) * np.cos(el), np.sin(yaw) * np.cos(el), np.sin(el)], -1)


up = np.array([0, 0, 1.])
o = way[:, :3] * (1, 1, 0) + (LEG - .02 + T["rise"])[:, None] * up - d(h, 0 * h) * lean[:, None] + T["sway"][:, None] * d(h + np.pi / 2, 0 * h) + np.sin(bank)[:, None] * .3 * d(h + np.pi / 2, 0 * h)
b, pit = T["bend"] / 24, np.radians(T["pitch"])
sho = o + d(h, pit) * (.27 - .04 * b)[:, None] - (.07 * low)[:, None] * up
hip = o - d(back_yaw, pit) * (.29 - .05 * b)[:, None] - (.13 * low)[:, None] * up
mid = .5 * (sho + hip) + (.02 + .08 * b)[:, None] * up
neck = sho + d(h + np.radians(.5 * look), np.radians(nod + 14)) * .24
nose = neck + d(h + np.radians(look), np.radians(nod - 38)) * .2
J = dict(shoulders=sho, hips=hip, back=mid, head=neck, nose=nose)
legs = []
for k in range(4):
    side = d((h if k < 2 else back_yaw) + np.pi / 2, 0 * h) * HOME[k][1] * .8
    top, ahead, L = (sho if k < 2 else hip) + side, d(h, 0 * h), (.15, .17, .19) if k < 2 else (.2, .2, .16)
    far = ((paws[k][0] - top) * ahead).sum(1)                                           # the shoulder blade glides over the ribs, the pelvis turns: half the reach of a runner comes from there
    top = top + ahead * np.clip((.34 if k < 2 else .2) * far, -.1, .1)[:, None] - up * (np.clip(np.abs(far) - .2, 0, .1) * .3)[:, None]
    Q = np.array([act.leg3(top[i], paws[k][0][i], *L, -ahead[i] if k < 2 else ahead[i]) for i in range(n)])
    legs.append((top, Q[:, 0], Q[:, 1], Q[:, 2], Q[:, 2] + paws[k][1] - paws[k][0]))
    J[f"paw{k}"] = legs[k][4]
rest = d(back_yaw + np.pi, np.radians(12 + T["tail"] * .6 + 40 * low))
tail = move.chain(c, hip - d(back_yaw, 0 * h) * .06, [.09] * 4, lambda i: np.repeat(rest[i][None], 4, 0), stiff=.35, air=2.)
J["tail"] = tail[:, -1]

X = {k: c.frames(x) for k, x in J.items()}
Lg = [[c.frames(q) for q in l] for l in legs]
Tl, at = c.frames(tail), c.frames(move.shift(move.spring(way[:, :2], c.dt, 1.2, 1.), c.dt, -.2))


def picture(i, size=(480, 270)):
    a = np.array([*at[i], .33])
    g = lambda k: X[k][i]
    G = [grey.tube(g("hips"), g("back"), .10, .11, 1300), grey.tube(g("back"), g("shoulders"), .11, .13, 1300), grey.tube(g("shoulders"), g("head"), .095, .065, 700), grey.tube(g("head"), g("nose"), .065, .03, 600)]
    G += [grey.tube(Tl[i, q], Tl[i, q + 1], .03 - .005 * q, .025 - .005 * q, 200) for q in range(len(Tl[i]) - 1)]
    for k, l in enumerate(Lg):
        for (p, q), r, s in zip(zip(l, l[1:]), (.06, .045, .03, .022), (.045, .03, .022, .026)):
            G.append(grey.tube(p[i], q[i], r, s, 380, tone=.85 if k % 2 else .5))
    return grey.Look(a + (0, -5.2, .7), a, lens=70, size=size, ground=0.)(G, text=str(i))


os.makedirs(OUT, exist_ok=True)
N = len(X["hips"])
pick = range(0, N, 6)
W = Image.new("RGB", (4 * 480, -(-len(pick) // 4) * 270))
for q, i in enumerate(pick):
    W.paste(picture(i).convert("RGB"), (q % 4 * 480, q // 4 * 270))
W.save(os.path.join(OUT, "strip.jpg"), quality=88)
fr = lambda x: c.frames(x)
slid = [i for i in range(int(2.5 * FPS), int(3.4 * FPS))]
move.audit(X, FPS, middle=("hips", "shoulders"), planted={f"paw{k}": (fr(paws[k][1]), fr(on[:, k:k + 1])[:, 0]) for k in range(4)}, slides={f"paw{k}": [(slid[0], slid[-1])] for k in (0, 1)})
short = np.stack([np.linalg.norm(legs[k][3] - paws[k][0], axis=1) * (on[:, k] > .5) for k in range(4)], 1)              # in the air a leg may stay short of its aim, on the ground never
print("standing legs reach their feet:", "ok" if short.max() < .02 else "MEND " + ", ".join(f"paw{k} {short[:, k].max() * 100:.0f} cm short at frame {short[:, k].argmax() // c.sub}" for k in range(4)))
np.savez(os.path.join(OUT, "run.npz"), at=at, tail=Tl, h=fr(h[:, None])[:, 0], back_yaw=fr(back_yaw[:, None])[:, 0], look=fr(look[:, None])[:, 0], legs=np.stack([np.stack(l, 1) for l in Lg], 1), **{k: X[k] for k in ("hips", "back", "shoulders", "head", "nose")})      # the movement by itself: joints on every frame, which is all a body needs (body_on.py)
if "film" in sys.argv:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "960x540", "-r", str(FPS), "-i", "-", "-pix_fmt", "yuv420p", "-crf", "18", os.path.join(OUT, "run.mp4")], stdin=subprocess.PIPE)
    for i in range(N):
        p.stdin.write(picture(i, (960, 540)).convert("RGB").tobytes())
    p.stdin.close()
    p.wait()
