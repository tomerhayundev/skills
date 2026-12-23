"""kit.goods: jewellery, make-up, drinks, steel bottles, chocolate, soap, glasses. Each stands on the origin, front towards -Y, and returns its objects.

    goods.ring(stone=.0032)   goods.lipstick("#a3262e")   goods.tumbler("water", ice=5)   goods.flask("#2f5d50")
    goods.chocolate(snap=2)   goods.soap(specks=None)   goods.sunglasses("tortoise")   goods.compact("#d9a184", open=100)
"""
import math
import random

import bm
import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise as mnoise

from . import props, shade

GOLD, ROSE, SILVER = (0.93, 0.68, 0.33), (0.90, 0.58, 0.44), (0.86, 0.86, 0.87)


def diamond(name="Diamond", fire=0.45):
    """Glass that splits light: red, green and blue bend a little differently. fire 1 is the full spread of real
    diamond, which reads as a rainbow in a small stone; 0.4-0.5 looks right. It needs small hard lights to flash."""
    m = shade.Mat(name)
    sh = []
    for col, ior in (((1, 0, 0, 1), 2.417 - 0.012 * fire), ((0, 1, 0, 1), 2.417), ((0, 0, 1, 1), 2.417 + 0.026 * fire)):
        g = m.n("BsdfGlass")
        g.inputs["Color"].default_value, g.inputs["IOR"].default_value, g.inputs["Roughness"].default_value = col, ior, 0.0
        sh.append(g.outputs[0])
    out = sh[0]
    for x in sh[1:]:
        a = m.n("AddShader")
        m.L.new(out, a.inputs[0])
        m.L.new(x, a.inputs[1])
        out = a.outputs[0]
    return m.done(out)


def brilliant(R=0.0032, mat=None, name="Stone"):
    """A round brilliant cut with its real facets (table 53%, crown 15%, pavilion 43%), girdle at z = 0."""
    P = [(0.53 * R, 45 * k, 0.32 * R) for k in range(8)] + [(0.765 * R, 45 * k + 22.5, 0.195 * R) for k in range(8)]
    P += [(R, 22.5 * k, 0.012 * R) for k in range(16)] + [(R, 22.5 * k, -0.012 * R) for k in range(16)]
    P += [(0.22 * R, 45 * k + 22.5, -0.675 * R) for k in range(8)] + [(0.0, 0, -0.862 * R)]
    b = bmesh.new()
    vs = [b.verts.new((r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z)) for r, a, z in P]
    bmesh.ops.convex_hull(b, input=vs)
    bmesh.ops.dissolve_limit(b, angle_limit=math.radians(0.6), verts=b.verts, edges=b.edges)
    me = bpy.data.meshes.new(name)
    b.to_mesh(me)
    b.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    bm.assign(ob, mat or diamond())
    return ob


def ring(metal=GOLD, stone=0.0032, size=0.0086, width=0.0021, prongs=6, gem=None):
    """A ring standing on its band, the stone on top. size: inside radius; stone: its radius (0 = a plain band).
    Shine comes from what it mirrors: light it with `rig_gloss` and dark flags, at f/16 or more."""
    m = shade.metal("Ring metal", metal, 0.085)
    wob, V, F, N, K = 0.00003, [], [], 220, 36
    for i in range(N):
        a = 2 * math.pi * i / N
        top = max(0, math.sin(a)) ** 6  # the shoulders narrow towards the stone
        w, t = width * (1 - (0.30 if stone else 0) * top) / 2, 0.00165
        for j in range(K):
            q = 2 * math.pi * j / K
            c, s = math.cos(q), math.sin(q)
            y, up = w * abs(c) ** 0.72 * (1 if c > 0 else -1), t * (0.5 + 0.5 * abs(s) ** 0.75 * (1 if s > 0 else -0.55))
            r = size + up + wob * mnoise.noise((math.cos(a) * 3, math.sin(a) * 3, q))
            V.append((r * math.cos(a), y, r * math.sin(a)))
    F = [(i * K + j, i * K + (j + 1) % K, ((i + 1) % N) * K + (j + 1) % K, ((i + 1) % N) * K + j) for i in range(N) for j in range(K)]
    out = [props.mesh("Band", V, F, m)]
    if stone:
        z = size + 0.0016 + stone * 0.98
        g = brilliant(stone, gem)
        g.location.z = z
        out.append(g)
        from . import parts
        claws = []
        for k in range(prongs):
            a = 2 * math.pi * (k + 0.5) / prongs
            d = Vector((math.cos(a), math.sin(a), 0))
            up = Vector((0, 0, 1))
            way = [d * stone * 0.30 + up * (size + 0.0010), d * stone * 0.62 + up * (z - stone * 0.56), d * stone * 1.02 + up * (z - stone * 0.04),
                   d * stone * 1.01 + up * (z + stone * 0.08), d * stone * 0.86 + up * (z + stone * 0.20)]  # the claw bends over the girdle
            for q, (a0, a1) in enumerate(zip(way, way[1:])):
                w0, w1 = (0.00040, 0.00033, 0.00031, 0.00033, 0.00030)[q:q + 2]
                claws.append(parts.bar("Prong", a0, a1, w0, w1, m, 20))
            claws += [parts.ball("Claw tip", way[-1], (0.00037, 0.00037, 0.00029), 0, m, 3), parts.ball("Solder", way[0], (0.00062, 0.00062, 0.00036), 0, m, 3)]
        for rr, zz in ((0.62, 0.40), (0.44, 0.68)):  # the gallery: two thin rails that tie the prongs
            pts = [((stone * rr + 0.00026 * math.cos(q)), z - stone * zz + 0.00026 * math.sin(q)) for q in (2 * math.pi * k / 14 for k in range(15))]
            claws.append(props.revolve("Gallery", pts, m, 80, sharp=80))
        head = props.fuse(claws, 0.00006, 6)  # one casting: solder and polish leave no hard joint
        head.name = "Setting"
        head.data.materials.clear()
        bm.assign(head, m)
        out.append(head)
    for o in out:
        o.location.z += size + 0.00165
    return out


