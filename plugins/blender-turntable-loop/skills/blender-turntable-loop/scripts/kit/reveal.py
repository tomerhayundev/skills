"""kit.reveal: a product that puts itself together, and a day that breaks over it. Works on kit goods, on a client's file, on
furniture. Build the finished still first; every call here animates towards it, so the last frame is that still.

    reveal.assemble(chair_objs, 1, 70)                         # parts drift apart in the air, then close in order
    rings = reveal.slices(bowl, 5); reveal.stack(rings, bowl, 1, 52)
    reveal.daybreak(sun, 44, 26)                               # dark set, then the sun swings in
    reveal.spray(at, (0, -1, .3), 66)                          # water thrown off: a splash, a shake, a spritz
    reveal.steam((0, 0, .09), r=.03)                           # a hot cup
"""
import math
import os
import random

import bm
import bmesh
import bpy
from mathutils import Matrix, Vector

from . import props, shade


def _ease(t):
    """Gathers speed, arrives soft."""
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (6 * t - 15) + 10)


def _top(o, group):
    while o.parent and o.parent in group:
        o = o.parent
    return o


def assemble(objs, start=1, frames=70, spread=0.55, lift=0.25, turn=28.0, order="up", overlap=0.62, last=(), seed=0, centre=None):
    """An exploded view that closes. Each part waits out along its own direction from the middle, turned a little and still
    drifting, then travels home; order: "up" (feet first), "in" (inner parts first); last: objects that close the show (cushions, a lid, the label). spread: how far out, as a share of
    the product's size; overlap: how much each move shares with the next. Children follow their parent. Returns the frame
    on which the last part lands. Check the first frame with cam.audit: the cloud is bigger than the product."""
    rng, group = random.Random(seed), set(objs)
    parts = [o for o in objs if _top(o, group) is o and o.type in ("MESH", "CURVE", "CURVES", "EMPTY")]
    bpy.context.view_layer.update()

    def middle(o):
        q = [o.matrix_world @ Vector(k) for k in o.bound_box] if o.type != "EMPTY" else [o.matrix_world.translation]
        return sum(q, Vector()) / len(q)
    mid = {o: middle(o) for o in parts}
    P = [o.matrix_world @ Vector(k) for o in parts if o.type != "EMPTY" for k in o.bound_box]
    lo, hi = (Vector([f(p[i] for p in P) for i in range(3)]) for f in (min, max))
    c, size = Vector(centre) if centre else (lo + hi) / 2, (hi - lo).length
    key = (lambda o: mid[o].z) if order == "up" else (lambda o: (mid[o] - c).length)
    parts.sort(key=lambda o: (o in last, key(o) + rng.uniform(0, 0.02) * size))
    n = len(parts)
    each = frames / (1 + (n - 1) * (1 - overlap)) if n > 1 else frames
    each = max(each, frames * 0.34)
    gap = (frames - each) / max(1, n - 1)
    for i, o in enumerate(parts):
        home, m = o.matrix_world.copy(), mid[o]
        d = m - c
        d = Vector((d.x, d.y * 0.8, d.z * 0.9 + 0.02 * size))
        out = d * spread * 2 + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)) * size * 0.05 + Vector((0, 0, lift * size))
        ax = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
        ang, ph = math.radians(turn) * rng.uniform(0.5, 1.0) * rng.choice((-1, 1)), rng.uniform(0, 6.28)
        o.rotation_mode = "QUATERNION"
        f0 = start + gap * i
        par = o.parent.matrix_world.inverted() if o.parent else Matrix()
        for f in range(int(start), int(start + frames) + 2):
            k = 1 - _ease(max(0.0, (f - f0) / each) ** 0.7)  # leaves promptly, or the first second is a still
            bob = 0.006 * size * math.sin((f - start) * 0.09 + ph) * k
            rot = Matrix.Rotation(ang * k * (1 + 0.15 * math.sin((f - start) * 0.05 + ph)), 4, ax)
            loc, q, _s = (par @ Matrix.Translation(out * k + Vector((0, 0, bob))) @ Matrix.Translation(m) @ rot @ Matrix.Translation(-m) @ home).decompose()
            o.location, o.rotation_quaternion = loc, q
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_quaternion", frame=f)
    bpy.context.view_layer.update()
    return int(start + frames)


