"""One way to send a scene to another machine to render: a second PC, a farm, a studio's render tool, or the user's own graphics card while you may only build here.

Pack it (no Blender needed):
  python job.py pack scene.py [--add file_or_folder ...] [--out scene.zip]      the script, what it needs beside it, and this skill's scripts
  python job.py unpack frames.zip folder                                        the pictures that came back, checked: how many, which numbers are missing, black or broken ones

The other machine unpacks the zip and runs:
  blender -b --factory-startup --python scene.py -- <output folder> stills 12,60,110 50 96
  blender -b --factory-startup --python scene.py -- <output folder> full 1-96 100 128
  blender -b --factory-startup --python scene.py -- <output folder> build                      builds and checks, draws nothing: run this one here, before you send
Frames count from 1 and frame 12 is written as 0012.png. 50 = per cent of the size, 96 = samples. More words may follow: ev=0.5 (stops), cpu, bracket, or your own (name or name=value).
bracket: every still three times, as it is, one stop up (number + 3000) and one stop down (+ 6000): how to meter a scene on a machine that is far away, in one trip instead of three.

In the scene, first lines:
  import os, sys; here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, "skill", "scripts"))
  import job; J = job.start()                          the folder, frames, size, samples; switches the graphics card on when J.render is called
last line:
  J.render(rows)                                       rows from cam.cut_list; or J.render(n=96) for one camera on frames 1 to 96; or J.render(draw=f, n=96): f(frame) sets everything itself
  J.render(rows, after=lambda path, n: finish.develop(path, look=L, seed=n))   L fixed for the whole film, or brightness jumps between two machines
An error on the way is written into the log and as 9999.png, so that a job never comes back empty without a word.
Scans and skies: ask for them by name (shade.scan, light.place_photo) and give the machine the list of names; J prints "ASSET ..." for each one it found."""
import os
import sys


class Job:
    def __init__(s, argv):
        a = argv[argv.index("--") + 1:] if "--" in argv else ["out", "build"]
        s.out, s.mode = os.path.abspath(a[0]), (a[1] if len(a) > 1 else "build")
        rest, s.words, nums = a[2:], {}, []
        s.want = []
        if s.mode != "build" and rest:
            for part in rest.pop(0).split(","):
                p, _, q = part.partition("-")
                s.want += range(int(p), int(q or p) + 1)
        for w in rest:
            if w.replace(".", "", 1).isdigit():
                nums.append(float(w))
            else:
                k, _, v = w.partition("=")
                s.words[k] = v or True
        s.percent = int(nums[0]) if nums else (100 if s.mode == "full" else 50)
        s.samples = int(nums[1]) if len(nums) > 1 else (128 if s.mode == "full" else 64)

    def word(s, name, default=None):
        """A word of your own from the command line: J.word("haze", 0.02) for haze=0.01."""
        v = s.words.get(name, default)
        try:
            return float(v) if isinstance(v, str) else v
        except ValueError:
            return v

    def path(s, n):
        return os.path.join(s.out, f"{n:04d}.png")

    def render(s, rows=None, n=None, draw=None, after=None):
        """Draws what was asked for. Frames that are there already are kept, so a job that was stopped goes on."""
        import bpy

        import bm
        sc = bpy.context.scene
        sc.render.resolution_percentage = s.percent
        if hasattr(sc, "cycles"):
            sc.cycles.samples = s.samples
        last = len(rows) if rows else (n or sc.frame_end)
        print("BUILT", len(sc.objects), "objects, film of", last, "frames, camera", bool(rows or sc.camera), flush=True)
        gone = [k for k in s.want if not 1 <= k <= last]
        if gone:
            print("NOT IN THE FILM:", gone, flush=True)
        if s.mode == "build":
            return 0
        print("DEVICE", "CPU" if "cpu" in s.words else bm.gpu(), flush=True)
        os.makedirs(s.out, exist_ok=True)
        base = sc.view_settings.exposure + float(s.word("ev", 0.0))
        stops = ((0, 0.0), (3000, 1.0), (6000, -1.0)) if "bracket" in s.words else ((0, 0.0),)
        done = 0
        for k in s.want:
            if k in gone:
                continue
            for add, up in stops:
                p = s.path(k + add)
                if os.path.exists(p):
                    continue
                sc.view_settings.exposure = base + up
                if draw:
                    draw(k)
                f = None if draw else k
                if rows:
                    sc.camera, f = rows[k - 1]
                bm.render_still(p, f)
                if after:
                    after(p, k)
                done += 1
                print("DONE", os.path.basename(p), flush=True)
        return done


