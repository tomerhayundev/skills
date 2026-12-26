"""kit.props: products and set dressing in code, at real size, with the small parts real things have.

Every builder returns (objects, info) or an object; its base stands on z = 0 at the origin. Move a whole product with
`place(objs, (x, y, z), turn)`. Products are stand-ins for tests and for generic props: a client's product always
comes from the client's own file.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bm  # noqa: E402
import bmesh  # noqa: E402
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector, noise as mnoise  # noqa: E402

from . import shade  # noqa: E402


def mesh(name, verts, faces, mat=None, smooth=True, uv=None):
    """An object from points and faces, linked to the scene; uv: one (u, v) per point."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.update()
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if uv is not None:
        lay = me.uv_layers.new(name="UVMap")
        for lp, d in zip(me.loops, lay.data):
            d.uv = uv[lp.vertex_index]
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if mat:
        bm.assign(ob, mat)
    return ob


def place(objs, loc=(0, 0, 0), turn=0.0, tilt=None, rest=False):
    """Move, turn (degrees round Z) and optionally tilt (axis, degrees) a whole product about its own origin."""
    m = Matrix.Translation(loc) @ Matrix.Rotation(math.radians(turn), 4, "Z")
    if tilt:
        m = m @ Matrix.Rotation(math.radians(tilt[1]), 4, tilt[0])
    bpy.context.view_layer.update()
    for o in objs:
        if o.parent not in objs:
            o.matrix_world = m @ o.matrix_world
    bpy.context.view_layer.update()
    if rest:
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        low = 1e9
        for o in objs:
            if o.type == "MESH":
                e = o.evaluated_get(dg)
                me = e.to_mesh()
                co = np.empty(len(me.vertices) * 3, np.float32)
                me.vertices.foreach_get("co", co)
                M = np.array(o.matrix_world)
                low = min(low, float((co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])[:, 2].min()))
                e.to_mesh_clear()
        for o in objs:
            if o.parent not in objs:
                o.location.z += loc[2] - low
    return objs


def keep(path, build, key=""):
    """Build once, reuse on every later run: `keep("cache/chair.blend", lambda: room.lounge_chair(...), key="oak 3")` returns the same list
    of objects from the file next time. Worth it when set-up takes over ten seconds. Change key when the settings change."""
    path = os.path.abspath(path)
    if os.path.exists(path):
        with bpy.data.libraries.load(path) as (had, got):
            got.objects = [n for n in had.objects]
        out = sorted((o for o in got.objects if "keep" in o), key=lambda o: o["keep"])
        if out and out[0].get("keep_key", "") == str(key):
            for o in got.objects:
                bpy.context.scene.collection.objects.link(o)
            bpy.context.view_layer.update()
            return out
        for o in got.objects:
            bpy.data.objects.remove(o)
    out = list(build())
    for i, o in enumerate(out):
        o["keep"], o["keep_key"] = i, str(key)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.data.libraries.write(path, set(out))
    return out


def model(aid, height, loc=(0, 0, 0), turn=0.0):
    """A CC0 model from the local library as dressing, at its real height in metres. Returns its meshes."""
    man = shade.library("model", aid)
    if not man:
        raise FileNotFoundError(f"{aid} is not in the library: python fetch_asset.py get {aid}")
    root, ms = bm.import_model(man["files"]["gltf"], height=height)
    root.location, root.rotation_euler.z = loc, math.radians(turn)
    for mt in {s.material for o in ms for s in o.material_slots if s.material}:  # leaf cards on a black JPG: no alpha came along
        al = next((n.inputs["Alpha"] for n in mt.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        low = mt.name.lower()
        if al and any(k in low for k in ("leaves", "leaf", "foliage", "branch", "petal")):
            tex = next((n for n in mt.node_tree.nodes if n.type == "TEX_IMAGE" and n.outputs["Color"].links and any(q.to_socket.name == "Base Color" or "diff" in (n.image.name if n.image else "") for q in n.outputs["Color"].links)), None)
            if tex and tex.image and tex.image.filepath.lower().endswith((".jpg", ".jpeg")):
                N, L = mt.node_tree.nodes, mt.node_tree.links
                sep, gt = N.new("ShaderNodeSeparateColor"), N.new("ShaderNodeMath")
                L.new(tex.outputs["Color"], sep.inputs[0])
                gt.operation, gt.inputs[1].default_value = "GREATER_THAN", 0.012
                L.new(sep.outputs[1], gt.inputs[0])
                L.new(gt.outputs[0], al)
    return ms


def outline(w, d, r, n=10, power=None):
    """A rounded rectangle (or a superellipse with `power`) as points, anticlockwise."""
    if power:
        out = []
        for i in range(n * 8):
            a = 2 * math.pi * i / (n * 8)
            c, s = math.cos(a), math.sin(a)
            out.append((math.copysign(abs(c) ** (2 / power), c) * w / 2, math.copysign(abs(s) ** (2 / power), s) * d / 2))
        return out
    r = min(r, w / 2 - 1e-6, d / 2 - 1e-6)
    out = []
    for cx, cy, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def loft(rings, cap=True, flip=False):
    """Vertices and faces through equal-length rings of 3D points."""
    n = len(rings[0])
    vs = [p for r in rings for p in r]
    fs = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(rings) - 1) for i in range(n)]
    if cap:
        fs += [tuple(reversed(range(n))), tuple((len(rings) - 1) * n + i for i in range(n))]
    if flip:
        fs = [tuple(reversed(f)) for f in fs]
    return vs, fs


def slab(w, d, h, r=0.004, edge=0.0015, z=0.0, n=10, seg=6, power=None):
    """Rings of a rounded box with a soft edge top and bottom: the honest shape of a cap, a block, a phone, a book."""
    e = min(edge, h / 2 - 1e-6)
    rings = []
    for zz, sgn in ((z, 1), (z + h, -1)):
        steps = range(seg + 1) if sgn == 1 else range(seg, -1, -1)
        for i in steps:
            a = math.pi / 2 * i / seg
            inset = e * (1 - math.sin(a))
            zc = zz + sgn * e * (1 - math.cos(a))
            rings.append([(x, y, zc) for x, y in outline(w - 2 * inset, d - 2 * inset, max(r - inset, 1e-5), n, power)])
    return rings


def block(name, w, d, h, r=0.002, edge=0.0015, mat=None, z=0.0, power=None):
    """A box with rounded corners (r, seen from above) and softened edges: width X, depth Y, height Z, standing on z, centred on
    x/y. Slabs, walls, shelves, boxes. Returns the object: move it with `.location`."""
    ob = mesh(name, *loft(slab(w, d, h, r, edge, z, power=power)), mat)
    bm.smooth(ob, 40)
    return ob


def lathe(name, profile, mat=None, steps=160, subdiv=2):
    """Turn a profile [(r, z), ...] smoothly round Z. The curve passes near the points; for exact walls and crisp
    corners (bottles) use revolve."""
    ob = bm.lathe(name, profile, steps=steps, subdiv=subdiv, mat=mat)
    return ob


def revolve(name, profile, mat=None, steps=160, sharp=50):
    """Turn a profile exactly as given; corners over `sharp` degrees stay crisp. For glass: outer wall up, inner wall
    down, in one list."""
    n = len(profile)
    V = [(r * math.cos(a), r * math.sin(a), z) for a in (2 * math.pi * i / steps for i in range(steps)) for r, z in profile]
    F = [(s * n + i, (s + 1) % steps * n + i, (s + 1) % steps * n + i + 1, s * n + i + 1) for s in range(steps) for i in range(n - 1)]
    ob = mesh(name, V, F, mat)
    b = bmesh.new()
    b.from_mesh(ob.data)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(ob.data)
    b.free()
    bm.smooth(ob, sharp)
    return ob


def rounded(pts, k=6):
    """The same profile with a smooth curve through its points: for shoulders and domes, where few points show facets."""
    q = [Vector(p) for p in pts]
    q = [2 * q[0] - q[1]] + q + [2 * q[-1] - q[-2]]
    out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1 : i + 3]
        for j in range(k):
            t = j / k
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out + [tuple(pts[-1])]


def label(r, z0, z1, arc=0.108, image=None, lines=(), paper="#eadbb6", ink="#2a2c1c", cx=0.0, hand=1.0):
    """A paper label glued on a round body: a real sheet with an edge, fibres and a little cockle, that ends before
    the back. arc: its width in metres along the wall. image: the client's artwork (its shape = arc x height), or
    lines: [(text, size in metres, z from the label's foot), ...]. Returns [paper, ink...], the front at -Y.
    hand 0-1: how far it is from a machine's work: a third of a degree out of true, glue waves, edges rubbed pale."""
    m = shade.Mat("Label paper")
    fib, cock = m.noise(m.coord((1, 1, 0.5)), 1500, 5, 0.65), m.noise(m.coord((1, 1, 0.35)), 55, 3)
    if image:
        t = m.n("TexImage", extension="EXTEND")
        t.image = bpy.data.images.load(os.path.abspath(image))
        m.L.new(m.n("UVMap").outputs[0], t.inputs[0])
        col = t.outputs[0]
    else:
        b = bm.srgb(paper)
        col = m.mix(fib, tuple(x * 0.84 for x in b), tuple(min(1, x * 1.06) for x in b))
        col = m.mix(m.remap(m.noise(m.coord((1, 1, 0.25)), 2600, 2), 0.70, 0.76, 0, 0.35), col, tuple(x * 0.55 for x in b))  # stray fibres
    uv = m.n("SeparateXYZ")  # handling: the rim of the sheet is rubbed, one faint thumb of oil lies near a corner
    m.L.new(m.n("UVMap").outputs[0], uv.inputs[0])
    rim = m.f("MINIMUM", m.f("MULTIPLY", m.f("MINIMUM", uv.outputs[0], m.f("SUBTRACT", 1.0, uv.outputs[0])), arc), m.f("MULTIPLY", m.f("MINIMUM", uv.outputs[1], m.f("SUBTRACT", 1.0, uv.outputs[1])), z1 - z0))
    rub = m.f("MULTIPLY", m.remap(m.f("ADD", rim, m.f("MULTIPLY", m.noise(m.coord(), 700, 4, 0.7), 0.0016)), 0.0016, 0.0006), 0.5 * hand)
    col = m.mix(rub, col, (0.86, 0.82, 0.74))
    tone = m.remap(m.noise(m.coord(), 24, 4), 0.35, 0.70, 0, 0.10 * hand)
    col = m.mix(tone, col, (0.30, 0.22, 0.12))
    mt = m.done(m.bsdf(col, m.f("SUBTRACT", 0.74, m.f("MULTIPLY", tone, 1.5)), m.bump(m.f("ADD", m.f("MULTIPLY", fib, 0.25), cock), 0.00050, 0.9), Specular_IOR_Level=0.3))
    nu, nv, rr, slope = 120, 30, r + 0.00016, math.radians(0.35) * hand
    at = [((i / nu - 0.5) * arc / r + cx, i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]
    def off(u, q):  # long shallow glue waves, and ends that lift a hair
        return 0.00010 * (1 + mnoise.noise((u * 5, q * 2.2, r * 90))) + 0.00016 * hand * max(0, mnoise.noise((u * 11 + 3, q * 6, r * 40))) + 0.00022 * max(0, abs(u - 0.5) * 2 - 0.93) / 0.07
    V = [((rr + off(u, q)) * math.sin(a), -(rr + off(u, q)) * math.cos(a), z0 + (z1 - z0) * q + slope * (u - 0.5) * arc) for a, u, q in at]
    F = [(k, k + 1, k + nu + 2, k + nu + 1) for j in range(nv) for k in range(j * (nu + 1), j * (nu + 1) + nu)]
    sheet = mesh("Label", V, F, mt, uv=[(u, q) for _a, u, q in at])
    so = sheet.modifiers.new("Paper", "SOLIDIFY")
    so.thickness, so.offset = 0.00014, 1
    bm.smooth(sheet, 40)  # a cut edge, not a rolled one
    bm.apply_modifiers(sheet)  # the print lies on the paper, so the paper needs its thickness first
    im = shade.ink("Ink", ink, 0.55)
    return [sheet] + stick([text(t, s, im, (0, 0, z0 + z), wrap_r=rr + 0.0008, spacing=1.12) for t, s, z in lines], sheet)  # start outside the sheet, or stick finds its inner skin


def bottle(tint="#2c6b2a", density=250, oil="#a9ad18", oil_density=40, label_image=None, brand="NAME", lines=None, r=0.0322, h=0.280):
    """A wine or oil bottle: thick moulded glass, liquid to the neck, cork, paper label. Real size (r .032, h .28)."""
    kr, kh = r / 0.0322, h / 0.280
    k = lambda pts: [(a * kr, b * kh) for a, b in pts]
    outer = [(0, 0.0085), (0.012, 0.0078), (0.022, 0.0030), (0.0262, 0.0002), (0.0292, 0.0004), (0.0312, 0.0022), (0.0322, 0.0068), (0.0322, 0.012), (0.0322, 0.090), (0.0322, 0.158), (0.0319, 0.166), (0.0305, 0.175), (0.0272, 0.1845), (0.0222, 0.193), (0.0176, 0.201), (0.0150, 0.210), (0.0141, 0.222), (0.0136, 0.244), (0.0136, 0.2475), (0.0152, 0.2487), (0.0154, 0.2535), (0.0140, 0.2548), (0.0146, 0.2565), (0.0150, 0.2625), (0.0143, 0.2645), (0.0105, 0.2647)]
    inner = [(0.0098, 0.2640), (0.0096, 0.244), (0.0102, 0.222), (0.0112, 0.210), (0.0138, 0.201), (0.0185, 0.193), (0.0236, 0.1845), (0.0270, 0.175), (0.0286, 0.166), (0.0290, 0.158), (0.0292, 0.090), (0.0290, 0.018), (0.0270, 0.0125), (0.020, 0.0115), (0.010, 0.0135), (0, 0.0145)]
    glass = revolve("Bottle", k(outer + inner), shade.glass("Bottle glass", tint, density, smears=0.025, wave=0.6))
    for v in glass.data.vertices:  # the two halves of the mould meet in a fine ridge, a little to the side of the label
        q = math.hypot(v.co.x, v.co.y)
        if q > 0.0125 * kr and v.co.z < 0.243 * kh:
            a = math.atan2(v.co.x, -v.co.y)
            g = max(math.exp(-((a - 1.16) / 0.022) ** 2), math.exp(-((a - 1.16 + math.pi) / 0.022) ** 2)) * 0.00016
            v.co.x, v.co.y = v.co.x * (1 + g / q), v.co.y * (1 + g / q)
    e = 0.00015
    fill = [(0, inner[-1][1] - e)] + [(a + e, b - (e if b < 0.015 else 0)) for a, b in inner[::-1][1:-3]] + [(0.0103 + e, 0.2185), (0.0098, 0.2180), (0.008, 0.2175), (0, 0.2175)]
    liq = revolve("Liquid", k(fill), shade.liquid("Liquid", oil, oil_density, 1.47), sharp=35)
    ck = revolve("Cork", k([(0, 0.250), (0.0096, 0.250), (0.0098, 0.2644), (0.0103, 0.2662), (0.0107, 0.2690), (0.01085, 0.2735), (0.0106, 0.2752), (0.0098, 0.2761), (0, 0.2763)]), shade.cork("Cork"), 96, 40)
    lines = lines or [(brand, 0.0150, 0.044 * kh), ("extra virgin olive oil", 0.0046, 0.029 * kh), ("500 ml", 0.0036, 0.010 * kh)]
    return [glass, liq, ck] + label(r, 0.042 * kh, 0.137 * kh, 0.108 * kr, label_image, () if label_image else lines)


def olive(s=1.0, seed=0, base=None):
    """One olive lying on its side, its foot at the origin: uneven, dimpled, freckled, with a stem scar and a dull
    bloom. s: 1 = 23 mm long."""
    rng = random.Random(seed)
    base = base or rng.choice(["#565f1e", "#6c6a24", "#3a1e2b", "#4a5520", "#5f5a2c"])
    m, b = shade.Mat("Olive skin"), bm.srgb(base)
    v = m.coord(loc=(seed * 0.37, seed * 0.11, 0))
    z = m.xyz(m.coord())[2]
    c = m.mix(m.noise(v, 90, 5, 0.6), tuple(x * 0.45 for x in b), tuple(min(1, x * 1.35) for x in b))
    c = m.mix(m.remap(m.noise(v, 45, 2), 0.55, 0.75, 0, 0.6), c, (b[0] * 1.5, b[1] * 0.9, b[2] * 0.9))  # ripening on one cheek
    c = m.mix(m.remap(m.voronoi(v, 620), 0.17, 0.08, 0, 0.75), c, tuple(min(1, x * 2.2 + 0.05) for x in b))
    scar = m.remap(z, 0.0102 * s, 0.0110 * s)
    c = m.mix(scar, c, bm.srgb("#4a3420"))
    bloom = m.remap(m.noise(v, 110, 4), 0.42, 0.68, 0, 0.30)
    c = m.mix(bloom, c, (0.42, 0.45, 0.40))
    bruise = m.remap(m.noise(v, 85, 3, 0.5, 0.6), 0.66, 0.72, 0, 0.8 * rng.random())
    c = m.mix(bruise, c, (0.10, 0.055, 0.025))
    h = m.f("SUBTRACT", m.noise(v, 260, 3, 0.6), m.f("MULTIPLY", m.remap(m.voronoi(v, 620), 0.2, 0.0), 0.5))
    mt = m.done(m.bsdf(c, m.f("ADD", 0.30, m.f("ADD", m.f("MULTIPLY", m.noise(v, 160, 3), 0.25), m.f("MULTIPLY", bloom, 1.6))), m.bump(h, 0.00045, 0.8), Subsurface_Weight=0.15, Subsurface_Scale=0.002))
    n, fat, lean = 28, rng.uniform(0.84, 1.12), rng.uniform(-0.13, 0.13)
    prof = [(math.sin(math.pi * i / n) ** 0.94 * 0.0082 * s * fat * (1 + (0.05 + lean) * math.cos(math.pi * i / n)), -math.cos(math.pi * i / n) * 0.0115 * s) for i in range(n + 1)]
    prof[0], prof[-1] = (0, prof[0][1]), (0, prof[-1][1] - 0.0009 * s)  # the stem's dimple
    ob = revolve("Olive", prof, mt, 48, sharp=70)
    ph = rng.uniform(0, 6)
    for p in ob.data.vertices:
        a = math.atan2(p.co.y, p.co.x)
        k = 1 + 0.030 * math.sin(2 * a + ph) + 0.018 * math.sin(3 * a + p.co.z * 260 + ph)
        p.co.x, p.co.y = p.co.x * k + 0.0006 * s * math.cos(p.co.z * 120 + ph), p.co.y * k
    ob.rotation_euler = (math.radians(90 + rng.uniform(-8, 8)), 0, rng.uniform(0, 6.28))
    bpy.context.view_layer.update()
    ob.location.z = -min((ob.matrix_world @ p.co).z for p in ob.data.vertices)
    return [ob]


def beans(n=14, area=(-0.08, 0.08, -0.08, -0.03), seed=0, base="#4a2a18", avoid=()):
    """Roasted coffee beans, loose and in twos: domed back, flat face with its crooked crease, every one different.
    area: x0, x1, y0, y1. avoid: [(x, y, radius)]."""
    rng, out, at = random.Random(seed), [], []
    m, b = shade.Mat("Roasted bean"), bm.srgb(base)
    v = m.coord()
    c = m.mix(m.noise(v, 300, 5, 0.65), _k(b, 0.55), _k(b, 1.5))
    c = m.mix(m.f("MULTIPLY", m.random(), 0.9), c, _k(b, 0.28))
    p = m.xyz(m.coord())
    skin = m.f("MULTIPLY", m.remap(m.f("ABSOLUTE", p[1]), 0.00055, 0.00025), m.remap(p[2], -0.0001, -0.0004))
    c = m.mix(m.f("MULTIPLY", skin, m.remap(m.noise(v, 500, 3), 0.35, 0.6)), c, bm.srgb("#a9815a"))  # silverskin left in the crease
    mt = m.done(m.bsdf(c, m.f("ADD", 0.30, m.f("MULTIPLY", m.noise(v, 240, 3), 0.3)), m.bump(m.noise(v, 900, 4, 0.7), 0.0003, 0.8), Specular_IOR_Level=0.45))
    for i in range(n * 30):
        if len(out) == n:
            break
        x, y = rng.uniform(area[0], area[1]), rng.uniform(area[2], area[3])
        if at and rng.random() < 0.35:  # they roll into company
            q, a = rng.choice(at), rng.uniform(0, 6.28)
            x, y = q[0] + 0.0095 * math.cos(a), q[1] + 0.0095 * math.sin(a)
        if any(math.hypot(x - p, y - q) < 0.0085 for p, q in at) or any(math.hypot(x - p, y - q) < r for p, q, r in avoid):
            continue
        at.append((x, y))
        L, W, H, wob = rng.uniform(0.0040, 0.0068), rng.uniform(0.0030, 0.0047), rng.uniform(0.0022, 0.0036), rng.uniform(-0.6, 0.6)
        V, F, a, c2 = [], [], 72, 36
        for j in range(c2 + 1):
            th = math.pi * j / c2
            for k in range(a):
                ph = 2 * math.pi * k / a
                px, py, pz = math.cos(th), math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph)
                z = H * pz if pz >= 0 else 0.42 * H * pz * abs(pz) ** 0.3
                if pz < 0:  # the crease
                    z += 0.95 * H * math.exp(-(((py - 0.12 * math.sin(px * 2.6 + wob)) / 0.17) ** 2)) * max(0, 1 - px * px) ** 0.4 * abs(pz)
                k2 = 1 + 0.04 * mnoise.noise((px * 1.5 + i, py * 1.5, pz * 1.5))
                V.append((L * px * k2, W * py * (1 - 0.08 * px) * k2, z * k2))
        F = [(j * a + k, j * a + (k + 1) % a, (j + 1) * a + (k + 1) % a, (j + 1) * a + k) for j in range(c2) for k in range(a)]
        ob = mesh("Bean", V, F, mt)
        up = rng.random() < 0.85
        ob.rotation_euler = (math.radians((180 if up else 0) + rng.uniform(-14, 14)), math.radians(rng.uniform(-8, 8)), rng.uniform(0, 6.28))
        ob.location = (x, y, 0)
        bpy.context.view_layer.update()
        ob.location.z = -min((ob.matrix_world @ p.co).z for p in ob.data.vertices)
        out.append(ob)
    return out


