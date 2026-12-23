"""kit.room: furniture and the soft things of a lived-in room, at real size. The room itself: `kit.sets.boards_floor`, a
wall and a skirting from `props.block`, one `light.window(..., sun=)`.

    objs = room.lounge_chair("#82583a", "#d3c3a6")     room.rug(1.9, 1.35, (0, 0))     room.curtain(-1.3, -.4, .93)
"""
import math
import random

import bm
import bpy
from mathutils import Matrix, Vector, noise

from . import props, shade


def beam(name, p0, p1, w0, d0, w1=None, d1=None, r=0.012, mat=None, side=(1, 0, 0)):
    """One wooden member from p0 to p1: rounded rectangle section, tapering from w0 x d0 to w1 x d1, softened ends. mat
    must run along Z (`shade.wood(along="Z")`), so the grain follows every leg and rail. side: where its width points.
    Chairs, tables, shelves, frames: build them of these, never of one block."""
    p0, p1, side = Vector(p0), Vector(p1), Vector(side)
    w1, d1 = w1 or w0, d1 or d0
    L, rings = (p1 - p0).length, []
    for z, k in [(0, 0.86), (r * 0.3, 0.95), (r, 1.0)] + [(L * t, 1.0) for t in (0.25, 0.5, 0.75)] + [(L - r, 1.0), (L - r * 0.3, 0.95), (L, 0.86)]:
        t = z / L
        w, d = w0 + (w1 - w0) * t, d0 + (d1 - d0) * t
        sx, sy = 1 - (1 - k) * 0.1 / w, 1 - (1 - k) * 0.1 / d
        rings.append([(x * max(0.5, sx), y * max(0.5, sy), z) for x, y in props.outline(w, d, min(r, w * 0.45, d * 0.45), n=8)])
    ob = props.mesh(name, *props.loft(rings, cap=True), mat)
    zax = (p1 - p0).normalized()
    xax = (side - zax * side.dot(zax)).normalized()
    m = Matrix((xax, zax.cross(xax), zax)).transposed().to_4x4()
    m.translation = p0
    ob.matrix_world = m
    bm.smooth(ob, 40)
    return ob


def cushion(name="Cushion", w=0.60, d=0.60, t=0.15, mat=None, pipe=None, sag=0.02, puff=0.27, square=0.03, seed=0, n=120):
    """A filled cushion lying flat, its middle at the origin: two faces on a piped seam, creases running in from the seam, a
    sat-in hollow (sag). puff: .27 a firm seat, .36 a soft back, .5 a scatter cushion. mat: a `shade.weave` (UVs are
    in metres and unrolled round the sides). Returns [cushion, piping]; the piping follows the cushion."""
    mat = mat or shade.weave("Cushion linen", "#d3c3a6", threads=420, slub=0.55, sheen=0.35)

    def point(u, v, s):
        su, sv = math.sin(u * math.pi / 2), math.sin(v * math.pi / 2)
        x = su * w / 2 * (1 - 0.03 * (1 - sv * sv))
        y = sv * d / 2 * (1 - square * (1 - su * su) - 0.035 * su ** 8)
        e = max(0.0, (1 - abs(su) ** 5) * (1 - abs(sv) ** 5))
        rim, ang, q = max(abs(su), abs(sv)), math.atan2(sv, su), su * su + sv * sv
        near = rim ** 6 * (1 - rim ** 30)
        h = t / 2 * e ** puff
        h += (noise.noise((ang * 9 + seed, q * 1.5, s * 3.1)) * 0.016 + noise.noise((ang * 23 + seed * 3, q * 3, s * 1.7)) * 0.006) * near
        h += noise.noise((x * 7 + seed, y * 7, s * 2)) * 0.010 * e ** 0.5
        h += max(0.0, noise.noise((x * 4.5 + y * 9 + seed, y * 3 - x * 2, s * 5))) ** 2 * 0.012 * e
        h += 0.0016 * noise.noise((x * 34 + seed, y * 21, s * 4)) * e  # small slack in the cover
        if s > 0:
            h -= sag * math.exp(-((su * 1.6) ** 2 + ((sv + 0.1) * 1.8) ** 2))
        return (x, y, s * max(h, 0.0004))
    V, F, U = [], [], []
    for s in (1, -1):
        o = len(V)
        for j in range(n + 1):
            for i in range(n + 1):
                u, v = -1 + 2 * i / n, -1 + 2 * j / n
                p = point(u, v, s)
                su, sv, drop = math.sin(u * math.pi / 2), math.sin(v * math.pi / 2), t / 2 - abs(p[2])
                V.append(p)
                U.append((p[0] + math.copysign(drop * su ** 6, su) + (0 if s > 0 else 1), p[1] + math.copysign(drop * sv ** 6, sv)))
        for j in range(n):
            for i in range(n):
                a = o + j * (n + 1) + i
                q = (a, a + 1, a + n + 2, a + n + 1)
                F.append(q if s > 0 else q[::-1])
    ob = _uv(name, V, F, U, mat)
    k = 14
    ring = [(-1 + 2 * i / k, -1) for i in range(k)] + [(1, -1 + 2 * i / k) for i in range(k)] + [(1 - 2 * i / k, 1) for i in range(k)] + [(-1, 1 - 2 * i / k) for i in range(k)]
    p = bm.tube(name + " piping", [(*point(u, v, 1)[:2], 0) for u, v in ring], 0.0042, pipe or mat)
    p.data.splines[0].use_cyclic_u = True
    p.parent = ob
    return [ob, p]


