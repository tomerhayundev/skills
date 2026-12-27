"""kit.act: a body that acts. Numbers only (numpy, no bpy, nothing to install), so a pose is checked in a second and the same code drives the preview and the final film.

    rig = act.Rig(names, heads, tails, parents)         # rest pose; any unit, z up
    k = act.Keys({0: 0, .5: 1}, "burst")                # a value over time: "burst" stops at every key (glances), "flow" runs through them (an arm on its way)
    e = act.elbow(shoulder, wrist, a, b, pole)          # two-bone reach; pole = the way the elbow points
    R = act.hold(axis, along, o, d)                     # turn a hand so that a stick in the fist lies along 'axis'
    rig.solve(aim=..., turn=..., curl=..., put=...)     # -> rig.R, rig.P, rig.T ; rig.skin(points, weights)
    p = act.turn_about(p, w, centre, axis, degrees)     # jaw and lids: every point turns by its own share, so a lid stays on the ball
    c = act.Cloth(points, links, bends)                 # peel, ear, strap, ribbon: hangs, follows the hand, flies when let go

What makes it look alive, and where it lives here:
  * animals move in bursts and then hold still: Keys "burst" for gaze and head, 0.12 to 0.2 s a turn, 0.4 to 1.5 s of rest
  * the eyes arrive first, the head 2 or 3 frames later, the shoulders last: act.late(key, seconds)
  * nothing is ever quite still: act.breath and act.tremble, small
  * a thrown thing keeps the speed the hand had: act.speed(path, t)
"""
import numpy as np


# ------------------------------------------------------------------------------------------------ turning things

def unit(a):
    a = np.asarray(a, float)
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)


def rot(ax, deg):
    ax, a = unit(ax), np.radians(deg)
    K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


def between(a, b):
    a, b = unit(a), unit(b)
    v = np.cross(a, b)
    s = np.linalg.norm(v)
    return np.eye(3) if s < 1e-7 else rot(v, np.degrees(np.arctan2(s, a @ b)))


def hold(axis, along, o, d):
    """The rotation that takes the hand's own 'o' (thumb side, the way a held stick points) to 'axis' and its 'd' (wrist to knuckles) as near as it can to 'along'."""
    def frame(x, y):
        x = unit(x)
        y = unit(np.asarray(y, float) - x * (np.asarray(y, float) @ x))
        return np.stack([x, y, np.cross(x, y)], 1)
    return frame(axis, along) @ frame(o, d).T


def twist(R, axis):
    """How far R turns about 'axis' (degrees), the rest left out."""
    axis = unit(axis)
    S = between(axis, R @ axis).T @ R
    p = unit(np.cross(axis, [.3, .5, .8]))
    q = S @ p
    return np.degrees(np.arctan2(np.cross(p, q) @ axis, p @ q))


def ease_to(H, d, forearm, soft=35., most=60.):
    """The hand (or foot) turned towards the line of the bone above it until the joint is bent no further than it can be: free up to 'soft', then ever stiffer, never past 'most' degrees.
    H: rotation of the hand, d: the way it points at rest, forearm: direction of the bone above it in the world."""
    v, f = unit(H @ d), unit(forearm)
    a = np.degrees(np.arccos(np.clip(v @ f, -1, 1)))
    if a <= soft:
        return H
    b = soft + (most - soft) * (1 - np.exp(-(a - soft) / (most - soft)))
    return rot(unit(np.cross(v, f)), a - b) @ H


def untwist(H, above, axis, soft=50., most=78.):
    """The same for the turn of a bone about its own length (a forearm, a neck, a shin): H is what hangs on it, above its own rotation, axis its direction in the world. Free to 'soft', never past 'most'."""
    t = twist(H @ above.T, axis)
    if abs(t) <= soft:
        return H
    return rot(axis, np.sign(t) * (soft + (most - soft) * np.tanh((abs(t) - soft) / (most - soft))) - t) @ H


def turn_about(p, w, centre, axis, deg):
    """Rodrigues for many points at once, each by its own share w of the angle."""
    ax = unit(axis)
    a = np.radians(deg) * np.asarray(w)[..., None]
    q = p - centre
    c, s = np.cos(a), np.sin(a)
    return centre + q * c + np.cross(np.broadcast_to(ax, q.shape), q) * s + ax * (q @ ax)[..., None] * (1 - c)


def swing(S, one, two, q, lead=.12, roll=0):
    """An arm (or a leg) on its way from one hold to another by turning its joints: the upper arm first, the forearm after it, the hand last. Use it whenever the hand goes to its own body
    (neck, ear, back, mouth) or the elbow has to travel far: a hand moved along a line lets the elbow jump from one side to the other, and the hand flips.
    S: the shoulder now. one, two: (elbow, wrist, rotation of the hand), both worked out for this moment, so that a hold on a moving head stays on it. q: 0..1. lead: how far each joint starts before the next.
    roll: when the palm has to turn over (about 180 degrees between the holds) there are two ways round, and the solver would take one going and the other coming back: +1 or -1 keeps one of them.
    Returns elbow, wrist, rotation of the hand."""
    S = np.asarray(S, float)
    k = [float(np.clip((q - a) / max(1 - 2 * lead, .05), 0, 1)) for a in (0., lead, 2 * lead)]
    k = [.8 * x + .2 * x * x * (3 - 2 * x) for x in k]                              # q comes eased already: easing it twice crams the way into one frame
    L = lambda a, b: np.linalg.norm(np.asarray(b, float) - np.asarray(a, float))
    def way(a, b, x):                                                             # one direction turning into another, and the turn that did it
        R = between(a, b)
        ang = np.degrees(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1)))
        ax = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]])
        return np.eye(3) if np.linalg.norm(ax) < 1e-9 else rot(ax, ang * x)
    u0, u1 = unit(one[0] - S), unit(two[0] - S)
    f0, f1 = unit(one[1] - one[0]), unit(two[1] - two[0])
    E = S + way(u0, u1, k[0]) @ u0 * (L(S, one[0]) * (1 - k[0]) + L(S, two[0]) * k[0])
    f = way(f0, f1, k[1]) @ f0
    W = E + f * (L(one[0], one[1]) * (1 - k[1]) + L(two[0], two[1]) * k[1])
    A, B = between(f0, f) @ one[2], between(f1, f) @ two[2]                        # each hand carried by the forearm; what is left between them is spread over the way
    D = B @ A.T
    ang = np.degrees(np.arccos(np.clip((np.trace(D) - 1) / 2, -1, 1)))
    ax = np.array([D[2, 1] - D[1, 2], D[0, 2] - D[2, 0], D[1, 0] - D[0, 1]])
    if np.linalg.norm(ax) < 1e-6:
        return E, W, (B if k[2] > .5 else A)
    if roll and ang > 110 and np.sign(ax @ f) != np.sign(roll):
        ang -= 360
    return E, W, rot(ax, ang * q) @ A


