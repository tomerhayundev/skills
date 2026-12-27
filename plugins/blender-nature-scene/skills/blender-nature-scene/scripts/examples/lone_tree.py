"""A tree on a hill that water has shaped: kit.grow + kit.land, no assets.  blender -b --factory-startup --python-exit-code 1 --python lone_tree.py -- <folder> [percent] [samples]
Borrow the order: ground first, tree on it, then grass only where soil lies, then the sun from the side. For another tree change the outline given to `crown`, nothing else."""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import bm  # noqa: E402
import bpy  # noqa: E402
from kit import grow, land, light, nature  # noqa: E402

A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["out"]
OUT, PCT, SPP = os.path.abspath(A[0]), int(A[1]) if len(A) > 1 else 50, int(A[2]) if len(A) > 2 else 96
os.makedirs(OUT, exist_ok=True)
bm.reset(size=(1080, 1350), fps=24)
bm.gpu()
bm.cycles(SPP, .02, bounces=10)
bm.colour("AgX", "Medium High Contrast")
sc = bpy.context.scene
sc.render.resolution_percentage = PCT
g = np.random.default_rng(5)


def nodes(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree, bm.node(m.node_tree, "BSDF_PRINCIPLED")


def mix(nt, fac, a, b):
    x = nt.nodes.new("ShaderNodeMix")
    x.data_type = "RGBA"
    nt.links.new(fac, x.inputs["Factor"])
    for k, c in ((6, a), (7, b)):
        if isinstance(c, tuple):
            x.inputs[k].default_value = (*c, 1)
        else:
            nt.links.new(c, x.inputs[k])
    return x.outputs[2]


def noise(nt, scale, detail=6, vec=None):
    x = nt.nodes.new("ShaderNodeTexNoise")
    x.inputs["Scale"].default_value, x.inputs["Detail"].default_value = scale, detail
    if vec is not None:
        nt.links.new(vec, x.inputs["Vector"])
    return x.outputs[0]


# ---- the ground: 2.4 km, eroded, so that it goes on to the horizon; the tree stands on a shoulder of it, not in a stream
W, M = 2400., 512
h, flow, soil = land.eroded(land.hills(M, W, 210, cells=4, seed=11), W, seed=11)
x = np.linspace(-.5, .5, M) * W
best = np.where((np.abs(x)[None] < 300) & (x[:, None] < -150) & (x[:, None] > -600), h - 60 * (flow > .15) - 30 * (1 - soil), -1e9)
i, j = np.unravel_index(best.argmax(), h.shape)
cx, cy, cz = x[j], x[i], h[i, j]
v, f = land.sheet(h - cz, W, (-cx, -cy))
mg, nt, p = nodes("Ground")
a = nt.nodes.new("ShaderNodeAttribute")
a.attribute_name = "soil"
co = nt.nodes.new("ShaderNodeNewGeometry").outputs["Position"]
patch = mix(nt, noise(nt, .022, 8, co), (.022, .042, .010), (.085, .082, .030))                # far off the grass is only colour: patches of tens of metres, green where it is damp
dry = mix(nt, noise(nt, .9, 6, co), patch, (.055, .066, .020))
nt.links.new(mix(nt, a.outputs["Fac"], (.085, .078, .062), dry), p.inputs["Base Color"])
p.inputs["Roughness"].default_value = .95
ground = nature._mesh("Ground", v, f, None, mg)
at = ground.attributes.new("soil", "FLOAT", "POINT")
at.data.foreach_set("value", soil.ravel().astype(np.float32))
nature._put(ground, (0, 0, 0))


low = np.percentile(np.r_[h[0], h[-1], h[:, 0], h[:, -1]], 20) - cz                          # and a plain that runs on to the horizon: under the skyline the sky itself is black
nature._put(nature._mesh("Plain", np.array([(-3e4, -3e4, low), (3e4, -3e4, low), (3e4, 3e4, low), (-3e4, 3e4, low)]), np.array([[0, 1, 2, 3]]), None, mg), (0, 0, 0))


def height(X, Y):
    u, w = np.clip((X + cx) / W + .5, 0, .9999) * (M - 1), np.clip((Y + cy) / W + .5, 0, .9999) * (M - 1)
    i0, j0 = w.astype(int), u.astype(int)
    a, b = u - j0, w - i0
    q = lambda F: (F[i0, j0] * (1 - a) + F[i0, j0 + 1] * a) * (1 - b) + (F[i0 + 1, j0] * (1 - a) + F[i0 + 1, j0 + 1] * a) * b
    return q(h) - cz, q(soil)


# ---- the tree
T = grow.Tree(grow.crown([(0, 1.6), (.12, 3.6), (.4, 4.9), (.72, 4.0), (1, 1.5)], 2.3, 9.4, lean=(1.1, .3), gaps=7, lobes=.16, shell=.2, seed=9, n=4800), start=(0, 0, -.12), trunk=2.1, foot=.32, wander=.30, twigs=2.6, droop=.35, seed=7)
v, f = T.skin(sides=(5, 28), flare=1.9, knots=.06)
mb, nt, p = nodes("Bark")
uv = nt.nodes.new("ShaderNodeUVMap")
sc_ = nt.nodes.new("ShaderNodeMapping")
sc_.inputs["Scale"].default_value = (5., 26., 1.)                                           # ridges run along the limb
nt.links.new(uv.outputs[0], sc_.inputs["Vector"])
n1 = noise(nt, 1., 9, sc_.outputs[0])
nt.links.new(mix(nt, n1, (.016, .013, .010), (.105, .088, .070)), p.inputs["Base Color"])
p.inputs["Roughness"].default_value = .9
b = nt.nodes.new("ShaderNodeBump")
b.inputs["Distance"].default_value = .06
nt.links.new(n1, b.inputs["Height"])
nt.links.new(b.outputs[0], p.inputs["Normal"])
wood = nature._mesh("Wood", v, f, None, mb)
lay = wood.uv_layers.new(name="UVMap")
idx = np.empty(len(wood.loops), int)
wood.loops.foreach_get("vertex_index", idx)
lay.data.foreach_set("uv", T.uv[idx].astype(np.float32).ravel())
nature._put(wood, (0, 0, 0))

# ---- leaves: one mesh, every leaf bent along its middle and its own size and colour
P, D, N = T.leaves(per=26, thick=.014)
S = np.cross(N, D)
L = g.uniform(.06, .13, len(P))[:, None]
row = [(0, .0), (.3, .30), (.65, .27), (1., .0)]
V = []
for u, w in row:
    mid = P + D * L * u - N * L * .18 * u * u
    V += [mid - S * L * w + N * L * w * .35, mid, mid + S * L * w + N * L * w * .35]
V = np.stack(V, 1).reshape(-1, 3)
F = np.concatenate([np.array([[k * 3 + c, k * 3 + c + 1, k * 3 + c + 4, k * 3 + c + 3] for k in range(3) for c in (0, 1)])[None] + 12 * np.arange(len(P))[:, None, None]]).reshape(-1, 4)
ml, nt, p = nodes("Leaf")
at = nt.nodes.new("ShaderNodeAttribute")
at.attribute_name = "own"
col = mix(nt, at.outputs["Fac"], (.022, .052, .010), (.105, .135, .024))
nt.links.new(col, p.inputs["Base Color"])
p.inputs["Roughness"].default_value = .42
tr, ad = nt.nodes.new("ShaderNodeBsdfTranslucent"), nt.nodes.new("ShaderNodeMixShader")
nt.links.new(mix(nt, at.outputs["Fac"], (.075, .17, .015), (.27, .33, .035)), tr.inputs["Color"])
ad.inputs[0].default_value = .42
nt.links.new(p.outputs[0], ad.inputs[1])
nt.links.new(tr.outputs[0], ad.inputs[2])
nt.links.new(ad.outputs[0], bm.node(nt, "OUTPUT_MATERIAL").inputs["Surface"])
leaf = nature._mesh("Leaves", V, F, None, ml)
leaf.attributes.new("own", "FLOAT", "POINT").data.foreach_set("value", np.repeat(np.clip(g.normal(.4, .24, len(P)), 0, 1), 12).astype(np.float32))
nature._put(leaf, (0, 0, 0))

# ---- grass where soil lies, thick near the lens
eye = np.array([-7.5, -19.5])
mgr, nt, p = nodes("Grass")
oi, uvn = nt.nodes.new("ShaderNodeObjectInfo"), nt.nodes.new("ShaderNodeUVMap")
c = mix(nt, oi.outputs["Random"], (.070, .095, .020), (.25, .195, .075))
nt.links.new(c, p.inputs["Base Color"])
p.inputs["Roughness"].default_value = .6
tufts = []
for s in range(6):
    V, F, U, o, r = [], [], [], 0, np.random.default_rng(40 + s)
    for _ in range(46):
        o = nature._blade(r, r.uniform(.16, .46), .0022, V, F, U, o, np.array([*r.normal(0, .11, 2), 0]))
    tufts.append(nature._mesh(f"Grass {s}", np.concatenate(V), np.concatenate(F), np.concatenate(U), mgr))
n = 46000                                                                                # near ones thick, and on to the next hill, or the ground behind is a bare sheet
R = 1.5 + np.where(g.random(n) < .55, 60 * g.uniform(0, 1, n) ** 1.7, 45 + 260 * g.uniform(0, 1, n) ** 1.3)
q = g.normal(math.atan2(-eye[1], -eye[0]), .42, n)
X, Y = eye[0] + R * np.cos(q), eye[1] + R * np.sin(q)
z, k = height(X, Y)
tall_ = land._noise(256, 24, g) + .6 * land._noise(256, 70, g)                                  # patches: high and low, never one lawn
hgt = .85 + .75 * tall_[np.clip(((Y + 60) / 400 * 256).astype(int), 0, 255), np.clip(((X + 200) / 400 * 256).astype(int), 0, 255)]
hgt *= np.where(np.hypot(X, Y) < 5, .30 + .14 * np.hypot(X, Y), 1)                             # in the crown's shade and drip it is thin and short, and the roots show
for u, w, t, s, far, hh in zip(X, Y, z, k, R, np.clip(hgt, .22, 1.7)):
    if g.random() < .25 + .75 * s:
        nature._put(tufts[g.integers(6)], (u, w, t - .015), (0, 0, g.uniform(0, 6.3)), g.uniform(.6, 1.25) * hh * (1 + min(far / 90, 2.4)))

# ---- the same kind of tree far off, where soil lies: a hill without them has no size
A_, B_ = g.uniform(-900, 1100, 26000), g.uniform(60, 2000, 26000)
z, k = height(A_, B_)
gx, gy = np.gradient(h)
wood_ = land._noise(64, 5, g)                                                                 # they stand in groups
grp = wood_[np.clip(((B_ + 100) / 2300 * 64).astype(int), 0, 63), np.clip(((A_ + 1000) / 2200 * 64).astype(int), 0, 63)]
for u, w, t in zip(*(q[(k > .55) & (grp > -.22) & (np.hypot(A_, B_) > 90)] for q in (A_, B_, z))):
    turn, s = g.uniform(0, 6.3), g.uniform(.5, 1.15)
    nature._put(wood, (u, w, t), (0, 0, turn), s)
    nature._put(leaf, (u, w, t), (0, 0, turn), s)

# ---- ridges behind each other as far as one sees, each paler than the last: a skyline drawn with a ruler is a table top
for q, (away, tall) in enumerate(((2600, 190), (4600, 330), (8200, 620))):
    R_, _, s_ = land.eroded(land.hills(128, 9000, tall, cells=7, seed=30 + q), 9000, seed=30 + q)
    v, f = land.sheet(R_[:44], 9000, (0, 0))
    v[:, 1] += away - v[:, 1].min()
    v[:, 2] += low - .30 * tall - 30 * np.clip((away + 700 - v[:, 1]) / 700, 0, 1)
    ridge = nature._mesh(f"Ridge {q}", v, f, None, mg)
    ridge.attributes.new("soil", "FLOAT", "POINT").data.foreach_set("value", s_[:44].ravel().astype(np.float32))
    nature._put(ridge, (0, 0, 0))

# ---- light and lens: a low sun from the side, so the crown has a bright and a dark half and the shadow lies on the hill
light.sky("golden", azimuth=196, haze_=3.)
light.haze(size=26000, density=.00015, centre=(0, 0, 0), aniso=.6)                                # air: what is far is paler
z0 = float(height(np.array([eye[0]]), np.array([eye[1]]))[0][0])
cam = bm.camera((eye[0], eye[1], z0 + 1.5), (0.3, 0, 4.0), 40)
sc.camera.data.dof.use_dof = False
sc.camera.data.clip_end = 1e5                                                             # or everything past the first kilometre is cut away and the black under the sky shows
light.meter(sc.camera, [bpy.data.objects[leaf.name] if leaf.name in bpy.data.objects else bpy.context.scene.objects[-1]], .115)
sc.render.filepath = os.path.join(OUT, "0001.png")
bpy.ops.render.render(write_still=True)
print("DONE", len(T.P), "nodes", len(P), "leaves", len(bpy.data.objects), "objects", bm.check(sc.render.filepath))
