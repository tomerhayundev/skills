"""Stage 4 on top of stage 2: one continuous body grown round a finished movement. Here the runner of four_legs.py; anything whose joints are known on every frame goes the same way. numpy only.
    python four_legs.py out_folder;  python body_on.py out_folder [film]          -> body.jpg, body.mp4, body.npz (skin on every frame, for Blender: kit/skinned.py)
The ORDER: bones as (from, to, side) on every frame -> the SAME bones standing at rest, same lengths -> flesh at rest: what fills this body (ribs, belly, haunch, neck, muzzle), not one sausage per bone -> skin, weights -> pose -> loose parts late -> checks -> picture.
Another being: other volumes, read off photos from the side, the front and above: where is it deep, where narrow, where does bone lie right under the skin (knee, heel, wrist, brow), where does it hang."""
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image  # noqa: E402

from kit import act, flesh, grey  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
FPS = 24
D = dict(np.load(os.path.join(OUT, "run.npz")))
N = len(D["hips"])
Y, Z = np.array([0, 1., 0]), np.array([0, 0, 1.])
flat = lambda a: np.stack([np.cos(a), np.sin(a), 0 * a], -1)
left, rump, brow = (flat(a + np.pi / 2) for a in (D["h"], D["back_yaw"], D["h"] + np.radians(D["look"])))

def rope(p, n):
    """A chain of few links drawn as a smooth line with n links: corners cut twice, then even steps. A tail with four links has four corners; a real one has none."""
    for _ in range(3):
        p = np.concatenate([p[:, :1], np.stack([.75 * p[:, :-1] + .25 * p[:, 1:], .25 * p[:, :-1] + .75 * p[:, 1:]], 2).reshape(len(p), -1, 3), p[:, -1:]], 1)
    s = np.concatenate([np.zeros((len(p), 1)), np.cumsum(np.linalg.norm(np.diff(p, axis=1), axis=2), 1)], 1)
    return np.stack([np.stack([np.interp(np.linspace(0, a[-1], n + 1), a, q[:, k]) for k in range(3)], 1) for a, q in zip(s, p)])


TAIL = 9
D["tail"] = rope(D["tail"], TAIL)

# ---- bones: name -> (from, to, side), first on every frame of the movement
bones = dict(loin=(D["hips"], D["back"], rump), ribs=(D["back"], D["shoulders"], left), neck=(D["shoulders"], D["head"], (left + brow) / 2), head=(D["head"], D["nose"], brow))
for k in range(4):
    for j in range(4):
        bones[f"leg{k}{j}"] = (D["legs"][:, k, j], D["legs"][:, k, j + 1], left if k < 2 else rump)
for j in range(TAIL):
    bones[f"tail{j}"] = (D["tail"][:, j], D["tail"][:, j + 1], rump)

# ---- the same bones standing still, facing +x, lengths taken from the movement so nothing has to stretch
long = {k: float(np.median(np.linalg.norm(b - a, axis=1))) for k, (a, b, _) in bones.items()}
go = lambda deg: np.array([np.cos(np.radians(deg)), 0, np.sin(np.radians(deg))])
rest, hip = {}, np.array([-.26, 0, .50])
mid = hip + long["loin"] * go(6)
sho = mid + long["ribs"] * go(-4)
poll = sho + long["neck"] * go(42)
for k, a, b in (("loin", hip, mid), ("ribs", mid, sho), ("neck", sho, poll), ("head", poll, poll + long["head"] * go(-20))):
    rest[k] = (a, b, Y)
for k in range(4):
    top = (sho if k < 2 else hip) + Y * (.08 if k % 2 == 0 else -.08) + (-.02 if k < 2 else 0) * Z
    at = [long[f"leg{k}{j}"] for j in range(4)]
    foot = np.array([top[0] + (.0 if k < 2 else -.07), top[1], .012])
    a, b, c_ = act.leg3(top, foot, *at[:3], -go(0) if k < 2 else go(0))[:3]
    pts = [top, a, b, c_, c_ + at[3] * go(0)]
    for j in range(4):
        rest[f"leg{k}{j}"] = (pts[j], pts[j + 1], Y)
p = hip + (-.06, 0, 0)
for j in range(TAIL):
    q = p + long[f"tail{j}"] * go(180 + 35 + 3 * j)
    rest[f"tail{j}"] = (p, q, Y)
    p = q

