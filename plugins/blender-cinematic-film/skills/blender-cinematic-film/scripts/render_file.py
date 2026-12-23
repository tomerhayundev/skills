"""Render a .blend someone else made, the safe way: read it, say what you find, time one frame, then render.

blender -b --factory-startup <file.blend> --python-exit-code 1 --python render_file.py -- <out folder> [options]

  --audit            only read the file and print RENDER_AUDIT {...}; render nothing
  --frames F         all (the file's range, default for an animation), 1,40,90 or 30-60
  --still N          one frame N as a still
  --gpu              turn on the best GPU (a .blend never carries the machine's GPU choice)
  --go               after the timed test frame, render the whole job (without it: test frame and estimate only)
  --force            render even with problems (missing files, Workbench); never used without the user's yes

Keeps the file's own engine, samples, colour and size; only the output moves to <out folder> as a PNG sequence
(frames/0001.png ...), and the .blend on disk is never saved over. Prints RENDER_AUDIT, then RENDER_TEST with the
seconds per frame and the estimate for the whole job, then RENDER_DONE with checks of the first, middle and last
frames. Encode the frames afterwards: python encode.py <out>/frames --fps <the file's fps>.
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402

import bm  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if not argv or not bpy.data.filepath:
    sys.exit("usage: blender -b --factory-startup <file.blend> --python render_file.py -- <out folder> [--audit] "
             "[--frames all|1,40|30-60] [--still N] [--gpu] [--go]")
out = os.path.abspath(argv[0])
opts = argv[1:]


def opt(name):
    return opts[opts.index(name) + 1] if name in opts else None


sc = bpy.context.scene
still = opt("--still")
frames_arg = opt("--frames")
if still is not None:
    frames = [int(still)]
elif frames_arg and frames_arg != "all":
    if "-" in frames_arg:
        a, b = (int(x) for x in frames_arg.split("-"))
        frames = list(range(a, b + 1))
    else:
        frames = [int(x) for x in frames_arg.split(",")]
elif bm.is_animated():
    frames = list(range(sc.frame_start, sc.frame_end + 1, sc.frame_step))
else:  # Blender's default 1-250 range on a scene where nothing moves: it is a still
    frames = [sc.frame_current]

audit = bm.render_audit(animation=len(frames) > 1)
print("RENDER_AUDIT " + json.dumps(audit))
if "--audit" in opts:
    sys.exit(0)
blocking = [p for p in audit["problems"] if not p.startswith("output path")]  # the output always moves to <out>
if blocking and "--force" not in opts:
    print("RENDER_STOPPED " + json.dumps({"why": blocking, "next": "fix these (or tell the user and rerun with "
                                         "--force when they accept the result)"}))
    sys.exit(2)

device = bm.gpu() if "--gpu" in opts else (sc.cycles.device if sc.render.engine == "CYCLES" else "n/a")
os.makedirs(out, exist_ok=True)
fdir = os.path.join(out, "frames")
os.makedirs(fdir, exist_ok=True)
first, test = bm.time_frame(frames[0], out)
secs = first
if len(frames) > 1:  # the first frame pays for loading, shader builds and the scene upload; the second is the rate
    secs, _ = bm.time_frame(frames[1], out)
est = first + secs * (len(frames) - 1)
print("RENDER_TEST " + json.dumps({"device": device, "first_frame_s": first, "seconds_per_frame": secs,
                                   "frames": len(frames),
                                   "estimate_min": round(est / 60, 1), "test_frame": test,
                                   "check": bm.check(test)}))
if "--go" not in opts:
    sys.exit(0)

t = time.time()
paths = []
for f in frames:
    p = os.path.join(fdir, f"{f:04d}.png")
    bm.render_still(p, frame=f)
    paths.append(p)
picks = sorted({paths[0], paths[len(paths) // 2], paths[-1]})
print("RENDER_DONE " + json.dumps({"frames": len(paths), "minutes": round((time.time() - t) / 60, 2),
                                   "folder": fdir, "fps": round(sc.render.fps / sc.render.fps_base, 3),
                                   "checks": [bm.check(p) for p in picks]}))
