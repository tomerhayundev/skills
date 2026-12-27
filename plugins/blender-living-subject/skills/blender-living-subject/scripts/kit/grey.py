"""kit.grey: look at a movement in grey, with no renderer and no graphics card (numpy; Pillow for pictures, ffmpeg for the clip).
Judge the movement here, before skin, fur, material or light exist. A frame takes about half a second to two seconds, by the number of points and the size: look at chosen frames first (every sixth), and
draw the whole clip in pieces with film(). shadows=False and half the size for the many tries, all of it for the last look.

    parts = {"arm": grey.tube((0,0,0), (0,0,.3), .04, .03), "ball": grey.ball(.1), "van": grey.box((1.8,.8,.7)), "body": grey.mesh(v, t)}
    look = grey.Look(eye=(2,-3,1.2), aim=(0,0,.5), lens=50, size=(540, 675), ground=0.)        # z up; ground may be a function (x, y) -> height
    for i in range(n): frames.append(look([grey.place(parts["arm"], R[i], p[i]), ...], marks=[...]))
    grey.clip(frames, "out/walk.mp4", 24); grey.strip(frames, "out/walk.jpg", every=2, cols=8)
"""
import subprocess
import numpy as np


# ------------------------------------------------------------------------------------------------ shapes: points with normals

def mesh(v, t, step=None, tone=.75, both=False):
    """Any mesh as points. step: the distance between points, None = about 120 along the longest side. both: seen from either side (cloth, leaves, paper)."""
    v, t = np.asarray(v, float), np.asarray(t, int)
    if t.shape[1] == 4:
        t = np.r_[t[:, :3], t[:, [0, 2, 3]]]
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    n = np.cross(b - a, c - a)
    A = np.linalg.norm(n, axis=1)
    n = n / np.maximum(A, 1e-12)[:, None]
    step = step or np.ptp(v, 0).max() / 120
    k = np.maximum(1, np.ceil(A / 2 / step ** 2 * 1.6)).astype(int)
    i = np.repeat(np.arange(len(t)), k)
    j = np.arange(len(i)) - np.repeat(np.cumsum(k) - k, k)                                # evenly spread in each face (a sequence, not chance): chance leaves holes
    r = np.stack([(.5 + (j + 1) * .7548776662), (.5 + (j + 1) * .5698402910)], 1) % 1.
    r[k[i] == 1] = 1 / 3
    f = r.sum(1) > 1
    r[f] = 1 - r[f]
    X = a[i] + r[:, :1] * (b - a)[i] + r[:, 1:] * (c - a)[i], n[i], np.full(len(i), tone)
    return X if not both else (np.r_[X[0], X[0]], np.r_[X[1], -X[1]], np.r_[X[2], X[2]])


def ball(r, at=(0, 0, 0), n=1800, tone=.75):
    k = np.arange(n) + .5
    z, a = 1 - 2 * k / n, np.pi * (1 + 5 ** .5) * k
    q = np.c_[np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z]
    r = np.asarray(r, float) * np.ones(3)
    m = q / r
    return q * r + at, m / np.linalg.norm(m, axis=1, keepdims=True), np.full(n, tone)


