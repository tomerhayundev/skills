"""A mass that gives: dough, clay, jelly, a cushion, a sponge, a snowball, a rubber ball, a belly. It is pressed, folded, thrown and dropped by solids that move, and it keeps its volume. numpy only, metres.
Two questions decide everything: how much does it resist (firm), and does it come back (keeps: 0 = rubber, 1 = dough). Points in a grid hold their neighbourhood's shape (shape matching); dough forgets the old shape and takes the new one."""
import numpy as np


def _turns(A):
    """The nearest turn to each of many 3x3 matrices, and the stretch left over: A = R S."""
    U, s, Vt = np.linalg.svd(A)
    flip = np.sign(np.linalg.det(U @ Vt))
    U = U * np.stack([np.ones_like(flip), np.ones_like(flip), flip], -1)[:, None, :]
    s = s * np.stack([np.ones_like(flip), np.ones_like(flip), flip], -1)
    return U @ Vt, np.swapaxes(Vt, 1, 2) @ (s[:, :, None] * Vt)


def pressing(a, b, r, way=(0, 0, -1), deep=None):
    """A finger, a palm's heel, a roller, a foot that presses along `way` (straight down unless told otherwise). Use it in place of act.capsule for whatever pushes INTO the mass: a capsule only moves points to its nearest side,
    so what lies above its middle slips over it and it cuts through like a wire. deep: how far behind its middle it still takes points along (default: one radius)."""
    a, b, w = np.asarray(a, float), np.asarray(b, float), np.asarray(way, float) / np.linalg.norm(way)
    deep = r if deep is None else deep
    ab = b - a
    flat = ab - (ab @ w) * w

    def out(p):
        t = np.clip((p - a) @ flat / max(flat @ flat, 1e-12), 0, 1)
        d = p - a - t[:, None] * ab
        up = d @ w                                                                       # how far ahead of the middle, along the push
        side = np.linalg.norm(d - up[:, None] * w, axis=1)
        front = np.sqrt(np.maximum(r * r - side ** 2, 0))
        return np.where(((side < r) & (up < front) & (up > -deep))[:, None], p + (front - up)[:, None] * w, p)
    return out


def lump(size=(.24, .16, .09), at=(0, 0, .045), step=.014, uneven=.12, seed=0, power=2.6):
    """A closed mass to start from, as grid points filling it: size = whole length, width, height; power 2 = an egg, 4 = a loaf, 10 = a block. uneven: nothing made by hand is even."""
    n = [int(np.ceil(k / 2 / step)) + 1 for k in size]
    g = np.stack(np.meshgrid(*[np.arange(-k, k + 1) for k in n], indexing="ij"), -1).reshape(-1, 3)
    p = g * step
    r = np.random.default_rng(seed)
    d = p / (np.linalg.norm(p, axis=1, keepdims=True) + 1e-9)
    bump = 1 + uneven * sum(np.sin(d @ r.normal(size=3) * f + r.uniform(0, 6)) for f in (1.6, 2.7, 4.1)) / 3
    keep = ((np.abs(2 * p / np.array(size)) ** power).sum(1)) ** (1 / power) < bump
    return g[keep], p[keep] + np.asarray(at, float)


