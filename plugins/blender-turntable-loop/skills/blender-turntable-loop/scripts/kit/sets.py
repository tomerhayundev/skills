"""kit.sets: places to put a product, built from the product outwards.

Rule of the house: build only what the lens sees, but build it whole: a surface with a cause, a far edge that closes
the frame, something between the two, and debris that belongs. Each set returns a dict of what it made.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bm  # noqa: E402
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector, noise as mnoise  # noqa: E402

from . import props, shade  # noqa: E402


def grid(name, x0, x1, y0, y1, step, height, mat, uv=True):
    """A height field from a numpy function height(X, Y) -> Z, UVs in metres."""
    xs, ys = np.arange(x0, x1 + step / 2, step), np.arange(y0, y1 + step / 2, step)
    X, Y = np.meshgrid(xs, ys)
    Z = height(X, Y) * np.ones_like(X)
    nx, ny = len(xs), len(ys)
    me = bpy.data.meshes.new(name)
    i = np.arange((ny - 1) * nx).reshape(ny - 1, nx)[:, :-1].ravel()
    f = np.stack([i, i + 1, i + nx + 1, i + nx], 1)
    me.vertices.add(nx * ny)
    me.vertices.foreach_set("co", np.stack([X, Y, Z], -1).astype(np.float32).ravel())
    me.loops.add(f.size)
    me.loops.foreach_set("vertex_index", f.ravel().astype(np.int32))
    me.polygons.add(len(f))
    me.polygons.foreach_set("loop_start", np.arange(0, f.size, 4, dtype=np.int32))
    me.update(calc_edges=True)
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    if uv:
        lay = me.uv_layers.new(name="UVMap")
        lay.data.foreach_set("uv", np.stack([X.ravel()[f.ravel()], Y.ravel()[f.ravel()]], -1).astype(np.float32).ravel())
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    bm.assign(ob, mat)
    return ob


def fbm(X, Y, octaves=5, seed=0, gain=0.5):
    """Smooth fractal noise on arrays, 0-1, one feature per unit."""
    out, amp, tot = np.zeros_like(X, float), 1.0, 0.0
    for o in range(octaves):
        rng = np.random.default_rng(seed + o * 101)
        T = rng.random((256, 256))
        x, y = X * 2 ** o + 31.7 * o + 1000, Y * 2 ** o + 17.3 * o + 1000
        xi, yi = np.floor(x).astype(int), np.floor(y).astype(int)
        fx, fy = x - xi, y - yi
        fx, fy = fx ** 3 * (fx * (fx * 6 - 15) + 10), fy ** 3 * (fy * (fy * 6 - 15) + 10)
        g = lambda a, b: T[b % 256, a % 256]
        out += amp * ((g(xi, yi) * (1 - fx) + g(xi + 1, yi) * fx) * (1 - fy) + (g(xi, yi + 1) * (1 - fx) + g(xi + 1, yi + 1) * fx) * fy)
        tot += amp
        amp *= gain
    return out / tot


# ------------------------------------------------------------------------------------------------ indoors


def table(mat, wall=None, w=1.6, d=0.75, thick=0.032, front=0.30, wall_gap=0.0, boards=0):
    """A table top at z = 0 with a real front edge, and a wall behind it. boards: number of planks across (wood)."""
    out = {}
    y0 = -front
    if boards:
        tops = []
        bw = d / boards
        for i in range(boards):
            b = props.block("Board", w, bw - 0.0006, thick, 0.0015, 0.0012, mat, z=-thick)
            b.location = (0, y0 + bw * (i + 0.5), random.Random(i).uniform(-0.00025, 0.0))
            tops.append(b)
        core = props.block("Core", w - 0.01, d - 0.01, thick * 0.6, 0.001, 0.0005, shade.soft_touch("Core", "#1a120c", 0.9), z=-thick * 0.9)
        core.location.y = y0 + d / 2
        out["top"] = tops
    else:
        t = props.block("Table", w, d, thick, 0.004, 0.0022, mat, z=-thick)
        t.location.y = y0 + d / 2
        out["top"] = [t]
    if wall:
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, y0 + d + wall_gap, 0.9), rotation=(math.radians(90), 0, 0))
        wo = bpy.context.active_object
        wo.name = "Wall"
        wo.scale = (5, 3.2, 1)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        bm.assign(wo, wall)
        out["wall"] = wo
    return out


def cloth(w=0.6, d=0.5, loc=(0, 0, 0.10), over=(), mat=None, n=110, frames=70, crumple=0.06, seed=0, turn=12, stiff=3.0, slack=0.16):
    """A real cloth drop: a sheet falls crumpled over the table and whatever stands in `over`, then is frozen as a
    mesh with UVs in metres (shade.weave needs them). slack: how much narrower than its own length it lands, which is what makes folds
    (0.05 laid flat, 0.16 dropped, 0.3 heaped). Put the table in `over`, or it falls through. About 5-25 s. Objects in `over` become colliders."""
    rng = random.Random(seed)
    nx, ny = n, max(8, int(n * d / w))
    vs, uv, fs = [], [], []
    for j in range(ny):
        for i in range(nx):
            x, y = (i / (nx - 1) - 0.5) * w, (j / (ny - 1) - 0.5) * d
            uv.append((x, y))
            q = Vector((x * 5 + seed * 9.1, y * 5, 0.3 * seed))
            vs.append((x * (1 - slack) + crumple * 0.35 * mnoise.noise(q + Vector((7, 0, 0))), y * (1 - slack * 0.7) + crumple * 0.35 * mnoise.noise(q + Vector((0, 9, 0))), crumple * (mnoise.fractal(q, 1.0, 2.0, 3) + 0.6)))
    for j in range(ny - 1):
        for i in range(nx - 1):
            k = j * nx + i
            fs.append((k, k + 1, k + nx + 1, k + nx))
    ob = props.mesh("Cloth", vs, fs, mat, uv=uv)
    ob.location = loc
    ob.rotation_euler.z = math.radians(turn)
    mods = []
    for o in over:
        if o.type == "MESH":
            c = o.modifiers.new("Collide", "COLLISION")
            o.collision.thickness_outer = 0.0015
            o.collision.cloth_friction = 18
            mods.append((o, c))
    md = ob.modifiers.new("Cloth", "CLOTH")
    s = md.settings
    s.quality = 7
    s.mass = 0.18
    s.tension_stiffness = s.compression_stiffness = 22
    s.shear_stiffness = 8
    s.bending_stiffness = stiff * 0.05
    s.air_damping = 2.0
    cs = md.collision_settings
    cs.use_self_collision, cs.self_distance_min, cs.distance_min = True, 0.0012, 0.0012
    sc = bpy.context.scene
    was = sc.frame_current, sc.frame_start, sc.frame_end
    sc.frame_start, sc.frame_end = 1, frames
    md.point_cache.frame_start, md.point_cache.frame_end = 1, frames
    for f in range(1, frames + 1):
        sc.frame_set(f)
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    ob.modifiers.clear()
    ob.data = me
    for o, c in mods:
        o.modifiers.remove(c)
    sc.frame_start, sc.frame_end = was[1], was[2]
    sc.frame_set(was[0])
    sub = ob.modifiers.new("Smooth", "SUBSURF")
    sub.levels = sub.render_levels = 2
    so = ob.modifiers.new("Thick", "SOLIDIFY")
    so.thickness, so.offset = 0.0007, 0
    return ob


def podium(kind="steps", mat=None, s=0.12):
    """Plinths for a hero. steps: two offset blocks; disc: a low round; slab: a broken slab on a stone; arch: a niche
    behind. The hero stands at the returned 'top' point."""
    mat = mat or shade.travertine("Travertine")
    out, top = [], Vector((0, 0, 0))
    if kind == "steps":
        a = props.block("Block A", s * 1.5, s * 1.15, s * 0.42, 0.0012, 0.0010, mat)
        b = props.block("Block B", s * 1.05, s * 0.9, s * 0.95, 0.0012, 0.0010, mat)
        b.location, b.rotation_euler.z = (s * 1.02, s * 0.55, 0), math.radians(-14)
        a.rotation_euler.z = math.radians(5)
        out, top = [a, b], Vector((0, 0, s * 0.42))
    elif kind == "disc":
        a = props.lathe("Disc", [(0, 0), (s * 0.98, 0), (s, 0.0015), (s, s * 0.2 - 0.002), (s * 0.985, s * 0.2), (0, s * 0.2)], mat, 200)
        out, top = [a], Vector((0, 0, s * 0.2))
    elif kind == "slab":
        a = slate(s * 2.5, s * 1.8, s * 0.15, mat)
        out, top = [a], Vector((0, 0, s * 0.15))
    elif kind == "arch":
        a = props.lathe("Disc", [(0, 0), (s * 0.98, 0), (s, 0.0015), (s, s * 0.2 - 0.002), (s * 0.985, s * 0.2), (0, s * 0.2)], mat, 200)
        W, H, T = s * 2.0, s * 3.0, s * 0.30
        ri = s * 0.72
        prof = [(-W / 2, 0), (-ri, 0)] + [(-ri * math.cos(q), H * 0.60 + ri * math.sin(q)) for q in np.linspace(0, math.pi, 40)] + [(ri, 0), (W / 2, 0), (W / 2, H), (-W / 2, H)]
        rings = [[(x, y, z) for x, z in prof] for y in (0, T)]
        b = props.mesh("Arch", *props.loft(rings), mat, smooth=False)
        b.location = (0, s * 1.25, 0)
        bv = b.modifiers.new("b", "BEVEL")
        bv.width, bv.segments, bv.limit_method = 0.0012, 3, "ANGLE"
        out, top = [a, b], Vector((0, 0, s * 0.2))
    return {"objs": out, "top": top}


def slate(w=0.30, d=0.21, t=0.018, mat=None, seed=4, layers=7):
    """A split slab: crisp ledges round the broken edge, a cleft top with thin steps, flat in the middle for the hero."""
    n, inner = 1100, 260
    q = np.linspace(0, 2 * np.pi, n, endpoint=False)
    cx, cy = np.cos(q), np.sin(q)
    sq = (np.abs(cx) ** 2.7 + np.abs(cy) ** 2.7) ** (-1 / 2.7)  # between an oval and a rectangle
    big = 1 + 0.16 * (fbm(cx[None] * 1.3 + 5, cy[None] * 1.3, 3, seed)[0] - 0.5)
    rings = []
    rng = np.random.default_rng(seed)
    zs = np.concatenate([[0], np.sort(rng.uniform(0.08, 0.92, layers - 1)), [1]]) * t
    for k in range(layers):
        f = fbm(cx[None] * 5 + 9 * k, cy[None] * 5 + 3 * k, 6, seed + k)[0] - 0.5
        rr = sq * big * (1 - 0.012 * k + 0.075 * f)
        rings += [(rr, np.full(n, zs[k])), (rr * (1 - 0.0015), np.full(n, zs[k + 1]))]
    edge = rings[-1][0]
    for i in range(1, inner + 1):
        u = 1 - i / inner
        x, y = cx * edge * u, cy * edge * u
        h = fbm(x[None] * 2.2 + 3, y[None] * 2.2 + 7, 5, seed + 50)[0]
        q_ = np.clip((h - 0.52) * 14 + 0.5 * (fbm(x[None] * 26, y[None] * 26, 3, seed + 9)[0] - 0.5), 0, 4)
        step = (np.floor(q_) + np.clip((q_ % 1) / 0.12, 0, 1) - 1).clip(0) * 0.045 * t * np.clip((u - 0.50) / 0.12, 0, 1)
        rings.append((edge * u, t - step + 0.004 * t * (h - 0.5) * (u > 0.5)))
    V = [(r * c * w / 2, r * s_ * d / 2, z) for R, Z in rings for r, c, s_, z in zip(R, cx, cy, Z)]
    F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(rings) - 1) for i in range(n)]
    ob = props.mesh("Slate", V, F, mat or shade.stone("Slate", "#4b4d51", 0.62))
    bm.smooth(ob, 28)
    return ob


def tile_wall(y=0.45, x=(-0.7, 0.7), z=(0.0, 0.75), tile=(0.15, 0.075), grout=0.003, colour="#e4ded0", bond=0.5, seed=0, hand=1.0):
    """A kitchen splashback: glazed tiles set by hand, each a hair out of plane, so every one catches the window
    differently. hand: 0 pressed by a machine, 1 a good handmade tile (soft waves, uneven edges), 2 rustic. tile (width, height) metres; bond 0.5 brick, 0 stacked. Returns the objects; `y` is the tile face."""
    rng = np.random.default_rng(seed)
    c0 = np.array(shade._c(colour)[:3])  # no two firings match: four glazes, dealt at random
    glazes = [shade.ceramic(f"Tile {k}", tuple(np.clip(c0 * q, 0, 1)) + (1.0,), 0.12, 0.15, 0.6) for k, q in enumerate((1.0, 0.93, 1.04, 0.86))]
    glaze = glazes[0]
    tw, th = tile
    out = [props.block("Grout", x[1] - x[0] + tw, 0.02, z[1] - z[0], 0.001, 0.0005, shade.stone("Grout", "#b9b2a4", 0.9), z=z[0])]
    out[0].location = ((x[0] + x[1]) / 2, y + 0.0125, 0)
    W, H, nx, nz_ = tw - grout, th - grout, 36, 18
    kinds = []
    for k in range(7):  # seven pressings, turned and dealt at random: the same tile twice in a row is what gives a wall away
        V, F, q = [], [], rng.uniform(-50, 50, 3)
        for j in range(-1, nz_ + 2):
            for i in range(-1, nx + 2):
                u, v = min(1, max(0, i / nx)), min(1, max(0, j / nz_))
                rim = i in (-1, nx + 1) or j in (-1, nz_ + 1)
                ex, ez = (0.5 - abs(u - 0.5)) * W, (0.5 - abs(v - 0.5)) * H
                n = mnoise.noise(Vector((u * W * 38, v * H * 38, 0)) + Vector(q)) + 0.35 * mnoise.noise(Vector((u * W * 110, v * H * 110, 9)) + Vector(q))
                wob = 0.00045 * hand * mnoise.noise(Vector((u * W * 60, v * H * 60, 20)) + Vector(q))
                e = min(1.0, min(ex, ez) / 0.0026)
                d = 0.0013 * (1 - math.sqrt(max(0, 1 - (1 - e) ** 2))) + 0.00030 * hand * n
                V.append(((u - 0.5) * W + wob * (1 - e), 0.004 if rim else -0.004 + d, (v - 0.5) * H + wob * (1 - e)))
        m = nx + 3
        for j in range(nz_ + 2):
            for i in range(m - 1):
                a = j * m + i
                F.append((a, a + 1, a + m + 1, a + m))
        kinds.append(props.mesh("Tile", V, F, glaze))
    first = list(kinds)
    for r in range(int((z[1] - z[0]) / th)):
        for c in range(int((x[1] - x[0]) / tw) + 2):
            k = int(rng.integers(7))
            t = first[k] if first[k] else kinds[k].copy()
            if not first[k]:
                bpy.context.scene.collection.objects.link(t)
            first[k] = None
            t.location = (x[0] + (c - (r % 2) * bond) * tw + rng.normal(0, 0.00035 * hand), y + 0.004 + rng.normal(0, 0.00025), z[0] + (r + 0.5) * th + rng.normal(0, 0.00030 * hand))
            t.rotation_euler = rng.normal(0, 0.0042, 3)
            t.rotation_euler.y += math.pi * int(rng.integers(2))
            t.material_slots[0].link = "OBJECT"
            t.material_slots[0].material = glazes[rng.choice(4, p=(0.45, 0.25, 0.2, 0.1))]
            out.append(t)
    for k in range(7):
        if first[k]:  # a very small wall may not use every pressing
            bpy.data.objects.remove(first[k])
    return out


def shelf_blur(y, z=0.0, width=1.8, seed=0, palette=("#8a6a4a", "#5d6b5a", "#b9a88c", "#3f4a55", "#a4563a", "#d8cfbf")):
    """What stands far behind a kitchen or living-room table, meant to be out of focus: shelves with jars, books,
    bowls and a plant. Cheap shapes, real colours and sizes."""
    rng = random.Random(seed)
    wood = shade.wood("Shelf wood", "#8a6241")
    out = []
    for k in range(3):
        b = props.block("Shelf", width, 0.24, 0.028, 0.002, 0.0015, wood, z=z + 0.38 * k)
        b.location.y = y
        out.append(b)
        x = -width / 2 + 0.10
        while x < width / 2 - 0.10:
            c = rng.choice(palette)
            t = rng.random()
            zz = z + 0.38 * k + 0.028
            if t < 0.40:
                for _ in range(rng.randint(3, 6)):
                    h, th = rng.uniform(0.17, 0.25), rng.uniform(0.014, 0.032)
                    q = props.block("Bk", th, 0.15, h, 0.001, 0.0008, shade.stone("bc", rng.choice(palette), 0.8, 3, 0.1), z=zz)
                    q.location = (x, y, 0)
                    x += th + 0.001
                    out.append(q)
                x += rng.uniform(0.03, 0.12)
            else:
                r, h = rng.uniform(0.035, 0.065), rng.uniform(0.07, 0.22)
                neck = rng.uniform(0.4, 0.95)
                mm = shade.glass("j", c, 25) if t > 0.85 else shade.ceramic("j", c, 0.35, 0.3)
                q = props.lathe("Jar", [(0, 0), (r * 0.8, 0), (r, h * 0.2), (r, h * 0.6), (r * neck, h * 0.85), (r * neck, h), (r * neck * 0.88, h), (r * neck * 0.88, h * 0.85), (0, h * 0.8)], mm, 64, 1)
                q.location = (x + r, y, zz)
                x += 2 * r + rng.uniform(0.02, 0.10)
                out.append(q)
    return out


def boards_floor(w=5.0, d=5.0, bw=0.14, mat=None, seed=0, y0=-1.0):
    """Floorboards laid in staggered lengths, each its own piece of wood, hairline gaps, sub-millimetre steps.
    With a scan: shade.scan(..., each=True) and no turn: the boards already run into depth and the grain goes with them."""
    rng = random.Random(seed)
    mat = mat or shade.wood("Oak floor", "#a88158", rough=0.42, coat=0.15)
    out = []
    n = int(w / bw) + 1
    for i in range(n):
        y = y0 - rng.uniform(0, 1.8)
        while y < y0 + d:
            L = rng.uniform(1.2, 2.2)
            b = props.block("Floorboard", L, bw - 0.0012, 0.02, 0.0008, 0.0010, mat, z=-0.02)
            b.rotation_euler.z = math.radians(90)
            b.location = (-w / 2 + bw * i, y + L / 2, rng.uniform(-0.0005, 0))
            out.append(b)
            y += L + 0.0008
    return out


# ------------------------------------------------------------------------------------------------ outdoors


def ripple_sand(x0=-0.9, x1=0.9, y0=-0.5, y1=2.2, step=0.004, amp=0.006, wave=0.075, dent=(), mat=None, seed=0):
    """Wind-rippled sand: crests that fork and wander, steep on the lee side, a dent and a pushed-up rim round
    anything that stands in it (dent = [(x, y, r)])."""

    def h(X, Y):
        wob = (fbm(X * 2.2, Y * 1.1, 4, seed) - 0.5) * 0.22 + (fbm(X * 7, Y * 4, 3, seed + 5) - 0.5) * 0.035
        t = ((Y + 0.28 * X + wob) / wave) % 1.0
        saw = np.where(t < 0.68, 0.5 - 0.5 * np.cos(np.pi * t / 0.68), 0.5 + 0.5 * np.cos(np.pi * (t - 0.68) / 0.32))
        k = 0.45 + 0.9 * fbm(X * 3, Y * 3, 3, seed + 9)
        Z = amp * saw * k + 0.05 * (fbm(X * 1.1, Y * 0.9, 3, seed + 3) - 0.5) + 0.0009 * (fbm(X * 120, Y * 120, 2, seed + 7) - 0.5)
        for cx, cy, r in dent:
            q = np.hypot(X - cx, Y - cy)
            Zc = 0.05 * (fbm(np.array([cx * 1.1]), np.array([cy * 0.9]), 3, seed + 3)[0] - 0.5)
            m = np.clip((q - r) / (r * 0.9), 0, 1) ** 0.7
            Z = Z * m + (Zc + 0.001) * (1 - m) + 0.0065 * np.exp(-((q - r * 1.12) / (r * 0.16)) ** 2) * (0.5 + fbm(X * 25, Y * 25, 3, seed + 11))
        return Z

    ob = grid("Sand", x0, x1, y0, y1, step, h, mat or shade.sand("Sand"))
    ob["height0"] = float(h(np.array([[0.0]]), np.array([[0.0]]))[0, 0])
    return ob, h


def dunes(y=3.0, depth=60.0, width=90.0, mat=None, seed=0, amp=2.6):
    """The far ground of a desert: long dunes with one sharp crest each, fading by themselves in the sky's light."""

    def h(X, Y):
        w = (fbm(X * 0.05, Y * 0.05, 4, seed) - 0.5) * 14
        t = ((Y + 0.4 * X + w) / 17.0) % 1.0
        s = np.where(t < 0.74, (t / 0.74) ** 1.4, 1 - ((t - 0.74) / 0.26) ** 0.8)
        near = np.clip((Y - y) / 9.0, 0, 1)
        return amp * s * near * (0.5 + fbm(X * 0.03, Y * 0.03, 2, seed + 4)) - 0.10

    return grid("Dunes", -width / 2, width / 2, y - 1.0, y + depth, 0.16, h, mat or shade.sand("Far sand", grain=400))