def slices(ob, n=5, face=None, crumbs=0.10):
    """Cut a closed solid (a turned bowl, a stone, a loaf, a soap) into n level rings with their own cut face; the original is
    left alone and hidden by `stack` until the end. face: material of the cut (default: end grain of wood). crumbs:
    bits smaller than this share of its width are dropped, or they float like dirt. A hollow shell with no thickness
    cannot be sliced."""
    bpy.context.view_layer.update()
    box = [ob.matrix_world @ Vector(k) for k in ob.bound_box]
    lo, hi = min(p.z for p in box), max(p.z for p in box)
    wide = max(max(p[i] for p in box) - min(p[i] for p in box) for i in (0, 1))
    mx, my = (sum(p[i] for p in box) / 8 for i in (0, 1))
    face = face or shade.wood("Cut face", base="#c4915c", dark=0.5, along="Z", rough=0.5, heart=(0.015, 0.02, 0))
    out = []
    for i in range(n):
        z0 = lo + (hi - lo) * i / n if i else lo - 0.01
        z1 = lo + (hi - lo) * (i + 1) / n if i < n - 1 else hi + 0.01
        r = ob.copy()
        r.data = ob.data.copy()
        r.name = f"{ob.name} ring {i}"
        r.animation_data_clear()
        bpy.context.scene.collection.objects.link(r)
        k = props.block("Cutter", wide * 2, wide * 2, z1 - z0, 0.0, 0.0001, face, z=z0)
        k.location.x, k.location.y = mx, my
        md = r.modifiers.new("Cut", "BOOLEAN")
        md.operation, md.object, md.solver, md.material_mode = "INTERSECT", k, "EXACT", "TRANSFER"
        bm.apply_modifiers(r)
        bpy.data.objects.remove(k)
        b = bmesh.new()
        b.from_mesh(r.data)
        seen, drop = set(), []
        for v0 in b.verts:
            if v0 in seen:
                continue
            isle, st = [v0], [v0]
            seen.add(v0)
            while st:
                for e in st.pop().link_edges:
                    for w in e.verts:
                        if w not in seen:
                            seen.add(w)
                            isle.append(w)
                            st.append(w)
            if max((a.co - isle[0].co).length for a in isle) * max(abs(s) for s in r.matrix_world.to_scale()) < crumbs * wide:
                drop += isle
        bmesh.ops.delete(b, geom=drop, context="VERTS")
        b.to_mesh(r.data)
        b.free()
        if len(r.data.polygons):
            out.append(r)
        else:
            bpy.data.objects.remove(r)
    return out


def stack(rings, ob=None, start=1, frames=52, gap=0.20, spin=320.0):
    """The rings hang apart, turning against each other, and land one after another; the untouched original takes over on the
    frame after the last landing. gap: height of air between rings, as a share of the product's width. Returns that frame."""
    P = [r.matrix_world @ Vector(k) for r in rings for k in r.bound_box]
    wide = max(p.x for p in P) - min(p.x for p in P)
    c = Vector((sum(p.x for p in P) / len(P), sum(p.y for p in P) / len(P), 0))
    done = int(start + frames)
    for i, r in enumerate(rings):
        home = r.matrix_world.copy()
        r.rotation_mode = "QUATERNION"
        land = start + (frames - 6) * i / max(1, len(rings) - 1)
        for f in range(int(start), done + 1):
            t = min(1.0, (f - start) / (land - start)) if i else 1.0
            k = 1 - t ** 1.8
            z = i * gap * wide * k + 0.03 * wide * math.sin(f * 0.35 + 1.7 * i) * k
            d = f - land
            if i and 0 < d < 6:  # it settles, wood on wood
                z = 0.010 * wide * math.sin(d / 6 * math.pi) * (0.5 if d > 3 else 1)
            a = math.radians(spin if i % 2 else -spin) * (1 - t) ** 1.3
            r.location, r.rotation_quaternion, _s = (Matrix.Translation(c + Vector((0, 0, z))) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation(-c) @ home).decompose()
            r.keyframe_insert("location", frame=f)
            r.keyframe_insert("rotation_quaternion", frame=f)
        for f, on in ((int(start), True), (done, False)):
            r.hide_render = r.hide_viewport = not on
            r.keyframe_insert("hide_render", frame=f)
            r.keyframe_insert("hide_viewport", frame=f)
    if ob:
        for f, on in ((int(start), False), (done, True)):
            ob.hide_render = ob.hide_viewport = not on
            ob.keyframe_insert("hide_render", frame=f)
            ob.keyframe_insert("hide_viewport", frame=f)
    return done