def lipstick(shade_="#a3262e", case="#17171a", metal=GOLD, brand="NAME", up=0.021, r=0.0095, cap=True):
    """An open lipstick, its slanted bullet wound up by `up`, and the cap standing beside it."""
    body = shade.gloss("Lipstick case", case, 0.10)
    gold = shade.metal("Lipstick sleeve", metal, 0.13, spun=True)
    base = props.revolve("Lipstick base", [(0, 0), (r - 0.0006, 0), (r, 0.0006), (r, 0.0296), (r - 0.0005, 0.0301), (r - 0.0012, 0.0301), (0, 0.0301)], body, 160)
    line = props.revolve("Lipstick ring", [(r - 0.0004, 0.0301), (r + 0.00012, 0.0302), (r + 0.00012, 0.0318), (r - 0.0004, 0.0320), (0, 0.0320)], gold, 160)
    ri = r - 0.0014
    sleeve = props.revolve("Lipstick sleeve", [(ri, 0.0318), (ri, 0.0446), (ri - 0.0003, 0.0450), (ri - 0.0008, 0.0450), (ri - 0.0009, 0.0445), (ri - 0.0009, 0.0430), (0, 0.0430)], gold, 160)
    m = shade.Mat("Lipstick bullet")
    v = m.coord()
    c = bm.srgb(shade_)
    seam = m.remap(m.f("ABSOLUTE", m.xyz(v)[1]), 0.00020, 0.00004)
    nick = m.f("MULTIPLY", m.remap(m.noise(v, 520, 3), 0.62, 0.70), m.remap(m.noise(v, 130, 2), 0.50, 0.62))
    drag = m.noise(m.coord((1, 1, 0.10)), 900, 4)
    pm = m.done(m.bsdf(m.mix(m.noise(v, 140, 3), tuple(x * 0.90 for x in c), tuple(min(1, x * 1.06) for x in c)), m.f("ADD", 0.27, m.f("MULTIPLY", m.noise(v, 160, 3), 0.16)),
                       m.bump(m.f("SUBTRACT", m.f("ADD", m.f("MULTIPLY", drag, 0.8), m.f("MULTIPLY", seam, 0.35)), m.f("MULTIPLY", nick, 0.9)), 0.00012, 0.8), Subsurface_Weight=0.12, Subsurface_Radius=(0.0012, 0.0004, 0.0003), Coat_Weight=0.15, Coat_Roughness=0.25))
    rb, z0, z1 = ri - 0.00105, 0.0425, 0.0445 + up
    V, A, B = [], 128, 90
    for j in range(B + 1):
        t = j / B
        for i in range(A):
            a = 2 * math.pi * i / A
            if t < 0.6:
                rr, z = rb, z0 + (z1 - z0) * t / 0.6
            else:
                q = (t - 0.6) / 0.4 * math.pi / 2
                rr, z = rb * math.cos(q), z1 + rb * 0.55 * math.sin(q)
            x, y = rr * math.cos(a), rr * math.sin(a)
            cut = z1 - 0.0015 + 1.05 * x - 22 * (x + 0.002) ** 2  # the wire-cut face, slightly hollow
            k = 0.0013
            z = -k * math.log(math.exp(-min(60, z / k - z1 / k + 40)) + math.exp(-min(60, max(-60, cut / k - z1 / k + 40)))) + z1 - 40 * k if t > 0.25 else z
            V.append((x, y, z))
    F = [(j * A + i, j * A + (i + 1) % A, (j + 1) * A + (i + 1) % A, (j + 1) * A + i) for j in range(B) for i in range(A)]
    bul = props.mesh("Lipstick bullet", V, F, pm)
    out = [base, line, sleeve, bul]
    pr = shade.metal("Lipstick print", metal, 0.25)
    out += props.stick([props.text(brand, 0.0040, pr, (0, 0, 0.0135), wrap_r=r + 0.0003, spacing=1.3)], base)
    if cap:
        H, w = 0.040, r + 0.0004
        lid = props.revolve("Lipstick cap", [(w - 0.0010, 0.0008), (w - 0.0008, 0), (w - 0.0002, 0), (w, 0.0004), (w, H - 0.0008), (w - 0.0008, H), (0, H)], body, 160)
        # the inside shows as soon as the cap lies down: a matt moulded wall and a metal liner set back from the mouth
        inn = props.revolve("Lipstick cap inside", [(w - 0.0010, 0.0008), (w - 0.0012, 0.0030), (w - 0.0012, H - 0.0016), (0, H - 0.0016)], shade.gloss("Cap inside", case, 0.42), 128)
        lin = props.revolve("Lipstick cap liner", [(w - 0.0012, 0.0034), (w - 0.0018, 0.0034), (w - 0.0018, 0.0190), (w - 0.0012, 0.0190)], gold, 128)
        for o in (lid, inn, lin):
            o.location = (0.027, 0.012, 0)
        out += [lid, inn, lin]
    return out


def tumbler(drink="water", r=0.0375, h=0.098, level=0.80, ice=5, cold=True, straw=False, seed=0):
    """A heavy-based glass with a drink, ice that floats and breaks the surface, and dew on the outside when cold.
    A drink goes red when green is absorbed as much as blue: amber needs a tint with green in it (#f3ab2c).
    drink: water, cola, tea, juice, whisky or a hex colour. Light it from behind. A tall one: r=.034, h=.132, ice=11,
    level=.86, straw=True (a steel straw that leans on the rim)."""
    rng = random.Random(seed)
    g = shade.glass("Tumbler glass", smears=0.02, wave=0.25)
    wall, base = 0.0022, 0.011
    glass = props.revolve("Tumbler", [(0, 0.0014), (r * 0.60, 0.0012), (r * 0.80, 0.0), (r * 0.86, 0.0003), (r * 0.905, 0.0022), (r * 0.92, 0.006), (r, h - 0.0012), (r - 0.0003, h - 0.0003), (r - 0.0011, h),
                                       (r - 0.0019, h - 0.0003), (r - wall, h - 0.0012), (r * 0.92 - wall, base + 0.006), (r * 0.90 - wall, base + 0.0022), (r * 0.80 - wall, base + 0.0002), (0, base)], g, 200, sharp=80)
    e, zl = 0.00015, h * level

    def inner(z):
        return r * 0.92 - wall + r * 0.08 * (z - 0.006) / (h - 0.007)
    tint, dens = {"water": ("#e9f4f3", 3), "cola": ("#4a1c08", 330), "tea": ("#f2b820", 60), "juice": ("#f0911c", 90), "whisky": ("#f6b53a", 40)}.get(drink, (drink, 60))
    ri = inner(zl) + e
    liq = props.revolve("Drink", [(0, base - e), (r * 0.80 - wall, base - e), (r * 0.90 - wall + e, base + 0.0021), (r * 0.92 - wall + e, base + 0.006), (ri, zl + 0.0011), (ri - 0.0004, zl + 0.0006), (ri - 0.0012, zl + 0.0002), (ri - 0.0030, zl), (0, zl)], shade.liquid("Drink", tint, dens), 200, sharp=80)
    out = [glass, liq]
    m = shade.Mat("Ice")
    v = m.coord()
    far = m.n("VectorMath", operation="LENGTH")
    m.L.new(v, far.inputs[0])
    heart = m.remap(m.f("ADD", far.outputs["Value"], m.f("MULTIPLY", m.f("SUBTRACT", m.noise(v, 110, 5, 0.7), 0.5), 0.012)), 0.0125, 0.0030)  # freezing drives the air to the middle: white core, clear rim
    crack = m.remap(m.f("ABSOLUTE", m.f("SUBTRACT", m.noise(v, 70, 3, 0.5, 0.8), 0.5)), 0.020, 0.0)
    cloud = m.f("MAXIMUM", m.f("MULTIPLY", heart, m.remap(m.noise(v, 230, 6, 0.75), 0.38, 0.62)), m.f("MULTIPLY", m.f("MULTIPLY", crack, m.remap(m.noise(v, 45, 2), 0.50, 0.66)), 0.30))
    clear = m.n("BsdfGlass")
    clear.inputs["IOR"].default_value, clear.inputs["Roughness"].default_value = 1.31, 0.02
    m.L.new(m.bump(m.f("ADD", m.noise(v, 55, 2), m.f("MULTIPLY", m.noise(v, 260, 3), 0.05)), 0.0012, 0.4), clear.inputs["Normal"])
    x = m.n("MixShader")
    m.L.new(m.f("MULTIPLY", cloud, 0.72), x.inputs[0])
    m.L.new(clear.outputs[0], x.inputs[1])
    m.L.new(m.bsdf((0.88, 0.93, 0.95), 0.5, Subsurface_Weight=0.3), x.inputs[2])
    im = m.done(x.outputs[0])
    at = []
    for k in range(ice * 40):
        if len(at) == ice:
            break
        s = rng.uniform(0.0085, 0.0112)
        layer = len(at) // 3
        z = zl - 0.0035 - layer * 0.0185 + rng.uniform(-0.002, 0.002)
        lim = inner(z) - s * 1.42
        a, q = rng.uniform(0, 6.28), lim * math.sqrt(rng.uniform(0.25, 1))
        p = Vector((q * math.cos(a), q * math.sin(a), z))
        if lim <= 0 or z - s * 1.5 < base or any((p - o).length < (s + b) * 1.13 for o, b in at):
            continue
        at.append((p, s))
        c = props.block("Ice", 2 * s, 2 * s, 2 * s, s * 0.50, s * 0.46, im, z=-s)
        for w in c.data.vertices:  # melted: hollow faces, soft corners, no two alike
            w.co *= 1 + 0.13 * mnoise.noise(w.co * 90 + Vector((k * 3.1, 0, 0)))
        c.rotation_euler, c.location = (rng.uniform(-0.45, 0.45), rng.uniform(-0.45, 0.45), rng.uniform(0, 6.28)), p
        out.append(c)
    if straw:
        a, lean = 0.35, r - wall - 0.0034
        p0, p1 = Vector((-lean * 0.80 * math.cos(a), -lean * 0.80 * math.sin(a), base + 0.0035)), Vector((lean * math.cos(a), lean * math.sin(a), h))
        d = (p1 - p0).normalized()
        st = props.revolve("Straw", [(0.0024, 0), (0.0030, 0), (0.0030, h * 1.42), (0.0029, h * 1.42 + 0.0003), (0.0025, h * 1.42 + 0.0003), (0.0024, h * 1.42)], shade.metal("Straw steel", (0.74, 0.73, 0.71), 0.14), 48, 40)
        st.rotation_euler, st.location = d.to_track_quat("Z", "Y").to_euler(), p0
        out = [q for q in out if not q.name.startswith("Ice") or (q.location - p0).cross(d).length > 0.0190] + [st]
        for q in [q for q in bpy.context.scene.objects if q.name.startswith("Ice") and q not in out and q.data.materials and q.data.materials[0] == im]:
            bpy.data.objects.remove(q)
    if cold:  # breath-fine mist where the glass is cold, wiped by the drops that ran
        for mt in [q for q in glass.data.materials if q]:
            _mist(mt, base, zl, r, h)
        out += _flat(props.drops(glass, n=9000, r=(0.00008, 0.0014), seed=seed, runs=9, patchy=0.8, zmax=h * level + 0.004))
    return out


