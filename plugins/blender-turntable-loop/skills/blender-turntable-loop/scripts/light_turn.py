"""Turn the light inside one shot: from a studio pass to the real place's pass, with no cut.

python light_turn.py <cold_folder> <warm_folder> <new_out_folder> <first> <last> [--start 1.75] [--take 0.75] [--angle 25] [--fps 30]

cold: the whole film's frames (0001.png ...). warm: the same shot (frames first..last), same camera and frames, in the place's light.
The change starts --start seconds into the shot, takes --take seconds and travels across the picture along --angle (0 = to the right).
Frames before it are cold, frames after it are warm, everything outside first..last is copied from cold. The out folder must not exist.
"""
import argparse, math, os, shutil
import numpy as np
from PIL import Image

p = argparse.ArgumentParser(); [p.add_argument(a) for a in ("cold", "warm", "out")]; [p.add_argument(a, type=int) for a in ("first", "last")]
for a, d in (("--start", 1.75), ("--take", .75), ("--angle", 25.), ("--fps", 30.)): p.add_argument(a, type=float, default=d)
o = p.parse_args(); name = lambda i: f"{i:04d}.png"; begin = o.first + o.start*o.fps
if os.path.exists(o.out): raise SystemExit(f"{o.out} exists: give a new folder")
missing = [i for i in range(o.first, o.last + 1) if i > begin and not os.path.exists(os.path.join(o.warm, name(i)))]
if missing: raise SystemExit(f"warm frames missing: {missing[0]}..{missing[-1]} ({len(missing)})")
lin = lambda x: np.where(x <= .04045, x/12.92, ((x + .055)/1.055)**2.4)
enc = lambda x: np.where(x <= .0031308, x*12.92, 1.055*np.maximum(x, 1e-9)**(1/2.4) - .055)
read = lambda f, i: Image.open(os.path.join(f, name(i))).convert("RGB"); arr = lambda im: lin(np.asarray(im, np.float32)/255)
shutil.copytree(o.cold, o.out, ignore=lambda d, fs: [f for f in fs if not f.endswith(".png")]); n = 0; an = math.radians(o.angle)
for i in range(o.first, o.last + 1):
    T = (i - begin)/(o.take*o.fps)
    if T <= 0: continue
    im = read(o.warm, i)
    if T < 1:
        a, b = arr(read(o.cold, i)), arr(im); h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w]
        g = (x/w - .5)*math.cos(an) + (y/h - .5)*math.sin(an); g = (g - g.min())/(g.max() - g.min())
        q = np.clip(T*1.9 - g*.9, 0, 1); q = (q*q*(3 - 2*q))[..., None]
        im = Image.fromarray((np.clip(enc(a*(1 - q) + b*q), 0, 1)*255 + .5).astype(np.uint8)); n += 1
    im.save(os.path.join(o.out, name(i)))
print(o.out, "turned over", n, "frames")