def elbow(S, W, a, b, pole):
    """Where the elbow (knee) goes; the wrist is pulled in when it is out of reach. Returns elbow, wrist."""
    S, W = np.asarray(S, float), np.asarray(W, float)
    v = W - S
    n = np.linalg.norm(v)
    m = min(n, (a + b) * .985)
    u = v / n
    W = S + u * m
    x = (a * a - b * b + m * m) / (2 * m)
    h = np.sqrt(max(a * a - x * x, 0))
    pole = np.asarray(pole, float)
    return S + u * x + unit(pole - u * (pole @ u)) * h, W


def drape(S, on, a, b, pole, share=.75):
    """A resting arm lies ON something: the forearm on a knee, a table, an arm rest, a window sill; the hand hangs past it. S shoulder, on: the place on the surface (the knee's skin plus half the thickness of the forearm),
    share: how far down the forearm it touches (0 elbow, 1 wrist; above 1 the hand itself lies there). The elbow hangs: pole points down and a little out, never up. Returns elbow, wrist, and how far the arm misses the place (0 = it lies)."""
    on = np.asarray(on, float)
    E, P = elbow(S, on, a, b * share, pole)
    return E, E + unit(P - E) * b, float(np.linalg.norm(P - on))


def leg3(S, W, a, b, c, pole, lean=0.):
    """A leg of three long bones, as cats, dogs, horses and birds have: S its top, W the ground end, a b c the lengths from the top, pole the side the first bend points to.
    The first and the last bone stay about parallel while it folds (hind: thigh and the bone above the toes; front: shoulder blade and forearm), so one reach settles all three.
    lean: degrees the last bone turns out of that, for the push off or a flat foot. Returns first bend, second bend, end."""
    S, W = np.asarray(S, float), np.asarray(W, float)
    E, W = elbow(S, W, a + c, b, pole)
    u = unit(E - S)
    if lean:
        ax = np.cross(W - S, E - S)
        d = rot(ax, lean) @ u if np.linalg.norm(ax) > 1e-9 else u
        H = W - d * c
        K, H = elbow(S, H, a, b, pole)
        return K, H, H + d * c
    return S + u * a, W - u * c, W


def wing(S, phase, a, b, c, out=(1, 0, 0), front=(0, 1, 0), up=(0, 0, 1), amp=100., mid=10., down=.55, fold=.5, shut=0., tilt=0.):
    """A wing at one moment of its beat: shoulder, elbow, wrist, tip, and for each of the three bones the way its feathers point. a b c: upper arm, forearm, hand with its feathers.
    phase: 0 the wing is up, `down` it is lowest, 1 up again (the downstroke takes the larger part); let it run on, the beat needs no whole numbers. amp: degrees from highest to lowest (take-off 130 to 150, travelling 60 to 90),
    mid: the middle of that above the horizon. fold: how far it closes on the way up. shut: 1 = folded away at the side, 0 = open; take it there and back with a Track. tilt: the stroke leans forward by so much (30 to 50 at take-off).
    The shoulder leads, elbow, wrist and tip come later: on the way down the tip hangs back and bends up, on the way up the wrist rises first and the hand droops. That lateness is the wing; a flat board that goes up and down is not."""
    O, F, U = (unit(np.asarray(q, float)) for q in (out, front, up))
    k = np.radians(tilt)
    F, U = F * np.cos(k) + U * np.sin(k), U * np.cos(k) - F * np.sin(k)                # the stroke's own plane: down is also forward

    def height(p):
        p = p % 1.
        return mid + amp / 2 * np.cos(np.pi * p / down) if p < down else mid - amp / 2 * np.cos(np.pi * (p - down) / (1 - down))
    rise = np.clip(((phase % 1.) - down) / (1 - down), 0, 1) if phase % 1. > down else 0.
    f = fold * np.sin(np.pi * rise ** .75) ** 2                                      # closes early on the way up, open again at the top
    P, X, feathers = np.asarray(S, float), [], []
    X.append(P)
    for n, late, open_, closed in ((a, 0., 22., 82.), (b, .035, -26., -80.), (c, .085, 12., 86.)):      # angles in the wing's plane, backwards from straight out: a flat Z open, a tight one shut
        h = np.radians(height(phase - late) * (1 - shut) - 74 * shut ** 3)                 # it closes first and sinks to the side last: a half shut wing is not a hanging one
        q = f + (1 - f) * shut
        w = np.radians(open_ + (closed - open_) * q)
        s = O * np.cos(h) + U * np.sin(h)
        P = P + n * (s * np.cos(w) - F * np.sin(w))
        X.append(P)
        feathers.append(unit(-F * np.cos(.25 * w) - s * np.sin(.25 * w) * .4))
    return np.array(X), np.array(feathers)


# ------------------------------------------------------------------------------------------------ time

