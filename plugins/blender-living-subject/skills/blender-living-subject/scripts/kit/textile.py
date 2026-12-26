"""kit.textile: cloth goods whose surface is real yarn, not a picture of it.

    objs = textile.towels(["#e6dfd2", "#b9ad97", "#7f8a78"], brand="NAME")
    objs = textile.knits(["#d9cdb8", "#5b6652"], brand="NAME")      # folded jumpers, throws, scarves
"""
import math

import bm
import bpy
import numpy as np
from mathutils import noise as mnoise

from . import props, shade


def strands(name, pts, radius, mat):
    """Many short yarns as one hair object from pts, an array (count, points each, 3); radius: metres, tapering to the tip."""
    n, k, _ = pts.shape
    cu = bpy.data.hair_curves.new(name)
    cu.add_curves([k] * n)
    cu.attributes["position"].data.foreach_set("vector", pts.astype(np.float32).ravel())
    r = cu.attributes.get("radius") or cu.attributes.new("radius", "FLOAT", "POINT")
    r.data.foreach_set("value", np.tile(np.linspace(1, 0.7, k) * radius, n).astype(np.float32))
    cu.materials.append(mat)
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def stitches(path, normals, mat, pitch=0.0034, r=0.00036, name="Stitches"):
    """Saddle stitching along a path on a surface: separate slanted threads that dive at both ends, evenly spaced by length."""
    P, N = np.asarray(path, float), np.asarray(normals, float)
    s = np.concatenate([[0], np.linalg.norm(np.diff(P, axis=0), axis=1).cumsum()])
    n = max(1, int(s[-1] / pitch))
    t = np.linspace(-0.39, 0.39, 9)
    at = (np.arange(n)[:, None] + 0.5 + t[None]) * s[-1] / n
    Q = np.stack([np.interp(at, s, P[:, k]) for k in range(3)], -1)
    M = np.stack([np.interp(at, s, N[:, k]) for k in range(3)], -1)
    M /= np.linalg.norm(M, axis=-1)[..., None]
    T = np.gradient(Q, axis=1)
    T /= np.linalg.norm(T, axis=-1)[..., None] + 1e-12
    B = np.cross(M, T)
    up = np.cos(t / 0.39 * math.pi / 2) ** 0.55
    base = Q + M * (r * (-1.2 + 2.0 * up))[None, :, None] + B * (t * pitch * 0.22)[None, :, None]
    out = []
    for f in range(3):  # three plies
        a = f * 2.094 + t * 9
        out.append(base + B * (r * 0.42 * np.cos(a))[None, :, None] + M * (r * 0.42 * np.sin(a))[None, :, None])
    return strands(name, np.concatenate(out), r * 0.66, mat)


def _yarn(name, base):
    m, b = shade.Mat(name), bm.srgb(base)
    v = m.coord()
    c = m.mix(m.noise(v, 300, 3), tuple(x * 0.86 for x in b[:3]), tuple(min(1, x * 1.08) for x in b[:3]))
    c = m.mix(m.remap(m.noise(v, 14, 3), 0.35, 0.7, 0, 0.25), c, tuple(x * 0.82 for x in b[:3]))
    return m.done(m.bsdf(c, 0.92, Specular_IOR_Level=0.18, Sheen_Weight=0.25, Sheen_Roughness=0.5))