def _uv(name, V, F, U, mat):
    ob = props.mesh(name, V, F, mat)
    lay = ob.data.uv_layers.new(name="UVMap")
    for q in ob.data.loops:
        lay.data[q.index].uv = U[q.vertex_index]
    return ob


def rug(w=1.9, d=1.35, at=(0, 0), mat=None, fringe=0.05, seed=0, turn=0.0):
    """A flat-woven wool rug: edges that wander a few millimetres, a slight lift here and there, a tasselled fringe on the
    two short ends (fringe = its length, 0 for none). Furniture stands 9 mm higher on it."""
    rng, n = random.Random(seed), 170
    mat = mat or shade.weave("Rug wool", "#cdc3ae", threads=105, slub=1.0, sheen=0.4)

    def spot(x, y):
        wob = lambda q, s: 0.007 * noise.noise((q * 2.2, s + seed, 0)) + 0.0015 * noise.noise((q * 19, s + seed, 3))  # noqa: E731
        X, Y = x * (1 + wob(y, 1) / (w / 2)), y * (1 + wob(x, 5) / (d / 2))
        e = min(1.0, min(w / 2 - abs(x), d / 2 - abs(y)) / 0.012)
        z = 0.001 + 0.008 * math.sqrt(max(e, 0)) + 0.0016 * noise.noise((x * 55, y * 55, 0)) + 0.003 * max(0, noise.noise((x * 1.7 + seed, y * 1.7, 9)))
        return X, Y, z
    V, F, U = [], [], []
    for j in range(n + 1):
        for i in range(n + 1):
            x, y = -w / 2 + w * i / n, -d / 2 + d * j / n
            V.append(spot(x, y))
            U.append((x, y))
    F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
    out = [_uv("Rug", V, F, U, mat)]
    if fringe:
        cu = bpy.data.curves.new("Rug fringe", "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 0.0011, 1
        for s in (-1, 1):
            y = -d / 2 + 0.004
            while y < d / 2 - 0.003:
                sway, L = rng.gauss(0, 0.010), fringe * rng.uniform(0.75, 1.1)
                for _k in range(4):  # four yarns knotted into one tassel
                    sp, oy, oe = cu.splines.new("POLY"), rng.uniform(-0.0025, 0.0025), rng.gauss(0, 0.004)
                    sp.points.add(5)
                    X, Y, _z = spot(s * w / 2, y)
                    for q in range(6):
                        t = q / 5
                        pinch = 1 - 0.8 * math.exp(-((t - 0.16) / 0.10) ** 2)
                        sp.points[q].co = (X + s * L * t, Y + oy * pinch + sway * t * t + oe * max(0, t - 0.2), 0.0035 * (1 - t) + 0.0013 + 0.0012 * abs(rng.gauss(0, 1)) * t, 1)
                y += rng.uniform(0.009, 0.013)
        f = bpy.data.objects.new("Rug fringe", cu)
        bpy.context.scene.collection.objects.link(f)
        cu.materials.append(shade.soft_touch("Fringe yarn", "#d8cfbb", 0.95))
        out.append(f)
    return props.place(out, (at[0], at[1], 0), turn)


def curtain(x0, x1, y, height=2.6, mat=None, folds=5.3, depth=0.045, seed=0):
    """A hanging linen curtain from x0 to x1 in front of the wall at y, pleated, loose towards the hem. Let the frame cut it."""
    n, m, V, F, U = 260, 70, [], [], []
    for j in range(m + 1):
        z = 0.006 + height * j / m
        for i in range(n + 1):
            t = i / n
            ph = t * folds * 2 * math.pi + 1.4 * noise.noise((t * 4, 0.3 + seed, 0))
            a = depth * (1 - 0.35 * j / m) + 0.008 * noise.noise((t * 9, z * 2, seed))
            V.append((x0 + (x1 - x0) * t + 0.012 * math.sin(2 * ph), y + a * math.sin(ph + 0.3 * noise.noise((t * 6, z * 1.5, 1 + seed))), z))
            U.append((t * (x1 - x0) * 1.8, z))
    F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)]
    return [_uv("Curtain", V, F, U, mat or shade.weave("Curtain linen", "#e3dccd", threads=260, slub=0.8))]