# ---- flesh at rest. What is deep, what is narrow; the middle first, then one side, then its mirror image
F = flesh.Flesh()
F.limb(hip + (-.02, 0, -.03), mid + (0, 0, -.035), .072, .074).limb(mid + (0, 0, -.035), sho + (-.02, 0, -.03), .074, .078, melt=.05)                                            # the back: one long beam
F.ball(sho + (-.13, 0, -.105), (.20, .092, .135), melt=.05).ball(mid + (-.04, 0, -.05), (.20, .080, .085), melt=.06).ball(hip + (-.01, 0, -.045), (.12, .082, .080), melt=.06)          # chest deep, waist drawn up, rump
F.limb(sho + (-.05, 0, -.03), poll, .090, .056, melt=.05).limb(sho + (.0, 0, -.12), poll + (.0, 0, -.05), .060, .036, melt=.05)                                                  # the neck is a wedge: it starts at the breast bone, not in the shoulders
H = go(-20)
up = np.cross(H, Y)
F.ball(poll + .045 * H + .012 * up, (.070, .052, .050), act.between(np.array([1., 0, 0]), H), melt=.03).limb(poll + .08 * H - .004 * up, poll + .185 * H - .012 * up, .036, .023, melt=.030).ball(poll + .197 * H - .004 * up, .0125, melt=.008)
F.limb(poll + .05 * H - .030 * up, poll + .165 * H - .034 * up, .022, .013, melt=.012)                                                                                              # skull, muzzle, nose, jaw
F.rope([rest["tail0"][0]] + [rest[f"tail{j}"][1] for j in range(TAIL)], np.linspace(.025, .009, TAIL + 1), melt=.02)
one = len(F.q)
ear = poll + .018 * H + .045 * Y + .030 * up
tip = ear + np.array([-.030, .034, -.070])
F.ball(poll + .080 * H + .030 * Y + .027 * up, (.022, .012, .010), act.between(np.array([1., 0, 0]), H), melt=.014)                         # the brow: an eye lies under a roof
F.ball(poll + .060 * H + .034 * Y - .008 * up, (.030, .014, .020), melt=.02)                                                               # cheek
F.ball(poll + .093 * H + .0375 * Y + .010 * up, .0125, melt=.007).cut()                                                                     # the socket
F.limb(ear, tip, .034, .020, melt=.014, flat=(Y + .45 * Z, .45))
a, b, c_, d_, e = [rest[f"leg0{j}"][0] for j in range(4)] + [rest["leg03"][1]]
F.limb(a + (-.045, -.012, .055), a + (.0, 0, -.03), .040, .052, melt=.05, flat=(Y, .55)).limb(a, b, .052, .034, melt=.04).limb(b, c_, .038, .022, melt=.02).limb(c_, d_, .0225, .019, melt=.004).limb(d_ + (.0, 0, .004), e, .021, .018, melt=.008).ball(e - (.026, 0, -.006), (.028, .023, .017), melt=.012)      # blade, upper arm, forearm, pastern, paw
a, b, c_, d_, e = [rest[f"leg2{j}"][0] for j in range(4)] + [rest["leg23"][1]]
F.limb(a + (.0, -.012, -.045), b + (0, 0, .01), .080, .044, melt=.07, flat=(Y, .62)).limb(a + (-.055, -.008, -.05), b + (-.045, 0, .02), .050, .030, melt=.05, flat=(Y, .7)).limb(b, c_, .047, .021, melt=.03).limb(c_ + (-.012, 0, .012), c_, .015, .017, melt=.012).limb(c_, d_, .021, .018, melt=.004).limb(d_ + (0, 0, .004), e, .020, .017, melt=.008).ball(e - (.022, 0, -.006), (.034, .022, .016), melt=.012)     # thigh broad from the side and flat from the front, ham, shin, heel, hind foot
for e, wide in ((rest["leg03"][1], 1.), (rest["leg23"][1], .9)):
    for q, (dx, dy) in enumerate(((-.008, -.018), (.004, -.0065), (.004, .0065), (-.008, .018))):
        F.limb(e + (dx - .022, dy * wide * .9, .008), e + (dx + .002, dy * wide, -.001), .0085, .0098, melt=.004)                                  # four toes: a paw is not a sock
F.both(one)
v, f = F.skin(.0062)

