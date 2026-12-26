"""Stage 4, mass: one continuous skin round the bones, that follows them. numpy only, so it runs in Blender and in the grey preview alike.
    F = Flesh(); F.limb(a, b, ra, rb); F.ball(c, r); F.cut(...)          the body at rest: muscles and fat as simple volumes that melt into each other
    v, f = F.skin(.006)                                                   one closed skin, squares, evenly spread (they subdivide well)
    w = weights(v, f, A, B, r)                                            who carries which point
    V = pose(v, f, w, (A, B, S), (A_t, B_t, S_t))                         the skin on every frame, joints kept full
    V = jiggle(V, soft, fps)                                              what is loose comes late
A bone is given by its two ends and a direction to its side (S), at rest and on every frame: that is all a movement made with move and act has anyway. Any unit, as long as it is one."""
import numpy as np


def _u(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)


class Flesh:
    def __init__(s):
        s.q = []

    def limb(s, a, b, ra, rb=None, melt=None, flat=None):
        """A stretch from a to b, ra thick at the start, rb at the end. melt: how far it runs into what is there already (default .6 of the thinner radius): small for a finger on a hand, large for a thigh in a hip.
        flat: (direction, share) squeezed along that direction to this share: a forearm (.8), a foot, a fin, a blade (.15)."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        rb = ra if rb is None else rb
        u, r = b - a, max(ra, rb)
        fl = None if flat is None else (_u(np.asarray(flat[0], float)), float(flat[1]))

        def d(p):
            if fl is not None:
                m = p - a
                p = p + (m @ fl[0])[:, None] * fl[0] * (1 / fl[1] - 1) if abs(u @ fl[0]) < 1e-6 * r else p + ((m - np.clip((m @ u) / max(u @ u, 1e-12), 0, 1)[:, None] * u) @ fl[0])[:, None] * fl[0] * (1 / fl[1] - 1)
            t = np.clip(((p - a) @ u) / max(u @ u, 1e-12), 0, 1)
            g = np.linalg.norm(p - a - t[:, None] * u, axis=1) - (ra + (rb - ra) * t * t * (3 - 2 * t))
            return g * (fl[1] if fl is not None else 1.) ** .5
        s.q.append((d, np.minimum(a, b) - r, np.maximum(a, b) + r, .6 * min(ra, rb) if melt is None else melt, 1))
        return s

    def ball(s, c, r, turn=None, melt=None):
        """An egg: r one number or three (along its own x, y, z), turn a rotation (3, 3) that places those axes."""
        c, r = np.asarray(c, float), np.asarray(r, float) * np.ones(3)
        T = np.eye(3) if turn is None else np.asarray(turn, float)

        def d(p):
            q = (p - c) @ T
            k, g = np.linalg.norm(q / r, axis=1), np.linalg.norm(q / r ** 2, axis=1)
            return k * (k - 1) / np.maximum(g, 1e-9)
        e = np.sqrt((T ** 2 @ r ** 2))
        s.q.append((d, c - e, c + e, .5 * r.min() if melt is None else melt, 1))
        return s

    def rope(s, pts, r, melt=.0):
        """One long part through many points (a tail, a trunk, a finger, a neck): r one number or one for each point. As single limbs melted into each other it gets a knot at every joint, because melting adds flesh where two parts overlap; a rope has none."""
        P = np.asarray(pts, float)
        r = np.asarray(r, float) * np.ones(len(P))

        def d(p):
            out = np.full(len(p), 1e18)
            for a, b, x, y in zip(P, P[1:], r, r[1:]):
                u = b - a
                t = np.clip(((p - a) @ u) / max(u @ u, 1e-12), 0, 1)
                out = np.minimum(out, np.linalg.norm(p - a - t[:, None] * u, axis=1) - x - (y - x) * t)
            return out
        s.q.append((d, P.min(0) - r.max(), P.max(0) + r.max(), melt, 1))
        return s

    def cut(s, melt=None):
        """The volume added last is taken away instead: an eye socket, a mouth, the hollow behind a jaw."""
        d, lo, hi, k, _ = s.q[-1]
        s.q[-1] = (d, lo, hi, k if melt is None else melt, -1)
        return s

    def both(s, first=0, plane=1):
        """Everything added since number 'first' once more, mirrored through the middle (plane 1: y turns to -y). n = len(F.q) before, F.both(n) after."""
        m = np.ones(3)
        m[plane] = -1
        for d, lo, hi, k, g in s.q[first:]:
            p, q = lo * m, hi * m
            s.q.append(((lambda x, d=d: d(x * m)), np.minimum(p, q), np.maximum(p, q), k, g))
        return s

    def at(s, p):
        """How far points are from the skin: below 0 is inside."""
        out = np.full(len(p), 1e6)
        for d, lo, hi, k, g in s.q:
            near = np.flatnonzero(((p > lo - 2 * k - .02 * (hi - lo).max()) & (p < hi + 2 * k + .02 * (hi - lo).max())).all(1))
            if len(near):
                x, o = d(p[near]), out[near]
                h = np.maximum(k - np.abs(o - g * x), 0) / max(k, 1e-12)
                out[near] = np.minimum(o, x) - h * h * k / 4 if g > 0 else np.maximum(o, -x) + h * h * k / 4
        return out

    def skin(s, h, even=6):
        """The skin at a mesh width of h: v (n, 3), f (m, 4), outside facing out. Finer than a quarter of the thinnest part, or that part gets holes. even: rounds that spread the points and pull them back onto the surface."""
        lo = np.min([q[1] - q[3] for q in s.q if q[4] > 0], 0) - 2.5 * h
        hi = np.max([q[2] + q[3] for q in s.q if q[4] > 0], 0) + 2.5 * h
        n = np.ceil((hi - lo) / h).astype(int) + 1
        if n.prod() > 6e7:
            raise ValueError(f"flesh.skin: {n.prod() / 1e6:.0f} million cells. Make fine parts (hands, face) as a skin of their own, or h larger")
        D = np.full(n, 1e6, np.float32)
        for d, a, b, k, g in s.q:
            i, j = np.clip(((a - k - lo) / h).astype(int) - 2, 0, n), np.clip(np.ceil((b + k - lo) / h).astype(int) + 3, 0, n)
            box = tuple(slice(x, y) for x, y in zip(i, j))
            p = np.stack(np.meshgrid(*[lo[c] + h * np.arange(i[c], j[c]) for c in range(3)], indexing="ij"), -1)
            x = d(p.reshape(-1, 3)).reshape(p.shape[:3]).astype(np.float32)
            o = D[box]
            m = np.maximum(k - np.abs(o - g * x), 0) / max(k, 1e-12)
            D[box] = np.minimum(o, x) - m * m * k / 4 if g > 0 else np.maximum(o, -x) + m * m * k / 4
        v, f = _nets(D)
        v = v * h + lo
        L = around(f, len(v))
        for r in range(even + 2):
            if r < even:
                m = L(v) - v
                g = s.slope(v, h)
                v = v + .6 * (m - (m * g).sum(1, keepdims=True) * g)                        # along the surface only
            v = v - np.clip(s.at(v), -h, h)[:, None] * s.slope(v, h)
        return v, f

    def slope(s, p, h):
        """The way out of the body at points on or near it."""
        e = .35 * h * np.eye(3)
        return _u(np.stack([s.at(p + e[k]) - s.at(p - e[k]) for k in range(3)], 1))


def _nets(D):
    """One point in every cell the surface goes through, one square for every grid line it crosses."""
    I = D < 0
    n = np.array(D.shape)
    c = np.zeros(n - 1, np.int8)
    for a in (0, 1):
        for b in (0, 1):
            for e in (0, 1):
                c += I[a:n[0] - 1 + a, b:n[1] - 1 + b, e:n[2] - 1 + e]
    cell = np.argwhere((c > 0) & (c < 8))
    num = np.full(n - 1, -1)
    num[tuple(cell.T)] = np.arange(len(cell))
    P, K = np.zeros((len(cell), 3)), np.zeros(len(cell))
    for ax in range(3):
        o = [x for x in range(3) if x != ax]
        for a in (0, 1):
            for b in (0, 1):
                s = np.zeros(3, int)
                s[o[0]], s[o[1]] = a, b
                e = s.copy()
                e[ax] = 1
                x, y = D[tuple((cell + s).T)], D[tuple((cell + e).T)]
                m = (x < 0) != (y < 0)
                q = np.repeat(s[None].astype(float), m.sum(), 0)
                q[:, ax] = x[m] / (x[m] - y[m])
                P[m] += q
                K[m] += 1
    v = cell + P / K[:, None]
    F = []
    for ax in range(3):
        o = [(ax + 1) % 3, (ax + 2) % 3]
        a = [slice(1, -1)] * 3
        b = list(a)
        a[ax], b[ax] = slice(0, -1), slice(1, None)
        x, y = I[tuple(a)], I[tuple(b)]
        g = np.argwhere(x != y)
        g[:, o[0]] += 1
        g[:, o[1]] += 1
        q = []
        for s, e in ((0, 0), (1, 0), (1, 1), (0, 1)):
            k = g.copy()
            k[:, o[0]] -= s
            k[:, o[1]] -= e
            q.append(num[tuple(k.T)])
        q = np.stack(q, 1)
        out = x[tuple((g - np.eye(3, dtype=int)[o[0]] - np.eye(3, dtype=int)[o[1]]).T)]
        F.append(np.where(out[:, None], q, q[:, ::-1]))
    return v, np.concatenate(F)


def around(f, n):
    """A function that gives for every point the middle of its neighbours. x (n, k)."""
    e = np.concatenate([f[:, [i, (i + 1) % f.shape[1]]] for i in range(f.shape[1])])
    e = np.unique(np.sort(np.concatenate([e, e[:, ::-1]]), 1), axis=0)
    a, b = np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]]
    k = np.maximum(np.bincount(a, minlength=n), 1)
    return lambda x: np.stack([np.bincount(a, x[b, c], n) for c in range(x.shape[1])], 1) / k[:, None]


def normals(v, f):
    """The way out at every point, from the faces."""
    g = np.cross(v[f[:, 2]] - v[f[:, 0]], v[f[:, 3 % f.shape[1]]] - v[f[:, 1]]) if f.shape[1] == 4 else np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    return _u(np.stack([sum(np.bincount(f[:, k], g[:, c], len(v)) for k in range(f.shape[1])) for c in range(3)], 1))


def weights(v, f, A, B, r, soften=8, sharp=4., only=None):
    """Which bone carries which point: v, f the skin at rest; A, B (bones, 3) the bones at rest; r (bones,) the flesh round each (its radius). soften: rounds of blending over the skin, not through the air, so a hand that lies
    near a thigh at rest is not glued to it. sharp: high = stiff parts with short bends (an insect, armour), low = rubbery. only: {bone: mask of points} where a bone may carry nothing else. Returns (n, bones), rows sum to 1."""
    A, B, r = np.asarray(A, float), np.asarray(B, float), np.asarray(r, float)
    u = B - A
    W = np.zeros((len(v), len(A)))
    for b in range(len(A)):
        t = np.clip(((v - A[b]) @ u[b]) / max(u[b] @ u[b], 1e-12), 0, 1)
        W[:, b] = np.linalg.norm(v - A[b] - t[:, None] * u[b], axis=1) / r[b]
    W = np.exp(-sharp * (W - W.min(1, keepdims=True)) * 2)
    for b, m in (only or {}).items():
        W[m, b] = 0
    W /= W.sum(1, keepdims=True)
    L = around(f, len(v))
    for _ in range(soften):
        W = .5 * W + .5 * L(W)
    W[W < .02] = 0
    return W / W.sum(1, keepdims=True)


def frame(A, B, S):
    """Rotations of bones from their two ends and a side direction: (..., 3) each -> (..., 3, 3), columns along, side, third."""
    x = _u(np.asarray(B, float) - A)
    s = np.asarray(S, float)
    z = _u(np.cross(x, s - (s * x).sum(-1, keepdims=True) * x))
    return np.stack([x, np.cross(z, x), z], -1)


def pose(v, f, w, rest, now, full=8, stretch=True):
    """The skin on every frame. rest = (A, B, S), each (bones, 3); now = (A, B, S), each (frames, bones, 3): both ends of every bone and a direction to its side that turns with it (the hinge of a knee, the thumb's side of a forearm).
    A bone that turns along its own length (a forearm under a turning hand, a neck, a tail) may have a fourth entry in now: the side direction at its FAR end. The turn is then spread over the whole bone, as in a real forearm, and nothing is wrung out at one ring.
    full: rounds of keeping the skin's own small shape after it was bent. Plain weights collapse a folded elbow and pinch a turned wrist; this puts the lost flesh back. 0 = plain. stretch: a bone that is longer now than at rest takes its flesh along and gets thinner by as much, a shorter one gets thick.
    Returns (frames, points, 3)."""
    A0, B0, S0 = (np.asarray(k, float) for k in rest)
    A, B, S = (np.asarray(k, float) for k in now[:3])
    R0, R = frame(A0, B0, S0), frame(A, B, S)
    k = np.linalg.norm(B - A, axis=-1) / np.maximum(np.linalg.norm(B0 - A0, axis=-1), 1e-12) if stretch else np.ones(A.shape[:2])
    thin = np.clip(k, .5, 2.) ** -.5
    use = [np.flatnonzero(w[:, b] > 0) for b in range(w.shape[1])]
    local = [(v[u] - A0[b]) @ R0[b] for b, u in enumerate(use)]
    wring = np.zeros(A.shape[:2])
    if len(now) > 3:
        e = frame(A, B, now[3])
        wring = np.unwrap(np.arctan2((e[..., 1] * R[..., 2]).sum(-1), (e[..., 1] * R[..., 1]).sum(-1)), axis=0)
    along = [np.clip(q[:, 0] / max(np.linalg.norm(B0[b] - A0[b]), 1e-12), 0, 1) for b, q in enumerate(local)]
    n = len(v)
    L = around(f, n)

    def calm(x):
        for _ in range(full):
            x = .5 * x + .5 * L(x)
        return x

    def axes(x):
        g = normals(x, f)
        a = x[near] - x
        a = _u(a - (a * g).sum(1, keepdims=True) * g)
        return np.stack([a, np.cross(g, a), g], -1)
    out = np.empty((len(A), n, 3), np.float32)
    if full:
        near = np.zeros(n, int)
        near[f[:, 0]], near[f[:, 1]], near[f[:, 2]], near[f[:, 3 % f.shape[1]]] = f[:, 1], f[:, 2], f[:, 3 % f.shape[1]], f[:, 0]
        c0 = calm(v)
        small = np.einsum("nji,nj->ni", axes(c0), v - c0)
    for t in range(len(A)):
        x = np.zeros((n, 3))
        for b, u in enumerate(use):
            if len(u):
                q = local[b] * (k[t, b], thin[t, b], thin[t, b])
                if wring[t, b]:
                    c_, s_ = np.cos(wring[t, b] * along[b]), np.sin(wring[t, b] * along[b])
                    q = np.stack([q[:, 0], c_ * q[:, 1] - s_ * q[:, 2], s_ * q[:, 1] + c_ * q[:, 2]], 1)
                x[u] += w[u, b][:, None] * (q @ R[t, b].T + A[t, b])
        if full:
            c = calm(x)
            x = c + np.einsum("nij,nj->ni", axes(c), small)
        out[t] = x
    return out


def jiggle(V, soft, fps, f=4., z=.28, most=None, sub=8):
    """Loose flesh, ears, jowls, a belly, a load of sacks: V (frames, n, 3) the posed skin, soft (n,) 0 firm to 1 loose. Each point is hung on its place by a spring: it stays behind when the body sets off and swings on when it stops. f: swings a second (a belly
    2 to 4, a cheek 6 to 9; large bodies slower), z: how soon it dies. most: the furthest it may get away, in your unit. Only its lag is taken, so nothing drifts."""
    V = np.asarray(V, float)
    k = np.flatnonzero(np.asarray(soft) > .01)
    if not len(k) or len(V) < 3:
        return V
    s = np.asarray(soft)[k][:, None]
    X, h, w = V[:, k], 1 / fps / sub, 2 * np.pi * f
    x, u, out = X[0].copy(), (X[1] - X[0]) * fps, V.copy()
    for t in range(1, len(V)):
        for j in range(sub):
            goal = X[t - 1] + (X[t] - X[t - 1]) * (j + 1) / sub
            u = u + h * (w * w * (goal - x) - 2 * z * w * u + 2 * z * w * (X[t] - X[t - 1]) * fps)
            x = x + h * u
        off = (x - X[t]) * s
        if most is not None:
            off = off * np.minimum(1, most / np.maximum(np.linalg.norm(off, axis=1, keepdims=True), 1e-9))
        out[t, k] = X[t] + off
    return out


def swell(V, f, where, how):
    """Muscle that works, a chest that breathes, a throat that swallows, a cheek with food in it: pushes the skin out along its own normals. where (n,) 0 to 1, soft at the edges (`near` makes one); how (frames,) in your unit, minus sinks in.
    A muscle is thick when it is short: take how from the joint it bends (elbow folded: upper arm +4 to 8 % of its thickness on the inside; leg pushes off: haunch hard and high), from the load for a leg that stands, from move's breath for ribs."""
    V = np.asarray(V, float)
    k = np.flatnonzero(np.asarray(where) > .005)
    out = V.copy()
    for t in np.flatnonzero(np.abs(how) > 1e-9):
        out[t, k] += (normals(V[t], f)[k] * (np.asarray(where)[k] * how[t])[:, None])
    return out


def near(v, c, r):
    """A soft patch for swell and jiggle: 1 at c, 0 at r away (one number, or three for an egg)."""
    d = np.clip(1 - np.linalg.norm((np.asarray(v, float) - c) / r, axis=1), 0, 1)
    return d * d * (3 - 2 * d)


def lie_on(V, floor=0., spread=.6, soft=.004):
    """Flesh that carries weight goes flat and wide: every point below the floor is lifted onto it, and what was below goes out to the sides. floor: a height or a function of (n, 2) places giving heights (a stone, a stair, a seat). soft: how gently it lands, in your unit.
    Without it a paw is a ball that dips into the ground, a seat is a shape that stops at a chair. Bones stay where they were: if more than a third of a sole goes under, mend the movement."""
    V = np.asarray(V, float).copy()
    h = (lambda p: np.full(len(p), float(floor))) if np.isscalar(floor) else floor
    for x in V:
        g = h(x[:, :2])
        d = x[:, 2] - g
        k = np.flatnonzero(d < soft)
        if not len(k):
            continue
        deep = np.maximum(-d[k], 0)
        x[k, 2] = g[k] + soft * np.exp(np.minimum(d[k] / soft - 1, 0))
        if spread and deep.max() > 0:
            i = np.flatnonzero(d < 2 * deep.max())
            q = np.floor(x[i, :2] / .12 / max(np.ptp(x[:, 2]), 1e-9)).astype(int)                  # each foot by itself, by where it stands
            _, n = np.unique(q, axis=0, return_inverse=True)
            n = np.ravel(n)
            m = np.zeros(n.max() + 1)
            np.maximum.at(m, n, np.maximum(-d[i], 0))
            m = np.maximum(m[n], 1e-9)
            c = np.stack([np.bincount(n, x[i, a]) / np.bincount(n) for a in (0, 1)], 1)[n]
            a = x[i, :2] - c
            far = np.zeros(n.max() + 1)
            np.maximum.at(far, n, np.linalg.norm(a, axis=1))
            x[i, :2] += a / np.maximum(far[n], 1e-9)[:, None] * (spread * m * np.exp(-(np.maximum(d[i], 0) / m) ** 2))[:, None]      # what was below goes out to the sides, most just above the ground
    return V


def folds(v, along, apart, deep, on=1., uneven=.5, seed=0):
    """Folds in the mesh itself, for skin that is wider than what it covers (hide at a knee, a trunk, a neck, a wrist, an old face): how far every point goes out along its normal. v += normals(v, f) * folds(...)[:, None], on the body at rest, before weights.
    along: per point, metres along the limb (folds lie across it); apart: metres from fold to fold (a number or per point); deep: metres; on: per point 0 to 1, where there are folds at all (near a joint 1, away from it 0). uneven 0 to 1: how much they wander, fork and fade: 0 is a hose.
    Only folds wider than four cells of the skin belong here; finer ones into the material (shade.hide)."""
    v, along = np.asarray(v, float), np.asarray(along, float)
    g = np.random.default_rng(seed)
    a = np.broadcast_to(np.asarray(apart, float), along.shape)
    size = float(np.median(a))

    def wander(big):
        o = np.zeros(len(v))
        for _ in range(5):
            d = g.normal(size=3)
            d /= np.linalg.norm(d)
            o += np.sin(v @ d * 6.283 / (big * g.uniform(.7, 1.6)) + g.uniform(0, 6.28))
        return o / 2.2
    p = along / a + uneven * (.55 * wander(size * 7) + .30 * wander(size * 2.6))
    roll = np.abs(np.sin(np.pi * p)) ** (.55 - .2 * uneven)                            # round rolls with a sharp valley between them, never a sine
    fade = np.clip(1 - uneven * (.45 + .55 * wander(size * 4)), .15, 1.15)              # one is deep, its neighbour hardly there
    return np.asarray(on, float) * deep * fade * (roll - .72)


def sheet(E, thick, fine=4, rim=.0, swell=.0, seed=0):
    """A moving net of points (an ear, a fin, a wing's skin, a leaf, a comb, a jowl) as a body with thickness and a round rim. A sheet of no thickness, or an even one, reads as cardboard.
    E: (frames, rows, across, 3), row 0 the root; or (rows, across, 3). thick: (rows, across) or a pair (at the root, at the free rim), whole thickness in metres. fine: how many times finer. rim: how uneven the free edge runs (metres: nicks, waves); swell: soft bumps of the surface (metres).
    Returns v at rest (frame 0), f, V (frames, points, 3), u (points, 2) = how far from the root, how far across. For skinned.Body(..., smooth=1); veins and creases by u."""
    from . import act
    E = np.asarray(E, float)
    if E.ndim == 3:
        E = E[None]
    n, r, c = E.shape[:3]
    R, C = (r - 1) * fine + 1, (c - 1) * fine + 1
    G = act.spline(act.spline(E, 1, R), 2, C)
    th = np.asarray(thick, float)
    size = float(np.linalg.norm(G[0, -1] - G[0, 0], axis=-1).mean())
    wide = float(np.linalg.norm(np.diff(G[0], axis=1), axis=-1).sum(1).mean())

    def places(k, first, last):
        """even places, and close ones at the free edges for the round of the rim"""
        a = np.linspace(0, 1, k)
        z = 1 - np.cos(np.linspace(0, np.pi / 2, 6)[1:])
        return np.unique(np.r_[a[(a > first) | (a == 0)] if not first else np.r_[0, first * z, a[a > first * 1.3]], (1 - last * z) if last else []].round(9))
    e = float(th.ravel()[-1] if th.shape == (2,) else np.median(th[-1])) / 2
    ps, pt = places(R, 0, min(e / size, .2)), places(C, min(e / wide, .2), min(e / wide, .2))
    ps, pt = ps[(ps <= 1 - e / size * 1.3) | (ps >= 1 - e / size * 1.001)], pt[(pt <= 1 - e / wide * 1.3) | (pt >= 1 - e / wide * 1.001)]

    def pick(X, axis, p):
        q = p * (X.shape[axis] - 1)
        i = np.minimum(q.astype(int), X.shape[axis] - 2)
        h = (q - i).reshape([-1 if k == axis else 1 for k in range(X.ndim)])
        return np.take(X, i, axis) * (1 - h) + np.take(X, i + 1, axis) * h
    G = pick(pick(G, 1, ps), 2, pt)
    s, t = np.meshgrid(ps, pt, indexing="ij")
    if th.shape == (2,):
        th = th[0] + (th[1] - th[0]) * s ** .7
    else:
        th = pick(pick(act.spline(act.spline(th[None, ..., None], 1, R), 2, C), 1, ps), 2, pt)[0, ..., 0]
    g = np.random.default_rng(seed)

    def soft(k):
        return sum(np.sin(6.283 * (g.uniform(-k, k) * s + g.uniform(-k, k) * t) + g.uniform(0, 6.28)) for _ in range(7)) / 2.6
    du, dv = np.gradient(G, axis=1), np.gradient(G, axis=2)
    N = _u(np.cross(du, dv))
    du = np.gradient(G, axis=1)
    G = G + N * (swell * soft(2.5))[None, ..., None] + _u(du) * (rim * soft(6) * s ** 3)[None, ..., None]
    # near every free edge the thickness goes to nothing on a quarter circle: that is the round rim
    away = np.minimum((1 - s) * size, np.minimum(t, 1 - t) * wide)
    q = np.clip(away / np.maximum(th / 2, 1e-9), 0, 1)
    half = th / 2 * np.sqrt(np.clip(1 - (1 - q) ** 2, 0, 1)) + th * .02
    A, B = G + N * half[None, ..., None], G - N * half[None, ..., None]
    V = np.concatenate([A.reshape(n, -1, 3), B.reshape(n, -1, 3)], 1)
    m = s.size
    k = np.arange(m).reshape(s.shape)
    top = np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4)
    ring = np.r_[k[0, :], k[1:, -1], k[-1, -2::-1], k[-2:0:-1, 0]]
    nx = np.roll(ring, -1)
    side = np.stack([ring, nx, nx + m, ring + m], -1)
    f = np.concatenate([top, top[:, ::-1] + m, side])
    return V[0].copy(), f, V, np.tile(np.stack([s, t], -1).reshape(-1, 2), (2, 1))