def _gusset_bag(w, h, d, seal, seed, pressure, frames=32, nu=132, nz=210, ng=38):
    """The bag's skin, inflated by a cloth simulation (about 20 s, then cached in the asset library's folder)."""
    key = "_".join(f"{x:g}" for x in (w, h, d, seal, seed, pressure, frames))
    path = os.path.join(os.path.expanduser("~"), ".blender-master", "cache", f"bag4_{key}.npz")
    rng, V = np.random.default_rng(seed), []
    top = 1 - seal / h
    for j in range(nz + 1):
        q = j / nz
        gap = 0 if q >= top else 1 - (max(0, q - 0.5) / (top - 0.5)) ** 1.25
        dy = d * gap / 2 + 0.0004
        tuck = (d / 2 - dy) * 0.92  # what the side fold swallows
        side = [1 - abs(2 * i / ng - 1) for i in range(ng)]
        V += [(-w / 2 + w * i / nu, -dy, h * q) for i in range(nu)]
        V += [(w / 2 - tuck * k, -dy + 2 * dy * i / ng, h * q) for i, k in enumerate(side)]
        V += [(w / 2 - w * i / nu, dy, h * q) for i in range(nu)]
        V += [(-w / 2 + tuck * k, dy - 2 * dy * i / ng, h * q) for i, k in enumerate(side)]
    n = 2 * (nu + ng)
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(nz) for i in range(n)]
    V.append((0, 0, 0.004))  # the base dishes inward, so the bag stands on its rim
    F += [((i + 1) % n, i, len(V) - 1) for i in range(n)]
    ob = mesh("Bag", V, F)
    if os.path.exists(path):
        ob.data.vertices.foreach_set("co", np.load(path)["co"].ravel())
        ob.data.update()
        return ob, n, nu, nz
    pin = ob.vertex_groups.new(name="pin")
    off = Vector(rng.uniform(-9, 9, 3))
    for v in ob.data.vertices:  # broad dents first: they decide where the film will crease, so no two creases match
        p = v.co * 26 + off
        a = 0 if v.co.z > h - seal else min(1, (h - seal - v.co.z) / 0.07) * min(1, v.co.z / 0.02)
        v.co.y += a * (0.0034 * mnoise.noise(p) + 0.0017 * mnoise.noise(p * 2.7)) * (1 if v.co.y > 0 else -1)
        v.co += Vector(rng.normal(0, 0.00004, 3))
        if v.co.z > h - seal * 0.9 or v.index == len(V) - 1:
            pin.add([v.index], 1.0, "REPLACE")
        elif v.co.z < h * 0.5 / nz:
            pin.add([v.index], 0.93, "REPLACE")
    m = ob.modifiers.new("Cloth", "CLOTH")
    s = m.settings
    m.collision_settings.use_self_collision = False
    s.quality, s.mass, s.shear_stiffness, s.bending_stiffness = 9, 0.12, 45, 0.12
    s.tension_stiffness = s.compression_stiffness = 90
    s.use_pressure, s.uniform_pressure_force = True, pressure
    s.vertex_group_mass, s.pin_stiffness, s.shrink_min = "pin", 1, -0.014  # a little too much film is what creases; more hangs like a curtain
    s.effector_weights.gravity = 0.3
    m.collision_settings.use_self_collision = False
    m.point_cache.frame_end = frames
    sc = bpy.context.scene
    was = sc.frame_current
    for f in range(1, frames + 1):
        sc.frame_set(f)
    bm.apply_modifiers(ob)
    sc.frame_set(was)
    co = np.empty(len(V) * 3, np.float32)
    ob.data.vertices.foreach_get("co", co)
    g = co[:-3].reshape(nz + 1, n, 3)
    zq = np.arange(nz + 1)[:, None] / nz * h
    k = np.clip((zq - h * 0.60) / (h * 0.25), 0, 1)  # a side fold may not come out through the front or the back
    lim = np.minimum(-g[:, :nu, 1].max(1, keepdims=True), g[:, nu + ng : 2 * nu + ng, 1].min(1, keepdims=True)).clip(0.0002) * 0.5
    for a, e in ((nu + 1, nu + ng), (2 * nu + ng + 1, n)):
        g[:, a:e, 1] = g[:, a:e, 1] * (1 - k) + np.clip(g[:, a:e, 1], -lim, lim) * k
    t = np.clip((zq - (h - seal * 1.6)) / (seal * 1.6), 0, 1)  # a heat seal is never quite straight
    g[..., 1] += t * (0.0011 * np.sin(g[..., 0] * 75 + seed) + 0.0005 * np.sin(g[..., 0] * 210 + 2 + seed))
    co[:-3] = g.ravel()
    ob.data.vertices.foreach_set("co", co)
    ob.data.update()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    np.savez_compressed(path, co=co.reshape(-1, 3))
    return ob, n, nu, nz


def _pouch(w, h, d, seal, seed, pressure, frames=36, nu=150, nz=230, fin=0.0065):
    """A stand-up pouch: two films welded at the sides, an oval foot opened by a gusset; inflated like the bag, then cached."""
    path = os.path.join(os.path.expanduser("~"), ".blender-master", "cache", "pouch6_" + "_".join(f"{x:g}" for x in (w, h, d, seal, seed, pressure, frames, fin)) + ".npz")
    rng, n = np.random.default_rng(seed), 2 * nu
    s = np.linspace(-1, 1, nu + 1)
    wi = w / 2 - fin

    def section(depth):  # half the outline: film of fixed length w, bowed out by depth/2 between the welds
        lo, hi = wi * 0.4, wi
        inner = np.clip(np.abs(s) * (w / 2) / wi, 0, 1)
        sg = np.sign(s)

        def curve(a):
            u = np.linspace(0, 1, 200)
            y = depth / 2 * np.clip(1 - u ** 2.3, 0, 1) ** 0.9
            L = np.concatenate([[0], np.hypot(np.diff(u * a), np.diff(y)).cumsum()])
            return u * a, y, L
        for _ in range(40):
            a = (lo + hi) / 2
            lo, hi = (a, hi) if curve(a)[2][-1] < wi else (lo, a)
        x, y, L = curve(a)
        t = inner * L[-1]
        over = np.clip(np.abs(s) * w / 2 - wi, 0, None)
        return sg * (np.interp(t, L, x) + over), np.interp(t, L, y)
    V = []
    for j in range(nz + 1):
        q = j / nz
        g = d * (1 - np.clip(q / (1 - (seal + 0.022) / h), 0, 1) ** 1.5) * (0.90 + 0.10 * min(1, q / 0.10))
        x, y = section(max(g, 0.0002))
        y = y + 0.00014
        r = 0.0065  # rounded corners at the top
        z = h * q
        if z > h - r:
            x = np.clip(x, -(w / 2 - r + math.sqrt(max(0, r * r - (z - h + r) ** 2))), w / 2 - r + math.sqrt(max(0, r * r - (z - h + r) ** 2)))
        # the foot of a filled pouch is an arc: its welds ride a few millimetres higher than its middle
        up = 0.0065 * np.abs(s) ** 3 * (1 - min(1, q / 0.35)) ** 1.5
        V += [(x[i], -y[i], z + up[i]) for i in range(nu)]
        V += [(x[nu - i], y[nu - i], z + up[nu - i]) for i in range(nu)]
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(nz) for i in range(n)]
    V.append((0, 0, 0.012))
    F += [((i + 1) % n, i, len(V) - 1) for i in range(n)]
    ob = mesh("Bag", V, F)
    if os.path.exists(path):
        ob.data.vertices.foreach_set("co", np.load(path)["co"].ravel())
        ob.data.update()
        return ob, n, nu, nz
    pin, off = ob.vertex_groups.new(name="pin"), Vector(rng.uniform(-9, 9, 3))
    for v in ob.data.vertices:
        i, j = v.index % n, v.index // n
        edge = abs((i if i <= nu else n - i) / nu * 2 - 1) * w / 2
        a = min(1, max(0, wi - edge) / 0.012) * min(1, max(0, h - seal - 0.02 - v.co.z) / 0.05) * min(1, v.co.z / 0.02)
        p = v.co * 24 + off
        v.co.y += a * (0.0030 * mnoise.noise(p) + 0.0014 * mnoise.noise(p * 2.7)) * (1 if v.co.y > 0 else -1)
        v.co += Vector(rng.normal(0, 0.00003, 3))
        k = 1.0 if v.index == len(V) - 1 or v.co.z > h - seal - 0.012 else 0.90 if j == 0 else 0.35 if edge > wi else 0
        if k:
            pin.add([v.index], k, "REPLACE")
    m = ob.modifiers.new("Cloth", "CLOTH")
    c = m.settings
    c.quality, c.mass, c.shear_stiffness, c.bending_stiffness = 9, 0.14, 55, 0.35
    c.tension_stiffness = c.compression_stiffness = 95
    c.use_pressure, c.uniform_pressure_force = True, pressure * 1.5
    c.vertex_group_mass, c.pin_stiffness, c.shrink_min = "pin", 1, -0.003
    c.effector_weights.gravity = 0.3
    m.collision_settings.use_self_collision = False
    m.point_cache.frame_end = frames
    sc = bpy.context.scene
    was = sc.frame_current
    for f in range(1, frames + 1):
        sc.frame_set(f)
    bm.apply_modifiers(ob)
    sc.frame_set(was)
    co = np.empty(len(V) * 3, np.float32)
    ob.data.vertices.foreach_get("co", co)
    g = co[:-3].reshape(nz + 1, n, 3)
    zq = np.arange(nz + 1)[:, None] / nz * h
    mirror = np.array([0] + [n - i for i in range(1, nu)])  # the welds: two films pressed into one, never crossing
    f, k = g[:, :nu], g[:, mirror]
    on = np.clip((np.abs(np.linspace(-1, 1, nu + 1)[:nu]) * w / 2 - wi + 0.0006) / 0.0012, 0, 1)[None, :, None]
    mid = (f + k) / 2
    film = np.array([0, 0.00022, 0])
    f2, k2 = f * (1 - on) + (mid - film) * on, k * (1 - on) + (mid + film) * on
    g[:, 1:nu] = f2[:, 1:]
    g[:, mirror[1:]] = k2[:, 1:]
    t = np.clip((zq - h * 0.62) / (h * 0.38), 0, 1) ** 1.6  # the empty top leans and bows, front and back together
    g[..., 1] += t * (0.0035 * np.sin(g[..., 0] * 31 + seed) + 0.0009 * np.sin(g[..., 0] * 95 + 2 + seed) + 0.003)
    co[:-3] = g.ravel()
    ob.data.vertices.foreach_set("co", co)
    ob.data.update()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    np.savez_compressed(path, co=co.reshape(-1, 3))
    return ob, n, nu, nz