def start(argv=None):
    """Reads the command line and makes sure an error is seen on the other side."""
    J = Job(argv or sys.argv)
    old = sys.excepthook

    def cry(kind, err, tb):
        import traceback
        print("".join(traceback.format_exception(kind, err, tb)), flush=True)
        try:
            import bpy
            os.makedirs(J.out, exist_ok=True)
            if J.mode != "build":
                im = bpy.data.images.new("error", 64, 64)
                im.filepath_raw, im.file_format = J.path(9999), "PNG"
                im.save()
        finally:
            old(kind, err, tb)
    sys.excepthook = cry
    return J


def pack(script, add=(), out=None):
    import zipfile
    script = os.path.abspath(script)
    here, skill = os.path.dirname(script), os.path.dirname(os.path.abspath(__file__))
    out = os.path.abspath(out or os.path.splitext(script)[0] + ".zip")
    n = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=1) as z:
        def put(p, name):
            nonlocal n
            z.write(p, name.replace(os.sep, "/"))
            n += 1
        put(script, os.path.basename(script))
        for a in add:
            a = os.path.abspath(a)
            if os.path.isdir(a):
                for d, _, fs in os.walk(a):
                    if "__pycache__" not in d:
                        for f in fs:
                            put(os.path.join(d, f), os.path.relpath(os.path.join(d, f), here))
            else:
                put(a, os.path.relpath(a, here))
        for d, _, fs in os.walk(skill):
            if "__pycache__" not in d and "examples" not in d:
                for f in fs:
                    if f.endswith(".py"):
                        put(os.path.join(d, f), os.path.join("skill", "scripts", os.path.relpath(os.path.join(d, f), skill)))
        away = [q for q in z.namelist() if q.startswith("..") or ":" in q]
    text = open(script, encoding="utf8").read()
    import re
    fixed = sorted(set(re.findall(r"""["'](?:[A-Za-z]:[/\\\\]|/home/|/Users/|/mnt/)[^"']{2,60}""", text)))
    print(out, f"{os.path.getsize(out) / 1e6:.1f} MB, {n} files")
    if away:
        print("MEND: these lie outside the script's folder and will not be found:", away[:5])
    if fixed:
        print("MEND: places of this computer in the script:", fixed[:5])
    names = sorted(set(re.findall(r"""(?:scan|place_photo|asset|sky_photo|hdri)\(\s*(?:["'][^"']*["']\s*,\s*)?["']([a-z][a-z0-9_]{3,40})["']""", text)))
    if names:
        print("library names seen in the script (check the list yourself):", ", ".join(names))
    return not (away or fixed)


def unpack(archive, folder):
    import zipfile
    import numpy as np
    from PIL import Image
    os.makedirs(folder, exist_ok=True)
    got = []
    with zipfile.ZipFile(archive) as z:
        for q in z.namelist():
            b = os.path.basename(q)
            if b.lower().endswith(".png") and b[:-4].isdigit():
                with open(os.path.join(folder, b), "wb") as f:
                    f.write(z.read(q))
                got.append(int(b[:-4]))
    got.sort()
    bad = []
    for k in got:
        try:
            a = np.asarray(Image.open(os.path.join(folder, f"{k:04d}.png")).convert("L").resize((64, 64)))
            if a.max() < 6 or np.ptp(a) < 2:
                bad.append(k)
        except OSError:
            bad.append(k)
    film = [k for k in got if k < 3000]
    miss = sorted(set(range(film[0], film[-1] + 1)) - set(film)) if film else []
    print(f"{len(got)} pictures", f"{got[0]} to {got[-1]}" if got else "", "| an error came back (9999): read the log" if 9999 in got else "")
    print("no picture between:", (miss[:12] + ["..."] if len(miss) > 12 else miss) or "none", "| empty or broken:", bad or "none")
    return got, miss, bad


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["pack"]:
        out = a[a.index("--out") + 1] if "--out" in a else None
        more = []
        if "--add" in a:
            for q in a[a.index("--add") + 1:]:
                if q.startswith("--"):
                    break
                more.append(q)
        sys.exit(0 if pack(a[1], more, out) else 1)
    if a[:1] == ["unpack"]:
        g, m, b = unpack(a[1], a[2])
        sys.exit(1 if b or 9999 in g or not g else 0)
    print(__doc__)