def _mist(mat, z0, z1, r, h):
    """Turn a glass material's outside dull between two heights, patchy at both ends."""
    m = shade.Mat.__new__(shade.Mat)
    m.m, m.N, m.L = mat, mat.node_tree.nodes, mat.node_tree.links
    v = m.coord()
    z = m.f("ADD", m.xyz(v)[2], m.f("MULTIPLY", m.f("SUBTRACT", m.noise(v, 60, 4), 0.5), 0.02))
    p = m.xyz(v)
    rad = m.f("SQRT", m.f("ADD", m.f("MULTIPLY", p[0], p[0]), m.f("MULTIPLY", p[1], p[1])))
    band = m.f("MULTIPLY", m.remap(z, z0, z0 + 0.012), m.remap(z, z1 + 0.006, z1 - 0.006))
    band = m.f("MULTIPLY", m.f("MULTIPLY", band, m.remap(m.noise(v, 45, 5, 0.6), 0.36, 0.60)), m.f("GREATER_THAN", rad, m.f("ADD", r * 0.92 - 0.0010, m.f("MULTIPLY", m.f("SUBTRACT", p[2], 0.006), r * 0.08 / (h - 0.007)))))
    for q in list(m.N):
        if q.type == "BSDF_GLASS" or q.type == "BSDF_PRINCIPLED":
            m.L.new(m.f("MULTIPLY", band, 0.38), q.inputs["Roughness"])


def _flat(x):
    return list(x) if isinstance(x, (list, tuple)) else [x]


def mark(polys, r, z, ink, turn=0.0, lift=0.00006):
    """A flat logo bent round a cylinder of radius r: polys is a list of outlines [(x, y), ...] in metres round (0, 0),
    seen from the front. Every shape is one simple loop. For words use props.text(..., wrap_r=r)."""
    out = []
    for poly in polys:
        b = bmesh.new()
        b.faces.new([b.verts.new((x, y, 0)) for x, y in poly])
        bmesh.ops.triangulate(b, faces=b.faces[:])
        while True:
            long = [e for e in b.edges if e.calc_length() > r * 0.06]
            if not long:
                break
            bmesh.ops.subdivide_edges(b, edges=long, cuts=1)
            bmesh.ops.triangulate(b, faces=b.faces[:])
        for v in b.verts:
            a = v.co.x / r + math.radians(turn)
            v.co = ((r + lift) * math.sin(a), -(r + lift) * math.cos(a), z + v.co.y)
        bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
        me = bpy.data.meshes.new("Mark")
        b.to_mesh(me)
        b.free()
        ob = bpy.data.objects.new("Mark", me)
        bpy.context.scene.collection.objects.link(ob)
        bm.assign(ob, ink)
        out.append(ob)
    return out


def flask(colour="#b4491c", brand="NAME", line="", r=0.0366, h=0.232, cap="#1d1e1f", loop=True, logo=None, ink="#e9e2d3", font=None):
    """A powder-coated steel drinking bottle: bare steel at the neck, a ribbed screw cap, a carry loop on two bosses.
    h: to the steel rim. logo: outlines for `mark`, about 30 mm wide. Foot at the origin."""
    coat = bm.powder_coat("Powder coat", colour, rough=0.40, peel=0.4, tone=0.05)
    steel, black, pr = shade.metal("Steel", (0.62, 0.61, 0.59), 0.26, spun=True), shade.soft_touch("Cap black", cap, 0.48), shade.ink("Print", ink, 0.42)
    s, n = r / 0.0366, 0.0228 / 0.0366 * r
    top = h - 0.0436 * s
    body = props.revolve("Body", [(0, 0.004), (0.71 * r, 0.0038), (0.82 * r, 0.0010), (0.915 * r, 0), (0.962 * r, 0.0012), (0.99 * r, 0.0036), (r, 0.007), (r, top),
                                  (0.99 * r, top + 0.0065 * s), (0.951 * r, top + 0.0135 * s), (0.88 * r, top + 0.020 * s), (0.787 * r, top + 0.0255 * s),
                                  (0.689 * r, top + 0.0295 * s), (0.634 * r, top + 0.0325 * s), (n, top + 0.0355 * s), (n, h - 0.0050)], coat, 192, 45)
    rim = props.revolve("Neck steel", [(n - 0.0006, h - 0.0058), (n - 0.0002, h - 0.0050), (n + 0.0002, h - 0.0040), (n + 0.0002, h - 0.0008), (n - 0.0006, h), (n - 0.003, h + 0.0002)], steel, 160, 40)
    c, z0, ch = n + 0.0028, h + 0.0004, 0.0285 * s
    wall = [(c, z0 + 0.0022 + (ch - 0.0075) * i / 6) for i in range(7)]
    lid = props.revolve("Cap", [(n - 0.0023, z0), (c - 0.0012, z0 + 0.0002), (c - 0.0004, z0 + 0.0008)] + wall
                        + [(c - 0.0006, z0 + ch - 0.0025), (c - 0.0018, z0 + ch - 0.0008), (c - 0.0056, z0 + ch - 0.0002), (0.012, z0 + ch), (0, z0 + ch)], black, 432, 40)
    for v in lid.data.vertices:  # grip ribs fade out before the edges
        q = math.hypot(v.co.x, v.co.y)
        if q > c - 0.0002:
            up = min(1, max(0, (v.co.z - z0 - 0.0021) / 0.002), max(0, (z0 + ch - 0.0052 - v.co.z) / 0.002))
            k = 1 - 0.040 * up * max(0.0, math.cos(36 * math.atan2(v.co.y, v.co.x))) ** 0.6
            v.co.x, v.co.y = v.co.x * k, v.co.y * k
    out = [body, rim, lid]
    if loop:
        zb, b = z0 + ch - 0.0063, c + 0.0004
        arc = [(-b, zb), (-b * 1.03, zb + 0.013 * s), (-b * 0.90, zb + 0.0235 * s), (-b * 0.48, zb + 0.0300 * s), (0, zb + 0.0315 * s)]
        arc += [(-x, z) for x, z in arc[-2::-1]]
        lp = bm.tube("Loop", [(x, 0, z) for x, z in arc], 0.0036 * s, black, 24)
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = lp
        lp.select_set(True)
        if lp.type != "MESH":
            bpy.ops.object.convert(target="MESH")
        for v in lp.data.vertices:
            v.co.y *= 1.7
        out.append(lp)
        for sx in (-1, 1):
            q = props.revolve("Boss", [(0, -0.0035), (0.0062, -0.0032), (0.0068, -0.002), (0.0068, 0.002), (0.0062, 0.0032), (0.0032, 0.0036), (0.0027, 0.0028), (0, 0.0028)], black, 64, 40)
            q.rotation_euler, q.location = (0, sx * math.pi / 2, 0), (sx * (c + 0.0008), 0, zb)
            out.append(q)
    k = {"font": font} if font else {}
    out.append(props.text(brand, 0.0155 * s, pr, (0, 0, h * 0.50), wrap_r=r, spacing=1.12, **k))
    if line:
        out.append(props.text(line, 0.0050 * s, pr, (0, 0, h * 0.50 - 0.0165 * s), wrap_r=r, spacing=1.12, **k))
    if logo:
        out += mark(logo, r, h * 0.50 + 0.028 * s, pr)
    return out