def tube(a, b, ra, rb=None, n=2200, tone=.75, caps=True):
    """A limb, a wheel, a pipe: from a to b, thick ra at a and rb at b, round ends (caps=False: flat, for wheels and tins; caps=None: open at both ends, see hollow). ra unlike rb is a cone: a shade, a funnel, a spout."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    rb = ra if rb is None else rb
    d = b - a
    L = np.linalg.norm(d)
    d = d / L
    e = np.cross(d, [1., 0, 0] if abs(d[0]) < .8 else [0, 1., 0])
    e /= np.linalg.norm(e)
    f = np.cross(d, e)
    k = np.arange(n) + .5
    w = np.pi * (1 + 5 ** .5) * k
    side = np.cos(w)[:, None] * e + np.sin(w)[:, None] * f
    u = k / n
    P, N = [a + d * (u * L)[:, None] + side * (ra + (rb - ra) * u)[:, None]], [side]
    if caps:
        for c, r, s in ((a, ra, -1), (b, rb, 1)):
            q, m, _ = ball(r, n=max(200, int(n * r / L / 2)))
            up = m @ (d * s) > 0
            P.append(q[up] + c), N.append(m[up])
    elif caps is not None:
        for c, r, s in ((a, ra, -1), (b, rb, 1)):
            m = max(200, int(n * r / L / 2))
            q = r * np.sqrt((np.arange(m) + .5) / m)
            w = np.pi * (1 + 5 ** .5) * np.arange(m)
            P.append(c + q[:, None] * (np.cos(w)[:, None] * e + np.sin(w)[:, None] * f)), N.append(np.repeat((d * s)[None], m, 0))
    P, N = np.concatenate(P), np.concatenate(N)
    return P, N, np.full(len(P), tone)


def box(size, at=(0, 0, 0), step=None, tone=.75):
    h = np.asarray(size, float) / 2
    v = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]) * h + at
    q = np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])
    return mesh(v, q, step or max(size) / 70, tone)


def place(shape, R=None, p=(0, 0, 0), tone=None):
    """The shape turned by R (3 x 3) and moved to p."""
    q, n, c = shape
    if R is not None:
        q, n = q @ np.asarray(R).T, n @ np.asarray(R).T
    return q + np.asarray(p, float), n, c if tone is None else np.full(len(q), tone)


def join(*shapes):
    return tuple(np.concatenate(k) for k in zip(*shapes))


def hollow(shape, inside=.35):
    """Something one can look into (a lamp shade, a bin, a sleeve, a flag): surfaces are drawn from outside only, so this adds the inner side, in its own tone."""
    P, N, C = shape
    return join(shape, (P - N * _gap(P) * .3, -N, np.full(len(P), inside)))


def limb(shape, a, b, side=None):
    """A shape built along z from 0 to its own length, laid from a to b (and stretched to fit)."""
    q, n, c = shape
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    L = np.linalg.norm(d)
    z = d / max(L, 1e-9)
    s = np.asarray(side if side is not None else ([1., 0, 0] if abs(z[0]) < .8 else [0, 1., 0]), float)
    x = s - z * (s @ z)
    x /= np.linalg.norm(x)
    R = np.stack([x, np.cross(z, x), z], 1)
    top = q[:, 2].max()
    return (q * [1, 1, L / top]) @ R.T + a, n @ R.T, c


# ------------------------------------------------------------------------------------------------ the picture

_known = {}


def hose(points, r, r2=None, tone=.75, n=2600):
    """A thing that bends anywhere: a trunk, a tail, a neck, a tentacle, a cable, a rope. points (m, 3) along its middle (act.muscle, move.chain), r at the root and r2 at the end, or one thickness for each point."""
    p = np.asarray(points, float)
    m = len(p)
    r = np.linspace(r, r if r2 is None else r2, m) if np.ndim(r) == 0 else np.asarray(r, float)
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-12
    e = np.zeros_like(p)
    q = np.cross(d[0], [1., 0, 0] if abs(d[0, 0]) < .8 else [0, 1., 0])
    for i in range(m):                                                                 # one side carried along the bend: no twist, no seam
        q = q - d[i] * (q @ d[i])
        q = e[i] = q / np.linalg.norm(q)
    f = np.cross(d, e)
    k = np.arange(n) + .5
    u, w = k / n * (m - 1), np.pi * (1 + 5 ** .5) * k
    i = np.minimum(u.astype(int), m - 2)
    a = (u - i)[:, None]
    mix = lambda x: x[i] * (1 - a) + x[i + 1] * a
    side = np.cos(w)[:, None] * mix(e) + np.sin(w)[:, None] * mix(f)
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    P = mix(p) + side * mix(r[:, None])
    return join((P, side, np.full(n, tone)), ball(r[-1], p[-1], max(120, int(n * .08)), tone), ball(r[0], p[0], max(120, int(n * .08)), tone))


def water(centre, size, t=0., hits=(), tone=.22, step=None, speed=.35):
    """Flat water for a preview, with the rings that show where and when it was touched. centre (x, y, z), size: radius, or (half x, half y). hits: [(second, (x, y), strength .2 to 1)]: whatever goes in, comes out, drips or stirs (a thing that stays in: one every .4 to .7 s, uneven).
    A ring runs out at about .35 m/s (speed, in your units), gets flatter and is gone after a second and a half. For how water looks and pours: experts of the look."""
    a, b = (size, size) if np.ndim(size) == 0 else size
    step = step or max(a, b) / 110
    X, Y = np.meshgrid(np.arange(-a, a + step, step), np.arange(-b, b + step, step))
    X, Y = X.ravel(), Y.ravel()
    k = (X / a) ** 2 + (Y / b) ** 2 < 1
    X, Y = X[k] + centre[0], Y[k] + centre[1]
    sx, sy, light = 0 * X, 0 * X, 0 * X
    for at, (x, y), much in hits:
        age = t - at
        if not 0 <= age < 1.6:
            continue
        d = np.hypot(X - x, Y - y) + 1e-9
        for j in range(3):                                                             # a front and two that follow it, each weaker
            z = (d - speed * (age - .16 * j)) / (.10 * speed + step)
            if age > .16 * j:
                q = much * .6 ** j * (1 - age / 1.6) ** 1.5 * np.exp(-z * z)
                sx, sy, light = sx - q * z * (X - x) / d, sy - q * z * (Y - y) / d, light + q
    N = np.stack([sx * .8, sy * .8, 0 * X + 1], 1)
    return np.stack([X, Y, 0 * X + centre[2]], 1), N / np.linalg.norm(N, axis=1, keepdims=True), tone * (1 + 1.8 * np.clip(light, 0, 1))


def coated(v, t, roots, ends, colour=None, near=14):
    """A bald body is not what the viewer will see: fur, feathers, wool, leaves or thick cloth hide its neck, shoulders and hips, and a bald draft of a furred animal looks like a small person. Moves the body's points out to where the coat ends, for drafts of MOVEMENT and MASS.
    v, t: the skin, at rest. roots, ends (m, 3): where hairs grow and about two thirds along them (the tips are thin and let light through); a few thousand are enough. colour (m, 3): their colour, linear or not.
    Returns (offset (n, 3), tone (n,) or None): add the offset at rest, before the body is moved; the dark and pale parts of the coat matter to a shape as much as the shape itself. Needs scipy."""
    from scipy.spatial import cKDTree
    v, roots, ends = (np.asarray(q, float) for q in (v, roots, ends))
    d, i = cKDTree(roots).query(v, k=near)
    gap = np.median(d[:, 0]) + 1e-9
    w = np.exp(-(d / (d[:, :1] * .5 + gap * 4)) ** 2) * (d < d[:, :1] + gap * 12)
    bare = np.clip(1.6 - d[:, 0] / (gap * 6), 0, 1)                                      # no hair here: a face, a palm
    w /= np.maximum(w.sum(1, keepdims=True), 1e-9)
    off = ((ends - roots)[i] * w[..., None]).sum(1) * bare[:, None]
    e = np.r_[t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]
    n = np.bincount(e.ravel(), minlength=len(v)).clip(1)
    for _ in range(12):                                                                   # neighbours lie together, as a coat does
        off = .4 * off + .6 * np.stack([np.bincount(e[:, 0], off[e[:, 1], k], len(v)) + np.bincount(e[:, 1], off[e[:, 0], k], len(v)) for k in range(3)], 1) / n[:, None]
    if colour is None:
        return off, None
    c = np.asarray(colour, float) @ (.2126, .7152, .0722)
    return off, .28 + .55 * np.clip((c[i] * w).sum(1) / max(np.percentile(c, 95), 1e-9), 0, 1) ** .6 * bare + (1 - bare) * .4


def bones(places, links, thick=.012, far=(), centre=None, floor=0.):
    """The bare skeleton of one frame, to judge movement before there is a body: places {joint: (x, y, z)}, links [(joint, joint)], thick in your units.
    far: joints of the side away from the lens, drawn darker, so left and right are never mixed up. centre: the centre of mass; drawn as a ball, with its foot on the floor under it."""
    out = []
    for a, b in links:
        p, q = np.asarray(places[a], float), np.asarray(places[b], float)
        L = np.linalg.norm(q - p)
        tone = .38 if a in far or b in far else .8
        if L > 1e-9:
            out.append(tube(p, q, thick * .55, thick * .3, n=420, tone=tone))
        out.append(ball(thick, p, 160, tone))
    if centre is not None:
        c = np.asarray(centre, float)
        out += [ball(thick * 2, c, 500, 1.2), tube((c[0], c[1], floor), (c[0], c[1], floor + thick * .5), thick * 2.4, n=500, tone=.05, caps=False)]
    return join(*out)


def _gap(p):
    """About how far a point is from its neighbours."""
    if len(p) < 50:
        return 0.
    k = (len(p), round(float(np.log(np.ptp(p, 0).max() + 1e-9)) * 4))
    if k not in _known:
        i = np.linspace(0, len(p) - 1, 24).astype(int)
        d = np.partition(((p[i][:, None] - p[None]) ** 2).sum(2), 4, 1)[:, 4]
        _known[k] = float(np.sqrt(np.median(d))) * 1.4
    return _known[k]


class Look:
    def __init__(s, eye, aim, lens=50, size=(540, 675), ground=None, light=(-.5, -.6, .9), back=.86, shadows=True):
        """lens in mm as Blender counts it: 36 mm along the LONGER side of the picture, so the same number gives the same frame there. eye and aim may change from frame to frame: set look.eye, look.aim. shadows=False: only the turn of each surface, for the shape alone."""
        s.shadows = shadows
        s.eye, s.aim, s.lens, s.size, s.ground, s.back = np.asarray(eye, float), np.asarray(aim, float), lens, size, ground, back
        s.light = np.asarray(light, float) / np.linalg.norm(light)

    def axes(s):
        f = s.aim - s.eye
        f = f / np.linalg.norm(f)
        r = np.cross(f, [0, 0, 1.])
        r /= np.linalg.norm(r)
        return r, np.cross(r, f), f

    def project(s, p):
        r, u, f = s.axes()
        q = np.asarray(p, float) - s.eye
        z = q @ f
        k = s.lens / 36 * max(s.size) / np.maximum(z, 1e-6)
        return s.size[0] / 2 + (q @ r) * k, s.size[1] / 2 - (q @ u) * k, z

    def _shade(s, P, gap):
        """Who stands in whose light: the scene seen from the lamp, in cells. On floors, slopes, rocks, stairs, heaps, and of one limb on another."""
        a = np.cross(s.light, [0, 0, 1.] if abs(s.light[2]) < .95 else [1., 0, 0])
        a /= np.linalg.norm(a)
        b = np.cross(s.light, a)
        U, h = np.c_[P @ a, P @ b], P @ s.light
        low, high = U.min(0), U.max(0)
        cell = max(float((high - low).max()) / 700, float(np.percentile(gap, 90)) * .75, 1e-9)
        n = ((high - low) / cell).astype(int) + 5
        top = np.full(n[0] * n[1], -np.inf)
        i = ((U - low) / cell).astype(int) + 2
        np.maximum.at(top, i[:, 0] * n[1] + i[:, 1], h)
        top = top.reshape(n)
        top = np.maximum.reduce([np.roll(top, (p, q), (0, 1)) for p in (-1, 0, 1) for q in (-1, 0, 1)])

        def dark(X, normal):
            v = (np.c_[X @ a, X @ b] - low) / cell + 2
            c = np.full(len(X), .5) if normal is None else np.clip(normal @ s.light, .08, 1)
            up = X @ s.light + cell * (3 + 3 * np.sqrt(1 - c * c) / c)                    # a face that the light only grazes would shade itself
            out = np.zeros(len(X))
            for d in ((-.9, -.4), (.4, -.9), (.9, .4), (-.4, .9)) if s.shadows else ():                  # four looks at the lamp: a soft edge
                j = np.floor(v + d).astype(int)
                ok = (j >= 0).all(1) & (j[:, 0] < n[0]) & (j[:, 1] < n[1])
                out[ok] += .25 * (top[j[ok, 0], j[ok, 1]] > up[ok])
            return out if normal is None else out * (normal @ s.light > 0)
        return dark

    def __call__(s, shapes, marks=(), text=None):
        """marks: (path of points, tone) drawn as lines on top, for a hand's or a foot's way."""
        from PIL import Image, ImageDraw
        W, H = s.size
        r, u, f = s.axes()
        img = np.full(W * H, s.back)
        dep = np.full(W * H, np.inf)
        P, N, C = join(*shapes)
        dark = s._shade(P, np.concatenate([np.full(len(q[0]), _gap(q[0])) for q in shapes]))
        if s.ground is not None:
            g = s.ground if callable(s.ground) else (lambda x, y: np.full(np.shape(x), float(s.ground)))
            X, Y = np.meshgrid(np.arange(W) + .5, np.arange(H) + .5)
            d = f + r * ((X.ravel() - W / 2) / (s.lens / 36 * max(W, H)))[:, None] - u * ((Y.ravel() - H / 2) / (s.lens / 36 * max(W, H)))[:, None]
            m = d[:, 2] < -1e-3
            z = np.full(len(d), np.inf)
            z[m] = (g(np.zeros(m.sum()), np.zeros(m.sum())) - s.eye[2]) / d[m, 2]
            for _ in range(4 if callable(s.ground) else 0):
                z[m] = (g(s.eye[0] + d[m, 0] * z[m], s.eye[1] + d[m, 1] * z[m]) - s.eye[2]) / d[m, 2]
            far = np.linalg.norm(s.aim - s.eye) * 6
            m &= (z > 0) & (z < far)
            x, y = s.eye[0] + d[m, 0] * z[m], s.eye[1] + d[m, 1] * z[m]
            c = 10 ** np.floor(np.log10(np.linalg.norm(s.aim - s.eye) / 2))
            t = .66 + .05 * ((np.floor(x / c) + np.floor(y / c)) % 2)
            sh = dark(np.c_[x, y, g(x, y)], None)
            img[m] = t * (1 - .38 * sh) * (1 - z[m] / far) + s.back * z[m] / far
            dep[m] = z[m]
        x, y, z = s.project(P)
        see = np.minimum(N @ s.light, 1 - 1.25 * dark(P, N))                                      # what stands in the light of something else turns away from it, as it were
        tone = C * (.42 + .58 * np.clip(.5 + .5 * see, 0, 1) ** 1.5) * (.72 + .28 * np.clip(-(N @ f), 0, 1))
        front = (np.einsum("ij,ij->i", N, P - s.eye) < 0) & (z > 0)
        near = np.concatenate([np.full(len(q[0]), _gap(q[0])) for q in shapes]) * s.lens / 36 * max(W, H) / np.maximum(z, 1e-6)      # how far apart the points lie, in pixels: no holes
        x, y, z, tone, near = x[front], y[front], z[front], tone[front], near[front]
        o = np.argsort(-z)
        x, y, z, tone, near = x[o], y[o], z[o], tone[o], near[o]
        for few, top in ((near <= 9, 9), (near > 9, 41)):                                       # a wall drawn with few points: large patches for those alone
            if not few.any():
                continue
            x_, y_, z_, t_, r_ = x[few], y[few], z[few], tone[few], near[few] * (1 if top == 9 else 1.3)
            size = int(np.clip(np.ceil(r_.max(initial=1)), 2, top))
            for i in range(size):
                for j in range(size):
                    m = max(abs(i - size / 2), abs(j - size / 2)) <= np.maximum(r_, 2) / 2 + .5
                    if not m.any():
                        continue
                    a, b = (x_[m] + i - size / 2).astype(int), (y_[m] + j - size / 2).astype(int)
                    k = (a >= 0) & (a < W) & (b >= 0) & (b < H)
                    q = b[k] * W + a[k]
                    zb, tb = np.full(W * H, np.inf), np.zeros(W * H)
                    zb[q], tb[q] = z_[m][k], t_[m][k]
                    w = zb < dep - 1e-9
                    img[w], dep[w] = tb[w], zb[w]
        s.depth = dep.reshape(H, W)                                                    # metres in front of the lens: blaze.over() puts fire and smoke between things with it
        im = Image.fromarray((np.clip(img, 0, 1).reshape(H, W) ** .9 * 255).astype(np.uint8))
        if marks or text:
            im = im.convert("RGB")
            d = ImageDraw.Draw(im)
            for path, c in marks:
                a, b, _ = s.project(path)
                d.line(list(zip(a.tolist(), b.tolist())), fill=c, width=2)
            if text:
                d.text((8, 6), str(text), fill=(20, 20, 20))
        return im


# ------------------------------------------------------------------------------------------------ out

def _pics(frames):
    from PIL import Image
    return [Image.fromarray(np.asarray(f)) if isinstance(f, np.ndarray) else f for f in frames]


def clip(frames, out, fps=24):
    frames = _pics(frames)
    w, h = (k // 2 * 2 for k in frames[0].size)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
                          "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", out], stdin=subprocess.PIPE)
    for f in frames:
        p.stdin.write(f.convert("RGB").crop((0, 0, w, h)).tobytes())
    p.stdin.close()
    if p.wait():
        raise RuntimeError("ffmpeg could not write " + out)
    return out


def strip(frames, out, every=2, cols=8, width=240, first=0, last=None, crop=None):
    """Frames side by side with their numbers. crop: (left, top, right, bottom) in pixels, or a list with one for every frame (follow what is small: joints and feet must be large enough to judge). every=1 for a throw, a step, a catch; 2 for the rest. No more than about 40 in one picture, or nobody looks."""
    frames = _pics(frames)
    from PIL import Image, ImageDraw
    k = list(range(first, len(frames) if last is None else last, every))
    cut = (lambda i: None) if crop is None else (lambda i: tuple(int(v) for v in (crop if np.ndim(crop) == 1 else crop[i])))
    q = cut(k[0]) or (0, 0) + frames[0].size
    h = int(width * (q[3] - q[1]) / (q[2] - q[0]))
    im = Image.new("RGB", (cols * width, -(-len(k) // cols) * h))
    d = ImageDraw.Draw(im)
    for n, i in enumerate(k):
        im.paste(frames[i].convert("RGB").crop(cut(i) or (0, 0) + frames[i].size).resize((width, h), Image.LANCZOS), (n % cols * width, n // cols * h))
        d.text((n % cols * width + 5, n // cols * h + 4), str(i), fill=(200, 40, 20))
    im.save(out, quality=90)
    return out


def film(draw, n, folder, out, fps=24, secs=50, fresh=False):
    """The whole clip in pieces, for a machine or a tool that gives a command only a minute. draw(i) returns the picture of frame i. Pictures are kept in 'folder' and what is there is not drawn again;
    after 'secs' it stops and says how many are left: call it again. When all are there it writes the clip and returns the frames. fresh=True after ANY change of the movement, or old pictures stay in the film."""
    import os
    import time
    from PIL import Image
    os.makedirs(folder, exist_ok=True)
    name, t0 = lambda i: os.path.join(folder, f"{i:05d}.png"), time.time()
    if fresh:
        for f in os.listdir(folder):
            if f[:5].isdigit() and f.endswith(".png"):
                os.remove(os.path.join(folder, f))
    todo = [i for i in range(n) if not os.path.exists(name(i))]
    for k, i in enumerate(todo):
        if k and time.time() - t0 > secs:
            print(f"grey.film: {len(todo) - k} of {n} frames left, about {(time.time() - t0) / k * (len(todo) - k):.0f} s. Call it again.")
            return None
        im = _pics([draw(i)])[0]
        im.save(name(i) + ".part", "PNG")
        os.replace(name(i) + ".part", name(i))
    frames = [Image.open(name(i)).convert("RGB") for i in range(n)]
    clip(frames, out, fps)
    print(f"grey.film: {n} frames, {out}")
    return frames


def limb_seen(look, a, b, eye=None, aim=None):
    """A limb as the picture shows it, frame by frame: (degrees below level, length in pixels, how far its end goes a frame). a, b: (frames, 3), shoulder and hand. Two takes that differ little in space can differ much here: lay the rows beside each other."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    out = []
    for i in range(len(a)):
        if eye is not None:
            look.eye = np.asarray(eye[i], float)
        if aim is not None:
            look.aim = np.asarray(aim[i], float)
        x, y, _ = look.project(np.stack([a[i], b[i]]))
        out.append((x[1] - x[0], y[1] - y[0], x[1], y[1]))
    o = np.array(out)
    return np.degrees(np.arctan2(o[:, 1], o[:, 0])), np.hypot(o[:, 0], o[:, 1]), np.r_[0, np.linalg.norm(np.diff(o[:, 2:], axis=0), axis=1)]


