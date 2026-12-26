"""Stage 5: skin, coat, eyes, light and lens on a body that already moves (four_legs.py, then body_on.py). In Blender:
    blender -b --factory-startup --python-exit-code 1 --python dressed.py -- folder_with_body.npz <frames: 6,12 or 0-191> [percent] [samples] [near]
Read it for the ORDER: which way hair lies on each part -> how long, fading to bare -> colours hair by hair -> a set with light from behind and the side -> the camera goes with the runner -> render, frame by frame with skinned.go."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import bm  # noqa: E402
import bpy  # noqa: E402
import numpy as np  # noqa: E402

from kit import flesh, light, move, shade, skinned  # noqa: E402

A = sys.argv[sys.argv.index("--") + 1:]
OUT, FR = A[0], A[1]
PCT, SPP = int(A[2]) if len(A) > 2 else 50, int(A[3]) if len(A) > 3 else 64
frames = [int(x) for x in FR.split(",")] if "-" not in FR else list(range(int(FR.split("-")[0]), int(FR.split("-")[1]) + 1))
D, M = np.load(os.path.join(OUT, "body.npz")), np.load(os.path.join(OUT, "run.npz"))
v, f, V = D["v"], D["f"], D["V"]
bm.reset(size=(1920, 1080), fps=24)
bm.gpu()
bm.cycles(SPP, .03, bounces=8, motion_blur=True)
bm.colour("AgX", "Medium High Contrast", exposure=.45)
sc = bpy.context.scene
sc.render.resolution_percentage = PCT
sc.render.motion_blur_shutter = .3
ss = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
lin = lambda h: np.array(bm.srgb(h)[:3])

# ---- which way the hair lies: from the nose back over the skull, down the neck, back and down along the ribs, down the legs, out along the tail
x, y, z = v.T
R = D["bones"]                                                                           # (bones, from/to, 3) at rest, and which of them carries a point
way = np.stack([a_ - b_ for a_, b_ in zip(R[:, 0], R[:, 1])])                            # against the bone in the trunk, neck and head (nose to tail) ...
names = [str(n) for n in D["names"]]
for i, n in enumerate(names):
    if n[0] in "l" and n != "loin" or n.startswith("tail"):
        way[i] = -way[i]                                                                 # ... with it down the legs and the tail
way = way / np.linalg.norm(way, axis=1, keepdims=True)
lay = D["w"] @ way
side = D["w"][:, [names.index(k) for k in ("ribs", "loin", "neck")]].sum(1)
lay[:, 2] -= .45 * side * ss(.02, .07, np.abs(y))                                        # on the flanks it also falls
leg = D["w"][:, [i for i, n in enumerate(names) if n.startswith("leg") and n[-1] in "123"]].sum(1)
head = D["w"][:, names.index("head")]
length = .017 * (1 - .55 * leg) * (1 - .62 * head)
length = length + .011 * ss(.38, .30, z) * side + .010 * ss(.52, .60, z) * D["w"][:, names.index("neck")]          # a little longer under the chest and on the nape
nose = v[np.argmax(x)]
length *= ss(.018, .045, np.linalg.norm(v - nose, axis=1))                              # it fades away towards the nose
nn = flesh.normals(v, f)
hi = names.index("head")
H = R[hi, 1] - R[hi, 0]
H = H / np.linalg.norm(H)
up = np.cross(H, [0, 1, 0])
eyes = [R[hi, 0] + .093 * H + s_ * .040 * np.array([0, 1, 0]) + .010 * up for s_ in (1, -1)]
rim = np.min([np.linalg.norm(v - e, axis=1) for e in eyes], 0)
length *= .12 + .88 * ss(.011, .030, rim)                                               # short and dark round the eye
length *= 1 - .9 * ss(-.55, -.9, nn[:, 2]) * ss(.05, .03, z)                             # pads
C = flesh.Coat(v, f, lay, length, 420000, lean=80, clump=.011, pull=.45, wave=.03)

# ---- colours: hair by hair, two tones that meet over a wide band
g = np.random.default_rng(4)
r = C.root
n_ = len(r)
soft = lambda p, s, k: np.sin(p @ np.array([7., 13., 5.]) / s + k) * .5 + np.sin(p @ np.array([-11., 4., 9.]) / s + 2.1 * k) * .5
rgb = lambda *c: np.array([lin(h) for h in c])
SAND, RUST, CREAM, DARK = rgb("#cf8b41", "#8a4718", "#f0d9ae", "#35231a")
under = ss(.02, -.55, C.near(nn)[:, 2]) * ss(.55, .36, r[:, 2]) + .9 * ss(.13, .05, r[:, 2])
under = np.clip(under + .16 * soft(r, .5, 1.) + g.normal(0, .16, n_), 0, 1)[:, None]
back = np.clip(ss(.45, .56, r[:, 2]) + .2 * soft(r, .35, 3.) + g.normal(0, .2, n_), 0, 1)[:, None]
muz = np.clip(ss(.12, .03, np.linalg.norm(r - nose, axis=1)) + g.normal(0, .12, n_), 0, 1)[:, None]
tip = SAND * (1 - back) + RUST * back
tip = tip * (1 - under) + CREAM * under
tip = tip * (1 - .8 * muz) + DARK * .8 * muz
rim_ = np.min([np.linalg.norm(r - e, axis=1) for e in eyes], 0)
tip = tip * (1 - .85 * ss(.021, .012, rim_))[:, None]
tip = tip * np.exp(g.normal(0, .13, (n_, 1)) + .10 * np.sin(C.lock * 12.9)[:, None])
skin_ = bm.material("Skin", "clay", base="#6a4630")
B = skinned.Body("Runner", v, f, V, 24, skin_)
B.coat(C, tip * .42, tip, .000055 * np.clip(g.normal(1, .2, n_), .5, 1.6), skinned.fur(rough=.30))

# ---- eyes and nose leather, carried by the head: their places are kept as a place in the skin (a square and four shares), so they go wherever it goes
wet = bm.material("Wet", "clay", base="#0d0907")
for k in wet.node_tree.nodes:
    if k.type == "BSDF_PRINCIPLED":
        k.inputs["Roughness"].default_value, k.inputs["Coat Weight"].default_value, k.inputs["Coat Roughness"].default_value = .18, .6, .05
hold = np.flatnonzero(head > .97)
Q, q = skinned.rigid(v, V, hold)
bits = []
for s_ in (1, -1):
    p = R[hi, 0] + .0915 * H + s_ * .0318 * np.array([0, 1, 0]) + .0095 * up
    bits.append((p, (.0118, .0118, .0118)))
bits.append((nose - .0100 * H + .001 * up, (.0125, .0150, .0118)))
for p, r_ in bits:
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1)
    o = bpy.context.object
    o.scale = r_
    bpy.ops.object.shade_smooth()
    o.data.materials.append(wet)
    skinned.follow(o, Q @ p + q, Q)

# ---- a place and its light: low sun from the side and a little from the lens, so the coat has its colour, an edge and hairs that shadow hairs. From behind it is a silhouette lit by the sky: grey-blue, whatever its colour is
soil = shade.scan("Forest floor", "forest_leaves_03", size=1.8, value=.62, rough=.3, bump=1.4)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=700, y_subdivisions=200, size=1)
gr = bpy.context.object
mid = M["at"].mean(0)
gr.scale = (60, 24, 1)
gr.location = (mid[0], mid[1] + 2, 0)
bpy.ops.object.transform_apply(location=True, scale=True)
co = np.empty(len(gr.data.vertices) * 3, np.float32)
gr.data.vertices.foreach_get("co", co)
co = co.reshape(-1, 3)
far = np.min([np.hypot(co[:, 0] - q_[0], co[:, 1] - q_[1]) for q_ in M["at"][::4]], 0)
co[:, 2] += (.05 * np.sin(co[:, 0] * .9 + 1) * np.sin(co[:, 1] * 1.3) + .03 * np.sin(co[:, 0] * 2.3) * np.sin(co[:, 1] * 2.9 + 2) + .10) * ss(.35, 2.2, far)      # level where it runs, uneven beside it
gr.data.vertices.foreach_set("co", co.ravel())
gr.data.materials.append(soil)
light.place_photo("mossy_forest", turn=150, strength=1.15)
bm.sun(38, -62, strength=6., angle_deg=1.2, k=4500)
NEAR = "near" in A                                                                       # a long lens on the head and shoulders, to judge skin, coat and eyes
at = np.c_[M["at"], np.full(len(V), .36)]
if NEAR:
    at = np.einsum("tij,j->ti", Q, R[hi, 0]) + q - (0, 0, .05)
# The operator stands still and pans, a little behind the runner and a little ahead when it slows. A camera that rides along at the same speed keeps a photographed background still while the ground flies by: a treadmill
stand = np.array([at[:, 0].min() * .45 + at[:, 0].max() * .55, at[:, 1].min() - 13., 1.05])
eye = np.repeat(stand[None], len(at), 0)
run = np.concatenate([at[0] + (at[1] - at[0]) * np.arange(-48, 0)[:, None], at])          # two seconds before the film begins, so the pan is already going
lead = move.spring(np.gradient(run, axis=0) * 24, 1 / 24, 1., 1.)
seen = move.spring(run + .165 * lead, 1 / 24, 1.5, .8)[48:] + .03 * move.unrest(np.arange(len(at)) / 24, 3, 3, .6)      # an operator knows where it is going: most of the lag is made up, not all
far = np.linalg.norm(at - eye, axis=1)
cam = bm.camera(eye[0], at[0], lens=560 if NEAR else 155, fstop=5.6, focus=far[0])
for c_ in list(cam.constraints):
    cam.constraints.remove(c_)
skinned.follow(cam, eye, skinned.aim(eye, seen))
cam.data.dof.focus_object = None
for k_, d_ in enumerate(far):
    cam.data.dof.focus_distance = d_
    cam.data.dof.keyframe_insert("focus_distance", frame=k_)
wide = 36 / cam.data.lens * far / 2                                                       # half of the picture at the runner's distance: is it all inside, with air in front?
ex = np.stack([eye[:, 0] + (V[..., 0].min(1) - eye[:, 0]), V[..., 0].max(1)], 1) - (eye[:, :1] + (seen[:, :1] - eye[:, :1]) * ((at[:, 1:2] - eye[:, 1:2]) / (seen[:, 1:2] - eye[:, 1:2])))
print("runner in the picture, share of the half width: left %.2f, right %.2f" % ((ex[:, 0] / wide).min(), (ex[:, 1] / wide).max()), "" if NEAR or abs(ex / wide[:, None]).max() < .95 else "  MEND: it leaves the frame")
if not frames:
    sys.exit()
for i in frames:
    skinned.go(i)
    sc.render.filepath = os.path.join(os.environ.get("DRESSED_OUT") or os.path.join(OUT, "near" if NEAR else "dressed"), f"{i:04d}.png")
    bpy.ops.render.render(write_still=True)
    print("frame", i, flush=True)