class _Set:
    """Neighbourhoods of one size: each knows its rest shape."""
    def __init__(s, grid, p, step, reach, every):
        at = {tuple(k): i for i, k in enumerate(grid)}
        o = np.array([(a, b, c) for a in range(-reach, reach + 1) for b in range(-reach, reach + 1) for c in range(-reach, reach + 1)])
        mid = grid[(grid % every == 0).all(1)] if every > 1 else grid
        N = np.array([[at.get(tuple(k + q), -1) for q in o] for k in mid])
        s.w = (N >= 0).astype(float)
        s.N = np.where(N < 0, 0, N)
        s.n = s.w.sum(1, keepdims=True)
        c = (p[s.N] * s.w[..., None]).sum(1) / s.n
        s.Q = (p[s.N] - c[:, None]) * s.w[..., None]
        s.Q0, s.F = s.Q.copy(), np.tile(np.eye(3), (len(s.Q), 1, 1))
        s.eps = np.eye(3) * (.05 * step) ** 2
        s.share = np.maximum(np.bincount(s.N.ravel(), s.w.ravel(), len(p)), 1e-9)[:, None]
        s.has = np.bincount(s.N.ravel(), s.w.ravel(), len(p))[:, None] > 0
        s.inv()

    def inv(s):
        s.Aq = np.linalg.inv(np.einsum("nki,nkj->nij", s.Q, s.Q) + s.eps)

    def shape(s, p):
        """Stretch and turn of every neighbourhood now."""
        x = p[s.N]
        c = (x * s.w[..., None]).sum(1) / s.n
        return np.einsum("nki,nkj->nij", (x - c[:, None]) * s.w[..., None], s.Q) @ s.Aq, c

    def pull(s, p, k):
        T, c = s.shape(p)
        R, s.S = _turns(T)
        J = np.linalg.det(s.S)
        big = np.clip(np.cbrt(1 / np.clip(J, .3, 3)), .88, 1.12)[:, None, None]             # pressed together it pushes out harder, blown up it draws in: the volume stays
        goal = np.einsum("nij,nkj->nki", R, s.Q) * big + c[:, None]
        m = np.stack([np.bincount(s.N.ravel(), (goal[..., q] * s.w).ravel(), len(p)) for q in range(3)], 1) / s.share
        return np.where(s.has, p + (m - p) * k, p)

    def together(s, p, v, k):
        """Inner friction: every place gives up part of the speed that its neighbourhood does not share (its turning is left alone)."""
        x, u = p[s.N], v[s.N]
        w = s.w[..., None]
        c, m = (x * w).sum(1) / s.n, (u * w).sum(1) / s.n
        r, d = (x - c[:, None]) * w, (u - m[:, None]) * w
        L = np.cross(r, d).sum(1)
        I = np.eye(3) * (r ** 2).sum((1, 2))[:, None, None] - np.einsum("nki,nkj->nij", r, r)
        o = np.linalg.solve(I + np.eye(3) * 1e-3 * (np.trace(I, axis1=1, axis2=2)[:, None, None] + 1e-12), L[..., None])[..., 0]
        g = np.cross(o[:, None], r) + m[:, None]
        g = np.stack([np.bincount(s.N.ravel(), (g[..., q] * s.w).ravel(), len(p)) for q in range(3)], 1) / s.share
        return np.where(s.has, v + (g - v) * k, v)

    def learn(s, yields, much):
        """What was stretched too far becomes the new rest shape; its volume stays."""
        E = s.S - np.eye(3)
        e = np.sqrt((E ** 2).sum((1, 2)))
        q = np.clip((e - yields) / np.maximum(e, 1e-9), 0, 1) * much
        U, d, Vt = np.linalg.svd((np.eye(3) + E * np.minimum(q, .3)[:, None, None]) @ s.F)
        d = np.clip(d, .5, 1.9)                                                          # further than that no neighbourhood flows: from there on it pushes back
        d = np.clip(d / np.cbrt(d.prod(1))[:, None], .45, 2.1)
        s.F = U @ (d[:, :, None] * Vt)
        s.Q = np.einsum("nij,nkj->nki", s.F, s.Q0)
        s.inv()
        return q * e


class Soft:
    def __init__(s, grid, points, step, firm=.5, keeps=.0, yields=.06, g=(0, 0, -9.81), damp=.4, grip=.7, dull=None):
        """grid, points, step: from lump(), or your own points on whole-number grid places. firm 0 to 1: jelly .1, dough .3, clay .6, rubber .9. keeps 0 to 1: how much of a new shape stays (dough .9, clay 1, cushion .05, rubber 0).
        yields: a dent smaller than this share springs back all the same. grip: how much of the sliding a contact stops (dough on wood .9, wet clay .3). damp: how soon it slows in the air.
        dull: inner friction, 0 to 1: rubber 0, jelly .1, flesh .5, dough and clay .95 (left out, it follows from keeps): a dull thing lands and stays, a lively one jumps and shakes."""
        s.dull = .95 * keeps + .04 if dull is None else dull
        s.grid, s.p, s.step = np.asarray(grid, int), np.array(points, float), float(step)
        s.v = np.zeros_like(s.p)
        s.firm, s.keeps, s.yields, s.g, s.damp, s.grip = firm, keeps, yields, np.array(g, float), damp, grip
        s.sets = [_Set(s.grid, s.p, step, 3, 3), _Set(s.grid, s.p, step, 1, 1)]              # large neighbourhoods carry the body, small ones the dents
        s.hits = np.zeros(len(s.p), bool)
        s.worked = np.zeros(len(s.p))                                                   # how far each place has been worked: for creases, cracks, colour

    def step_(s, h, solids, drag):
        s.v = (s.v + s.g * h) * np.exp(-s.damp * h)
        old = s.p
        p = s.p + s.v * h
        k = 1 - (1 - min(s.firm, .98) ** 2.5) ** (h * 480)
        way = np.zeros_like(p)
        for it in range(2):
            for c in s.sets:
                p = c.pull(p, k)
            for f in solids:
                r = f(p)
                way += r - p
                p = r
        if s.keeps:
            for c, quick in zip(s.sets, (20, 60)):                                       # a dent is learned sooner than the shape of the whole
                e = c.learn(s.yields, 1 - np.exp(-h * quick * s.keeps))
            s.worked += e
        v = (p - old) / h
        d = np.linalg.norm(way, axis=1)
        hit = d > 1e-9
        if hit.any():                                                                    # a contact brakes what slides along it; away from it the way is free
            n = way[hit] / d[hit, None]
            w = np.zeros(3) if drag is None else np.asarray(drag, float)
            w = w if w.ndim == 1 else w[hit]
            u = v[hit] - w
            side = u - (u * n).sum(1, keepdims=True) * n
            v[hit] -= side * (1 - (1 - min(s.grip, .999)) ** (h * 240))
            s.hits |= hit
            a = way.sum(0)
            one = np.linalg.norm(a) / d.sum()                                             # 1: pushed from one side, 0: pinched from all
            a = a / max(np.linalg.norm(a), 1e-12)
            back = (v.mean(0) - (w if w.ndim == 1 else w.mean(0))) @ a
            if back > 0:                                                                 # what is dull does not jump back from what it hit
                v -= a * back * one * s.dull
        if s.dull:
            v = s.sets[0].together(p, v, 1 - (1 - min(s.dull, .97)) ** (h * 120))
        s.v, s.p = v, p

    def move(s, seconds, fps, solids=lambda t: (), sub=10, drag=None):
        """Run it. solids: function of the second -> list of functions that move points out of things (act.floor, act.bucket, act.capsule for what it falls on or is wrapped round, pressing() for hands and tools that go into it).
        drag: function of the second -> the speed (3,) or (n, 3) of what touches it, so that a hand takes the surface along.
        Returns dict: P (frames, n, 3), hits (frames, n): where it was touched since the last frame, volume (frames,): share of the first volume (see that it stays between .9 and 1.1)."""
        out, hit, vol = [], [], []
        first = getattr(s, "first", None)
        cells = s.cells = getattr(s, "cells", None) if getattr(s, "cells", None) is not None else _cells(s.grid)
        for i in range(int(round(seconds * fps))):
            out.append(s.p.copy())
            hit.append(s.hits.copy())
            a = s.p[cells]
            x, y, z = a[:, 4:].mean(1) - a[:, :4].mean(1), a[:, [2, 3, 6, 7]].mean(1) - a[:, [0, 1, 4, 5]].mean(1), a[:, 1::2].mean(1) - a[:, ::2].mean(1)
            now = (np.cross(x, y) * z).sum()
            first = s.first = first or now
            vol.append(now / first)
            s.hits[:] = False
            for q in range(sub):
                t = (i + (q + 1) / sub) / fps
                s.step_(1 / fps / sub, list(solids(t)), None if drag is None else drag(t))
        return dict(P=np.array(out), hits=np.array(hit), volume=np.array(vol))