def at_lens(look, limbs, fps, least=.5, most=.12, eye=None, say=True):
    """Which limb points at the lens, and for how long. limbs: {name: (start, end)}, each (frames, 3), shoulder and hand or hip and foot, for the frames of ONE act. The picture shows only a share of a limb that points at the camera, and an act done
    along the line of sight is a pause to the viewer. least: the share of its length that must be seen, most: seconds it may be under that. eye: (frames, 3) if the camera moves."""
    ok = True
    for k, (a, b) in limbs.items():
        a, b = np.asarray(a, float), np.asarray(b, float)
        e = np.broadcast_to(np.asarray(look.eye if eye is None else eye, float), a.shape)
        d, v = b - a, .5 * (a + b) - e
        seen = np.linalg.norm(np.cross(d, v), axis=1) / np.maximum(np.linalg.norm(d, axis=1) * np.linalg.norm(v, axis=1), 1e-9)
        run = best = end = 0
        for i, s in enumerate(seen):
            run = run + 1 if s < least else 0
            if run > best:
                best, end = run, i
        bad = best / fps > most
        ok &= not bad
        if say:
            print(f"  {k:16s} least seen {100 * seen.min():3.0f} % of its length" + (f", {'MEND ' if bad else ''}under {100 * least:.0f} % for {best / fps:.2f} s, frames {end - best + 1} to {end}" if best else ""))
    if say:
        print("grey.at_lens:", "PASS" if ok else "FAIL")
    return ok


