"""A thing without a face that acts, in grey, from the kit alone: a desk lamp dozes, notices a moth, looks after it, hops up to it, leaps, misses, and hangs its head. Movement stage only.
    python thing_acts.py out_folder [film]      -> strip.jpg, hops.jpg (every second frame), lamp.mp4, the checks in the terminal
Read it for the ORDER: what it is after (the moth's way first) -> what stands for eyes, what for a back (shade, two arms) -> the wants of the head's place, few and large -> the hops: THE CENTRE OF MASS HAS THE MOVEMENT (move.leap), and the arms are solved
until the mass lies there; on the table the foot stands still, in the air the foot hangs where the mass and the pose leave it -> tipping over the rim -> the loose shade and the flex, last -> picture -> checks.
A thing keeps its own joints and its own weight: this one has a heavy foot, so it must throw its arms up to get off the table. No squash, no bending of what does not bend."""
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image  # noqa: E402

from kit import act, grey, move  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
FPS = 24
c = move.Clock(10.4, FPS)
t, n = c.t, len(c.t)
ARM, FORE, RIM, PIN = .23, .22, .10, .034                                                # metres: lower arm, upper arm, the foot's radius, the height of the first pin
MASS = np.array([.26, .13, .13, .48])                                                    # foot, lower arm, upper arm, shade with its bulb
STAND = np.array([.070, .235])                                                           # where the neck is, seen from the first pin (ahead, up), when it stands at ease
ease = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
ro = lambda a: np.stack([np.stack([np.cos(a), np.sin(a)], -1), np.stack([-np.sin(a), np.cos(a)], -1)], -1)          # (n,2,2): + tips the front UP, in the lamp's own plane


def body(neck, tip, nod):
    """All in the lamp's own plane (ahead, up), seen from the middle of the foot's underside before it tips. neck (n,2), tip and nod in radians (+ = front up). -> pin, elbow, neck, mass, the way the foot's middle moves by tipping."""
    toe = np.stack([np.where(tip > 0, -RIM, RIM), 0 * tip], -1)                          # it tips over a rim, never through the table
    R = ro(tip)
    foot = toe - np.einsum("nij,nj->ni", R, toe)
    S = foot + np.einsum("nij,j->ni", R, np.array([-.015, PIN]))
    W = S + neck
    d = np.linalg.norm(neck, axis=1)
    k = np.clip((ARM ** 2 + d ** 2 - FORE ** 2) / (2 * ARM * np.maximum(d, 1e-6)), -1, 1)
    a = np.arctan2(neck[:, 1], neck[:, 0]) + np.arccos(k)                                # the elbow points back, always
    E = S + ARM * np.stack([np.cos(a), np.sin(a)], -1)
    H = W + .055 * np.stack([np.cos(nod), np.sin(nod)], -1)
    mid = foot + np.einsum("nij,j->ni", R, np.array([0, .015]))
    return S, E, W, MASS[0] * mid + MASS[1] * (S + E) / 2 + MASS[2] * (E + W) / 2 + MASS[3] * H, foot


def reach_mass(goal, guess, tip, nod):
    """The neck's place that brings the centre of mass to goal (n,2): a few Newton steps, all frames at once."""
    p, h = guess.copy(), 1e-4
    for _ in range(14):
        m = body(p, tip, nod)[3]
        J = np.stack([(body(p + np.array(e) * h, tip, nod)[3] - m) / h for e in ((1, 0), (0, 1))], -1)
        st = np.einsum("nij,nj->ni", np.linalg.inv(J + 1e-6 * np.eye(2)), goal - m)
        p = p + st * np.minimum(1, .05 / np.maximum(np.linalg.norm(st, axis=1), 1e-9))[:, None]
        far = np.linalg.norm(p, axis=1)
        p = p * np.clip(np.clip(far, .10, .985 * (ARM + FORE)) / np.maximum(far, 1e-9), 0, 9)[:, None]
    return p, np.linalg.norm(body(p, tip, nod)[3] - goal, axis=1)