def bag(film="#2b2622", brand="NAME", lines=None, image=None, ink="#e9dcc4", label=None, valve=True, foil=False, lumps=0.35, w=0.125, h=0.205, d=0.068, seed=0, pressure=9.0, kind="gusset"):
    """A filled bag (coffee, tea, snacks, pet food): simulated film, crimped seal, a valve. kind: "gusset" (folded sides) or
    "pouch" (stand-up, welded sides, zip and tear notches; try w=.130, h=.200, d=.070).
    The print bends with every wrinkle. image: the client's front artwork (shape w : h - seal, or w : h to print the seal too). label: a paper colour
    for a stuck label behind the lines. lines: [(text, size in metres, height as a share of the bag)]. foil: metallic. lumps: how much the filling
    shows through (0 for powder)."""
    seal = 0.018
    pouch = kind == "pouch"
    ob, n, nu, nz = (_pouch if pouch else _gusset_bag)(w, h, d, seal, seed, pressure)
    m = shade.Mat("Bag film")
    v = m.coord()
    z = m.xyz(v)[2]
    wander = m.f("MULTIPLY", m.f("SUBTRACT", m.noise(v, 38, 2), 0.5), 0.0011)  # the jaws press film that is never flat
    ribs = m.f("MULTIPLY", m.f("SINE", m.f("MULTIPLY", m.f("ADD", z, wander), 2 * math.pi / 0.0013)), m.f("MULTIPLY", m.remap(z, h - seal, h - seal + 0.0006), m.remap(z, h - 0.0015, h - 0.0022)))
    if pouch:  # smooth weld with a fine weave from the jaws; two zip tracks under the film
        ribs = m.f("MULTIPLY", m.f("MULTIPLY", m.f("SINE", m.f("MULTIPLY", z, 2 * math.pi / 0.0009)), m.f("SINE", m.f("MULTIPLY", m.xyz(v)[0], 2 * math.pi / 0.0009))), m.remap(z, h - seal, h - seal + 0.0004))
        ribs = m.f("MULTIPLY", ribs, 0.35)
        for zz in (h - seal - 0.0135, h - seal - 0.0175):
            ribs = m.f("ADD", ribs, m.f("MULTIPLY", m.remap(m.f("ABSOLUTE", m.f("SUBTRACT", z, zz)), 0.0011, 0.0002), 1.4))
    b = bm.srgb(film)
    rough = m.f("ADD", 0.30 if foil else 0.40, m.f("MULTIPLY", m.noise(v, 60, 4, 0.6), 0.14))
    nrm = m.bump(m.f("ADD", m.f("MULTIPLY", ribs, m.remap(m.noise(v, 70, 2), 0.35, 0.68, 0.02, 0.20)), m.f("MULTIPLY", m.noise(v, 420, 3), 0.05)), 0.0006, 0.8)
    full = m.remap(z, h * 0.70, h * 0.55)  # where the filling presses from inside
    nrm = m.bump(m.f("MULTIPLY", m.f("ADD", m.f("MULTIPLY", m.remap(m.voronoi(v, 105, "SMOOTH_F1", rand=1.0), 0.75, 0.10), m.remap(m.noise(v, 40, 1), 0.40, 0.62)), m.f("MULTIPLY", m.noise(v, 45, 1), 0.7)), full), 0.0011, lumps, normal=nrm)
    # film creases in long straight folds that fan out from the seal and the corners; it neither dimples nor worms
    px = m.xyz(v)[0]
    fold = m.f("ADD", m.remap(m.f("ABSOLUTE", px), w * 0.22, w * 0.46, 0.12, 0.8), m.remap(z, h * 0.58, h * 0.86, 0.0, 0.9))
    fold = m.f("MULTIPLY", fold, m.remap(z, h - seal, h - seal - 0.004))
    height = 0.0
    for k, (lean, freq, amp) in enumerate(((0.12, 34, 1.0), (-0.30, 47, 0.7), (0.62, 40, 0.6))):
        t = m.n("CombineXYZ")
        m.L.new(m.f("MULTIPLY", m.f("ADD", px, m.f("MULTIPLY", z, lean)), freq), t.inputs[0])
        m.L.new(m.f("MULTIPLY", z, freq * 0.13), t.inputs[1])
        t.inputs[2].default_value = 7.3 * k + seed
        q = m.f("ABSOLUTE", m.f("SUBTRACT", m.noise(t.outputs[0], 1.0, 1, 0.4), 0.5))
        height = m.f("ADD", height, m.f("MULTIPLY", m.remap(q, 0.20, 0.0, 0, 1, smooth=False), amp))
    nrm = m.bump(m.f("MULTIPLY", height, fold), 0.0011, 0.10 if pouch else 0.18, normal=nrm)
    skin = m.mix(m.noise(v, 30, 3), _k(b, 0.92), _k(b, 1.06))
    if image:  # printed in the film itself: a sheet laid on top tears open in every crease
        art = bpy.data.images.load(os.path.abspath(image))
        ratio = art.size[0] / max(1, art.size[1])
        tall = h if abs(ratio - w / h) < abs(ratio - w / (h - seal)) else h - seal
        lay_ = ob.data.uv_layers.new(name="Art")
        for f in ob.data.polygons:
            on = f.index < nz * n and f.index % n < nu
            for li, vi in zip(f.loop_indices, f.vertices):
                lay_.data[li].uv = ((vi % n) / nu, (vi // n) / nz * h / tall) if on else (-1, -1)
        im = m.n("TexImage", extension="CLIP")
        im.image = art
        m.L.new(m.n("UVMap", uv_map="Art").outputs[0], im.inputs[0])
        skin = m.mix(im.outputs[1], skin, im.outputs[0])
    bm.assign(ob, m.done(m.bsdf(skin, rough, nrm, Metallic=0.85 if foil else 0.0, Specular_IOR_Level=0.45)))
    bm.smooth(ob, 75)
    co = np.empty(len(ob.data.vertices) * 3)
    ob.data.vertices.foreach_get("co", co)
    P = co.reshape(-1, 3)[:-1].reshape(nz + 1, n, 3)[:, : nu + 1]  # the front panel as a grid: u across, v up

    def lay(x, zz, lift):  # a point of the flat artwork -> its place on the wrinkled front
        a, c = min(max((x / w + 0.5) * nu, 0), nu - 1e-6), min(max(zz / h * nz, 0), nz - 1e-6)
        i, j, s, t = int(a), int(c), a % 1, c % 1
        p00, p10, p01, p11 = P[j, i], P[j, i + 1], P[j + 1, i], P[j + 1, i + 1]
        p = (p00 * (1 - s) + p10 * s) * (1 - t) + (p01 * (1 - s) + p11 * s) * t
        nn = np.cross((p10 - p00) * (1 - t) + (p11 - p01) * t, (p01 - p00) * (1 - s) + (p11 - p10) * s)
        return Vector(p + nn / (np.linalg.norm(nn) + 1e-12) * lift)

    def sheet(name, x0, x1, z0, z1, mat, lift):
        a, c = 90, 120
        uv = [(i / a, j / c) for j in range(c + 1) for i in range(a + 1)]
        return mesh(name, [lay(x0 + (x1 - x0) * p, z0 + (z1 - z0) * q, lift) for p, q in uv], [(k, k + 1, k + a + 2, k + a + 1) for j in range(c) for k in range(j * (a + 1), j * (a + 1) + a)], mat, uv=uv)

    out, lift = [ob], 0.00012
    if image:
        lines = lines or []
    else:
        lines = lines if lines is not None else [(brand, 0.0200, 0.50), ("single origin coffee", 0.0056, 0.415), ("whole bean", 0.0044, 0.375), ("250 g", 0.0050, 0.12)]
        if pouch:
            lines = [(t, q, at + 0.02) for t, q, at in lines]
    if label:
        out.append(sheet("Label", -w * 0.36, w * 0.36, h * 0.08, h * 0.62, shade.paper("Bag label", label, 0.72, 0), lift))
        lift += 0.00012
    im = shade.ink("Ink", ink, 0.5)
    for body, size, at in lines:
        t = text(body, size, im, rot=(0, 0, 0), spacing=1.08)
        bb = bmesh.new()
        bb.from_mesh(t.data)
        for _ in range(7):
            long = [e for e in bb.edges if e.calc_length() > 0.0016]
            if not long:
                break
            bmesh.ops.subdivide_edges(bb, edges=long, cuts=1)
            bmesh.ops.triangulate(bb, faces=[f for f in bb.faces if len(f.verts) > 3])
        for q in bb.verts:
            q.co = lay(q.co.x, h * at + q.co.y, lift)
        bb.to_mesh(t.data)
        bb.free()
        out.append(t)
    if pouch:  # tear notches
        for sx in (-1, 1):
            p = lay(sx * w * 0.4985, h - seal * 0.62, 0)
            nt = mesh("Notch", [p + Vector((-sx * 0.0014, -0.0004, 0)), p + Vector((0, -0.0004, 0.0006)), p + Vector((0, -0.0004, -0.0006))], [(0, 1, 2)], shade.soft_touch("Notch", "#1a1512", 0.9))
            out.append(nt)
    if valve:  # a flat patch welded to the film, so it follows the film; one small vent
        prof = [(0, 0.0007), (0.0035, 0.0007), (0.0066, 0.0007), (0.0069, 0.0010), (0.0096, 0.0010), (0.0100, 0.0007), (0.0101, -0.0002)]
        ring = [(rr * math.cos(2 * math.pi * q / 72), rr * math.sin(2 * math.pi * q / 72), up) for rr, up in prof for q in range(72)]
        fs = [(k * 72 + q, k * 72 + (q + 1) % 72, (k + 1) * 72 + (q + 1) % 72, (k + 1) * 72 + q) for k in range(len(prof) - 1) for q in range(72)]
        va = mesh("Valve", [lay(x, h * 0.74 + y, up) for x, y, up in ring], fs, shade.soft_touch("Valve", film, 0.30))
        bm.smooth(va, 25)
        vent = mesh("Valve hole", [lay(0.0006 * math.cos(q), h * 0.74 + 0.0006 * math.sin(q), 0.00078) for q in np.linspace(0, 2 * math.pi, 16, endpoint=False)], [tuple(range(16))], shade.soft_touch("Hole", "#050404", 0.9))
        out += [va, vent]
    drop = min(v.co.z for v in ob.data.vertices)
    for x in out:
        x.location.z -= drop
    return out


def _k(c, k):
    return tuple(min(1, x * k) for x in c)


def text(body, size, mat, loc=(0, 0, 0), rot=(90, 0, 0), font=None, wrap_r=None, spacing=1.0, extrude=0.0, align="CENTER"):
    """Print on a product. wrap_r: bends it round a cylinder of that radius standing on Z; loc is then the cylinder's own axis and the height, (0, 0, z), never
    the surface. Not a true cylinder? Follow with `stick([print], body)`. Real print is a film of
    ink with its own gloss, so it catches light; never paint it as a picture of a font. One layer only: an extruded
    letter laid on a surface has two skins in the same place, and they flicker and break."""
    cu = bpy.data.curves.new("print", "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y, cu.space_character, cu.extrude = body, size, align, "CENTER", spacing, extrude
    if not extrude:
        cu.fill_mode = "FRONT"
    if font and os.path.exists(font):
        cu.font = bpy.data.fonts.load(font, check_existing=True)
    tmp = bpy.data.objects.new("print", cu)
    bpy.context.scene.collection.objects.link(tmp)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    ob = bpy.data.objects.new("Print " + body[:12], me)
    bpy.context.scene.collection.objects.link(ob)
    if wrap_r:
        b = bmesh.new()
        b.from_mesh(me)
        bmesh.ops.triangulate(b, faces=b.faces)
        step = wrap_r * 0.045  # a chord longer than this sinks into the cylinder
        for _ in range(8):
            long = [e for e in b.edges if abs(e.verts[0].co.x - e.verts[1].co.x) > step]
            if not long:
                break
            bmesh.ops.subdivide_edges(b, edges=long, cuts=1)
            bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 3])
        for v in b.verts:
            a = v.co.x / wrap_r
            rr = wrap_r + v.co.z + 0.00003
            v.co = Vector((rr * math.sin(a), -rr * math.cos(a), v.co.y))
        b.to_mesh(me)
        b.free()
        ob.location = loc
    else:
        ob.rotation_euler = [math.radians(a) for a in rot]
        ob.location = loc
    me.materials.clear()
    bm.assign(ob, mat)
    return ob


def stick(prints, body, lift=0.00005, along=None):
    """Lay print on the real surface of its product: a gap of a tenth of a millimetre already throws a double image.
    along: project straight in this direction (0, 1, 0 for a front) instead of to the nearest point: on dented or
    tapering bodies the nearest point lies sideways and the letters crack."""
    from mathutils.bvhtree import BVHTree

    bpy.context.view_layer.update()
    tree = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
    to_body = body.matrix_world.inverted()
    aim = (to_body.to_3x3() @ Vector(along)).normalized() if along else None
    for t in prints:
        mw, back = t.matrix_world.copy(), t.matrix_world.inverted() @ body.matrix_world
        for v in t.data.vertices:
            p = to_body @ (mw @ v.co)
            hit, n, _i, _d = tree.ray_cast(p, aim) if along else tree.find_nearest(p)
            if hit is None:
                continue
            out = -aim if along else Vector((p.x, p.y, 0)).normalized()  # outward from the product's own axis, whichever way its faces look
            v.co = back @ (hit + (n if n.dot(out) >= 0 else -n) * lift)
        t.data.update()
    return prints


def dust(target, n=260, area=None, seed=0, size=(0.00006, 0.00028), fibres=6, colour="#cfc8bc"):
    """The specks and two or three lint fibres that every real surface has. Falls from above on whatever is there.
    area (x0, x1, y0, y1); by default the footprint of `target` (objects), slightly wider."""
    target = [target] if hasattr(target, "bound_box") else target
    rnd = random.Random(seed)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    if area is None:
        lo, hi, _c, _s = bm.bounds(target)
        m_ = 0.25 * max(hi[0] - lo[0], hi[1] - lo[1])
        area = (lo[0] - m_, hi[0] + m_, lo[1] - m_, hi[1] + m_)
    small = min(1.0, max(area[1] - area[0], area[3] - area[2]) / 0.09)  # a ring is shot clean: grit there reads as gravel
    n, size, fibres = int(n * small ** 1.5), (size[0] * small ** 0.5, size[1] * small), int(fibres * small)
    V, F = [], []
    top = max((o.matrix_world @ Vector(c)).z for o in target for c in o.bound_box) + 0.01 if target else 1.0

    def land(x, y):
        hit = bpy.context.scene.ray_cast(dg, Vector((x, y, top)), Vector((0, 0, -1)))
        return hit[1] if hit[0] and hit[2].z > 0.7 else None

    for _ in range(n):
        p = land(rnd.uniform(*area[:2]), rnd.uniform(*area[2:]))
        if p is None:
            continue
        s_ = size[0] + (size[1] - size[0]) * rnd.random() ** 4
        k = len(V)
        q = [Vector((rnd.uniform(0.6, 1.2) * s_ * math.cos(a), rnd.uniform(0.6, 1.2) * s_ * math.sin(a), rnd.uniform(0.1, 0.9) * s_)) for a in (0.2, 1.6, 2.9, 4.4, 5.5)]
        V += [p + v for v in q] + [p + Vector((0, 0, s_ * 1.1))]
        F += [(k + i, k + (i + 1) % 5, k + 5) for i in range(5)]
    mt = shade.paper("Dust", colour, 0.9, 0)
    out = [mesh("Dust", V, F, mt, smooth=False)] if V else []
    for _ in range(fibres):
        p = land(rnd.uniform(*area[:2]), rnd.uniform(*area[2:]))
        if p is None:
            continue
        a, pts = rnd.uniform(0, 6.28), []
        L, bend = rnd.uniform(0.0012, 0.0042), rnd.uniform(-2.2, 2.2)
        for i in range(8):
            pts.append((p.x + L * i / 7 * math.cos(a + bend * i / 7), p.y + L * i / 7 * math.sin(a + bend * i / 7), p.z + 0.00006 + 0.0002 * math.sin(i * 0.9) ** 2))
        out.append(bm.tube("Fibre", pts, 0.000012, mt))
    return out


# ------------------------------------------------------------------------------------------------ products


def perfume(tint="#d9963f", cap="black", brand="NAME", line="eau de parfum", level=0.80, w=0.064, d=0.034, h=0.078, ink="#f3eadb"):
    """A heavy glass flacon: 5 mm walls, 11 mm base, liquid with a meniscus, dip tube, crimped collar, cap."""
    g = shade.glass("Flacon glass", smears=0.012)
    wall, base = 0.0050, 0.0115
    outer = loft(slab(w, d, h, 0.0065, 0.0022, seg=8))
    cav = slab(w - 2 * wall, d - 2 * wall, h - base - 0.008, 0.0035, 0.0045, base, seg=8)
    iv, jf = loft(cav, flip=True)
    k = len(outer[0])
    glass = mesh("Flacon", outer[0] + iv, outer[1] + [tuple(i + k for i in f) for f in jf], g)
    bm.smooth(glass, 35)
    e = 0.00015
    zl = base + (h - base - 0.008) * level
    rings = [[(x * (1 + 2 * e / w), y * (1 + 2 * e / d), z - (e if z < base + 0.001 else 0)) for x, y, z in r] for r in cav if r[0][2] < zl - 0.001]
    edge = outline(w - 2 * wall + 2 * e, d - 2 * wall + 2 * e, 0.0035 + e)
    rings.append([(x, y, zl + 0.0007) for x, y in edge])
    for q, dz in ((0.985, 0.00030), (0.965, 0.00008), (0.93, 0.0)):
        rings.append([(x * q, y * q, zl + dz) for x, y in edge])
    liq = mesh("Perfume", *loft(rings), shade.liquid("Perfume", tint, 42))
    bm.smooth(liq, 35)  # without the split the wall's normals lean towards the surface and half the liquid goes black
    steel = shade.metal("Collar", (0.86, 0.82, 0.74) if cap != "gold" else (0.92, 0.70, 0.38), 0.14, spun=True)
    collar = lathe("Collar", [(0.0, h - 0.0005), (0.0098, h - 0.0005), (0.0102, h), (0.0102, h + 0.0028), (0.0088, h + 0.0038), (0.0088, h + 0.0062), (0.0, h + 0.0062)], steel)
    tube = bm.tube("Dip tube", [(0, 0, h), (0.0012, 0.001, h * 0.80), (0.0050, 0.004, h * 0.5), (0.0125, d / 2 - wall - 0.0025, base + 0.002)], 0.0010, shade.glass("Tube", ior=1.375, smears=0.0))  # close to the liquid, so it nearly vanishes in it, as real tubes do
    cm = {"black": shade.gloss("Cap", "#0c0c0e", 0.05), "gold": shade.metal("Cap", (0.93, 0.71, 0.39), 0.2, spun=True),
          "wood": shade.wood("Cap", "#9c6b41", along="Z")}.get(cap) or shade.gloss("Cap", cap, 0.08)
    capo = block("Cap", 0.031, 0.0275, 0.030, 0.0045, 0.0013, cm, z=h + 0.0045)
    pr = shade.metal("Foil print", (0.95, 0.80, 0.52), 0.22) if ink == "foil" else shade.ink("Ink", ink, 0.5)
    t1 = text(brand, 0.0092, pr, (0, -d / 2 - 0.00001, h * 0.50), spacing=1.35)
    t2 = text(line, 0.0031, pr, (0, -d / 2 - 0.00001, h * 0.405), spacing=1.25)
    stick([t1, t2], glass)
    return [glass, liq, collar, tube, capo, t1, t2]


def jar(body="#e8dfd1", lid="wood", brand="NAME", line="barrier cream  50 ml", r=0.033, h=0.040, glossy=False):
    """A cream jar: a heavy body, a parting gap, a lid with a soft edge."""
    b = shade.glass("Jar", "#b8641e", 95) if body == "amber" else (shade.gloss("Jar", body, 0.10, 0.2) if glossy else shade.ceramic("Jar", body, 0.42, 0.0, 0.1))
    inner = r - 0.0045
    prof = [(0, 0.0006), (r - 0.006, 0.0006), (r - 0.0035, 0.0), (r - 0.001, 0.0008), (r, 0.0035), (r, h - 0.004), (r - 0.0008, h - 0.001), (r - 0.003, h),
            (r - 0.0036, h), (r - 0.0036, h + 0.006), (inner - 0.001, h + 0.006), (inner - 0.001, h - 0.002), (inner, h - 0.006), (inner, 0.008), (inner - 0.004, 0.005), (0, 0.005)]
    bod = lathe("Jar body", prof, b)
    lm = {"wood": shade.wood("Lid", "#b98a5c", along="X"), "black": shade.soft_touch("Lid", "#1b1b1c"), "gold": shade.metal("Lid", (0.90, 0.70, 0.42), 0.25, spun=True)}.get(lid) or shade.soft_touch("Lid", lid)
    z = h + 0.0005
    li = lathe("Lid", [(0, z + 0.0005), (r - 0.0012, z), (r - 0.0002, z + 0.0008), (r, z + 0.002), (r, z + 0.0135), (r - 0.0010, z + 0.0157), (r - 0.0028, z + 0.0165), (0, z + 0.0165)], lm)
    ink = shade.ink("Ink", "#3a332b", 0.6) if body != "amber" else shade.ink("Ink", "#efe6d6", 0.6)
    t1 = text(brand, 0.0072, ink, (0, 0, h * 0.56), wrap_r=r, spacing=1.3)
    t2 = text(line, 0.0026, ink, (0, 0, h * 0.36), wrap_r=r, spacing=1.15)
    stick([t1, t2], bod)
    return [bod, li, t1, t2]


def can(base="#c8452f", brand="NAME", line="sparkling citrus  330 ml", r=0.0265, h=0.146, second="#f3e7cf"):
    """A slim drinks can: necked shoulders, a double seam, a recessed lid with a tab, printed aluminium."""
    m = shade.Mat("Can print")
    v = m.coord()
    z = m.xyz(v)[2]
    band = m.remap(m.f("ADD", z, m.f("MULTIPLY", m.f("SINE", m.f("MULTIPLY", m.f("ARCTAN2", m.xyz(v)[1], m.xyz(v)[0]), 1.0)), 0.016)), 0.0520, 0.0523)
    col = m.mix(band, bm.srgb(second), bm.srgb(base))
    al = m.f("MAXIMUM", m.remap(z, h - 0.0135, h - 0.0133), m.remap(z, 0.0092, 0.0090))
    col = m.mix(al, col, (0.80, 0.80, 0.81))
    met = m.f("ADD", 0.14, m.f("MULTIPLY", al, 0.86))
    print_ = m.done(m.bsdf(col, m.f("ADD", 0.24, m.f("MULTIPLY", m.noise(v, 40, 4), 0.08)), m.bump(m.noise(v, 160, 2), 0.00004, 0.4), Metallic=met, Coat_Weight=0.5, Coat_Roughness=0.10))
    alu = shade.metal("Lid aluminium", (0.80, 0.80, 0.81), 0.22, brushed="X")
    body = lathe("Can", [(0, 0.006), (0.012, 0.0045), (0.0185, 0.0012), (0.0200, 0.0), (0.0212, 0.0008), (0.0240, 0.0052), (r - 0.0002, 0.0105), (r, 0.014), (r, h - 0.022), (r - 0.0006, h - 0.0175),
                         (0.0236, h - 0.0085), (0.0232, h - 0.0045), (0.0236, h - 0.0030), (0.0242, h - 0.0024)], print_, subdiv=2)
    lid = lathe("Can lid", [(0.0240, h - 0.0026), (0.0246, h - 0.0020), (0.0247, h - 0.0004), (0.0241, h), (0.0232, h - 0.0004), (0.0229, h - 0.0016), (0.0222, h - 0.0062), (0.0208, h - 0.0070), (0.0198, h - 0.0050), (0.0185, h - 0.0046), (0, h - 0.0046)], alu)
    ring = []
    zt = h - 0.0036
    tab = block("Tab", 0.0145, 0.0235, 0.0012, 0.0068, 0.0005, alu, z=zt)
    cut = bpy.data.objects.new("tab hole", bpy.data.meshes.new("tab hole"))
    vs, fs = loft(slab(0.0095, 0.0085, 0.004, 0.004, 0.0001, zt - 0.001))
    cut.data.from_pydata(vs, [], fs)
    bpy.context.scene.collection.objects.link(cut)
    cut.location = (0, 0.0055, 0)
    bo = tab.modifiers.new("hole", "BOOLEAN")
    bo.object, bo.operation, bo.solver = cut, "DIFFERENCE", "EXACT"
    bm.apply_modifiers(tab)
    bpy.data.objects.remove(cut)
    tab.location = (0, 0.003, 0)
    rivet = lathe("Rivet", [(0, zt + 0.0018), (0.0018, zt + 0.0016), (0.0024, zt + 0.0008), (0.0024, zt - 0.001), (0, zt - 0.001)], alu, 48)
    ink = shade.ink("Ink", second, 0.4)
    ink2 = shade.paper("Ink dark", "#38160e", 0.4, 0)
    t1 = text(brand, 0.0165, ink, (0, 0, h * 0.60), wrap_r=r, spacing=0.98)
    t2 = text(line, 0.0036, ink2, (0, 0, h * 0.185), wrap_r=r, spacing=1.1)
    stick([t1, t2], body)
    return [body, lid, tab, rivet, t1, t2] + ring


def speaker(body="#1d1f22", accent=(0.90, 0.62, 0.36), w=0.115, d=0.115, h=0.165):
    """A home speaker: a knitted sleeve on a soft-cornered body, an anodised top ring, a glass touch plate, a foot."""
    sleeve = mesh("Sleeve", *loft([[(x, y, z) for x, y in outline(w - 2 * q, d - 2 * q, 0, 16, 4.2)] for q, z in
                                   [(0.006, 0.006), (0.0025, 0.0085), (0.0005, 0.013), (0, 0.022)] + [(0, 0.022 + (h - 0.044) * i / 60) for i in range(1, 61)] + [(0.0005, h - 0.013), (0.0025, h - 0.0085), (0.005, h - 0.0065)]], cap=True))
    # knit: rows of small stitches, real relief through the shader, in object space round the body
    m = shade.Mat("Knit")
    p = m.xyz(m.coord())
    ang = m.f("ARCTAN2", p[1], p[0])
    # A melange cloth: fine loops, every loop its own tone and height, rows that wander, fibres that stand off. A plain
    # grid of equal dots is the first thing a viewer names.
    TH = 1050.0
    warp = lambda sc, k: m.f("MULTIPLY", m.f("SUBTRACT", m.noise(m.coord(), sc, 4), 0.5), k)
    u = m.f("ADD", m.f("MULTIPLY", ang, 0.0575 * TH), m.f("ADD", warp(24, 5.0), warp(300, 0.9)))
    v = m.f("ADD", m.f("MULTIPLY", p[2], TH * 0.86), m.f("ADD", warp(19, 4.0), warp(260, 0.8)))
    iv = m.f("FLOOR", v)
    u2 = m.f("ADD", u, m.f("MULTIPLY", m.f("MODULO", iv, 2.0), 0.5))
    a = m.f("ABSOLUTE", m.f("SINE", m.f("MULTIPLY", u2, math.pi)))
    b = m.f("ABSOLUTE", m.f("SINE", m.f("MULTIPLY", v, math.pi)))
    cell = m.n("CombineXYZ")
    m.set(cell.inputs[0], m.f("FLOOR", u2))
    m.set(cell.inputs[1], iv)
    wn = m.n("TexWhiteNoise")
    m.L.new(cell.outputs[0], wn.inputs[0])
    own = wn.outputs[0]
    ht = m.f("MULTIPLY", m.f("POWER", m.f("MULTIPLY", a, b), 0.6), m.f("ADD", 0.62, m.f("MULTIPLY", own, 0.38)))
    c0 = bm.srgb(body)
    yarn = m.mix(m.remap(own, 0.15, 0.85), tuple(x * 0.85 for x in c0), tuple(min(1, x * 1.5 + 0.008) for x in c0))
    col = m.mix(ht, tuple(x * 0.22 for x in c0), yarn)
    slub = m.remap(m.noise(m.coord((1, 1, 14)), 60, 3, 0.6), 0.56, 0.72)
    col = m.mix(m.f("MULTIPLY", slub, 0.30), col, tuple(min(1, x * 2.1 + 0.01) for x in c0))
    fuzz = m.noise(m.coord(), 5200, 3, 0.7)
    ht = m.f("ADD", ht, m.f("MULTIPLY", fuzz, 0.30))
    bm.assign(sleeve, m.done(m.bsdf(col, 0.92, m.bump(ht, 0.0006, 0.9), Specular_IOR_Level=0.15, Sheen_Weight=0.5, Sheen_Roughness=0.45)))
    ring = mesh("Ring", *loft([[(x, y, z) for x, y in outline(w - 2 * q, d - 2 * q, 0, 16, 4.2)] for q, z in [(0.0055, h - 0.0085), (0.0035, h - 0.0065), (0.0032, h - 0.0050), (0.0038, h - 0.0040), (0.0052, h - 0.0036), (0.0085, h - 0.0036), (0.0092, h - 0.0044), (0.0092, h - 0.008)]], cap=False), shade.metal("Ring", accent, 0.22, tooth=0.4))
    top = mesh("Touch plate", *loft([[(x, y, z) for x, y in outline(w - 2 * q, d - 2 * q, 0, 16, 4.2)] for q, z in [(0.0094, h - 0.009), (0.0094, h - 0.0052), (0.0100, h - 0.0046), (0.0120, h - 0.0045)]]), shade.gloss("Touch plate", "#0a0b0c", 0.035))
    foot = mesh("Foot", *loft([[(x, y, z) for x, y in outline(w - 2 * q, d - 2 * q, 0, 16, 4.2)] for q, z in [(0.013, 0.0), (0.012, 0.0004), (0.012, 0.0075)]]), shade.soft_touch("Foot", "#0f1011", 0.7))
    for o in (sleeve, ring, top, foot):
        bm.smooth(o, 40)
    dots = [lathe("Mic", [(0, h - 0.0044), (0.0006, h - 0.0044), (0.0007, h - 0.0046)], shade.soft_touch("Mic", "#5a5d60"), 24) for _ in range(2)]
    for o, x in zip(dots, (-0.03, 0.03)):
        o.location.x = x
    tag = lathe("Badge", [(0, 0.0013), (0.0036, 0.0013), (0.0040, 0.0011), (0.0042, 0.0006), (0.0042, -0.0012)], shade.metal("Badge", tuple(0.8 * x for x in accent), 0.30, spun=True), 48)
    tag.rotation_euler = (math.radians(90), 0, 0)  # one small turned stud, set into the cloth of the front face
    tag.location = (0, -d / 2, h * 0.13)
    return [sleeve, ring, top, foot, tag] + dots


def fuse(obs, voxel=0.0006, smooth=12):
    """Melt parts into one skin with a soft fillet where they meet: handles, spouts, cast and moulded shapes.
    voxel: metres, a fifth of the thinnest wall or less. Keeps the first object's material."""
    bpy.context.view_layer.update()
    keep = obs[0]
    b = bmesh.new()
    for o in obs:
        bm.apply_modifiers(o)
        me = o.data.copy()
        me.transform(keep.matrix_world.inverted() @ o.matrix_world)
        b.from_mesh(me)
        bpy.data.meshes.remove(me)
    b.to_mesh(keep.data)
    b.free()
    for o in obs[1:]:
        bpy.data.objects.remove(o)
    rm = keep.modifiers.new("Fuse", "REMESH")
    rm.mode, rm.voxel_size, rm.use_smooth_shade = "VOXEL", voxel, True
    sm = keep.modifiers.new("Fillet", "SMOOTH")
    sm.factor, sm.iterations = 0.5, smooth
    bm.apply_modifiers(keep)
    return keep


def mug(glaze="#cfc6b4", r=0.041, h=0.088, drink="coffee", clay="#8d6b4d", thrown=0.55):
    """A hand-thrown mug: glaze stops short of the raw foot, a pulled handle, coffee with a skin and a meniscus.
    thrown 0-1: finger rings; 1 reads as a striped mug."""
    g = shade.ceramic("Glaze", glaze, 0.22, 1.0, 0.45, thrown=thrown, lip=h)
    ce = lathe("Mug", [(0, 0.004), (r * 0.66, 0.0035), (r * 0.70, 0.0004), (r * 0.76, 0.0), (r * 0.80, 0.0016), (r * 0.86, 0.006), (r * 0.965, 0.018), (r, 0.036), (r * 1.005, 0.060), (r * 0.985, h - 0.004), (r * 0.975, h - 0.0008), (r * 0.955, h), (r * 0.930, h - 0.0009),
                       (r * 0.915, h - 0.005), (r * 0.925, 0.058), (r * 0.915, 0.034), (r * 0.86, 0.016), (r * 0.70, 0.0085), (0, 0.0075)], g)
    foot = lathe("Foot", [(r * 0.665, 0.0034), (r * 0.695, 0.0001), (r * 0.765, -0.0002), (r * 0.812, 0.0016), (r * 0.878, 0.0062), (r * 0.900, 0.0082), (r * 0.893, 0.0086)], shade.stone("Raw clay", clay, 0.85, 1.6, 0.3))
    pts = [(r * 0.93, 0.071), (r * 1.22, 0.0745), (r * 1.60, 0.066), (r * 1.70, 0.047), (r * 1.48, 0.028), (r * 1.12, 0.0195), (r * 0.94, 0.0205)]
    rings = []
    N = 44
    sp = [Vector((x, 0, z)) for x, z in pts]

    def cr(t):
        t = t * (len(sp) - 1)
        i = min(int(t), len(sp) - 2)
        f = t - i
        a, b, c, d = sp[max(i - 1, 0)], sp[i], sp[i + 1], sp[min(i + 2, len(sp) - 1)]
        return 0.5 * ((2 * b) + (-a + c) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (-a + 3 * b - 3 * c + d) * f ** 3)

    for i in range(N + 1):
        t = i / N
        p, q = cr(t), (cr(min(1, t + 0.01)) - cr(max(0, t - 0.01))).normalized()
        side = Vector((0, 1, 0))
        up = q.cross(side).normalized()
        flare = 1 + 0.7 * (max(0, 1 - t / 0.16) ** 2 + max(0, 1 - (1 - t) / 0.16) ** 2)
        a, b = 0.0078 * flare * (1.05 - 0.25 * t), 0.0040 * flare
        rings.append([tuple(p + side * (a * math.cos(k)) + up * (b * math.sin(k))) for k in (2 * math.pi * j / 24 for j in range(24))])
    ha = mesh("Handle", *loft(rings), g)
    ce = fuse([ce, ha], 0.00055, 14)  # clay is one body: the joint is a fillet, never two shapes that cross
    out = [ce, foot]
    if drink:
        z = h - 0.014
        ri = r * 0.918
        dm = shade.Mat("Coffee")
        v = dm.coord()
        c = {"coffee": (0.010, 0.0042, 0.0018), "tea": (0.10, 0.030, 0.006), "milk": (0.62, 0.50, 0.38)}.get(drink, (0.02, 0.01, 0.005))
        rr = dm.xyz(v)
        rad = dm.f("SQRT", dm.f("ADD", dm.f("MULTIPLY", rr[0], rr[0]), dm.f("MULTIPLY", rr[1], rr[1])))
        rim = dm.f("MULTIPLY", dm.remap(rad, ri - 0.0040, ri - 0.0008), dm.remap(dm.noise(v, 420, 4), 0.35, 0.6))
        bub = dm.f("MULTIPLY", dm.remap(dm.voronoi(v, 620), 0.32, 0.20), rim)
        col = dm.mix(dm.f("MULTIPLY", rim, 0.8), c, (0.23, 0.11, 0.045))
        bm_ = dm.bump(bub, 0.0005, 0.6)
        out.append(lathe("Drink", [(0, z), (ri - 0.003, z), (ri - 0.0012, z + 0.0002), (ri - 0.0004, z + 0.0007), (ri + 0.0004, z + 0.0013)], dm.done(dm.bsdf(col, 0.045, bm_, Specular_IOR_Level=0.36))))
    return out


def watch(case=(0.80, 0.80, 0.80), dial="#16263a", strap="#6b4329", r=0.020, brand="NAME", ink="#d9dde2"):
    """A dress watch lying on its strap's curve: brushed case, polished bezel, applied markers, domed crystal."""
    pol = shade.metal("Polished steel", case, 0.07)
    bru = shade.metal("Brushed steel", case, 0.26, spun=True)
    t = 0.0085
    z0 = 0.004
    body = lathe("Case", [(0, z0), (r - 0.002, z0), (r - 0.0004, z0 + 0.0012), (r, z0 + 0.0022), (r, z0 + 0.0058), (r - 0.0004, z0 + 0.0063)], bru)
    bez = lathe("Bezel", [(r - 0.0004, z0 + 0.0063), (r - 0.0006, z0 + 0.0068), (r - 0.0016, z0 + 0.0080), (r - 0.0024, z0 + 0.0084), (r - 0.0029, z0 + 0.0082), (r - 0.0031, z0 + 0.0066)], pol)
    zd = z0 + 0.0060
    m = shade.Mat("Sunray dial")
    p = m.xyz(m.coord())
    an = m.f("ARCTAN2", p[1], p[0])
    cc = m.n("CombineXYZ")
    m.set(cc.inputs[0], m.f("MULTIPLY", m.f("COSINE", an), 150.0))
    m.set(cc.inputs[1], m.f("MULTIPLY", m.f("SINE", an), 150.0))
    ray = m.noise(cc.outputs[0], 1.0, 2)
    c = bm.srgb(dial)
    tan = m.n("Tangent", direction_type="RADIAL", axis="Z")
    dm = m.done(m.bsdf(m.mix(ray, tuple(x * 2.4 for x in c), tuple(min(1, x * 5.0) for x in c)), 0.34, m.bump(ray, 0.000004, 0.5), Metallic=0.6, Anisotropic=0.7, Tangent=tan.outputs[0], Anisotropic_Rotation=0.25))
    dia = lathe("Dial", [(0, zd), (r - 0.0031, zd)], dm)
    cry = lathe("Crystal", [(0, zd + 0.0034), (r * 0.5, zd + 0.0031), (r - 0.0040, zd + 0.0025), (r - 0.0031, zd + 0.0020), (r - 0.0031, zd + 0.0010), (r - 0.0042, zd + 0.0013), (r * 0.5, zd + 0.0021), (0, zd + 0.0024)], shade.glass("Sapphire", ior=1.22, smears=0.0)  # a coated crystal hides itself: the bare 1.76 shows only the lights
                 )
    out = [body, bez, dia, cry]
    for i in range(12):
        L = 0.0034 if i % 3 else 0.0046
        o = block("Marker", 0.0007 if i % 3 else 0.0011, L, 0.00045, 0.0001, 0.00012, pol, z=zd)
        a = math.radians(30 * i)
        rr = r - 0.0036 - L / 2 - 0.0004
        o.location = (rr * math.sin(a), rr * math.cos(a), 0)
        o.rotation_euler.z = -a
        out.append(o)
    minute = shade.paper("Track", ink, 0.5, 0)
    for i in range(60):
        if i % 5:
            a = math.radians(6 * i)
            o = block("Tick", 0.00012, 0.0009, 0.00003, 0.00003, 0.00001, minute, z=zd)
            rr = r - 0.0040
            o.location, o.rotation_euler.z = (rr * math.sin(a), rr * math.cos(a), 0), -a
            out.append(o)
    out += [text(brand, 0.0016, minute, (0, 0.0074, zd + 0.00002), rot=(0, 0, 0), spacing=1.25)]
    for L, wd, ang, zz in ((0.0084, 0.0017, 305, 0.0008), (0.0128, 0.0013, 54, 0.0012), (0.0138, 0.00034, 192, 0.0016)):
        o = mesh("Hand", *loft([[(x * wd * (1 - 0.45 * q), -0.0022 + (L + 0.0022) * q, zd + zz + zc) for x, zc in ((-0.5, 0), (0, 0.00022), (0.5, 0), (0, -0.0001))] for q in (0, 0.2, 0.6, 1)]), pol, smooth=False)
        o.rotation_euler.z = -math.radians(ang)
        out.append(o)
    out.append(lathe("Pinion", [(0, zd + 0.0021), (0.0007, zd + 0.0020), (0.0010, zd + 0.0017), (0.0010, zd)], pol, 32))
    cr = lathe("Crown", [(0, 0.0038), (0.0022, 0.0038), (0.0026, 0.0034), (0.0026, 0.0006), (0.0022, 0.0), (0, 0.0)], pol, 48)
    cr.rotation_euler = (0, math.radians(90), 0)
    cr.location = (r - 0.0002, 0, z0 + 0.0038)
    out.append(cr)
    lea = shade.leather("Strap", strap, 0.5, grain=3.6, creases="Y")
    stitch = shade.paper("Thread", "#d8c4a0", 0.8, 0)
    for sgn in (1, -1):
        path = [(r - 0.0015, z0 + 0.0040), (r + 0.006, z0 + 0.0030), (r + 0.016, z0 - 0.0002), (r + 0.030, 0.0016), (r + 0.052, 0.0014), (r + 0.078, 0.0014)]
        rings = []
        for i, (y, z) in enumerate(path):
            q = i / (len(path) - 1)
            wd = 0.0098 - 0.0016 * q
            th = 0.0021 - 0.0006 * q
            rings.append([(x, sgn * y, z + dz) for x, dz in ((-wd, -th * 0.4), (-wd * 0.92, -th * 0.65), (wd * 0.92, -th * 0.65), (wd, -th * 0.4), (wd, th * 0.1), (wd * 0.9, th * 0.42), (wd * 0.45, th * 0.62), (-wd * 0.45, th * 0.62), (-wd * 0.9, th * 0.42), (-wd, th * 0.1))])
        vs, fs = loft(rings, flip=sgn > 0)
        st = mesh("Strap", vs, fs, lea)
        su = st.modifiers.new("s", "SUBSURF")
        su.levels = su.render_levels = 3
        out.append(st)
        def edge(y):  # half width and height of the strap at y, as built above
            for (ya, za), (yb, zb), k in zip(path, path[1:], range(len(path))):
                if ya <= y <= yb:
                    t = (y - ya) / (yb - ya)
                    q = (k + t) / (len(path) - 1)
                    return 0.0098 - 0.0016 * q, za + (zb - za) * t + (0.0021 - 0.0006 * q) * 0.50
            return 0.0082, 0.0014
        vs, fs = [], []
        for sx in (-1, 1):
            y = r + 0.009
            while y < r + 0.0745:
                wd, zt = edge(y)
                x = sx * (wd - 0.0017)
                k = len(vs)
                vs += [(x + a * 0.00016 - 0.00010 * sx * b, sgn * (y + b * 0.00095), zt + c) for b, c in ((-1, 0.00002), (-0.6, 0.00026), (0.6, 0.00026), (1, 0.00002)) for a in (-1, 1)]
                fs += [(k + 2 * i, k + 2 * i + 1, k + 2 * i + 3, k + 2 * i + 2) for i in range(3)]
                y += 0.0027
        out.append(mesh("Stitches", vs, fs, stitch))
        dark = shade.soft_touch("Punched hole", "#0a0706", 0.9)
        if sgn < 0:  # the long half: punched holes
            for k in range(6):
                hl = lathe("Strap hole", [(0, 0.00235), (0.00072, 0.00235), (0.00095, 0.0021)], dark, 24)
                hl.scale.y = 1.35
                hl.location.y = -(0.056 + 0.0066 * k) if k < 4 else -(0.043 + 0.0066 * (k - 4))
                out.append(hl)
        else:  # the short half: buckle, tongue, keeper
            for z0_, y0_, w_, h_ in ((0.0006, 0.078, 0.0205, 0.0125),):
                pts = outline(w_, h_, 0.0025, 8)
                rr = 0.00085
                rg = [[(x * (1 + rr * math.cos(q) / 0.008), y0_ + y * (1 + rr * math.cos(q) / 0.006), 0.0022 + rr * math.sin(q)) for x, y in pts] for q in (2 * math.pi * i / 12 for i in range(13))]
                out.append(mesh("Buckle", *loft(rg, cap=False), pol))
            out.append(bm.tube("Tongue", [(0, 0.0715, 0.0026), (0, 0.078, 0.0040), (0, 0.0845, 0.0032)], 0.0006, pol))
            fold = [(0.0008 + 0.0023 * math.cos(q), 0.0722 + 0.0022 * math.sin(q)) for q in (math.pi * (k / 12 - 0.5) + math.pi for k in range(13))]
            out.append(mesh("Strap fold", *loft([[(x, y, max(0.0002, z + 0.0012)) for z, y in fold] + [(x, y + 0.0012, max(0.0002, (z - 0.0008) * 0.5 + 0.0020)) for z, y in fold[::-1]] for x in (-0.0078, -0.0076, 0.0076, 0.0078)]), lea))
            out.append(block("Keeper", 0.0195, 0.0042, 0.0050, 0.0009, 0.0006, lea, z=-0.0008))
            out[-1].location.y = 0.062
        for lx in (-0.0085, 0.0085):
            lug = mesh("Lug", *loft([[(lx + a, sgn * y, z + b) for a, b in ((-0.0013, -0.0016), (0.0013, -0.0016), (0.0013, 0.0011), (0.0008, 0.0016), (-0.0008, 0.0016), (-0.0013, 0.0011))] for y, z in ((r - 0.0065, z0 + 0.0036), (r - 0.0030, z0 + 0.0040), (r + 0.0005, z0 + 0.0036), (r + 0.0030, z0 + 0.0024), (r + 0.0046, z0 + 0.0008))], flip=sgn > 0), bru)
            bv = lug.modifiers.new("b", "BEVEL")
            bv.width, bv.segments = 0.00025, 3
            out.append(lug)
    return out


# ------------------------------------------------------------------------------------------------ set dressing


def _fbm(p, scale, octv=5):
    return mnoise.fractal(Vector(p) * scale, 1.0, 2.0, octv)


def rock(name, size=(0.05, 0.04, 0.03), seed=0, mat=None, rough=0.35, facet=0.0, sub=5):
    """A stone: 0 facet = a river pebble; 0.6-1 = a broken block. Flat underside, sits on z = 0."""
    b = bmesh.new()
    bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1.0)
    rnd = random.Random(seed)
    off = Vector((rnd.uniform(-50, 50), rnd.uniform(-50, 50), rnd.uniform(-50, 50)))
    planes = [(Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 0.8))).normalized(), rnd.uniform(0.50, 0.85)) for _ in range(16)] if facet else []
    for v in b.verts:
        n = v.co.normalized()
        rr = 1 + rough * _fbm(n + off, 0.9, 3) * 0.7
        p = n * rr
        for q, dd in planes:
            k = p.dot(q) - dd
            if k > 0:
                p -= q * k * facet
        p += n * _fbm(n * 1.0 + off, 5.0, 5) * 0.022 * (1 + facet)
        if p.z < -0.55:
            p.z = -0.55 + (p.z + 0.55) * 0.12
        v.co = Vector((p.x * size[0] / 2, p.y * size[1] / 2, p.z * size[2] / 2))
    lo = min(v.co.z for v in b.verts)
    for v in b.verts:
        v.co.z -= lo
    me = bpy.data.meshes.new(name)
    b.to_mesh(me)
    b.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if mat:
        bm.assign(ob, mat)
    return ob


