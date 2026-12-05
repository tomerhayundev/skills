"""Example: a seamless product-page loop and a web 3D file of the same product, from nothing but code.

blender -b --factory-startup --python-exit-code 1 --python turntable_loop.py -- <out folder> [samples] [frames]

frames: "all" (the whole 8 s loop), or a list for checking like "1,61,121,181" (the default). Builds a boxy
handmade object (an oiled walnut block with a phone slot and three pen holes, 22 x 13 x 7 cm), square 1080x1080
for a shop page, frames it for the whole turn (frame(turning=True)), turns it once in 240 frames with the camera
rising and falling and the key light sweeping, all loop-safe, checks nothing leaves the frame, renders the frames
asked for, then bakes its material and writes product.glb for a web viewer. Afterwards:
  python ../encode.py <out>/frames --fps 30          (the mp4 and a contact sheet)
  blender -b --factory-startup --python ../check_glb.py -- <out>/product.glb    (the GLB check sheet)
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bm  # noqa: E402

import bpy  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = os.path.abspath(argv[0] if argv else "renders")
samples = int(argv[1]) if len(argv) > 1 else 96
which = argv[2] if len(argv) > 2 else "1,61,121,181"
os.makedirs(out, exist_ok=True)
N = 240  # 8 s at 30 fps; frame N+1 would equal frame 1

bm.reset(fps=30, size=(1080, 1080))
device = bm.gpu()
bm.cycles(samples=samples)
bm.colour("AgX", "Base Contrast")  # no brand colour here; PBR Neutral when there is one


# --- model: a block cut by booleans, real size in metres ---------------------------------------------------------
def box(name, size, loc):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    ob = bpy.context.object
    ob.name = name
    ob.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return ob


def cut(target, cutter):
    mod = target.modifiers.new(cutter.name, "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.solver = "EXACT"
    mod.object = cutter
    cutter.hide_render = True
    cutter.display_type = "WIRE"


block = box("Organiser", (0.22, 0.13, 0.07), (0, 0, 0.035))
cut(block, box("Slot", (0.09, 0.014, 0.06), (-0.05, 0.02, 0.06)))
for i, x in enumerate((0.03, 0.06, 0.09)):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0065, depth=0.08, location=(x, 0.02, 0.07))
    hole = bpy.context.object
    hole.name = f"Pen hole {i + 1}"
    cut(block, hole)
cut(block, box("Tray", (0.18, 0.04, 0.03), (0, -0.04, 0.07)))
bm.apply_modifiers(block)  # freeze the cuts before anything moves: a live boolean cutter stays put while the block turns
bm.bevel(block, width=0.0015, segments=3)
walnut = bm.material("Walnut", "walnut_oiled")
bm.assign(block, walnut)

# --- studio: a light pivot so the key can sweep ------------------------------------------------------------------
sweep = bm.backdrop(width=3, depth=3, height=2, radius=0.5,
                    mat=bm.material("Sweep", "plastic_matte", base="#b5aea5", rough=0.85))
sweep.location.y = 0.35
lights = bm.studio_lights(subject_size=0.22, centre=(0, 0, 0.035), key=0.6)
pivot = bpy.data.objects.new("Key pivot", None)
bpy.context.scene.collection.objects.link(pivot)
pivot.location = (0, 0, 0.035)
bm.parent(lights[0], pivot)  # the key turns with the pivot and stays where studio_lights put it
bm.world_colour((0.03, 0.03, 0.03))

# --- camera framed for the whole turn, then the loop-safe moves ------------------------------------------------------
cam = bm.camera(location=(0, -0.8, 0.28), target=(0, 0, 0.035), lens=70, fstop=11, focus=block)
bm.frame(cam, [block], margin=1.25, turning=True)
bm.turntable(block, frames=N)                                          # one turn, constant speed
bm.wave(cam, "location", 2, 0.02, N)                                   # rises and falls 2 cm, once per loop
bm.wave(pivot, "rotation_euler", 2, 0.45, N, phase=1.0)                # the key light sweeps across the grain
bpy.context.scene.frame_end = N

leaves = bm.in_frame([block], frames=range(1, N + 1, 4), margin=0.02)
bm.save_blend(os.path.join(out, "loop.blend"))

# --- renders ------------------------------------------------------------------------------------------------------
frames = list(range(1, N + 1)) if which == "all" else [int(f) for f in which.split(",")]
fdir = os.path.join(out, "frames")
os.makedirs(fdir, exist_ok=True)
t = time.time()
checks = []
for f in frames:
    p = os.path.join(fdir, f"{f:04d}.png")
    bm.render_still(p, frame=f)
    checks.append(bm.check(p))
per_frame = (time.time() - t) / len(frames)

# --- the web 3D file: a frozen copy, baked, exported, at rest -------------------------------------------------------
bpy.context.scene.frame_set(1)
web = block.copy()
web.data = block.data.copy()
web.animation_data_clear()
web.rotation_euler = (0, 0, 0)
web.location = (0, 0, 0.035)
bpy.context.scene.collection.objects.link(web)
web.name = "Organiser web"
bpy.context.view_layer.update()
t = time.time()
bm.bake(web, os.path.join(out, "textures"), size=1024)
bake_s = round(time.time() - t, 1)
# origin at the base centre (a viewer spins the model round it and sets it on its floor there)
from mathutils import Matrix  # noqa: E402

web.data.transform(Matrix.Translation(web.location))
web.location = (0, 0, 0)
mb = bm.export_glb([web], os.path.join(out, "product.glb"), tex="JPEG", max_tex=1024)

print("BM_REPORT " + json.dumps({
    "device": device, "blender": bpy.app.version_string, "frames": frames, "s_per_frame": round(per_frame, 2),
    "estimate_full_loop_min": round(per_frame * N / 60, 1), "leaves_frame": leaves,
    "checks": [c["verdict"] for c in checks], "bake_s": bake_s, "glb_mb": mb,
}))
