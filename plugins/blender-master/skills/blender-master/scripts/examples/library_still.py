"""Example: a still built from library assets (a CC0 model, a CC0 texture, a CC0 studio HDRI) instead of from nothing.

python ../fetch_asset.py get polyhaven:ceramic_vase_02 --res 1k
python ../fetch_asset.py get ambientcg:Concrete034 --res 2K
python ../fetch_asset.py get polyhaven:studio_small_09 --res 2k
blender -b --factory-startup --python library_still.py -- <out folder> <model.gltf> <hdri.hdr> <texture folder> [samples]

The model is set to its real height (Poly Haven lists real dimensions), stands on a concrete plinth with a fine
bevel, and is lit by the HDRI (hidden from the camera: its light and reflections, a plain backdrop behind) plus
one soft key for shape. Renders hero.png and depth.png and writes note.json (what is in the frame, licences).
"""
import glob
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bm  # noqa: E402

import bpy  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
out, model, hdri, texdir = (os.path.abspath(a) for a in argv[:4])
samples = int(argv[4]) if len(argv) > 4 else 128
os.makedirs(out, exist_ok=True)

bm.reset(size=(1080, 1350))
dev = bm.gpu()
bm.cycles(samples=samples)
bm.colour("AgX", "Base Contrast")

# the model at its real height (31 cm for this vase)
root, meshes = bm.import_model(model, height=0.309)
lo, hi, c, size = bm.bounds(meshes)

# a plinth with a library texture and a 3 mm bevel, the model standing on it
bpy.ops.mesh.primitive_cube_add(size=1)
plinth = bpy.context.active_object
plinth.name = "Plinth"
plinth.scale = (0.42, 0.42, 0.25)
plinth.location = (0, 0, 0.125)
bpy.ops.object.transform_apply(scale=True)
bm.bevel(plinth, width=0.003, segments=4)


def pick(word):
    hits = [f for f in glob.glob(os.path.join(texdir, "*")) if word in os.path.basename(f).lower()]
    return hits[0] if hits else None


bm.assign(plinth, bm.image_material("Concrete", color=pick("color"), rough=pick("roughness"),
                                    normal=pick("normalgl"), scale=2.0))
root.location.z += 0.25

# studio: a plain warm-grey sweep far behind, HDRI light hidden from camera, one soft key from front-left
sweep = bm.backdrop(width=8, depth=8, height=4, radius=1.5, mat=bm.material("Sweep", "plastic_matte", base="#8f8a84", rough=0.9))
sweep.location.y = 2.5
bm.world_hdri(hdri, strength=0.6, rotation_deg=40, visible=False)
bm.area_light("Key", (-0.9, -0.9, 1.3), (0, 0, 0.4), size=0.9, power=40, k=5200)

cam = bm.camera(location=(0.35, -1.6, 0.75), target=(0, 0, 0.36), lens=70, fstop=5.6, focus=meshes[0])
bm.frame(cam, meshes + [plinth], margin=1.25)

note = {"blender": bpy.app.version_string, "device": dev, "samples": samples, "renders": [],
        "assets": [], "made_in_3d": ["plinth shape", "backdrop", "lights", "camera"], "ai": [], "real_footage": []}
for f in glob.glob(os.path.join(os.path.dirname(model), "manifest.json")) + glob.glob(os.path.join(texdir, "manifest.json")) + \
        glob.glob(os.path.join(os.path.dirname(hdri), "manifest.json")):
    m = json.load(open(f, encoding="utf-8"))
    note["assets"].append({k: m.get(k) for k in ("id", "name", "licence", "page")})

hero = bm.render_still(os.path.join(out, "hero.png"))
note["renders"].append(bm.check(hero))
near, far = bm.depth_range(cam, meshes + [plinth])
with bm.depth_pass(near, far):
    d = bm.render_still(os.path.join(out, "depth.png"))
note["renders"].append(bm.check(d, data=True) | {"near": round(near, 3), "far": round(far, 3)})
bm.save_blend(os.path.join(out, "scene.blend"), pack=True)
json.dump(note, open(os.path.join(out, "note.json"), "w", encoding="utf-8"), indent=2)
print("BM_NOTE " + json.dumps(note["renders"]))