# ---- who carries what, the movement on it, what is loose
names = list(rest)
r = np.array([dict(loin=.085, ribs=.12, neck=.07, head=.045).get(k, .02 if k[0] == "t" else {"0": .05, "1": .032}.get(k[-1], .02)) for k in names])
A, B, S = (np.stack([rest[k][q] for k in names]) for q in range(3))
w = flesh.weights(v, f, A, B, r, soften=6)
now = tuple(np.stack([bones[k][q] for k in names], 1) for q in range(3))
V = flesh.pose(v, f, w, (A, B, S), now)
fall = lambda c0, rad: np.clip(1 - np.linalg.norm((v - c0) / rad, axis=1), 0, 1)
for k in range(4):                                                                       # what works gets thick: the upper leg while its foot carries, harder the more its joint is folded
    top, joint, low_ = D["legs"][:, k, 0], D["legs"][:, k, 1], D["legs"][:, k, 2]
    fold = 1 - np.linalg.norm(low_ - top, axis=1) / (np.linalg.norm(joint - top, axis=1) + np.linalg.norm(low_ - joint, axis=1))
    stands = np.clip(1 - D["legs"][:, k, 3, 2] / .04, 0, 1)
    a, b, _ = rest[f"leg{k}0"]
    V = flesh.swell(V, f, flesh.near(v, .55 * a + .45 * b + (.02 if k < 2 else -.02, 0, 0), .13), .007 * stands + .02 * fold)
V = flesh.jiggle(V, np.minimum(1, 1.6 * (fall(tip, .06) + fall(tip * (1, -1, 1), .06))), FPS, f=4.5, z=.22, most=.03)                        # ears
V = flesh.jiggle(V, .7 * fall(mid + (0, 0, -.13), (.22, .14, .10)), FPS, f=3.5, z=.35, most=.02)                                             # belly
V = flesh.lie_on(V)                                                                       # pads go flat on the ground
good = flesh.check(V, f, v)
low = V[..., 2].min(1)
print("skin on the ground:", "ok" if low.min() > -.002 else "MEND", f"lowest {low.min() * 100:.1f} cm at frame {low.argmin()}")
np.savez_compressed(os.path.join(OUT, "body.npz"), v=v.astype(np.float32), f=f, V=V.astype(np.float32), w=w.astype(np.float32), bones=np.stack([A, B], 1), names=np.array(names), fps=FPS)


def picture(i, size=(480, 270), turn=0.):
    c_ = np.array([*D["at"][i], .33])
    e_ = np.array([5.2 * np.sin(turn), -5.2 * np.cos(turn), .7])
    return grey.Look(c_ + e_, c_, lens=70, size=size, ground=0.)([grey.mesh(V[i], f, step=.0045 * 480 / size[0] * 1.2)], text=str(i))


if "near" in sys.argv:                                                                    # the body at rest from four sides, and four hard moments near: look here first
    E = lambda x, a, el=.12: grey.Look(x.mean(0) + 4.2 * np.array([np.sin(a) * np.cos(el), -np.cos(a) * np.cos(el), np.sin(el)]), x.mean(0), lens=100, size=(640, 480))([grey.mesh(x, f, step=.004)]).convert("RGB")
    W = Image.new("RGB", (4 * 640, 2 * 480))
    for q, a in enumerate((0, np.pi / 2, .8, np.pi)):
        W.paste(E(v, a, 1.2 if q == 3 else .12), (q * 640, 0))
    for q, i in enumerate((6, 12, 90, 120)):
        W.paste(E(V[i], .5 if q == 3 else 0.), (q * 640, 480))
    W.save(os.path.join(OUT, "near.jpg"), quality=90)
    sys.exit()
pick = range(0, N, 6)
W = Image.new("RGB", (4 * 480, -(-len(pick) // 4) * 270))
for q, i in enumerate(pick):
    W.paste(picture(i).convert("RGB"), (q % 4 * 480, q // 4 * 270))
W.save(os.path.join(OUT, "body.jpg"), quality=88)
if "film" in sys.argv:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "960x540", "-r", str(FPS), "-i", "-", "-pix_fmt", "yuv420p", "-crf", "18", os.path.join(OUT, "body.mp4")], stdin=subprocess.PIPE)
    for i in range(N):
        p.stdin.write(picture(i, (960, 540)).convert("RGB").tobytes())
    p.stdin.close()
    p.wait()