def muscle(base, out, tip, aim, length, curl=.5, n=24, tightest=.11, relax=140):
    """An arm without bones that has a job: a trunk, a tentacle, a tongue, a tail that grips, a hose that is pulled, a stalk that turns to the light. (What only hangs is move.chain.)
    All (frames, 3) or one row: base where it grows out, out the way it leaves the body, tip where its end must be, aim the way the end points when it is there. length: along the middle: one number, one a frame, or (shortest, longest) and it takes what the way asks for, as muscle does
    (a trunk or a tongue shortens by a quarter and more, and gets thicker: draw it with thickness * sqrt(rest length / its length); with one fixed length a near target makes it wriggle). curl 0..1: where the bend sits, 0 all of it at the root, 1 all of it at the end. tightest: radius of the closest bend it can make, as a share of its length (a trunk .11, a tentacle .04). Returns points (frames, n, 3), evenly spaced, and miss (frames,): how far the end stays short.
    The order is the act: to lift, the end curls first (aim starts, tip follows .1 to .2 s later, out last); to reach down or out, the root goes first and the end uncurls last. So give aim, tip and out a Track each, never one clock."""
    m = max(len(np.atleast_2d(q)) for q in (base, out, tip, aim))
    m = max(m, 1 if isinstance(length, tuple) else np.size(length), np.size(curl))
    base, out, tip, aim = (np.broadcast_to(np.atleast_2d(np.asarray(q, float)), (m, 3)) for q in (base, out, tip, aim))
    out, aim = unit(out), unit(aim)
    d = tip - base
    far = np.linalg.norm(d, axis=1)
    if isinstance(length, tuple):
        length = np.clip(1.02 * far, *length)
    L, curl = (np.broadcast_to(np.asarray(q, float).ravel(), (m,)) for q in (length, curl))
    end = base + d * np.minimum(1, .999 * L / np.maximum(far, 1e-9))[:, None]
    u = np.linspace(0, 1, 6 * n)[None, :, None]

    def curve(h):
        a, b = base + out * (h * (1 - curl) * 2)[:, None], end - aim * (h * curl * 2)[:, None]
        return base[:, None] * (1 - u) ** 3 + 3 * a[:, None] * u * (1 - u) ** 2 + 3 * b[:, None] * u ** 2 * (1 - u) + end[:, None] * u ** 3
    lo, hi = np.zeros(m), 3. * L
    for _ in range(26):
        h = (lo + hi) / 2
        over = np.linalg.norm(np.diff(curve(h), axis=1), axis=2).sum(1) > L
        lo, hi = np.where(over, lo, h), np.where(over, h, hi)
    P = curve(lo)
    s = np.concatenate([np.zeros((m, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1)
    X = np.stack([np.stack([np.interp(np.linspace(0, s[i, -1], n), s[i], P[i, :, k]) for k in range(3)], 1) for i in range(m)])
    seg = (L / (n - 1))[:, None, None]                                                 # a muscle bends as widely as it can: the hairpins of the curve open, every stretch keeps its length
    R = (tightest * np.asarray(L))[:, None, None]
    for it in range(relax):
        X[:, 2:-2] -= .055 * (X[:, :-4] - 4 * X[:, 1:-3] + 6 * X[:, 2:-2] - 4 * X[:, 3:-1] + X[:, 4:])
        for k in (8, 5, 3, 2):                                                         # two points this far apart along the arm are never nearer than on the tightest circle it can bend to
            d = X[:, k:] - X[:, :-k]
            w = np.linalg.norm(d, axis=2, keepdims=True)
            q = d / np.maximum(w, 1e-9) * (.25 * np.clip(2 * R * np.sin(np.minimum(k * seg / (2 * R), 1.45)) - w, 0, None))
            X[:, k:] += q
            X[:, :-k] -= q
            X[:, 0], X[:, -1] = base, end
        for j in (0, 1, 0, 1, 0, 1):
            X[:, 1] = X[:, 1] * .8 + .2 * (base + out * seg[:, 0])
            X[:, -2] = X[:, -2] * .8 + .2 * (end - aim * seg[:, 0])
            d = X[:, j + 1::2] - X[:, j:-1:2]
            q = d * (.5 * (1 - seg / np.maximum(np.linalg.norm(d, axis=2, keepdims=True), 1e-9)))
            X[:, j:-1:2] += q
            X[:, j + 1::2] -= q
            X[:, 0], X[:, -1] = base, end
    return X, np.linalg.norm(tip - end, axis=1)


def flap(hinge, lies, opens, width, deg, rows=8, dt=1 / 24, late=.10, soft=.25, slant=None, shape=None):
    """A sheet on a hinge that is moved from its root: an ear, a fin, a gill, a page, a flag on a stick that is waved, an insect's wing, a loose flap of a tent. The root turns, the rim comes later and goes past.
    hinge: (frames, m, 3) or (m, 3), the line it hangs on. lies: the way it lies when shut, opens: the way it goes when it opens (unit, (3,) or (frames, 3)). width: root to rim, one number or one for each point of the hinge. deg: (frames,), how far the root is open.
    late: seconds by which the rim answers the root. soft: how much the rim springs beyond (0 a board). Returns (frames, m, rows, 3).
    A sheet that is wider than its hinge (an ear, a leaf, a fin): slant (m,) = how far the rim stands along the hinge's own line beyond its root, + towards the hinge's first point; then keep lies and opens square to the hinge. shape (m, rows): metres it stands off its own flat, on the side it opens to: a rolled edge, waves, a cup. A flat one is cardboard."""
    deg = np.asarray(deg, float)
    T = len(deg)
    hinge = np.broadcast_to(np.asarray(hinge, float), (T,) + np.asarray(hinge).shape[-2:])
    lies, opens = (np.broadcast_to(np.atleast_2d(unit(np.asarray(q, float))), (T, 3)) for q in (lies, opens))
    wide = np.broadcast_to(np.asarray(width, float), hinge.shape[1:2])
    t, k = np.arange(T) * dt, np.arange(rows) / (rows - 1)
    A = np.stack([np.interp(t - late * q ** 1.5, t, deg) for q in k], 1)
    A = A + soft * (A - deg[:, None]) * k                                              # what comes late swings wider
    P = [hinge]
    for j in range(1, rows):
        a = np.radians((A[:, j] + A[:, j - 1]) / 2)[:, None]
        P.append(P[-1] + ((lies * np.cos(a) + opens * np.sin(a))[:, None] * wide[None, :, None]) / (rows - 1))
    out = np.stack(P, 2)
    if slant is not None:
        line = unit(hinge[:, 0] - hinge[:, -1])
        out = out + (line[:, None] * np.asarray(slant, float)[None, :, None])[:, :, None] * (k ** .8)[None, None, :, None]
    if shape is not None:
        a = np.radians(A)[:, None, :, None]
        out = out + (opens[:, None, None] * np.cos(a) - lies[:, None, None] * np.sin(a)) * np.asarray(shape, float)[None, :, :, None]
    return out


def traced(rim, top, low, rows=13):
    """The numbers flap() wants, from an outline traced off a side photo: an ear, a fin, a leaf. rim: [(out from the hinge, height), ...] along the free edge, from the upper end of the hinge round to its lower end;
    top, low: the hinge's own ends. Returns heights on the hinge, width, slant, each (rows,). The two end rows are short, so that the sheet leaves its hinge in a round and not with a cut corner: four straight sides are what makes an ear a paddle."""
    P = np.array([(0., top)] + [tuple(p) for p in rim] + [(0., low)], float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    P = pchip(s, P)(np.linspace(0, s[-1], 400))
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    q = np.linspace(.06, .94, rows) * s[-1]
    rim = np.stack([np.interp(q, s, P[:, k]) for k in (0, 1)], 1)
    h = top + (low - top) * np.linspace(0, 1, rows)
    return h, rim[:, 0], rim[:, 1] - h


def pchip(x, y):
    """A smooth curve through points that never overshoots them (Fritsch-Carlson). y: (n,) or (n, k). Blender ships numpy but not scipy, so it is here."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    flat = y.ndim == 1
    y = y[:, None] if flat else y
    h = np.diff(x)[:, None]
    d = np.diff(y, axis=0) / h
    m = np.zeros_like(y)
    if len(x) == 2:
        m[:] = d[0]
    else:
        w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]
        same = d[:-1] * d[1:] > 0
        with np.errstate(divide="ignore", invalid="ignore"):
            m[1:-1] = np.where(same, (w1 + w2) / (w1 / np.where(same, d[:-1], 1) + w2 / np.where(same, d[1:], 1)), 0)
        for e, a, b, ha, hb in ((0, d[0], d[1], h[0], h[1]), (-1, d[-1], d[-2], h[-1], h[-2])):
            g = ((2 * ha + hb) * a - ha * b) / (ha + hb)
            g = np.where(np.sign(g) != np.sign(a), 0, g)
            m[e] = np.where((np.sign(a) != np.sign(b)) & (np.abs(g) > 3 * np.abs(a)), 3 * a, g)

    def f(q):
        q = np.asarray(q, float)
        i = np.clip(np.searchsorted(x, q, "right") - 1, 0, len(x) - 2)
        H = (x[i + 1] - x[i])[..., None]
        u = (q - x[i])[..., None] / H
        r = y[i] * (1 + 2 * u) * (1 - u) ** 2 + H * m[i] * u * (1 - u) ** 2 + y[i + 1] * u * u * (3 - 2 * u) + H * m[i + 1] * u * u * (u - 1)
        return r[..., 0] if flat else r
    return f


def spline(g, axis, n):
    """Resample an array along one axis to n even steps through its points (Catmull-Rom)."""
    g = np.moveaxis(np.asarray(g, float), axis, 0)
    k = len(g)
    p = np.concatenate([2 * g[:1] - g[1:2], g, 2 * g[-1:] - g[-2:-1]])
    t = np.linspace(0, k - 1, n)
    i = np.minimum(t.astype(int), k - 2)
    u = (t - i).reshape((-1,) + (1,) * (g.ndim - 1))
    a, b, c, d = p[i], p[i + 1], p[i + 2], p[i + 3]
    r = .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)
    return np.moveaxis(r, 0, axis)


def nearest(points, to, reach):
    """Index of and distance to the nearest of 'to', inf beyond reach."""
    from mathutils.kdtree import KDTree
    k = KDTree(len(to))
    for j, q in enumerate(to):
        k.insert(q, j)
    k.balance()
    far, idx = np.full(len(points), np.inf), np.zeros(len(points), int)
    c, r = to.mean(0), np.linalg.norm(to - to.mean(0), axis=1).max() + reach
    for j in np.nonzero(np.linalg.norm(points - c, axis=1) < r)[0]:
        _, m, d = k.find(points[j])
        if d < reach:
            far[j], idx[j] = d, m
    return far, idx


class Keys:
    """{seconds: value}. 'burst' eases to a full stop at every key (minimum jerk); 'flow' runs smoothly through them."""

    def __init__(s, keys, how="burst"):
        s.t = np.array(sorted(keys), float)
        s.v = np.array([np.atleast_1d(np.asarray(keys[k], float)) for k in sorted(keys)])
        s.one = np.ndim(keys[sorted(keys)[0]]) == 0
        s.how = how
        if how == "flow":
            s.f = pchip(s.t, s.v)

    def __call__(s, t):
        t = float(np.clip(t, s.t[0], s.t[-1]))
        if s.how == "flow":
            r = s.f(t)
        else:
            i = int(np.clip(np.searchsorted(s.t, t, "right") - 1, 0, len(s.t) - 2)) if len(s.t) > 1 else 0
            if len(s.t) == 1:
                r = s.v[0]
            else:
                u = (t - s.t[i]) / (s.t[i + 1] - s.t[i])
                u = u ** 3 * (10 - 15 * u + 6 * u * u)
                r = s.v[i] * (1 - u) + s.v[i + 1] * u
        return float(r[0]) if s.one else np.array(r)


def late(key, seconds):
    return lambda t: key(t - seconds)


def breath(t, per_min=32, seed=0.):
    return .5 - .5 * np.cos(2 * np.pi * (t * per_min / 60 + seed + .03 * np.sin(1.7 * t)))


def tremble(t, k=0):
    """A slow wander about zero, never repeating within a film; add it small to every angle that would otherwise be a constant."""
    return (np.sin(1.31 * t + 2.1 * k) + .6 * np.sin(2.77 * t + 4.3 * k) + .35 * np.sin(5.9 * t + 1.7 * k)) / 1.95


def speed(path, t, dt=1 / 240):
    return (np.asarray(path(t + dt)) - np.asarray(path(t - dt))) / (2 * dt)


# ------------------------------------------------------------------------------------------------ bones

class Rig:
    def __init__(s, names, heads, tails, parents):
        s.names = [str(n) for n in names]
        s.i = {n: k for k, n in enumerate(s.names)}
        s.h, s.t = np.asarray(heads, float), np.asarray(tails, float)
        s.par = [s.i.get(str(p), -1) for p in parents]
        s.face, s.on, s.F = None, None, {}

    def join(s, face, bone="head", at=None):
        """One body, one rig: the face hangs on its bone and is solved with everything else. at: where the face's own origin lies in the rest pose (default: the bone's head)."""
        s.face, s.on, s.o = face, bone, np.asarray(s.h[s.i[bone]] if at is None else at, float)
        return s

    def solve(s, aim={}, turn={}, curl={}, put={}, root=((0, 0, 0), np.eye(3)), face={}, look=None):
        """aim: point a bone along a world direction. turn: (world axis, degrees) on top. curl: (axis in the rest pose, degrees), for fingers. put: a whole world rotation."""
        R, P = [], []
        for i, n in enumerate(s.names):
            p = s.par[i]
            if p < 0:
                r, o = np.asarray(root[1], float), np.asarray(root[0], float) + s.h[i]
            else:
                r = R[p]
                o = P[p] + r @ (s.h[i] - s.h[p])
            if n in curl:
                r = r @ rot(*curl[n])
            if n in aim:
                r = between(r @ (s.t[i] - s.h[i]), aim[n]) @ r
            if n in turn:
                r = rot(*turn[n]) @ r
            if n in put:
                r = put[n]
            R.append(r)
            P.append(o)
        s.R, s.P = np.stack(R), np.stack(P)
        s.T = s.P - np.einsum("bij,bj->bi", s.R, s.h)
        if s.face is not None:
            face = dict(face)
            if look is not None:                                                                         # a place in the world: the eyes hold it while the head and the body move under them
                e = [k for k in s.face.m if k.startswith("eye")]
                d = s.R[s.i[s.on]].T @ (np.asarray(look, float) - np.mean([s.at(s.on, s.o + s.face.m[k]) for k in e], 0))
                face["look"] = (np.clip(np.degrees(np.arctan2(d[0], d[1])), -35, 35), np.clip(np.degrees(np.arctan2(d[2], np.hypot(d[0], d[1]))), -25, 25))
            q = s.face.solve(**face)
            s.F = dict(zip(q, s.at(s.on, s.o + np.stack(list(q.values())))))
        return s

    def places(s):
        """Every joint of the whole creature in the world, body and face together: {name: place}, a bone's far end as 'name*'."""
        d = {n: s.P[k] for n, k in s.i.items()}
        d.update({n + "*": s.at(n, s.t[k]) for n, k in s.i.items()})
        return {**d, **s.F}

    def links(s):
        """The pairs to draw with grey.bones: one figure, the face tied to its bone."""
        a = [(s.names[p], n) for n, p in zip(s.names, s.par) if p >= 0] + [(n, n + "*") for k, n in enumerate(s.names) if k not in s.par and n != s.on]
        if s.face is not None:
            a += s.face.links + [(s.on, "hinge R"), (s.on, "hinge L")]
        return a

    def at(s, bone, p):
        """A point given in the rest pose, carried by one bone."""
        b = s.i[bone]
        return np.asarray(p, float) @ s.R[b].T + s.T[b]

    def skin(s, v, w):
        out = np.zeros_like(v, dtype=np.float64)
        for b in np.nonzero(w.max(0) > 0)[0]:
            k = w[:, b] > 0
            out[k] += w[k, b][:, None] * (v[k] @ s.R[b].T + s.T[b])
        return out.astype(np.float32)


class Face:
    """The rig inside a face: a skull that never bends, and on it everything that has a joint of its own. It is built and moved bare, before there is a skin.
    marks: {name: (x, y, z)} at rest in the head's own frame, any units, x to its own side "R", y forward, z up. Give only what this face has: a beak has no lips, a robot may
    have nothing but lids. Sided names end in " R" and " L". Known names: chin, jaw R/L (its corner), lip up, lip low, corner R/L, tongue 0, 1, 2 (root to tip), eye R/L (middle of the
    ball), lid up R/L, lid low R/L, brow in/mid/out R/L, cheek R/L, nose R/L (wings), ear R/L (root), ear tip R/L; any other name is skull and stays.
    hinge: the middle of the line through both jaw joints (in front of the ears)."""
    LINKS = [("crown", "brow"), ("brow", "nose"), ("nose", "nose R"), ("nose", "nose L"), ("jaw R", "chin"), ("jaw L", "chin"), ("hinge R", "jaw R"), ("hinge L", "jaw L"), ("hinge R", "hinge L"),
             ("lip up", "corner R"), ("lip up", "corner L"), ("lip low", "corner R"), ("lip low", "corner L"), ("tongue 0", "tongue 1"), ("tongue 1", "tongue 2")] + [
             (a + q, b + q) for q in (" R", " L") for a, b in (("brow in", "brow mid"), ("brow mid", "brow out"), ("ear", "ear tip"), ("eye", "gaze"), ("cheek", "corner"))]

    def __init__(s, marks, hinge):
        s.m = {k: np.asarray(v, float) for k, v in marks.items()}
        s.hinge = np.asarray(hinge, float)
        w = abs(s.m["jaw R"][0]) if "jaw R" in s.m else 0
        for q, k in ((" R", 1), (" L", -1)):
            s.m["hinge" + q] = s.hinge + (k * w, 0, 0)
        s.size = np.linalg.norm(s.m.get("chin", s.hinge + (0, 1, 0)) - s.hinge)               # hinge to chin: what the slides are measured by
        s.links = [(a, b) for a, b in s.LINKS if a in s.m and (b in s.m or b.startswith("gaze"))]

    def jaw(s, p, open=0., side=0., share=1.):
        """Points carried by the jaw: it turns about the hinge and, opened wide, its joint also slides forward and down. side: degrees to the side. share: 1 bone and lower teeth, about .5 the corner of the mouth."""
        p = np.atleast_2d(np.asarray(p, float))
        w = np.full(len(p), float(share)) if np.ndim(share) == 0 else np.asarray(share, float)
        u = np.clip((open - 4) / 22, 0, 1)
        u = u * u * (3 - 2 * u)
        q = turn_about(turn_about(p, w, s.hinge, (-1, 0, 0), open), w, s.hinge, (0, 0, 1), side)
        return q + w[:, None] * s.size * np.array([.01 * side, .045 * u, -.02 * u])

    def solve(s, open=0., side=0., seal=0., reach=0., smile=(0, 0), blink=(0, 0), look=(0, 0), brow=((0, 0), (0, 0)), cheek=(0, 0), flare=0., ear=(0, 0), tongue=(0, 0)):
        """The handles, pairs are (R, L). open, side: jaw in degrees. seal 0..1: lips kept shut while the jaw drops. reach: lips forward. smile: corners out and up (minus: down). blink 0..1.
        look: degrees to R and up; the lids go with it. brow: (inner end, outer end) raised, for each side. cheek: raised. flare: wings of the nose. ear: degrees back (minus: forward).
        tongue: (tip raised in degrees, put out). Lengths in your units. Returns {name: place} in the head's frame, 'gaze R/L' ahead of each eye."""
        P, z, u = {}, np.zeros(3), np.array
        for k, p in s.m.items():
            n, q = (k[:-2], k[-1]) if k[-2:] in (" R", " L") else (k, "")
            j, x = (1 if q == "L" else 0), (-1. if q == "L" else 1.)
            if n in ("chin", "jaw"):
                p = s.jaw(p, open, side)[0]
            elif n == "lip low":
                up = s.m.get("lip up", p)
                p = s.jaw(p, open, side)[0] * (1 - seal) + (p + .5 * (s.jaw(p, open, side)[0] - p)) * seal + (0, reach, 0)
                p = np.where([0, 0, 1], np.minimum(p, up + .5 * (s.jaw(up, open, side)[0] - up) * seal), p)                 # never above the upper one
            elif n == "lip up":
                p = p + (s.jaw(p, open, side)[0] - p) * .5 * seal + (0, reach, .0012 * s.size * open * (1 - seal))
            elif n == "corner":
                p = s.jaw(p, open, side, .5 * (1 - .5 * seal))[0]
                p = p + x * u([smile[j] - .06 * reach, 0, 0]) + (0, .4 * reach - .3 * abs(smile[j]), .8 * smile[j]) - u([.17 * p[0] * min(open / 28, 1.2) * (1 - seal), 0, 0])
            elif n.startswith("tongue"):
                i = int(n[-1])
                p = s.jaw(p, open, side)[0]
                p = p + (0, tongue[1] * i / 2, np.tan(np.radians(tongue[0])) * abs(p[1] - P["tongue 0"][1]) if i else 0.)
            elif n.startswith("lid"):
                c = s.m["eye " + q]
                up, d = n == "lid up", p - c
                rest = np.degrees(np.arctan2(d[2], d[1]))                                                                # how high on the ball it sits
                shut = np.degrees(np.arctan2(s.m["lid low " + q][2] - c[2], s.m["lid low " + q][1] - c[1])) if "lid low " + q in s.m else 0.
                to = rest + (.75 if up else .25) * look[1]
                to = to + ((shut + 3) - to) * blink[j] if up else to + 4 * blink[j]
                p = c + rot((1, 0, 0), to - rest) @ d
            elif n.startswith("brow "):
                a, b = brow[j]
                p = p + (0, 0, {"brow in": a, "brow mid": (a + b) / 2, "brow out": b}[n])
            elif n == "cheek":
                p = p + (0, .3 * cheek[j], cheek[j])
            elif n == "nose" and q:
                p = p + (x * flare, 0, .2 * flare)
            elif n == "ear tip":
                p = s.m["ear " + q] + rot((0, 0, 1), x * ear[j]) @ (p - s.m["ear " + q])
            P[k] = p + z
        for q in "RL":
            if "eye " + q in s.m:
                P["gaze " + q] = s.m["eye " + q] + rot((0, 0, 1), -look[0]) @ rot((1, 0, 0), look[1]) @ np.array([0, .45 * s.size, 0])
        return P

    def bend(s, v, P, wide=.22, hold=None):
        """The skin follows the rig: points v at rest (head's frame), P from solve. Every mark carries its move, falling off over 'wide' of the jaw's length; the nearest marks share a point
        between them, the skull's own marks hold theirs still. A first skin, to judge the range in grey; a close shot gets its own shares, folds and lids after it."""
        n = [k for k in s.m if not k.startswith(("eye", "tongue", "hinge"))]
        M, D = np.stack([s.m[k] for k in n]), np.stack([P[k] - s.m[k] for k in n])
        w = np.exp(-((np.asarray(v, float)[:, None] - M[None]) ** 2).sum(2) / (wide * s.size) ** 2)
        return v + (w @ D) / np.maximum(w.sum(1, keepdims=True), 1.) * (1 if hold is None else np.asarray(hold)[:, None])


# ------------------------------------------------------------------------------------------------ soft things

class Cloth:
    """Points joined by links; held points follow, free ones fall. For a few hundred points: a peel, an ear, a strap."""

    def __init__(s, p, links, bends=(), stiff=.25, g=(0, 0, -9810.), air=.6):
        s.p = np.array(p, float)
        s.q = s.p.copy()
        s.L = np.array(links)
        s.l = np.linalg.norm(s.p[s.L[:, 0]] - s.p[s.L[:, 1]], axis=1)
        s.B = np.array(bends, int).reshape(-1, 2)
        s.b = np.linalg.norm(s.p[s.B[:, 0]] - s.p[s.B[:, 1]], axis=1)
        s.stiff, s.g, s.air = stiff, np.array(g, float), air

    def push(s, v):
        """Give every point this speed (units a second) from now on; call once, at the moment of letting go."""
        s.kick = np.asarray(v, float)

    def step(s, dt, held=None, at=None, solids=(), sub=24, it=10):
        """held: indices that are carried to 'at'. solids: functions p -> p that move points out of things."""
        h = dt / sub
        start = s.p[held].copy() if held is not None and len(held) else None
        for k in range(sub):
            v = (s.p - s.q) * np.exp(-s.air * h)
            if getattr(s, "kick", None) is not None:
                v = np.broadcast_to(s.kick * h, v.shape).copy() if np.ndim(s.kick) == 1 else s.kick * h
                s.kick = None
            s.q = s.p.copy()
            s.p = s.p + v + s.g * h * h
            goal = None if start is None else start + (np.asarray(at) - start) * (k + 1) / sub
            for _ in range(it):
                for E, l, w in ((s.L, s.l, 1.), (s.B, s.b, s.stiff)):
                    if not len(E):
                        continue
                    a, b = E[:, 0], E[:, 1]
                    d = s.p[b] - s.p[a]
                    n = np.linalg.norm(d, axis=1)
                    c = d * ((n - l) / np.maximum(n, 1e-9) * .5 * w)[:, None]
                    m = np.zeros((len(s.p), 1))
                    x = np.zeros_like(s.p)
                    np.add.at(x, a, c)
                    np.add.at(x, b, -c)
                    np.add.at(m, a, 1)
                    np.add.at(m, b, 1)
                    s.p = s.p + 1.6 * x / np.maximum(m, 1)
                if goal is not None:
                    s.p[held] = goal
            for f in solids:
                r = f(s.p)
                hit = np.linalg.norm(r - s.p, axis=1) > 1e-6
                s.q[hit] = r[hit] - (s.p[hit] - s.q[hit]) * .35      # touching costs speed
                s.p = r
            if goal is not None:
                s.p[held] = goal
        return s.p


def capsule(a, b, r):
    """A solid arm or finger that points may not enter."""
    a, b = np.asarray(a, float), np.asarray(b, float)

    def out(p):
        t = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
        c = a + t[:, None] * (b - a)
        d = p - c
        n = np.linalg.norm(d, axis=1)
        return np.where((n < r)[:, None], c + d / np.maximum(n, 1e-9)[:, None] * r, p)
    return out


def floor(z):
    return lambda p: np.where((p[:, 2] < z)[:, None], np.c_[p[:, :2], np.full(len(p), z)], p)


def bucket(centre, r, bottom, rim, wall=6.):
    """An open bin: things inside stay in, things outside stay out."""
    cx, cy = centre[:2]

    def out(p):
        p = p.copy()
        d = p[:, :2] - (cx, cy)
        n = np.maximum(np.linalg.norm(d, axis=1), 1e-9)
        low = p[:, 2] < rim
        inn, outn = low & (n < r) & (n > r - wall), low & (n >= r) & (n < r + wall)
        for m, k in ((inn, r - wall), (outn, r + wall)):
            p[m, :2] = np.array([cx, cy]) + d[m] / n[m, None] * k
        m = (n < r) & (p[:, 2] < bottom)
        p[m, 2] = bottom
        return p
    return out


# ------------------------------------------------------------------------------------------------ a grip on any object

def stick_distance(centre, axis, r, bend=None, radius=1e9):
    """How far points are from a stick (0 on its surface, minus inside). 'bend' with 'radius' curves it, as a banana or a handle."""
    centre, axis = np.asarray(centre, float), unit(axis)

    def d(p):
        q = p - centre
        if bend is None:
            return np.linalg.norm(q - (q @ axis)[:, None] * axis, axis=1) - r
        b = unit(np.asarray(bend, float) - axis * (np.asarray(bend, float) @ axis))
        n = np.cross(axis, b)
        o = q - b * radius
        flat = o - (o @ n)[:, None] * n
        return np.sqrt((np.linalg.norm(flat, axis=1) - radius) ** 2 + (q @ n) ** 2) - r
    return d


def close_fingers(rig, points, weights, fingers, distance, most=(75, 85, 60), press=.4, step=1.5):
    """Close each finger, joint by joint from the palm outwards, until its flesh meets the object.
    fingers: {name: [(bone, axis in the rest pose), ...]}. distance: points -> how far from the surface (see stick_distance; any shape works).
    Everything in the rest pose of the hand. Returns {bone: (axis, degrees)} for solve(curl=...), and {bone: gap left} to read: a gap over 1 is a finger in the air."""
    curl, gap = {}, {}
    for name, joints in fingers.items():
        bones = [rig.i[b] for b, _ in joints]
        near = weights[:, bones].sum(1) > .5
        P, W = points[near], weights[near]
        own = np.argmax(W[:, bones], 1)
        ang = [0.] * len(joints)
        for j, (b, ax) in enumerate(joints):
            while True:
                trial = dict(curl)
                trial.update({joints[k][0]: (joints[k][1], ang[k]) for k in range(len(joints))})
                d = distance(rig.solve(curl=trial).skin(P, W).astype(float))
                g = float(d[own >= j].min()) if j < len(joints) - 1 else float(d[own == j].min())
                here = float(d[own == j].min())
                if g < -press or ang[j] >= most[min(j, len(most) - 1)]:
                    break
                ang[j] += step
            ang[j] = max(ang[j] - step, 0.) if g < -press else ang[j]
            gap[b] = here
        curl.update({joints[k][0]: (joints[k][1], ang[k]) for k in range(len(joints))})
    return curl, gap


def settle(cost, x, step=16., least=.5):
    """The lowest point near x: try each number up and down, keep what helps, halve the step. Slow and simple, needs only numpy."""
    x = np.array(x, float)
    f = cost(x)
    while step >= least:
        better = False
        for i in range(len(x)):
            for d in (step, -step):
                y = x.copy()
                y[i] += d
                g = cost(y)
                if g < f:
                    x, f, better = y, g, True
                    break
        if not better:
            step /= 2
    return x, f


def fit_digit(rig, points, weights, joints, distance, start=None, press=.4, rest=.02):
    """A thumb, a big toe, a claw: a digit that does not simply curl. joints: [(bone, [axis, ...], (least, most)), ...]; finds the angles that lay every joint on the object without entering it.
    Returns ({bone: (axis, degrees)}, {bone: gap})."""
    bones = [rig.i[b] for b, _, _ in joints]
    near = weights[:, bones].sum(1) > .5
    P, W = points[near][::3], weights[near][::3]
    own = np.argmax(W[:, bones], 1)
    size = [len(a) for _, a, _ in joints]
    lim = [m for _, a, m in joints for _ in a]

    def curl(x):
        out, k = {}, 0
        for (b, axes, _), n in zip(joints, size):
            R = np.eye(3)
            for a, v in zip(axes, x[k:k + n]):
                R = R @ rot(a, v)
            k += n
            c = np.clip((np.trace(R) - 1) / 2, -1, 1)
            w = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]])
            out[b] = (w if np.linalg.norm(w) > 1e-8 else np.array([1., 0, 0]), float(np.degrees(np.arccos(c))))
        return out

    def cost(x):
        d = distance(rig.solve(curl=curl(x)).skin(P, W).astype(float))
        g = np.array([d[own == j].min() for j in range(len(joints))])
        over = sum(max(v - m[1], 0) + max(m[0] - v, 0) for v, m in zip(x, lim))
        return float(((g[1:] + press) ** 2).sum() + 4 * np.minimum(g + 1.2, 0).dot(np.minimum(g + 1.2, 0)) + rest * .01 * np.dot(x, x) + over ** 2)
    best = None
    n = sum(size)
    for s in ([start] if start is not None else []) + [np.zeros(n)] + [np.random.default_rng(k).uniform([m[0] for m in lim], [m[1] for m in lim]) for k in range(5)]:
        r = settle(cost, s)
        best = r if best is None or r[1] < best[1] else best
    c = curl(best[0])
    d = distance(rig.solve(curl=c).skin(P, W).astype(float))
    return c, {b: float(d[own == j].min()) for j, (b, _, _) in enumerate(joints)}


