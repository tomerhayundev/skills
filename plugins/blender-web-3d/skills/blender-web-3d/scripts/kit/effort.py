"""What a movement costs the body that makes it: how hard every joint works, where the weight stands, and whether anybody could do it at all.

Muscles are not drawn by taste. From where the joints go, the weight of the parts and what is carried, the pull at each joint follows; that pull makes the muscles hard (`flesh.work(load=...)`), and it judges the movement:
one that asks for three times a person's strength, or stands with its weight beside its feet, was never made by a body. numpy only."""
import numpy as np

G = 9.81
# part: (from, to, share of the body's weight, how far along its own weight sits)
PARTS = dict(trunk=("pelvis", "chest", .435, .55), head=("head", "crown", .069, .5))
for _k in (0, 1):
    PARTS.update({f"uarm{_k}": (f"sh{_k}", f"elbow{_k}", .027, .58), f"farm{_k}": (f"elbow{_k}", f"wrist{_k}", .016, .46), f"hand{_k}": (f"wrist{_k}", f"tip{_k}", .006, .4),
                  f"thigh{_k}": (f"hip{_k}", f"knee{_k}", .142, .41), f"shank{_k}": (f"knee{_k}", f"ankle{_k}", .043, .44), f"foot{_k}": (f"heel{_k}", f"toe{_k}", .014, .45)})
# most a fit grown person can do, N m for each kilo of body: (straightens, bends). Rough, to within a third: they sort easy from hard from impossible, no more
STRONG = dict(elbow=(.75, 1.0), shoulder=(1.1, 1.1), knee=(3.2, 1.8), hip=(3.6, 2.2), ankle=(3.2, .7), back=(4., 2.4))