def framed(look, places, fps, must=(), edge=.03, eye=None, aim=None, lens=None, say=True):
    """What the picture loses: who leaves the frame, and when. places: {name: (frames, 3) or (frames, k, 3)}, a few points on the outside of each part (both ends of a limb, the rim of a shade), and the
    thing that is looked at. must: names that have to be in the picture whenever they matter; the others are only told. eye, aim: (frames, 3) if the camera moves, lens: (frames,) if it zooms. edge: how near the border is too near.
    A hand that is cut off, or a look at something nobody can see, passes every check of the movement."""
    ok, W, H = True, *look.size
    for k, p in places.items():
        p = np.asarray(p, float)
        p = p[:, None] if p.ndim == 2 else p
        m = np.zeros(len(p))
        for i in range(len(p)):
            if eye is not None:
                look.eye = np.asarray(eye[i], float)
            if aim is not None:
                look.aim = np.asarray(aim[i], float)
            if lens is not None:
                look.lens = float(lens[i])
            x, y, z = look.project(p[i])
            m[i] = np.where(z > 0, np.minimum(np.minimum(x, W - x) / W, np.minimum(y, H - y) / H), -1).min()
        out, a = [], None
        for i in range(len(m) + 1):
            bad = i < len(m) and m[i] < (0 if k not in must else edge)
            if bad and a is None:
                a = i
            if not bad and a is not None:
                out.append((a, i - 1))
                a = None
        ok &= not (out and k in must)
        if say:
            print(f"  {k:16s} " + ("in the picture, never nearer to its border than %d %%" % (100 * m.min()) if not out else ("MEND " if k in must else "")
                  + "at or over the border in frames " + ", ".join(f"{a} to {b} ({(b - a + 1) / fps:.1f} s)" for a, b in out)))
    if say:
        print("grey.framed:", "PASS" if ok else "FAIL")
    return ok