def sprig(name="Eucalyptus", length=0.24, leaves=15, leaf=(0.030, 0.026), base="#5d7566", bloom=0.65, bend=0.5, seed=1, stem="#7b5a45", tip=0.45, pointed=0.15):
    """A cut branch: a bending stem, paired leaves that shrink toward the tip, each cupped and turned its own way.
    Olive: leaf (.045,.009), pointed .9, base '#55613f'. Eucalyptus: the defaults. Grows along +X, lying at z ~ 0."""
    rnd = random.Random(seed)
    N = 40
    pts, a, z = [], 0.0, 0.0
    p = Vector((0, 0, 0.004))
    for i in range(N + 1):
        pts.append(p.copy())
        a += bend / N * (1 + 0.6 * math.sin(i * 0.4 + seed))
        z = 0.10 * math.sin(i / N * math.pi)
        p = p + Vector((math.cos(a), math.sin(a), z * 0.6)).normalized() * length / N
    rings = []
    for i, c in enumerate(pts):
        t = (pts[min(i + 1, N)] - pts[max(i - 1, 0)]).normalized()
        s = t.cross(Vector((0, 0, 1))).normalized()
        u = s.cross(t)
        rr = 0.0017 * (1 - 0.7 * i / N) * (1 + 0.12 * rnd.random())
        rings.append([tuple(c + s * rr * math.cos(k) + u * rr * math.sin(k)) for k in (2 * math.pi * j / 10 for j in range(10))])
    st = mesh(name + " stem", *loft(rings, flip=True), shade.stone(name + " bark", stem, 0.7, 4, 0.2))
    lm = shade.leaf(name + " leaf", base, 0.5, bloom)
    out = [st]
    for i in range(leaves):
        q = 0.10 + 0.9 * i / (leaves - 1)
        c = pts[int(q * N)]
        t = (pts[min(int(q * N) + 1, N)] - pts[max(int(q * N) - 1, 0)]).normalized()
        for sd in ((1, -1) if i < leaves - 1 else (0,)):
            k = (1 - (1 - tip) * q) * rnd.uniform(0.82, 1.14)
            L, W = leaf[0] * k, leaf[1] * k
            out_dir = (t * (0.45 + 0.4 * q) + t.cross(Vector((0, 0, 1))).normalized() * sd * 0.9 + Vector((0, 0, rnd.uniform(-0.05, 0.75)))).normalized()
            nrm = (Vector((0, 0, 1)) + Vector((rnd.gauss(0, 0.35), rnd.gauss(0, 0.35), 0))).normalized()
            s = out_dir.cross(nrm).normalized()
            nrm = s.cross(out_dir).normalized()
            vs, uv, fs = [], [], []
            nu, nv = 9, 16
            cup, curl = rnd.uniform(0.10, 0.45), rnd.uniform(-0.30, 0.35)
            for b in range(nv):
                y = b / (nv - 1)
                half = W / 2 * (math.sin(math.pi * y ** (0.72 + 0.2 * pointed)) ** (0.55 + 0.6 * pointed)) + 0.0002
                for a_ in range(nu):
                    x = a_ / (nu - 1) * 2 - 1
                    hh = cup * abs(x) ** 1.6 * half + curl * L * y * y * 0.35 + 0.0006 * math.sin(9 * y + 5 * x + i)
                    vs.append(tuple(c + out_dir * (0.0025 + L * y) + s * (x * half) + nrm * hh))
                    uv.append(((x + 1) / 2, y))
            for b in range(nv - 1):
                for a_ in range(nu - 1):
                    k0 = b * nu + a_
                    fs.append((k0, k0 + 1, k0 + nu + 1, k0 + nu))
            lo = min(v[2] for v in vs)
            if lo < 0.0006:
                vs = [(x, y, zz + max(0, 0.0006 - zz) * 1.0) for x, y, zz in vs]
            out.append(mesh(name + " leaf", vs, fs, lm, uv=uv))
    return out