# ---- 1. what it is after: the moth, all the way, before anything of the lamp. It leads; the lamp is always a little late
NOTICE, HOP1, HOP2, GONE, SIGH = 1.45, 4.30, 6.10, 7.35, 8.75
MOTH = {0: (.75, .10, .66), .6: (.52, -.02, .55), 1.1: (.30, -.09, .43), 1.5: (.16, -.10, .46), 1.95: (.02, -.12, .56), 2.35: (.12, -.10, .47), 2.8: (.24, -.09, .33), 3.15: (.20, -.10, .27), 3.6: (.34, -.08, .34), 4.1: (.42, -.07, .38), 4.5: (.50, -.05, .47),
        4.95: (.47, -.06, .40), 5.3: (.44, -.05, .47), 5.7: (.48, -.05, .52), 6.1: (.48, -.06, .55), 6.35: (.54, -.12, .74), 6.6: (.52, -.10, .82), 7.0: (.60, .0, .80), 7.6: (.74, .10, .88), 8.6: (1.0, .15, .95), 10.4: (1.5, .2, 1.1)}
moth = move.trace(c, MOTH, soft=0) + .014 * move.unrest(t, 7, 3, 3.) + .007 * np.sin(2 * np.pi * 6.3 * t)[:, None] * np.array([0, 0, 1])

# ---- 2. the wants of the neck: few and large. Up is awake, back is wary, forward and low is curious, sunk is sad
neck = move.Track(tuple(STAND * (1.0, .72)), move.law((.12, .34), .18), skew=.4)
for at, goal, took, over in ((.30, (.085, .165), .50, 0), (.95, (.060, .190), .45, 0), (NOTICE, (-.045, .395), .30, .12), (1.98, (.010, .350), .34, 0), (2.28, (.040, .372), .28, 0), (2.55, (.215, .235), .55, .04), (3.02, (.245, .165), .30, 0), (3.34, (.100, .345), .26, .10),
                             (3.66, tuple(STAND), .36, 0), (5.08, (.120, .325), .26, .05), (5.36, tuple(STAND), .30, 0), (5.52, (.050, .262), .24, 0), (6.78, (.105, .265), .28, .05), (7.02, (.035, .320), .30, 0), (7.22, (-.035, .400), .50, 0), (GONE + .34, (.010, .425), .22, .05), (GONE + .74, (.030, .300), .55, 0), (GONE + 1.15, (.105, .225), .40, 0),
                             (SIGH, (.070, .285), .42, 0), (SIGH + .42, (.140, .150), .80, .03), (SIGH + 1.12, (.132, .168), .40, 0)):
    neck.go(goal, begin=at, took=took, over=over)
nk = neck(t) + .008 * move.unrest(t, 3, 2, 1.1) + np.stack([0 * t, .009 * np.sin(2 * np.pi * t / 1.9)], 1)
own = move.Track(-52., lambda d: .3, skew=.4)                                            # the nod where nothing holds its look, degrees
for at, goal, took in ((.32, -66., .5), (1.0, -56., .4), (GONE + .80, -34., .5), (GONE + 1.2, -50., .4), (SIGH + .02, -26., .4), (SIGH + .46, -72., .7), (SIGH + 1.25, -66., .35)):
    own.go(goal, begin=at, took=took)
turn = move.Track(-14., lambda d: .4, skew=.4)                                           # the whole lamp on its foot
for at, goal, took in ((NOTICE + .30, -10., .5), (3.30, 0., .4), (6.86, 9., .30), (7.12, -8., .34), (GONE + .95, -46., .85), (SIGH + .55, -66., .7)):
    turn.go(goal, begin=at, took=took)
cares = move.Track(0., lambda d: .3)
for at, goal, took in ((NOTICE - .05, 1., .18), (GONE + .72, 0., .5)):
    cares.go(goal, begin=at, took=took)
yaw, on = np.radians(turn(t)), np.clip(cares(t), 0, 1)

