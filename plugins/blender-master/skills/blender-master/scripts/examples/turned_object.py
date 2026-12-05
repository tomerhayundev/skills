"""Example: an everyday turned object (a glazed mug) made in code, because libraries rarely have one.

blender -b --factory-startup --python turned_object.py -- <out folder>

bm.lathe spins a half profile (radius, height in metres; outer wall up, rounded rim, inner wall down) round Z;
bm.tube makes the handle; a reflection card (invisible to the camera) draws the long highlight that shows the
glaze's form. Change the profile for a cup, bowl, bottle or vase.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bm  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = os.path.abspath(argv[0] if argv else "renders")

bm.reset(size=(1080, 1350))
bm.gpu()
bm.cycles(96)
bm.colour()
glaze = bm.material("Glaze", "ceramic_glazed", base="#2f4a5c")
profile = [(0.0, 0.004), (0.036, 0.0), (0.040, 0.004), (0.042, 0.03), (0.042, 0.09), (0.0415, 0.0945), (0.039, 0.095),
           (0.0375, 0.092), (0.0375, 0.02), (0.034, 0.012), (0.0, 0.011)]
mug = bm.lathe("Mug", profile, mat=glaze)
handle = bm.tube("Handle", [(0.040, 0, 0.078), (0.068, 0, 0.074), (0.07, 0, 0.035), (0.040, 0, 0.026)],
                 radius=0.0055, mat=glaze)
sweep = bm.backdrop(width=4, depth=4, height=2.5, radius=0.6,
                    mat=bm.material("Sweep", "plastic_matte", base="#b9b4ac", rough=0.85))
sweep.location.y = 0.5
bm.studio_lights(subject_size=0.1, centre=(0, 0, 0.05))
bm.reflection_card("Card", (-0.25, -0.15, 0.12), (0, 0, 0.05), size=(0.06, 0.35), strength=6)
bm.world_colour((0.02, 0.02, 0.02))
cam = bm.camera((0.35, -0.9, 0.22), (0, 0, 0.05), lens=90, fstop=5.6, focus=mug)
bm.frame(cam, [mug, handle], margin=1.5)
path = bm.render_still(os.path.join(out, "mug.png"))
print("BM_REPORT", bm.check(path))
bm.save_blend(os.path.join(out, "mug.blend"))