def picture(x, z, y, w=0.42, h=0.54, image=None, wood=None, mount="#e8e2d4", colours=("#a8603f", "#6d715c")):
    """A framed picture on the wall at y, its middle at (x, z), hanging a hair out of level. image: the user's own print or
    photo; without one, two paper shapes. Off to one side of the furniture, never centred over it."""
    wood, t = wood or shade.wood("Frame oak", "#82583a", along="Z", rough=0.45), 0.022
    e = 0.012
    out = [beam("Frame", (-w / 2 - e, 0, -h / 2 - e - t / 2), (-w / 2 - e, 0, h / 2 + e + t / 2), t, 0.028, r=0.002, mat=wood), beam("Frame", (w / 2 + e, 0, -h / 2 - e - t / 2), (w / 2 + e, 0, h / 2 + e + t / 2), t, 0.028, r=0.002, mat=wood),
           beam("Frame", (-w / 2, 0, h / 2 + e), (w / 2, 0, h / 2 + e), t, 0.027, r=0.002, mat=wood, side=(0, 0, 1)), beam("Frame", (-w / 2, 0, -h / 2 - e), (w / 2, 0, -h / 2 - e), t, 0.027, r=0.002, mat=wood, side=(0, 0, 1))]
    out.append(props.block("Mount", w, 0.006, h, 0.0005, 0.0005, shade.paper("Mount", mount), z=-h / 2))
    if image:
        P = [(-w * 0.36, -0.0036, -h * 0.38), (w * 0.36, -0.0036, -h * 0.38), (w * 0.36, -0.0036, h * 0.38), (-w * 0.36, -0.0036, h * 0.38)]
        out.append(_uv("Print", P, [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], bm.image_material("Print", color=image, uv=True)))
    else:
        R = w * 0.27
        for q, (col, pts) in enumerate(((colours[0], [(-R, -h * 0.30), (R, -h * 0.30)] + [(R * math.cos(math.pi * i / 40), -h * 0.02 + R * math.sin(math.pi * i / 40)) for i in range(41)]),
                                        (colours[1], [(w * 0.09 + w * 0.13 * math.cos(math.pi * i / 32), h * 0.20 + w * 0.13 * math.sin(math.pi * i / 32)) for i in range(64)]))):
            out.append(props.mesh("Print", [(px, -0.0036 - 0.0004 * q, pz) for px, pz in pts], [tuple(range(len(pts)))], shade.paper("Print " + col, col), smooth=False))
    return props.place(out, (x, y - 0.014, z), 0, tilt=("Y", 0.35))


