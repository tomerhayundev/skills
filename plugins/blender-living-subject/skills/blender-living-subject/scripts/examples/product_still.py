"""Example: a product still on a studio sweep, plus the four AI passes, from nothing but code.

blender -b --factory-startup --python product_still.py -- <out folder> [samples]

Builds a turned vase (a lathe profile, real size 24 cm), glazed ceramic with a fine surface, a sweep backdrop,
three soft lights, an 85 mm camera at f/4, then renders: hero.png, clay.png, depth.png, normal.png, mask.png and
prints the check numbers for each. Copy it as the start of a real scene: swap the vase for the user's model
(bm.import_model) and keep the rest.
"""
import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bm  # noqa: E402

import bpy  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = os.path.abspath(argv[0] if argv else "renders")
samples = int(argv[1]) if len(argv) > 1 else 128
os.makedirs(out, exist_ok=True)

bm.reset(size=(1080, 1350))
device = bm.gpu()
bm.cycles(samples=samples)
bm.colour("AgX", "Base Contrast")

# --- model: a lathe profile spun round Z (metres) ------------------------------------------------------------
profile = [(0.0, 0.0), (0.055, 0.0), (0.06, 0.005), (0.075, 0.06), (0.08, 0.11), (0.06, 0.18), (0.035, 0.215),
           (0.038, 0.235), (0.042, 0.24), (0.036, 0.24), (0.031, 0.22)]
import bmesh  # noqa: E402

me = bpy.data.meshes.new("Vase")
bmo = bmesh.new()
verts = [bmo.verts.new((r, 0, z)) for r, z in profile]
for a, b in zip(verts, verts[1:]):
    bmo.edges.new((a, b))
bmo.to_mesh(me)
bmo.free()
vase = bpy.data.objects.new("Vase", me)
bpy.context.scene.collection.objects.link(vase)
scr = vase.modifiers.new("Lathe", "SCREW")
scr.steps = scr.render_steps = 96
scr.use_merge_vertices = True
sub = vase.modifiers.new("Smooth", "SUBSURF")
sub.levels = sub.render_levels = 2
sol = vase.modifiers.new("Wall", "SOLIDIFY")
sol.thickness = 0.004
bm.smooth(vase, 60)
glaze = bm.material("Glaze", "ceramic_glazed", base="#8a9a84")
bm.assign(vase, glaze)

# --- studio ------------------------------------------------------------------------------------------------------
sweep = bm.backdrop(width=4, depth=4, height=2.5, radius=0.6,
                    mat=bm.material("Sweep", "plastic_matte", base=(0.40, 0.38, 0.35), rough=0.8))
sweep.location.y = 0.4
bm.studio_lights(subject_size=0.24, centre=(0, 0, 0.12))
bm.world_colour((0.02, 0.02, 0.02))

cam = bm.camera(location=(0.0, -1.1, 0.32), target=(0, 0, 0.11), lens=85, fstop=4.0, focus=vase)
bm.frame(cam, [vase], margin=1.5)
cam.location.z += 0.05
bm.look_at(cam, (0, 0, 0.11))

# --- renders -------------------------------------------------------------------------------------------------------
report = {"device": device, "samples": samples, "blender": bpy.app.version_string, "files": []}


def shot(name, ctx=None, data=False):
    t = time.time()
    path = os.path.join(out, name + ".png")
    if ctx:
        with ctx:
            bm.render_still(path)
    else:
        bm.render_still(path)
    r = bm.check(path, data)
    r["seconds"] = round(time.time() - t, 1)
    report["files"].append(r)


shot("hero")
shot("clay", bm.clay_pass())
near, far = bm.depth_range(cam, [vase, sweep])
far = min(far, near + 1.5)  # the sweep goes far back; keep the range on the subject
shot("depth", bm.depth_pass(near, far), data=True)
shot("normal", bm.normal_pass(), data=True)
shot("mask", bm.mask_pass([vase]), data=True)
bm.save_blend(os.path.join(out, "scene.blend"))
print("BM_REPORT " + json.dumps(report))
