"""Stage 5 in Blender: a body that already moves (flesh.pose) gets its material, its coat and true motion blur. Nothing is animated here.
    b = skinned.Body("Dog", v, f, V, 24, mat)                  the skin on every frame; first frame of V = frame `start` of the scene
    b.coat(flesh.Coat(...), root_rgb, tip_rgb, radius)          strands that go with it, recoloured per strand
    skinned.go(frame)                                           before every render, instead of scene.frame_set
Units are metres here: divide a body built in millimetres by 1000 first. go() writes places AND speeds (Blender's "velocity"), so moving legs smear and still ones do not. Render inside the same run (python drives the frames); for a .blend to hand on, bake with an Alembic export."""
import bpy
import numpy as np

ALL = []


def _set(data, name, kind, x, domain="POINT"):
    a = data.attributes.get(name) or data.attributes.new(name, kind, domain)
    a.data.foreach_set({"FLOAT": "value", "FLOAT_COLOR": "color"}.get(kind, "vector"), np.asarray(x, np.float32).ravel())


def _rgba(c, n):
    c = np.asarray(c, np.float32) * np.ones((n, 1), np.float32)
    return np.concatenate([c, np.ones((n, 1), np.float32)], 1)


def fur(name="Coat", rough=.32, cross=.38, coat=.0, shift=2.):
    """A strand material that takes its colour from the strands themselves ("tint"). rough low = sleek and shiny, high = woolly."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o, h, a = (nt.nodes.new(k) for k in ("ShaderNodeOutputMaterial", "ShaderNodeBsdfHairPrincipled", "ShaderNodeAttribute"))
    a.attribute_name = "tint"
    h.model, h.parametrization = "CHIANG", "COLOR"
    for k, x in {"Roughness": rough, "Radial Roughness": cross, "Coat": coat, "Random Roughness": .2, "Offset": np.radians(shift)}.items():
        if k in h.inputs:
            h.inputs[k].default_value = x
    nt.links.new(a.outputs["Color"], h.inputs["Color"])
    nt.links.new(h.outputs[0], o.inputs["Surface"])
    return m


class Body:
    def __init__(s, name, v, f, V, fps, mat=None, start=0, tint=None, smooth=1):
        """v, f the skin at rest, V (frames, n, 3). tint (n, 3): a colour for every point of the skin, linear, read as the attribute "tint"; the rest place is there as "rest", so textures stay on the moving skin. smooth: rounds of subdivision."""
        s.V, s.fps, s.start, s.hair = np.asarray(V, np.float32), fps, start, []
        f = np.asarray(f, np.int32)
        me = bpy.data.meshes.new(name)
        me.vertices.add(len(v))
        me.vertices.foreach_set("co", np.asarray(v, np.float32).ravel())
        me.loops.add(f.size)
        me.loops.foreach_set("vertex_index", f.ravel())
        me.polygons.add(len(f))
        me.polygons.foreach_set("loop_start", np.arange(0, f.size, f.shape[1], dtype=np.int32))
        me.update(calc_edges=True)
        me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
        _set(me, "rest", "FLOAT_VECTOR", v)
        if tint is not None:
            _set(me, "tint", "FLOAT_COLOR", _rgba(tint, len(v)))
        if mat:
            me.materials.append(mat)
        s.ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(s.ob)
        if smooth:
            q = s.ob.modifiers.new("Smooth", "SUBSURF")
            q.levels = q.render_levels = smooth
        ALL.append(s)

    def coat(s, C, root, tip, radius, mat=None, taper=(.8, 1., 1., .85, .6, .1)):
        """root, tip (strands, 3) linear colours; radius: thickness of a hair at its middle, metres (a short dog's coat .00003, drawn .00006 when there are too few). Darker at the root than at the tip, always."""
        h = bpy.data.hair_curves.new(s.ob.name + " coat")
        n = len(C.root)
        h.add_curves([C.N] * n)
        u = np.linspace(0, 1, C.N)
        _set(h, "radius", "FLOAT", np.asarray(radius * np.ones(n))[:, None] * np.interp(u, np.linspace(0, 1, len(taper)), taper)[None])
        k = np.clip(u / .6, 0, 1)[None, :, None]
        c = np.ones((n, C.N, 4), np.float32)
        c[..., :3] = np.asarray(root)[:, None] * (1 - k) + np.asarray(tip)[:, None] * k
        _set(h, "tint", "FLOAT_COLOR", c)
        h.materials.append(mat or fur())
        o = bpy.data.objects.new(h.name, h)
        bpy.context.scene.collection.objects.link(o)
        s.hair.append((C, h))
        return o

    def go(s, frame):
        t = float(np.clip(frame - s.start, 0, len(s.V) - 1))
        i = min(int(t), len(s.V) - 2)
        at = lambda q: s.V[i] + (s.V[i + 1] - s.V[i]) * q
        e = .25                                                                          # a quarter of a frame on: the speed of this very moment
        a, b = at(t - i), at(t - i + e)
        me = s.ob.data
        me.vertices.foreach_set("co", a.ravel())
        _set(me, "velocity", "FLOAT_VECTOR", (b - a) / e * s.fps)
        me.update()
        for C, h in s.hair:
            p, q = (C.when(t), C.when(t + e)) if hasattr(C, "when") else (C.at(a), C.at(b))
            h.position_data.foreach_set("vector", p.ravel())
            _set(h, "velocity", "FLOAT_VECTOR", (q - p) / e * s.fps)
            h.update_tag()


def go(frame):
    """Every body, and the scene, to this frame."""
    bpy.context.scene.frame_set(int(frame))
    for b in ALL:
        b.go(frame)


def follow(ob, places, turns=None, start=0):
    """A camera, an eye, a prop that goes with a body: places (frames, 3), turns (frames, 3, 3) as straight keys, so its own smear is right. A camera that pans with a runner and has no keys smears the runner instead of the ground."""
    from mathutils import Matrix
    ob.rotation_mode = "QUATERNION"
    last = None
    for i, p in enumerate(places):
        ob.location = p
        ob.keyframe_insert("location", frame=start + i)
        if turns is not None:
            q = Matrix(np.asarray(turns[i]).tolist()).to_quaternion()
            if last is not None and q.dot(last) < 0:
                q.negate()
            ob.rotation_quaternion = last = q
            ob.keyframe_insert("rotation_quaternion", frame=start + i)
    import bm
    for c in bm.fcurves(ob):
        for k in c.keyframe_points:
            k.interpolation = "LINEAR"


def eye(name, L, at, R, r, shut, gaze, fps, skin, iris, clear, start=0, tint=None, lash=None, rest=None, shape=None):
    """A whole eye in a head that moves. L: eyes.Lids, already sat on the head's skin at rest (L.sit); at (frames, 3), R (frames, 3, 3): the eye's middle and frame in the world (from skinned.rigid of the skull); r its radius.
    shut (frames,), gaze (frames, 2): degrees to its left and up, from move.eyes. skin: the head's own material (the lids are the same skin), tint the colour of the lids (one, or per point); rest: (centre, R) of the eye in the head at rest, so that a pattern of the skin runs on over the lid.
    iris, clear: shade.iris()[0], shade.cornea(). lash: dict for Lids.lashes, with colour= and radius=. shape: dict for eyes.ball (iris=, bulge=). Returns the bodies made."""
    from . import eyes
    n = len(shut)
    P = L.at(shut, np.asarray(gaze)[:, 1])
    V = eyes.place(P, at, R, r)
    lid = Body(name + " lids", eyes.place(P[0], rest[0], rest[1], r) if rest else V[0], L.f, V, fps, skin, start, None if tint is None else np.broadcast_to(np.asarray(tint, float), (len(V[0]), 3)))
    B = eyes.ball(r, **(shape or {}))
    a, b = np.radians(np.asarray(gaze, float)).T
    look = np.stack([np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b)], -1)
    left = np.stack([-np.sin(a), np.cos(a), 0 * a], -1)
    G = np.stack([look, left, np.cross(look, left)], -1)
    for part, mat in (("inner", iris), ("outer", clear)):
        me = bpy.data.meshes.new(name + " " + part)
        me.from_pydata([tuple(map(float, p)) for p in B[part]], [], [tuple(map(int, q)) for q in B["f"]])
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
        me.attributes.new("eye", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", B["polar"].astype(np.float32).ravel())
        me.materials.append(mat)
        me.update()
        o = bpy.data.objects.new(name + " " + part, me)
        bpy.context.scene.collection.objects.link(o)
        follow(o, at, np.asarray(R) @ G, start)
    W, w = L.water(P)
    k = W.shape[1]
    ring = np.linspace(0, 2 * np.pi, 8, endpoint=False)
    T = np.gradient(W, axis=1)
    T /= np.maximum(np.linalg.norm(T, axis=-1, keepdims=True), 1e-9)
    N = W / np.linalg.norm(W, axis=-1, keepdims=True)
    M = np.cross(T, N)
    ends = np.sin(np.linspace(0, np.pi, k)) ** .5 * w + 1e-4
    X = (W[:, :, None] + ends[None, :, None, None] * (np.cos(ring)[None, None, :, None] * N[:, :, None] + np.sin(ring)[None, None, :, None] * M[:, :, None])).reshape(n, -1, 3)
    f = np.array([(i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j) for i in range(k - 1) for j in range(8)])
    X = eyes.place(X, at, R, r)
    Body(name + " water", X[0], f, X, fps, clear, start)
    if lash is not None:
        q = dict(lash)
        c, rad = q.pop("colour", (.02, .015, .01)), q.pop("radius", .012 * r)
        H = eyes.place(L.lashes(P, shut, **q).reshape(n, -1, 3), at, R, r).reshape(n, -1, q.get("points", 7), 3)
        lid.coat(_Curves(H), np.tile(c, (H.shape[1], 1)), np.tile(c, (H.shape[1], 1)), rad)
    return lid


class _Curves:
    """Curves already known on every frame, in the shape Body.coat takes."""

    def __init__(s, H):
        s.H, s.root, s.N = H, H[0, :, 0], H.shape[2]

    def when(s, t):
        i = min(int(t), len(s.H) - 2)
        return s.H[i] + (s.H[i + 1] - s.H[i]) * (t - i)


def aim(eye, at):
    """Turns for a camera that looks from eye (frames, 3) at at (frames, 3)."""
    f = np.asarray(at, float) - eye
    f /= np.linalg.norm(f, axis=1, keepdims=True)
    r = np.cross(f, [0, 0, 1.])
    r /= np.linalg.norm(r, axis=1, keepdims=True)
    return np.stack([r, np.cross(r, f), -f], -1)


def rigid(v, V, who):
    """The turn and place, on every frame, of a part that moves as one piece (a skull): read off the points `who` of the skin that only it carries. For eyes, teeth, a collar: place = Q @ p + q with p at rest. Returns Q (frames, 3, 3), q (frames, 3)."""
    a = np.asarray(v, float)[who]
    b = np.asarray(V, float)[:, who]
    ca, cb = a.mean(0), b.mean(1)
    U, _, W = np.linalg.svd(np.einsum("ni,tnj->tij", a - ca, b - cb[:, None]))
    W, U = W.transpose(0, 2, 1), U.transpose(0, 2, 1)
    W[..., 2] *= np.sign(np.linalg.det(W @ U))[:, None]
    Q = W @ U
    return Q, cb - Q @ ca