def outline(frames, fps, empty=None, alike=.94, long=1.2, crop=None, say=True):
    """Black out the frames: where does the figure keep one and the same outline? frames as they come from Look (small ones will do); empty: the same Look with nothing in it (default: what most frames agree on).
    Compares each outline with the next ones by the share they have in common, a thirtieth of the figure's height left or right forgiven. A stretch longer than 'long' with more than 'alike' in common reads as standing and waiting, whatever the joints do in it:
    turn the body, change the seat, or shorten it. Returns [(first, last)]. For who is meant to lie in wait: name the stretch and leave it."""
    F = np.stack([np.asarray(f.convert("L").crop(crop) if crop else f.convert("L"), np.int16)[::2, ::2] for f in _pics(frames)])
    back = np.median(F, 0) if empty is None else np.asarray(_pics([empty])[0].convert("L").crop(crop) if crop else _pics([empty])[0].convert("L"), np.int16)[::2, ::2]
    M = np.abs(F - back) > 14
    tall = np.median([np.ptp(np.nonzero(m.any(1))[0]) if m.any() else 0 for m in M])
    W = M.copy()
    for _ in range(max(1, round(tall / 30))):
        W = W | np.roll(W, 1, 1) | np.roll(W, -1, 1) | np.roll(W, 1, 2) | np.roll(W, -1, 2)
    M, W = M.reshape(len(F), -1), W.reshape(len(F), -1)
    same = lambda i, j: 1 - ((M[i] & ~W[j]).sum() / max(M[i].sum(), 1) + (M[j] & ~W[i]).sum() / max(M[j].sum(), 1)) / 2
    out, a = [], 0
    while a < len(M) - 1:
        b = a
        while b + 1 < len(M) and same(a, b + 1) > alike:
            b += 1
        if b - a > long * fps:
            out.append((a, b))
            a = b
        a += 1
    if say:
        print("grey.outline:", "PASS" if not out else "LOOK, one outline in frames " + ", ".join(f"{a} to {b} ({(b - a) / fps:.1f} s)" for a, b in out))
    return out