def _citrus(r, seed, mat):
    """Round with a shallow dimple at the stem, a slightly flat seat and a very gentle unevenness."""
    b = bmesh.new()
    bmesh.ops.create_uvsphere(b, u_segments=96, v_segments=64, radius=1.0)
    off = Vector((seed * 7.3, seed * 3.1, 0))
    for v in b.verts:
        n = v.co.normalized()
        k = 1 + 0.022 * _fbm(n + off, 1.3, 2)
        q = math.acos(max(-1, min(1, n.z)))
        k -= 0.045 * math.exp(-((q / 0.20) ** 2)) + 0.05 * math.exp(-(((math.pi - q) / 0.35) ** 2))
        k += 0.006 * math.sin(math.atan2(n.y, n.x) * 9 + seed) * math.exp(-((q / 0.45) ** 2))
        v.co = n * r * k
        v.co.z *= 0.96
    lo = min(v.co.z for v in b.verts)
    for v in b.verts:
        v.co.z -= lo
    me = bpy.data.meshes.new("Orange")
    b.to_mesh(me)
    b.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    ob = bpy.data.objects.new("Orange", me)
    bpy.context.scene.collection.objects.link(ob)
    bm.assign(ob, mat)
    return ob


def orange(r=0.038, cut=False, seed=0, base="#e07a1a"):
    """Citrus: real pores, a green-brown calyx. cut=True: a half lying open, with wet segments and pith."""
    m = shade.Mat("Peel")
    v = m.coord()
    pore = m.remap(m.f("ADD", m.voronoi(v, 760), m.f("MULTIPLY", m.noise(v, 210, 3), 0.75)), 0.25, 0.85)
    b = bm.srgb(base)
    col = m.mix(m.noise(v, 28, 4), tuple(x * 0.82 for x in b), tuple(min(1, x * 1.08) for x in b))
    peel = m.done(m.bsdf(col, 0.36, m.bump(m.f("ADD", pore, m.f("MULTIPLY", m.noise(v, 60, 3), 0.8)), 0.0005, 0.75), Subsurface_Weight=0.25, Subsurface_Radius=(1, 0.4, 0.1), Subsurface_Scale=0.004, Specular_IOR_Level=0.45))
    ob = _citrus(r, seed, peel)
    if not cut:
        cal = lathe("Calyx", [(0, 0.0012), (0.0022, 0.0010), (0.0034, 0.0002), (0.0036, -0.0006)], shade.stone("Calyx", "#5c5a33", 0.8, 3), 20)
        cal.location = (0, 0, max(v.co.z for v in ob.data.vertices if math.hypot(v.co.x, v.co.y) < 0.004) - 0.0004)
        return [ob, cal]
    b2 = bmesh.new()
    b2.from_mesh(ob.data)
    bmesh.ops.bisect_plane(b2, geom=b2.verts[:] + b2.edges[:] + b2.faces[:], plane_co=(0, 0, r * 0.97), plane_no=(0, 0, 1), clear_outer=True)
    b2.to_mesh(ob.data)
    b2.free()
    # the cut face is built, not painted: juice sacs lie along the radius and bulge, membranes stand between the
    # segments, the pith is torn. Masks go to the shader as attributes.
    from .nature import _fbm3
    rng = np.random.default_rng(seed + 11)
    nr, na, k = 170, 900, 9 + seed % 3
    A, Q = np.meshgrid(np.linspace(0, 2 * math.pi, na, endpoint=False), np.linspace(0, 1, nr), indexing="ij")
    X, Y = Q * np.cos(A), Q * np.sin(A)

    def fb(fr, oc=3, off=0.0):
        return _fbm3(np.stack([X, Y, 0 * X + off + seed], -1).reshape(-1, 3), fr, oc).reshape(na, nr) - 0.5
    walls = np.cumsum(rng.uniform(0.62, 1.38, k))
    walls = walls / walls[-1] * 2 * math.pi + rng.uniform(0, 1)
    core = np.array([rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03)])
    AA = np.arctan2(Y - core[1], X - core[0]) + 0.26 * fb(2.2, 2) + 0.05 * fb(9, 2, 5)
    gap = np.abs((AA[..., None] - walls + math.pi) % (2 * math.pi) - math.pi) * np.maximum(Q, 0.02)[..., None]
    wd = gap.min(-1)
    side = np.argmin(np.where(((AA[..., None] - walls) % (2 * math.pi)) >= 0, (AA[..., None] - walls) % (2 * math.pi), 9), -1)
    clip = np.clip
    memb = (1 - clip((wd - 0.0010 - 0.010 * clip(fb(5, 3) + 0.42, 0, 1) - 0.014 * clip((Q - 0.74) / 0.12, 0, 1)) / 0.009, 0, 1)) * (0.45 + 0.55 * clip(0.5 + 1.6 * fb(4, 3, 9), 0, 1))  # skin, not chalk: it glows through and thickens at the rind
    rind = clip((Q - (0.880 + 0.045 * fb(5, 4) + 0.030 * np.exp(-(wd / 0.05) ** 2) * -1)) / 0.018, 0, 1)
    heart = 1 - clip((np.hypot(X - core[0], Y - core[1]) - 0.055 - 0.08 * (fb(7, 3) + 0.5)) / 0.02, 0, 1)
    pith = np.maximum(np.maximum(memb, rind), heart)
    # sacs: long cells in (angle, radius), narrower towards the middle, each at its own height
    u, vv = AA * 15 + 0.7 * fb(6, 2, 4), Q * 6.5 + 1.1 * fb(4, 2, 8)
    best, second, cid = np.full(Q.shape, 9.0), np.full(Q.shape, 9.0), np.zeros(Q.shape)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            gu, gv = np.floor(u) + di, np.floor(vv) + dj
            h1 = np.modf(np.abs(np.sin(gu * 127.1 + gv * 311.7 + side * 74.7) * 43758.5453))[0]
            h2 = np.modf(np.abs(np.sin(gu * 269.5 + gv * 183.3 + side * 21.3) * 43758.5453))[0]
            d = np.hypot(u - gu - h1, (vv - gv - h2) * 0.8)
            nearer = d < best
            second = np.where(nearer, best, np.minimum(second, d))
            best, cid = np.where(nearer, d, best), np.where(nearer, h2, cid)
    bulge = clip((second - best) / 0.55, 0, 1) ** 0.6
    H = (1 - pith) * (0.00035 * bulge + 0.0007 * cid * (0.4 + fb(5, 3, 6)) - 0.0004) + pith * (0.0004 + 0.0007 * fb(26, 4)) + 0.0010 * fb(2.2, 2)
    H = H * clip((1 - Q) / 0.02, 0, 1) - 0.0006 * clip((Q - 0.985) / 0.015, 0, 1)
    P = np.stack([X * r * 0.997, Y * r * 0.997, H + r * 0.97], -1).reshape(-1, 3)
    idx = lambda i, j: (i % na) * nr + j  # noqa: E731
    f = shade.Mat("Cut face")

    def attr(name):
        n = f.n("Attribute")
        n.attribute_name = name
        return n.outputs["Fac"]
    pi, ce, pe = attr("pith"), attr("cell"), attr("peel")
    juice = f.mix(ce, (0.80, 0.20, 0.008), (0.98, 0.43, 0.045))
    col = f.mix(pi, juice, f.mix(f.noise(f.coord(), 240, 4), (0.82, 0.52, 0.20), (0.90, 0.72, 0.42)))
    col = f.mix(pe, col, b)
    fm = f.done(f.bsdf(col, f.f("ADD", 0.16, f.f("MULTIPLY", pi, 0.45)), f.bump(f.noise(f.coord(), 900, 4), 0.00006, 0.5), Subsurface_Weight=0.85, Subsurface_Radius=(1, 0.40, 0.08), Subsurface_Scale=0.007, Specular_IOR_Level=0.5, Coat_Weight=f.f("SUBTRACT", 1.0, f.f("MULTIPLY", pi, 0.7)), Coat_Roughness=0.03))
    face = mesh("Cut face", [tuple(p) for p in P], [(idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1))[::-1] for i in range(na) for j in range(nr - 1)], fm)
    for name, val in (("pith", pith), ("cell", clip(0.25 + 0.6 * cid * bulge + 0.4 * fb(3, 2, 2), 0, 1)), ("peel", clip((Q - 0.962) / 0.008, 0, 1))):
        face.data.attributes.new(name, "FLOAT", "POINT").data.foreach_set("value", val.astype(np.float32).ravel())
    return [ob, face]