def shallow_water(x0=-1.2, x1=1.2, y0=-0.6, y1=2.6, step=0.006, level=0.0, rings=(), amp=0.0012, seed=0, tint=(0.75, 0.9, 0.9)):
    """Still water a hand deep: a real surface with small wind chop and circles round what stands in it
    (rings = [(x, y, strength)])."""

    def h(X, Y):
        Z = level + amp * ((fbm(X * 9, Y * 14, 4, seed) - 0.5) * 2 + 0.6 * (fbm(X * 24, Y * 34, 3, seed + 2) - 0.5))
        for cx, cy, s in rings:
            q = np.hypot(X - cx, Y - cy) * (1 + 0.18 * (fbm(X * 5, Y * 5, 3, seed + 6) - 0.5))  # rings bend and break
            Z = Z + 0.0010 * s * np.sin(2 * np.pi * (q / 0.022) ** 0.85) * np.exp(-q / 0.13) * (0.25 + 1.5 * fbm(X * 7, Y * 7, 2, seed + 8))
        return Z

    return grid("Water", x0, x1, y0, y1, step, h, shade.glass("Water", tint, 1.5, 1.333, smears=0.0))


def stones(X, Y, cell, seed=0, fill=0.8, tilt=0.35):
    """Worley cells as embedded stones: 0-1 height with flat tops, crisp shoulders, each its own level and tilt.
    cell: metres between stones."""
    rng = np.random.default_rng(seed)
    T = rng.random((128, 128, 6))
    x, y = X / cell + 500, Y / cell + 500
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int)
    d1, d2 = np.full(X.shape, 9.0), np.full(X.shape, 9.0)
    pick = np.zeros(X.shape + (6,))
    dx1, dy1 = np.zeros(X.shape), np.zeros(X.shape)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            t = T[(yi + j) % 128, (xi + i) % 128]
            dx, dy = x - (xi + i + 0.1 + 0.8 * t[..., 0]), y - (yi + j + 0.1 + 0.8 * t[..., 1])
            d = np.hypot(dx * (0.75 + 0.5 * t[..., 2]), dy * (1.25 - 0.5 * t[..., 2]))
            near = d < d1
            d2 = np.where(near, d1, np.minimum(d2, d))
            pick = np.where(near[..., None], t, pick)
            dx1, dy1 = np.where(near, dx, dx1), np.where(near, dy, dy1)
            d1 = np.where(near, d, d1)
    e = np.clip((d2 - d1 - 0.05) / 0.28, 0, 1)
    top = 1 - (1 - e) ** 2.2
    lvl = 0.55 + 0.45 * pick[..., 3] + tilt * (dx1 * (pick[..., 4] - 0.5) + dy1 * (pick[..., 5] - 0.5))
    return top * lvl * (pick[..., 2] < fill), pick[..., 3]