def _soft(a, b, k):
    """Smooth minimum of two arrays."""
    return -k * np.logaddexp(-a / k, -b / k)


def _loops(name, P, mat):
    """Closed rings of points, (rows, ring, 3), joined into one capped solid."""
    n, m = P.shape[:2]
    F = [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(n - 1) for i in range(m)]
    V = P.reshape(-1, 3)
    F += [tuple(range(m))[::-1], tuple((n - 1) * m + i for i in range(m))]
    q = P - P.mean((0, 1))
    vol = np.einsum("jik,jik->", q[:-1], np.cross(np.roll(q, -1, 1)[:-1], np.roll(q, -1, 1)[1:]))
    if vol < 0:  # whichever way the rings were given, the faces look outward
        F = [f[::-1] for f in F]
    return props.mesh(name, [tuple(q) for q in V], F, mat)


def chocolate(colour="#3b1c10", brand="NAME", cols=3, rows=6, cell=(0.025, 0.021), thick=0.0088, snap=2, seed=2, crumbs=60, foil=True):
    """A moulded bar lying flat, `snap` rows broken off its near end and pulled away, crumbs in the gap, on its opened
    foil. Long side along Y, the break faces the lens."""
    from .nature import _fbm3
    c = np.array(bm.srgb(colour)[:3])
    m = shade.Mat("Chocolate")
    v = m.coord()
    bloom = m.f("MULTIPLY", m.remap(m.noise(v, 55, 5, 0.6), 0.48, 0.72), 0.22)
    col = m.mix(bloom, tuple(c), tuple(np.clip(c * 1.9 + 0.015, 0, 1)))
    rough = m.f("ADD", 0.27, m.f("MULTIPLY", m.noise(v, 90, 5, 0.65), 0.22))
    bump = m.f("ADD", m.noise(v, 260, 3), m.f("MULTIPLY", m.remap(m.voronoi(v, 700), 0.16, 0.08), -0.9))  # tiny air holes
    choc = m.done(m.bsdf(col, rough, m.bump(bump, 0.00010, 0.7), Subsurface_Weight=0.06, Subsurface_Radius=(0.002, 0.0008, 0.0004), Specular_IOR_Level=0.45))
    m = shade.Mat("Chocolate break")
    v = m.coord()
    raw = m.done(m.bsdf(m.mix(m.noise(v, 700, 5), tuple(c * 1.2), tuple(np.clip(c * 2.3, 0, 1))), 0.72, m.bump(m.noise(v, 900, 7, 0.7), 0.0006, 1.0), Specular_IOR_Level=0.25))
    cx, cy = cell
    W, L, rng = cols * cx, rows * cy, np.random.default_rng(seed)

    def top(x, y):
        ex = np.minimum(np.abs((x / cx) % 1), 1 - np.abs((x / cx) % 1)) * cx
        ey = np.minimum(np.abs((y / cy) % 1), 1 - np.abs((y / cy) % 1)) * cy
        up = _soft(_soft((ex - 0.0004) * 1.5, (ey - 0.0004) * 1.5, 0.0004), np.full_like(ex, thick * 0.50), 0.0004)
        rim = np.minimum(np.minimum(x, W - x), np.minimum(y, L - y))
        h = thick * 0.50 + np.clip(up, 0, None)
        return _soft(h, np.clip(rim, 0, None) * 3.2 + 0.0006, 0.0005) + 0.00010 * (_fbm3(np.stack([x, y, 0 * x], -1).reshape(-1, 3), 60, 3).reshape(x.shape) - 0.5)
    yb, off = snap * cy, rng.uniform(0, 50, 3)

    def crack(x, z):  # follows the groove, strays into the pieces
        q = np.stack([x, 0 * x, z * 1.6], -1).reshape(-1, 3) + off
        return yb + 0.0075 * (_fbm3(q, 45, 5, 0.6).reshape(x.shape) - 0.5) + 0.0016 * (_fbm3(q, 420, 4, 0.65).reshape(x.shape) - 0.5)

    def piece(name, near):
        nx, ny, nz = 360, 420 if not near else 260, 26
        x = np.linspace(0, W, nx)[:, None]
        t = np.linspace(0, 1, ny)[None]
        end = 0.0 if near else L
        z1 = top(x, np.full_like(x, yb))
        s1 = np.linspace(0, 1, nz)[None]
        wz = z1 * (1 - s1)
        wy = crack(np.broadcast_to(x, wz.shape), wz)
        y0 = wy[:, :1]
        ty = end + (y0 - end) * t
        tz = top(np.broadcast_to(x, ty.shape), ty)
        wz[:, 0] = tz[:, -1]
        by = wy[:, -1:] + (end - wy[:, -1:]) * np.linspace(0, 1, 8)[None]
        Y, Z = np.concatenate([ty, wy[:, 1:], by[:, 1:]], 1), np.concatenate([tz, wz[:, 1:], 0 * by[:, 1:]], 1)
        P = np.stack([np.broadcast_to(x, Y.shape) - W / 2, Y - yb, Z], -1)
        o = _loops(name, P if near else P[::-1], choc)
        o.data.materials.append(raw)
        ring, a, b = Y.shape[1], ny - 1, ny + nz - 2
        for f in o.data.polygons:
            if len(f.vertices) == 4 and a <= min(q % ring for q in f.vertices) and max(q % ring for q in f.vertices) <= b:
                f.material_index = 1
        return o
    big, small = piece("Bar", False), piece("Snapped", True)
    small.location, small.rotation_euler = (0.006, -0.0085, 0), (0, 0, math.radians(-9))
    out = [big, small]
    if brand:
        for j in range(rows):
            if j == snap or j == snap - 1:
                continue
            for i in range(cols):
                x, y = (i + 0.5) * cx - W / 2, (j + 0.5) * cy - yb
                tx = props.text(brand, 0.0042, choc, (x, y, thick - 0.0001), rot=(0, 0, 0), spacing=1.1, extrude=0.00028)
                if j < snap:
                    tx.parent = small
                out.append(tx)
    if crumbs:
        bits = [props.rock("Crumb", (1, rng.uniform(0.6, 0.95), rng.uniform(0.4, 0.8)), 70 + k, raw, rough=0.6, facet=0.9, sub=3) for k in range(6)]
        for k in range(crumbs):
            q, r_ = bits[k % 6].copy(), 0.0006 + 0.0050 * rng.random() ** 3
            bpy.context.scene.collection.objects.link(q)
            q.scale, q.location = (r_,) * 3, (rng.normal(0, W * 0.34), -0.004 - abs(rng.normal(0, 0.016)) * (1 if k % 3 else -1), 0)
            q.rotation_euler = (0, 0, rng.uniform(0, 6.28))
            out.append(q)
        for q in bits:
            bpy.data.objects.remove(q)
    if foil:
        out.append(_foil(W * 1.9, L * 1.62, (0, L / 2 - yb - 0.006), seed))
        for o in out[:-1]:
            if not o.parent:
                o.location.z += 0.0016
    return out