def side_table(at=(0.7, 0.22), r=0.23, h=0.50, wood="#82583a"):
    """A round top on three splayed legs."""
    leg = shade.wood("Table leg oak", wood, dark=0.55, along="Z", rough=0.45, coat=0.1)
    z = h - 0.030
    top = props.revolve("Side table top", [(0, z), (r - 0.007, z), (r, z + 0.006), (r, h - 0.006), (r - 0.006, h), (0, h)], shade.wood("Table oak", wood, dark=0.55, along="X", rough=0.42, coat=0.1, heart=(0, 0.02, -0.16)))
    out = [top]
    for a in (100, 220, 340):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        out.append(beam("Table leg", (c * r * 0.87, s * r * 0.87, 0), (c * r * 0.56, s * r * 0.56, z + 0.005), 0.026, 0.026, 0.036, 0.036, mat=leg))
    return props.place(out, (at[0], at[1], 0))


def lounge_chair(wood="#82583a", cloth="#d3c3a6", seed=4, on_rug=True):
    """An open-armed lounge chair with loose cushions, 0.77 wide, facing -Y: posts, rails, slats, plugged arms. A model to
    start from: a client's own chair comes from their CAD or photos, or is built the same way from `beam` and `cushion`."""
    rng = random.Random(seed)
    W = [shade.wood(f"Chair wood {i}", wood, dark=0.55, along="Z", rough=0.43, coat=0.1, heart=(0.02 * i, 0.09 + 0.02 * i, 0)) for i in range(4)]
    out = []

    def b(name, *a, **k):
        out.append(beam(name, *a, mat=rng.choice(W), **k))
    for s in (-1, 1):
        x = s * 0.345
        b("Front leg", (x, -0.335, 0), (x, -0.315, 0.545), 0.040, 0.044, 0.046, 0.060)
        b("Back leg", (x, 0.400, 0), (x, 0.285, 0.545), 0.040, 0.046, 0.046, 0.062)
        b("Arm", (x, -0.385, 0.556), (x, 0.350, 0.548), 0.082, 0.030, 0.070, 0.030, r=0.014)
        b("Side rail", (x, -0.320, 0.245), (x, 0.330, 0.215), 0.028, 0.070)
        b("Back post", (s * 0.305, 0.215, 0.235), (s * 0.305, 0.405, 0.790), 0.032, 0.052, 0.032, 0.036)
        for y, z in ((-0.318, 0.5703), (0.288, 0.5637)):  # the plug that hides the screw, its grain across the arm's
            p = props.revolve("Arm plug", [(0, 0.0007), (0.0060, 0.0006), (0.0068, 0), (0.0068, -0.003), (0, -0.003)], shade.wood("Plug", wood, dark=0.75, along="X", rough=0.5), 40)
            p.location = (x, y, z)
            out.append(p)
    up = {"side": (0, 0, 1)}
    b("Front rail", (-0.34, -0.318, 0.245), (0.34, -0.318, 0.245), 0.065, 0.028, **up)
    b("Rear rail", (-0.34, 0.305, 0.225), (0.34, 0.305, 0.225), 0.065, 0.028, **up)
    b("Crest rail", (-0.33, 0.405, 0.770), (0.33, 0.405, 0.770), 0.070, 0.030, **up)
    for i in range(5):
        b("Slat", (-0.22 + 0.11 * i, 0.235, 0.24), (-0.22 + 0.11 * i, 0.400, 0.745), 0.044, 0.014, r=0.005)
    for i in range(6):
        b("Seat slat", (-0.335, -0.25 + 0.098 * i, 0.262), (0.335, -0.25 + 0.098 * i, 0.262), 0.055, 0.014, r=0.005, side=(0, 1, 0))
    c = shade.weave("Cushion linen", cloth, threads=420, slub=0.55, sheen=0.35)
    seat, back = cushion("Seat cushion", 0.635, 0.610, 0.155, c, sag=0.024, seed=1.7 + seed), cushion("Back cushion", 0.600, 0.485, 0.185, c, sag=0.030, puff=0.36, square=0.02, seed=8.3 + seed)
    seat[0].location, seat[0].rotation_euler.x = (0.004, -0.048, 0.336), math.radians(-2.5)
    back[0].location, back[0].rotation_euler = (-0.008, 0.240, 0.622), (math.radians(90 - 18), math.radians(1.2), 0)
    out += seat + back
    if on_rug:
        for o in out:
            if not o.parent:
                o.location.z += 0.0068  # the legs press into the pile
    bpy.context.view_layer.update()
    return out