def road(x0=-0.55, x1=0.55, y0=-0.75, y1=0.75, step=0.0011, puddles=0.5, seed=0, relief=0.0032, wet=0.9, clear=None):
    """A close piece of road in real relief: stones of three sizes in binder, long dips, and true puddles, a flat sheet
    of water that the road rises out of (so its edge follows every stone). puddles: share under water. clear: (x, y,
    r) a spot kept above water for the product. Returns (road, water, height function)."""

    def h(X, Y):
        a, _ = stones(X, Y, 0.0105, seed, 0.75)
        b, _ = stones(X, Y, 0.0056, seed + 1, 0.85)
        c, _ = stones(X, Y, 0.0027, seed + 2, 0.9)
        big = fbm(X * 2.1, Y * 2.1, 4, seed + 3) - 0.5
        if clear:
            q = np.clip(1 - np.hypot(X - clear[0], Y - clear[1]) / clear[2], 0, 1)
            big = big * (1 - q) + 0.12 * q
        return relief * (np.maximum(a, np.maximum(0.72 * b, 0.42 * c)) - 0.6) + 0.030 * big + 0.0004 * (fbm(X * 500, Y * 500, 2, seed + 4) - 0.5)

    g = grid("Road near", x0, x1, y0, y1, step, h, shade.wet_road("Road", wet))
    xs = np.random.default_rng(1).uniform((x0, y0), (x1, y1), (6000, 2))
    lvl = float(np.quantile(h(xs[:, 0], xs[:, 1]), puddles))
    w = grid("Puddle", x0, x1, y0, y1, 0.02, lambda X, Y: lvl + 0.00004 * (fbm(X * 30, Y * 30, 2, 9) - 0.5), shade.glass("Rainwater", (0.86, 0.84, 0.80), 45.0, 1.333, smears=0.0))
    g["water"] = lvl
    return g, w, h