def _tag(brand, w, h, seed=0, paper="#e9e2d2", ink="#33302a"):
    """A woven name tag, sewn on at its two ends: it bows between the stitches, its corners pull in. Stands on z = 0, faces -Y."""
    n, m, V, U = 48, 20, [], []
    for j in range(m + 1):
        for i in range(n + 1):
            u, v = i / n * 2 - 1, j / m
            bow = 0.0016 * (1 - u ** 4) * (0.65 + 0.5 * math.sin(v * 3.1)) + 0.0007 * mnoise.noise((u * 2.5 + seed, v * 2, 1.0)) - 0.0011 * u ** 8
            V.append((u * w / 2 * (1 - 0.012 * math.sin(v * math.pi)), -bow, h * (v + 0.030 * u ** 3 * (v - 0.5)) + 0.0004 * mnoise.noise((u * 4, 3.0 + seed, 0))))
            U.append((V[-1][0], V[-1][2]))
    F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)]
    ob = props.mesh("Tag", V, F, shade.weave("Tag satin", paper, threads=1700, slub=0.25, rough=0.62), uv=U)
    so = ob.modifiers.new("Sheet", "SOLIDIFY")
    so.thickness, so.offset = 0.0005, -1
    bm.apply_modifiers(ob)
    name = props.text(brand, min(0.0085, w * 0.98 / max(1, len(brand))), shade.ink("Tag thread", ink, 0.8), (0, -0.012, h * 0.36), spacing=1.2)
    S = []
    for sd in (-1, 1):
        for k in range(5):  # short stitches over each end, biting into the cloth
            z, x = h * (0.12 + 0.19 * k), sd * (w / 2 - 0.0014)
            S.append([(x - 0.0016, 0.0012, z), (x - 0.0010, -0.0013, z + 0.0003), (x + 0.0010, -0.0012, z + 0.0006), (x + 0.0020, 0.0020, z + 0.0008)])
    st = strands("Tag stitches", np.array(S), 0.00030, _yarn("Stitch thread", "#b9ae98"))
    return [ob, st] + props.stick([name], ob, lift=0.00022, along=(0, 1, 0))