def _sheet(rows, out, names, wide):
    from PIL import Image, ImageDraw
    w, h = rows[0][0].size
    k = wide / w
    im = Image.new("RGB", (wide * max(map(len, rows)), int(h * k) * len(rows)), (255, 255, 255))
    d = ImageDraw.Draw(im)
    for j, row in enumerate(rows):
        for i, q in enumerate(row):
            im.paste(q.convert("RGB").resize((wide, int(h * k)), Image.LANCZOS), (i * wide, j * int(h * k)))
        d.text((5, j * int(h * k) + 4), str(names[j]), fill=(200, 40, 20))
    im.save(out, quality=90)
    return out


def _from(aim, far, angle, high):
    a, e = np.radians(angle), np.radians(high)
    return np.asarray(aim, float) + far * np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)])


def turned(poses, out=None, every=30, high=8., lens=70, size=(300, 300), wide=150, ground=None):
    """The body from all round, one row for each pose: {"rest": [shapes], "deepest crouch": [shapes], ...}. Give it the HARD poses, not only the resting one: a coat that cuts a raised thigh, an eye that shows as a sliver, a limb gone flat are seen from one side
    only, and front, side and three-quarter miss them. every: degrees between two pictures (30 to look over, 10 when something small is in doubt). out: a picture to write. Returns the rows of pictures."""
    rows = []
    for shapes in poses.values():
        P = join(*shapes)[0]
        aim = (P.min(0) + P.max(0)) / 2
        far = np.linalg.norm(P - aim, axis=1).max() * 2.15 * lens / 36
        look = Look(_from(aim, far, 0, high), aim, lens, size, ground, shadows=False)
        row = []
        for a in np.arange(0, 360, every):
            look.eye = _from(aim, far, a, high)
            row.append(look(shapes))
        rows.append(row)
    if out:
        _sheet(rows, out, list(poses), wide)
    return rows