def press(points, normals, distance, soft=2.2, swell=.35, reach=5.):
    """Flesh against something hard: what would be inside is laid on the surface, what is just beside it swells a little.
    points and normals in the posed shape, distance as in close_fingers. soft: the deepest dent it may take (more is left, and reported as the second value)."""
    p = np.asarray(points, float).copy()
    d = distance(p)
    e = .05
    g = np.stack([distance(p + e * np.eye(3)[k]) - distance(p - e * np.eye(3)[k]) for k in range(3)], 1) / (2 * e)
    g = unit(g)
    inside = d < 0
    p[inside] += g[inside] * np.minimum(-d[inside], soft)[:, None]
    if inside.any():
        far, i = nearest(p, np.asarray(points, float)[inside], reach)
        near = ~inside & np.isfinite(far)
        dent = np.minimum(-d[inside], soft)[i[near]]
        p[near] += np.asarray(normals, float)[near] * (swell * dent * np.sin(np.pi * np.clip(far[near] / reach, 0, 1)))[:, None]
    return p, float(max(-d.min() - soft, 0))


# --- does anything pass through -------------------------------------------------------------------
def pokes(inner, skin, faces, reach=6., slack=.8):
    """Points of `inner` (teeth, gums, a bone, a filling) that stand outside the closed-in `skin`: (how many, deepest mm, their indices).
    Give only the outer skin near them (not the inside of a mouth). Run it over the whole range of the moving part, not on one pose."""
    skin = np.asarray(skin, float); n = np.zeros_like(skin)
    f = np.cross(skin[faces[:, 1]] - skin[faces[:, 0]], skin[faces[:, 2]] - skin[faces[:, 0]])
    for k in range(3):
        np.add.at(n, faces[:, k], f)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    inner = np.asarray(inner, float); deep = np.zeros(len(inner))
    for a in range(0, len(inner), 400):
        p = inner[a:a + 400]; near = skin[((skin > p.min(0) - reach) & (skin < p.max(0) + reach)).all(1)]
        if not len(near):
            continue
        m = n[((skin > p.min(0) - reach) & (skin < p.max(0) + reach)).all(1)]
        d = ((p[:, None] - near[None])**2).sum(2); i = d.argmin(1); v = p - near[i]; out = (v*m[i]).sum(1)
        side = np.linalg.norm(v - out[:, None]*m[i], axis=1); deep[a:a + 400] = np.where((side < slack) & (out < reach), np.maximum(out, 0), 0)
    hit = np.nonzero(deep > .05)[0]
    return len(hit), float(deep.max(initial=0)), hit


def blur_velocity(now, soon, dt):
    """What Blender's "velocity" point attribute wants for geometry rewritten on every frame: units per SECOND, not per frame.
    now, soon: the same points dt seconds apart, in scene units (metres)."""
    return ((np.asarray(soon) - np.asarray(now))/dt).astype(np.float32)
