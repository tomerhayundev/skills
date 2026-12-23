"""Example: open a saved scene and render a short camera move as a PNG sequence.

blender -b --factory-startup --python camera_move.py -- <scene.blend> <frames folder> [seconds] [samples] [percent]

The move is a slow push-in with a small rise and a quarter orbit, eased in and out (a real operator's move, not a
robot's). Round objects show nothing on a turntable; a moving camera makes the reflections travel instead. Then:
python ../encode.py <frames folder> --fps 30
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bm  # noqa: E402

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
blend, frames = argv[0], os.path.abspath(argv[1])
seconds = float(argv[2]) if len(argv) > 2 else 4
samples = int(argv[3]) if len(argv) > 3 else 64
percent = int(argv[4]) if len(argv) > 4 else 50

bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
bm.gpu()
bm.cycles(samples=samples)
sc.render.resolution_percentage = percent
fps = sc.render.fps
n = int(round(seconds * fps))

cam = sc.camera
target = Vector((0, 0, 0.11))
start = cam.location.copy()
radius0 = (start.xy - target.xy).length
a0 = math.atan2(start.y - target.y, start.x - target.x)


def pose(t):
    """t 0..1: orbit 25 degrees, come 18% closer, rise 4 cm."""
    a = a0 + math.radians(25) * t
    r = radius0 * (1 - 0.18 * t)
    return Vector((target.x + r * math.cos(a), target.y + r * math.sin(a), start.z + 0.04 * t))


# Key a few points along the path, then ease the ends only (BEZIER with auto-clamped handles).
for i, t in enumerate((0, 0.33, 0.66, 1.0)):
    f = 1 + round(t * (n - 1))
    cam.location = pose(t)
    bm.look_at(cam, target)
    bm.key(cam, f, location=cam.location.copy(), rotation_euler=cam.rotation_euler.copy())
bm.ease(cam, "BEZIER")
sc.frame_start, sc.frame_end = 1, n
bm.render_frames(frames)
print("BM_FRAMES", frames, n)
