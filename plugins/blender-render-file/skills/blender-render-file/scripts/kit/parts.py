"""kit.parts: how a device or a case is put together when no builder fits: moulded shells, cut wells, round bars,
inlays on curved faces, hinged lids. `earbuds` is the worked example.

    base = parts.shell("Base", .074, .056, [(z, inset), ...], mat)      # rings from the foot up
    parts.cut(base, cutter)                                             # a well, a slot; the cutter is removed
    parts.inlay(body, "Vent", at, .0026, .0052, 12, mat)                # a thin oval that follows the surface
    parts.pad(body, "Button", at, .006, .008, out=(0, -1, 0), lift=.0015, mat=rubber)   # a grip, a key, a lamp on any side
    parts.tufts("Bristles", roots, (0, -1, 0), .010, mat)               # a brush: nylon, hair, a broom
    parts.buzz(head, 30, 90, amp=.0008)                                 # a motor that runs
    parts.sawn("Side", [(x, z, corner radius), ...], .054, beech, holes=[(x, z, r)])   # a toy, a bracket, a stand
    parts.roll(everything, wheels, .019, lambda t: -.2 * (1 - t) ** 2, 1, 48)           # it drives, the wheels turn right
    lid = parts.hinge(lid_objects, at=(0, .028, .02)); parts.swing(lid, 7, 37, -112)
"""
import math

import bm
import bpy
import numpy as np
from mathutils import Vector

from . import props, shade


def shell(name, w, d, rings, mat=None, r=0.0, power=2.9, n=20):
    """A moulded body: the outline w x d (a superellipse, or corners of radius r with power=None), repeated at each
    (height, inset). Corners come from a few rings close together: see `dome`."""
    ob = props.mesh(name, *props.loft([[(x, y, z) for x, y in props.outline(w - 2 * i, d - 2 * i, r, n, power=power)] for z, i in rings]), mat)
    bm.smooth(ob, 40)
    return ob


def dome(z0, z1, r, up=True, steps=14):
    """Rings for a wall that rounds over: straight from z0, then a radius r into z1 (up) or out of z0 (up=False)."""
    a = [math.pi / 2 * i / steps for i in range(steps + 1)]
    if up:
        return [(z0, 0.0)] + [(z1 - r + r * math.sin(t), r * (1 - math.cos(t))) for t in a]
    return [(z0 + r * (1 - math.cos(t)), r * (1 - math.sin(t))) for t in a] + [(z1, 0.0)]


def cut(ob, cutter, op="DIFFERENCE", keep=False):
    """Cut one solid with another. The cut faces take the cutter's material."""
    m = ob.modifiers.new("Cut", "BOOLEAN")
    m.object, m.operation, m.solver = cutter, op, "EXACT"
    if any(cutter.data.materials):
        m.material_mode = "TRANSFER"  # the default matches slot numbers, so a cut would take the paint of the outside
    bm.apply_modifiers(ob)
    if not keep:
        bpy.data.objects.remove(cutter)
    return ob


