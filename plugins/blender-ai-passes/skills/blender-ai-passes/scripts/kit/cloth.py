"""Cloth that weighs something and that wind can push, in plain numpy: washing, a flag, a curtain, a sail, a cape, a sheet thrown over a chair.
Metres, kilograms, seconds, z up. For up to about 2000 points, on the grey stage and in the final scene alike (hand `Sheet.p` of each frame to a mesh with the same faces).
For a strap or a peel in millimetres: act.Cloth. For heavy garments on a body with many layers: Blender's own cloth, baked."""
import numpy as np

KG = dict(silk=.06, shirt=.14, sheet=.17, towel=.45, denim=.40, canvas=.35, wool=.30, leather=.90)      # dry, for each square metre of one layer; wet: about double


def piece(w, drop, cell=.04, inside=None):
    """A flat piece hanging from z=0: x from -w/2 to w/2, down to -drop. inside(x, down) -> True where there is cloth (a sleeve, a neck hole, a triangle flag).
    Returns points (n, 3), faces (m, 3). cell: about 1/25 of the drop reads as cloth, 1/12 as a board."""
    nx, nz = max(2, int(round(w / cell)) + 1), max(2, int(round(drop / cell)) + 1)
    x, d = np.meshgrid(np.linspace(-w / 2, w / 2, nx), np.linspace(0, drop, nz))
    ok = np.ones(x.shape, bool) if inside is None else np.vectorize(lambda a, b: bool(inside(a, b)))(x, d)
    k = np.arange(nx * nz).reshape(nz, nx)
    a, b, c, e = k[:-1, :-1], k[:-1, 1:], k[1:, :-1], k[1:, 1:]
    full = ok[:-1, :-1] & ok[:-1, 1:] & ok[1:, :-1] & ok[1:, 1:]
    odd = (np.add.outer(np.arange(nz - 1), np.arange(nx - 1)) % 2).astype(bool)                       # the diagonals change sides, or the whole piece pulls one way
    F = np.concatenate([np.stack(q, -1)[full & m] for q, m in (((a, b, e), odd), ((a, e, c), odd), ((a, b, c), ~odd), ((b, e, c), ~odd))])
    used = np.unique(F)
    to = -np.ones(nx * nz, int)
    to[used] = np.arange(len(used))
    return np.c_[x.ravel()[used], np.zeros(len(used)), -d.ravel()[used]], to[F]


def _groups(L, n):
    """Links in groups that share no point: each group is solved at once, one group after another."""
    seen, col = [set() for _ in range(n)], np.zeros(len(L), int)
    for i, (a, b) in enumerate(L):
        c = 0
        while c in seen[a] or c in seen[b]:
            c += 1
        col[i] = c
        seen[a].add(c)
        seen[b].add(c)
    return [np.where(col == c)[0] for c in range(col.max() + 1)]


