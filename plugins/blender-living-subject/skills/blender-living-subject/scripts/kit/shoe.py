"""kit.shoe: a knitted runner, stitch by stitch, on a foam sole. A shape to start from when the client has no file of theirs.

    objs = shoe.runner("#d8d2c4", accent="#c8572e", brand="NAME")      # one shoe, toe to +X, 285 mm long
"""
import math

import bm
import bpy
import numpy as np

from . import props, shade
from .textile import stitches, strands

L = 0.285


def _k(x, *pts):
    """A smooth curve through (x, value) pairs."""
    p = np.array(pts, float)
    X, Y = p[:, 0], p[:, 1]
    d = np.diff(Y) / np.diff(X)
    m = np.concatenate([[d[0]], np.where(d[1:] * d[:-1] > 0, 2 * d[1:] * d[:-1] / (d[1:] + d[:-1] + 1e-12), 0), [d[-1]]])
    i = np.clip(np.searchsorted(X, x) - 1, 0, len(X) - 2)
    h = X[i + 1] - X[i]
    t = np.clip((x - X[i]) / h, 0, 1)
    return (2 * t ** 3 - 3 * t ** 2 + 1) * Y[i] + (t ** 3 - 2 * t ** 2 + t) * h * m[i] + (-2 * t ** 3 + 3 * t ** 2) * Y[i + 1] + (t ** 3 - t ** 2) * h * m[i + 1]


def _round(x, a, b):
    """0 at the ends of the shoe, 1 inside, rounded like the heel (a) and the toe (b) are."""
    e0, e1 = np.clip(x / a, 0, 1), np.clip((1 - x) / b, 0, 1)
    return np.sqrt(np.clip(1 - (1 - e0) ** 2, 0, 1)) * np.sqrt(np.clip(1 - (1 - e1) ** 2, 0, 1)) ** 0.95


def _half_w(x):
    return _round(x, 0.085, 0.27) * _k(x, (0, .0300), (.12, .0335), (.32, .0318), (.46, .0345), (.62, .0435), (.74, .0470), (.86, .0455), (1, .043))


def _mid_y(x):  # the foot is a slow banana
    return 0.0075 * np.sin((x - 0.10) * 2.7) - 0.004


def _spring(x):  # toe and heel lift off the ground
    return 0.021 * np.clip((x - 0.66) / 0.34, 0, 1) ** 1.9 + 0.006 * np.clip((0.12 - x) / 0.12, 0, 1) ** 2


def _sole_top(x):
    return _k(x, (0, .0390), (.2, .0350), (.5, .0285), (.75, .0235), (1, .0205)) + _spring(x)


THROAT = 0.375


def _upper(x, v, side, lift=0.0):
    """Point on the knitted upper: x 0 heel .. 1 toe, v 0 at the sole .. 1 at the collar or the ridge of the foot, side +-1."""
    W = _half_w(x) * 0.985
    H = _k(x, (0, .070), (.10, .074), (.30, .080), (.375, .0785), (.47, .0665), (.60, .0515), (.74, .0415), (.86, .0355), (.95, .0300), (1, .022)) * np.clip(_round(x, 0.001, 0.10), 0, 1) ** 0.75
    open_ = np.clip((THROAT - x) / 0.10, 0, 1)
    end = math.pi / 2 - math.radians(30) * np.sqrt(open_)
    dip = _k(x, (0, 1.16), (.03, 1.13), (.10, .92), (.18, .78), (.27, .84), (.345, .985), (.375, 1.0), (1, 1.0))
    a = v * end
    p = _k(x, (0, .55), (.3, .60), (.5, .80), (.7, .84), (1, .75))
    y = W * np.cos(a) ** p * (1 + 0.05 * np.sin(np.clip(a * 2.6, 0, math.pi)))
    s = np.sin(a) ** _k(x, (0, .95), (.4, .95), (.7, .86), (1, .82))
    z = H * s / np.maximum(np.sin(end), 0.5) ** 0.9 * (1 + (dip - 1) * np.clip(v, 0, 1) ** 1.5)
    flex = np.exp(-((x - 0.665) / 0.050) ** 2) * np.sin(np.clip(v, 0, 1) * math.pi / 2) ** 2  # it has been bent: folds across the ball
    z = z - flex * (0.0006 + 0.0006 * np.sin((x + 0.012 * side * (1 - v)) * 2 * math.pi / 0.034 + 0.8 * side))
    y = y * (1 + 0.012 * np.sin(x * 23 + side) * np.sin(v * 5 + x * 9))
    back = np.clip(1 - x / 0.12, 0, 1)
    X = x * L + back * (0.006 * np.sin(np.clip(z / 0.09, 0, 1) * math.pi) * -1 + 0.004 * (z / 0.09)) - 0.010 * np.clip((x - 0.9) / 0.1, 0, 1) ** 2 * np.clip(z / 0.03, 0, 1) ** 2
    return np.stack([X, side * y + _mid_y(x), z + _sole_top(x) - 0.004], -1)