def book(w=0.15, d=0.21, h=0.022, cover="#7d3b2b", seed=0):
    """A clothbound book lying flat: boards overhang the page block, a rounded spine, uneven pages."""
    c = shade.stone("Bookcloth", cover, 0.85, 3, 0.15)
    t = 0.0026
    out = [block("Back board", w, d, t, 0.001, 0.0006, c), block("Front board", w, d, t, 0.001, 0.0006, c, z=h - t)]
    pg = shade.Mat("Pages")
    q = pg.noise(pg.coord((2, 2, 5200)), 1.0, 2)
    sig = pg.noise(pg.coord((3, 3, 1150)), 1.0, 3, 0.6)                    # the sewn gatherings: bands you still see when the single sheets have blurred
    stain = pg.remap(pg.noise(pg.coord(), 45, 3), 0.42, 0.72)
    tone = pg.mix(pg.f("ADD", pg.f("MULTIPLY", q, 0.45), pg.f("MULTIPLY", pg.remap(sig, 0.32, 0.68), 0.55)), (0.40, 0.33, 0.23), (0.80, 0.74, 0.62))
    pm = pg.done(pg.bsdf(pg.mix(pg.f("MULTIPLY", stain, 0.35), tone, (0.55, 0.42, 0.26)), 0.85, pg.bump(pg.f("ADD", q, pg.f("MULTIPLY", sig, 2.0)), 0.0005, 0.9)))
    pages = block("Pages", w - 0.007, d - 0.008, h - 2 * t, 0.0005, 0.0003, pm, z=t)
    pages.location.x = 0.0025
    sp = [[(-w / 2 - 0.0035 * math.sin(math.pi * k / 10), y, h * k / 10) for k in range(11)] + [(-w / 2 + 0.002, y, h * k / 10) for k in range(10, -1, -1)] for y in (-d / 2, d / 2)]
    spine = mesh("Spine", *loft(sp), c)
    bm.smooth(spine, 40)
    return out + [pages, spine]