def ball(name, loc, r, turn=0.0, mat=None, sub=5):
    """An ellipsoid with radii r = (x, y, z), turned `turn` degrees round Z."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1)
    o = bpy.context.active_object
    o.name, o.scale, o.location, o.rotation_euler.z = name, r, loc, math.radians(turn)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bpy.ops.object.shade_smooth()
    if mat:
        bm.assign(o, mat)
    return o


def bar(name, a, b, ra, rb=None, mat=None, steps=48):
    """A round-ended bar from a to b, tapering from ra to rb: stems, pens, handles, legs."""
    a, b, rb = Vector(a), Vector(b), ra if rb is None else rb
    d = b - a
    q = [math.pi / 2 * i / 10 for i in range(11)]
    prof = [(ra * math.sin(t), -ra * math.cos(t)) for t in q] + [(rb * math.cos(t), d.length + rb * math.sin(t)) for t in q]
    prof[0], prof[-1] = (0, -ra), (0, d.length + rb)
    o = props.revolve(name, prof, mat, steps, sharp=80)
    o.rotation_euler, o.location = d.to_track_quat("Z", "Y").to_euler(), a
    return o


def inlay(body, name, at, rx, ry, turn=0.0, mat=None, lift=0.00012, n=40, m=8):
    """A thin oval (a vent, a sensor, a badge) draped on the top of `body` round the point `at`, `lift` proud of it."""
    bpy.context.view_layer.update()
    ev = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    M, inv = body.matrix_world, body.matrix_world.inverted()
    c, s, V, F = math.cos(math.radians(turn)), math.sin(math.radians(turn)), [], []
    for j in range(m + 1):
        for i in range(n):
            a = 2 * math.pi * i / n
            x, y = rx * j / m * math.cos(a), ry * j / m * math.sin(a)
            p = Vector((at[0] + c * x - s * y, at[1] + s * x + c * y, at[2] + 0.1))
            hit, loc, _n, _i = ev.ray_cast(inv @ p, inv.to_3x3() @ Vector((0, 0, -1)))
            V.append((p.x, p.y, ((M @ loc).z if hit else at[2]) + (lift if j < m else -0.0001)))
    for j in range(m):
        for i in range(n):
            F.append((j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n))
    return props.mesh(name, V, F, mat)


def pad(body, name, at, rx, ry, out=(0, -1, 0), up=(0, 0, 1), mat=None, lift=0.0006, edge=0.0005, power=2.5, n=96, m=24):
    """A soft-edged pad on any side of `body`: a rubber grip, a button, a lamp, a badge. at: a point near the surface; out: the way that side faces; rx, ry: half width and half height; lift: how proud it stands; edge: width of its rounded border; power 2 oval, 4 squarish."""
    bpy.context.view_layer.update()
    ev = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    M, inv = body.matrix_world, body.matrix_world.inverted()
    o = Vector(out).normalized()
    side = Vector(up).cross(o).normalized()
    top = o.cross(side)
    V, F, last = [], [], Vector(at)
    for j in range(m + 1):
        k = j / m
        fall = min(1.0, (1 - k) * min(rx, ry) / edge)
        rise = lift * math.sin(fall * math.pi / 2) - 0.00012 * (1 - fall)
        for i in range(n):
            a = 2 * math.pi * i / n
            u, v = (math.copysign(abs(q) ** (2 / power), q) * s * k for q, s in ((math.cos(a), rx), (math.sin(a), ry)))
            p = Vector(at) + side * u + top * v + o * 0.1
            hit, loc, nor, _i = ev.ray_cast(inv @ p, (inv.to_3x3() @ -o).normalized())
            if hit:
                last = M @ loc
                V.append(last + (inv.transposed().to_3x3() @ nor).normalized() * rise)
            else:
                V.append(p - o * (p - last).dot(o))
    for j in range(m):
        for i in range(n):
            F.append((j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n))
    return props.mesh(name, V, F, mat)


def tufts(name, roots, direction, length, mat, per=46, r=0.00075, thick=0.000085, splay=0.10, dome=0.0, seed=0):
    """Bristles in tufts, one per point in `roots`, as hair: a toothbrush (length .010), a make-up brush (one root, per=4000, r=.006, thick=.00004, splay=.5), a broom. length: metres, or a list with one for each root; they bow a little and no two end level. dome: how much shorter the outer hairs are (.35 for a powder brush)."""
    from .textile import strands
    rng = np.random.default_rng(seed)
    d = np.array(Vector(direction).normalized())
    s = np.array(Vector(direction).normalized().orthogonal().normalized())
    t = np.cross(d, s)
    R = np.repeat(np.asarray([tuple(p) for p in roots], float), per, 0)
    L = np.repeat(np.broadcast_to(np.asarray(length, float), (len(roots),)), per)[:, None] * rng.uniform(0.975, 1.012, (len(R), 1))
    q, a = np.sqrt(rng.random(len(R)))[:, None], rng.uniform(0, 2 * math.pi, len(R))[:, None]
    off = (np.cos(a) * s + np.sin(a) * t) * q
    lean = np.repeat(rng.normal(0, 0.018, (len(roots), 2)), per, 0) + rng.normal(0, 0.012, (len(R), 2))
    L = L * (1 - dome * q ** 2)
    pts = []
    for k in np.linspace(0, 1, 6):
        pts.append(R + off * r + d * L * k + (off * splay * q + lean[:, :1] * s + lean[:, 1:] * t) * L * k ** 1.8)
    return strands(name, np.stack(pts, 1), thick, mat)


def buzz(ob, f0, f1, amp=0.0008, axis=(1, 0, 0), period=0.87, soft=3.0):
    """A running motor: `ob` (an object, or an empty holding the moving part) shakes along `axis` between two frames, keyed inside each frame so the shutter smears it. Needs motion blur on. In slow motion use a period of 3 or more frames."""
    p, d = ob.location.copy(), Vector(axis).normalized()
    ob.keyframe_insert("location", frame=f0)
    for i in range(int((f1 - f0) * 5) + 1):
        f = f0 + i / 5
        e = max(0.0, min(1.0, (f - f0) / soft, (f1 - f) / soft))
        ob.location = p + d * amp * e * math.sin(2 * math.pi * (f - f0) / period)
        ob.keyframe_insert("location", frame=f)
    ob.location = p


def hinge(objs, at, name="Hinge"):
    """Hang parts on a pivot at `at`: turn the returned empty to open them."""
    piv = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(piv)
    piv.location = at
    bpy.context.view_layer.update()
    for o in objs:
        if o.parent not in objs:
            bm.parent(o, piv)
    return piv


def sawn(name, outline, width, mat, edge=0.003, holes=(), inside=None, k=10):
    """A side profile sawn out of a board: outline = [(x, z, corner radius), ...] counter-clockwise, `width` along Y,
    centred on y = 0; holes = [(x, z, radius)] drilled right through; every edge sanded round by `edge`. inside: the
    material of the hole walls (bare wood under paint). Toys, brackets, stands, small furniture, board shapes."""
    P, n = [], len(outline)
    for i in range(n):
        p, a, b = Vector(outline[i][:2]), Vector(outline[i - 1][:2]), Vector(outline[(i + 1) % n][:2])
        r = max(1e-5, outline[i][2] if len(outline[i]) > 2 else 0)
        u, v = (a - p).normalized(), (b - p).normalized()
        ang = u.angle(v)
        if ang > math.pi - 1e-3:
            P.append(tuple(p))
            continue
        c = p + (u + v).normalized() * (r / math.sin(ang / 2))
        q0, q1 = p + u * (r / math.tan(ang / 2)) - c, p + v * (r / math.tan(ang / 2)) - c
        a0 = math.atan2(q0.y, q0.x)
        da = (math.atan2(q1.y, q1.x) - a0 + math.pi) % (2 * math.pi) - math.pi
        P += [(c.x + r * math.cos(a0 + da * j / k), c.y + r * math.sin(a0 + da * j / k)) for j in range(k + 1)]
    m = len(P)
    V = [(x, -width / 2, z) for x, z in P] + [(x, width / 2, z) for x, z in P]
    F = [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(i, i + m, (i + 1) % m + m, (i + 1) % m) for i in range(m)]
    ob = props.mesh(name, V, F, mat, smooth=False)
    for x, z, r in holes:
        W = [(x + r * math.cos(2 * math.pi * i / 72), y, z + r * math.sin(2 * math.pi * i / 72)) for y in (-width, width) for i in range(72)]
        G = [tuple(range(72)), tuple(range(143, 71, -1))] + [(i, i + 72, (i + 1) % 72 + 72, (i + 1) % 72) for i in range(72)]
        cut(ob, props.mesh("Drill", W, G, inside or mat, smooth=False))
    d = ob.modifiers.new("Sand", "BEVEL")
    d.width, d.segments, d.limit_method, d.angle_limit, d.use_clamp_overlap = edge, 5, "ANGLE", math.radians(35), True
    d.material = 0  # the sanded edge keeps the outside's paint all the way round, instead of a dotted line of both
    bpy.context.view_layer.update()
    bm.apply_modifiers(ob)
    bm.smooth(ob, 40)
    return ob


def roll(objs, wheels, r, path, start, frames, name="Rolling", boards=0.0, jolt=0.0006):
    """Drive a wheeled thing along +X: path(t) gives its x for t from 0 to 1, and the wheels (axle along Y, origin on
    the axle) turn by exactly the distance covered, so they never slide. For a film with cuts call it once per shot
    with the pivot it returned as objs, then bm.cuts(shots, end, movers=[pivot] + wheels).
    boards: the spacing of floor joints it crosses (a joint at every multiple of it in x); each axle then drops into
    the joint by `jolt` metres and climbs out, which is what gives a toy or a cart its weight. 0 on a smooth floor."""
    piv = objs if not isinstance(objs, (list, tuple)) else None
    if piv is None:
        piv = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(piv)
        bpy.context.view_layer.update()
        for o in objs:
            if o.parent is None:
                o.parent = piv
    bpy.context.view_layer.update()
    ax = [(piv.matrix_world.inverted() @ w.matrix_world.translation).x for w in wheels]
    ax = (min(ax), max(ax)) if ax else (0.0, 0.0)
    z0 = piv["rest_z"] = piv.get("rest_z", piv.location.z)

    def dip(x):  # how far an axle at x sinks into the nearest joint
        u = abs((x + boards / 2) % boards - boards / 2) if boards else 1.0
        return -jolt * math.exp(-((u / (0.35 * r)) ** 2)) if boards else 0.0
    for i in range(frames):
        x = path(i / max(1, frames - 1))
        piv.location.x = x
        piv.keyframe_insert("location", index=0, frame=start + i)
        if boards:
            a, b = dip(x + ax[0]), dip(x + ax[1])
            tilt = math.atan2(a - b, ax[1] - ax[0]) if ax[1] - ax[0] > 1e-6 else 0.0
            piv.location.z = z0 + a + ax[0] * tilt
            piv.rotation_euler.y = tilt
            piv.keyframe_insert("location", index=2, frame=start + i)
            piv.keyframe_insert("rotation_euler", index=1, frame=start + i)
        for w in wheels:
            w.rotation_mode = "XYZ"
            w.rotation_euler.y = x / r
            w.keyframe_insert("rotation_euler", index=1, frame=start + i)
    for o in [piv] + list(wheels):
        for fc in bm.fcurves(o):
            for q in fc.keyframe_points:
                q.interpolation = "LINEAR"
    return piv


def swing(piv, f0, f1, deg, axis="X", settle=2.6):
    """Open a lid from f0 to f1: slow start, fast middle, a small bounce against its stop. deg may be negative."""
    ax, s = "XYZ".index(axis), 1 if deg > 0 else -1
    base = piv.rotation_euler[ax]
    for f in range(f0, f1 + 31):
        t = min(1.0, (f - f0) / (f1 - f0))
        a, back = abs(deg) * t ** 3 * (t * (t * 6 - 15) + 10), max(0, f - f1)
        a -= settle * abs(math.sin(back * 0.55)) * math.exp(-back / 6.0) if back else 0
        piv.rotation_euler[ax] = base + math.radians(s * a)
        piv.keyframe_insert("rotation_euler", index=ax, frame=f)
    return piv


def light_up(mat, f, strength=4.0):
    """An indicator that blinks on (any Principled material; the lamp itself can be a `pad`) at frame f and stays."""
    e = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"]
    for at, v in ((1, 0), (f, 0), (f + 3, 1), (f + 6, 0.3), (f + 10, 1)):
        e.default_value = v * strength
        e.keyframe_insert("default_value", frame=at)


def earbuds(brand="NAME", body="#dedad2", bud="#e4e0d8", open=112.0, w=0.074, d=0.056, font=None):
    """Stem earbuds in their charging case, lid open by `open` degrees. Foot at the origin, front towards -Y.
    Returns {'objs', 'lid' (the hinge, for swing), 'led' (the material, for light_up), 'buds'}."""
    HB, HL = 0.0205, 0.0115
    b = bm.srgb(body)
    case = shade.soft_touch("Case satin", body, 0.36)
    tray = shade.soft_touch("Tray", tuple(x * 0.90 for x in b), 0.46)
    well = shade.soft_touch("Well", tuple(x * 0.36 for x in b), 0.42)
    glossy = shade.gloss("Bud gloss", bud, 0.09, peel=0.15)
    m = shade.Mat("Vent mesh")
    hole = m.remap(m.voronoi(m.coord(), 2300, rand=0.25), 0.30, 0.46)
    mesh = m.done(m.bsdf(m.mix(hole, (0.004, 0.004, 0.004), (0.11, 0.105, 0.10)), 0.34, m.bump(hole, 0.00012, 1.0), Metallic=0.6))
    chrome, dark = shade.metal("Chrome", (0.72, 0.71, 0.69), 0.17), shade.soft_touch("Seam", "#3a3936", 0.5)
    base = shell("Case base", w, d, dome(0.0002, HB - 0.0009, 0.0095, up=False) + [(HB - 0.0003, 0.00025), (HB, 0.0009)], case)
    deck = shell("Deck", w, d, [(HB - 0.002, 0.0024), (HB + 0.00018, 0.0024), (HB + 0.0004, 0.0027)], tray)

    def solid(side, grow=0.0):
        head, end = Vector((side * 0.0170, 0.0075, HB - 0.0012)), Vector((side * 0.0125, -0.0175, HB - 0.0011))
        g = grow
        return [ball("Bud head", head, (0.0100 + g, 0.0108 + g, 0.0068 + g), side * 14),
                bar("Bud stem", head + Vector((-side * 0.0012, -0.003, -0.0004)), end, 0.0043 + g, 0.0034 + g),
                ball("Bud neck", head + Vector((-side * 0.0055, 0.0015, -0.001)), (0.0062 + g, 0.0056 + g, 0.0052 + g), side * 17)], head, end
    out, buds = [], []
    for side in (-1, 1):
        c = props.fuse(solid(side, 0.00055)[0], 0.0005, 2)
        bm.assign(c, well)
        cut(base, c, keep=True)
        cut(deck, c)
        p, head, end = solid(side)
        o = props.fuse(p, 0.00028, 14)
        o.data.materials.clear()
        bm.assign(o, glossy)
        buds.append(o)
        at = head + Vector((side * 0.0028, 0.0022, 0))
        out += [o, inlay(o, "Vent rim", at, 0.0031, 0.0058, side * -34, chrome), inlay(o, "Vent", at, 0.0026, 0.0052, side * -34, mesh, 0.00026),
                inlay(o, "Mic", end + Vector((side * 0.0011, 0.0068, 0)), 0.0009, 0.0016, side * -10, mesh)]
        ax = (end - head).normalized()
        cap = props.revolve("Stem cap", [(0.0035, -0.0010), (0.00354, 0.0022), (0.0032, 0.0031), (0.0022, 0.0035), (0, 0.0036)], chrome, 64)
        cap.rotation_euler, cap.location = ax.to_track_quat("Z", "Y").to_euler(), end
        out += [cap, bar("Stem line", end - ax * 0.0018, end - ax * 0.0014, 0.00349, None, dark)]
    m = shade.Mat("Indicator")
    led = m.done(m.bsdf((0.22, 0.23, 0.21), 0.15, Emission_Color=(0.35, 1.0, 0.45, 1), Emission_Strength=3.0))
    out += [base, deck, ball("Indicator", (0, -d / 2 + 0.00012, HB * 0.6), (0.00085, 0.00035, 0.00085), 0, led, 3),
            ball("Indicator ring", (0, -d / 2 + 0.00025, HB * 0.6), (0.00125, 0.00038, 0.00125), 0, dark, 3)]
    for x0, x1, mt in ((-0.0170, -0.0092, case), (-0.0088, 0.0088, chrome), (0.0092, 0.0170, case)):
        k = props.revolve("Knuckle", [(0, x0), (0.0017, x0), (0.0020, x0 + 0.0003), (0.0020, x1 - 0.0003), (0.0017, x1), (0, x1)], mt, 64)
        k.rotation_euler.y, k.location = math.pi / 2, (0, d / 2 - 0.0002, HB + 0.0001)
        out.append(k)
    z0 = HB + 0.00045  # the lid is built closed, then hung on the hinge
    lid = shell("Lid", w, d, [(z0, 0.0009), (z0 + 0.0003, 0.00025)] + dome(z0 + 0.0009, z0 + HL, 0.0085), case)
    cut(lid, shell("Lid hollow", w, d, [(z0 - 0.002, 0.0030), (z0 + 0.0030, 0.0030), (z0 + 0.0042, 0.0042), (z0 + 0.0048, 0.0062)], well))
    ink, k = shade.ink("Case ink", "#56524c", 0.55), {"font": font} if font else {}
    lids = [lid, shell("Lid liner", w, d, [(z0 + 0.0040, 0.0064), (z0 + 0.0049, 0.0064)], tray),
            props.text(brand, 0.0092, ink, (0, 0, z0 + 0.00393), rot=(180, 0, 0), spacing=1.35, **k),
            props.text(brand, 0.0092, ink, (0, 0, z0 + HL + 0.00022), rot=(0, 0, 0), spacing=1.35, **k)]
    piv = hinge(lids, (0, d / 2 - 0.0004, HB), "Lid hinge")
    piv.rotation_euler.x = math.radians(-open)
    bpy.context.view_layer.update()
    return {"objs": out + lids, "lid": piv, "led": led, "buds": buds}