def _frame(x, v, side, e=1e-3):
    P = _upper(x, v, side)
    dx = _upper(np.clip(x + e, 0, 1), v, side) - _upper(np.clip(x - e, 0, 1), v, side)
    dv = _upper(x, np.clip(v + e, 0, 1), side) - _upper(x, np.clip(v - e, 0, 1), side)
    N = np.cross(dx, dv)
    N /= np.linalg.norm(N, axis=-1)[..., None] + 1e-12
    return P, N * -side, dx, dv


def _foam(name, base):
    m, b = shade.Mat(name), np.array(bm.srgb(base)[:3])
    v = m.coord()
    cell = m.voronoi(v, 850)
    c = m.mix(m.noise(v, 22, 4), tuple(b * 0.93), tuple(np.clip(b * 1.03, 0, 1)))
    h = m.f("ADD", m.f("MULTIPLY", cell, 0.6), m.noise(v, 260, 4, 0.6))
    return m.done(m.bsdf(c, 0.62, m.bump(h, 0.00022, 0.8), Subsurface_Weight=0.12, Subsurface_Radius=(0.003, 0.0026, 0.0022), Specular_IOR_Level=0.35))


def _ring(name, sections, mat, close=True):
    """A closed skin from rings of equal count."""
    n = len(sections[0])
    V = np.concatenate(sections).tolist()
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(sections) - 1) for j in range(n)]
    if close:
        F += [tuple(range(n))[::-1], tuple(range((len(sections) - 1) * n, len(sections) * n))]
    ob = props.mesh(name, V, F, mat)
    return ob


