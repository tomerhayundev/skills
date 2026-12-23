"""Example: a white ceramic piece born from its mould, six cameras in one dark studio, about 14 seconds.

blender -b --factory-startup --python-exit-code 1 --python cast_reveal.py -- <out folder> [board|draft|full] [lane lanes]

The form here is a small turned vase, closed so that it is solid; put the client's own model in its place. Every
distance below is in units of its height H. Meter first, then the cut list; look at the board before the full render.
Lanes split the work over several Blenders: only with free memory on the card, see references/render.md.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bm  # noqa: E402
import bpy  # noqa: E402
from kit import cam, cast, light, shade  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = os.path.abspath(argv[0] if argv else "renders")
mode = argv[1] if len(argv) > 1 else "board"
lane, lanes = (int(argv[2]), int(argv[3])) if len(argv) > 3 else (0, 1)

bm.reset(size=(1080, 1920), fps=30)
bm.gpu()
bm.cycles({"board": 40, "draft": 20, "full": 80}[mode], 0.012, bounces=10)
bm.colour("AgX", "Medium High Contrast")
sc = bpy.context.scene
sc.render.resolution_percentage = {"board": 34, "draft": 34, "full": 100}[mode]

H = 0.16
glaze, front = cast.raw_to_glaze()
side = [(.0215, .0015), (.030, .030), (.033, .062), (.029, .094), (.017, .122), (.0135, .138), (.0165, .1565)]


def smooth(p, n=14):  # a curve through the points (Catmull-Rom): a coarse profile shows as corners in close-up
    q = [p[0]] + p + [p[-1]]
    return [tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1))
            for a, b, c, d in zip(q, q[1:], q[2:], q[3:]) for t in (i / n for i in range(n))] + [p[-1]]


form = bm.lathe("Form", [(0, 0), (.020, 0)] + smooth(side) + [(.0162, .1585), (.0150, H), (0, H)], mat=glaze)
form.location.z = 0.0002
stone = shade.Mat("Black stone")
table = bpy.data.objects.new("Table", bpy.data.meshes.new("Table"))
table.data.from_pydata([(-1, -.6, 0), (1, -.6, 0), (1, .5, 0), (-1, .5, 0)], [], [(0, 1, 2, 3)])
sc.collection.objects.link(table)
bm.assign(table, stone.done(stone.bsdf((.006, .006, .007, 1), .12, Coat_Weight=.6, Coat_Roughness=.03)))
bm.world_colour((.5, .55, .62), 0)

halves = cast.mould(form)
slip = cast.pour(halves)
rim_z, full_z = halves[0]["mouth"][2], halves[0]["mouth"][4]
L = light.rig_white_glaze([form] + halves + slip)
L["streak"].data.transform(Matrix.Diagonal((5, 1, 1, 1)))   # a round form squeezes the line: a wider card; a flat face needs the plain one
L["band"] = light.softbox("Band", (0, -.07, H / 2), (0, 0, H / 2), .010, .5, 34, 6200, .2, only=[form] + halves)   # close and thin: a line on matt plaster
L["inner"] = light.softbox("Inner", (-.02, -.36, H * .85), (0, 0, H * .6), .05, .4, 26, 6200, .4, only=[form])          # finds the piece inside the dark mould
L["band"].visible_glossy = L["inner"].visible_glossy = False

E = cam.ease
mix = lambda a, b, t: a + (b - a) * t
RAW, GLAZED = H + .04, -.04


def state(mould=None, glaze_at=RAW, pour=None, band=0.0):
    def key(f):
        cast.show(halves, mould is not None, f)
        cast.part(halves, mould or 0, f)
        cast.show(slip, pour is not None, f)
        if pour:
            cast.level(slip, pour[0], f, pour[1])
        cast.run(front, glaze_at, f)
        table.location.z = -.014 if mould is not None else 0
        table.keyframe_insert("location", frame=f)
        L["band"].location.x = band
        L["band"].keyframe_insert("location", frame=f)
    return key


def closed(t):  # what is this? a white block in the dark, a line of light crosses the seam
    e = E(t, "drift")
    return dict(at=(mix(-34, -20, e), mix(12, 8, e), 2.0 * H), aim=(0, 0, .80 * H), roll=-6, light=dict(key=.10 * t, rim=.45, rim2=.7, band=.16),
                set=state(mould=0, band=mix(-.07, .06, E(t))))


def filling(t):
    e = E(t, "drift")
    return dict(at=(mix(34, 22, e), mix(36, 30, e), mix(.150, .135, e)), aim=(0, 0, rim_z + .002), roll=4, light=dict(key=.72, fill=.8, rim=.9, rim2=.8),
                set=state(mould=0, pour=(mix(full_z + .001, rim_z - .0008, .6 * E(t) + .4 * t), 2.2 * t)))


def opening(t):  # the plaster stays dark, only the piece takes the light
    e, u = E(t, "drift"), max(0, (t - .05) / .95)
    k = .45 * E(u) + .55 * u * u * (1.6 - .6 * u)
    return dict(at=(mix(-7, 6, e), mix(4, 7, e), mix(2.5, 2.2, e) * H), aim=(0, 0, .55 * H), light=dict(key=.05 + .1 * k, fill=.15 + .45 * k, rim=.7, rim2=.7, inner=E(min(1, t / .5))),
                set=state(mould=.05 * k))


def raw(t):
    e = E(t, "drift")
    return dict(at=(mix(26, 6, e), 10, .95 * H), aim=(mix(.011, -.010, e), 0, .72 * H), light=dict(key=.42, fill=.8, rim=.7, band=.2), set=state(band=mix(.075, -.075, E(t))))


def glazing(t):
    e = E(t, "drift")
    return dict(at=(mix(-30, -20, e), mix(12, 7, e), 1.15 * H), aim=(0, 0, mix(.72, .60, e) * H), roll=-4, streak=mix(-.04, .05, e), light=dict(key=.75, fill=1, rim=.8, streak=1.2),
                set=state(glaze_at=mix(1.02, .30, .5 * E(t) + .5 * t) * H))


def finished(t):  # calm: one last line of light, still moving at the cut
    e = E(min(1, t / .55), "settle")
    return dict(at=(mix(6, -30, e) + 8 * t, mix(9, 5, e), mix(2.9, 3.5, e) * H * (1 - .08 * t)), aim=(0, 0, .48 * H), streak=mix(-.13, .09, E(max(0, (t - .3) / .68))),
                light=dict(key=.85 * E(min(1, t / .22)), fill=1, rim=1, rim2=1, streak=2.4), set=state(glaze_at=GLAZED))


# the meter reads the finished piece with the streak off
eye = bm.camera(cam.place_at(Vector((0, 0, H / 2)), 3.3 * H, -22, 5), (0, 0, H / 2), 100, fstop=11, name="Meter")
state(glaze_at=GLAZED)(1)
for name, ob in L.items():
    cam._level(ob, 0 if name in ("streak", "band", "inner") else 1, 1)
sc.frame_set(1)
print("METER", light.meter(eye, [form], .62, high=.95, scene=3))

shots = [dict(sec=2.4, lens=100, fstop=22, move=closed), dict(sec=2.2, lens=100, fstop=22, move=filling), dict(sec=2.6, lens=85, fstop=22, move=opening),
         dict(sec=2.0, lens=100, fstop=32, move=raw), dict(sec=2.5, lens=100, fstop=32, move=glazing), dict(sec=3.0, lens=100, fstop=11, move=finished)]
rows = cam.cut_list(shots, L, L["streak"])
sc.render.use_persistent_data = True
sc.render.use_motion_blur = mode != "board"
sc.render.motion_blur_shutter = .5
only, k = [], 0
for s in shots:
    n = round(s["sec"] * 30)
    only += [k + max(1, round(n * q)) for q in (.08, .36, .64, .92)]
    k += n
print("RENDERED", cam.render_cuts(rows, out, 2 if mode == "draft" else 1, lane, lanes, only if mode == "board" else None), "of", len(rows))