class Sheet:
    """kg: weight of a square metre (KG). bend: 0 silk, .05 cotton, .3 canvas, .8 leather. crease: the folds it remembers (0 ironed, .006 worn, .015 crumpled): without them it hangs like a board when the air is still.
    drag: how the wind takes hold (1.15 across the cloth). rough: eddies as a share of the wind; they, against the cloth's own movement, make the flutter. Never lay a sine on top."""

    def __init__(s, p, faces, kg=.15, bend=.05, crease=.006, drag=1.15, rough=.3, seed=0):
        s.p = np.array(p, float)
        s.q, s.F, s.kg, s.drag, s.rough, s.t, s.v = s.p.copy(), np.asarray(faces, int), kg, drag, rough, 0., None
        n, r = len(s.p), np.random.default_rng(seed)
        E = np.sort(np.r_[s.F[:, :2], s.F[:, 1:], s.F[:, ::2]], 1)
        far = np.r_[s.F[:, 2], s.F[:, 0], s.F[:, 1]]                                                   # the corner that looks at each edge
        o = np.lexsort((E[:, 1], E[:, 0]))
        E, far = E[o], far[o]
        two = np.where((E[1:] == E[:-1]).all(1))[0]
        L, B = np.unique(E, axis=0), np.c_[far[two], far[two + 1]]                                     # threads; and what keeps two faces from folding
        l, b = (np.linalg.norm(s.p[X[:, 0]] - s.p[X[:, 1]], axis=1) for X in (L, B))
        s.cell = float(np.median(l))
        near = b < 1.55 * s.cell                                                                       # across a square: that is the weave, not a fold
        k = r.normal(size=(5, 3)) * 2.6 / max(np.ptp(s.p, 0).max(), 1e-6)
        mid = (s.p[B[:, 0]] + s.p[B[:, 1]]) / 2
        fold = np.abs(np.sin(mid @ k.T * 2 + r.uniform(0, 6.28, 5))).max(1) ** 24                       # a few long creases, not a grain
        s.L = np.r_[L, B]
        s.l = np.r_[l, b * (1 - np.where(near, 0, 6 * crease * fold))]
        s.k = np.r_[np.ones(len(l)), np.where(near, .35, np.maximum(bend, 6 * crease * fold))]
        s.threads = len(L)
        area = np.linalg.norm(np.cross(s.p[s.F[:, 1]] - s.p[s.F[:, 0]], s.p[s.F[:, 2]] - s.p[s.F[:, 0]]), axis=1) / 2
        s.area = np.bincount(s.F.ravel(), np.repeat(area / 3, 3), n)
        s.groups = _groups(s.L, n)
        s.rest = s.p.copy()
        K = r.normal(size=(10, 3))
        K /= np.linalg.norm(K, axis=1)[:, None]
        size = np.exp(np.linspace(np.log(.25), np.log(2.), 10))                                        # eddies of 25 cm to 2 m
        A = np.cross(K, r.normal(size=(10, 3)))
        A /= np.linalg.norm(A, axis=1)[:, None]
        A *= size[:, None] ** (1 / 3)
        s.K, s.A, s.ph, s.w = K * 6.283 / size[:, None], A / np.sqrt((A ** 2).sum() / 2), r.uniform(0, 6.28, 10), r.uniform(-2, 2, 10)

    def _air(s, p, v, wind):
        a, b, c = (s.F[:, i] for i in range(3))
        x = np.cross(p[b] - p[a], p[c] - p[a])
        d = np.linalg.norm(x, axis=1) + 1e-12
        m = (p[a] + p[b] + p[c]) / 3
        W = np.broadcast_to(np.asarray(wind(m) if callable(wind) else wind, float), m.shape)
        U = np.linalg.norm(W, axis=1)[:, None]
        W = W + s.rough * U * (np.sin(m @ s.K.T - (W.mean(0) @ s.K.T + s.w) * s.t + s.ph) @ s.A)
        rel = W - (v[a] + v[b] + v[c]) / 3                                                             # the wind AGAINST the cloth's own movement
        n = x / d[:, None]
        vn = (rel * n).sum(1)[:, None]
        f = .6 * (d / 2)[:, None] * (s.drag * vn * np.abs(vn) * n + .05 * np.linalg.norm(rel, axis=1)[:, None] * (rel - vn * n)) / 3
        i = s.F.T.ravel()
        return np.stack([np.bincount(i, np.tile(f[:, k], 3), len(p)) for k in range(3)], 1)

    def step(s, dt, wind=(0., 0, 0), held=(), at=None, solids=(), sub=16, it=6, apart=.7, air=.8, g=9.81):
        """One frame. wind: m/s, one vector, one for each face, or a function of places (move.wind gives the gusts). held: points a peg, a pole or a hand carries, at: where to.
        solids: functions p -> p that push points out (act.capsule, act.floor, act.bucket); one that MOVES returns (p, how far it moved in this sub-step at each point). apart: how near two parts of it may come, in cells (0: may pass through itself, quicker)."""
        n, h, held = len(s.p), dt / sub, np.asarray(held, int)
        lump = s.area * (s.kg + .10)                                                                   # the air it drags along weighs too: that is why cloth never falls like a stone
        inv, fall = 1 / np.maximum(lump, 1e-9), s.kg / (s.kg + .10) * g
        inv[held] = 0
        a0 = s.p[held].copy()
        a1 = a0 if at is None else np.asarray(at, float)
        G = [(s.L[i, 0], s.L[i, 1], s.l[i], *((s.k[i] * inv[s.L[i, e]] / np.maximum(inv[s.L[i, 0]] + inv[s.L[i, 1]], 1e-12))[:, None] for e in (0, 1))) for i in s.groups]
        P = np.zeros((0, 2), int)
        if apart:
            r = apart * s.cell
            sq = (s.p ** 2).sum(1)
            for a in range(0, n, 512):
                e = slice(a, min(a + 512, n))
                i, j = np.where(sq[e, None] + sq[None] - 2 * s.p[e] @ s.p.T < (2.5 * r) ** 2)
                i = i + a
                ok = (i < j) & (np.linalg.norm(s.rest[i] - s.rest[j], axis=1) > 2.2 * s.cell)
                P = np.r_[P, np.c_[i, j][ok]]
        for k in range(sub):
            s.t += h
            v = (s.p - s.q) / h
            f = s._air(s.p, v, wind) * inv[:, None]
            f *= np.minimum(1, 400 / (np.linalg.norm(f, axis=1) + 1e-9))[:, None]
            f[:, 2] -= fall
            new = s.p + (s.p - s.q) * np.exp(-air * h) + f * h * h
            new[held] = a0 + (a1 - a0) * (k + 1) / sub
            s.q, s.p = s.p, new
            p = s.p
            for u in range(it):
                for a, b, l, wa, wb in (G if u % 2 == 0 else G[::-1]):
                    d = p[b] - p[a]
                    e = np.sqrt((d * d).sum(1))
                    c = d * ((e - l) / (e + 1e-12))[:, None]
                    p[a] += c * wa
                    p[b] -= c * wb
            if len(P):
                d = p[P[:, 1]] - p[P[:, 0]]
                e = np.sqrt((d * d).sum(1))
                m = (e < r) & (inv[P[:, 0]] > 0) & (inv[P[:, 1]] > 0)
                if m.any():
                    c = d[m] * ((r - e[m]) / (e[m] + 1e-9) * .25)[:, None]
                    for X, y in ((p, 1.), (s.q, .6)):                                                 # it is laid aside, not thrown aside
                        np.add.at(X, P[m, 0], -c * y)
                        np.add.at(X, P[m, 1], c * y)
            for f_ in solids:
                x = f_(p)
                x, u = x if isinstance(x, tuple) else (x, None)
                hit = np.linalg.norm(x - p, axis=1) > 1e-9
                go = 0. if u is None else u[hit]
                s.q[hit] = x[hit] - go - (p[hit] - s.q[hit] - go) * .35                                # touching costs speed, measured against what it touches: against the ground, a runner's skirt is torn backwards by every step
                p[hit] = x[hit]
            p[held] = a0 + (a1 - a0) * (k + 1) / sub
        return s.p

    def settle(s, held=(), at=None, solids=(), secs=2., fps=24):
        """Let gravity make its rest shape, in thick air, before anything moves."""
        for i in range(int(secs * fps)):
            s.step(1 / fps, held=held, at=at, solids=solids, air=5., apart=0)
        s.q = s.p.copy()
        return s.p

    def check(s):
        """(how far its threads are stretched: the worst of a hundred, share; how many threads go through a face of it). Cloth gives 1 to 3 %; more is rubber: raise `it` or `sub`."""
        L, l = s.L[:s.threads], s.l[:s.threads]
        out = float(np.quantile(np.linalg.norm(s.p[L[:, 0]] - s.p[L[:, 1]], axis=1) / l - 1, .99))
        a, u, v = s.p[s.F[:, 0]], s.p[s.F[:, 1]] - s.p[s.F[:, 0]], s.p[s.F[:, 2]] - s.p[s.F[:, 0]]
        cross = 0
        for i in range(0, len(L), 256):
            e = L[i:i + 256]
            o, d = s.p[e[:, 0]][:, None], (s.p[e[:, 1]] - s.p[e[:, 0]])[:, None]
            h = np.cross(d, v[None])
            D = (u[None] * h).sum(-1)
            with np.errstate(all="ignore"):
                T = o - a[None]
                D = np.where(np.abs(D) < 1e-14, np.nan, D)
                x = (T * h).sum(-1) / D
                Q = np.cross(T, u[None])
                y = (d * Q).sum(-1) / D
                t = (v[None] * Q).sum(-1) / D
            hit = (x > .01) & (y > .01) & (x + y < .99) & (t > .01) & (t < .99)
            share = (e[:, None, :, None] == s.F[None, :, None, :]).any((2, 3))
            cross += int((hit & ~share).any(1).sum())
        return out, cross