def _outline(grow, n=360, z=None):
    """The sole seen from above, n points once round, grown by `grow` metres."""
    x = 0.5 - 0.5 * np.cos(np.linspace(0, math.pi, n // 2 + 1))
    top = np.stack([x * L, _half_w(x) + _mid_y(x)], 1)
    bot = np.stack([x * L, -_half_w(x) + _mid_y(x)], 1)
    P = np.concatenate([bot[:-1], top[::-1][:-1]])
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12
    return P + np.stack([T[:, 1], -T[:, 0]], 1) * grow


def runner(knit="#d8d2c4", accent="#c8572e", sole="#d9d3c5", rubber="#2b2b2b", lace="#e9e4d8", brand="NAME", gauge=0.0024, seed=0):
    """A runner with a knitted upper: every stitch a pair of twisted yarn legs, denser and in the accent colour at heel and toe
    line; foam midsole with a moulded groove, rubber outsole, flat woven laces tied in a bow. Stands on z = 0, toe to +X."""
    rng, out = np.random.default_rng(seed), []
    # sole
    def level(grow, f):  # f 0 = ground side, 1 = top edge
        P = _outline(grow)
        x = np.clip(P[:, 0] / L, 0, 1)
        lo, hi = 0.0042 + _spring(x) * 0.97, _sole_top(x)
        return np.concatenate([P, (lo + (hi - lo) * f)[:, None]], 1)
    prof = [(0.000, 0.0), (0.0052, 0.012), (0.0078, 0.08), (0.0090, 0.22), (0.0088, 0.38), (0.0080, 0.47), (0.0066, 0.500), (0.0066, 0.525), (0.0076, 0.555), (0.0070, 0.72), (0.0050, 0.88), (0.0030, 0.955), (0.0012, 0.985), (-0.0010, 0.985), (-0.0050, 0.93)]
    out.append(_ring("Midsole", [level(g, f) for g, f in prof], _foam("Foam", sole)))
    bm.smooth(out[-1], 60)

    def under(grow, z0):
        P = _outline(grow)
        x = np.clip(P[:, 0] / L, 0, 1)
        return np.concatenate([P, (_spring(x) * 0.97 + z0)[:, None]], 1)
    rub = shade.soft_touch("Outsole", rubber, 0.7)
    out.append(_ring("Outsole", [under(0.0030, 0.0004), under(0.0052, 0.0002), under(0.0064, 0.0012), under(0.0066, 0.0040), under(0.0050, 0.0050)], rub))
    bm.smooth(out[-1], 45)
    # upper: a core skin under the stitches
    nx, nv = 240, 70
    xs, vs = 0.5 - 0.5 * np.cos(np.linspace(0, math.pi, nx)), np.linspace(0, 1, nv)
    X, V = np.meshgrid(xs, vs, indexing="ij")
    b = np.array(bm.srgb(knit)[:3])
    dark = "#%02x%02x%02x" % tuple(int(255 * min(1, (q * 0.42)) ** (1 / 2.2)) for q in b)
    core = shade.soft_touch("Knit core", dark, 0.95)
    for side in (1, -1):
        P = _upper(X, V, side)
        F = [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nx - 1) for j in range(nv - 1)]
        ob = props.mesh("Upper core", P.reshape(-1, 3).tolist(), F if side < 0 else [f[::-1] for f in F], core)
        so = ob.modifiers.new("Padding", "SOLIDIFY")
        so.thickness, so.offset = 0.0032, -1
        out.append(ob)
    # stitches: columns run up from the sole, rows along the foot, spaced by true length
    a = np.linspace(0, 1, 7)
    sets = {0: [], 1: []}
    for side in (1, -1):
        n = int(L * 1.02 / gauge)
        cx = (np.arange(n) + 0.5) / n
        cx = cx + 0.10 / n * np.sin(cx * 61 + side) * np.sin(cx * 17)
        sky = 0.0016 * ((np.arange(n) // 2) % 3 - 1) + rng.normal(0, 0.0004, n)
        rows = gauge * 0.74
        arc = np.linalg.norm(np.diff(_upper(np.repeat(cx[:, None], 60, 1), np.repeat(np.linspace(0, 1, 60)[None], n, 0), side), axis=1), axis=2).cumsum(1)
        for i in range(n):
            tot = arc[i, -1]
            m = int(tot / rows)
            if m < 3:
                continue
            v0 = np.interp((np.arange(m) + 0.5) * rows, np.concatenate([[0], arc[i]]), np.linspace(0, 1, 60))
            up = rows / tot
            for leg in (-1, 1):
                xx = cx[i] + leg * (1.0 / n) * (0.07 + 0.33 * a[None] ** 0.8) + rng.normal(0, 0.02 / n, (m, 1))
                vv = v0[:, None] - up * (a[None] * 1.6 - 0.2)
                ok = np.clip(xx, 0.001, 0.999), np.clip(vv, 0.0, 1.0)
                P, N, _dx, _dv = _frame(ok[0], ok[1], side)
                S = P + N * (0.0004 + gauge * 0.24 * (-0.35 + 1.45 * np.sin(np.pi * np.clip(a * 0.92 + 0.10, 0, 1)) ** 0.8))[None, :, None]
                zed = v0 * tot
                hot = (zed + sky[i] < 0.0095 + 0.010 * np.clip((0.16 - cx[i]) / 0.16, 0, 1) + 0.004 * np.sin(cx[i] * 9)) | ((cx[i] < 0.12) & (((np.arange(m) + i) % 2 == 0) | (cx[i] < 0.075)))
                for q in (0, 1):
                    if (hot == bool(q)).any():
                        sets[q].append(S[hot == bool(q)])
    for q, col in ((0, knit), (1, accent)):
        S = np.concatenate(sets[q])
        tg = np.gradient(S, axis=1)
        tg /= np.linalg.norm(tg, axis=2)[..., None] + 1e-12
        e1 = np.cross(tg, np.array([0.31, 0.83, 0.46]))
        e1 /= np.linalg.norm(e1, axis=2)[..., None] + 1e-12
        e2 = np.cross(tg, e1)
        ph = rng.uniform(0, 6.28, len(S))[:, None]
        B = []
        for f in range(6):
            w = gauge * 0.113 * (1.0 if f < 4 else 0.5)
            an = ph + f * 1.571 + 3.0 * a[None]
            B.append(S + e1 * (w * np.cos(an))[..., None] + e2 * (w * np.sin(an))[..., None])
        m, c = shade.Mat("Knit yarn"), np.array(bm.srgb(col)[:3])
        fib = m.noise(m.coord(), 2600, 3, 0.7)
        yarn = m.done(m.bsdf(m.mix(fib, tuple(c * 0.80), tuple(np.clip(c * 1.10, 0, 1))), 0.70, m.bump(fib, 0.0002, 0.7), Specular_IOR_Level=0.25, Sheen_Weight=0.15))
        out.append(strands("Upper stitches", np.concatenate(B), gauge * 0.077, yarn))
    # collar: a padded rolled edge, once round the opening
    t = np.linspace(0, 1, 46)
    xe = 0.0045 + (THROAT - 0.0045) * (0.5 - 0.5 * np.cos(math.pi * t))
    ring = np.concatenate([_upper(xe, np.ones_like(xe), 1), _upper(xe[::-1], np.ones_like(xe), -1)[1:-1]])
    col = bm.tube("Collar", [tuple(p) for p in ring + np.array([0, 0, -0.0012])], 0.0040, shade.weave("Collar knit", accent, threads=800, slub=0.3), resolution=24)
    col.data.splines[0].use_cyclic_u = True
    out.append(col)
    dn = np.concatenate([[0], np.linalg.norm(np.diff(np.concatenate([ring, ring[:1]]), axis=0), axis=1).cumsum()])
    s_ = np.arange(0, dn[-1], 0.00125)
    C = np.stack([np.interp(s_, dn, np.concatenate([ring, ring[:1]])[:, q]) for q in range(3)], 1) + np.array([0, 0, -0.0012])
    T = np.roll(C, -1, 0) - np.roll(C, 1, 0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    A = np.cross(T, [0, 0, 1.0])
    A /= np.linalg.norm(A, axis=1)[:, None]
    B_ = np.cross(A, T)
    g = np.linspace(-0.9, math.pi + 0.9, 15)
    RR = []
    for f in (-1, 0, 1):  # ribs that run over the padded edge
        rr = 0.0043 - 0.0002 * abs(f)
        RR.append(C[:, None] + T[:, None] * (f * 0.00032 + rng.normal(0, 0.00006, (len(C), 1, 1))) + A[:, None] * (rr * np.cos(g))[None, :, None] + B_[:, None] * (rr * np.sin(g))[None, :, None])
    m, c = shade.Mat("Collar yarn"), np.array(bm.srgb(accent)[:3])
    fib = m.noise(m.coord(), 2600, 3, 0.7)
    out.append(strands("Collar ribs", np.concatenate(RR), 0.00026, m.done(m.bsdf(m.mix(fib, tuple(c * 0.75), tuple(np.clip(c * 1.08, 0, 1))), 0.75, m.bump(fib, 0.0002, 0.7), Specular_IOR_Level=0.2, Sheen_Weight=0.2))))
    # toe guard: a thin welded film that climbs from the sole round the toe
    U, Wv = np.meshgrid(1 - np.linspace(1, 0, 60) ** 2, np.linspace(0, 1, 34), indexing="ij")
    film, thread = shade.soft_touch("Toe film", rubber, 0.62), shade.soft_touch("Toe thread", accent, 0.7)
    for side in (1, -1):
        xi, vi = 0.80 + 0.1995 * U, Wv * np.clip(0.10 + 0.95 * U ** 2.4, 0, 1)
        P, N, _a, _b = _frame(xi, vi, side)
        P = P + N * (0.0004 + gauge * 0.26 + 0.0006 * np.clip((1 - Wv) * 9, 0, 1))[..., None]
        meet = np.clip((vi - 0.93) / 0.07, 0, 1)  # the two halves are one piece over the toe
        P[..., 1] = P[..., 1] * (1 - meet) + (_mid_y(xi) - side * 0.0004) * meet
        F = [(i * 34 + j, (i + 1) * 34 + j, (i + 1) * 34 + j + 1, i * 34 + j + 1) for i in range(59) for j in range(33)]
        ob = props.mesh("Toe guard", P.reshape(-1, 3).tolist(), F if side < 0 else [f[::-1] for f in F], film)
        so = ob.modifiers.new("Film", "SOLIDIFY")
        so.thickness, so.offset = 0.0006, 1
        out.append(ob)
        e = Wv[:, -1] * 0 + 0.955
        ui = 1 - np.linspace(1, 0, 60) ** 2
        xi, vi = 0.80 + 0.1995 * ui, e * np.clip(0.10 + 0.95 * ui ** 2.4, 0, 1)
        P, N, _a, _b = _frame(xi, vi, side)
        out.append(stitches((P + N * (0.0012 + gauge * 0.26))[:53], N[:53], thread, 0.0030, 0.00030))
    # laces: across the instep, then a bow
    lm = shade.weave("Lace weave", lace, threads=1500, slub=0.15, rough=0.8)
    rowx = np.linspace(0.425, 0.625, 6)

    def ribbon(P, U, w=0.0062, th=0.0014, name="Lace", ends=False):
        """A flat woven lace along points P with its width along U."""
        P, U = np.asarray(P, float), np.asarray(U, float)
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12
        U = U - T * (U * T).sum(1)[:, None]
        U /= np.linalg.norm(U, axis=1)[:, None] + 1e-12
        N = np.cross(T, U)
        ang = np.linspace(0, 2 * math.pi, 14, endpoint=False)
        cw, ct = np.sign(np.cos(ang)) * np.abs(np.cos(ang)) ** 0.6 * w / 2, np.sign(np.sin(ang)) * np.abs(np.sin(ang)) ** 0.8 * th / 2
        e = np.minimum(np.arange(len(P)), np.arange(len(P))[::-1]) / 5.0
        pinch = np.where(ends, 0.58 + 0.42 * np.clip(e, 0, 1) ** 1.2, 1.0) * np.ones(len(P))
        ob = _ring(name, [P[i] + U[i] * cw[:, None] * pinch[i] + N[i] * ct[:, None] for i in range(len(P))], lm)
        lay = ob.data.uv_layers.new(name="UVMap")
        s = np.concatenate([[0], np.linalg.norm(np.diff(P, axis=0), axis=1).cumsum()])
        for q in ob.data.loops:
            i, j = divmod(q.vertex_index, 14)
            lay.data[q.index].uv = (s[i], cw[j])
        bm.smooth(ob, 50)
        return ob

    def over(x0, x1, up=0.0030, v0=0.665):  # from the left eyelet to the right one, over the foot
        q = np.linspace(-1, 1, 41)
        x = x0 + (x1 - x0) * (q + 1) / 2
        sd, v = np.where(q < 0, -1, 1), 1 - np.abs(q) * (1 - v0)
        P = np.stack([_upper(np.array([xi]), np.array([vi]), si)[0] for xi, vi, si in zip(x, v, sd)])
        P[:, 1] = np.convolve(np.pad(P[:, 1], 3, "edge"), np.ones(7) / 7, "valid")
        P[:, 2] = np.convolve(np.pad(P[:, 2], 3, "edge"), np.ones(7) / 7, "valid") + up * (1 - np.abs(q) ** 6 * 1.5)
        return P
    eye = shade.gloss("Eyelet", rubber, 0.35)
    for i, x in enumerate(rowx):
        P = over(x, x - 0.004)
        out.append(ribbon(P, np.repeat([[1.0, 0, 0.35]], len(P), 0), ends=True))
        if i < len(rowx) - 1:
            for a0, a1, h in ((x, rowx[i + 1], 0.0016), (rowx[i + 1], x, 0.0017)):
                P = over(a0, a1, h, 0.668)
                out.append(ribbon(P, np.repeat([[1.0, 0, 0.35]], len(P), 0), w=0.0055, ends=True))
        for sd in (-1, 1):
            p, N, _a, _b = _frame(np.array([x]), np.array([0.665]), sd)
            r = props.revolve("Eyelet", [(0.0024, -0.0012), (0.0024, 0.0004), (0.0028, 0.0008), (0.0036, 0.0008), (0.0043, 0.0004), (0.0044, -0.0004)], eye, 40)
            from mathutils import Vector
            r.rotation_euler = Vector(N[0]).to_track_quat("Z", "Y").to_euler()
            r.location = p[0] + N[0] * 0.0011
            out.append(r)
    q = np.linspace(rowx[-1] + 0.012, 0.975, 60)  # the seam down the middle is taped
    P, N, _a, _b = _frame(q, np.full(60, 0.995), 1)
    P[:, 1] = _mid_y(q)
    out.append(ribbon(P + np.array([0, 0, 1.0]) * (0.0013 + gauge * 0.24), np.repeat([[0, 1.0, 0]], 60, 0), w=0.0052, th=0.0008, name="Seam tape"))
    knot = _upper(np.array([rowx[0] - 0.012]), np.array([1.0]), 1)[0] + np.array([0, 0, 0.0065])
    k = props.rock("Knot", (0.012, 0.011, 0.008), seed + 3, lm, rough=0.25, sub=4)
    k = k[0] if isinstance(k, (list, tuple)) else k
    k.location = knot - np.array([0, 0, 0.004])
    out.append(k)
    for sd in (-1, 1):
        t = np.linspace(0, 1, 50)[:, None]
        z1 = lambda s_: s_.ravel()  # noqa: E731
        # a loop that leaves the knot, falls over the side of the foot and comes back
        cen = np.stack([0.030 * np.sin(math.pi * z1(t)) * np.cos(2 * math.pi * z1(t)) * -0.55 + 0.010 * np.sin(2 * math.pi * z1(t)),
                        sd * 0.038 * np.sin(math.pi * z1(t)), 0.007 * np.sin(math.pi * z1(t)) - 0.022 * np.sin(math.pi * z1(t)) ** 3], 1)
        out.append(ribbon(knot + cen, np.stack([np.cos(math.pi * z1(t)), 0 * z1(t), 0.6 + 0 * z1(t)], 1), w=0.0058))
        end = np.stack([0.038 * z1(t) ** 1.2, sd * (0.040 * z1(t) ** 0.8), 0.006 * np.sin(math.pi * z1(t)) - 0.030 * z1(t) ** 2], 1)
        out.append(ribbon(knot + end, np.repeat([[0.5, -0.5 * sd, 0.6]], 50, 0), w=0.0058))
    # sockliner and name
    x = np.linspace(0.03, 0.55, 40)
    up, dn = np.stack([x * L, _half_w(x) * 0.93 + _mid_y(x), _sole_top(x) + 0.004], 1), np.stack([x * L, -_half_w(x) * 0.93 + _mid_y(x), _sole_top(x) + 0.004], 1)
    out.append(props.mesh("Sockliner", np.concatenate([dn, up]).tolist(), [(i, i + 1, 41 + i, 40 + i) for i in range(39)], shade.weave("Liner", rubber, threads=700)))
    if brand:
        tx = props.text(brand, min(0.0090, 0.055 / max(1, len(brand)) * 1.4), shade.ink("Sole print", rubber, 0.5), (L * 0.18, -0.10, 0.0095), spacing=1.2)
        out += props.stick([tx], out[0], lift=0.0004, along=(0, 1, 0))
    bpy.context.view_layer.update()
    return out
