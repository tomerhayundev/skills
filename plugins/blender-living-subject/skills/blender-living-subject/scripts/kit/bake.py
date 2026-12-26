"""kit.bake: things from an oven. Food is convincing when it is uneven, dry where it baked and wet where it did not.

    objs = bake.cookies(5, seed=2)        # a stack of four, one leaning on it, crumbs
"""
import math

import bm
import bpy
import numpy as np

from . import props, shade
from .nature import _fbm3


def _cells(x, y, pts):
    """Distance to the border between the two nearest of `pts`: where a crust splits."""
    d = np.sqrt((x[..., None] - pts[:, 0]) ** 2 + (y[..., None] - pts[:, 1]) ** 2)
    d.partition(1, axis=-1)
    return d[..., 1] - d[..., 0]


def _dough(name, base, crust):
    m, b, k = shade.Mat(name), np.array(bm.srgb(base)[:3]), np.array(bm.srgb(crust)[:3])

    def attr(q):
        n = m.n("Attribute")
        n.attribute_name = q
        return n.outputs["Fac"]
    v, brown, split, melt = m.coord(), attr("brown"), attr("split"), attr("melt")
    mott = m.noise(v, 210, 6, 0.68)
    col = m.mix(m.f("ADD", brown, m.f("MULTIPLY", m.f("SUBTRACT", mott, 0.5), 0.75), True), tuple(b), tuple(k))
    col = m.mix(m.f("MULTIPLY", split, 0.75), col, tuple(np.clip(b * 1.20 + 0.02, 0, 1)))
    col = m.mix(m.f("MULTIPLY", melt, 0.85), col, (0.040, 0.012, 0.005))  # chocolate that ran into the crumb
    grain = m.voronoi(v, 900)
    col = m.mix(m.remap(grain, 0.20, 0.08, 0, 0.35), col, tuple(k * 0.55))  # sugar that caught
    h = m.f("ADD", m.f("ADD", m.noise(v, 420, 6, 0.72), m.f("MULTIPLY", m.noise(v, 1500, 3, 0.7), 0.5)), m.f("MULTIPLY", grain, 0.35))
    ro = m.f("SUBTRACT", 0.80, m.f("MULTIPLY", m.remap(m.noise(v, 90, 4), 0.55, 0.75), 0.28))  # butter shows here and there
    return m.done(m.bsdf(col, ro, m.bump(h, 0.0016, 1.0), Subsurface_Weight=0.14, Subsurface_Radius=(0.0022, 0.0011, 0.0005), Specular_IOR_Level=0.35))


def _choc(name="Chocolate chunk", base="#2a130a"):
    m, c = shade.Mat(name), np.array(bm.srgb(base)[:3])
    v = m.coord()
    dust = m.f("MULTIPLY", m.remap(m.noise(v, 160, 5, 0.65), 0.50, 0.72), 0.25)
    return m.done(m.bsdf(m.mix(dust, tuple(c), tuple(c * 2.4 + 0.012)), m.f("ADD", 0.28, m.f("MULTIPLY", m.noise(v, 140, 5), 0.44)), m.bump(m.noise(v, 260, 5, 0.6), 0.0004, 0.8), Subsurface_Weight=0.05, Subsurface_Radius=(0.002, 0.0008, 0.0004)))