def check(V, f, v=None, say=True):
    """Is the skin whole, and does it stay whole? Closed (no open edge), and over all frames: no face turned inside out against its neighbours, no point torn far from them, volume kept (a body does not lose a fifth of itself by sitting down). V (frames, n, 3)."""
    V = np.asarray(V, float)
    V = V[None] if V.ndim == 2 else V
    n = f.shape[1]
    e = np.sort(np.concatenate([f[:, [i, (i + 1) % n]] for i in range(n)]), 1)
    _, c = np.unique(e, axis=0, return_counts=True)
    vol = lambda x: sum((x[f[:, 0]] * np.cross(x[f[:, i]], x[f[:, i + 1]])).sum() for i in range(1, n - 1)) / 6
    long = lambda x: np.linalg.norm(x[e[:, 0]] - x[e[:, 1]], axis=1)
    r = V[0] if v is None else v
    v0, l0 = vol(r), np.maximum(long(r), 1e-9)
    ok = not (c < 2).any() and (c > 2).sum() < 20                                         # a few edges shared by four faces: two parts that only just touch. No hole
    if say:
        print("flesh, one closed skin:", "ok" if ok else f"MEND {np.sum(c < 2)} open edges, {np.sum(c > 2)} where parts touch (melt them, or move them apart)", f"{len(r)} points, {len(f)} faces")
    a = np.array([vol(x) / v0 for x in V])
    s = np.array([np.percentile(long(x) / l0, 99.5) for x in V])
    good = a.min() > .8 and a.max() < 1.25 and s.max() < 6
    if say:
        print("flesh, over the film:", "ok" if good else "MEND", f"volume {a.min():.2f} to {a.max():.2f} of the rest (frames {a.argmin()}, {a.argmax()}), longest stretch {s.max():.1f} at frame {s.argmax()}")
    return bool(ok and good)