def apart(parts, covers, out=None, angles=(0, 45, 90, 180), high=8., lens=70, size=(300, 300), wide=220):
    """What the finished picture hides: {name: shape}, covers = names of what lies over something else (hair, clothes, a lid, a housing, a label). Rows: all of it; all without the covers; then each cover alone. A part nobody has seen bare counts as unchecked:
    holes, gaps and loose pieces sit under covers and come out when something moves. All rows share one camera. Returns {row: pictures}."""
    miss = [c for c in covers if c not in parts]
    if miss:
        raise ValueError(f"apart: no part called {miss}; there are {list(parts)}")
    P = join(*parts.values())[0]
    aim = (P.min(0) + P.max(0)) / 2
    far = np.linalg.norm(P - aim, axis=1).max() * 2.15 * lens / 36
    look = Look(_from(aim, far, 0, high), aim, lens, size, shadows=False)
    sets = {"all": list(parts), "covers off": [k for k in parts if k not in covers], **{f"only {c}": [c] for c in covers}}
    rows = {}
    for name, keep in sets.items():
        rows[name] = []
        for a in angles if keep else ():
            look.eye = _from(aim, far, a, high)
            rows[name].append(look([parts[k] for k in keep]))
    if out:
        full = {k: r for k, r in rows.items() if r}
        _sheet(list(full.values()), out, list(full), wide)
    return rows


def ghosts(frames, out, picks):
    """Several moments in one picture, the darkest wins: shows arcs and spacing at a glance."""
    from PIL import Image
    frames = _pics(frames)
    a = np.stack([np.asarray(frames[i].convert("L"), float) for i in picks]).min(0)
    Image.fromarray(a.astype(np.uint8)).save(out)
    return out
