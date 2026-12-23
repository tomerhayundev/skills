"""kit.cast: how a slip-cast ceramic piece is born. Liquid clay is poured into a two-part plaster mould, the halves part, the
raw clay stands dry and matt, glaze runs down it and it is finished. Works on any closed solid form standing on z = 0.

    mat, front = cast.raw_to_glaze()                   # one material: raw clay below the front, wet glaze above it
    halves = cast.mould(form)                          # a plaster block in two halves that meet at the form's middle
    pool, stream = cast.pour(halves)                   # the level and the stream
    cast.part(halves, .5 * width, frame)               # opens them; cast.level(...), cast.run(...) key the rest
"""
import math

import bm
import bmesh
import bpy
from mathutils import Matrix, Vector

from . import shade


def raw_to_glaze(name="Glaze", base="#f1eee8", raw="#e3e0d9", tongues=0.017):
    """`shade.porcelain` over raw clay with a front between them that runs in long tongues with a thick lip. Returns the material
    and the node that holds the front's height in object metres: key it with `run`. tongues: how far the runs reach ahead."""
    g = shade.porcelain(name, base)
    nt = g.node_tree
    m = object.__new__(shade.Mat)
    m.m, m.N, m.L = g, nt.nodes, nt.links
    m.out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    front = m.n("Value")
    front.name = "Front"
    v = m.coord()
    runs = m.remap(m.noise(m.coord((95, 95, 5)), 1.0, 2, 0.4), 0.35, 0.72)
    d = m.f("SUBTRACT", m.xyz(v)[2], m.f("SUBTRACT", front.outputs[0], m.f("MULTIPLY", runs, tongues)))
    wet = m.remap(d, -0.0002, 0.0004)
    lip = m.f("MULTIPLY", wet, m.remap(d, 0.0004, 0.0050, 1.0, 0.62))
    m.L.new(m.bump(lip, 0.0013, 1.0, p.inputs["Normal"].links[0].from_socket), p.inputs["Normal"])
    m.L.new(m.bump(lip, 0.0013, 1.0), p.inputs["Coat Normal"])  # the coat stays smooth, or its reflection crumples
    c = shade._c(raw)
    big, fine = m.noise(v, 45, 4), m.noise(v, 1500, 3, 0.6)
    dry = m.bsdf(m.mix(big, shade._mul(c, 0.93), shade._mul(c, 1.03)), 0.95, m.bump(m.f("ADD", fine, m.f("MULTIPLY", big, 1.5)), 0.00012, 0.7), Specular_IOR_Level=0.12)
    mix = m.n("MixShader")
    m.L.new(wet, mix.inputs[0])
    m.L.new(getattr(dry, "outputs", [dry])[0], mix.inputs[1])
    m.L.new(m.out.inputs[0].links[0].from_socket, mix.inputs[2])
    m.L.new(mix.outputs[0], m.out.inputs[0])
    front.outputs[0].default_value = -1.0
    return g, front


def run(front, height, frame):
    """Key the glaze front: above the piece's top it is all raw, below its foot (by the tongues' length) all glazed."""
    front.outputs[0].default_value = height
    front.outputs[0].keyframe_insert("default_value", frame=frame)


def plaster(name="Mould plaster", base="#e9e6df"):
    """Cast plaster: dead matt, a few pin holes, a faint cloudiness."""
    m, b = shade.Mat(name), shade._c(base)
    v = m.coord()
    lo, hi = m.noise(v, 22, 5), m.noise(v, 700, 4, 0.6)
    pits = m.f("MULTIPLY", m.remap(m.voronoi(v, 330), 0.0, 0.10, 1.0, 0.0), m.remap(m.noise(v, 60, 2), 0.55, 0.68))
    col = m.mix(lo, shade._mul(b, 0.90), shade._mul(b, 1.03))
    col = m.mix(m.f("MULTIPLY", pits, 0.45), col, shade._mul(b, 0.42))
    h = m.f("SUBTRACT", m.f("ADD", m.f("MULTIPLY", lo, 2.2), m.f("MULTIPLY", hi, 0.35)), pits)
    return m.done(m.bsdf(col, 0.92, m.bump(h, 0.0003, 0.8), Specular_IOR_Level=0.15))


def mould(form, wall=0.021, head=0.018, mouth=0.0125, mat=None):
    """A plaster block round a closed solid `form`, cut in two at its middle (they part along X), with a pouring mouth on top.
    wall: plaster round it; head: height above it; mouth: the opening's radius. It reaches `wall` * .6 below the form's
    foot: lower the table under it. Only a form without undercuts sideways would come out of a real one. Returns the two halves."""
    bpy.context.view_layer.update()
    lo, hi, c, _ = bm.bounds([form])
    mat = mat or plaster()
    cut = form.copy()
    cut.data = form.data.copy()
    bpy.context.scene.collection.objects.link(cut)
    bm.apply_modifiers(cut)
    b = bmesh.new()
    b.from_mesh(cut.data)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6)  # a turned form has a stack of points on its axis: not a solid yet
    bmesh.ops.dissolve_degenerate(b, edges=b.edges, dist=1e-7)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    loose = sum(not e.is_manifold for e in b.edges)
    b.to_mesh(cut.data)
    b.free()
    if loose:
        print(f"CAST the form is not a closed solid ({loose} open edges): remesh it, or the mould has no cavity")
    mid = Vector(c)
    cut.matrix_world = Matrix.Translation(mid) @ Matrix.Scale(1.008, 4) @ Matrix.Translation(-mid) @ form.matrix_world
    top = hi[2] + head
    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=mouth * 0.68, radius2=mouth, depth=head + 0.012, location=(c[0], c[1], top - (head + 0.012) / 2 + 0.0005))
    fun = bpy.context.object
    out = []
    for name, x0, x1 in (("Mould left", lo[0] - wall, c[0]), ("Mould right", c[0], hi[0] + wall)):
        bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, c[1], (lo[2] - wall * 0.6 + top) / 2))
        b = bpy.context.object
        b.name = name
        b.data.transform(Matrix.Diagonal((x1 - x0, hi[1] - lo[1] + 2 * wall, top - lo[2] + wall * 0.6, 1)))
        bm.assign(b, mat)
        bm.bevel(b, 0.0011, 3)
        for k in (cut, fun):
            q = b.modifiers.new("Hollow", "BOOLEAN")
            q.operation, q.object, q.solver = "DIFFERENCE", k, "EXACT"
        bm.apply_modifiers(b)
        if len(b.data.polygons) < 0.2 * len(cut.data.polygons):
            print(f"CAST {name}: the cavity was not cut. Check the form with bm.qa")
        b["shut"], b["mouth"] = tuple(b.location), (c[0], c[1], top, mouth, hi[2])
        out.append(b)
    for k in (cut, fun):
        bpy.data.objects.remove(k)
    return out