def street_night(wet=0.9, seed=0, depth=26.0, near=-2.0, clear=(0, 0, 0.17), signs=("#ff5a36", "#ffb347", "#49b6ff", "#ff3d77", "#7dffcf")):
    """A wet road at night, seen from close to the ground: puddled asphalt, a kerb, and a street that is only light
    (shop fronts, lamps, tail lights) far enough back to melt into discs. Rim light comes from the signs."""
    rng = random.Random(seed)
    out = {"lights": []}

    road_ = shade.asphalt("Wet asphalt", wet)
    g, water, h = road(seed=seed, wet=wet, clear=clear)
    out["near"], out["water"] = [g, water], g["water"]
    for a in ((-1.6, 1.6, 0.75, 3.0), (-1.6, -0.55, near, 0.75), (0.55, 1.6, near, 0.75), (-0.55, 0.55, near, -0.75)):
        grid("Road mid", *a, 0.0045, h, bpy.data.materials["Road"])  # the same height function: no seam
    grid("Puddle mid", -1.6, 1.6, 0.75, 3.0, 0.03, lambda X, Y: 0.0 * X + g["water"], water.active_material)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 3.0 + depth / 2, g["water"]))
    f = bpy.context.active_object
    f.scale = (24, depth, 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bm.assign(f, road_)

    def lamp(x, y, z, w, hh, col, s):
        q = props.block("Sign", w, 0.03, hh, min(w, hh) * 0.2, 0.004, shade.glow("Sign", strength=s, rgb=bm.srgb(col)))
        q.location = (x, y, z)
        out["lights"].append(q)
        return q

    for sd in (-1, 1):
        y = 4.5
        while y < depth:
            x = sd * rng.uniform(3.2, 4.4)
            wm = bm.kelvin(rng.choice((2500, 2900, 3400, 4300)))
            hx = "#%02x%02x%02x" % tuple(int(255 * c) for c in wm)
            for _ in range(rng.randint(2, 5)):
                q = 0.045 + 0.10 * rng.random() ** 3  # points of light, not panels: the lens turns points into discs
                lamp(x + rng.uniform(-0.7, 0.7), y + rng.uniform(0, 1.2), rng.uniform(0.4, 2.6), q, q * rng.uniform(0.8, 1.3), hx, rng.uniform(9, 90) ** 1.0)
            if rng.random() < 0.55:
                lamp(x, y + 0.4, rng.uniform(1.6, 3.4), rng.uniform(0.10, 0.5), rng.uniform(0.08, 0.16), rng.choice(signs), rng.uniform(6, 30))
            f_ = props.block("Front", rng.uniform(1.0, 2.0), 0.2, rng.uniform(2.6, 5.5), 0.01, 0.005, shade.concrete("Front", rng.choice(("#3a3530", "#2c3036", "#4a4038"))), z=-0.05)
            f_.location = (sd * (abs(x) + 1.2), y + 0.8, 0)
            if rng.random() < 0.5:  # a lit shop window: a wide dim glow that gives the dark its depth
                q = props.block("Shop", 0.9, 0.02, 1.3, 0.01, 0.004, shade.glow("Shop glow", strength=rng.uniform(0.25, 0.9), rgb=bm.kelvin(rng.choice((2700, 3300, 4600)))), z=0.35)
                q.location = (sd * (abs(x) + 0.9), y + 0.64, 0)
                out["lights"].append(q)
            y += rng.uniform(1.0, 2.2)
    for _ in range(5):
        x, y = rng.uniform(-2.2, 2.2), rng.uniform(9, depth)
        for dx in (-0.6, 0.6):
            lamp(x + dx, y, 0.65, 0.07, 0.06, "#ff2a1a" if x > 0 else "#ffe9c8", 90)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, depth + 3, 5), rotation=(math.radians(90), 0, 0))
    b = bpy.context.active_object
    b.scale = (40, 16, 1)
    bm.assign(b, shade.soft_touch("Buildings", "#0b0d12", 0.9))
    bm.world_colour((0.0035, 0.0055, 0.011), 1.0)
    out["height"] = h
    return out