# ---------------------------------------------------------------- the coat: short hair, fur, down, grass on a mossy thing


class Coat:
    """Strands rooted in a skin (squares), carried by it. Nothing is turned by bones: the lie of every hair is worked out anew from the skin itself on every frame, so over a bent knee it runs along the bend.
        c = Coat(v, f, lay, length, 200000)
        P = c.at(V[t])                                                          (strands, points, 3)
    v, f: the skin at rest. lay: (n, 3) which way hair runs at every point of it (need not lie in the skin). length: (n,) in your unit, 0 = bare; let it fade over a zone, never stop at a line. count: strands on the whole body.
    lean: degrees away from standing upright, one number or (n,) (a sleek coat 80, a fluffy one 50). rise: how much of that lean is still missing at the root (hair comes out steeper than it lies). clump: how wide a lock is (your unit), pull: how far its tips
    are drawn together, 0 to 1. wave: waviness as a share of the length. dense: (n,) 0 to 1, how closely it grows. c.root (places at rest), c.length, c.lock (a number for each lock) are there for colours."""

    def __init__(s, v, f, lay, length, count, lean=76., rise=.45, clump=0., pull=.5, wave=.03, uneven=.25, points=6, dense=None, seed=1):
        g = np.random.default_rng(seed)
        s.f, s.n, s.N = f, len(v), points
        a, b, c, d = (v[f[:, k]] for k in range(4))
        L = np.asarray(length, float) * np.ones(s.n)
        area = np.linalg.norm(np.cross(c - a, d - b), axis=1) / 2 * (L[f].mean(1) > 1e-4 * np.ptp(v, 0).max())
        if dense is not None:
            area = area * np.asarray(dense)[f].mean(1)
        s.tri = np.sort(g.choice(len(f), int(count), p=area / area.sum()))
        x, y = g.random((2, int(count)))
        s.bar = np.stack([(1 - x) * (1 - y), x * (1 - y), x * y, (1 - x) * y], 1)
        near = lambda q: np.einsum("nk,nk...->n...", s.bar, np.asarray(q, float)[f[s.tri]])
        s.near = near
        s.root, s.length = near(v), near(L) * (1 + uneven * g.normal(0, 1, int(count)).clip(-2, 2))
        s.length = np.maximum(s.length, 1e-6)
        nn = normals(v, f)
        lay = _u(lay - (lay * nn).sum(1, keepdims=True) * nn)
        t = lay[f].mean(1)                                                               # the lay written in each square's own two directions: that is how it travels with the skin
        E = np.stack([(b - a + c - d) / 2, (d - a + c - b) / 2], -1)
        G = np.einsum("nji,njk->nik", E, E)
        s.co = np.linalg.solve(G + 1e-12 * np.trace(G, axis1=1, axis2=2)[:, None, None] * np.eye(2), np.einsum("nji,nj->ni", E, t)[..., None])[..., 0]
        u = np.linspace(0, 1, points)[None]
        le = np.radians(near(lean * np.ones(s.n)) + g.normal(0, 5, int(count)))[:, None]
        way = le * (1 - rise * (1 - u) ** 2)                                             # the angle along the hair: steep at the root, lying down further on
        step = 1 / (points - 1)
        al = np.concatenate([0 * u[:, :1] * le, np.cumsum((np.sin(way[:, 1:]) + np.sin(way[:, :-1])) / 2 * step, 1)], 1)
        up = np.concatenate([0 * u[:, :1] * le, np.cumsum((np.cos(way[:, 1:]) + np.cos(way[:, :-1])) / 2 * step, 1)], 1)
        ph = g.uniform(0, 6.28, (2, int(count), 1))
        si = np.tan(np.radians(g.normal(0, 9, int(count))))[:, None] * al + wave * u * np.sin(6.5 * u + ph[0])
        up = np.maximum(up + .5 * wave * u * np.sin(5.5 * u + ph[1]), .02 * u)
        s.loc = np.stack([al, si, up], -1) * s.length[:, None, None]
        s.lead, s.lock = None, np.arange(int(count))
        if clump > 0:
            s.lead = _leaders(s.root + .35 * clump * np.sin(s.root[:, [1, 2, 0]] * 5 / clump), clump, g)
            s.lock = s.lead
            s.pull = (pull * u ** 1.5 * np.clip(g.normal(1, .3, (int(count), 1)), 0, 1.6)).clip(0, .95)[..., None]

    def at(s, v):
        f, v = s.f, np.asarray(v, float)
        a, b, c, d = (v[f[:, k]] for k in range(4))
        n = normals(v, f)
        E1, E2 = (b - a + c - d) / 2, (d - a + c - b) / 2
        t = _u(s.co[:, :1] * E1 + s.co[:, 1:] * E2)
        T = np.stack([sum(np.bincount(f[:, k], t[:, x], s.n) for k in range(4)) for x in range(3)], 1)
        T = _u(T - (T * n).sum(1, keepdims=True) * n)
        k, w = np.zeros(s.n), np.zeros(s.n)                                               # how the skin curves along the hair: a long hair follows it round instead of standing off
        for q in range(4):
            for i, j in ((f[:, q], f[:, (q + 1) % 4]), (f[:, (q + 1) % 4], f[:, q])):
                e = v[j] - v[i]
                h = (e * T[i]).sum(1)
                k += np.bincount(i, h * h * ((n[j] - n[i]) * e).sum(1) / np.maximum((e * e).sum(1), 1e-18), s.n)
                w += np.bincount(i, h * h, s.n)
        k = k / np.maximum(w, 1e-18)
        P, n, T, k = s.near(v), _u(s.near(n)), s.near(T), s.near(k)
        T = _u(T - (T * n).sum(1, keepdims=True) * n)
        B = np.cross(n, T)
        al = s.loc[..., 0]
        z = k[:, None] * al
        z = np.clip(z, -.6, 1.6)
        x = np.where(np.abs(z) < 1e-3, al, np.sin(z) / np.where(np.abs(z) < 1e-3, 1, z) * al)                    # rolled round the curve with its length kept
        y = -np.where(np.abs(z) < 1e-3, 0, (1 - np.cos(z)) / np.where(np.abs(z) < 1e-3, 1, z) * al)
        up = s.loc[..., 2]
        H = P[:, None] + (x + up * np.sin(z))[..., None] * T[:, None] + s.loc[..., 1:2] * B[:, None] + (y + up * np.cos(z))[..., None] * n[:, None]
        if s.lead is not None:
            H = H + s.pull * (H[s.lead] - H) * (np.linalg.norm(H[s.lead] - H, axis=-1, keepdims=True) < 2.5 * s.length[:, None, None])
        return H.astype(np.float32)


def _leaders(p, size, g):
    """For every point the nearest of a scattered set, about one in every cube of this size."""
    q = np.floor((p - p.min(0)) / size).astype(np.int64) + 1
    m = q.max(0) + 2
    key = lambda x: (x[:, 0] * m[1] + x[:, 1]) * m[2] + x[:, 2]
    o = g.permutation(len(p))
    u, i = np.unique(key(q[o]), return_index=True)
    who, best, near = o[i], np.full(len(p), 1e18), np.arange(len(p))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                k = key(q + (a, b, c))
                j = np.minimum(np.searchsorted(u, k), len(u) - 1)
                ok = u[j] == k
                d = np.where(ok, ((p - p[who[j]]) ** 2).sum(1), 1e18)
                m_ = d < best
                best[m_], near[m_] = d[m_], who[j][m_]
    return near