def _cells(grid):
    at = {tuple(k): i for i, k in enumerate(grid)}
    c = [[at.get((k[0] + a, k[1] + b, k[2] + d), -1) for a in (0, 1) for b in (0, 1) for d in (0, 1)] for k in grid]
    c = np.array(c)
    return c[(c >= 0).all(1)]


def surface(grid, smooth=6):
    """The skin of the points: faces (triangles, turned outwards) of the grid's outside. Returns (faces over all points, index of the points used, neighbours for smoothing)."""
    g = np.asarray(grid, int)
    at = {tuple(k): i for i, k in enumerate(g)}
    F = []
    for i, k in enumerate(g):                                                           # cells between eight points; a cell that is not full closes over
        c = [at.get((k[0] + a, k[1] + b, k[2] + d)) for a in (0, 1) for b in (0, 1) for d in (0, 1)]
        if None in c:
            continue
        for ax in range(3):
            for side in (0, 1):
                q = np.array(k)
                q[ax] += 1 if side else -1
                if all((q[0] + a, q[1] + b, q[2] + d) in at for a in (0, 1) for b in (0, 1) for d in (0, 1)):
                    continue
                o = [(a, b) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
                r = []
                for a, b in o:
                    z = [0, 0, 0]
                    z[ax], z[(ax + 1) % 3], z[(ax + 2) % 3] = side, a, b
                    r.append(c[z[0] * 4 + z[1] * 2 + z[2]])
                F.append(r if side else r[::-1])
    F = np.array(F)
    return np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]), np.unique(F)


def skin(P, faces, rounds=3, much=.5):
    """Vertices for the picture: the outside points, smoothed so that the grid does not show, pushed back out by what smoothing took. P: (frames, n, 3) or (n, 3)."""
    P = np.asarray(P, float)
    one = P.ndim == 2
    P = P[None] if one else P
    a = np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]])
    a = np.unique(np.sort(np.concatenate([a, a[:, ::-1]]), 1), axis=0)
    i, j = np.r_[a[:, 0], a[:, 1]], np.r_[a[:, 1], a[:, 0]]
    m = np.maximum(np.bincount(i, minlength=P.shape[1]), 1)[:, None]
    out = []
    for x in P:
        for r in range(2 * rounds):                                                      # in, then out again: no shrinking
            y = np.stack([np.bincount(i, x[j, k], len(x)) for k in range(3)], 1) / m
            x = np.where(m > 1, x + (much if r % 2 == 0 else -much * 1.04) * (y - x), x)
        out.append(x)
    return out[0] if one else np.array(out)