def _acc(x, fps, soft):
    """Accelerations of (n, 3), quieted over `soft` seconds first: a jerk of one frame is a fault to find with `move.audit`, not a muscle."""
    n = max(int(soft * fps) | 1, 3)
    h = np.hanning(n + 2)[1:-1]
    y = np.stack([np.convolve(np.pad(x[:, j], n // 2, "reflect", reflect_type="odd"), h / h.sum(), "valid") for j in range(3)], 1)
    a = np.zeros_like(y)
    a[1:-1] = (y[2:] - 2 * y[1:-1] + y[:-2]) * fps ** 2
    a[0], a[-1] = a[1], a[-2]
    return a


def effort(J, fps, kg=70., held=None, on=None, parts=None, strong=None, soft=.06, floor=0., say=True):
    """J: {joint: (n, 3)} in metres, z up, as `person.Person.solve` gives them. held: {0 or 1: kilos} in the hands, a number or one per frame. on: {side: (n,) 0 to 1} which foot stands; left out, it is read from the height of the feet.
    Returns {
      'use': {'elbow0': (n,), ...}  share of what a fit person has: +: the muscles that straighten the joint work (front of the thigh, calf, back, back of the arm), -: those that bend it. Over 1 = beyond a person;
      'pull': the same in N m;  'push': (n,) what the floor carries, in body weights (with the load);
      'stands': (n, 2) the point of the floor that carries it;  'out': (n,) metres by which that point lies outside the feet: over .02 and it is falling, whatever the picture says }.
    For `flesh.work`: load={'biceps': np.clip(-E['use']['elbow0'], 0, 1), 'calf': np.clip(E['use']['ankle0'], 0, 1)}."""
    parts, strong = parts or PARTS, strong or STRONG
    J = {k: np.asarray(x, float) for k, x in J.items() if np.ndim(x) == 2}
    n = len(J["pelvis"])
    M, C, F = {}, {}, {}
    for q, (a, b, w, u) in parts.items():
        M[q] = np.full(n, w * kg)
        C[q] = J[a] + u * (J[b] - J[a])
    for k, w in (held or {}).items():
        M[f"held{k}"], C[f"held{k}"] = np.broadcast_to(np.asarray(w, float), (n,)), .5 * (J[f"wrist{k}"] + J[f"tip{k}"])
    for q in M:
        F[q] = M[q][:, None] * (_acc(C[q], fps, soft) + (0, 0, G))                      # what has to be pushed up and along to make it move so
    all_ = sum(F.values())
    load = np.maximum(all_[:, 2], 0)
    lift = np.maximum(all_[:, 2], .15 * kg * G)
    at = sum((C[q][:, :2] - J["pelvis"][:, :2]) * F[q][:, 2:] - (C[q][:, 2:] - floor) * F[q][:, :2] for q in F) / lift[:, None] + J["pelvis"][:, :2]
    if on is None:
        on = {k: (np.minimum(J[f"ball{k}"][:, 2], J[f"heel{k}"][:, 2]) - floor < .035 * J["crown"][:, 2].max() / 1.7).astype(float) for k in (0, 1)}
    on = {k: np.asarray(on[k], float) > .5 for k in (0, 1)}
    a0, a1 = ((.45 * J[f"heel{k}"] + .55 * J[f"toe{k}"])[:, :2] for k in (0, 1))
    line = a1 - a0
    s = np.clip(((at - a0) * line).sum(1) / np.maximum((line ** 2).sum(1), 1e-6), 0, 1)
    grip = {}
    for k in (0, 1):                                                                     # a foot takes the weight over about a tenth of a second, and gives it up as slowly
        since, until, x = np.full(n, 1e6), np.full(n, 1e6), on[k]
        for i in range(1, n):
            since[i] = 0 if not x[i] else since[i - 1] + 1 if x[i - 1] else .5
        for i in range(n - 2, -1, -1):
            until[i] = 0 if not x[i] else until[i + 1] + 1 if x[i + 1] else .5
        w = np.clip(np.minimum(since, until) / (.11 * fps), 0, 1)
        grip[k] = np.maximum((1 - s, s)[k], .03) * w * w * (3 - 2 * w) * x + 1e-9 * x
    both = np.maximum(grip[0] + grip[1], 1e-12)
    share = {k: grip[k] / both for k in (0, 1)}
    mid = share[0][:, None] * a0 + share[1][:, None] * a1
    off = np.where((on[0] | on[1])[:, None], at - mid, 0.)
    out, miss = np.zeros(n), np.zeros((n, 2))
    foot = {}
    for k in (0, 1):                                                                     # the floor pushes on the sole, from the heel to under the ball: the toes carry little
        h, t = J[f"heel{k}"][:, :2], J[f"toe{k}"][:, :2]
        d = t - h
        L = np.maximum(np.linalg.norm(d, axis=1), 1e-6)
        e = d / L[:, None]
        side = np.stack([-e[:, 1], e[:, 0]], 1)
        p = (a0, a1)[k] + off
        x, y = ((p - h) * e).sum(1), ((p - h) * side).sum(1)
        foot[k] = np.c_[h + e * np.clip(x, .08 * L, .74 * L)[:, None] + side * np.clip(y, -.045, .045)[:, None], np.full(n, floor)]
        miss += share[k][:, None] * (p - foot[k][:, :2])
        out = np.maximum(out, np.where(share[k] > .02, np.hypot(x - np.clip(x, .08 * L, .74 * L), y - np.clip(y, -.045, .045)), 0))
    out = np.where(on[0] | on[1], out, 0.)
    miss = np.where((on[0] | on[1])[:, None], miss, 0.)
    across = J["hip0"] - J["hip1"]
    across = across / np.maximum(np.linalg.norm(across, axis=1), 1e-9)[:, None]          # to the left: every hinge of a walker lies along it, roughly
    pull, push = {}, {}
    com = sum(M[q][:, None] * C[q] for q in M) / sum(M.values())[:, None]
    aim = {k: np.c_[(com[:, :2] - foot[k][:, :2]) * (all_[:, 2] * share[k] / np.maximum(com[:, 2] + .10 * J["crown"][:, 2] - floor, .1))[:, None], all_[:, 2] * share[k]] for k in (0, 1)}
    rest_ = all_ - aim[0] - aim[1]
    for k in (0, 1):                                                                     # each leg pushes along itself, towards the weight: with two on the floor the front one brakes while the back one drives
        push[k] = (aim[k] + rest_ * share[k][:, None]) * (on[0] | on[1])[:, None]

    def need(place, which):
        """The turn that must be given at a place to hold and move everything beyond it."""
        return sum(np.cross(C[q] - place, F[q]) for q in which if q in F)
    for k in (0, 1):
        arm = J[f"elbow{k}"] - J[f"sh{k}"]
        fore = J[f"wrist{k}"] - J[f"elbow{k}"]
        hinge = np.cross(arm, fore)
        size = np.linalg.norm(hinge, axis=1)
        hinge = np.where((size > .12 * np.linalg.norm(arm, axis=1) * np.linalg.norm(fore, axis=1))[:, None], hinge / np.maximum(size, 1e-9)[:, None], -across)      # turning about it bends the elbow
        pull[f"elbow{k}"] = -(need(J[f"elbow{k}"], (f"farm{k}", f"hand{k}", f"held{k}")) * hinge).sum(1)
        pull[f"shoulder{k}"] = -np.linalg.norm(need(J[f"sh{k}"], (f"uarm{k}", f"farm{k}", f"hand{k}", f"held{k}")), axis=1)
        R = push[k]
        for j, name, beyond, sg in (("ankle", "ankle", (f"foot{k}",), 1), ("knee", "knee", (f"foot{k}", f"shank{k}"), -1), ("hip", "hip", (f"foot{k}", f"shank{k}", f"thigh{k}"), 1)):
            o = J[f"{j}{k}"]
            T = need(o, beyond) - np.cross(foot[k] - o, R)
            pull[f"{name}{k}"] = sg * (T * across).sum(1)
    up = [q for q in F if q in ("trunk", "head") or q[:4] in ("uarm", "farm", "hand", "held")]
    low = J["pelvis"] + .12 * (J["chest"] - J["pelvis"])
    pull["back"] = -(need(low, up) * across).sum(1)
    use = {}
    for q, x in pull.items():
        a, b = strong[q.rstrip("01")]
        use[q] = np.where(x > 0, x / (a * kg), x / (b * kg))
    if say:
        top = sorted(((np.percentile(np.abs(x), 98), q) for q, x in use.items()), reverse=True)
        print("effort, share of a fit person's strength:", ", ".join(f"{q} {v:.0%}" for v, q in top[:6]), "| floor carries up to", round(float(load.max() / (kg * G)), 2), "body weights | weight outside the feet up to", round(float(out.max()) * 100, 1), "cm")
        hard = [f"{q} {v:.0%}" for v, q in top if v > 1.]
        if hard:
            print("  MEND: nobody is that strong:", ", ".join(hard), "- slower, closer to the body, or with more of the body behind it")
        if np.mean(out > .02) > .08:
            print(f"  LOOK: {np.mean(out > .02):.0%} of the time the weight stands beside the feet: right for a step or a fall, a fault for whoever stands. Lean the trunk against the load, or set a foot under it")
    return dict(use=use, pull=pull, push=load / (kg * G), stands=at, out=out, miss=miss, high=sum(M[q] * C[q][:, 2] for q in M) / sum(M.values()) - floor)


def settle(E, fps, most=.12):
    """(n, 2): how to move the trunk along the floor so that its weight stands on the feet it has. E: from `effort`. Add it to the root, keep the feet where they are, solve again, twice or three times.
    A body over a foot is a stick balanced on a fingertip: ahead of the foot it is thrown forward, behind it is held back. So a walker is slowest right over the foot and quickest between two, and swings to the foot that carries it.
    Whoever glides at one speed over stepping feet is carried by a string, and everybody feels it."""
    n, dt = len(E["miss"]), 1 / fps
    h = np.hanning(int(.09 * fps) | 1)
    miss = np.stack([np.convolve(np.pad(E["miss"][:, j], len(h) // 2, "edge"), h / h.sum(), "valid") for j in (0, 1)], 1) if len(h) > 2 else E["miss"]
    w = np.maximum(E["push"], 0) * G / np.maximum(E["high"], .1) * dt * dt
    d = np.zeros((n, 2))
    b, rhs = 2 + w, -w[:, None] * miss
    b[0] = b[-1] = 1 + w[0] + 1e-6
    cp, dp = np.zeros(n), np.zeros((n, 2))
    cp[0], dp[0] = -1 / b[0], rhs[0] / b[0]
    for i in range(1, n):
        m = b[i] + cp[i - 1]
        cp[i], dp[i] = -1 / m, (rhs[i] + dp[i - 1]) / m
    d[-1] = dp[-1]
    for i in range(n - 2, -1, -1):
        d[i] = dp[i] - cp[i] * d[i + 1]
    return most * np.tanh(d / most)