def daybreak(sun, start=44, frames=26, night=0.02, sky=0.10, swing=44.0, low=19.0):
    """The set waits in near dark; then the sun comes up to full while its shadows sweep round to where the still had them. swing,
    low: degrees it travels sideways and upwards. While it is dark keep a rim or two on the product (`light.softbox(...,
    only=objs)`, dimmed with `cam.dim`), or the first second is black. Meter before calling."""
    full, home = sun.data.energy, sun.matrix_world.to_quaternion()
    d = home @ Vector((0, 0, 1))
    az, el = math.atan2(d.x, d.y), math.asin(max(-1, min(1, d.z)))
    w = bpy.context.scene.world.node_tree.nodes["Background"].inputs["Strength"]
    day = w.default_value
    f1 = int(start + frames * 1.8)
    for f in range(1, f1 + 1):
        k, s = _ease((f - start) / frames), _ease((f - start) / (frames * 1.8))
        a, e = az - math.radians(swing) * (1 - s), max(math.radians(6), el - math.radians(low) * (1 - s))
        v = Vector((math.cos(e) * math.sin(a), math.cos(e) * math.cos(a), math.sin(e)))
        sun.rotation_mode = "QUATERNION"
        sun.rotation_quaternion = v.to_track_quat("Z", "Y")
        sun.keyframe_insert("rotation_quaternion", frame=f)
        sun.data.energy = full * (night + (1 - night) * k)
        sun.data.keyframe_insert("energy", frame=f)
        w.default_value = day * (sky + (1 - sky) * k)
        w.keyframe_insert("default_value", frame=f)
    return f1


def spray(at, out, start, n=220, speed=0.35, slow=8.0, spread=0.65, size=(0.0002, 0.0011), area=0.004, more=0, mat=None, end=None, seed=0):
    """Water thrown from the point `at` towards `out` at frame `start`: beads on real ballistic paths, stretched along their flight. speed: metres a second; slow: how many times slower than life (8 lets the eye follow a splash); area: radius of the patch it leaves from; more: beads that keep coming on every second frame after. Light it from behind, or it reads as glass chips."""
    sc, rng = bpy.context.scene, random.Random(seed)
    end = end or sc.frame_end
    fps = sc.render.fps * slow
    g, v = 9.81 / fps ** 2, speed / fps
    mat = mat or shade.glass("Spray water", (0.96, 0.98, 1.0), ior=1.333, smears=0)
    bank = []
    for k in range(6):
        me = bpy.data.meshes.new("Bead")
        b = bmesh.new()
        bmesh.ops.create_icosphere(b, subdivisions=3, radius=size[0] * (size[1] / size[0]) ** (k / 5))
        b.to_mesh(me)
        b.free()
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.materials.append(mat)
        bank.append(me)
    d = Vector(out).normalized()
    s = d.orthogonal().normalized()
    t = d.cross(s)
    born = [start] * n + [f for f in range(start + 2, end, 2) for _ in range(more)]
    obs = []
    for f0 in born:
        o = bpy.data.objects.new("Bead", bank[min(5, int(rng.random() ** 2.0 * 6))])
        sc.collection.objects.link(o)
        q, a = area * math.sqrt(rng.random()), rng.uniform(0, 2 * math.pi)
        p = Vector(at) + (s * math.cos(a) + t * math.sin(a)) * q
        w = (d * rng.uniform(0.2, 1.0) + s * rng.gauss(0, spread) + t * rng.gauss(0, spread)).normalized() * v * rng.lognormvariate(0, 0.45)
        for f, hide in ((min(f0, sc.frame_start) - 1, True), (f0, False)):
            o.hide_render = o.hide_viewport = hide
            o.keyframe_insert("hide_render", frame=f)
            o.keyframe_insert("hide_viewport", frame=f)
        for f in range(f0, end + 1):
            k = f - f0
            vel = w - Vector((0, 0, g * k))
            o.location = p + w * k - Vector((0, 0, 0.5 * g * k * k))
            o.rotation_euler = vel.to_track_quat("Z", "Y").to_euler()
            e = 1 + 0.35 * min(1.0, vel.length * fps / 0.6) * math.exp(-k / 14)  # it leaves as a thread and rounds up
            o.scale = (e ** -0.5, e ** -0.5, e)
            for path in ("location", "rotation_euler", "scale"):
                o.keyframe_insert(path, frame=f)
        obs.append(o)
    return obs


