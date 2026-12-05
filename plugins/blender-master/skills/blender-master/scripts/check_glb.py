"""Check a GLB the way a web viewer will meet it: read it into an empty Blender, measure it, render four views.

blender -b --factory-startup --python-exit-code 1 --python check_glb.py -- <file.glb> [<out folder>] [--height 0.07]

Prints one line CHECK_GLB {...}: file size, size in metres, triangles, materials, every texture with its pixel size
and format, where the origin sits (a viewer spins the model round it: it belongs at the base centre), the bm.qa()
result, and problems. Writes <name>_check.png, four views on one sheet, to look at before delivering.
--height checks the real size against the expected height in metres (5% tolerance).
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import bm  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if not argv:
    sys.exit("usage: blender -b --factory-startup --python check_glb.py -- <file.glb> [<out folder>] [--height m]")
path = os.path.abspath(argv[0])
height = None
if "--height" in argv:
    height = float(argv[argv.index("--height") + 1])
    argv = argv[:argv.index("--height")] + argv[argv.index("--height") + 2:]
out = os.path.abspath(argv[1]) if len(argv) > 1 else os.path.dirname(path)
os.makedirs(out, exist_ok=True)

bm.reset(size=(640, 640))
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=path)
objs = [o for o in bpy.data.objects if o not in before]
meshes = [o for o in objs if o.type == "MESH"]
problems = []
if not meshes:
    print("CHECK_GLB " + json.dumps({"file": path, "problems": ["no mesh in the file"]}))
    sys.exit(1)

bpy.context.view_layer.update()
lo, hi, c, size = bm.bounds(meshes)
report = {"file": path, "mb": round(os.path.getsize(path) / 1e6, 2), "size_m": [round(v, 4) for v in size]}
if abs(lo.z) > 0.002 or math.hypot(c.x, c.y) > 0.01 * max(size):
    problems.append(f"origin not at the base centre: base at z={lo.z:.3f}, centre off by "
                    f"({c.x:.3f}, {c.y:.3f}) m: the viewer will spin and place it off-centre")
if max(size) > 50 or max(size) < 0.005:
    problems.append(f"size {report['size_m']} m: probably exported in the wrong unit")
if height and abs(size.z - height) > 0.05 * height:
    problems.append(f"height {size.z:.4f} m, expected {height} m")

textures, seen = [], set()
for o in meshes:
    for s in o.material_slots:
        m = s.material
        if not m or not m.node_tree:
            continue
        for n in m.node_tree.nodes:
            if n.type == "TEX_IMAGE" and n.image and n.image.name not in seen:
                seen.add(n.image.name)
                w, h = n.image.size
                fmt = n.image.file_format
                textures.append({"name": n.image.name, "px": [w, h], "format": fmt})
                if max(w, h) > 2048:
                    problems.append(f"texture {n.image.name} is {w}x{h}: 2048 is the most a web viewer needs")
report["materials"] = sorted({s.material.name for o in meshes for s in o.material_slots if s.material})
report["textures"] = textures
if report["mb"] > 5:
    problems.append(f"{report['mb']} MB: over ~5 MB loads slowly on a product page; export with tex='JPEG', "
                    "max_tex=1024 (bm.export_glb)")
q = bm.qa(meshes, floor_z=lo.z, round_trip=True)
report["tris"] = q["stats"]["tris"]
report["qa"] = {"errors": q["errors"], "warnings": q["warnings"]}
problems += q["errors"]

# Four views, flat studio light, the way a viewer shows it.
bm.gpu()
bm.eevee(32)
bm.colour("Standard")
bm.world_colour((0.8, 0.8, 0.8), 1.0)
s = max(size)
bm.area_light("key", (c.x - 2 * s, c.y - 2 * s, hi.z + 2 * s), target=c, size=2 * s, power=150 * s * s)
cam = bm.camera(lens=50)
bpy.context.scene.camera = cam
tiles = []
for i, ang in enumerate((-35, 55, 145, 235)):
    a = math.radians(ang)
    d = (math.sin(a), -math.cos(a), 0.55)
    bm.frame(cam, meshes, margin=1.2, direction=d)
    p = os.path.join(out, f"_view{i}.png")
    bm.render_still(p)
    tiles.append(p)

import numpy as np  # noqa: E402

w = h = 640
sheet = np.zeros((h * 2, w * 2, 4), dtype=np.float32)
for i, p in enumerate(tiles):
    img = bpy.data.images.load(p)
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    r, col = divmod(i, 2)
    sheet[(1 - r) * h:(2 - r) * h, col * w:(col + 1) * w] = px.reshape(h, w, 4)
    bpy.data.images.remove(img)
    os.remove(p)
im = bpy.data.images.new("check", w * 2, h * 2)
im.pixels.foreach_set(sheet.ravel())
sheet_path = os.path.join(out, os.path.splitext(os.path.basename(path))[0] + "_check.png")
im.filepath_raw = sheet_path
im.file_format = "PNG"
im.save()
report["sheet"] = sheet_path
report["problems"] = problems
report["pass"] = not problems
print("CHECK_GLB " + json.dumps(report))
