"""kit.nature: a woodland floor to put anything on, from code and our own leaf pictures (assets/leaves).

    n = nature.wood(clear=0.045, log=True)      # the product stands at the origin, the lens looks along +Y
    nature.stand(objs, n)                       # settles the product on the litter
    lamp, d = nature.sun(24, 40)                # low, from behind and the side: leaves and moss glow

One height map carries soil, log, moss and leaves, so everything rests on what is already there.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bm  # noqa: E402
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Euler, Quaternion, Vector  # noqa: E402

from .shade import Mat  # noqa: E402

LEAVES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "leaves")
AUTUMN = {"russet": 0.22, "tan": 0.30, "umber": 0.27, "gold": 0.10, "flame": 0.05, "olive": 0.06}
LATE = {"umber": 0.42, "tan": 0.32, "russet": 0.20, "olive": 0.06}  # November: brown, wet, quiet
_LAT = np.random.default_rng(3).random((256, 256))


# ------------------------------------------------------------------------------------------------ small tools


def _vn(x, y):
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - xi, y - yi
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)

    def q(i, j):
        return _LAT[(xi + i) % 256, (yi + j) % 256]
    return (q(0, 0) * (1 - fx) + q(1, 0) * fx) * (1 - fy) + (q(0, 1) * (1 - fx) + q(1, 1) * fx) * fy


def fbm(x, y, octaves=4):
    s, k = 0, 0.5
    for i in range(octaves):
        s = s + k * _vn(x * 2 ** i + 17 * i, y * 2 ** i + 31 * i)
        k *= 0.5
    return s / (1 - 0.5 ** octaves)


def _sm(a, lo, hi):
    t = np.clip((a - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def _mesh(name, v, f, uv=None, mat=None):
    v, f = np.asarray(v, np.float32).reshape(-1, 3), np.asarray(f, np.int32)
    me, k = bpy.data.meshes.new(name), f.shape[1]
    me.vertices.add(len(v))
    me.vertices.foreach_set("co", v.ravel())
    me.loops.add(f.size)
    me.loops.foreach_set("vertex_index", f.ravel())
    me.polygons.add(len(f))
    me.polygons.foreach_set("loop_start", np.arange(0, f.size, k, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    if uv is not None:
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.asarray(uv, np.float32).reshape(-1, 2)[f.ravel()].ravel())
    if mat:
        me.materials.append(mat)
    me.update(calc_edges=True)
    return me


def _quads(n, m, off=0, wrap=False):
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m if wrap else m - 1), indexing="ij")
    j1 = (j + 1) % m
    return off + np.stack([i * m + j, (i + 1) * m + j, (i + 1) * m + j1, i * m + j1], -1).reshape(-1, 4)


def _pipe(pts, rad, k=8):
    """A tube along points. The side axis is the one least parallel to it, or thin stems come out as beads."""
    pts = np.asarray(pts, float)
    d = np.gradient(pts, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    a = np.cross(d, np.eye(3)[np.argmin(np.abs(pts[-1] - pts[0]))])
    a /= np.linalg.norm(a, axis=1, keepdims=True)
    b = np.cross(d, a)
    th = np.linspace(0, 2 * np.pi, k, endpoint=False)
    r = np.broadcast_to(rad, len(pts))[:, None, None]
    v = pts[:, None] + r * (np.cos(th)[None, :, None] * a[:, None] + np.sin(th)[None, :, None] * b[:, None])
    return v.reshape(-1, 3), _quads(len(pts), k, wrap=True)


def _put(me, loc, rot=(0, 0, 0), s=1.0, col=None):
    o = bpy.data.objects.new(me.name, me)
    o.location, o.scale = loc, (s,) * 3
    if isinstance(rot, Quaternion):
        o.rotation_mode, o.rotation_quaternion = "QUATERNION", rot
    else:
        o.rotation_euler = rot
    (col or bpy.context.scene.collection).objects.link(o)
    return o


class _Scatter:
    """Tens of thousands of copies as a few point sets with instances: every later step stays fast. Each copy still has
    its own Object Info random and location, so materials vary them."""

    def __init__(self):
        self.sets = {}

    def add(self, me, loc, rot=(0, 0, 0), s=1.0):
        e = rot.to_euler() if isinstance(rot, Quaternion) else rot
        self.sets.setdefault(me.name, (me, []))[1].append((*loc, *e, s))

    def build(self, col):
        made = []
        for me, rows in self.sets.values():
            a = np.array(rows, np.float32)
            src = bpy.data.objects.new(me.name + " source", me)  # lives outside the scene: only its copies show
            pts = bpy.data.meshes.new(me.name + " points")
            pts.vertices.add(len(a))
            pts.vertices.foreach_set("co", a[:, :3].ravel())
            pts.attributes.new("turn", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", a[:, 3:6].ravel())
            pts.attributes.new("size", "FLOAT", "POINT").data.foreach_set("value", a[:, 6])
            ng = bpy.data.node_groups.new(me.name + " scatter", "GeometryNodeTree")
            ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
            ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
            N, L = ng.nodes, ng.links
            gi, go, inst, info = N.new("NodeGroupInput"), N.new("NodeGroupOutput"), N.new("GeometryNodeInstanceOnPoints"), N.new("GeometryNodeObjectInfo")
            info.inputs["Object"].default_value = src
            info.inputs["As Instance"].default_value = True
            turn, size = N.new("GeometryNodeInputNamedAttribute"), N.new("GeometryNodeInputNamedAttribute")
            turn.data_type, size.data_type = "FLOAT_VECTOR", "FLOAT"
            turn.inputs[0].default_value, size.inputs[0].default_value = "turn", "size"
            eu = N.new("FunctionNodeEulerToRotation")
            L.new(turn.outputs[0], eu.inputs[0])
            for x, y in ((gi.outputs[0], inst.inputs["Points"]), (info.outputs["Geometry"], inst.inputs["Instance"]), (eu.outputs[0], inst.inputs["Rotation"]),
                         (size.outputs[0], inst.inputs["Scale"]), (inst.outputs[0], go.inputs[0])):
                L.new(x, y)
            o = _put(pts, (0, 0, 0), col=col)
            o.modifiers.new("Scatter", "NODES").node_group = ng
            made.append(o)
        return made


def _rot(e):
    return np.array(Euler(e).to_matrix())


# ------------------------------------------------------------------------------------------------ a leaf's plan


def _width(sp, t, side):
    t = np.clip(t, 0, 1)
    if sp == "oak":
        lobe = 0.5 + 0.5 * np.cos(2 * np.pi * (4.6 * t + 0.04 * side))
        return 0.30 * np.sin(np.pi * t ** 0.80) ** 0.70 * (0.45 + 0.75 * t) ** 0.7 * (0.50 + 0.55 * lobe ** 0.55) + 0.0035
    return 0.27 * np.sin(np.pi * t ** 0.88) ** 0.85 * (1 + 0.035 * np.cos(2 * np.pi * 9 * t)) + 0.0035


def leaf_plan(sp, t, s):
    """The flat outline, 1 long: t along the midrib, s -1..1 across. The leaf pictures share this plan."""
    w = _width(sp, t, np.sign(s))
    return t + {"oak": 0.42, "beech": 0.62}[sp] * np.abs(s) * w * (1 - t) ** 0.5, s * w


_NL, _ML = 46, 13


def dry_leaf(g, sp):
    """One fallen leaf, 1 long, with its own curl, cup, wave and stalk. Returns vertices, faces, UVs."""
    t, s = np.linspace(0, 1, _NL)[:, None], np.linspace(-1, 1, _ML)[None]
    x, y = leaf_plan(sp, t, np.broadcast_to(s, (_NL, _ML)))
    x, y = x.copy(), y.copy()
    uv = np.stack([x, y / 0.8 + 0.5], -1)
    y *= g.uniform(0.78, 1.22) * np.where(s < 0, g.uniform(0.85, 1.12), 1)  # broad and narrow, never symmetric
    y *= 1 + 0.16 * (fbm(x * 4 + g.uniform(0, 90), np.sign(s) * 3 + 50, 2) - 0.5) * np.abs(s) * 2
    x = x + 0.05 * g.normal() * np.abs(s) * np.sin(np.pi * x)
    y += 0.02 * g.normal() * x + 0.05 * g.normal() * x * x
    curl = g.normal(0.15, 0.75)
    z = (g.normal(0.5, 1.0) * y ** 2 - 0.010 * np.exp(-(y / 0.02) ** 2) + g.normal(0, 0.25) * (x - 0.5) * y
         + g.uniform(0.012, 0.034) * np.sin(g.uniform(9, 15) * x + g.uniform(0, 6) + 2 * np.sign(s)) * np.abs(s) ** 1.5
         + 0.05 * (fbm(x * 5 + g.uniform(0, 90), y * 5 + 7, 2) - 0.5))
    curl = curl if abs(curl) > 0.05 else 0.05
    a, r = (x - 0.5) * curl, 1 / curl
    X, Z = np.sin(a) * (r - z), r - np.cos(a) * (r - z)
    c = _ML // 2
    b0 = np.array([X[0, c], 0, Z[0, c]])
    d0 = b0 - np.array([X[3, c], 0, Z[3, c]])
    d0 /= np.linalg.norm(d0)
    q = np.linspace(0, 1, 9)[:, None]
    ln = g.uniform(0.10, 0.26) if sp == "oak" else 0.14
    sv, sf = _pipe(b0 + d0 * ln * q + np.array([0, g.normal(0, 0.06), g.normal(0, 0.05)]) * q ** 2, 0.0065 + 0.004 * q[:, 0] ** 4, 6)
    v = np.concatenate([np.stack([X, y, Z], -1).reshape(-1, 3), sv])
    return v, np.concatenate([_quads(_NL, _ML), _NL * _ML + sf]), np.concatenate([uv.reshape(-1, 2), np.tile([0.02, 0.5], (len(sv), 1))])


# ------------------------------------------------------------------------------------------------ surfaces


def _air(m, surf, density, to_sun, tone):
    """Woodland air without a volume: things fade with distance from the lens, warmer toward the sun. Noise free."""
    if not density:
        return surf
    lp = m.n("LightPath")
    fade = m.f("MULTIPLY", m.f("SUBTRACT", 1.0, m.f("EXPONENT", m.f("MULTIPLY", lp.outputs["Ray Length"], -density))), lp.outputs["Is Camera Ray"])
    d = m.n("VectorMath", operation="DOT_PRODUCT")
    m.L.new(m.n("NewGeometry").outputs["Incoming"], d.inputs[0])
    d.inputs[1].default_value = tuple(-x for x in to_sun)
    cool, warm = m.n("Emission"), m.n("Emission")
    cool.inputs[0].default_value, cool.inputs[1].default_value = (*tone, 1), 0.42
    warm.inputs[0].default_value = (1, 0.74, 0.42, 1)
    m.set(warm.inputs[1], m.f("MULTIPLY", m.f("POWER", m.f("MAXIMUM", d.outputs["Value"], 0.0), 5.0), 2.6))
    ad, x = m.n("AddShader"), m.n("MixShader")
    m.L.new(cool.outputs[0], ad.inputs[0])
    m.L.new(warm.outputs[0], ad.inputs[1])
    m.L.new(fade, x.inputs[0])
    m.L.new(surf, x.inputs[1])
    m.L.new(ad.outputs[0], x.inputs[2])
    return x.outputs[0]


def _materials(pal, wet, air):
    out = {}

    def leaf(sp, p, far):
        m = Mat(f"{sp} {p}{' far' if far else ''}")

        def im(q):
            return m.n("TexImage", image=bpy.data.images.load(os.path.join(LEAVES, f"{sp}_{p}_{q}.jpg"), check_existing=True), extension="EXTEND")
        c, d = im("c"), im("d")
        d.image.colorspace_settings.name = "Non-Color"
        sep = m.n("SeparateColor")
        m.L.new(d.outputs[0], sep.inputs[0])
        rnd = m.random()
        col = m.hsv(c.outputs[0], m.f("ADD", 0.497, m.f("MULTIPLY", m.f("FRACT", m.f("MULTIPLY", rnd, 7.3)), 0.024)), 1.06,
                    m.f("MULTIPLY", m.f("ADD", 0.72, m.f("MULTIPLY", rnd, 0.55)), 1 - 0.35 * wet))
        if not far:  # weeks on the ground: brown rot creeping in from one side, mould spots, soil splashed on it
            v, age = m.coord(), m.f("FRACT", m.f("MULTIPLY", rnd, 5.7))
            lum = m.hsv(col, 0.5, 0.55, 0.30)
            col = m.mix(m.f("MULTIPLY", m.remap(m.f("ADD", m.noise(v, 24, 5, 0.62), m.f("MULTIPLY", age, 0.22)), 0.62, 0.72), 0.85), col, lum)
            col = m.mix(m.f("MULTIPLY", m.f("MULTIPLY", m.remap(m.voronoi(v, 420), 0.34, 0.20), m.remap(m.noise(v, 70, 2), 0.50, 0.62)), 0.85), col, (0.012, 0.008, 0.005))
            col = m.mix(m.f("MULTIPLY", m.remap(m.noise(v, 1400, 4, 0.7), 0.60, 0.68), 0.75), col, (0.035, 0.022, 0.013))
            col = m.mix(m.f("MULTIPLY", m.f("MULTIPLY", m.remap(m.noise(v, 150, 5, 0.7), 0.60, 0.70), m.remap(age, 0.55, 0.75)), 0.45), col, (0.40, 0.37, 0.31))
        nrm = m.bump(sep.outputs[0], 0.0011, 0.9)
        damp = m.f("MULTIPLY", m.f("MULTIPLY", m.remap(m.f("FRACT", m.f("MULTIPLY", rnd, 3.7)), 0.25, 0.9), m.remap(m.noise(m.coord(), 34, 3), 0.35, 0.62)), wet)
        s = m.bsdf(col, m.f("MULTIPLY", m.f("ADD", 0.52, m.f("MULTIPLY", sep.outputs[0], 0.30)), m.f("SUBTRACT", 1.0, m.f("MULTIPLY", damp, 0.72))), nrm, Specular_IOR_Level=m.f("ADD", 0.26, m.f("MULTIPLY", damp, 0.25)))
        s = m.thin(s, m.hsv(col, 0.5, 1.12, 1.9), m.f("MULTIPLY", sep.outputs[1], {"umber": 0.22, "tan": 0.36, "russet": 0.40}.get(p, 0.50)), nrm)
        if not far:
            uv = m.n("UVMap").outputs[0]
            off = m.n("VectorMath", operation="ADD")
            m.L.new(uv, off.inputs[0])
            m.L.new(m.coord_from(m.f("MULTIPLY", rnd, 91.0)), off.inputs[1])
            bite = m.f("ADD", m.noise(off.outputs[0], 7.0, 4, 0.55), m.f("MULTIPLY", m.f("FRACT", m.f("MULTIPLY", rnd, 13.1)), 0.16))
            vein = m.remap(sep.outputs[1], 0.25, 0.5, 0.10, 0.0)  # the veins are eaten last
            x = m.n("MixShader")
            m.L.new(m.f("GREATER_THAN", m.f("SUBTRACT", bite, vein), 0.775), x.inputs[0])
            m.L.new(s, x.inputs[1])
            m.L.new(m.n("BsdfTransparent").outputs[0], x.inputs[2])
            s = x.outputs[0]
        return m.done(air(m, s) if far else s)
    for sp in ("oak", "beech"):
        for p in pal:
            out[sp, p, 0], out[sp, p, 1] = leaf(sp, p, False), leaf(sp, p, True)

    m = Mat("Soil")
    h = m.noise(m.coord(), 160, 8)
    out["soil"] = m.done(air(m, m.bsdf(m.ramp(h, [(0.3, (0.010, 0.006, 0.004)), (0.7, (0.060, 0.036, 0.022))]), 0.92 - 0.3 * wet, m.bump(h, 0.004), Specular_IOR_Level=0.04 + 0.08 * wet)))
    m = Mat("Trunk bark")
    h = m.noise(m.coord((1, 1, 0.16)), 26, 9)
    out["trunk"] = m.done(air(m, m.bsdf(m.ramp(h, [(0.36, (0.014, 0.010, 0.008)), (0.66, (0.15, 0.115, 0.085))]), 0.9, m.bump(h, 0.03), Specular_IOR_Level=0.1)))
    m = Mat("Log bark")
    h = m.f("ADD", m.f("MULTIPLY", m.noise(m.coord((0.16, 1, 1)), 260, 10), 0.75), m.f("MULTIPLY", m.noise(m.coord(), 900, 6), 0.35))
    col = m.mix(m.f("MULTIPLY", m.noise(m.coord(), 30, 4), 0.35), m.ramp(h, [(0.32, (0.030, 0.017, 0.009)), (0.55, (0.21, 0.125, 0.068)), (0.8, (0.42, 0.30, 0.19))]), (0.12, 0.14, 0.07))
    out["log"] = m.done(m.bsdf(col, 0.8, m.bump(h, 0.0030), Specular_IOR_Level=0.25))
    m = Mat("Moss")
    v = m.xyz(m.n("UVMap").outputs[0])[1]
    rnd = m.random()
    c = m.hsv(m.ramp(v, [(0, (0.022, 0.022, 0.006)), (0.40, (0.055, 0.085, 0.012)), (0.78, (0.13, 0.20, 0.022)), (1, (0.27, 0.33, 0.05))]),
              m.f("ADD", 0.470, m.f("MULTIPLY", rnd, 0.035)), 0.93, m.f("ADD", 0.7, m.f("MULTIPLY", rnd, 0.6)))
    old = m.ramp(m.noise(m.n("ObjectInfo").outputs["Location"], 32, 2), [(0.44, 0.0), (0.66, 0.62)])
    c = m.mix(old, c, m.ramp(v, [(0, (0.05, 0.025, 0.008)), (0.6, (0.19, 0.15, 0.03)), (1, (0.42, 0.33, 0.08))]))
    out["moss"] = m.done(m.thin(m.bsdf(c, 0.5, Specular_IOR_Level=0.22), m.hsv(c, 0.5, 1.0, 1.7), 0.48))

    def random_thin(name, stops, rough, spec, through):
        m = Mat(name)
        c = m.ramp(m.random(), stops)
        return m.done(air(m, m.thin(m.bsdf(c, rough, Specular_IOR_Level=spec), m.hsv(c, 0.5, 1.0, 1.85), through)))
    out["fern"] = random_thin("Fern", [(0, (0.06, 0.13, 0.02)), (0.6, (0.14, 0.19, 0.025)), (1, (0.36, 0.27, 0.05))], 0.7, 0.06, 0.5)
    out["live"] = random_thin("Understorey", [(0, (0.09, 0.15, 0.02)), (0.35, (0.22, 0.24, 0.03)), (0.7, (0.50, 0.34, 0.04)), (1, (0.52, 0.20, 0.025))], 0.5, 0.3, 0.5)
    m = Mat("Twig")
    h = m.noise(m.coord(), 420, 6)
    out["twig"] = m.done(m.bsdf(m.ramp(h, [(0.35, (0.028, 0.017, 0.011)), (0.7, (0.13, 0.088, 0.058))]), 0.8, m.bump(h, 0.0006)))
    m = Mat("Straw")
    out["straw"] = m.done(m.bsdf(m.ramp(m.random(), [(0, (0.07, 0.035, 0.015)), (0.5, (0.20, 0.11, 0.045)), (1, (0.40, 0.29, 0.14))]), 0.6, Specular_IOR_Level=0.3))
    m = Mat("Crumb")
    out["crumb"] = m.done(m.bsdf(m.ramp(m.random(), [(0, (0.012, 0.007, 0.004)), (0.5, (0.055, 0.03, 0.016)), (0.85, (0.16, 0.085, 0.04)), (1, (0.25, 0.17, 0.09))]), 0.85))
    return out


# ------------------------------------------------------------------------------------------------ plants


def _tuft(seed, mat):
    """24 moss shoots, every one with its spiral of pointed leaves."""
    g = np.random.default_rng(seed)
    V, F, U, o = [], [], [], 0
    for _ in range(24):
        hgt, lean, b = g.uniform(0.0055, 0.0125), g.normal(0, 0.42, 2), g.normal(0, 0.0021, 2)
        k = int(hgt / 0.00052)
        t = np.linspace(0.06, 1, k)
        st = np.stack([b[0] + lean[0] * hgt * t ** 1.6, b[1] + lean[1] * hgt * t ** 1.6, hgt * t], -1)
        an, el = np.arange(k) * 2.4 + g.uniform(0, 6), np.where(t > 0.9, 1.15, g.uniform(0.3, 0.6))
        d = np.stack([np.cos(an) * np.cos(el), np.sin(an) * np.cos(el), np.sin(el)], -1)
        side = np.stack([-np.sin(an), np.cos(an), 0 * an], -1)
        ln = (0.00185 * (1 - 0.45 * t ** 3) * g.uniform(0.8, 1.2, k))[:, None]
        V.append(np.stack([st, st + d * ln * 0.45 + side * ln * 0.17, st + d * ln - np.array([0, 0, 0.18]) * ln, st + d * ln * 0.45 - side * ln * 0.17], 1).reshape(-1, 3))
        U.append(np.repeat(np.stack([0 * t, t], -1)[:, None], 4, 1).reshape(-1, 2))
        F.append(o + np.arange(4 * k).reshape(-1, 4))
        o += 4 * k
    return _mesh("Moss tuft", np.concatenate(V), np.concatenate(F), np.concatenate(U), mat)


def _frond(seed, mat):
    n = 30

    def arch(t):
        return np.array([t * 0.8, 0, 0.62 * t - 0.52 * t ** 2.2])
    v, f = _pipe([arch(q) for q in np.linspace(0, 1, 20)], 0.004, 5)
    V, F, o = [v], [f], len(v)
    for q in np.linspace(0.12, 1, n):
        for s in (1, -1):
            L, c0, d = 0.30 * np.sin(np.pi * q ** 0.75) ** 0.8 + 0.01, arch(q), np.array([0.35, s * 0.94, -0.18])
            for k in range(11):
                w = (k + 0.5) / 11
                b, l2, e2 = c0 + d * L * w, L * 0.24 * (1 - w) ** 0.7 + 0.004, d * L / 11 * 0.42
                for r in (1, -1):
                    e1 = np.array([r * 0.92, s * 0.4, -0.1]) * l2
                    V.append(np.array([b - e2, b + e1 * 0.6 - e2 * 0.7, b + e1, b + e2]))
                    F.append(np.array([[o, o + 1, o + 2, o + 3]]))
                    o += 4
    return _mesh("Fern frond", np.concatenate(V), np.concatenate(F), None, mat)


def _bush(seed, mat):
    g = np.random.default_rng(700 + seed)
    x, y = leaf_plan("beech", np.linspace(0, 1, 7)[:, None], np.broadcast_to(np.linspace(-1, 1, 3)[None], (7, 3)))
    b = np.stack([x, y * 1.3, 0.5 * y ** 2], -1).reshape(-1, 3)
    cc, V, F = g.normal(0, 1, (34, 3)) * (0.8, 0.8, 1.2), [], []
    for k in range(1000):
        V.append(b @ _rot(tuple(g.uniform(0, 6.28, 3))).T * g.uniform(0.09, 0.16) + cc[g.integers(34)] + g.normal(0, 0.20, 3))
        F.append(_quads(7, 3, k * 21))
    return _mesh("Bush", np.concatenate(V), np.concatenate(F), None, mat)


# ------------------------------------------------------------------------------------------------ the wood


class Floor:
    """The near ground as one height map. `z(x, y)` is the top of whatever lies there."""
    X0, X1, Y0, Y1, CELL = -0.75, 0.75, -0.60, 1.25, 0.0022

    def __init__(self):
        self.gx, self.gy = np.arange(self.X0, self.X1, self.CELL), np.arange(self.Y0, self.Y1, self.CELL)
        self.XX, self.YY = np.meshgrid(self.gx, self.gy, indexing="ij")
        self.H = None

    def cell(self, x, y):
        i = ((np.asarray(x) - self.X0) / self.CELL).round().astype(int)
        j = ((np.asarray(y) - self.Y0) / self.CELL).round().astype(int)
        return np.clip(i, 0, len(self.gx) - 1), np.clip(j, 0, len(self.gy) - 1)

    def z(self, x, y):
        return self.H[self.cell(x, y)]


def wood(clear=0.05, log=True, leaves=1300, moss=1.0, palette=None, wet=0.0, haze=0.012, sun_el=24, sun_az=40, trees=150,
         tone=(0.34, 0.40, 0.42), seed=11):
    """An autumn woodland floor round the origin, seen along +Y from low down (el 2-20).
    clear: radius kept free for the product (its footprint plus about a centimetre). log: a mossy fallen branch behind.
    palette: {leaf colour: share}, AUTUMN or LATE. wet 0-1: after rain. haze per metre (0.012 morning, 0.03 fog, 0
    none). sun_el / sun_az: where `sun` will stand, so gaps in the wood let it in. Returns {'floor', 'leaves', ...}."""
    rng = np.random.default_rng(seed)
    pal = palette or AUTUMN
    names, share = list(pal), np.array(list(pal.values()), float)
    share /= share.sum()
    el, az = math.radians(sun_el), math.radians(sun_az)
    to_sun = np.array([math.cos(el) * math.sin(az), math.cos(el) * math.cos(az), math.sin(el)])
    M = _materials(pal, wet, lambda m, s: _air(m, s, haze, to_sun, tone))
    mounds = [(-0.20, 0.10, 0.090, 0.026), (0.24, 0.20, 0.10, 0.032), (-0.42, 0.48, 0.14, 0.05), (0.42, 0.62, 0.15, 0.04), (0.17, -0.10, 0.045, 0.008)]

    def ground(x, y):
        z = 0.03 * np.sin(x * 1.3 + 0.5) * np.cos(y * 1.1) - 0.014 + 0.016 * (fbm(x * 9 + 40, y * 9 + 40, 3) - 0.5)
        for cx, cy, r, h in mounds:
            z = z + h * np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (r * 0.62) ** 2)
        return z * _sm(np.hypot(x, y), clear * 0.9, clear * 0.9 + 0.12)  # level where the product stands

    def mossy(x, y):
        q = 0
        for cx, cy, r, _ in mounds[:4]:
            q = np.maximum(q, 1 - np.hypot(x - cx, y - cy) / r + 0.55 * (fbm(x * 45, y * 45, 3) - 0.5))
        return q

    fl = Floor()
    fl.H = ground(fl.XX, fl.YY) + 0.005 * (fbm(fl.XX * 170 + 200, fl.YY * 170 + 200, 3) - 0.5)
    _put(_mesh("Near ground", np.stack([fl.XX, fl.YY, fl.H], -1), _quads(len(fl.gx), len(fl.gy)), None, M["soil"]), (0, 0, 0))
    e = np.concatenate([np.linspace(-90, -4, 30), np.linspace(-3.8, 3.8, 90), np.linspace(4, 90, 30)])
    X, Y = np.meshgrid(e, e, indexing="ij")
    _put(_mesh("Far ground", np.stack([X, Y, ground(X, Y) - 0.012], -1), _quads(150, 150), None, M["soil"]), (0, 0, 0))

    tufts, many = [_tuft(s, M["moss"]) for s in range(10)], _Scatter()

    def plant(p, n, s):
        s *= 0.62 + 0.85 * float(fbm(np.array(p[0] * 55 + 60), np.array(p[1] * 55 + 60), 2))
        d = Vector(n).lerp(Vector((0, 0, 1)), 0.35).normalized()
        many.add(tufts[rng.integers(10)], p, d.to_track_quat("Z", "Y") @ Quaternion((0, 0, 1), rng.uniform(0, 6.28)), s)

    if log:
        y0 = max(0.17, clear + 0.09)
        p0, p1, nu, nt = np.array([-0.62, y0, 0.016]), np.array([0.66, y0 + 0.24, 0.032]), 1000, 200
        u, th = np.linspace(0, 1, nu)[:, None], np.linspace(0, 2 * np.pi, nt, endpoint=False)[None]
        ax = (p1 - p0) / np.linalg.norm(p1 - p0)
        s1 = np.cross(ax, [0, 0, 1.0])
        s1 /= np.linalg.norm(s1)
        s2, cu, su = np.cross(s1, ax), np.cos(th), np.sin(th)
        twist = th + 0.35 * np.sin(u * 3) + 0.25 * (fbm(u * 9, cu * 2 + 5, 3) - 0.5)  # bark runs along the branch in plates, split by furrows
        ridge = np.abs(fbm(u * 7 + 9, np.cos(twist) * 9 + 50, 4) + fbm(u * 7 + 80, np.sin(twist) * 9 + 90, 4) - 1.0) * 2
        ridge = np.minimum(ridge, 0.10 + 2.6 * np.abs(fbm(u * 34 + 3, np.cos(twist) * 5 + 20, 3) - 0.5))  # short cross cracks
        R = (0.034 * (1 + 0.10 * np.sin(u * 7) + 0.16 * (fbm(u * 7, cu * 1.2 + 9, 3) - 0.5)) + 0.0070 * _sm(ridge, 0.02, 0.26)
             + 0.0022 * (fbm(u * 210, cu * 16 + 60, 3) + fbm(u * 210 + 40, su * 16 + 90, 3) - 1) - 0.003)
        cen = p0 + (p1 - p0) * u + np.stack([0 * u, 0.012 * np.sin(u * 8), 0.006 * np.sin(u * 11 + 1)], -1)[:, 0]
        N = cu[..., None] * s1 + su[..., None] * s2
        V = cen[:, None] + R[..., None] * N
        N = np.broadcast_to(N, V.shape)
        _put(_mesh("Fallen branch", V, _quads(nu, nt, wrap=True), None, M["log"]), (0, 0, 0))
        top = N[..., 2] > 0
        LH = np.full_like(fl.H, -1.0)
        np.maximum.at(LH, fl.cell(V[..., 0][top], V[..., 1][top]), V[..., 2][top])
        fl.H = np.maximum(fl.H, LH)
        for _ in range(int(24000 * moss)):
            a, b = rng.integers(nu), rng.integers(nt)
            n = N[a, b]
            if n[2] < -0.1:
                continue
            k = float(fbm(np.array(V[a, b][0] * 17 + 25), np.array(b / nt * 6.0 + 3), 3)) + 0.22 * n[2]
            if k > 0.56 + 0.06 * rng.random():
                plant(V[a, b] - n * 0.001, n, rng.uniform(0.65, 1.15) * float(_sm(np.array(k), 0.50, 0.70)) + 0.12)
    for _ in range(int(11000 * moss)):
        x, y = rng.uniform(-0.6, 0.6), rng.uniform(-0.2, 0.85)
        if math.hypot(x, y) > clear * 1.15 and mossy(np.array(x), np.array(y)) > 0.12:
            plant((x, y, fl.z(x, y) - 0.001), (0, 0, 1), rng.uniform(0.7, 1.2))
    fl.H = fl.H + 0.0065 * (mossy(fl.XX, fl.YY) > 0.12) * (np.hypot(fl.XX, fl.YY) > clear)

    # crumbs lie on the soil: laid before the leaves, or they hover on top of them
    crumbs = []
    for s in range(8):
        r = 1 + np.random.default_rng(900 + s).normal(0, 0.22, (6, 8))
        t, p = np.linspace(0, np.pi, 6)[:, None], np.linspace(0, 2 * np.pi, 8, endpoint=False)[None]
        r[0], r[-1] = r[0, 0], r[-1, 0]
        crumbs.append(_mesh("Crumb", np.stack([r * np.sin(t) * np.cos(p) * 1.5, r * np.sin(t) * np.sin(p), r * np.cos(t) * np.ones_like(p) * 0.55], -1), _quads(6, 8, wrap=True), None, M["crumb"]))
    for _ in range(7000):
        x, y = rng.normal(0, 0.22), rng.uniform(-0.45, 0.6)
        if math.hypot(x, y) > clear * 0.8:
            many.add(crumbs[rng.integers(8)], (x, y, float(fl.z(x, y)) + 0.0003), tuple(rng.uniform(0, 6.28, 3)), 0.0003 + 0.0011 * rng.random() ** 3)

    # leaves: every near one has its own shape and is laid on what is already there
    cl, laid, g = bm.collection("Leaves"), [], np.random.default_rng(seed + 10)
    foot = 26  # the first ones lie pressed flat under and round the product's foot
    for q in range(int(leaves * 2)):
        x, y = g.uniform(-0.70, 0.70), -0.55 + 1.75 * g.random()
        if q < foot:
            x, y = g.normal(0, clear * 0.9, 2)
        if mossy(np.array(x), np.array(y)) > 0.25 and g.random() < 0.80:
            continue
        if log and abs(y - (y0 + (x + 0.62) * 0.1875)) < 0.035 and g.random() < 0.8:
            continue
        sp = "oak" if g.random() < 0.68 else "beech"
        L = g.uniform(0.062, 0.110) if sp == "oak" else g.uniform(0.045, 0.075)
        V, F, U = dry_leaf(g, sp)
        if q >= foot + 9 and g.random() < 0.22:  # a scrap: broken across, no stalk, small
            a0, keep = g.uniform(0, 0.55), g.uniform(0.18, 0.45)
            m0 = U[:, 0][F[:(_NL - 1) * (_ML - 1)]].mean(1)
            m0 = m0 + 0.10 * (fbm(m0 * 6 + g.uniform(0, 90), U[:, 1][F[:(_NL - 1) * (_ML - 1)]].mean(1) * 9, 3) - 0.5)
            F = F[:(_NL - 1) * (_ML - 1)][(m0 > a0) & (m0 < a0 + keep)]
            used, back = np.unique(F, return_inverse=True)
            V, U, F = V[used], U[used], back.reshape(F.shape)
        tilt = 0.10 + 0.14 * (q > leaves * 1.3)
        V = (V - (0.5, 0, 0)) * L @ _rot((g.normal(0, tilt) + (np.pi if g.random() < 0.45 else 0), g.normal(0, tilt), g.uniform(0, 6.28))).T
        V[:, 0] += x
        V[:, 1] += y
        lean = foot <= q < foot + 9  # a few rest against the foot, one edge up: the product stands among them
        if lean:
            a = g.uniform(0.6, 5.7) - math.pi / 2  # not straight in front
            C = V[:, :2] - V[:, :2].mean(0)
            reach = -(C @ np.array([math.cos(a), math.sin(a)])).min()
            V[:, :2] = C + np.array([math.cos(a), math.sin(a)]) * (clear - 0.006 + reach)
            if np.hypot(V[:, 0], V[:, 1]).min() < clear - 0.0085:
                continue
            V[:, 2] += 0.020 * (1 - _sm(np.hypot(V[:, 0], V[:, 1]), clear - 0.006, clear + 0.035)) ** 1.5 * g.uniform(0.4, 1)
        elif q >= foot and np.hypot(V[:, 0], V[:, 1]).min() < clear:
            continue  # nothing may cut through the product
        i, j = fl.cell(V[:, 0], V[:, 1])
        h = fl.H[i, j]
        under = q < foot
        gap = V[:, 2] + np.percentile(h - V[:, 2], 80) - h
        z = h + np.where(gap > 0, gap * (0.08 if under else 1.0 if lean else 0.72), gap * 0.04) + 0.0005
        if np.ptp(h) > 0.030 or (not lean and y < 0.02 and abs(x) < 0.30 and not under and z.max() > 0.028):
            continue  # a leaf on edge in front of the product hides it
        V[:, 2] = z
        c = V.mean(0)
        laid.append(_put(_mesh("Leaf", V - c, F, U, M[sp, names[g.choice(len(names), p=share)], 0]), c, col=cl))
        nb = min(_NL * _ML, len(V))
        new = np.full_like(fl.H, -1.0)[i.min():i.max() + 1, j.min():j.max() + 1]
        np.maximum.at(new, (i[:nb] - i.min(), j[:nb] - j.min()), z[:nb])
        fill = np.maximum.reduce([np.roll(np.roll(new, a, 0), b, 1) for a in (-1, 0, 1) for b in (-1, 0, 1)])
        old = fl.H[i.min():i.max() + 1, j.min():j.max() + 1]
        fl.H[i.min():i.max() + 1, j.min():j.max() + 1] = np.maximum(old, np.minimum(fill, old + 0.006))
    far = [_mesh("Far leaf", *dry_leaf(np.random.default_rng(500 + s), "beech" if s % 3 == 2 else "oak"), M["beech" if s % 3 == 2 else "oak", names[rng.choice(len(names), p=share)], 1]) for s in range(36)]
    for _ in range(15000):
        r, a = 1.15 + 15 * rng.random() ** 1.5, rng.uniform(-0.80, 0.80)
        x, y = r * math.sin(a), r * math.cos(a)
        many.add(far[rng.integers(36)], (x, y, float(ground(x, y)) + rng.uniform(0, 0.03)), (rng.normal(0, 0.35), rng.normal(0, 0.35), rng.uniform(0, 6.28)), rng.uniform(0.06, 0.11))

    # needles and dead grass: thin pale lines at every angle, the scale a real floor has and leaves alone do not
    straw = [_pipe(np.stack([np.linspace(-0.5, 0.5, 9), 0.09 * k * np.linspace(-1, 1, 9) ** 2, 0.03 * np.sin(np.linspace(0, 5, 9) + k)], -1), np.linspace(0.010, 0.004, 9), 4) for k in (-1.2, -0.4, 0.5, 1.3)]
    straw = [_mesh("Straw", v, f, None, M["straw"]) for v, f in straw]
    for _ in range(900):
        x, y = g.normal(0, 0.24), g.uniform(-0.45, 0.6)
        if math.hypot(x, y) > clear + 0.012:
            many.add(straw[g.integers(4)], (x, y, float(fl.z(x, y)) + 0.0006), (g.normal(0, 0.12), g.normal(0, 0.10), g.uniform(0, 6.28)), g.uniform(0.012, 0.045))

    # twigs
    for _ in range(46):
        x, y, a, L = rng.uniform(-0.5, 0.5), rng.uniform(-0.35, 0.9), rng.uniform(0, 6.28), rng.uniform(0.03, 0.14)
        t = np.linspace(-0.5, 0.5, 16)
        px, py = x + np.cos(a) * L * t + 0.006 * np.sin(t * 7), y + np.sin(a) * L * t + 0.005 * np.sin(t * 5 + 1)
        h = fl.z(px, py)
        if np.hypot(px, py).min() < clear or np.ptp(h) > 0.03:
            continue
        zc = np.polyval(np.polyfit(t, h, 1), t)
        zc += max(0, np.percentile(h - zc, 75)) + 0.0012
        v, f = _pipe(np.stack([px, py, zc], -1), np.linspace(0.0017, 0.0008, 16) * rng.uniform(0.6, 1.3), 8)
        _put(_mesh("Twig", v, f, None, M["twig"]), (0, 0, 0))
    # the far edge: ferns, trunks, understorey, a canopy with a gap where the sun comes in
    fr, bu = [_frond(s, M["fern"]) for s in range(4)], [_bush(s, M["live"]) for s in range(6)]
    for _ in range(34):
        y = rng.uniform(1.7, 6.5)
        x, S = rng.choice([-1, 1]) * rng.uniform(0.10 + 0.20 * y, 0.30 + 0.55 * y), rng.uniform(0.30, 0.60)
        for k in range(8):
            many.add(fr[rng.integers(4)], (x, y, float(ground(x, y)) - 0.01), (rng.normal(0, 0.12), rng.normal(-0.1, 0.15), k * 0.785 + rng.normal(0, 0.2)), S * rng.uniform(0.7, 1.1))
    for i in range(trees):
        r, a = 3.4 + 55 * rng.random() ** 0.9, rng.uniform(-0.75, 0.75)
        if abs(a - az) < 0.07 and r < 30:
            continue
        x, y, R0 = r * math.sin(a), r * math.cos(a), rng.uniform(0.07, 0.24)
        z, th = np.linspace(-0.3, 17, 60)[:, None], np.linspace(0, 2 * np.pi, 40, endpoint=False)[None]
        rr = (R0 * (1 + 0.7 * np.exp(-np.clip(z, 0, None) / 0.28) * (1 + 0.4 * np.cos(5 * th + i))) * (1 - z / 27)
              * (1 + 0.10 * (fbm(np.cos(th) * 3 + i + 9, z * 0.8 + np.sin(th) * 3 + 9, 3) - 0.5)))
        l, cv = rng.normal(0, 0.045, 2), rng.normal(0, 0.10, 2)
        _put(_mesh("Trunk", np.stack([rr * np.cos(th) + l[0] * z + cv[0] * np.sin(z * 0.5), rr * np.sin(th) + l[1] * z + cv[1] * np.sin(z * 0.4), z * np.ones_like(th)], -1), _quads(60, 40, wrap=True), None, M["trunk"]), (x, y, float(ground(x, y))))
    for _ in range(620):
        r, a = 5.5 + 60 * rng.random() ** 0.9, rng.uniform(-0.80, 0.80)
        if abs(a - az) < 0.24 and r < 60:
            continue
        many.add(bu[rng.integers(6)], (r * math.sin(a), r * math.cos(a), rng.choice([rng.uniform(0.4, 1.6), rng.uniform(4, 13)])), (0, 0, rng.uniform(0, 6.28)), rng.uniform(0.6, 1.4))
    for _ in range(230):
        c = np.array([rng.uniform(-10, 10), rng.uniform(-4, 21), rng.uniform(5, 10)])
        if np.linalg.norm(c - to_sun * (c @ to_sun)) > 2.6:
            many.add(bu[rng.integers(6)], c, tuple(rng.uniform(0, 6.28, 3)), rng.uniform(0.5, 1.0))
    for _ in range(90):  # the wood goes on behind the lens: glass and gloss mirror it
        r, a = rng.uniform(3.5, 16), rng.uniform(1.9, 4.4)
        if abs((a - az + math.pi) % (2 * math.pi) - math.pi) > 0.35:
            many.add(bu[rng.integers(6)], (r * math.sin(a), r * math.cos(a), rng.uniform(0.5, 7)), (0, 0, rng.uniform(0, 6.28)), rng.uniform(0.7, 1.5))
    for _ in range(26):
        r, a, w = rng.uniform(2.5, 12), rng.uniform(1.9, 4.4), rng.uniform(0.08, 0.22)
        if abs((a - az + math.pi) % (2 * math.pi) - math.pi) > 0.25:
            v, f = _pipe([(r * math.sin(a), r * math.cos(a), z) for z in (-0.2, 4, 12)], [w, w * 0.8, w * 0.5], 16)
            _put(_mesh("Trunk behind", v, f, None, M["trunk"]), (0, 0, 0))
    many.build(bm.collection("Scatter"))
    return {"floor": fl, "leaves": laid, "clear": clear, "sun": (sun_el, sun_az), "materials": M}


def sun(n, strength=13.0, k=4300, size=0.7, sky=0.8):
    """The sun the wood was built for, plus the cool light of the sky through the crowns. Returns (lamp, direction)."""
    w = bm.world_colour((0.55, 0.66, 0.80), sky)
    nt = w.node_tree  # pale and warm near the ground, bluer overhead: one flat colour lights like a grey room
    tc, sep, ramp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs[2], ramp.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.80, 0.80, 0.76, 1)
    e[1].position, e[1].color = 0.55, (0.42, 0.58, 0.86, 1)
    nt.links.new(ramp.outputs[0], bm.node(nt, "BACKGROUND").inputs["Color"])
    return bm.sun(n["sun"][0], n["sun"][1], strength, size, k)


WIND = {"Grass clump": 1.0, "Wild flower": 1.25, "Clover": 0.6, "Fern frond": 0.6, "Bush": 0.35}


def wind(strength=1.0, speed=0.5, heading=70):
    """Air through the plants, for clips: gusts travel across the grass and every plant answers a little late. Call it
    once after `meadow` or `wood`. strength: 0.5 a breath, 1 a light breeze, 2 windy. speed: metres per second.
    heading: where it blows to, compass degrees. A nature clip where only the camera moves looks frozen."""
    a = math.radians(heading)
    dx, dy = math.sin(a), math.cos(a)
    for ng in bpy.data.node_groups:
        k = next((v for q, v in WIND.items() if ng.name.startswith(q)), 0) if ng.name.split(".")[0].endswith(" scatter") else 0
        if not k:
            continue
        N, L = ng.nodes, ng.links
        inst = next(q for q in N if q.bl_idname == "GeometryNodeInstanceOnPoints")
        was = inst.inputs["Rotation"].links[0].from_socket

        def math_(op, x, y):
            m = N.new("ShaderNodeMath")
            m.operation = op
            for i, q in enumerate((x, y)):
                if isinstance(q, (int, float)):
                    m.inputs[i].default_value = q
                else:
                    L.new(q, m.inputs[i])
            return m.outputs[0]
        sec, pos = N.new("GeometryNodeInputSceneTime").outputs["Seconds"], N.new("GeometryNodeInputPosition").outputs[0]
        back = N.new("ShaderNodeCombineXYZ")
        for i, q in enumerate((-dx * speed, -dy * speed, 0.35 * speed)):
            L.new(math_("MULTIPLY", sec, q), back.inputs[i])
        at = N.new("ShaderNodeVectorMath")
        L.new(pos, at.inputs[0])
        L.new(back.outputs[0], at.inputs[1])

        def gust(scale):
            t = N.new("ShaderNodeTexNoise")
            t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = scale, 1.0
            L.new(at.outputs[0], t.inputs["Vector"])
            return next(q for q in t.outputs if q.name in ("Fac", "Factor"))
        lean = math_("MULTIPLY", math_("ADD", math_("SUBTRACT", gust(2.2), 0.36), math_("MULTIPLY", math_("SUBTRACT", gust(11.0), 0.5), 0.45)), 0.55 * k * strength)
        eul = N.new("ShaderNodeCombineXYZ")
        L.new(math_("MULTIPLY", lean, -dy), eul.inputs[0])
        L.new(math_("MULTIPLY", lean, dx), eul.inputs[1])
        rot, both = N.new("FunctionNodeEulerToRotation"), N.new("FunctionNodeRotateRotation")
        both.rotation_space = "GLOBAL"
        L.new(eul.outputs[0], rot.inputs[0])
        L.new(was, both.inputs[0])
        L.new(rot.outputs[0], both.inputs[1])
        L.new(both.outputs[0], inst.inputs["Rotation"])


def stand(objs, n, sink=0.005, turn=0.0, tilt=("X", -1.8)):
    """Stand a product at the origin on the litter: at the height most of its foot rests on, pressed in `sink`, and a
    little off plumb: nothing stands dead upright on leaves or grass."""
    from . import props
    r, a = np.meshgrid(np.linspace(0, n["clear"] * 0.7, 12), np.linspace(0, 6.28, 40))
    z = float(np.percentile(n["floor"].z(r * np.cos(a), r * np.sin(a)), 85)) - sink
    return props.place(objs, (0, 0, z), turn, tilt)


# ------------------------------------------------------------------------------------------------ stone

def _vn3(p):
    """Value noise in three dimensions, 0-1, for an (n, 3) array."""
    i = np.floor(p).astype(np.int64)
    f = p - i
    f = f * f * (3 - 2 * f)

    def h(a, b, c):
        n = (a * 374761393 + b * 668265263 + c * 2147483647) & 0xFFFFFFFF
        n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
        return ((n ^ (n >> 16)) & 0xFFFFFF) / 0xFFFFFF
    x, y, z = i.T
    u, v, w = f.T
    lo = (h(x, y, z) * (1 - u) + h(x + 1, y, z) * u) * (1 - v) + (h(x, y + 1, z) * (1 - u) + h(x + 1, y + 1, z) * u) * v
    hi = (h(x, y, z + 1) * (1 - u) + h(x + 1, y, z + 1) * u) * (1 - v) + (h(x, y + 1, z + 1) * (1 - u) + h(x + 1, y + 1, z + 1) * u) * v
    return lo * (1 - w) + hi * w


def _fbm3(p, scale, octaves=5, gain=0.5):
    out, a, t = 0, 1.0, 0
    for k in range(octaves):
        out, t, a, p = out + a * _vn3(p * scale + 37.7 * k), t + a, a * gain, p * 2.03
    return out / t


def boulder(size=(0.26, 0.20, 0.12), seed=0, base="#7d766b", lichen=0.5, moss=0.4, top=True, detail=7):
    """A weathered block of stone: broken along a few planes, bedded in thin ledges, worn round at the edges, with
    lichen on top and moss low down. Its top is level enough for a product when `top`. Returns (object, top height)."""
    rng = np.random.default_rng(seed)
    b = bpy.ops.mesh.primitive_ico_sphere_add
    b(subdivisions=detail, radius=1)
    ob = bpy.context.active_object
    ob.name = "Boulder"
    co = np.empty(len(ob.data.vertices) * 3)
    ob.data.vertices.foreach_get("co", co)
    n = co.reshape(-1, 3)
    off = rng.uniform(0, 80, 3)
    p = n * (1.25 + 0.30 * (_fbm3(n + off, 1.1, 3) - 0.5))[:, None]
    cuts = [(v / np.linalg.norm(v), rng.uniform(0.58, 0.86)) for v in rng.normal(0, (1, 1, 0.55), (13, 3))]
    if top:
        cuts.append((np.array([rng.normal(0, 0.03), rng.normal(0, 0.03), 1.0]), 0.62))
    for q, d in cuts:  # each break is a plane, a little uneven and rounded where it meets the next
        k = p @ q - d - 0.05 * (_fbm3(p + off, 2.6, 4) - 0.5)
        soft = 0.035
        p = p - q * (soft * np.logaddexp(0, k / soft))[:, None]
    side = np.clip(1 - np.abs(n[:, 2]) * 1.2, 0, 1)  # bedding shows on the sides as ledges of different thickness
    bed = p[:, 2] * rng.uniform(2.2, 3.6) + 2.6 * _fbm3(p * np.array([1, 1, 2.2]) + off, 1.3, 4)
    ledge = np.abs((bed + 0.8 * _vn3(np.stack([bed * 0.7, bed * 0, bed * 0], -1))) % 1 - 0.5) * 2
    rad = p * np.array([1, 1, 0.25])
    rad /= np.linalg.norm(rad, axis=1, keepdims=True) + 1e-9
    p = p - rad * (side * 0.050 * np.clip(ledge - 0.72, 0, 1) / 0.28 * _sm(_fbm3(p + off + 31, 1.6, 3), 0.42, 0.66) * 1.5)[:, None]
    crack = np.abs(_fbm3(p + off + 9, 1.7, 4) - 0.5)
    rough = 0.050 * (_fbm3(p + off, 7, 5, 0.55) - 0.5) + 0.016 * (_fbm3(p + off, 34, 3) - 0.5) - 0.035 * np.clip(1 - crack / 0.012, 0, 1)
    if top:
        rough *= 1 - 0.55 * _sm(p[:, 2], 0.50, 0.60)
    p = p + n * rough[:, None]
    p = p * np.array(size) / 2 / np.array([0.86, 0.86, 0.62])
    p[:, 2] -= np.percentile(p[:, 2], 0.5)
    ob.data.vertices.foreach_set("co", p.ravel())
    ob.data.update()
    bpy.ops.object.shade_smooth()
    m = Mat("Weathered stone")
    v = m.coord()
    c0 = np.array(bm.srgb(base)[:3])
    big, mid, fine = m.noise(v, 14, 5, 0.6), m.noise(v, 85, 6, 0.65), m.noise(v, 900, 4, 0.7)
    col = m.mix(big, tuple(c0 * 0.62), tuple(np.clip(c0 * 1.18, 0, 1)))
    col = m.mix(m.f("MULTIPLY", m.remap(mid, 0.42, 0.66), 0.55), col, tuple(np.clip(c0 * np.array([1.45, 1.36, 1.20]), 0, 1)))
    col = m.mix(m.f("MULTIPLY", m.remap(fine, 0.60, 0.68), 0.6), col, tuple(c0 * 0.30))  # dark grains
    col = m.mix(m.f("MULTIPLY", m.remap(m.noise(m.coord((1, 1, 0.12)), 40, 4), 0.55, 0.72), 0.45), col, tuple(c0 * np.array([0.42, 0.38, 0.34])))  # rain runs
    up = m.xyz(m.n("NewGeometry").outputs["Normal"])[2]
    if lichen:
        spot = m.f("ADD", m.voronoi(v, 75), m.f("MULTIPLY", m.noise(v, 420, 6, 0.75), 1.3))
        where = m.f("MULTIPLY", m.remap(up, -0.1, 0.6), m.remap(m.noise(v, 17, 3), 0.55 - 0.20 * lichen, 0.66 - 0.20 * lichen))
        tone = m.ramp(m.noise(v, 21, 1), [(0.42, (0.42, 0.44, 0.36)), (0.58, (0.27, 0.29, 0.22)), (0.68, (0.36, 0.25, 0.07))])
        col = m.mix(m.f("MULTIPLY", m.f("MULTIPLY", m.remap(spot, 1.04, 0.92), where), 0.85), col, m.mix(m.remap(m.noise(v, 1500, 3), 0.42, 0.62), tone, tuple(c0 * 0.5)))
    pits = m.f("MULTIPLY", m.remap(m.voronoi(v, 330), 0.30, 0.12), m.remap(m.noise(v, 60, 2), 0.45, 0.65))
    col = m.mix(m.f("MULTIPLY", pits, 0.6), col, tuple(c0 * 0.30))
    h = m.f("SUBTRACT", m.f("ADD", m.f("ADD", m.f("MULTIPLY", mid, 0.6), m.f("MULTIPLY", fine, 0.30)), m.f("MULTIPLY", m.noise(v, 330, 5, 0.7), 0.75)), m.f("MULTIPLY", pits, 0.5))
    if moss:
        z = m.xyz(v)[2]
        low = m.f("ADD", m.remap(z, size[2] * 0.75, size[2] * 0.1, 0, 0.35), m.f("ADD", m.noise(v, 22, 6, 0.65), m.f("MULTIPLY", up, 0.10)))
        g = m.remap(low, 0.92 - 0.28 * moss, 0.98 - 0.28 * moss)
        fuzz = m.noise(v, 1300, 3)
        col = m.mix(g, col, m.mix(fuzz, (0.018, 0.028, 0.005), (0.11, 0.15, 0.022)))
        h = m.f("ADD", h, m.f("MULTIPLY", g, m.f("ADD", 0.8, fuzz)))
    ob.data.materials.clear()
    bm.assign(ob, m.done(m.bsdf(col, m.f("ADD", 0.72, m.f("MULTIPLY", mid, 0.2)), m.bump(h, 0.0030, 1.0), Specular_IOR_Level=0.25)))
    z = p[np.hypot(p[:, 0], p[:, 1]) < min(size[:2]) * 0.16, 2]
    return ob, float(np.percentile(z, 90))


# ------------------------------------------------------------------------------------------------ the meadow


def _blade(g, L, w, V, F, U, o, base):
    """One grass blade: a folded ribbon that bends under its own weight."""
    n = 9
    t = np.linspace(0, 1, n)[:, None]
    a, bend = g.uniform(0, 6.28), abs(g.normal(0.35, 0.35))
    d, side = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
    p = base + d * L * bend * t ** 2.2 + np.array([0, 0, 1]) * L * (t - 0.32 * bend * t ** 3)
    if g.random() < 0.16:  # snapped, the rest hanging
        k = g.uniform(0.45, 0.8)
        q = np.clip(t - k, 0, 1)
        p = p + (d * 0.55 + np.array([0, 0, -1.25])) * L * q
    p = p + side * L * g.normal(0, 0.05) * np.sin(t * 3.1)
    wd = w * np.clip(1.15 - t ** 2.5, 0.04, 1) * (0.55 + 0.9 * np.minimum(t * 3, 0.5))
    fold = d * wd * 0.35
    V.append(np.stack([p - side * wd + fold, p, p + side * wd + fold], 1).reshape(-1, 3))
    U.append(np.stack([np.tile([0, 0.5, 1], n), np.repeat(t[:, 0], 3)], -1))
    F.append(_quads(n, 3, o))
    return o + 3 * n


def _grass_mat(m, air, dry):
    v = m.xyz(m.n("UVMap").outputs[0])
    rnd = m.random()
    green = m.ramp(v[1], [(0, (0.030, 0.040, 0.010)), (0.35, (0.050, 0.115, 0.012)), (0.8, (0.105, 0.21, 0.022)), (1, (0.26, 0.27, 0.06))])
    straw = m.ramp(v[1], [(0, (0.10, 0.07, 0.025)), (0.6, (0.36, 0.27, 0.11)), (1, (0.50, 0.40, 0.19))])
    patch = m.noise(m.n("ObjectInfo").outputs["Location"], 3.0, 3)
    c = m.mix(m.remap(m.f("ADD", rnd, m.f("MULTIPLY", patch, 0.5)), 1.42 - dry, 1.47 - dry), green, straw)
    c = m.hsv(c, m.f("ADD", 0.485, m.f("MULTIPLY", rnd, 0.03)), 0.95, m.f("ADD", 0.72, m.f("MULTIPLY", rnd, 0.6)))
    stripe = m.f("MULTIPLY", m.f("ADD", m.f("COSINE", m.f("MULTIPLY", v[0], 44.0)), 1.0), 0.5)
    s = m.bsdf(m.mix(m.f("MULTIPLY", stripe, 0.22), c, (0.02, 0.05, 0.005)), 0.52, m.bump(stripe, 0.0001), Specular_IOR_Level=0.20)
    return m.done(air(m, m.thin(s, m.hsv(c, 0.49, 1.05, 2.0), 0.45)))


def _clover(seed, mat):
    """Three round leaflets on a thin stalk: the broad leaf that breaks up the blades."""
    g = np.random.default_rng(seed)
    h, R = g.uniform(0.022, 0.050), g.uniform(0.0065, 0.0105)
    t = np.linspace(0, 1, 7)
    lean = g.normal(0, 0.010, 2)
    top = np.array([lean[0], lean[1], h])
    v, f = _pipe(np.stack([lean[0] * t ** 2, lean[1] * t ** 2, h * t], -1), 0.0005, 5)
    V, F, U, o = [v], [f], [np.tile([0.5, 0.55], (len(v), 1))], len(v)
    for k in range(3):
        a, up = 2 * math.pi * k / 3 + g.normal(0, 0.12), g.uniform(-0.25, 0.45)
        u, q = np.linspace(0.02, 1, 8)[:, None], np.linspace(-1, 1, 7)[None]
        w = R * 0.62 * np.sin(np.pi * np.clip(u * 0.80 + 0.02, 0, 1)) ** 0.75
        x, y = R * (u - 0.10 * (1 - np.abs(q)) * u ** 6), w * q
        z = up * x + 0.30 * np.abs(y) + 0.0004 * np.sin(x * 900)
        V.append(np.stack([x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z * np.ones_like(y)], -1).reshape(-1, 3) + top)
        U.append(np.stack([0.5 + 0.5 * q * np.ones_like(u), 0.35 + 0.45 * u * np.ones_like(q)], -1).reshape(-1, 2))
        F.append(_quads(8, 7, o))
        o += 56
    return _mesh("Clover", np.concatenate(V), np.concatenate(F), np.concatenate(U), mat)


def _daisy(seed, petal, eye, stem):
    """A small wild flower on its stalk, petals each with their own droop. One mesh, three materials."""
    g = np.random.default_rng(seed)
    h, n = g.uniform(0.055, 0.13), int(g.integers(13, 20))
    t = np.linspace(0, 1, 14)
    lean, kink = g.normal(0, 0.030, 2), g.normal(0, 0.004, 2)
    pts = np.stack([lean[0] * t ** 2.4 + kink[0] * np.sin(t * 5), lean[1] * t ** 2.4 + kink[1] * np.sin(t * 5), h * t - 0.012 * np.hypot(*lean) / 0.03 * t ** 3], -1)
    v, f = _pipe(pts, 0.00085, 7)
    V, F, idx, o = [v], [f], [np.zeros(len(f), int)], len(v)
    R, face = g.uniform(0.008, 0.0125), _rot((g.normal(0, 0.55), g.normal(0, 0.55), 0))
    age = g.choice([-1.1, -0.45, 0.05, 0.25, 0.5, 0.95], p=[0.12, 0.13, 0.25, 0.25, 0.15, 0.10]) + g.normal(0, 0.08)  # bud, cup, flat, tired
    for k in range(n):
        if g.random() < 0.05:
            continue  # a petal lost
        a, dr, L = 2 * math.pi * k / n + g.normal(0, 0.09), g.normal(age, 0.24), R * g.uniform(0.80, 1.12)
        u, s = np.linspace(0, 1, 8)[:, None], np.linspace(-1, 1, 4)[None]
        w = R * 0.17 * np.sin(np.pi * np.clip(u * 0.86 + 0.10, 0, 1)) ** 0.6
        x, y = R * 0.22 + (L - R * 0.22) * u * np.ones_like(s), w * s
        z = -dr * R * u ** 2 + 0.06 * R * np.abs(s) * np.sin(u * 3.1)
        q = np.stack([x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z * np.ones_like(y)], -1).reshape(-1, 3)
        V.append(q @ face.T + pts[-1])
        F.append(_quads(8, 4, o))
        idx.append(np.ones(21, int))
        o += 32
    u, th = np.linspace(0, 1, 12)[:, None], np.linspace(0, 2 * np.pi, 28, endpoint=False)[None]
    r = R * 0.30 * np.sin(u * 1.5)
    bumps = 1 + 0.10 * np.sin(th * 14 + u * 40) * np.sin(u * 34)
    q = np.stack([r * np.cos(th) * bumps, r * np.sin(th) * bumps, R * 0.17 * np.cos(u * 1.5) * bumps + 0.0002], -1).reshape(-1, 3)
    V.append(q @ face.T + pts[-1])
    F.append(_quads(12, 28, o, wrap=True))
    idx.append(np.full(11 * 28, 2))
    me = _mesh("Wild flower", np.concatenate(V), np.concatenate(F), None, stem)
    me.materials.append(petal)
    me.materials.append(eye)
    me.polygons.foreach_set("material_index", np.concatenate(idx).astype(np.int32))
    return me


def meadow(clear=0.05, height=0.11, density=1.0, dry=0.24, flowers=170, petal="#f3efe4", eye="#d79a12", second="#e8c01c", haze=0.004, sun_el=22, sun_az=40,
           trees=60, tone=(0.40, 0.45, 0.48), seed=5):
    """Grass round the origin, seen along +Y from low down, trees far behind. height: of the tall blades (0.05 a lawn,
    0.11 a meadow; a small product wants a lower one). dry 0-1: share of straw. flowers: how many wild flowers, growing in
    patches; second: colour of the smaller kind among them.
    Use `stand` and `sun` as with `wood`. Returns the same dict."""
    rng = np.random.default_rng(seed)
    el, az = math.radians(sun_el), math.radians(sun_az)
    to_sun = np.array([math.cos(el) * math.sin(az), math.cos(el) * math.cos(az), math.sin(el)])

    def air(m, s):
        return _air(m, s, haze, to_sun, tone)

    def ground(x, y):
        return (0.03 * np.sin(x * 1.3 + 0.5) * np.cos(y * 1.1) - 0.014 + 0.02 * (fbm(x * 5 + 40, y * 5 + 40, 3) - 0.5)) * _sm(np.hypot(x, y), clear, clear + 0.15)
    m = Mat("Meadow soil")
    h = m.noise(m.coord(), 160, 8)
    soil = m.done(air(m, m.bsdf(m.ramp(h, [(0.3, (0.012, 0.010, 0.005)), (0.7, (0.050, 0.042, 0.020))]), 0.92, m.bump(h, 0.004), Specular_IOR_Level=0.05)))
    m = Mat("Far turf")
    v = m.coord()
    turf = m.done(air(m, m.bsdf(m.mix(m.noise(v, 1.4, 6), m.mix(m.noise(v, 30, 5), (0.045, 0.085, 0.012), (0.10, 0.165, 0.022)), (0.20, 0.19, 0.05)), 0.8, m.bump(m.noise(v, 40, 5), 0.05), Specular_IOR_Level=0.1)))
    grass = _grass_mat(Mat("Grass"), air, dry)
    m = Mat("Petal")
    c = bm.srgb(petal)
    c = m.mix(m.f("MULTIPLY", m.remap(m.noise(m.coord(), 210, 4), 0.52, 0.72), m.f("MULTIPLY", m.random(), 0.7)), c, tuple(q * f for q, f in zip(c, (0.62, 0.50, 0.32))))  # age spots
    pm = m.done(m.thin(m.bsdf(c, 0.55, Specular_IOR_Level=0.2), c, 0.40))
    m = Mat("Flower eye")
    em = m.done(m.bsdf(m.mix(m.voronoi(m.coord(), 2100), tuple(q * 1.15 for q in bm.srgb(eye)), tuple(q * 0.30 for q in bm.srgb(eye))), 0.85, m.bump(m.voronoi(m.coord(), 2100), 0.0005), Specular_IOR_Level=0.1))
    m = Mat("Stalk")
    st = m.done(m.thin(m.bsdf((0.09, 0.15, 0.03), 0.5), (0.18, 0.30, 0.06), 0.3))
    fl = Floor()
    fl.H = ground(fl.XX, fl.YY) + 0.004 * (fbm(fl.XX * 170 + 200, fl.YY * 170 + 200, 3) - 0.5)
    _put(_mesh("Near ground", np.stack([fl.XX, fl.YY, fl.H], -1), _quads(len(fl.gx), len(fl.gy)), None, soil), (0, 0, 0))
    e = np.concatenate([np.linspace(-90, -4, 30), np.linspace(-3.8, 3.8, 90), np.linspace(4, 90, 30)])
    X, Y = np.meshgrid(e, e, indexing="ij")
    _put(_mesh("Far ground", np.stack([X, Y, ground(X, Y) - 0.012], -1), _quads(150, 150), None, turf), (0, 0, 0))

    def clump(s, n, hgt, spread):
        g = np.random.default_rng(s)
        V, F, U, o = [], [], [], 0
        for _ in range(n):
            b = np.array([*g.normal(0, spread, 2), -0.003])
            o = _blade(g, hgt * g.uniform(0.45, 1.0) ** 0.8, (g.uniform(0.0006, 0.0011) if s % 3 else g.uniform(0.0016, 0.0032)), V, F, U, o, b)
        return _mesh(f"Grass clump {s}", np.concatenate(V), np.concatenate(F), np.concatenate(U), grass)
    tall, low = [clump(100 + s, 12, height, 0.009) for s in range(10)], [clump(200 + s, 22, height * 0.38, 0.013) for s in range(8)]
    many = _Scatter()
    thatch = _grass_mat(Mat("Thatch"), air, 1.7)
    dead = [clump(400 + s, 9, 0.07, 0.012) for s in range(5)]
    for me in dead:
        me.materials[0] = thatch
    leafy = [_clover(500 + s, grass) for s in range(8)]
    for _ in range(int(5200 * density)):  # last year's straw lying on the soil, and clover in patches
        y = -0.45 + 2.6 * rng.random() ** 1.6
        x = rng.uniform(-1, 1) * (0.45 + 0.5 * max(y, 0))
        if math.hypot(x, y) < clear + 0.012:
            continue
        if fbm(np.array(x * 9 + 20), np.array(y * 9 + 20), 3) > 0.53:
            many.add(leafy[rng.integers(8)], (x, y, float(ground(x, y))), (rng.normal(0, 0.2), rng.normal(0, 0.2), rng.uniform(0, 6.28)), rng.uniform(0.7, 1.3))
        elif rng.random() < 0.5:
            many.add(dead[rng.integers(5)], (x, y, float(ground(x, y)) + 0.004), (rng.normal(1.45, 0.12), 0, rng.uniform(0, 6.28)), rng.uniform(0.6, 1.2))
    for _ in range(int(30000 * density)):
        y = -0.50 + 7.5 * rng.random() ** 2.2
        x = rng.uniform(-1, 1) * (0.55 + 0.75 * max(y, 0))
        d = math.hypot(x, y)
        if d < clear * 1.05:
            continue
        # shorter where the product stands and between it and the lens; bare spots and thick ones elsewhere
        near = float(_sm(np.array(d), clear, clear + 0.16)) * (0.45 if y < 0 and abs(x) < 0.10 else 1.0)
        thick = float(fbm(np.array(x * 6 + 60), np.array(y * 6 + 60), 3))
        kind = low if rng.random() < 0.55 or near < 0.35 else tall
        if kind is tall and thick < 0.40:
            continue
        s = (0.45 + 0.55 * near) * rng.uniform(0.7, 1.15) * (1 + 0.10 * max(y, 0))
        many.add(kind[rng.integers(len(kind))], (x, y, float(ground(x, y))), (rng.normal(0, 0.12), rng.normal(0, 0.12), rng.uniform(0, 6.28)), s)
    if flowers:
        fs = [_daisy(300 + s, pm, em, st) for s in range(26)]
        m = Mat("Petal two")
        c2 = bm.srgb(second)
        pm2 = m.done(m.thin(m.bsdf(c2, 0.35, Specular_IOR_Level=0.35), c2, 0.35))
        buds = [_daisy(700 + s, pm2, pm2, st) for s in range(10)]
        # flowers seed themselves next to the parent: fields of one kind, a few strays, bare grass between
        spots = []
        for _ in range(max(3, flowers // 16)):
            y = 0.05 + 2.6 * rng.random() ** 1.4
            spots.append((rng.uniform(-1, 1) * (0.30 + 0.6 * y), y, rng.uniform(0.03, 0.10) * (1 + 0.5 * y), rng.pareto(1.6) + 0.4, rng.random() < 0.28))
        share = np.array([q[3] for q in spots])
        for _ in range(flowers):
            if rng.random() < 0.16:
                y = 0.02 + 2.6 * rng.random() ** 1.5
                x, kind2 = rng.uniform(-1, 1) * (0.25 + 0.6 * y), rng.random() < 0.3
            else:
                sx, sy, sd, _w, kind2 = spots[rng.choice(len(spots), p=share / share.sum())]
                x, y = rng.normal(sx, sd), rng.normal(sy, sd)
            if math.hypot(x, y) > clear + 0.035 and y > -0.12:
                pick, k = (buds, 0.62) if kind2 else (fs, 1.0)
                many.add(pick[rng.integers(len(pick))], (x, y, float(ground(x, y))), (0, 0, rng.uniform(0, 6.28)), k * rng.uniform(0.75, 1.25) * height / 0.11)
    m = Mat("Far trees")
    c = m.ramp(m.random(), [(0, (0.035, 0.075, 0.014)), (0.6, (0.085, 0.14, 0.022)), (1, (0.20, 0.20, 0.04))])
    bushes = [_bush(s, m.done(air(m, m.thin(m.bsdf(c, 0.5, Specular_IOR_Level=0.2), m.hsv(c, 0.5, 1, 1.9), 0.45))) if s == 0 else bpy.data.materials["Far trees"]) for s in range(5)]
    for _ in range(trees * 42):
        r, a = rng.uniform(8, 22), rng.uniform(-0.85, 0.85)
        if abs(a - az) < 0.30:
            continue
        many.add(bushes[rng.integers(5)], (r * math.sin(a), r * math.cos(a), rng.uniform(0.0, 1) ** 1.3 * (3.2 + 1.8 * math.sin(a * 9 + seed))), tuple(rng.uniform(0, 6.28, 3)), rng.uniform(0.40, 0.85))
    many.build(bm.collection("Scatter"))
    return {"floor": fl, "clear": clear, "sun": (sun_el, sun_az)}
