"""Stages 4 and 5 for fire: the act of blast.py, judged and passed in grey, becomes a picture at dusk. Two halves:
    python blast_scene.py folder                                 after blast.py has written folder/gas.npy: body, clothes and pieces of every frame -> folder/scene.npz (about two minutes)
    blender -b --factory-startup --python-exit-code 1 --python blast_scene.py -- folder <frames: 6,12 or 0-155> [percent] [samples] [cpu]
Read it for the ORDER: movement and gas are finished and are not touched here -> clothes on the finished movement -> the ground it stands on -> a dim sky, so that the fire is the strongest lamp -> exposure for the flash, not for the dusk
-> then who is lit by what: the face by the fire in the hands, the back by the sky. Another fire (a torch, a kiln, a dragon) keeps all of it and changes blast.py."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, ".."), HERE]


def pack(out):
    import blast
    from kit import blaze, move, person, wear
    c, p, J, S = blast.act()
    JF, fps = person.frames(c, J), blast.FPS
    v, f, w, rest = p.skin(h=.0088 * p.k)
    V = p.dress(JF, v, f, w, rest)
    cv, cf, cw, cr = p.skin(h=.0155 * p.k)
    CV = p.dress(JF, cv, cf, cw, cr)
    O = wear.clothe(p, JF, [dict(kind="trousers", legs=1.95, slack=.09), dict(kind="top", sleeves=1.5, down=.10, slack=.09)], fps, body=(cv, cf, CV), cell=.024)
    T = blaze.throw(blast.ROCK + (-.3, 0, .8), 90, 8.5, blast.SEC, fps, away=(-.7, 0, .8), wide=62, size=(.012, .11), seed=5)
    t = np.arange(len(V)) / fps
    eye = np.array([1.9, -6.0, 1.25])
    jolt = blaze.shake(t, [(S["hit"], blast.ROCK, 1.6)], eye)
    drift = move.operator(np.c_[np.interp(t, [0, blast.OUT, 3.2, blast.SEC], [-.25, 0, .35, .2]), 0 * t, 0 * t], fps, f=1.1)
    names = np.array(rest[0])
    d = dict(v=v, f=f, V=V.astype(np.float32), top=names[w.argmax(1)], head=w[:, list(names).index("head")], He=rest[1][list(names).index("head")], q=p.head / .226, rock=blast.ROCK, hit=S["hit"], fps=fps, jolt=jolt, drift=drift, eye=eye,
             tP=T["P"].astype(np.float32), tR=T["R"].astype(np.float32), tsize=T["size"])
    for k in ("trousers", "top"):
        g, gf, P = O[k]
        d.update({k + "_p": g, k + "_f": gf, k + "_P": P.astype(np.float32)})
    np.savez(os.path.join(out, "scene.npz"), **d)
    print("blast_scene:", len(V), "frames")


def stone(size, seed, detail=5):
    """One broken stone: a ball cut by planes, then roughened."""
    import bpy
    r = np.random.default_rng(seed)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=detail, radius=1)
    o = bpy.context.object
    co = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    for _ in range(16):
        n = r.normal(size=3)
        n /= np.linalg.norm(n)
        d = r.uniform(.62, .9)
        co -= np.maximum(co @ n - d, 0)[:, None] * n
    co *= 1 + .03 * np.prod([np.sin(co @ r.normal(size=3) * 5 + q) for q in range(3)], 0)[:, None]
    o.data.vertices.foreach_set("co", (co * np.asarray(size)).ravel())
    return o


def scene(A):
    import bm
    import bpy
    import mathutils
    from kit import flames, flesh, light, shade, skinned
    OUT, FR = A[0], A[1]
    num = [int(q) for q in A[2:] if q.isdigit()]
    PCT, SPP = (num + [50, 96][len(num):])[:2]
    frames = [int(q) for q in FR.split(",")] if "-" not in FR else list(range(int(FR.split("-")[0]), int(FR.split("-")[1]) + 1))
    D = np.load(os.path.join(OUT, "scene.npz"))
    v, f, V, top, fps, rock = D["v"], D["f"], D["V"], D["top"], int(D["fps"]), D["rock"]
    bm.reset(size=(1920, 1080), fps=fps)
    if "cpu" not in A:
        bm.gpu()
    bm.cycles(SPP, .03, bounces=6, motion_blur=False)                                    # volumes and bodies that change shape every frame: blur them afterwards, or not at all
    bm.colour("AgX", "Medium High Contrast", exposure=.95)
    sc = bpy.context.scene
    sc.render.resolution_percentage = PCT
    ss = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
    lin = lambda h: np.array(bm.srgb(h)[:3])
    g = np.random.default_rng(2)
    # ---- the fire: soot that shines
    gas = os.path.join(OUT, "vdb")
    F = np.load(os.path.join(OUT, "gas.npy"), mmap_mode="r")
    if len([n for n in os.listdir(gas) if n.endswith(".vdb")] if os.path.isdir(gas) else []) < len(F):
        flames.write(F, [-.9, -1.25, 0.], .075, gas)
    i0 = int(np.ceil(D["hit"] * fps))
    flames.show(gas, flames.bright(flames.fire(dark=15., soot=.06), {0: 3.5, i0 - 4: 3.5, i0: 1.6, i0 + 3: .5}), rough=.05)
    # ---- the person
    He, q = D["He"], float(D["q"])
    x, y, z = ((v - He) / q).T
    head = D["head"]
    B = skinned.Body("Person", v, f, V, fps, shade.skin("Skin", "#b98263"))
    line = z - (.118 - .75 * np.clip(.060 - x, 0, 1) ** .9)
    grow = head * ss(-.004, .016, line) * ss(.0, .012, np.hypot(x, z - .064) - .030 * (np.abs(y) > .066))
    lay = np.stack([-np.ones(len(v)), .5 * np.sign(y) * ss(0, .03, np.abs(y)), -.35 - 1.2 * ss(.02, .07, np.abs(y))], 1)
    C = flesh.Coat(v, f, lay, grow * (.014 + .034 * ss(.10, .17, z)) * q, 40000, lean=66, clump=.014, pull=.55, wave=.08, points=8)
    n = len(C.root)
    tone = lin("#1c1410") * np.exp(g.normal(0, .22, (n, 1)))
    B.coat(C, tone * .5, tone, .00006 * np.clip(g.normal(1, .2, n), .5, 1.6), skinned.fur("Hair", rough=.3))
    for k, base, thr in (("trousers", "#23262b", 900), ("top", "#6d2f22", 1100)):
        b = skinned.Body(k, D[k + "_p"], D[k + "_f"], D[k + "_P"], fps, shade.weave(k, base, threads=thr, slub=.35, sheen=.2, rest="rest"), smooth=1)
        m = b.ob.modifiers.new("Thick", "SOLIDIFY")
        m.thickness, m.offset = .0014, 1
    from kit import wear
    foot = np.isin(top, ["foot0", "foot1", "toes0", "toes1", "shank0", "shank1"]) & (v[:, 2] < .125)
    p0, pf, of = wear.cut(v, f, foot, .006)
    p0 = wear.straighten(p0, pf, 12)
    P = V[:, of] + np.stack([flesh.normals(V[i], f)[of] * .006 for i in range(len(V))])
    P[..., 2] = np.maximum(P[..., 2], .001)
    skinned.Body("Shoes", p0, pf, P, fps, bm.material("Shoe", "clay", base="#1d1917"))
    # ---- ground, the target, what flies off it
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=400, y_subdivisions=400, size=60, location=(2, 12, 0))
    gr = bpy.context.object
    co = np.empty(len(gr.data.vertices) * 3, np.float32)
    gr.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    away = np.abs(co[:, 1] + 12)
    co[:, 2] += (.5 * np.sin(co[:, 0] * .31 + 1) * np.sin(co[:, 1] * .23) + .12 * np.sin(co[:, 0] * 1.1) * np.sin(co[:, 1] * .9 + 2) + .35) * ss(3., 14., away)
    gr.data.vertices.foreach_set("co", co.ravel())
    gr.data.materials.append(shade.scan("Ground", "forest_ground_04", size=2.2, value=1., rough=.2, bump=1.4))
    stuff = shade.scan("Stone", "rock_boulder_dry", size=1.2, value=.6, bump=1.4) if shade.library("texture", "rock_boulder_dry") else bm.material("Stone", "clay", base="#4a443d")
    if shade.library("model", "boulder_01"):                                             # the target: a scan when there is one, the coded stone is only for small and far
        from kit import props
        for o in props.model("boulder_01", 1.55, loc=tuple(np.array(rock) * (1, 1, 0) + (.3, 0, -.08))):
            o.name = "Target"
    else:
        big = stone((.56, .64, .92), 4, 6)
        big.location = tuple(rock + (.25, 0, .55))
        big.data.materials.append(stuff)
    kinds = [stone((1, 1, .8), 20 + i, 3).data for i in range(5)]
    for o in [o for o in sc.collection.objects if o.data in kinds]:
        o.hide_render = True
        o.location = (0, 0, -50)
    pieces = []
    for j, s in enumerate(D["tsize"]):
        o = bpy.data.objects.new(f"Piece {j}", kinds[j % 5])
        if not kinds[j % 5].materials:
            kinds[j % 5].materials.append(stuff)
        sc.collection.objects.link(o)
        pieces.append((o, s * .5))
    # ---- stones that lay there before, small ones many
    for j in range(260):
        o = bpy.data.objects.new("Lies", kinds[j % 5])
        s = .012 * (6 ** (g.random() ** 2.5))
        o.location, o.scale, o.rotation_euler = (g.uniform(-4, 8), g.uniform(-4.5, 6), s * .3), (s, s, s), g.uniform(0, 6, 3)
        sc.collection.objects.link(o)
    # ---- dusk: the sky gives shape and little more
    light.sky("dusk", azimuth=70, strength=.8)
    bm.sun(24, 200, strength=.55, angle_deg=8, k=9000)                                    # what is left of the day, from behind and the side: an edge on the shoulders, shape on the stones
    cam = bm.camera((1.9, -6., 1.25), (1.95, 0, 1.12), lens=30, fstop=4, focus=6.)
    for c_ in list(cam.constraints):
        cam.constraints.remove(c_)
    aim = np.array([1.95, 0, 1.12]) + D["drift"]
    eye = D["eye"] + .55 * D["drift"]
    far = np.linalg.norm(aim - eye, axis=1)[:, None]
    aim = aim + np.c_[np.radians(D["jolt"][:, 0:1]) * far, 0 * far, np.radians(D["jolt"][:, 1:2]) * far]
    skinned.follow(cam, eye, skinned.aim(eye, aim))
    cam.data.dof.focus_object = None
    cam.data.dof.focus_distance = 6.
    for i in frames:
        for j, (o, s) in enumerate(pieces):
            o.hide_render = i < i0
            if i >= i0:
                o.matrix_world = mathutils.Matrix.LocRotScale(mathutils.Vector(D["tP"][i - i0, j]), mathutils.Matrix(D["tR"][i - i0, j].tolist()).to_quaternion(), (s, s, s))
        skinned.go(i)
        sc.render.filepath = os.path.join(OUT, "look", f"{i:04d}.png")
        bpy.ops.render.render(write_still=True)
        print("frame", i, flush=True)


if __name__ == "__main__":
    if "--" in sys.argv:
        scene(sys.argv[sys.argv.index("--") + 1:])
    else:
        pack(sys.argv[1])