def cookie(r=0.043, h=0.015, chunks=14, salt=26, seed=0, base="#c79a60", crust="#85532b", dough=None, choc=None):
    """One chocolate-chunk cookie: a crust that split as it spread, a browner rim, chunks sunk in the dough with the dough risen
    round them, flakes of salt. Lies on z = 0."""
    rng = np.random.default_rng(seed)
    dough, choc = dough or _dough("Cookie", base, crust), choc or _choc()
    off = rng.uniform(0, 40, 3)
    # side view: domed top, round shoulder, flat bottom; points spaced evenly along it
    f = np.linspace(0, 1, 2000)
    top = np.stack([f, 0.86 + 0.14 * np.cos(f * 2.2) - 0.86 * np.clip((f - 0.80) / 0.20, 0, 1) ** 2.6 * 0.62], 1)
    low = np.stack([1 - 0.13 * f ** 1.6 * 1.0, (0.355 + 0.0) * (1 - f) ** 1.5], 1)
    flat = np.stack([np.linspace(0.87, 0, 300), np.zeros(300)], 1)
    top[:, 1] = np.interp(top[:, 0], [0, 0.78, 0.92, 0.98, 1], [0.95, 0.90, 0.72, 0.50, 0.355])
    prof = np.concatenate([top, low[1:], flat[1:]])
    q = np.concatenate([[0], np.cumsum(np.hypot(np.diff(prof[:, 0]) * r, np.diff(prof[:, 1]) * h))])
    nt, na = 380, 900
    u = np.linspace(0, q[-1], nt)
    pr, pz = np.interp(u, q, prof[:, 0]), np.interp(u, q, prof[:, 1])
    ang = np.linspace(0, 2 * math.pi, na, endpoint=False)
    A, Pr = np.meshgrid(ang, pr)
    Pz = np.repeat(pz[:, None], na, 1)
    lump = _fbm3(np.stack([np.cos(ang) * 1.3, np.sin(ang) * 1.3, 0 * ang], -1) + off, 1.0, 4)
    R = r * (0.90 + 0.22 * lump)[None]
    X, Y, Z = Pr * R * np.cos(A), Pr * R * np.sin(A), Pz * h
    upper = np.clip((Pz - 0.40) / 0.25, 0, 1)
    flatp = np.stack([X, Y, 0 * X], -1).reshape(-1, 3) + off
    warp = (_fbm3(flatp + 9, 70, 4) - 0.5).reshape(X.shape) * 0.011, (_fbm3(flatp + 23, 70, 4) - 0.5).reshape(X.shape) * 0.011
    sites = rng.uniform(-r, r, (24, 2))
    gap = _cells(X + warp[0], Y + warp[1], sites)
    where = np.clip((_fbm3(flatp + 5, 42, 3).reshape(X.shape) - 0.47) / 0.12, 0, 1)
    ragged = _fbm3(flatp + 31, 260, 4, 0.6).reshape(X.shape)
    crack = np.exp(-((gap + 0.0030 * (ragged - 0.5)) / (0.0006 + 0.0022 * np.clip(ragged - 0.35, 0, 1) * 2)) ** 2) * where * upper
    plate = np.clip(gap / 0.006, 0, 1) ** 0.6 * where * upper
    lum = _fbm3(np.stack([X, Y, Z], -1).reshape(-1, 3) + off, 95, 5).reshape(X.shape) - 0.5
    fine = _fbm3(np.stack([X, Y, Z], -1).reshape(-1, 3) + off, 330, 5, 0.72).reshape(X.shape) - 0.5
    body = np.stack([X, Y, Z], -1).reshape(-1, 3) + off
    pore = np.clip((0.40 - _fbm3(body + 3, 520, 2)) / 0.10, 0, 1).reshape(X.shape) * np.clip((_fbm3(body + 8, 110, 2).reshape(X.shape) - 0.42) / 0.12, 0, 1)
    crumb = np.abs(_fbm3(body + 14, 210, 3).reshape(X.shape) - 0.5) * 2  # billowed: small granules with sharp valleys
    dz = upper * (0.0050 * lum + 0.0007 * plate - 0.0034 * crack) + (0.0034 * fine + 0.0022 * crumb - 0.0011 * pore) * np.clip(Pz * 6, 0, 1)
    # chunks first, so the dough can rise round them
    at, out = [], []
    while len(at) < chunks:
        a, d = rng.uniform(0, 6.283), r * 0.84 * math.sqrt(rng.uniform(0, 1))
        c = np.array([d * math.cos(a), d * math.sin(a)])
        if all(np.hypot(*(c - o[0])) > 0.0085 for o in at) or rng.random() < 0.02:
            at.append((c, 0.0028 + 0.0062 * rng.random() ** 1.3))
    melt = 0 * X
    for c, s in at:
        d = np.hypot(X - c[0], Y - c[1]) * (1 + 0.5 * lum)
        # the dough closes round the chunk and laps over its edge; a hollow round it reads as a pebble in a hole
        dz += upper * (0.0013 * np.exp(-((d - s * 0.98) / (s * 0.30)) ** 2) - 0.0012 * np.exp(-(d / (s * 0.60)) ** 2))
        melt = np.maximum(melt, np.exp(-((d - s * 1.02) / (s * 0.26)) ** 2) * np.clip(0.55 + 3.0 * lum + 2.0 * fine, 0, 1))
        crack *= 1 - np.exp(-(d / s) ** 4)
    side = (1 - upper) * np.clip(Pz * 6, 0, 1)
    bulge = (0.0034 * lum + 0.0030 * fine + 0.0018 * crumb - 0.0010 * pore) * side
    X, Y, Z = X + bulge * np.cos(A), Y + bulge * np.sin(A), np.maximum(Z + dz, 0)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(nt - 1), np.arange(na), indexing="ij")
    k = lambda a, b: a * na + b % na  # noqa: E731
    F = np.stack([k(i, j), k(i + 1, j), k(i + 1, j + 1), k(i, j + 1)], -1).reshape(-1, 4)
    ob = props.mesh("Cookie", V.tolist(), F.tolist(), dough)
    rim = np.clip((Pr - 0.60) / 0.40, 0, 1) ** 1.5
    brown = np.clip(0.18 + 0.62 * rim + 1.0 * lum * upper + 1.1 * fine - 0.35 * pore + 0.55 * np.clip(1 - Pz * 3.2, 0, 1) - 0.5 * crack, 0, 1)
    for nm, val in (("brown", brown), ("split", np.clip(crack * 1.3, 0, 1)), ("melt", np.clip(melt * upper, 0, 1))):
        ob.data.attributes.new(nm, "FLOAT", "POINT").data.foreach_set("value", val.astype(np.float32).ravel())
    out.append(ob)
    P2, Z2 = np.stack([X, Y], -1)[: nt // 2].reshape(-1, 2), Z[: nt // 2].ravel()
    ground = lambda c: Z2[np.argmin(((P2 - c) ** 2).sum(1))]  # noqa: E731
    for n, (c, s) in enumerate(at):
        o = props.rock("Chunk", (s * 2 * rng.uniform(0.85, 1.2), s * 2 * rng.uniform(0.55, 0.95), s * 1.15), seed * 31 + n, choc, rough=0.35, facet=0.80, sub=4)
        o = o[0] if isinstance(o, (list, tuple)) else o
        o.rotation_euler = (rng.normal(0, 0.22), rng.normal(0, 0.22), rng.uniform(0, 6.28))
        o.location = (c[0], c[1], ground(c) - s * rng.uniform(0.28, 0.50))
        out.append(o)
    if salt:
        m = shade.Mat("Flaky salt")
        sm = m.done(m.bsdf((0.86, 0.87, 0.88), 0.18, m.bump(m.noise(m.coord(), 1800, 3), 0.0001, 0.6), Transmission_Weight=0.65, IOR=1.54))
        for n in range(salt):
            a, d = rng.uniform(0, 6.283), r * 0.8 * math.sqrt(rng.random())
            c = np.array([d * math.cos(a), d * math.sin(a)])
            s = rng.uniform(0.0006, 0.0018)
            o = props.block("Salt", s, s * rng.uniform(0.5, 1), s * rng.uniform(0.15, 0.4), s * 0.05, s * 0.03, sm)
            o.rotation_euler = (rng.normal(0, 0.5), rng.normal(0, 0.5), rng.uniform(0, 6.28))
            o.location = (c[0], c[1], ground(c) + 0.0001)
            out.append(o)
    return out


def cookies(n=5, seed=0, r=0.043, h=0.015, lean=True, crumbs=70, **k):
    """A stack of n cookies, each its own, the last one leaning against the stack; crumbs on the table."""
    rng, out, z = np.random.default_rng(seed + 11), [], 0.0
    dough, choc = _dough("Cookie", k.pop("base", "#c79a60"), k.pop("crust", "#85532b")), _choc()
    stack = n - 1 if lean and n > 1 else n
    for i in range(stack):
        o = cookie(r * rng.uniform(0.95, 1.05), h * rng.uniform(0.92, 1.1), seed=seed * 17 + i, dough=dough, choc=choc, salt=26 if i == stack - 1 else 6, **k)
        out += props.place(o, (rng.uniform(-0.0035, 0.0035), rng.uniform(-0.0035, 0.0035), z), rng.uniform(0, 360), tilt=("X", rng.uniform(-1.6, 1.6)))
        z += h * 0.96
    if lean and n > 1:
        o = cookie(r, h, seed=seed * 17 + 9, dough=dough, choc=choc, **k)
        th = math.radians(64)
        # its foot on the table, its back on the stack, its top to the lens
        for q in props.place(o, (0, 0, 0), rng.uniform(0, 360)):
            q.matrix_world = _lean(th, -(r * 1.04 + r * math.cos(th) + h * 1.15), r * math.sin(th) + 0.0006) @ q.matrix_world
            out.append(q)
    if crumbs:
        for i in range(crumbs):
            s = 0.0007 + 0.0052 * rng.random() ** 3
            a, d = rng.uniform(0, 6.283), r * rng.uniform(1.15, 2.4)
            c = props.rock("Crumb", (s, s * rng.uniform(0.6, 1), s * rng.uniform(0.5, 0.9)), int(rng.integers(1e6)), dough, rough=1.1, facet=0.6, sub=3)
            c = c[0] if isinstance(c, (list, tuple)) else c
            c.location = (d * math.cos(a), d * math.sin(a) - r * 0.5, s * 0.3)
            out.append(c)
    bpy.context.view_layer.update()
    return out


def _lean(th, y, z):
    from mathutils import Matrix
    return Matrix.Translation((0.034, y, z)) @ Matrix.Rotation(math.radians(20), 4, "Z") @ Matrix.Rotation(th, 4, "X")
