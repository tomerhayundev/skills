"""kit.snow: a winter field for a product: wind-shaped snow that glows inside and glints, a pressed hollow round what stands in it,
crumbs of crust, firs far behind.

    z = snow.field(clear=.045)                    # height of the snow at the origin; stand the product at z - .012
    snow.crumbs(40, r0=.05); snow.firs(26)
    bm.world_colour((.42, .56, .80), .9); bm.sun(14, 300, 9, .9, 3900)   # low, warm, from the side and behind
"""
import math

import bm
import bpy
import numpy as np
from mathutils import Vector

from . import props, sets, shade


def material(name="Snow", glint=1.0):
    """Snow: white that light travels through (blue goes furthest, so hollows turn blue), a grain of crystals, and here and there a crystal face that throws the sun back."""
    m = shade.Mat(name)
    v = m.coord()
    grain = m.f("ADD", m.noise(v, 900, 4), m.f("MULTIPLY", m.noise(v, 3200, 3), 0.6))
    body = m.bsdf(m.mix(m.noise(v, 14, 4), (0.86, 0.90, 0.94), (0.93, 0.95, 0.97)), 0.62, m.bump(grain, 0.0010, 1.0), Subsurface_Weight=0.9, Subsurface_Radius=(0.45, 0.70, 1.0), Subsurface_Scale=0.0045, Specular_IOR_Level=0.25)
    cell = m.n("TexVoronoi", feature="F1")
    cell.inputs["Scale"].default_value = 1500
    m.L.new(v, cell.inputs["Vector"])
    geo, sub, sc, add, nor = m.n("NewGeometry"), m.n("VectorMath", operation="SUBTRACT"), m.n("VectorMath", operation="SCALE"), m.n("VectorMath", operation="ADD"), m.n("VectorMath", operation="NORMALIZE")
    m.L.new(cell.outputs["Color"], sub.inputs[0])
    sub.inputs[1].default_value = (0.5, 0.5, 0.5)
    m.L.new(sub.outputs[0], sc.inputs[0])
    sc.inputs["Scale"].default_value = 1.5
    m.L.new(geo.outputs["Normal"], add.inputs[0])
    m.L.new(sc.outputs[0], add.inputs[1])
    m.L.new(add.outputs[0], nor.inputs[0])
    face = m.n("BsdfGlossy")
    face.inputs["Roughness"].default_value = 0.12
    m.L.new(nor.outputs[0], face.inputs["Normal"])
    few = m.f("MULTIPLY", m.remap(m.noise(v, 760, 1), 0.66, 0.70), 0.55 * glint)
    x = m.n("MixShader")
    m.L.new(few, x.inputs[0])
    m.L.new(body, x.inputs[1])
    m.L.new(face.outputs[0], x.inputs[2])
    return m.done(x.outputs[0])


