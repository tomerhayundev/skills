"""Stages 4 and 5 for a person: the walk of two_legs / person.go gets clothes that hang, shoes, hair, skin, a place and a lens. Two halves:
    python dressed_person.py folder                                                        the walk, the skin and the clothes of every frame -> folder/person.npz (about a minute)
    blender -b --factory-startup --python-exit-code 1 --python dressed_person.py -- folder <frames: 6,12 or 0-47> [percent] [samples] [near] [cpu]
Read it for the ORDER: walk -> skin -> trousers, then shirt over them -> shoes on their feet -> hair where hair grows -> colour by regions -> a place with a low sun -> an operator who stands and pans.
What is ready to be seen how near: clothes and gait from the middle distance; the face of the plain body is a stand-in: for a face in the frame build a head (experts/character/face.md)."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
FPS = 24


def walk(out):
    from kit import move, person, wear
    c = move.Clock(2., fps=FPS)
    p = person.Person(tall=1.76, heads=7.6)
    x = 1.35 * c.t
    J, G = person.go(c, p, np.stack([x, .05 * np.sin(x)], 1), seed=3)
    JF = person.frames(c, J)
    v, f, w, rest = p.skin(h=.0088 * p.k)
    V = p.dress(JF, v, f, w, rest, FPS)
    cv, cf, cw, cr = p.skin(h=.0155 * p.k)
    CV = p.dress(JF, cv, cf, cw, cr, FPS)
    O = wear.clothe(p, JF, [dict(kind="trousers", legs=1.95, kg="denim", slack=.05, crease=.015), dict(kind="top", sleeves=1.5, down=.07, slack=.07, crease=.015, bend=.03)], FPS, body=(cv, cf, CV), cell=.020)
    names = np.array(rest[0])
    d = dict(v=v, f=f, V=V.astype(np.float32), top=names[w.argmax(1)], head=w[:, list(names).index("head")], He=JF["head"][0] * 0 + rest[1][list(names).index("head")], q=p.head / .226, at=JF["pelvis"])
    for k in ("trousers", "top"):
        g, gf, P = O[k]
        d.update({k + "_p": g, k + "_f": gf, k + "_P": P.astype(np.float32)})
    np.savez(os.path.join(out, "person.npz"), **d)
    print("dressed_person:", len(V), "frames")


def scene(A):
    import bm
    import bpy
    from kit import flesh, light, move, shade, skinned
    OUT, FR = A[0], A[1]
    num = [int(q) for q in A[2:] if q.isdigit()]
    PCT, SPP = (num + [50, 64][len(num):])[:2]
    frames = [int(q) for q in FR.split(",")] if "-" not in FR else list(range(int(FR.split("-")[0]), int(FR.split("-")[1]) + 1))
    D = np.load(os.path.join(OUT, "person.npz"))
    v, f, V, top, at = D["v"], D["f"], D["V"], D["top"], D["at"]
    bm.reset(size=(1920, 1080), fps=FPS)
    if "cpu" not in A:
        bm.gpu()
    bm.cycles(SPP, .03, bounces=8, motion_blur=True)
    bm.colour("AgX", "Medium High Contrast", exposure=.35)
    sc = bpy.context.scene
    sc.render.resolution_percentage, sc.render.motion_blur_shutter = PCT, .5
    ss = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
    lin = lambda h: np.array(bm.srgb(h)[:3])
    g = np.random.default_rng(2)
    # ---- skin: redder where it is thin or bent
    He, q = D["He"], float(D["q"])
    e = (v - He) / q
    head = D["head"]
    red = np.maximum.reduce([head * ss(.045, .02, np.linalg.norm(e * (1, 0, 1) - (0, 0, .064), axis=1)) * ss(.06, .07, np.abs(e[:, 1])), head * ss(.035, .01, np.linalg.norm(e - (.105, 0, .045), axis=1)), .6 * np.char.startswith(top, "finger")])
    tint = 1 - red[:, None] * np.array([.02, .16, .16])
    B = skinned.Body("Person", v, f, V, FPS, shade.skin("Skin", "#b98263", tint="tint"), tint=tint)
    # ---- hair: from the forehead back, short at the sides, ending in the neck; it fades in, never starts on a line
    x, y, z = e.T
    line = z - (.118 - .75 * np.clip(.060 - x, 0, 1) ** .9)                                # above this it grows
    grow = head * ss(-.004, .016, line) * ss(.0, .012, np.hypot(x - .0, z - .064) - .030 * (np.abs(y) > .066))
    lay = np.stack([-1.0 * np.ones(len(v)), .5 * np.sign(y) * ss(0, .03, np.abs(y)), -.35 - 1.2 * ss(.02, .07, np.abs(y))], 1)
    C = flesh.Coat(v, f, lay, grow * (.012 + .030 * ss(.10, .17, z)) * q, 60000, lean=72, clump=.012, pull=.55, wave=.06, points=8)
    n = len(C.root)
    tone = lin("#3b2618") * np.exp(g.normal(0, .22, (n, 1)) + .14 * np.sin(C.lock * 12.9)[:, None])
    B.coat(C, tone * .5, tone, .00005 * np.clip(g.normal(1, .2, n), .5, 1.6), skinned.fur("Hair", rough=.28))
    # ---- clothes: thickness, weave, wear; a darker shade where dirt and folds are
    cloth = {}
    for k, base, thr, thick in (("trousers", "#2f3d52", 1100, .0016), ("top", "#b9a98c", 1500, .0011)):
        p0, pf, P = D[k + "_p"], D[k + "_f"], D[k + "_P"]
        b = skinned.Body(k, p0, pf, P, FPS, shade.weave(k, base, threads=thr, slub=.35, sheen=.2, rest="rest"), smooth=1)
        m = b.ob.modifiers.new("Thick", "SOLIDIFY")
        m.thickness, m.offset = thick, 1
        cloth[k] = b
    # ---- shoes: the foot's own skin, thicker, with a sole; they go with the foot because they are made of it
    from kit import wear
    foot = np.isin(top, ["foot0", "foot1", "toes0", "toes1", "shank0", "shank1"]) & (v[:, 2] < .125)
    p0, pf, of = wear.cut(v, f, foot, .006)
    p0 = wear.straighten(p0, pf, 12)
    low = ss(.020, .012, p0[:, 2])[:, None]
    lift = np.stack([flesh.normals(V[i], f)[of] * .006 for i in range(len(V))])
    P = V[:, of] + lift
    P[..., 2] = np.maximum(P[..., 2], .001)
    shoe = bm.material("Shoe", "clay", base="#4a2f1f")
    for k in shoe.node_tree.nodes:
        if k.type == "BSDF_PRINCIPLED":
            a = shoe.node_tree.nodes.new("ShaderNodeAttribute")
            a.attribute_name = "tint"
            shoe.node_tree.links.new(a.outputs["Color"], k.inputs["Base Color"])
            k.inputs["Roughness"].default_value = .42
    b = skinned.Body("Shoes", p0, pf, P, FPS, shoe, tint=lin("#4b2e1d") * (1 - low) + lin("#d8d0c0") * low)
    m = b.ob.modifiers.new("Thick", "SOLIDIFY")
    m.thickness, m.offset = .003, 1
    # ---- the place: a scanned path, a photographed wood, a low sun from behind and the side
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=500, y_subdivisions=300, size=1)
    gr = bpy.context.object
    gr.scale, gr.location = (50, 30, 1), (at[:, 0].mean(), 4, 0)
    bpy.ops.object.transform_apply(location=True, scale=True)
    co = np.empty(len(gr.data.vertices) * 3, np.float32)
    gr.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    ground = lambda x, y: (.05 * np.sin(x * .9 + 1) * np.sin(y * 1.3) + .02 * np.sin(x * 2.3) * np.sin(y * 2.9 + 2) + .05) * ss(.6, 2.6, np.abs(y))     # one height for the ground and for all that stands on it
    co[:, 2] += ground(co[:, 0], co[:, 1])
    gr.data.vertices.foreach_set("co", co.ravel())
    gr.data.materials.append(shade.scan("Path", "forest_leaves_03", size=1.8, value=.7, rough=.25, bump=1.2))
    from kit import props
    for aid, tall, count, r0 in (("fern_02", .62, 46, 1.1), ("boulder_01", .34, 9, 1.5)):       # what stands beside the path, near enough to pass in front of the wood behind: thick at the edge, none on the way
        ms = props.model(aid, tall, loc=(0, 0, -50))
        for i in range(count):
            u, w, big, turn = g.uniform(-6, 11), g.uniform(0, 1) ** 1.6 * 4 + r0, g.uniform(.6, 1.25), g.uniform(0, 6.28)
            if g.random() < .12:
                w = -w * .55 - .4                                                               # a few on the lens's side
            for o in ms:
                c = o.copy()
                c.parent = None
                import mathutils
                spot = mathutils.Matrix.LocRotScale((at[:, 0].mean() + u, w, float(ground(at[:, 0].mean() + u, w)) - .015), mathutils.Euler((0, 0, turn)), (big,) * 3)
                bpy.context.view_layer.update()
                c.matrix_world = spot @ mathutils.Matrix.Translation((0, 0, 50)) @ o.matrix_world
                sc.collection.objects.link(c)
    light.place_photo("mossy_forest", turn=150, strength=1.1)
    bm.sun(34, -70, strength=5., angle_deg=1.2, k=4700)
    # ---- the operator stands beside the path, a little behind, and pans
    near = "near" in A
    aim = move.spring(at + (.12, 0, .32 if near else -.02), 1 / FPS, 1.4, .85) + .012 * move.unrest(np.arange(len(at)) / FPS, 5, 3, .6)
    eye = np.repeat((np.array([at[0, 0] - 2.6, -5.6, 1.45]))[None], len(at), 0) + .006 * move.unrest(np.arange(len(at)) / FPS, 9, 3, .5)
    cam = bm.camera(eye[0], aim[0], lens=170 if near else 58, fstop=2.8, focus=np.linalg.norm(at[0] - eye[0]))
    for c_ in list(cam.constraints):
        cam.constraints.remove(c_)
    skinned.follow(cam, eye, skinned.aim(eye, aim))
    cam.data.dof.focus_object = None
    for i, d_ in enumerate(np.linalg.norm(at - eye, axis=1)):
        cam.data.dof.focus_distance = d_
        cam.data.dof.keyframe_insert("focus_distance", frame=i)
    for i in frames:
        skinned.go(i)
        sc.render.filepath = os.path.join(os.environ.get("DRESSED_OUT") or os.path.join(OUT, "near" if near else "dressed"), f"{i:04d}.png")
        bpy.ops.render.render(write_still=True)
        print("frame", i, flush=True)


if __name__ == "__main__":
    if "--" in sys.argv:
        scene(sys.argv[sys.argv.index("--") + 1:])
    else:
        os.makedirs(sys.argv[1], exist_ok=True)
        walk(sys.argv[1])