def part(halves, gap, frame):
    """Key both halves `gap` metres away from the seam."""
    for s, b in zip((-1, 1), halves):
        b.location = Vector(b["shut"]) + Vector((s * gap, 0, 0))
        b.keyframe_insert("location", frame=frame)


def pour(halves, r=0.0016, height=0.17, mat=None):
    """Liquid clay for a mould from `mould`: the pool in its mouth and a stream that swells and thins as it falls. Key both
    with `level`. Returns [pool, stream]."""
    x, y, top, mouth, _ = halves[0]["mouth"]
    if mat is None:
        m = shade.Mat("Slip")
        p, m_phase = m.xyz(m.coord()), m.n("Value")
        m_phase.name = "Phase"
        d = m.f("SQRT", m.f("ADD", m.f("MULTIPLY", p[0], p[0]), m.f("MULTIPLY", p[1], p[1])))
        ring = m.f("MULTIPLY", m.f("SINE", m.f("SUBTRACT", m.f("MULTIPLY", d, 2600), m_phase.outputs[0])), m.f("EXPONENT", m.f("MULTIPLY", d, -260)))
        mat = m.done(m.bsdf(shade._c("#dcd6ca"), 0.16, m.bump(ring, 0.00022, 0.8), Coat_Weight=0.8, Coat_Roughness=0.04, Subsurface_Weight=0.3, Subsurface_Radius=(1.4, 1.1, 0.8), Subsurface_Scale=0.0012))
    bpy.ops.mesh.primitive_circle_add(vertices=64, radius=mouth * 1.04, fill_type="NGON", location=(x, y, top))
    pool = bpy.context.object
    pool.name = "Pool"
    vs, fs, n, k = [], [], 260, 40
    for i in range(n):
        z = height * (i / (n - 1)) ** 2
        q = r + 0.2 * r * z / height + 1.9 * r * math.exp(-z / (0.7 * r))
        ox, oy = 0.0004 * math.sin(z * 38), 0.0003 * math.sin(z * 51 + 1)
        vs += [(ox + q * math.cos(2 * math.pi * a / k), oy + q * math.sin(2 * math.pi * a / k), z) for a in range(k)]
        if i:
            fs += [((i - 1) * k + a, (i - 1) * k + (a + 1) % k, i * k + (a + 1) % k, i * k + a) for a in range(k)]
    me = bpy.data.meshes.new("Stream")
    me.from_pydata(vs, [], fs)
    me.shade_smooth()
    st = bpy.data.objects.new("Stream", me)
    bpy.context.scene.collection.objects.link(st)
    st.location = (x, y, top)
    g = st.vertex_groups.new(name="Free")  # the foot stays joined to the pool, the rest swells as it falls
    for i in range(n):
        g.add(list(range(i * k, (i + 1) * k)), min(1.0, (vs[i * k][2] / (6 * r)) ** 2), "REPLACE")
    drift = bpy.data.objects.new("Stream drift", None)
    bpy.context.scene.collection.objects.link(drift)
    tx = bpy.data.textures.new("Stream", "CLOUDS")
    tx.noise_scale = 0.011
    dm = st.modifiers.new("Swell", "DISPLACE")
    dm.texture, dm.texture_coords, dm.texture_coords_object = tx, "OBJECT", drift
    dm.strength, dm.mid_level, dm.vertex_group = r * 0.75, 0.5, "Free"
    st["drift"] = drift.name
    for ob in (pool, st):
        bm.assign(ob, mat)
    return [pool, st]


def level(slip, z, frame, sec):
    """Key the pool and the stream's foot at height z, `sec` seconds into the pour: the ripples spread and the stream falls."""
    pool, st = slip
    for ob in (pool, st):
        ob.location.z = z
        ob.keyframe_insert("location", frame=frame)
    e = bpy.data.objects[st["drift"]]
    e.location.z = -0.16 * sec
    e.keyframe_insert("location", frame=frame)
    ph = pool.active_material.node_tree.nodes.get("Phase")
    if ph:
        ph.outputs[0].default_value = 21 * sec
        ph.outputs[0].keyframe_insert("default_value", frame=frame)


def show(objs, on, frame):
    """Key objects in or out of the render: the mould belongs to three shots, the slip to one."""
    for ob in objs:
        for a in ("hide_render", "hide_viewport"):  # the viewport too: the light meter must not find a hidden mould
            setattr(ob, a, not on)
            ob.keyframe_insert(a, frame=frame)