def field(clear=0.045, at=(0, 0), drift=1.0, seed=0, mat=None, reach=60.0, rim=0.010):
    """The snow, 1 mm fine at the product and coarse far away. clear: radius pressed flat where the product stands, with the crust pushed up round it. Returns the height at `at`; sink the product about 12 mm into it."""
    n, a = 1000, 0.13
    u = np.linspace(-1, 1, n) * math.asinh(reach / a)
    X, Y = np.meshgrid(a * np.sinh(u) + at[0], a * np.sinh(u) + at[1])
    D = np.hypot(X - at[0], Y - at[1])

    def raw(x, y):
        c, s = math.cos(0.5), math.sin(0.5)  # the wind: ripples longer across it than along it
        p, q = x * c + y * s, -x * s + y * c
        big = (sets.fbm(x * 0.8, y * 0.8, 3, seed) - 0.5) * 0.16
        rip = (sets.fbm(p * 2.6, q * 7.5, 4, seed + 7, 0.42) - 0.5) * 0.050
        return (big + rip) * drift
    far = np.clip((D - 3) / 30, 0, 1)
    Z = raw(X, Y) * (1 - far * 0.4) + far * (sets.fbm(X * 0.06, Y * 0.06, 4, seed + 3) - 0.35) * 5.0
    fine = np.exp(-(D / 0.9) ** 2)
    Z += fine * ((sets.fbm(X * 45, Y * 45, 4, seed + 11, 0.6) - 0.5) * 0.0075 + (sets.fbm(X * 190, Y * 190, 3, seed + 12, 0.7) - 0.5) * 0.0042)
    z0 = float(raw(np.array([[at[0]]]), np.array([[at[1]]]))[0, 0])
    if clear:
        A = np.arctan2(Y - at[1], X - at[0])
        wob = 1 + 0.16 * (sets.fbm(np.cos(A) * 1.6 + 5, np.sin(A) * 1.6 + 5, 3, seed + 21) - 0.5)
        k = D / (clear * wob)
        flat = np.clip((1.25 - k) / 0.35, 0, 1)
        flat = flat * flat * (3 - 2 * flat)
        lip = np.exp(-((k - 1.38) / 0.24) ** 2) * rim * (0.35 + 1.3 * sets.fbm(X * 38, Y * 38, 3, seed + 22, 0.6))
        Z = Z * (1 - flat) + (z0 - 0.010 + (Z - raw(X, Y)) * 0.6) * flat + lip
        z0 -= 0.010
    me = bpy.data.meshes.new("Snow")
    i = np.arange((n - 1) * n).reshape(n - 1, n)[:, :-1].ravel()
    f = np.stack([i, i + 1, i + n + 1, i + n], 1)
    me.vertices.add(n * n)
    me.vertices.foreach_set("co", np.stack([X, Y, Z], -1).astype(np.float32).ravel())
    me.loops.add(f.size)
    me.loops.foreach_set("vertex_index", f.ravel().astype(np.int32))
    me.polygons.add(len(f))
    me.polygons.foreach_set("loop_start", np.arange(0, f.size, 4, dtype=np.int32))
    me.update(calc_edges=True)
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    ob = bpy.data.objects.new("Snow", me)
    bpy.context.scene.collection.objects.link(ob)
    bm.assign(ob, mat or material())
    return z0


def _floor(x, y):
    dg = bpy.context.evaluated_depsgraph_get()
    hit, p, *_ = bpy.data.objects["Snow"].evaluated_get(dg).ray_cast(Vector((x, y, 50)), Vector((0, 0, -1)))
    return p.z if hit else 0.0


def crumbs(n=40, r0=0.05, r1=0.22, size=(0.0010, 0.0062), at=(0, 0), seed=0, keep=None):
    """Broken crust lying about, most of it close to the product and most of it small. keep: an angle in degrees to leave clear (-90 is the camera's side)."""
    bpy.context.view_layer.update()
    rng, mat, out = np.random.default_rng(seed), bpy.data.materials.get("Snow") or material(), []
    for i in range(n):
        s = size[0] * (size[1] / size[0]) ** (rng.random() ** 2.0)
        d, a = r0 + (r1 - r0) * rng.random() ** 1.8, rng.uniform(0, 2 * math.pi)
        if keep is not None and abs((math.degrees(a) - keep + 180) % 360 - 180) < 30:
            continue
        x, y = at[0] + d * math.cos(a), at[1] + d * math.sin(a)
        o = props.rock("Crumb", (s * 2, s * rng.uniform(1.2, 1.9), s * rng.uniform(0.9, 1.5)), int(rng.integers(1e6)), mat, 0.55, sub=4)
        o.location, o.rotation_euler = (x, y, _floor(x, y) + s * 0.35), rng.uniform(-0.6, 0.6, 3)
        out.append(o)
    return out