# ---- 3. the hops, for the mass. A careful one and a greedy one; the way of the foot is what the leap leaves behind
tip = move.Track(0., lambda d: .15, skew=.4)
X = [-.34, -.13, .10]                                                                    # where the foot stands: before, between, after
q0 = np.radians(-22.)
rest = body(STAND[None], np.zeros(1), np.array([q0]))[3][0]
HOPS = [(HOP1, .110, 1.1), (HOP2, .165, .95)]                                           # leaves at, how far the mass rises over standing, how careful
leaps, J = [], []
for (off, high, ready), a, b in zip(HOPS, X, X[1:]):
    L = move.leap(c, (a + rest[0], 0, rest[1]), (b + rest[0], 0, rest[1]), leg=rest[1], off=off, high=high, ready=ready, deep=.40, soft=.38)
    leaps.append(L)
    k = L["times"]
    J.append((int(np.argmax(L["air"])), int(len(t) - np.argmax(L["air"][::-1]))))       # first step in the air, first step down again
    tip.go(-9., begin=k["push"] + .02, took=k["off"] - k["push"] + .02)                  # the heel comes up while it pushes ...
    tip.go(13., begin=k["off"] + .03, took=.6 * (k["land"] - k["off"]))                  # ... in the air the toe is lifted out of the way ...
    tip.go(6., begin=k["land"] - .5 * (k["land"] - k["off"]) + .03, took=.4 * (k["land"] - k["off"]))
    tip.go(0., begin=k["land"], took=.075)                                               # ... and slaps down
    tip.go(-2.6, begin=k["land"] + .07, took=.08)
    tip.go(0., begin=k["land"] + .15, took=.12)
tp = np.radians(tip(t))

# ---- 4. solved together: where it looks depends on where the neck is, and where the mass is on where it looks. Three rounds settle it
base = np.full(n, X[0])
for (a, b), x in zip(J, X[1:]):
    base[b:] = x
nod = np.radians(own(t))
P, miss, up = nk.copy(), np.zeros(n), np.zeros(n)
for _ in range(3):
    W = body(P, tp, nod)[2]
    d = moth - np.stack([base + W[:, 0], 0 * t, W[:, 1] + up], 1)
    side = move.spring(np.clip(np.degrees(np.arctan2(d[:, 1], np.maximum(d[:, 0], .05))) - np.degrees(yaw), -60, 60), c.dt, 3.2, .7)
    lift_ = move.spring(np.clip(np.degrees(np.arctan2(d[:, 2], np.maximum(np.hypot(d[:, 0], d[:, 1]), .07))), -50, 58), c.dt, 3.5, .62)
    slack = move.spring(P, c.dt, 4., .42) - P                                            # the shade is loose on its joint: it nods when the neck jerks
    nod = np.radians(np.clip(own(t) * (1 - on) + lift_ * on - np.clip(slack[:, 1] * 260, -20, 20) + 1.5 * move.unrest(t, 9, 1, .9), -80, 62))
    goal = body(nk, tp, nod)[3]
    P, up = nk.copy(), np.zeros(n)
    for L, (a, b), x0, x1 in zip(leaps, J, X, X[1:]):
        k = L["times"]
        w = ease(k["down"] - .10, k["down"] + .14, t) * (1 - ease(k["up"] - .16, k["up"] + .12, t))      # the leap takes over from the wants and gives back to them
        on_table = (w > 0) & ~L["air"]
        g = L["place"][:, [0, 2]] - np.stack([np.where(t < k["off"], x0, x1), 0 * t], 1)
        g = goal * (1 - w[:, None]) + g * w[:, None]
        P[on_table], miss[on_table] = reach_mass(g[on_table], P[on_table], tp[on_table], nod[on_table])
        m = t[a:b] - t[a - 1]                                                            # in the air: from the pose it left with, still opening, to the pose it will land in; in between it draws itself up
        T, h = t[b] - t[a - 1], c.dt
        s = (m / T)[:, None]
        va, vb = (P[a - 1] - P[a - 3]) / (2 * h) * T, (P[b + 2] - P[b]) / (2 * h) * T
        P[a:b] = (2 * s ** 3 - 3 * s ** 2 + 1) * P[a - 1] + (s ** 3 - 2 * s ** 2 + s) * va + (3 * s ** 2 - 2 * s ** 3) * P[b] + (s ** 3 - s ** 2) * vb + (16 * s ** 2 * (1 - s) ** 2) * np.array([.02, -.035])
        rel = body(P, tp, nod)[3]
        base[a:b], up[a:b] = (L["place"][a:b, 0] - rel[a:b, 0]), L["place"][a:b, 2] - rel[a:b, 1]