def steam(at, r=0.028, height=0.16, density=1.0, speed=0.10, slow=2.0, lean=(0.0, 0.0), start=None, end=None, seed=0):
    """Steam off a cup, a kettle's spout, a plate: thin curling threads that rise, widen and dissolve. at: the middle of the hot surface; r: its radius (a cup .03, a spout .005); height: where it is gone; speed: metres a second; slow: 2 is a gentle slow motion; lean: how far (x, y) the draught carries the top. It works in a still too: change `seed` for another moment. It shows only against something dark with a light behind or beside it; on a pale wall it is invisible, so never add density to rescue that."""
    sc = bpy.context.scene
    start, end = start or sc.frame_start, end or sc.frame_end
    W = r * 1.6 + 0.30 * height
    x0, x1, y0, y1 = min(0, lean[0]) - W, max(0, lean[0]) + W, min(0, lean[1]) - W, max(0, lean[1]) + W
    V = [(x, y, z) for z in (0, height) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    m = shade.Mat("Steam")
    ob = props.mesh("Steam", V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m.m, smooth=False)
    ob.location = at
    x, y, z = m.xyz(m.coord())
    rise = m.n("Value")
    rise.name = "Steam rise"
    k = rise.outputs[0]
    for f in (start, end):
        k.default_value = seed * 0.731 + speed * (f - start) / (sc.render.fps * slow)
        k.keyframe_insert("default_value", frame=f)
    for fc in bm.fcurves(m.m.node_tree):
        for q in fc.keyframe_points:
            q.interpolation = "LINEAR"
    h = m.f("DIVIDE", z, height)

    def vec(a, b, c):
        n = m.n("CombineXYZ")
        for i, v in enumerate((a, b, c)):
            m.set(n.inputs[i], v)
        return n.outputs[0]
    up = m.f("SUBTRACT", z, k)
    # the column sways as a whole, more the higher it gets, then small eddies curl its edge
    slow_v, fast_v = vec(seed * 1.7, 3.1, up), vec(x, y, up)

    def push(v, scale, off, amp):
        s = m.n("VectorMath", operation="ADD")
        m.L.new(v, s.inputs[0])
        s.inputs[1].default_value = (off, off * 1.3, off * 0.7)
        return m.f("MULTIPLY", m.f("SUBTRACT", m.noise(s.outputs[0], scale, 2), 0.5), amp)
    grow = m.f("POWER", m.f("MAXIMUM", h, 0.0), 0.8)

    def bent(c, off, to):
        s = m.f("ADD", push(slow_v, 0.9 / height * 2.2, off, 0.62 * height), push(fast_v, 1.1 / (r + 0.012), off + 9, 1.5 * (r + 0.012)))
        return m.f("SUBTRACT", m.f("SUBTRACT", c, m.f("MULTIPLY", s, grow)), m.f("MULTIPLY", m.f("POWER", m.f("MAXIMUM", h, 0.0), 1.4), to))
    px, py = bent(x, 2.0, lean[0]), bent(y, 5.0, lean[1])
    d = m.f("SQRT", m.f("ADD", m.f("MULTIPLY", px, px), m.f("MULTIPLY", py, py)))
    R = m.f("ADD", r * 0.95, m.f("MULTIPLY", h, 0.10 * height))
    core = m.f("SUBTRACT", 1.0, m.remap(m.f("DIVIDE", d, R), 0.25, 1.0))
    sheet = m.noise(vec(px, py, m.f("MULTIPLY", up, 0.42)), 0.95 / (r * 0.75 + 0.004), 3, 0.5, 0.6)
    thread = m.f("POWER", m.f("SUBTRACT", 1.0, m.f("ABSOLUTE", m.f("MULTIPLY", m.f("SUBTRACT", sheet, 0.5), 3.2)), clamp=True), 5.0)
    puff = m.remap(m.noise(vec(m.f("MULTIPLY", x, 0.8), y, m.f("MULTIPLY", up, 0.6)), 3.5 / height, 2), 0.30, 0.66, 0.35, 1.0)  # it comes in breaths, never in level bands
    fade = m.f("MULTIPLY", m.remap(h, 0.0, 0.025), m.f("SUBTRACT", 1.0, m.remap(h, 0.35, 1.0)))
    body = m.f("MULTIPLY", m.f("MULTIPLY", core, m.f("ADD", thread, 0.06)), m.f("MULTIPLY", puff, fade))
    v = m.n("VolumeScatter")
    v.inputs["Color"].default_value = (0.96, 0.97, 1.0, 1)
    v.inputs["Anisotropy"].default_value = 0.55
    m.L.new(m.f("MULTIPLY", body, 1.05 * density / (r + 0.012)), v.inputs["Density"])
    m.L.new(v.outputs[0], m.out.inputs["Volume"])
    ob.visible_shadow = False
    return ob


def shards(objs, n=40, seed=0, inner=None, size=None, weld=0.0003, cache=None):
    """Break a product (any number of closed parts) into about n pieces with flat broken faces: seeds are strewn through its box and
    every part is cut half way between neighbours. inner: material of the break, or a function of the part that gives one. Originals
    are hidden. The pieces keep the part's own space, so grain and weave run on through the breaks. A cushion of many thousand faces takes a
    minute or two: cache, a .blend path, keeps the pieces for the next run (it is made again when the parts or the settings change)."""
    rng = random.Random(seed)
    dg = bpy.context.evaluated_depsgraph_get()
    key = repr((2, n, seed, size, weld, [(o.name, len(o.evaluated_get(dg).to_mesh().vertices), [round(x, 5) for q in o.matrix_world for x in q]) for o in objs]))
    looks = {o.name: ([m for m in o.data.materials] or [None]) for o in objs}
    if cache and os.path.exists(cache):
        with bpy.data.libraries.load(cache) as (had, got):
            got.meshes = [m for m in had.meshes if " shard " in m]
        if got.meshes and got.meshes[0].get("key") == key:
            by, out = {o.name: o for o in objs}, []
            for me in got.meshes:
                o = by[me["part"]]
                for i, x in enumerate(looks[o.name] + [(inner(o) if callable(inner) else inner) or looks[o.name][0]]):
                    me.materials[i] = x
                s = bpy.data.objects.new(me.name, me)
                bpy.context.scene.collection.objects.link(s)
                s.matrix_world = o.matrix_world
                s["home"], s["mid"], s["size"] = tuple(s.location), tuple(me["mid"]), tuple(s.scale)
                out.append(s)
            for o in objs:
                o.hide_render = o.hide_viewport = True
            return out
    lo, hi, c, d = bm.bounds(objs)
    vol = max(d.x * d.y * d.z, 1e-12)
    cell = size or (vol / n) ** (1 / 3)
    pts = []
    for _ in range(n * 40):  # spread out: no two seeds closer than .7 of a cell
        p = Vector(rng.uniform(lo[i], hi[i]) for i in range(3))
        if all((p - q).length > 0.7 * cell for q in pts):
            pts.append(p)
    out = []
    for o in objs:
        src = bmesh.new()
        src.from_mesh(o.evaluated_get(dg).to_mesh())
        src.transform(o.matrix_world)
        bmesh.ops.remove_doubles(src, verts=src.verts, dist=weld)  # close seams, or the pieces are hollow shells
        rim = [e for e in src.edges if e.is_boundary]
        if rim:  # a part sewn from open sheets (a cushion): give every sheet a back
            new = bmesh.ops.holes_fill(src, edges=rim, sides=0)["faces"]
            bmesh.ops.triangulate(src, faces=new)
        a = [min(v.co[i] for v in src.verts) for i in range(3)]
        b = [max(v.co[i] for v in src.verts) for i in range(3)]
        mats = [m for m in o.data.materials] or [None]
        core = (inner(o) if callable(inner) else inner) or mats[0]
        for i, p in enumerate(pts):
            if any(p[k] < a[k] - 2.2 * cell or p[k] > b[k] + 2.2 * cell for k in range(3)):
                continue
            w = src.copy()
            for q in sorted((q for q in pts if q is not p), key=lambda q: (q - p).length)[:26]:
                if not w.faces:
                    break
                r = bmesh.ops.bisect_plane(w, geom=w.verts[:] + w.edges[:] + w.faces[:], plane_co=(p + q) / 2, plane_no=(q - p).normalized(), clear_outer=True, dist=1e-7)
                e = [x for x in r["geom_cut"] if isinstance(x, bmesh.types.BMEdge) and x.is_boundary]
                if e:
                    for f in bmesh.ops.triangle_fill(w, edges=e, use_beauty=True)["geom"]:
                        if isinstance(f, bmesh.types.BMFace):
                            f.material_index, f.smooth = len(mats), False
            if not w.faces:
                w.free()
                continue
            me = bpy.data.meshes.new(f"{o.name} shard {i}")
            m = sum((v.co for v in w.verts), Vector()) / len(w.verts)
            bmesh.ops.recalc_face_normals(w, faces=w.faces)
            w.transform(o.matrix_world.inverted())
            w.to_mesh(me)
            w.free()
            for x in mats + [core]:
                me.materials.append(x)
            s = bpy.data.objects.new(me.name, me)
            bpy.context.scene.collection.objects.link(s)
            s.matrix_world = o.matrix_world
            s["home"], s["mid"], s["size"] = tuple(s.location), tuple(m), tuple(s.scale)
            me["mid"], me["part"], me["key"] = tuple(m), o.name, key
            out.append(s)
        src.free()
        o.hide_render = o.hide_viewport = True
    if cache:
        os.makedirs(os.path.dirname(os.path.abspath(cache)), exist_ok=True)
        bpy.data.libraries.write(cache, {s.data for s in out})
    return out


def whole(objs):
    """The product's own parts as the pieces for `align`: legs, rails, slats, a cushion with its piping. For anything that is really put
    together this beats `shards`: broken furniture reads as wreckage, parts read as craft."""
    out = []
    bpy.context.view_layer.update()
    for o in objs:
        if o.type not in ("MESH", "CURVE") or o.parent is not None:
            continue
        lo, hi, c, d = bm.bounds([o])
        o["home"], o["mid"], o["size"] = tuple(o.location), tuple(c), tuple(o.scale)
        out.append(o)
    return out


def align(pieces, eye, near=0.55, far=1.7, seed=0, floor=0.0, order=None):
    """The trick of the one right angle: every piece slides along its own line of sight to `eye` and is scaled by its distance, so seen from
    there the product is whole and from anywhere else it is a cloud. Keep the lens at `eye` for a few frames while `gather` closes it
    for real: nobody sees that, and then the camera may walk on round a solid thing.
    order: a function piece -> rank (0 stands nearest the eye): an ordered exploded view, layer behind layer, instead of a cloud. Use f/22 or smaller and broad, far lights."""
    rng = random.Random(seed)
    eye = Vector(eye)
    ranks = sorted({order(o) for o in pieces}) if order else []
    for i, o in enumerate(sorted(pieces, key=lambda o: o.name)):
        h = Vector(o["mid"])
        if order:
            o["eye"], o["k"] = tuple(eye), near * (far / near) ** (ranks.index(order(o)) / max(1, len(ranks) - 1))
            continue
        r = max(o.dimensions) / 2
        for _ in range(60):
            k = math.exp(rng.uniform(math.log(near), math.log(far)))
            if (eye + (h - eye) * k).z - r * k > floor:
                break
        else:
            k = 1.0
        o["eye"], o["k"] = tuple(eye), k
    gather(pieces, 0)
    return pieces


def gather(pieces, share, frame=None):
    """Set pieces from `align` (and key them, given a frame): share 0 is the cloud, 1 the solid product."""
    for o in pieces:
        k = math.exp(math.log(o["k"]) * (1 - share))
        eye = Vector(o["eye"])
        o.location, o.scale = eye + (Vector(o["home"]) - eye) * k, Vector(o["size"]) * k
        if frame is not None:
            o.keyframe_insert("location", frame=frame)
            o.keyframe_insert("scale", frame=frame)


def figures(plan, w=0.24, n=30000, z=0.0, seed=0, grain=0.00034, mat=None, rim=0.985, band=0.09, cache=None):
    """Sand on a square plate that a sound drives: at each note the grains leap and gather along the still lines of the plate (Chladni's
    figures). plan: {'notes': [(second, m, n, loudness 0-1.5), ...], 'seconds': length, 'clock': f(frame) -> second or None, 'times':
    every second the film shows}. The grains are worked out once, in order, so cuts and slow motion fit together; a frame
    handler then moves them. m, n: how many still lines; m > n gives rings and lattices, m < n crosses the plate from corner to corner; keep
    both even or both odd for a figure that is the same on all four sides. band: how wide the ridges are. cache: an .npz path, so
    the second run skips the working out. Hide it with `hide_viewport` while `light.meter` runs: the meter casts rays through
    every grain. Returns the object."""
    import hashlib
    import numpy as np

    rng = np.random.default_rng(seed)
    a, notes, total = w / 2 * rim, plan["notes"], plan["seconds"]
    step = 1 / 90
    N = int(total / step) + 2
    p = rng.uniform(-a, a, (n, 2))
    jump, phase, size = rng.uniform(0.4, 1.0, n), rng.uniform(0, 6.28, n), rng.uniform(0.6, 1.35, n)
    lazy = rng.uniform(0.35, 1.0, n)
    own = rng.normal(size=n) * band  # each grain rests a little off the line, so a ridge has width
    keep, k = {}, math.pi / w
    marks = sorted({round(t / step) for t in plan["times"]})
    marks = set(marks)
    sign = hashlib.md5(repr((plan["notes"], total, sorted(marks), w, n, z, seed, grain, rim, band)).encode()).hexdigest()
    if cache and os.path.exists(cache):
        with np.load(cache) as f:
            if str(f["sign"]) == sign:
                keep = dict(zip(f["at"].tolist(), f["co"]))
    for i in range(0 if keep else N):
        s = i * step
        on = [q for q in notes if q[0] <= s]
        amp = np.zeros(n)
        if on:
            t0, m_, n_, loud = on[-1]
            kick = math.exp(-(s - t0) / 0.11) * loud  # a new note first throws the old figure apart
            loud = loud * min(1.0, (s - t0) / 0.05)
            x, y = (p[:, 0] + w / 2) * k, (p[:, 1] + w / 2) * k
            cm, cn, sm, sn = np.cos(m_ * x), np.cos(n_ * x), np.sin(m_ * x), np.sin(n_ * x)
            Cm, Cn, Sm, Sn = np.cos(m_ * y), np.cos(n_ * y), np.sin(m_ * y), np.sin(n_ * y)
            q = 1 if m_ > n_ else -1
            f = cn * Cm + q * cm * Cn - own
            gx, gy = -n_ * sn * Cm - q * m_ * sm * Cn, -m_ * cn * Sm - q * n_ * cm * Sn
            amp = np.minimum(np.abs(f), 1.2) * loud
            d = -np.sign(f)[:, None] * np.stack([gx, gy], 1) / (np.hypot(gx, gy)[:, None] + 0.4)
            p = p + (d * 0.125 * (amp ** 0.8 * lazy)[:, None] + rng.normal(size=(n, 2)) * (0.062 * amp + 0.85 * kick * lazy)[:, None]) * step * (w / 0.24)
            out = np.abs(p) > a
            p = np.where(out, np.sign(p) * (2 * a - np.abs(p)), p)
            amp = np.minimum(amp + 1.3 * kick * lazy, 1.6)
        if i in marks:
            hop = amp * jump * np.abs(np.sin(s * 31 + phase)) * 0.011 * (w / 0.24)
            keep[i] = np.concatenate([p, (z + grain * size * 0.8 + hop)[:, None]], 1).astype(np.float32)
    if cache and not os.path.exists(cache):
        at_ = sorted(keep)
        np.savez(cache, sign=sign, at=np.array(at_), co=np.stack([keep[i] for i in at_]))
    me = bpy.data.meshes.new("Sand")
    me.vertices.add(n)
    me.vertices.foreach_set("co", keep[min(keep)].ravel())
    at = me.attributes.new("size", "FLOAT", "POINT")
    at.data.foreach_set("value", (grain * size).astype(np.float32))
    ob = bpy.data.objects.new("Sand", me)
    bpy.context.scene.collection.objects.link(ob)
    if mat is None:
        g = shade.Mat("Grains")
        mat = g.done(g.bsdf(g.mix(g.random(), shade._c("#cfa767"), shade._c("#f3e2bd")), 0.55))
    me.materials.append(mat)
    ng = bpy.data.node_groups.new("Grains", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    gi, go = ng.nodes.new("NodeGroupInput"), ng.nodes.new("NodeGroupOutput")
    ic, inst, sz, sm_ = ng.nodes.new("GeometryNodeMeshIcoSphere"), ng.nodes.new("GeometryNodeInstanceOnPoints"), ng.nodes.new("GeometryNodeInputNamedAttribute"), ng.nodes.new("GeometryNodeSetMaterial")
    ic.inputs["Subdivisions"].default_value = 1
    sz.data_type, sz.inputs["Name"].default_value = "FLOAT", "size"
    sm_.inputs["Material"].default_value = mat
    ng.links.new(gi.outputs[0], inst.inputs["Points"])
    ng.links.new(ic.outputs[0], sm_.inputs[0])
    ng.links.new(sm_.outputs[0], inst.inputs["Instance"])
    odd, spin, by = ng.nodes.new("FunctionNodeRandomValue"), ng.nodes.new("FunctionNodeRandomValue"), ng.nodes.new("ShaderNodeVectorMath")
    odd.data_type = spin.data_type = "FLOAT_VECTOR"      # no two grains alike: flattened, long, turned every way
    vec = lambda n, k: [q for q in n.inputs if q.name == k and q.type == "VECTOR"][0]
    vec(odd, "Min").default_value, vec(odd, "Max").default_value = (0.62, 0.72, 0.60), (1.45, 1.15, 1.0)
    vec(spin, "Min").default_value, vec(spin, "Max").default_value = (0, 0, 0), (6.28, 6.28, 6.28)
    by.operation = "SCALE"
    ng.links.new([q for q in odd.outputs if q.type == "VECTOR"][0], by.inputs[0])
    ng.links.new(sz.outputs[0], by.inputs["Scale"])
    ng.links.new(by.outputs[0], inst.inputs["Scale"])
    ng.links.new([q for q in spin.outputs if q.type == "VECTOR"][0], inst.inputs["Rotation"])
    ng.links.new(inst.outputs[0], go.inputs[0])
    ob.modifiers.new("Grains", "NODES").node_group = ng
    order = np.array(sorted(keep))
    clock = plan["clock"]

    def follow(scene, dg=None):
        t = clock(scene.frame_current)
        if t is not None:
            me.vertices.foreach_set("co", keep[int(order[np.abs(order - t / step).argmin()])].ravel())
            me.update()
    bpy.app.handlers.frame_change_pre.append(follow)
    return ob