def dusting(target, n=900, size=(0.0002, 0.0009), seed=0, level=0.55):
    """Snow that settled on the product: grains on every face of `target` (one mesh) that looks up more than `level`, thicker where it is flat."""
    bpy.context.view_layer.update()
    rng = np.random.default_rng(seed)
    me = bpy.data.meshes.new_from_object(target.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    M = target.matrix_world
    me.calc_loop_triangles()
    T = np.array([[tuple(M @ me.vertices[i].co) for i in t.vertices] for t in me.loop_triangles])
    N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    area = np.linalg.norm(N, axis=1) / 2
    up = N[:, 2] / np.maximum(area * 2, 1e-12)
    C = T.mean(1)
    size_ = max(1e-6, float(np.ptp(C, axis=0).max()))
    q = C / size_ * 9 + seed * 3.7
    patch = np.clip((sets.fbm(q[:, 0] + q[:, 2], q[:, 1] - q[:, 2], 3, seed) - 0.46) / 0.12, 0, 1)  # in patches: a tidy band reads as a stencil
    w = area * np.clip((up - level) / (1 - level), 0, 1) * (0.03 + patch)
    bpy.data.meshes.remove(me)
    if w.sum() <= 0:
        return None
    k = rng.choice(len(T), n, p=w / w.sum())
    a, b = rng.random(n), rng.random(n)
    a, b = np.where(a + b > 1, 1 - a, a), np.where(a + b > 1, 1 - b, b)
    P = T[k, 0] + (T[k, 1] - T[k, 0]) * a[:, None] + (T[k, 2] - T[k, 0]) * b[:, None]
    V, F = [], []
    for p in P:
        s = size[0] * (size[1] / size[0]) ** (rng.random() ** 1.6)
        B = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float) * rng.uniform(0.5, 1.1, (6, 1)) * s
        c = len(V)
        V += [tuple(q + p + (0, 0, s * 0.4)) for q in B]
        F += [(c + i, c + j, c + l) for i, j, l in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5))]
    return props.mesh("Dusting", V, F, bpy.data.materials.get("Snow") or material(), smooth=False)


def _fir(seed, mat):
    rng, V, F = np.random.default_rng(seed), [], []

    def quad(p, d, side, w0, w1):
        c = len(V)
        V.extend([tuple(p - side * w0), tuple(p + side * w0), tuple(p + d + side * w1), tuple(p + d - side * w1)])
        F.append((c, c + 1, c + 2, c + 3))
    for k in range(4):
        a = k * math.pi / 4
        quad(np.zeros(3), np.array((0, 0, 1.0)), np.array((math.cos(a), math.sin(a), 0)), 0.014, 0.002)
    for lv in range(34):
        t = lv / 33
        L = 0.24 * (1 - t) ** 0.85 + 0.012
        for k in range(11):
            a = rng.uniform(0, 2 * math.pi)
            d = np.array((math.cos(a), math.sin(a), -0.42 + 0.55 * t)) * L * rng.uniform(0.65, 1.12)
            side = np.array((-math.sin(a), math.cos(a), 0))
            p = np.array((0, 0, 0.10 + 0.885 * t + rng.uniform(-0.01, 0.01)))
            for j in range(6):  # twigs along the bough, hanging
                q = p + d * (0.18 + 0.16 * j)
                for sg in (-1, 1):
                    e = d * 0.22 + side * sg * L * 0.26 * (1 - j / 8) + np.array((0, 0, -0.05 * L))
                    quad(q, e, np.cross(e, (0, 0, 1)) / (np.linalg.norm(e) + 1e-9), 0.012 * (1 - t * 0.6), 0.003)
    me = props.mesh("Fir", V, F, mat, smooth=False)
    return me