def _foil(w, d, at, seed):
    """Kitchen-thin foil that was folded round something and opened again: straight fold lines, small crumples."""
    from .nature import _fbm3
    rng, n = np.random.default_rng(seed + 5), 620
    X, Y = np.meshgrid(np.linspace(-w / 2, w / 2, n), np.linspace(-d / 2, d / 2, n), indexing="ij")
    H = np.zeros_like(X)
    for _ in range(46):
        a, c = rng.uniform(0, math.pi), rng.uniform(-0.6, 0.6) * w
        u = X * math.cos(a) + Y * math.sin(a) - c
        gate = np.clip(_fbm3(np.stack([X, Y, 0 * X + c * 99], -1).reshape(-1, 3), 26, 3).reshape(n, n) * 3 - 1.1, 0, 1)
        H += rng.choice([-1, 1]) * rng.uniform(0.0002, 0.0009) * np.exp(-np.abs(u) / rng.uniform(0.0008, 0.004)) * gate
    out = np.maximum(np.abs(X) / (w / 2), np.abs(Y) / (d / 2))
    H = H * (0.25 + 0.75 * np.clip((out - 0.45) / 0.3, 0, 1)) + 0.016 * np.clip((out - 0.66) / 0.34, 0, 1) ** 1.7 * (0.55 + 0.9 * _fbm3(np.stack([X, Y, 0 * X], -1).reshape(-1, 3) + 7, 14, 3).reshape(n, n))
    # the dense crinkle of handled foil: many small flat facets (distance to the nearest fold line of a random net)
    for size, deep, warp in ((0.0085, 0.00075, 0.004), (0.0032, 0.00026, 0.002)):
        x, y = X + warp * (_fbm3(np.stack([X, Y, 0 * X + 3], -1).reshape(-1, 3), 60, 2).reshape(n, n) - 0.5), Y + warp * (_fbm3(np.stack([X, Y, 0 * X + 9], -1).reshape(-1, 3), 60, 2).reshape(n, n) - 0.5)
        best = np.full((n, n), 1e9)
        lvl = np.zeros((n, n))
        ix, iy = np.floor(x / size).astype(int), np.floor(y / size).astype(int)
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                gx, gy = ix + i, iy + j
                h1 = np.modf(np.abs(np.sin(gx * 127.1 + gy * 311.7 + seed) * 43758.5453))[0]
                h2 = np.modf(np.abs(np.sin(gx * 269.5 + gy * 183.3 + seed) * 43758.5453))[0]
                px, py = x - (gx + h1) * size, y - (gy + h2) * size
                d = np.hypot(px, py)
                tilt = ((h1 - 0.5) * px + (h2 - 0.5) * py) / size  # every facet leans its own way
                near = d < best
                best, lvl = np.where(near, d, best), np.where(near, tilt + 0.5 * h2, lvl)
        H += deep * lvl * (0.35 + 0.65 * np.clip((out - 0.35) / 0.3, 0, 1))
    H -= np.minimum(H, 0) * 0.75
    V = np.stack([X + at[0], Y + at[1], H + 0.0003], -1).reshape(-1, 3)
    F = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(n - 1) for j in range(n - 1)]
    return props.mesh("Foil", [tuple(q) for q in V], F, shade.metal("Foil", (0.90, 0.88, 0.84), 0.21))