def towel(colour="#e6dfd2", w=0.34, d=0.27, layer=0.0115, pile=0.0036, density=95, border=True, brand="", seed=0):
    """A terry towel folded in half twice, its round fold to the front (-Y): one sheet that wraps the inner fold, yarn loops
    standing on it, a flat woven border across the top, a sewn name tag at the side. density: loops per cm2 (95 reads as
    hotel terry; below 60 the base shows). About 4 x layer high."""
    rng = np.random.default_rng(seed)
    t, half = layer, d / 2
    P = _wrap(d, t)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    N = np.stack([T[:, 1], -T[:, 0]], 1)  # outward on the top layer and the big fold
    if N[10, 1] < 0:
        N = -N
    m, nx = len(P), 90

    def bend(p):  # the whole folded thing sags, slumps and wanders; hems are never ruled lines
        x, y, z = p
        f = z / (4 * t)
        n1 = mnoise.noise((x * 7 + seed * 3.1, y * 7, z * 25))
        n2 = mnoise.noise((x * 19 + seed, y * 19, z * 60 + 5))
        edge = min(1.0, max(0.0, (abs(x) - w / 2 + 0.03) / 0.03))
        return (x * (1 + 0.012 * mnoise.noise((y * 8, z * 120, seed + 2.0))) + 0.0015 * n2, y + 0.0070 * f * mnoise.noise((x * 9 + seed, z * 70, 3)),
                max(0.0006, z * (1 - 0.16 * edge ** 2) + f * (0.0062 * n1 + 0.0018 * n2)))
    xs = np.linspace(-w / 2, w / 2, nx)
    V = [bend((x, P[j, 0], P[j, 1])) for j in range(m) for x in xs]
    F = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(m - 1) for i in range(nx - 1)]
    U = [(x, s[j]) for j in range(m) for x in xs]
    base = props.mesh("Towel cloth", V, F, shade.weave("Towel weave", colour, threads=900, slub=0.4), uv=U)
    so = base.modifiers.new("Sheet", "SOLIDIFY")
    so.thickness, so.offset = 0.0016, 0
    G = np.array(V).reshape(m, nx, 3)
    dj, di = np.gradient(G, axis=0), np.gradient(G, axis=1)
    NN = np.cross(dj, di)
    NN /= np.linalg.norm(NN, axis=2)[:, :, None] + 1e-12
    if NN[10, nx // 2, 2] < 0:
        NN = -NN
    # loops: everywhere on the outer face, and only near the open sides on faces that lie inside
    band0, band1 = s[69] - 0.060, s[69] - 0.026
    outer_end = s[69 + 25 + 69]
    out = [base]
    B, D = [], []
    for side in (1, -1):
        n = int(w * s[-1] * 1e4 * density)
        u, v = rng.uniform(0, s[-1], n), rng.uniform(-0.5, 0.5, n) * (w - 0.004)
        near = np.abs(np.abs(v) - w / 2) < 0.016
        keep = near | ((u < outer_end) if side > 0 else (np.zeros(n, bool)))
        if border:
            keep &= ~((u > band0) & (u < band1))
        keep &= (np.abs(np.abs(v) - w / 2) > 0.0014 + 0.001 * rng.random(n))  # the hem is flat
        u, v = u[keep], v[keep]
        jf = np.interp(u, s, np.arange(m))
        j = np.clip(jf.astype(int), 0, m - 2)
        g = (v / w + 0.5) * (nx - 1)
        i = np.clip(g.astype(int), 0, nx - 2)
        a, b = (jf - j)[:, None], (g - i)[:, None]
        pos = (G[j, i] * (1 - a) + G[j + 1, i] * a) * (1 - b) + (G[j, i + 1] * (1 - a) + G[j + 1, i + 1] * a) * b
        nor = NN[j, i] * side
        B.append(pos + nor * 0.0006)
        D.append(nor)
    B, D = np.concatenate(B), np.concatenate(D)
    n = len(B)
    rnd = rng.normal(size=(n, 3))
    tan = np.cross(D, rnd)
    tan /= np.linalg.norm(tan, axis=1)[:, None]
    h = pile * rng.uniform(0.65, 1.1, n)[:, None]
    # nap: patches of loops lean together, where a hand passed
    lean = np.array([mnoise.noise_vector((p[0] * 22, p[1] * 22, p[2] * 22 + seed)) for p in B]) * 0.55
    lean -= D * (lean * D).sum(1)[:, None]
    wd = h * rng.uniform(0.35, 0.6, n)[:, None]
    ks = [(0, 0), (0.55, -0.45), (0.95, 0.05), (0.80, 0.75), (0.35, 0.85)]  # up, over and back: a loop, not a hair
    S = np.stack([B + D * h * a + tan * wd * b + lean * h * a for a, b in ks], 1)
    S[:, :, 2] = np.maximum(S[:, :, 2], 0.0003)
    out.append(strands("Towel loops", S, 0.00027, _yarn("Terry yarn", colour)))
    if brand:
        tag = _tag(brand, 0.044, 0.017, seed)
        out += props.place(tag, (w * 0.32, -half - pile * 1.25, 2.0 * t - 0.0085), 0, tilt=("X", 3))
    bpy.context.view_layer.update()
    return out


def towels(colours=("#e6dfd2", "#b9ad97", "#7f8a78"), brand="NAME", seed=0, **k):
    """A stack of folded towels, bottom first, each set down a little off the last. Returns the objects."""
    out, z, rng = [], 0.0, np.random.default_rng(seed + 50)
    for i, c in enumerate(colours):
        top = i == len(colours) - 1
        o = towel(c, seed=seed * 10 + i * 7 + 1, brand=brand if top else "", w=0.34 - 0.008 * i, d=0.27 - 0.006 * i, **k)
        out += props.place(o, (rng.uniform(-0.004, 0.004), rng.uniform(-0.004, 0.004), z), rng.uniform(-1.8, 1.8))
        z += 4 * k.get("layer", 0.0115) - 0.0010
    return out


def _wrap(d, t):
    """The side view of a sheet folded in half twice, the big round fold in front: points (y, z) from the top's back edge, down
    round the outside, along the bottom, and in again."""
    half, R, q = d / 2, 1.5 * t, 0.5 * t
    fy, by = -half + R, half - q

    def arc(y, z, r, a0, a1, n):
        a = np.radians(np.linspace(a0, a1, n))
        return np.stack([y + r * np.cos(a), z + r * np.sin(a)], 1)
    line = lambda y0, y1, z, n=70: np.stack([np.linspace(y0, y1, n), np.full(n, z)], 1)  # noqa: E731
    return np.concatenate([line(half - 0.004, fy, 3.5 * t), arc(fy, 2 * t, R, 90, 270, 26)[1:], line(fy, by, 0.5 * t)[1:], arc(by, t, q, -90, 90, 10)[1:],
                           line(by, fy + 0.004, 1.5 * t)[1:], arc(fy + 0.004, 2 * t, q, 270, 90, 10)[1:], line(fy + 0.004, half - 0.007, 2.5 * t)[1:]])


def knit(colour="#d9cdb8", w=0.30, d=0.25, layer=0.0120, gauge=0.0066, yarn=0.00150, rib=0, brand="", heather=0.35, fuzz=90, seed=0):
    """A folded piece of knitwear: every stitch is a loop of yarn passing through the one below it, with stray fibres on top.
    gauge: width of one stitch in metres (.0045 fine wool, .0066 a jumper, .012 a chunky throw; yarn at about .23 of it). rib: columns per rib, 0 = plain stocking stitch. Stitch columns run over the fold, as on a real folded jumper."""
    rng = np.random.default_rng(seed)
    P = _wrap(d, layer)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    H = 4 * layer
    row = gauge * 0.74
    nr, nc = int(s[-1] / row), int(w / gauge)
    # which face looks out: the top of the last layer, the under side of the first, the nose of the front folds
    def surf(u, x, lift, side):
        y, z = np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])
        ty, tz = np.interp(u, s, T[:, 0]), np.interp(u, s, T[:, 1])
        L = np.hypot(ty, tz) + 1e-9
        return np.stack([x, y + side * (-tz / L) * lift, z + side * (ty / L) * lift], -1)
    up = 1 if surf(np.array([0.05]), np.array([0.0]), 1.0, 1)[0, 2] > 0.5 else -1
    outside = s[69 + 25] + 0.02  # the top and the big fold, whole; everything else only near the open sides
    q = 9  # points along one leg of a stitch
    a = np.linspace(0, 1, q)
    cols = np.arange(nc)
    strandsets = []
    for face in (1, -1):
        for r in range(nr - 2):
            u0 = r * row
            sidey = np.ones(nc, bool) if (face == up and u0 < outside) else (np.abs((cols + 0.5) / nc - 0.5) * w > w / 2 - 0.020)
            cx = ((cols + 0.5) / nc - 0.5)[sidey] * w
            k = len(cx)
            ribl = np.zeros(k) if not rib else np.where(((cols[sidey] // rib) % 2) == 0, 0.0008, -0.0008)
            for leg in (-1, 1):  # the V: each leg starts narrow under the last stitch and opens over it
                X = cx[:, None] + leg * gauge * (0.07 + 0.31 * a ** 0.8)[None]
                Ux = u0 - row * (a * 1.55 - 0.15)[None] + np.zeros((k, 1))
                Lf = 0.0010 + yarn * (-0.35 + 1.45 * np.sin(np.pi * np.clip(a * 0.92 + 0.10, 0, 1)) ** 0.8)[None] + ribl[:, None]
                X = X + rng.normal(0, gauge * 0.022, (k, 1))
                Ux = Ux + rng.normal(0, row * 0.05, (k, 1))
                strandsets.append(surf(np.clip(Ux, 0, s[-1]), X, Lf * rng.uniform(0.85, 1.12, (k, 1)), face))
    S = np.concatenate(strandsets)

    def bend(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        f = np.clip(z / H, 0, 1.1)
        n1 = _wave(x * 8 + seed * 2.7, y * 8, z * 14)
        n2 = _wave(x * 17 + seed, y * 15 + 4, z * 40)
        edge = np.clip((np.abs(x) - w / 2 + 0.05) / 0.05, 0, 1)
        return np.stack([x * (1 + 0.020 * _wave(y * 7, z * 70, seed + 2.0)), y + 0.0075 * f * _wave(x * 8 + seed, z * 45, 3.0) + 0.004 * n2 * f,
                         np.maximum(0.0006, z * (1 - 0.20 * edge ** 2) + f * (0.0080 * n1 + 0.0030 * n2))], -1)
    S = bend(S)
    S[..., 2] = np.maximum(S[..., 2], yarn * 0.9)
    m, b = shade.Mat("Wool yarn"), bm.srgb(colour)[:3]
    v = m.coord()
    fib = m.noise(m.coord((1, 1, 1)), 2600, 4, 0.7)
    c = m.mix(fib, tuple(x * (1 - heather) for x in b), tuple(min(1, x * (1 + 0.5 * heather) + 0.02 * heather) for x in b))
    c = m.mix(m.remap(m.noise(v, 18, 3), 0.35, 0.7, 0, 0.22), c, tuple(x * 0.80 for x in b))
    wool = m.done(m.bsdf(c, 0.93, m.bump(fib, 0.00035, 0.9), Specular_IOR_Level=0.15, Sheen_Weight=0.35, Sheen_Roughness=0.45))
    out = []
    # the inside of the sheet: a dark backing so no light leaks between the stitches
    xs = np.linspace(-w / 2 + 0.003, w / 2 - 0.003, 50)
    V = bend(np.array([[(x, y, z) for x in xs] for y, z in P])).reshape(-1, 3)
    F = [(j * 50 + i, j * 50 + i + 1, (j + 1) * 50 + i + 1, (j + 1) * 50 + i) for j in range(len(P) - 1) for i in range(49)]
    core = props.mesh("Knit core", V, F, shade.soft_touch("Knit core", "#%02x%02x%02x" % tuple(int(255 * min(1, (x * 0.35)) ** (1 / 2.2)) for x in b), 0.95))
    core.modifiers.new("Sheet", "SOLIDIFY").thickness = 0.0016
    out.append(core)
    # one stitch leg is not a tube: three plies twisted together, each a loose bundle of fibres
    tg = np.gradient(S, axis=1)
    tg /= np.linalg.norm(tg, axis=2)[..., None] + 1e-12
    e1 = np.cross(tg, np.array([0.31, 0.83, 0.46]))
    e1 /= np.linalg.norm(e1, axis=2)[..., None] + 1e-12
    e2 = np.cross(tg, e1)
    ph0, turn_, B = rng.uniform(0, 6.28, len(S))[:, None], 3.4, []
    for ply in range(3):
        cen = ph0 + ply * 2.094 + turn_ * a[None]
        for f in range(5):
            rad, th_ = yarn * 0.30 * math.sqrt((f + 0.4) / 5), f * 2.4
            ang = th_ + 5.0 * a[None] + ph0 * 1.7
            off1 = yarn * 0.50 * np.cos(cen) + rad * np.cos(ang)
            off2 = yarn * 0.50 * np.sin(cen) + rad * np.sin(ang)
            pinch = (0.75 + 0.30 * np.sin(a * np.pi))[None] * rng.uniform(0.85, 1.15, (len(S), 1))
            B.append(S + e1 * (off1 * pinch)[..., None] + e2 * (off2 * pinch)[..., None])
    B = np.concatenate(B)
    B[..., 2] = np.maximum(B[..., 2], 0.0003)
    y_ = strands("Knit stitches", B, yarn * 0.21, wool)
    out.append(y_)
    if fuzz:  # the halo: single fibres standing off the yarn
        n = int(len(S) * fuzz / 10)
        i = rng.integers(0, len(S), n)
        o = S[i, rng.integers(1, q - 1, n)]
        dr = rng.normal(size=(n, 3))
        dr /= np.linalg.norm(dr, axis=1)[:, None]
        e = np.cross(dr, rng.normal(size=(n, 3)))
        e /= np.linalg.norm(e, axis=1)[:, None]
        L = rng.uniform(0.0015, 0.0065, n)[:, None]
        t = np.linspace(0, 1, 5)
        Z = np.stack([o + dr * (yarn * 0.6 + L * k) + e * L * 0.7 * k * k for k in t], 1)
        Z[..., 2] = np.maximum(Z[..., 2], 0.0002)
        out.append(strands("Knit fuzz", Z, 0.000026, wool))
    if brand:
        tag = _tag(brand, 0.046, 0.020, seed)
        out += props.place(tag, (w * 0.28, -d / 2 - yarn * 3.6, H * 0.5 - 0.010), 0, tilt=("X", 3))
    bpy.context.view_layer.update()
    return out


def _wave(x, y, z):
    """Smooth noise about -1..1 on arrays: a few sines that never line up."""
    x, y, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float), np.asarray(z, float))
    return (np.sin(1.7 * x + 0.9 * y + 1.3 * z + 0.4) + np.sin(-1.1 * x + 2.1 * y + 0.7 * z + 2.0) + 0.6 * np.sin(2.9 * x - 1.6 * y + 1.9 * z + 4.1)) / 2.2


def knits(colours=("#d9cdb8", "#5b6652"), brand="NAME", seed=0, **k):
    """A stack of folded knitwear, bottom first."""
    out, z, rng = [], 0.0, np.random.default_rng(seed + 90)
    for i, c in enumerate(colours):
        o = knit(c, seed=seed * 10 + i * 5 + 1, brand=brand if i == len(colours) - 1 else "", **k)
        out += props.place(o, (rng.uniform(-0.006, 0.006), rng.uniform(-0.005, 0.005), z), rng.uniform(-3, 3))
        z += 4 * k.get("layer", 0.0120) - 0.0015
    return out