def firs(n=24, near=9.0, far=34.0, width=16.0, height=(3.0, 7.5), seed=0, load=0.55):
    """A line of firs behind the field, snow on their boughs (load 0-1). They are made to be out of focus: f/4 to f/8 at 85 mm with the product under a metre away."""
    m = shade.Mat("Fir")
    geo = m.n("NewGeometry")
    sep = m.n("SeparateXYZ")
    m.L.new(geo.outputs["Normal"], sep.inputs[0])
    white = m.f("MULTIPLY", m.remap(m.f("ABSOLUTE", sep.outputs[2]), 0.45, 0.85), m.remap(m.noise(m.coord(), 30, 3), 0.60 - 0.35 * load, 0.70 - 0.25 * load))
    mat = m.done(m.bsdf(m.mix(white, (0.018, 0.034, 0.024), (0.74, 0.80, 0.88)), 0.8))
    rng = np.random.default_rng(seed)
    bank = [_fir(seed + k, mat) for k in range(4)]
    bpy.context.view_layer.update()
    out = []
    for i in range(n):
        y = near + (far - near) * rng.random()
        x = rng.uniform(-1, 1) * width * (0.35 + 0.65 * y / far)
        o = bpy.data.objects.new("Fir", bank[i % 4].data)
        bpy.context.scene.collection.objects.link(o)
        s = rng.uniform(*height)
        o.scale, o.location, o.rotation_euler = (s, s, s), (x, y, _floor(x, y) - 0.15), (0, 0, rng.uniform(0, 6.28))
        out.append(o)
    for b in bank:
        bpy.data.objects.remove(b)
    return out


def fall(start, end, n=420, box=(0.9, 2.6, 0.75), at=(0, 0.45), speed=0.30, size=(0.0007, 0.0020), wind=(0.10, 0.0), cam=None, seed=0):
    """Falling snow for a clip: ragged flakes drifting down through a box (wide, deep, high) round `at`, each with its own sway and turn. speed: metres a second (real flakes do .8 to 1.2; .3 is the slow motion that product films use). cam: keeps flakes out of the lens. Few and slow is calm; more than 900 is a storm."""
    sc, rng, mat = bpy.context.scene, np.random.default_rng(seed), bpy.data.materials.get("Snow") or material()
    bank = []
    for k in range(5):
        V, F = [], []
        for _ in range(7):
            c, s = rng.normal(0, 0.45, 3), rng.uniform(0.35, 0.7)
            b = len(V)
            V += [tuple(c + np.array(q) * s * rng.uniform(0.6, 1.2)) for q in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
            F += [(b + i, b + j, b + m) for i, j, m in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5))]
        bank.append(props.mesh("Flake", V, F, mat, smooth=False))
    fps, out = sc.render.fps, []
    for i in range(n):
        o = bpy.data.objects.new("Flake", bank[i % 5].data)
        sc.collection.objects.link(o)
        s = size[0] * (size[1] / size[0]) ** rng.random()
        o.scale = (s, s, s)
        x0, y0, h0 = at[0] + rng.uniform(-0.5, 0.5) * box[0], at[1] + rng.uniform(-0.5, 0.5) * box[1], rng.random() * box[2]
        x0 *= 1 + max(0, y0) * 0.6
        v, ph, sw, tw = speed * rng.uniform(0.75, 1.25), rng.uniform(0, 6.28), rng.uniform(0.004, 0.016), rng.uniform(1.2, 2.6)
        r0, spin, last = rng.uniform(0, 6.28, 3), rng.normal(0, 1.6, 3), None
        for f in range(start - 1, end + 2):
            t = (f - start) / fps
            z = (h0 - v * t) % box[2]
            wrap = last is not None and z > last
            last = z
            p = Vector((x0 + wind[0] * t + sw * math.sin(tw * t * 2 + ph), y0 + wind[1] * t + sw * math.cos(tw * t * 1.7 + ph), z - 0.02))
            hide = wrap or bool(cam and (p - cam.matrix_world.translation).length < 0.30)
            o.location, o.rotation_euler, o.hide_render = p, r0 + spin * t, hide
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)
            o.keyframe_insert("hide_render", frame=f)
        out.append(o)
    for b in bank:
        bpy.data.objects.remove(b)
    return out