S2, E2, W2, M2, foot = body(P, tp, nod)
rz = np.stack([act.rot((0, 0, 1), a) for a in np.degrees(yaw)])
world = lambda q: np.stack([base, 0 * t, up], 1) + np.einsum("nij,nj->ni", rz, np.stack([q[:, 0], 0 * t, q[:, 1]], 1))
hy = side * on + (1 - on) * (6 * move.unrest(t, 5, 1, .5))
tilt = 7 * move.unrest(t, 4, 1, .45) + 22 * np.exp(-((t - 2.95) / .28) ** 2) - 17 * np.exp(-((t - 3.62) / .25) ** 2) + 14 * np.exp(-((t - GONE - .35) / .3) ** 2)        # the head on one side: a question
air = np.any([L["air"] for L in leaps], 0)
F = {k: c.frames(v) for k, v in dict(S=world(S2), E=world(E2), W=world(W2), mass=world(M2), foot=world(foot), yaw=np.degrees(yaw), nod=np.degrees(nod), tip=np.degrees(tp), hy=hy, tilt=tilt, moth=moth, air=air).items()}
N = len(F["S"])
Rfoot = np.stack([act.rot((0, 0, 1), F["yaw"][i]) @ act.rot((0, 1, 0), -F["tip"][i]) for i in range(N)])
Rhead = np.stack([act.rot((0, 0, 1), F["yaw"][i] + F["hy"][i]) @ act.rot((0, 1, 0), -F["nod"][i]) @ act.rot((1, 0, 0), F["tilt"][i]) for i in range(N)])

# ---- 5. the flex, last: it hangs from the foot, lies on the table and is dragged along
LINK = 16
root = world(foot + np.einsum("nij,j->ni", ro(tp), np.array([-RIM, .014])))
CORD = c.frames(move.chain(c, root, [.034] * LINK, np.tile((-1., .0, 0), (LINK, 1)) + np.stack([0 * np.arange(LINK), .5 * np.sin(np.arange(LINK) * .8), 0 * np.arange(LINK)], 1), stiff=.03, air=9., solids=[lambda p: np.stack([p[:, 0], p[:, 1], np.maximum(p[:, 2], .005)], 1)]))


# ---- 6. picture
def turned(profile, tone, m=36, step=.004):
    """A turned part round the x axis from (along, radius) pairs."""
    a = np.linspace(0, 2 * np.pi, m, endpoint=False)
    v = np.array([[x, r * np.cos(q), r * np.sin(q)] for x, r in profile for q in a])
    f = [q for i in range(len(profile) - 1) for j in range(m) for q in ((i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m), (i * m + j, (i + 1) * m + (j + 1) % m, (i + 1) * m + j))]
    return grey.mesh(v, np.array(f), step=step, tone=tone, both=True)


CONE = grey.join(turned([(-.030, .024), (-.008, .040), (.030, .050), (.112, .088)], .82), turned([(.004, .030), (.030, .044), (.109, .083)], .26), grey.ball(.024, (-.032, 0, 0), 500, .7), grey.ball(.028, (.066, 0, 0), 700, 1.25))
FOOT = grey.place(turned([(0, .0), (0, RIM), (.020, RIM * .97), (.029, RIM * .80), (.031, 0)], .60), act.rot((0, 1, 0), -90))
TABLE = grey.box((1.75, .66, .04), (.06, 0, -.0205), step=.0065, tone=.80)


def lamp(i):
    y = act.rot((0, 0, 1), F["yaw"][i])[:, 1]
    S, E, W = F["S"][i], F["E"][i], F["W"][i]
    out = [grey.place(FOOT, Rfoot[i], F["foot"][i]), grey.place(CONE, Rhead[i], W + Rhead[i] @ np.array([.036, 0, 0]))]
    out += [grey.tube(a + k * .021 * y, b + k * .021 * y, .0085, n=700, tone=.8 if k < 0 else .55) for a, b in ((S, E), (E, W)) for k in (-1, 1)]
    out += [grey.tube(p - .031 * y, p + .031 * y, r, n=500, tone=.42) for p, r in ((S, .019), (E, .021), (W, .018))]
    return out + [grey.hose(CORD[i], .0052, tone=.30, n=1500)]