def drops(ob, n=2600, r=(0.00022, 0.0021), seed=0, mat=None, runs=6, zmax=None, clear=None, patchy=0.6):
    """Condensation on a product (patchy 0-1: how much it gathers in fields, with nearly bare glass between): beads of many sizes that keep apart, flattened by the wall, sagging a little, and a
    few that ran and left a clean track. Rays decide where the surface is, so it works on any closed shape."""
    from mathutils.bvhtree import BVHTree

    rnd = random.Random(seed)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    tree = BVHTree.FromObject(ob, dg)
    ev = ob.evaluated_get(dg)
    bb = [Vector(c) for c in ev.bound_box]
    lo = Vector((min(c.x for c in bb), min(c.y for c in bb), min(c.z for c in bb)))
    hi = Vector((max(c.x for c in bb), max(c.y for c in bb), max(c.z for c in bb)))
    R = max(hi.x - lo.x, hi.y - lo.y)
    cx, cy = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2
    tracks = [(rnd.uniform(0, 2 * math.pi), rnd.uniform(0.25, 0.85), rnd.uniform(0.0016, 0.0026)) for _ in range(runs)]
    base = bmesh.new()
    bmesh.ops.create_icosphere(base, subdivisions=3, radius=1.0)
    bv = np.array([v.co[:] for v in base.verts])
    bf = np.array([[v.index for v in f.verts] for f in base.faces])
    base.free()
    V, F, kept, cell = [], [], {}, r[1] * 2

    def add(pt, nn, rad, sag=0.0, flat=0.34):
        up = Vector((0, 0, 1))
        side = up.cross(nn)
        side = side.normalized() if side.length > 0.05 else Vector((1, 0, 0))
        dn = nn.cross(side).normalized()
        M = np.array([side[:], dn[:], nn[:]])
        q = bv.copy()
        w = 1 + 0.18 * np.sin(q[:, 0] * 2.1 + rnd.random() * 6) * (rad / r[1])
        q[:, 0] *= rad * w
        q[:, 1] *= rad * (1 + sag) * np.where(q[:, 1] * dn.z < 0, 1 + sag, 1.0)
        q[:, 2] = np.where(q[:, 2] > 0, q[:, 2], q[:, 2] * 0.15) * rad * flat
        k = sum(len(x) for x in V)
        V.append(q @ M + np.array(pt[:]))
        F.append(bf + k)

    tries = 0
    while len(V) < n and tries < n * 30:
        tries += 1
        a, z = rnd.uniform(0, 2 * math.pi), rnd.uniform(lo.z, zmax or hi.z)
        o = Vector((cx + R * 2 * math.cos(a), cy + R * 2 * math.sin(a), z))
        hit = tree.ray_cast(o, Vector((cx, cy, z)) - o)
        if hit[0] is None:
            continue
        p, nn = hit[0], hit[1]
        if nn.dot(o - p) < 0:
            nn = -nn
        thick = mnoise.noise(Vector(p) * (1.1 / R) * 3 + Vector((seed * 7.3, 0, 0))) + 0.4 * mnoise.noise(Vector(p) * (9 / R))
        if rnd.random() < patchy * (1 - max(0.0, min(1.0, 0.55 + 1.6 * thick))):
            continue
        rad = r[0] + (r[1] - r[0]) * rnd.random() ** 6.5
        hz = (z - lo.z) / (hi.z - lo.z)
        if any(abs((a - ta + math.pi) % (2 * math.pi) - math.pi) * R / 2 < tw and hz > 1 - tl for ta, tl, tw in tracks) and rad > r[0] * 1.3:
            continue
        key = (int(p.x // cell), int(p.y // cell), int(p.z // cell))
        if any((p - q).length < (rad + s) * 0.96 for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1) for q, s in kept.get((key[0] + dx, key[1] + dy, key[2] + dz), ())):
            continue
        kept.setdefault(key, []).append((p, rad))
        add(p, nn, rad, 0.12 * rad / r[1])
    for ta, tl, tw in tracks:
        z = hi.z - (hi.z - lo.z) * tl
        o = Vector((cx + R * 2 * math.cos(ta), cy + R * 2 * math.sin(ta), z))
        hit = tree.ray_cast(o, Vector((cx, cy, z)) - o)
        if hit[0]:
            add(hit[0], hit[1] if hit[1].dot(o - hit[0]) > 0 else -hit[1], tw * 0.9, 0.28, 0.6)
    me = bpy.data.meshes.new("Drops")
    vv, ff = np.concatenate(V), np.concatenate(F)
    me.from_pydata(vv.tolist(), [], ff.tolist())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o2 = bpy.data.objects.new("Drops", me)
    bpy.context.scene.collection.objects.link(o2)
    o2.matrix_world = ob.matrix_world.copy()
    bm.assign(o2, mat or shade.water_drops())
    return o2


def scatter(makers, n, area, avoid=(), seed=0, z=0.0, size=(0.6, 1.4), clump=0.0):
    """Debris on a flat floor: `makers` are finished objects used as sources (linked copies), `area` (x0, x1, y0, y1),
    `avoid` [(x, y, r)] keeps the hero clear. clump 0-1 gathers it in drifts. Sources are moved out of sight."""
    rnd = random.Random(seed)
    cl = [(rnd.uniform(area[0], area[1]), rnd.uniform(area[2], area[3])) for _ in range(max(2, n // 25))]
    out = []
    for _ in range(n):
        src = rnd.choice(makers)
        for _t in range(20):
            if rnd.random() < clump:
                c = rnd.choice(cl)
                s = 0.10 * max(area[1] - area[0], area[3] - area[2])
                x, y = rnd.gauss(c[0], s), rnd.gauss(c[1], s)
            else:
                x, y = rnd.uniform(area[0], area[1]), rnd.uniform(area[2], area[3])
            if all(math.hypot(x - ax, y - ay) > ar for ax, ay, ar in avoid):
                break
        else:
            continue
        o = bpy.data.objects.new(src.name, src.data)
        bpy.context.scene.collection.objects.link(o)
        k = size[0] + (size[1] - size[0]) * rnd.random() ** 2
        o.location, o.scale, o.rotation_euler = (x, y, z), (k, k, k), (0, 0, rnd.uniform(0, 6.283))
        out.append(o)
    for m in makers:
        m.hide_render = True
        m.location.z -= 50
    return out


# ------------------------------------------------------------------------------------------------ more products


def pump(body="#dfe5df", head="#1c1d1e", brand="NAME", line="hand wash  300 ml", r=0.034, h=0.135):
    """A pump bottle: matte body, a ribbed collar, a pump head with a bent spout and a visible stem."""
    b = shade.soft_touch("Pump body", body, 0.42)
    hd = shade.soft_touch("Pump head", head, 0.32)
    bod = lathe("Pump bottle", [(0, 0.0016), (r - 0.008, 0.0012), (r - 0.005, 0.0), (r - 0.0014, 0.0010), (r, 0.0045), (r, h - 0.016), (r - 0.0015, h - 0.0095), (r - 0.0065, h - 0.0045), (0.0165, h - 0.0010), (0.0140, h + 0.0006), (0.0132, h + 0.0030), (0, h + 0.0030)], b)
    z = h + 0.0014
    col = lathe("Collar", [(0, z), (0.0148, z), (0.0152, z + 0.0006), (0.0152, z + 0.0122), (0.0145, z + 0.0130), (0.0085, z + 0.0140), (0.0080, z + 0.0200), (0.0070, z + 0.0207), (0, z + 0.0207)], hd)
    ribs = []
    for i in range(44):
        o = block("Rib", 0.0009, 0.0009, 0.0106, 0.0004, 0.0002, hd, z=z + 0.0010)
        a = 2 * math.pi * i / 44
        o.location = (0.0153 * math.cos(a), 0.0153 * math.sin(a), 0)
        ribs.append(o)
    stem = lathe("Stem", [(0, z + 0.019), (0.0042, z + 0.019), (0.0042, z + 0.034), (0, z + 0.034)], hd, 48)
    zt = z + 0.0335
    top = lathe("Actuator", [(0, zt - 0.0050), (0.0078, zt - 0.0050), (0.0088, zt - 0.0042), (0.0092, zt), (0.0092, zt + 0.0072), (0.0082, zt + 0.0086), (0.0050, zt + 0.0093), (0, zt + 0.0094)], hd, 96)
    sp = bm.tube("Spout", [(-0.004, 0, zt + 0.0046), (-0.016, 0, zt + 0.0050), (-0.030, 0, zt + 0.0044), (-0.0365, 0, zt + 0.0020), (-0.0385, 0, zt - 0.0035)], 0.0036, hd)
    ink = shade.ink("Ink", "#2c312d", 0.6)
    return [bod, col, stem, top, sp] + ribs + stick([text(brand, 0.0082, ink, (0, 0, h * 0.56), wrap_r=r, spacing=1.3), text(line, 0.0029, ink, (0, 0, h * 0.44), wrap_r=r, spacing=1.12)], bod)


def carton(colour="#e9e2d6", brand="NAME", lines=None, image=None, ink="#2c2a26", w=0.046, d=0.046, h=0.118, side=None, seed=0):
    """A folding carton: board half a millimetre thick, pressed creases, walls that bow a hair, a lid tucked in with
    its slit and pale cut edge showing. image: artwork for the front (its shape = w x h). side: small print, right."""
    rng = np.random.default_rng(seed)
    m = shade.Mat("Carton")
    v, b = m.coord(), bm.srgb(colour)
    fib = m.noise(v, 1900, 3, 0.6)
    col = m.mix(fib, tuple(x * 0.95 for x in b), tuple(min(1, x * 1.03) for x in b))
    if image:
        t = m.n("TexImage", extension="EXTEND")
        t.image = bpy.data.images.load(os.path.abspath(image))
        m.L.new(m.n("UVMap").outputs[0], t.inputs[0])
        front = m.f("LESS_THAN", m.xyz(m.n("TexCoord").outputs["Normal"])[1], -0.7)
        col = m.mix(front, col, t.outputs[0])
    board = m.done(m.bsdf(col, m.f("ADD", 0.46, m.f("MULTIPLY", m.noise(v, 60, 3), 0.08)), m.bump(m.f("ADD", m.f("MULTIPLY", fib, 0.3), m.noise(v, 40, 2)), 0.00025, 0.7), Specular_IOR_Level=0.4))
    raw = shade.paper("Cut edge", "#efe9dc", 0.9, 0)
    c, top = 0.0008, h - 0.0005
    n_side, nz = 25, 60  # points along each wall, and up it

    def ring(z, grow=0.0):
        q = z / h
        out = []
        for k, (L, D) in enumerate(((w, d), (d, w), (w, d), (d, w))):
            bow = bows[k] * math.sin(math.pi * min(1, max(0, q)))
            for i in range(n_side):
                u = -L / 2 + c + (L - 2 * c) * i / (n_side - 1)
                y = -D / 2 - bow * math.cos(math.pi * u / L) - grow
                a = math.pi / 2 * k
                out.append((u * math.cos(a) - y * math.sin(a), u * math.sin(a) + y * math.cos(a), z))
            for i in range(1, 6):  # the crease: board folds round a radius, and its skin stands a hair proud
                f, a = math.pi / 2 * i / 6, math.pi / 2 * k
                rr = c * 1.06
                u, y = L / 2 - c + rr * math.sin(f), -D / 2 + c - rr * math.cos(f)
                out.append((u * math.cos(a) - y * math.sin(a), u * math.sin(a) + y * math.cos(a), z))
        return out

    bows = rng.uniform(0.00015, 0.00055, 4)
    zs = [0.0, 0.0003] + [0.0003 + (top - 0.0003) * i / nz for i in range(1, nz + 1)]
    vs, fs = loft([ring(z, -0.0003 if z == 0 else 0) for z in zs], cap=False)
    n = 4 * (n_side + 5)
    fs.append(tuple(reversed(range(n))))
    uv = [(p[0] / w + 0.5, p[2] / h) for p in vs]
    box = mesh("Carton", vs, fs, board, uv=uv)
    so = box.modifiers.new("Board", "SOLIDIFY")
    so.thickness, so.offset = 0.0005, -1
    bm.apply_modifiers(box)
    bm.smooth(box, 35)
    # the lid folds over from the back wall, so it sits proud at the front by a hair and leaves a slit at three edges
    g, nx, ny = 0.00035, 16, 16
    LV = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = (i / nx - 0.5) * (w - 2 * g), -d / 2 + 0.0007 + (d - 0.0008) * j / ny
            LV.append((x, y, h - 0.0002 + 0.00045 * (1 - j / ny) + 0.0005 * math.sin(math.pi * i / nx) * math.sin(math.pi * j / ny)))
    LF = [(k, k + 1, k + nx + 2, k + nx + 1) for j in range(ny) for k in range(j * (nx + 1), j * (nx + 1) + nx)]
    lid = mesh("Carton lid", LV, LF, board, uv=[(0.5, 0.99)] * len(LV))
    lid.data.materials.append(raw)
    so = lid.modifiers.new("Board", "SOLIDIFY")
    so.thickness, so.offset, so.material_offset_rim = 0.0005, -1, 1
    bm.apply_modifiers(lid)
    bm.smooth(lid, 35)
    out = [box, lid]
    im = shade.ink("Ink", ink, 0.5)
    pr = []
    if not image:
        for t, sz, z in lines or [(brand, w * 0.155, h * 0.70), ("daily serum", w * 0.066, h * 0.61), ("30 ml", w * 0.055, h * 0.09)]:
            pr.append(text(t, sz, im, (0, -d / 2 - 0.002, z), spacing=1.15))
    for k, t in enumerate(side or ("Apply three drops to clean", "skin, morning and evening.", "Shake before use. Keep away", "from light and heat.")):
        pr.append(text(t, w * 0.058, im, (w / 2 + 0.002, 0, h * 0.60 - k * w * 0.105), rot=(90, 0, 90), spacing=1.05))
    return out + stick(pr, box)


def dropper(tint="#8a4a16", density=170, brand="NAME", lines=None, label_paper="#efe9dd", serum="#d9a24a", cap="#141414", r=0.0165, h=0.066, frosted=0.0):
    """A dropper bottle: tinted glass with a thick foot, liquid, a glass pipette inside, ribbed collar, rubber bulb."""
    outer = [(0, 0.0018), (r * 0.72, 0.0010), (r * 0.84, 0.0), (r * 0.94, 0.0006), (r, 0.0032), (r, 0.010)] + rounded([(r, h - 0.0165), (r * 0.985, h - 0.0135), (r * 0.915, h - 0.0098), (r * 0.76, h - 0.0067), (0.0094, h - 0.0053)]) + [(0.0083, h - 0.0048), (0.0080, h - 0.0036), (0.0080, h), (0.0062, h + 0.0001)]
    inner = [(0.0059, h - 0.0004), (0.0060, h - 0.0055)] + rounded([(0.0074, h - 0.0072), (r * 0.64, h - 0.0090), (r * 0.77, h - 0.0117), (r * 0.845, h - 0.0150), (r * 0.86, h - 0.0190)]) + [(r * 0.86, 0.0100), (r * 0.78, 0.0068), (r * 0.55, 0.0060), (0, 0.0066)]
    glass = revolve("Dropper glass", outer + inner, shade.glass("Dropper glass", tint, density, rough=frosted, smears=0.03, wave=0.35))
    e, lv = 0.00015, h * 0.70
    liq = revolve("Liquid", [(0, 0.0066 - e), (r * 0.55, 0.0060 - e), (r * 0.78 + e, 0.0068 - e), (r * 0.86 + e, 0.0100), (r * 0.86 + e, lv + 0.0005), (r * 0.83, lv), (0, lv)], shade.liquid("Liquid", serum, 60, 1.40), sharp=35)
    pip = revolve("Pipette", [(0.0008, 0.0085), (0.0013, 0.0085), (0.0026, 0.0150), (0.0034, 0.0200), (0.0034, h), (0.0022, h), (0.0022, 0.0205), (0.0017, 0.0150), (0.0008, 0.0085)], shade.glass("Pipette", (1, 1, 1), 0, smears=0.0), 64)
    cm = shade.gloss("Collar", cap, 0.16)
    z = h - 0.0030
    col = revolve("Collar", [(0.0082, z), (0.0104, z), (0.0106, z + 0.0004), (0.0106, z + 0.0118), (0.0101, z + 0.0126), (0.0072, z + 0.0129), (0.0070, z + 0.0125)], cm, 160, 35)
    ribs = []
    for i in range(48):
        a = 2 * math.pi * i / 48
        o = block("Rib", 0.0007, 0.0007, 0.0102, 0.0003, 0.0002, cm, z=z + 0.0008)
        o.location = (0.0106 * math.cos(a), 0.0106 * math.sin(a), 0)
        ribs.append(o)
    b = z + 0.0124
    bulb = lathe("Bulb", [(0, b), (0.0068, b), (0.0072, b + 0.0006), (0.0070, b + 0.0022), (0.0062, b + 0.0040), (0.0059, b + 0.0075), (0.0063, b + 0.0140), (0.0062, b + 0.0205), (0.0050, b + 0.0248), (0.0028, b + 0.0268), (0, b + 0.0273)], shade.soft_touch("Rubber", cap, 0.62), 96)
    z0, z1 = h * 0.13, h * 0.70
    ls = lines or [(brand, 0.0056, (z1 - z0) * 0.66), ("daily serum", 0.0024, (z1 - z0) * 0.48), ("30 ml", 0.0020, (z1 - z0) * 0.10)]
    return [glass, liq, pip, col, bulb] + ribs + label(r, z0, z1, r * 3.6, None, ls, label_paper)


def tube(body="#d7cdbd", cap="#f1ede4", brand="NAME", line="hand cream  75 ml", ink="#2f2b26", r=0.0185, h=0.135, squeeze=0.35, seed=0):
    """A squeeze tube standing on its cap: round at the shoulder, flat at the crimp, soft dents where a thumb pressed."""
    zc = 0.022
    m = shade.soft_touch("Tube", body, 0.27)
    n, nz, W = 160, 120, math.pi * r / 2
    off = Vector((seed * 3.7, 1.3, 5.1))
    rings = []
    for q in [0.93 * j / nz for j in range(nz)] + [0.93 + 0.07 * j / 40 for j in range(41)]:
        z = zc + 0.0015 + (h - zc - 0.0015) * q
        f = min(1, q / 0.93)
        a, b = r + (W - r) * f ** 1.25, r * max(0.0, 1 - f ** 1.7) + 0.00045
        ring = []
        for i in range(n):
            t = 2 * math.pi * i / n
            x, y = a * math.cos(t), b * math.sin(t)
            p = Vector((x * 34, (1 if y > 0 else -1) * 0.8, z * 26)) + off
            dent = squeeze * 0.0032 * (mnoise.noise(p) + 0.45 * mnoise.noise(p * 2.3)) * math.sin(math.pi * min(1, q / 0.93)) * abs(math.sin(t))
            crim = 0.00016 * math.sin((z - h) * 2 * math.pi / 0.0021 + 0.5 * math.sin(x * 260)) * (0.6 + 0.8 * mnoise.noise(Vector((x * 160, z * 90, 4)))) if q > 0.93 else 0.0
            wave = 0.0006 * math.sin(x * 95 + seed) * max(0, (q - 0.55) / 0.45)
            ring.append((x, y + math.copysign(dent, y) + crim * (1 if y > 0 else -1) + wave, z))
        rings.append(ring)
    bod = mesh("Tube", *loft(rings), m)
    bm.smooth(bod, 50)
    cm = shade.gloss("Tube cap", cap, 0.20)
    cp = revolve("Tube cap", [(0, 0.0003), (r * 0.90, 0.0), (r * 0.96, 0.0004), (r * 0.99, 0.0014), (r * 1.01, zc - 0.0008), (r * 0.995, zc), (r * 0.90, zc + 0.0002), (0, zc + 0.0002)], cm, 160, 40)
    seam = revolve("Neck", [(0, zc), (r * 0.93, zc), (r * 0.93, zc + 0.0022), (0, zc + 0.0022)], m, 120, 40)
    im = shade.ink("Ink", ink, 0.45)
    H = h - zc
    pr = [text(brand, 0.0088, im, (0, -r * 1.3, zc + H * 0.52), spacing=1.25), text(line, 0.0030, im, (0, -r * 1.3, zc + H * 0.42), spacing=1.1)]
    for t in pr:  # enough points to follow the dents
        g = bmesh.new()
        g.from_mesh(t.data)
        bmesh.ops.triangulate(g, faces=g.faces)
        for _ in range(6):
            long = [x for x in g.edges if x.calc_length() > 0.0007]
            if not long:
                break
            bmesh.ops.subdivide_edges(g, edges=long, cuts=1)
            bmesh.ops.triangulate(g, faces=[x for x in g.faces if len(x.verts) > 3])
        g.to_mesh(t.data)
        g.free()
    return [bod, cp, seam] + stick(pr, bod, along=(0, 1, 0))


def flame_material(ev=None):
    """A candle's flame as light that only adds: the wick shows through its foot and two flames that touch become one.
    ev: the exposure the picture is seen at (default: the scene's now); build it after the exposure is set, the
    strengths are chosen for what the viewer sees. On a round body |N.V| stands for the depth of hot gas behind a pixel:
    a cream core where it is deep, a thin amber skin, a clear foot with a trace of blue, a tip that dies out."""
    sc = bpy.context.scene
    ev = sc.view_settings.exposure if ev is None else ev
    sc.cycles.transparent_max_bounces = max(32, sc.cycles.transparent_max_bounces)
    m = shade.Mat("Flame")
    q = m.n("Attribute", attribute_name="q").outputs["Fac"]
    w = m.n("LayerWeight")
    w.inputs[0].default_value = 0.5
    k = m.f("MAXIMUM", m.f("SUBTRACT", 1.0, w.outputs["Facing"]), 1e-4)
    lp = m.n("LightPath")  # seen by the lens, in reflections and through glass; the lamp lights the room, so no noise
    see = m.f("MAXIMUM", m.f("MAXIMUM", lp.outputs["Is Camera Ray"], lp.outputs["Is Glossy Ray"]), lp.outputs["Is Transmission Ray"])
    see = m.f("MULTIPLY", see, 2.0 ** -ev)

    def mul(*x):
        return x[0] if len(x) == 1 else m.f("MULTIPLY", x[0], mul(*x[1:]))

    u = m.f("ADD", q, m.f("MULTIPLY", m.f("SUBTRACT", 1.0, k), 0.13))
    core = mul(7.0, see, m.f("POWER", m.remap(u, 0.14, 0.62), 1.5), m.remap(q, 0.62, 1.0, 1.0, 0.07), m.f("POWER", k, 3.4))
    skin = mul(1.5, see, m.remap(u, 0.06, 0.44), m.remap(q, 0.70, 1.0, 1.0, 0.4), m.f("POWER", k, 1.25))
    blue = mul(0.08, see, m.remap(u, 0.04, 0.34, 1.0, 0.0), m.remap(m.f("SUBTRACT", 1.0, k), 0.0, 1.0, 0.3, 1.0), m.f("POWER", k, 0.5), m.remap(q, 0.0, 0.05))
    out = m.n("BsdfTransparent").outputs[0]
    for power, col in ((core, (1.0, 0.58, 0.13, 1)), (skin, (1.0, 0.44, 0.03, 1)), (blue, (0.10, 0.26, 1.0, 1))):
        e = m.n("Emission")
        e.inputs[0].default_value = col
        m.set(e.inputs[1], power)
        x = m.n("AddShader")
        m.L.new(out, x.inputs[0])
        m.L.new(e.outputs[0], x.inputs[1])
        out = x.outputs[0]
    return m.done(out)


def flame(h=0.024, r=0.0027, tip=(0.0, 0.0), foot=(0.0, 0.0), t=0.0, mat=None, ob=None, seed=0.0):
    """A calm flame, its root at the object's origin: h tall, r its widest half width (about 1 to 4.5), tip and foot pull its
    ends aside. In a film call it on every frame with ob=the flame and t=seconds: a slow wave climbs it, strongest at the
    tip. Put the root just under the top of the wick. Two that touch (a match lighting a wick) share one tip."""
    rows, n = 44, 40
    q = (np.linspace(0, 1, rows)[:, None]) ** 1.35
    a = np.linspace(0, 2 * math.pi, n + 1)[:-1][None]
    R = r * (1 - np.exp(-q / 0.085)) ** 0.75 * np.clip(1 - np.clip((q - 0.32) / 0.68, 0, 1) ** 1.75, 0, 1) ** 0.92
    R = R * (1 + 0.05 * q * np.sin(7 * q - 10.5 * t + seed)) + 2e-5
    x = R * np.cos(a) + tip[0] * q ** 2 + foot[0] * (1 - q) ** 2 + 0.09 * r * q ** 1.5 * np.sin(5.2 * q - 7.9 * t + seed)
    y = R * np.sin(a) + tip[1] * q ** 2 + foot[1] * (1 - q) ** 2 + 0.07 * r * q ** 1.5 * np.sin(4.6 * q - 6.7 * t + seed + 2)
    P = np.stack([x, y, h * q + 0 * a], -1).reshape(-1, 3)
    if ob is None:
        F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(rows - 1) for i in range(n)]
        ob = mesh("Flame", P.tolist(), F, mat or flame_material())
        ob.data.attributes.new("q", "FLOAT", "POINT").data.foreach_set("value", np.repeat(q[:, 0], n).astype(np.float32))
        ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
        ob.visible_shadow = False
    ob.data.vertices.foreach_set("co", P.astype(np.float32).ravel())
    ob.data.update()
    return ob


def candle(vessel="#7c8a80", brand="NAME", r=0.040, h=0.088, lit=True, wax="#f3dfcd"):
    """A candle in a glazed vessel: a melted pool round a burnt wick, and, lit, a flame with its own light."""
    ves = lathe("Vessel", [(0, 0.0010), (r - 0.006, 0.0008), (r - 0.003, 0.0), (r - 0.0006, 0.0012), (r, 0.005), (r, h - 0.002), (r - 0.0008, h - 0.0004), (r - 0.0020, h), (r - 0.0032, h - 0.0004), (r - 0.0040, h - 0.002), (r - 0.0040, 0.008), (0, 0.007)], shade.ceramic("Vessel", vessel, 0.45, 0.3, 0.0))
    z = h - 0.0075
    ri = r - 0.0039
    inner = lathe("Inner glaze", [(r - 0.0022, h + 0.00004), (r - 0.0033, h - 0.0003), (r - 0.00412, h - 0.002), (r - 0.00412, z - 0.004)], shade.ceramic("Inner glaze", "#e6dccb", 0.35, 0.3, 0.2))
    w = lathe("Wax", [(0, z - 0.0020), (0.012, z - 0.0017), (0.019, z - 0.0006), (0.024, z), (ri - 0.002, z + 0.0002), (ri, z + 0.0012), (ri, z - 0.02), (0, z - 0.02)], shade.wax("Wax", wax))
    pool = lathe("Melt", [(0, z - 0.00085), (0.0185, z - 0.00085), (0.0200, z - 0.0004)], shade.gloss("Melt", "#e6c795", 0.03, 0.15))
    for p in pool.data.vertices:  # the wet edge wanders
        a = math.atan2(p.co.y, p.co.x)
        k = 1 + 0.035 * math.sin(2 * a + 1) + 0.022 * math.sin(5 * a) + 0.012 * math.sin(9 * a + 2)
        p.co.x, p.co.y = p.co.x * k, p.co.y * k
    wick = bm.tube("Wick", [(0, 0, z - 0.003), (0.0002, 0, z + 0.004), (0.0014, 0.0002, z + 0.0085), (0.0030, 0.0004, z + 0.0105)], 0.0008, shade.soft_touch("Burnt wick", "#0c0907", 0.95))
    out = [ves, inner, w, pool, wick]
    ink = shade.ink("Ink", "#efe9dc", 0.6)
    out += stick([text(brand, 0.0070, ink, (0, 0, h * 0.50), wrap_r=r, spacing=1.35)], ves)
    if lit:
        fz = z + 0.0050  # the flame wraps the top half of the wick: its foot is below the tip
        H = 0.024
        fl = flame(H, 0.0027, tip=(0.0011, 0.0))
        fl.location = (0.0020, 0, fz)
        out.append(fl)
        lamp = bm.point_light("Candle light", (0, 0, fz + H * 0.6), 0.30, 2000, 0.004)
        out.append(lamp)
    return out


def phone(body=(0.33, 0.34, 0.36), w=0.0716, h=0.1476, d=0.0078, screen=None, glow=2.0, clock="9:41", date="Tuesday 14 May"):
    """A slab phone standing upright, screen to the camera (-Y): metal band with antenna breaks, glass both sides,
    camera island behind. screen: a picture file for the display; without one, a lock screen with a wallpaper, the time and the date."""
    band = shade.metal("Band", body, 0.24, tooth=0.5)
    vs, fs = loft([[(x * (1 - 2 * q / w), y, z * (1 - 2 * q / h) + h / 2) for x, z in outline(w, h, 0.0115, 14)] for q, y in ((0.0009, -d / 2), (0.00025, -d / 2 + 0.0004), (0, -d / 2 + 0.0011), (0, d / 2 - 0.0011), (0.00025, d / 2 - 0.0004), (0.0009, d / 2))])
    bd = mesh("Phone band", vs, fs, band)
    bm.smooth(bd, 40)
    m = shade.Mat("Display")
    p = m.xyz(m.coord())
    if screen:
        t = m.n("TexImage")
        t.image = bpy.data.images.load(screen)
        c = m.n("CombineXYZ")
        m.set(c.inputs[0], m.f("ADD", m.f("DIVIDE", p[0], w - 0.004), 0.5))
        m.set(c.inputs[1], m.f("DIVIDE", m.f("SUBTRACT", p[2], 0.002), h - 0.004))
        m.L.new(c.outputs[0], t.inputs[0])
        col = t.outputs[0]
    else:
        q = m.f("DIVIDE", p[2], h)  # a wallpaper of ridges in haze, each nearer one darker
        col = m.mix(m.remap(q, 0.45, 1.0), (0.98, 0.52, 0.26), (0.10, 0.17, 0.42))
        for k, (y0, amp, c1) in enumerate(((0.56, 0.10, (0.52, 0.24, 0.24)), (0.44, 0.13, (0.24, 0.11, 0.18)), (0.30, 0.15, (0.075, 0.045, 0.10)), (0.15, 0.14, (0.016, 0.014, 0.038)))):
            line = m.f("ADD", y0, m.f("MULTIPLY", m.f("SUBTRACT", m.noise(m.coord((1, 0, 0), loc=(k * 3.1, 0, 0)), 24 + 10 * k, 7, 0.52), 0.5), amp * 1.6))
            under = m.remap(m.f("SUBTRACT", line, q), 0.0, 0.0035)
            haze = m.mix(m.remap(m.f("SUBTRACT", line, q), 0.0, 0.16), tuple(x * 1.7 for x in c1), c1)
            col = m.mix(under, col, haze)
    ds = m.done(m.bsdf((0.004, 0.004, 0.005), 0.03, Emission_Color=col, Emission_Strength=glow, Coat_Weight=0.0))
    dis = mesh("Display", *loft([[(x, y, z + h / 2) for x, z in outline(w - 0.0050, h - 0.0050, 0.0092, 14)] for y in (-d / 2 - 0.00006, -d / 2 + 0.0002)]), ds)
    blk = mesh("Bezel", *loft([[(x, y, z + h / 2) for x, z in outline(w - 0.0020 - e, h - 0.0020 - e, 0.0105, 14)] for e, y in ((0.0004, -d / 2 - 0.00003), (0.0, -d / 2 + 0.0003))]), shade.gloss("Bezel", "#040405", 0.03))
    for q in (dis, blk):
        bm.smooth(q, 30)  # flat glass must stay flat, or every reflection in it bends
    pill = [(x, -d / 2 - 0.00009, z + h - 0.0088) for x, z in outline(0.0185, 0.0052, 0.0026, 14)]
    isl = mesh("Lens cut", pill, [tuple(range(len(pill)))], shade.gloss("Lens cut", "#010101", 0.03, peel=0), smooth=False)  # one flat face: it mirrors as the glass round it does
    lens = lathe("Front lens", [(0, 0.00010), (0.0012, 0.00009), (0.0015, 0.0)], shade.gloss("Lens cut eye", "#0a1230", 0.02), 48)
    lens.rotation_euler.x = math.radians(90)
    lens.location = (0.0062, -d / 2 - 0.00009, h - 0.0088)
    out = [bd, blk, dis, isl, lens]
    if not screen:
        lit = shade.Mat("Ink lit")
        e = lit.n("Emission")
        e.inputs[0].default_value, e.inputs[1].default_value = (0.96, 0.95, 0.98, 1), glow * 0.95
        lit = lit.done(e.outputs[0])
        y = -d / 2 - 0.0001
        out += [text(clock, 0.0200, lit, (0, y, h * 0.800)), text(date, 0.0042, lit, (0, y, h * 0.880))]
        out.append(block("Home bar", 0.0245, 0.00002, 0.0009, 0.00001, 0.00001, lit, z=0.0060))
        out[-1].location.y = y
    line = shade.soft_touch("Antenna break", "#55585c", 0.5)
    for x in (-w / 2, w / 2):
        for z in (0.018, h - 0.018):
            o = block("Break", 0.0003, d - 0.0018, 0.0011, 0.0001, 0.00005, line, z=z)
            o.location.x = x
            out.append(o)
    dark = shade.soft_touch("Port", "#050506", 0.6)
    port = [(x, y, -0.00004) for x, y in outline(0.0090, 0.0032, 0.0016, 10)]
    out.append(mesh("Port", port, [tuple(reversed(range(len(port))))], dark, smooth=False))
    for sx in (-1, 1):  # speaker and microphone holes, and the two small screws beside the port
        for k in range(6 if sx > 0 else 5):
            c = [(sx * (0.0118 + 0.00265 * k) + 0.00072 * math.cos(a), 0.00072 * math.sin(a), -0.00004) for a in np.linspace(0, 2 * math.pi, 20, endpoint=False)]
            out.append(mesh("Speaker hole", c, [tuple(reversed(range(20)))], dark, smooth=False))
        c = [(sx * 0.0070 + 0.00066 * math.cos(a), 0.00066 * math.sin(a), -0.00003) for a in np.linspace(0, 2 * math.pi, 5, endpoint=False)]
        out.append(mesh("Screw", c, [tuple(reversed(range(5)))], shade.metal("Screw", body, 0.4), smooth=False))
    for z, L in ((h * 0.70, 0.016),):
        o = block("Button", 0.0008, 0.0030, L, 0.0004, 0.00015, band, z=z)
        o.location.x = w / 2 + 0.0002
        out.append(o)
    return out


def pucker(ob, folds=46, depth=0.0005, seed=0, band=None):
    """Sewn leather or cloth pulled by its thread: small folds that run away from the seam round a lathe-made part.
    band: (z0, z1) in the part's own axis where the folds live, strongest at z1."""
    rng = random.Random(seed)
    ph = [rng.uniform(0, 6.28) for _ in range(5)]
    bm.apply_modifiers(ob)
    zs = [v.co.z for v in ob.data.vertices]
    z0, z1 = band or (min(zs), max(zs))
    for v in ob.data.vertices:
        a = math.atan2(v.co.y, v.co.x)
        q = max(0.0, min(1.0, (v.co.z - z0) / (z1 - z0))) if z1 != z0 else 1.0
        w = sum(math.sin(a * folds * k + p) / (1 + i) for i, (k, p) in enumerate(zip((1, 0.63, 1.37, 0.29, 2.1), ph)))
        r_ = math.hypot(v.co.x, v.co.y) or 1.0
        d = depth * w * 0.5 * q
        v.co.x += v.co.x / r_ * d
        v.co.y += v.co.y / r_ * d
        v.co.z += d * 0.6
    ob.data.update()
    return ob


def headphones(cloth="#c9c4ba", metal_col=(0.72, 0.70, 0.67), pad="#3a3835"):
    """Over-ear headphones standing on their cups: padded band, metal arms, cushions with a seam."""
    out = []
    bandm, arm, cup = shade.leather("Band pad", pad, 0.55, 1.8), shade.metal("Arm", metal_col, 0.26, spun=False), shade.metal("Cup", metal_col, 0.30, spun=False, tooth=0.6)
    knit = shade.leather("Cushion", pad, 0.6, 2.0)
    R, zc = 0.083, 0.098
    N = 70
    for nm, wd, th, off, a0, a1, mt in (("Band", 0.026, 0.0095, 0.0, 24, 156, bandm), ("Spring", 0.013, 0.0016, 0.0062, 8, 172, arm)):
        rings = []
        for i in range(N + 1):
            a = math.radians(a0 + (a1 - a0) * i / N)
            u_ = min(1, (min(i, N - i) + 0.15) / 7)
            ta = math.sqrt(1 - (1 - u_) ** 2)  # rounded ends, not cut ones
            r_ = R + off
            c = Vector((r_ * math.cos(a), 0, zc + r_ * 1.08 * math.sin(a)))
            n = Vector((math.cos(a), 0, math.sin(a)))
            rings.append([tuple(c + n * y * (0.25 + 0.75 * ta) + Vector((0, x * (0.25 + 0.75 * ta if nm == "Band" else 0.7 + 0.3 * ta), 0))) for x, y in outline(wd, th, th * 0.48, 6)])
        o = mesh(nm, *loft(rings), mt)
        bm.smooth(o, 50)
        out.append(o)
    thread = shade.soft_touch("Thread", tuple(min(1, 0.10 + 1.8 * q) for q in shade._c(pad)), 0.7)
    cu = bpy.data.curves.new("Band stitches", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 0.00032, 2
    for face in (-1, 1):
        for side in (-1, 1):
            for i in range(66):
                sp = cu.splines.new("POLY")
                sp.points.add(2)
                for k in range(3):
                    a = math.radians(33 + (114 * (i + 0.62 * k / 2)) / 66)
                    r_ = R + face * (0.00475 + (0.00012 if k == 1 else -0.00022))
                    sp.points[k].co = (r_ * math.cos(a), side * 0.0092, zc + r_ * 1.08 * math.sin(a), 1)
    st_ = bpy.data.objects.new("Band stitches", cu)
    bpy.context.scene.collection.objects.link(st_)
    bm.assign(st_, thread)
    out.append(st_)
    for sx in (-1, 1):
        for nm, prof, mt in (
            ("Cup", [(0, 0.030), (0.0238, 0.0298), (0.0242, 0.0292), (0.0247, 0.0292), (0.0251, 0.0297), (0.0325, 0.0285), (0.0360, 0.0255), (0.0372, 0.020), (0.0372, 0.0125), (0.0360, 0.0112), (0, 0.0112)], cup),
            ("Cushion", [(0.0190, 0.0112), (0.0345, 0.0112), (0.0368, 0.0095), (0.0378, 0.0040), (0.0366, -0.0040), (0.0330, -0.0086), (0.0280, -0.0098), (0.0225, -0.0080), (0.0196, -0.0030), (0.0190, 0.0050)], knit),
            ("Inner", [(0, 0.0040), (0.0200, 0.0040)], shade.weave("Inner cloth", "#1c1b1a"))):
            o = lathe(nm, [(r_ if r_ else 0.0, z) for r_, z in prof], mt, 320 if nm == "Cushion" else 128)
            if nm == "Cushion":
                pucker(o, 44, 0.0006, 2 + sx, (-0.0098, 0.0110))
            o.scale = (1.18, 1.0, 1.0)
            o.rotation_euler = (0, math.radians(90 * sx + (-7 * sx)), 0)
            o.location = (sx * (R - 0.004), 0, 0.0445)
            out.append(o)
        ring = lathe("Seam ring", [(0.0372, 0.0104), (0.0379, 0.0108), (0.0379, 0.0116), (0.0372, 0.0120)], arm, 128)
        ring.scale, ring.rotation_euler, ring.location = o.scale, o.rotation_euler, o.location
        out.append(ring)
        if sx > 0:  # two keys and a socket in the wall of one cup: the small things that say it is a real one
            for k, (a0, a1, r_, mt) in enumerate(((-14, -6, 0.00125, arm), (-1, 7, 0.00125, arm), (14, 16, 0.0014, shade.soft_touch("Socket", "#0c0c0d", 0.6)))):
                key = bm.tube("Key", [(0.0370 * math.cos(math.radians(a)), 0.0370 * math.sin(math.radians(a)), 0.0165) for a in (a0, (a0 + a1) / 2, a1)], r_, mt)
                key.scale, key.rotation_euler, key.location = o.scale, o.rotation_euler, o.location
                out.append(key)
        x = sx * (R + 0.0068)  # a fork that holds the cup by two pins, so it can turn as a real one does
        fork = [(x, 0.0412 * math.cos(a), 0.0445 + 0.0490 * math.sin(a)) for a in (math.pi * i / 20 for i in range(21))]
        out.append(bm.tube("Fork", fork, 0.0021, arm))
        for sy in (-1, 1):
            out.append(bm.tube("Pin", [(x, sy * 0.0425, 0.0445), (x, sy * 0.0350, 0.0445)], 0.0030, arm))
        out.append(bm.tube("Slider", [(sx * (R + 0.0060), 0, zc + 0.020), (sx * (R + 0.0066), 0, zc + 0.004), (x, 0, 0.0930)], 0.0032, arm))
        out.append(bm.tube("Sleeve", [(sx * (R + 0.0061), 0, zc + 0.018), (sx * (R + 0.0065), 0, zc + 0.007)], 0.0046, arm))
    bpy.context.view_layer.update()
    low = min((o.matrix_world @ Vector(c)).z for o in out for c in o.bound_box)
    for o in out:
        o.location.z -= low
    return out