def soap(colour="#d9cdb4", brand="NAME", line="", w=0.082, d=0.054, h=0.027, specks="#5b5a34", band=True, seed=0, paper="#efe9dd", ink="#33302a"):
    """A handmade bar: poured, cut by wire, cured, so its faces are nearly flat and never square. specks: herbs or oats
    in the mass (None = plain). band: a paper sleeve with the name. Stack two or three with different seeds."""
    from .nature import _fbm3
    c, rng = np.array(bm.srgb(colour)[:3]), np.random.default_rng(seed)
    m = shade.Mat("Soap")
    v = m.coord()
    col = m.mix(m.remap(m.noise(v, 26, 5, 0.6, 1.2), 0.35, 0.68), tuple(c * 0.88), tuple(np.clip(c * 1.08, 0, 1)))
    if specks:
        herb = m.f("MULTIPLY", m.remap(m.voronoi(m.coord((1, 1, 2.2)), 330), 0.20, 0.13), m.remap(m.noise(v, 120, 2), 0.50, 0.58))
        col = m.mix(m.f("MULTIPLY", herb, 0.85), col, m.mix(m.noise(v, 300, 1), bm.srgb(specks), tuple(np.array(bm.srgb(specks)[:3]) * 0.4)))
    ash = m.remap(m.noise(v, 60, 6, 0.65), 0.56, 0.74)  # the pale bloom of curing
    col = m.mix(m.f("MULTIPLY", ash, 0.35), col, tuple(np.clip(c * 1.35 + 0.05, 0, 1)))
    pits = m.remap(m.voronoi(v, 520), 0.13, 0.05)
    hgt = m.f("ADD", m.f("ADD", m.f("MULTIPLY", m.noise(m.coord((60, 60, 900)), 1.0, 3), 0.5), m.noise(v, 240, 4)), m.f("MULTIPLY", pits, -1.2))
    mat = m.done(m.bsdf(col, m.f("ADD", 0.46, m.f("MULTIPLY", m.noise(v, 80, 4), 0.2)), m.bump(hgt, 0.00020, 0.8), Subsurface_Weight=0.30, Subsurface_Radius=(0.0030, 0.0022, 0.0014)))
    ob = props.block("Soap", w, d, h, 0.0030, 0.0016, mat)
    bm.apply_modifiers(ob)
    b = bmesh.new()
    b.from_mesh(ob.data)
    for _ in range(9):
        long = [e for e in b.edges if e.calc_length() > 0.0022]
        if not long:
            break
        bmesh.ops.subdivide_edges(b, edges=long, cuts=1)
        bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 4])
    P = np.array([q.co for q in b.verts])
    off = rng.uniform(0, 60, 3)
    D = np.stack([_fbm3(P + off + k * 9, 24, 4) - 0.5 for k in range(3)], -1) * 0.0024 + np.stack([_fbm3(P + off + k * 7, 130, 3) - 0.5 for k in range(3)], -1) * 0.0005
    D[:, 2] *= np.clip(P[:, 2] / 0.004, 0, 1)
    P[:, 0] *= 1 + rng.normal(0, 0.010) * (P[:, 2] / h)
    P[:, 1] += rng.normal(0, 0.035) * P[:, 2]
    for q, p, e in zip(b.verts, P, D):
        q.co = p + e
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    b.to_mesh(ob.data)
    b.free()
    for f in ob.data.polygons:
        f.use_smooth = True
    out = [ob]
    if band:
        bw, g, r_ = w * 0.50, 0.0009, 0.0042
        ring = [(math.copysign(d / 2 + g - r_, y) + r_ * math.cos(a), math.copysign(h / 2, z) - math.copysign(r_, z) + r_ * math.sin(a) + h / 2 + (g if z > 0 else 0.0002))
                for y, z, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in (math.radians(a0 + 90 * i / 8) for i in range(9))]
        V, F, k = [], [], len(ring)
        for i in range(25):
            x = -bw / 2 + bw * i / 24
            for y, z in ring:
                puff = 0.0005 * mnoise.noise((x * 60, y * 50, z * 60 + seed))
                V.append((x + 0.0004 * mnoise.noise((y * 90, z * 90, i // 24)), y + puff * (1 if y > 0 else -1), max(0.0001, z + puff)))
        F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(24) for j in range(k)]
        sl = props.mesh("Soap band", V, F, shade.paper("Band paper", paper))
        q = sl.modifiers.new("Sheet", "SOLIDIFY")
        q.thickness, q.offset = 0.00022, 1
        pr = shade.ink("Band ink", ink)
        bm.apply_modifiers(sl)
        tx = [props.text(brand, min(0.0072, bw * 1.15 / max(1, len(brand))), pr, (0, -d / 2 - 0.003, h * (0.56 if line else 0.47)), spacing=1.25)]
        if line:
            tx.append(props.text(line, 0.0032, pr, (0, -d / 2 - 0.003, h * 0.30), spacing=1.1))
        tx += [props.text(brand, min(0.0072, bw * 1.05 / max(1, len(brand))), pr, (0, 0, h + 0.004), rot=(0, 0, 0), spacing=1.25)]
        out += [sl] + props.stick(tx[:-1], sl, along=(0, 1, 0)) + props.stick(tx[-1:], sl, along=(0, 0, -1))
    return out


def _lens(th, w, h, square):
    """Radius of a lens outline at angle th: flat brow, fuller below towards the cheek."""
    n = 2.0 + 1.3 * square
    c, s = np.cos(th), np.sin(th)
    r = (np.abs(c / (w / 2)) ** n + np.abs(s / (h / 2)) ** n) ** (-1 / n)
    return r * (1 - 0.050 * np.exp(-((th - 1.75) / 0.55) ** 2)) * (1 + 0.035 * np.cos(th + 0.9))


def acetate(name, kind="tortoise"):
    """Frame plastic cut from a block: tortoise, or any hex colour. The colour lies in depth, under a polished skin."""
    m = shade.Mat(name)
    v = m.coord()
    if kind == "tortoise":
        warp = m.noise(v, 45, 3, 0.55, 1.6)
        blot = m.remap(m.f("ADD", warp, m.f("MULTIPLY", m.noise(v, 170, 3), 0.18)), 0.50, 0.64)
        col = m.mix(blot, (0.36, 0.115, 0.018), (0.014, 0.005, 0.003))
        col = m.mix(m.remap(m.noise(m.coord((1, 1, 1), ), 75, 2), 0.60, 0.70), col, (0.55, 0.23, 0.045))
        clear = m.f("MULTIPLY", m.f("SUBTRACT", 1.0, blot), 0.25)
    else:
        c = bm.srgb(kind)
        col, clear = m.mix(m.noise(v, 60, 3), tuple(x * 0.93 for x in c), tuple(min(1, x * 1.05) for x in c)), 0.0
    rough = m.f("ADD", 0.10, m.f("MULTIPLY", m.remap(m.noise(v, 130, 5, 0.65), 0.45, 0.75), 0.13))
    return m.done(m.bsdf(col, rough, m.bump(m.noise(v, 95, 2), 0.00005, 0.5), Transmission_Weight=clear, IOR=1.49, Coat_Weight=0.6, Coat_Roughness=0.05))


def sunglasses(frame="tortoise", tint=(0.10, 0.085, 0.06), w=0.050, h=0.043, bridge=0.020, square=0.5, rim=0.0048, brand="", fade=0.55, spread=5.0):
    """Open sunglasses standing on their lower rim and the tips of the temples, lenses towards -Y. frame: "tortoise" or
    a hex colour. tint: how much light the top of the lens lets through; fade 0-1 clears it towards the cheek. The
    lenses mirror whatever stands before them: give them a window or a card, `light.place_photo` helps."""
    mat, metal = acetate("Acetate", frame), shade.metal("Hinge metal", GOLD, 0.2)
    cx, T, M = (bridge + w) / 2, 0.0021, 260
    lift = -min(_lens(np.linspace(0, 2 * math.pi, 400), w, h, square) * np.sin(np.linspace(0, 2 * math.pi, 400))) + rim + 0.0002

    def field(x, z):  # below zero inside the front
        a, d = np.arctan2(z, x - cx), np.hypot(x - cx, z)
        ear = 0.0052 * np.exp(-((a - 0.42) / 0.26) ** 2)  # the end piece that carries the hinge
        f1 = d - _lens(a, w, h, square) - rim * (1 + 0.22 * np.sin(a)) - ear
        f2 = max(abs(z - 0.0062) - 0.0036, x - cx * 0.6)
        k = 0.0028
        return -k * np.logaddexp(-f1 / k, -f2 / k)
    half = []
    for a in np.linspace(-math.pi, math.pi, 720, endpoint=False):
        lo, hi = 0.0, 0.06
        for _ in range(28):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if field(cx + mid * math.cos(a), mid * math.sin(a)) < 0 else (lo, mid)
        half.append((cx + lo * math.cos(a), lo * math.sin(a)))
    half = [p for p in half if p[0] > 0.0]
    # start below the bridge, go round the outside, end above it
    cut = max(range(len(half)), key=lambda i: math.dist(half[i], half[i - 1]))
    half = half[cut:] + half[:cut]
    outer = half + [(-x, z) for x, z in reversed(half)]
    th = np.linspace(0, 2 * math.pi, M, endpoint=False)
    rr = _lens(th, w, h, square)
    cu = bpy.data.curves.new("Front", "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude, cu.bevel_depth, cu.bevel_resolution, cu.offset = "2D", "BOTH", T - 0.0011, 0.0011, 5, -0.0011
    for loop in (outer, [(cx + r * math.cos(a), r * math.sin(a)) for r, a in zip(rr, th)], [(-cx - r * math.cos(a), r * math.sin(a)) for r, a in zip(rr, th)]):
        sp = cu.splines.new("POLY")
        sp.points.add(len(loop) - 1)
        for q, p in zip(sp.points, loop):
            q.co = (p[0], p[1], 0, 1)
        sp.use_cyclic_u = True
    tmp = bpy.data.objects.new("Front tmp", cu)
    bpy.context.scene.collection.objects.link(tmp)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    b = bmesh.new()
    b.from_mesh(me)
    bmesh.ops.remove_doubles(b, verts=b.verts[:], dist=1e-6)
    for i in range(-37, 38):  # cut into strips so that the front can bend round a face
        bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(i * 0.002, 0, 0), plane_no=(1, 0, 0))

    def wrap(x, y, z):
        return (x, y + 1.9 * x * x, z)
    for q in b.verts:
        q.co = wrap(q.co.x, -q.co.z, q.co.y + lift)
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    b.to_mesh(me)
    b.free()
    for f in me.polygons:
        f.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(28))
    front = bpy.data.objects.new("Glasses front", me)
    bpy.context.scene.collection.objects.link(front)
    me.materials.clear()
    me.materials.append(mat)
    out = [front]
    m = shade.Mat("Tinted lens")
    zz = m.remap(m.xyz(m.coord())[2], lift - h * 0.45, lift + h * 0.40)
    lo = tuple(t + (0.92 - t) * fade for t in tint)
    tr, gl, mx, fr = m.n("BsdfTransparent"), m.n("BsdfGlossy"), m.n("MixShader"), m.n("Fresnel")
    m.L.new(m.mix(zz, lo, tint), tr.inputs[0])
    gl.inputs["Roughness"].default_value = 0.012
    fr.inputs["IOR"].default_value = 1.62
    m.L.new(fr.outputs[0], mx.inputs[0])
    m.L.new(tr.outputs[0], mx.inputs[1])
    m.L.new(gl.outputs[0], mx.inputs[2])
    lm = m.done(mx.outputs[0])
    for s in (1, -1):
        V, F, K = [(s * cx, 0, 0)], [], 24
        for j in range(1, K + 1):
            V += [(s * (cx + (r + 0.0005) * j / K * math.cos(a)), 0, (r + 0.0005) * j / K * math.sin(a)) for r, a in zip(rr, th)]
        P = []
        for x, _y, z in V:
            q = wrap(x, 0, z + lift)
            P.append((q[0], q[1] - 0.0016 + 2.6 * ((x - s * cx) ** 2 + z * z), q[2]))
        F = [(0, 1 + i, 1 + (i + 1) % M) for i in range(M)] + [(1 + (j - 1) * M + i, 1 + j * M + i, 1 + j * M + (i + 1) % M, 1 + (j - 1) * M + (i + 1) % M) for j in range(1, K) for i in range(M)]
        out.append(props.mesh("Lens", P, F, lm))
        # temple: straight to the ear, then down to the table
        x0 = cx + w / 2 + rim + 0.0008
        y0, z0 = wrap(x0, 0, 0)[1] + 0.0012, lift + 0.0088
        rings, N = [], 90
        for j in range(N + 1):
            t = j / N
            u = t * 0.142
            bend = max(0.0, u - 0.092)
            y, z = y0 + u - 5.2 * bend ** 2, z0 - (z0 - 0.0034) * (bend / 0.050) ** 1.55
            dy, dz = 1 - 10.4 * bend, -(z0 - 0.0034) * 1.55 * (max(bend, 1e-6) / 0.050) ** 0.55 / 0.050 if bend else 0.0
            ln = math.hypot(dy, dz)
            ny, nz = -dz / ln, dy / ln
            hh = (0.0044 - 0.0014 * min(1, u / 0.05) + 0.0010 * max(0, (u - 0.09) / 0.052)) * (1 if t < 0.97 else math.sqrt(max(0.02, 1 - ((t - 0.97) / 0.031) ** 2)))
            tt = 0.0019 * (1 if t < 0.97 else math.sqrt(max(0.02, 1 - ((t - 0.97) / 0.031) ** 2)))
            x = x0 - 0.0012 - math.sin(math.radians(spread)) * u * 0.9
            ring = []
            for i in range(40):
                a = 2 * math.pi * i / 40
                ca, sa = math.cos(a), math.sin(a)
                p, q = tt * math.copysign(abs(ca) ** 0.62, ca), hh * math.copysign(abs(sa) ** 0.62, sa)
                ring.append((s * (x + p), y + ny * q, z + nz * q))
            rings.append(ring)
        tem = _loops("Temple", np.array(rings if s > 0 else rings[::-1]), mat)
        out.append(tem)
        for dz in (0.0017, -0.0017):  # the two pins that hold the hinge, set flush in the front
            pin = props.revolve("Hinge pin", [(0, 0.00030), (0.00060, 0.00026), (0.00085, 0), (0.00085, -0.001), (0, -0.001)], metal, 32)
            px = cx + w / 2 + rim * 0.55
            pin.location, pin.rotation_euler = (s * px, wrap(px, 0, 0)[1] - T - 0.00005, z0 + dz), (math.radians(90), 0, 0)
            out.append(pin)
        hg = props.block("Hinge", 0.0030, 0.0062, 0.0042, 0.0006, 0.0004, metal, z=-0.0021)
        hg.location = (s * (x0 - 0.0040), y0 + 0.0028, z0)
        out.append(hg)
        pad = props.revolve("Nose pad", [(0, 1), (0.38, 0.92), (0.71, 0.71), (0.92, 0.38), (1, 0), (0.92, -0.38), (0.71, -0.71), (0.38, -0.92), (0, -1)], mat, 40, sharp=80)
        pad.scale, pad.location, pad.rotation_euler = (0.0021, 0.0046, 0.0072), (s * (bridge / 2 - 0.0030), 0.0040, lift - 0.0035), (0, math.radians(-s * 16), math.radians(s * 24))
        out.append(pad)
    if brand:
        x = cx + w / 2 + rim
        t = props.text(brand, 0.0030, shade.metal("Glasses print", GOLD, 0.25), (0.09, wrap(x, 0, 0)[1] + 0.030, lift + 0.0076), rot=(90, 0, 90), spacing=1.2)
        out += props.stick([t], next(o for o in out if o.name.startswith("Temple")), along=(-1, 0, 0))
    return out


def compact(powder="#d9a184", case="#1c1a1b", metal=GOLD, brand="NAME", r=0.0340, open=108.0, used=0.8, seed=0):
    """A pressed-powder compact, open: lacquered case with a metal line, a mirror in the lid, a metal pan, powder pressed
    with rays and already touched by a brush (used 0-1), a little fallout on the rim. Hinge at +Y; `open` in degrees."""
    from .nature import _fbm3
    rng = np.random.default_rng(seed + 5)
    body, gold = shade.gloss("Compact case", case, 0.09), shade.metal("Compact metal", metal, 0.16, spun=True)
    hb, hl, pr, pz = 0.0088, 0.0060, r - 0.0052, 0.0071
    base = props.revolve("Compact base", [(0, 0.0004), (r - 0.0050, 0.0004), (r - 0.0042, 0), (r - 0.0026, 0.0002), (r - 0.0008, 0.0014), (r, 0.0034), (r, hb - 0.0008), (r - 0.0004, hb - 0.0002), (r - 0.0012, hb),
                                           (pr + 0.0016, hb), (pr + 0.0010, hb - 0.0004), (pr + 0.0008, hb - 0.0012), (pr + 0.0008, 0.0030), (0, 0.0030)], body, 256, 42)
    line = props.revolve("Compact line", [(r - 0.0004, hb - 0.0030), (r + 0.00016, hb - 0.0029), (r + 0.00016, hb - 0.0021), (r - 0.0004, hb - 0.0020)], gold, 256, 42)
    pan = props.revolve("Pan", [(pr - 0.0003, 0.0032), (pr - 0.0003, pz + 0.0002), (pr - 0.0001, pz + 0.0006), (pr + 0.0003, pz + 0.0006), (pr + 0.0005, pz + 0.0002), (pr + 0.0005, 0.0032)], gold, 256, 42)
    # the cake: pressed rays, a brushed hollow where they are gone, grains torn loose
    nr, na = 260, 1100
    A, Q = np.meshgrid(np.linspace(0, 2 * math.pi, na, endpoint=False), np.linspace(0, 1, nr), indexing="ij")
    X, Y = Q * np.cos(A), Q * np.sin(A)

    def fb(fr, oc=3, off=0.0, sx=1.0):
        return _fbm3(np.stack([X * sx, Y, 0 * X + off + seed], -1).reshape(-1, 3), fr, oc).reshape(na, nr) - 0.5
    cx, cy = X, Y + 0.62
    rays = np.clip(0.5 + 1.5 * np.sin(np.arctan2(cy, cx) * 46), 0, 1) * np.clip((np.hypot(cx, cy) - 0.42) / 0.03, 0, 1)
    sun = np.clip((0.36 - np.hypot(cx, cy)) / 0.02, 0, 1)
    t = 0.5
    u, v = (X - 0.16) * math.cos(t) + (Y + 0.10) * math.sin(t), -(X - 0.16) * math.sin(t) + (Y + 0.10) * math.cos(t)
    d = np.hypot(u / 0.62, v / 0.27) + 0.35 * fb(3, 3)
    worn = np.clip((1.0 - d) / 0.45, 0, 1) * used
    streak = fb(26, 3, 3, 0.10) if t == 0 else _fbm3(np.stack([u * 1.6, v * 26, 0 * u + 3 + seed], -1).reshape(-1, 3), 1.0, 3).reshape(na, nr) - 0.5
    H = 0.00030 * np.maximum(rays, sun) * (1 - np.clip(worn * 1.7, 0, 1)) - 0.00085 * worn + 0.00016 * worn * streak * 2 + 0.00005 * fb(40, 3) - 0.0009 * np.clip((Q - 0.965) / 0.035, 0, 1) ** 2
    P = np.stack([X * (pr - 0.0004), Y * (pr - 0.0004), pz + H], -1).reshape(-1, 3)
    m = shade.Mat("Pressed powder")
    c = bm.srgb(powder)
    at = m.n("Attribute")
    at.attribute_name = "worn"
    w = at.outputs["Fac"]
    vv = m.coord()
    grain = m.noise(vv, 5200, 3)
    col = m.mix(w, m.mix(m.noise(vv, 260, 4), tuple(x * 0.92 for x in c), tuple(min(1, x * 1.05) for x in c)), tuple(min(1, x * 1.16) for x in c))
    pm = m.done(m.bsdf(col, m.f("ADD", 0.62, m.f("MULTIPLY", w, 0.25)), m.bump(m.f("ADD", grain, m.f("MULTIPLY", m.noise(vv, 1500, 3), 0.7)), 0.00005, 0.7), Specular_IOR_Level=0.35, Sheen_Weight=0.15, Sheen_Roughness=0.4))
    cake = props.mesh("Powder", [tuple(p) for p in P], [((i % na) * nr + j, (i % na) * nr + j + 1, ((i + 1) % na) * nr + j + 1, ((i + 1) % na) * nr + j)[::-1] for i in range(na) for j in range(nr - 1)], pm)
    cake.data.attributes.new("worn", "FLOAT", "POINT").data.foreach_set("value", worn.astype(np.float32).ravel())
    out = [base, line, pan, cake]
    if used:  # fallout: thrown along the stroke, on the cake and over the rim
        V, F = [], []
        for _ in range(int(900 * used)):
            s = float(np.clip(rng.lognormal(-9.4, 0.45), 0.00003, 0.00026))
            k, q = rng.normal(0.35, 0.50), rng.normal(0, 0.22)
            x, y = (0.16 + k * math.cos(t) - q * math.sin(t)) * pr, (-0.10 + k * math.sin(t) + q * math.cos(t)) * pr
            e = math.hypot(x, y)
            if e > r - 0.0014 or pr - 0.0006 < e < pr + 0.0018:
                continue
            i, j = int((math.atan2(y, x) % (2 * math.pi)) / (2 * math.pi) * na) % na, min(nr - 1, int(e / pr * nr))
            z = P[i * nr + j][2] if e < pr else hb
            B = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float) * rng.uniform(0.6, 1.2, (6, 1)) * s
            n = len(V)
            V += [tuple(b + (x, y, z + s * 0.5)) for b in B]
            F += [(n + a, n + b, n + c_) for a, b, c_ in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5))]
        out.append(props.mesh("Fallout", V, F, pm, smooth=False))
    # the lid, modelled shut and swung open about the hinge
    g = 0.0003
    z0, z1 = hb + g, hb + g + hl
    lid = [props.revolve("Compact lid", [(0, z1), (r - 0.0060, z1 - 0.0001), (r - 0.0026, z1 - 0.0006), (r - 0.0007, z1 - 0.0020), (r, z1 - 0.0038), (r, z0 + 0.0008), (r - 0.0004, z0 + 0.0002), (r - 0.0012, z0),
                                          (r - 0.0034, z0), (r - 0.0040, z0 + 0.0004), (r - 0.0042, z0 + 0.0012), (0, z0 + 0.0012)], body, 256, 42),
           props.revolve("Mirror", [(0, z0 + 0.0008), (r - 0.0056, z0 + 0.0008), (r - 0.0045, z0 + 0.00105), (r - 0.0044, z0 + 0.0012)], shade.metal("Mirror", (0.90, 0.92, 0.92), 0.012), 256, 30)]
    y = r + 0.0004
    piv = Matrix.Translation((0, y, hb + g / 2)) @ Matrix.Rotation(-math.radians(open), 4, "X") @ Matrix.Translation((0, -y, -(hb + g / 2)))
    for o in lid:
        o.data.transform(piv)
        o.data.update()
    out += lid
    if brand:  # on top of the lid: seen when it is shut, or from behind
        pt = props.text(brand, min(0.0052, 0.040 / max(3, len(brand))), gold, (0, 0, z1 + 0.00005), rot=(0, 0, 0), spacing=1.3)
        pt.matrix_basis = piv @ pt.matrix_basis
        out.append(pt)
    for a, b in ((-0.0100, -0.0036), (-0.0034, 0.0034), (0.0036, 0.0100)):
        out.append(props.revolve("Hinge", [(0, a), (0.0014, a), (0.0016, a + 0.0002), (0.0016, b - 0.0002), (0.0014, b), (0, b)], gold, 48, 42))
        out[-1].rotation_euler, out[-1].location = (0, math.pi / 2, 0), (0, y + 0.0002, hb + g / 2)
    clasp = props.block("Clasp", 0.0085, 0.0016, 0.0034, 0.0007, 0.0004, gold, z=hb - 0.0050)
    clasp.location.y = -r - 0.0002
    out.append(clasp)
    return out