def bug(i):
    v = F["moth"][min(i + 1, N - 1)] - F["moth"][max(i - 1, 0)]
    R = act.rot((0, 0, 1), np.degrees(np.arctan2(v[1], v[0])))
    out = [grey.place(grey.ball((.019, .007, .007), n=260, tone=.15), R, F["moth"][i])]
    for s in (-1, 1):
        w = np.array([[.008, 0, 0], [.013, s * .036, 0], [-.024, s * .026, 0], [-.009, 0, 0]]) @ act.rot((1, 0, 0), s * (55, 5, -40, 20)[i % 4]).T
        out.append(grey.place(grey.mesh(w, [(0, 1, 2), (0, 2, 3)], step=.0025, tone=.25, both=True), R, F["moth"][i]))
    return out


def draw(i, cam, text=None):
    return cam([TABLE] + lamp(i) + bug(i), text=text)


def look(size):
    return grey.Look((.35, -2.25, .86), (.06, 0, .33), lens=60, size=size, ground=None, back=.9)


def sheet(frames, name, size=(480, 300)):
    cam = look(size)
    grey.strip([draw(i, cam, i) for i in frames], os.path.join(OUT, name), every=1, cols=6, width=size[0])


# ---- 7. checks: hand in the places as well as the turns
if __name__ == "__main__":
    rim = np.array([[.147, .088 * np.cos(q), .088 * np.sin(q)] for q in np.linspace(0, 6.28, 24)])
    print(f"shade over the table {(F['W'][:, None] + np.einsum('nij,kj->nki', Rhead, rim))[..., 2].min() * 1000:.0f} mm")
    print("mass reached: worst", f"{miss.max() * 1000:.1f} mm;", "foot lowest", f"{F['foot'][:, 2].min() * 1000:.1f} mm;", "joints over the table", f"{min(F['E'][:, 2].min(), F['W'][:, 2].min()) * 1000:.0f} mm")
    for k, L in enumerate(leaps):
        q = L["times"]
        print(f"hop {k + 1}: sinks {q['down']:.2f}, pushes {q['push']:.2f}, leaves {q['off']:.2f}, lands {q['land']:.2f}, up again {q['up']:.2f} s")
    U = lambda a, b: np.stack([np.stack([y, z, np.cross(y, z)], 1) for y, z in ((act.rot((0, 0, 1), F["yaw"][i])[:, 1], act.unit(F[b][i] - F[a][i])) for i in range(N))])
    parts = {"foot": F["foot"], "elbow": F["E"], "neck": F["W"], "lower arm": U("S", "E"), "upper arm": U("E", "W"), "shade": Rhead, "foot turn": Rfoot}
    fold = np.degrees(np.arccos(np.clip((act.unit(F["E"] - F["S"]) * act.unit(F["W"] - F["E"])).sum(1), -1, 1)))
    hit = [int(round(L["times"][k] * FPS)) + d for L in leaps for k in ("off", "land") for d in (-1, 0, 1, 2)]
    stood = (np.abs(F["tip"]) < .3) & ~(F["air"] > .5)
    move.audit(parts, FPS, middle=["elbow", "neck"], angles={"elbow": dict(deg=fold, easy=(25, 140), most=(6, 160))}, planted={"foot": (F["foot"], stood.astype(float))}, passive=("foot turn",), hits=hit, holds=[(0, 34), (240, 249)])       # it dozes until it notices, and sulks at the end: wanted stillness, with a breath in it; the foot of a lamp stands by right: only its hops are asked
    move.falls(F["mass"], FPS, F["air"] > .5, most=6)
    move.stays({"shade": F["W"] + np.einsum("nij,j->ni", Rhead, np.array([.09, 0, 0])), "elbow": F["E"], "foot": F["foot"]}, FPS, ARM, rests=("foot",))
    move.turns({"shade": Rhead, "foot": Rfoot}, FPS)
    sheet(range(0, N, 8), "strip.jpg")
    a = int(leaps[0]["times"]["down"] * FPS)
    b = int(leaps[1]["times"]["down"] * FPS)
    sheet([*range(a, a + 24, 2), *range(b, b + 24, 2)], "hops.jpg")
    if "film" in sys.argv:
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "960x600", "-r", str(FPS), "-i", "-", "-pix_fmt", "yuv420p", "-crf", "18", os.path.join(OUT, "lamp.mp4")], stdin=subprocess.PIPE)
        cam = look((960, 600))
        for i in range(N):
            p.stdin.write(np.asarray(draw(i, cam).convert("RGB")).tobytes())
        p.stdin.close()
        p.wait()