def powder_brush(hair="#3a2118", handle="#1c1a1b", metal=GOLD, r=0.0068, seed=0):
    """A make-up brush lying down, hair towards +X, resting on its belly and the end of its handle: 9000 domed hairs, a crimped ferrule, a lacquered handle. The prop that explains a compact."""
    from .parts import tufts
    m = shade.Mat("Brush hair")
    c = bm.srgb(hair)
    hm = m.done(m.bsdf(m.mix(m.noise(m.coord(), 900, 2), tuple(x * 0.6 for x in c), tuple(min(1, x * 1.5) for x in c)), 0.42, Specular_IOR_Level=0.4))
    gold = shade.metal("Ferrule", metal, 0.18, spun=True)
    hairs = tufts("Brush hair", [(0, 0, -0.004)], (0, 0, 1), 0.037, hm, per=9000, r=r * 0.94, thick=0.00004, splay=0.52, dome=0.34, seed=seed)
    fer = props.revolve("Ferrule", [(r * 0.96, 0.0002), (r, 0), (r + 0.0001, 0.0006), (r, -0.0060), (r - 0.0004, -0.0066), (r - 0.0004, -0.0072), (r, -0.0078), (r, -0.0096), (r - 0.0004, -0.0102), (r - 0.0004, -0.0108), (r, -0.0114), (r - 0.0006, -0.0260), (r - 0.0012, -0.0264)], gold, 128, 42)
    k = [(r - 0.0009, -0.0255), (r - 0.0002, -0.0300), (r + 0.0006, -0.0440), (r - 0.0002, -0.0650), (r - 0.0018, -0.0950), (r - 0.0030, -0.1180), (r - 0.0038, -0.1240), (r - 0.0055, -0.1262), (0, -0.1266)]
    stick_ = props.revolve("Brush handle", k, shade.gloss("Brush lacquer", handle, 0.08), 128, 50)
    lie = Matrix.Translation((0, 0, 0.0096)) @ Matrix.Rotation(math.radians(90 - 2.6), 4, "Y")
    for o in (hairs, fer, stick_):
        o.matrix_basis = lie
    return [stick_, fer, hairs]
