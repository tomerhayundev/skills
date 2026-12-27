"""kit.proof: checks that can fail. Plain numpy, any Python; pictures are read with PIL, or by Blender itself. Each prints a verdict and returns it.

    proof.tiles("ref.jpg", "ours.png", "tiles.jpg")             # against a reference from the same camera: which patch is off, by how much, in what way
    proof.materials("ref.jpg", "ours.png", masks)               # material by material, by the spread of its tones, not by one average
    proof.held({name: points}, ground=z)                        # everything hangs on something that stands
    proof.clear(way, {name: points})                            # nothing in the way of whoever travels, or of the lens
    proof.detail({name: (points, size)}, eyes, lens, px)        # is each thing fine enough for the closest it is ever seen
    proof.alike("picture.png", bm.part_masks(boards, "map.png"))  # neighbours that cannot be told apart, or that wear one and the same picture
    proof.meter(light)                                          # one long take through bright and dim places: how the exposure follows
"""
import numpy as np


def _img(p, size=None):
    if isinstance(p, np.ndarray):
        return p.astype(float) if p.max() > 1.5 else p * 255.
    try:
        from PIL import Image
    except ImportError:                                                                                 # inside Blender, which has no PIL
        import bpy
        im = bpy.data.images.load(p, check_existing=False)
        if size:
            im.scale(*size)
        px = np.empty(im.size[0] * im.size[1] * 4, np.float32)
        im.pixels.foreach_get(px)
        px = px.reshape(im.size[1], im.size[0], 4)[::-1, :, :3] * 255.
        bpy.data.images.remove(im)
        return px.astype(float)
    im = Image.open(p).convert("RGB")
    return np.asarray(im.resize(size, Image.LANCZOS) if size else im, float)


def _tones(a):
    """lightness 0..100, warmth (yellow against blue), greenness (green against magenta)."""
    r, g, b = (np.where(a[..., k] <= 10.3, a[..., k] / 3295, ((a[..., k] / 255 + .055) / 1.055) ** 2.4) for k in range(3))
    f = lambda v: np.where(v > .008856, np.cbrt(v), 7.787 * v + 16 / 116)
    X, Y, Z = f((.4124 * r + .3576 * g + .1805 * b) / .9505), f(.2126 * r + .7152 * g + .0722 * b), f((.0193 * r + .1192 * g + .9505 * b) / 1.089)
    return 116 * Y - 16, 200 * (Y - Z), -500 * (X - Y)


def tiles(ref, ours, out=None, across=16, far=None, say=8):
    """Both pictures from the same camera. Every tile gets signed differences in lightness, warmth, greenness and busyness (how much fine detail), and the worst come first.
    far: (depth of ref, depth of ours), optional. Mend the worst patch, run again: 'worst' and 'mean' must fall from round to round. A high score is a question, not always a fault."""
    A = _img(ref)
    B = _img(ours, (A.shape[1], A.shape[0]))
    if abs(A.shape[1] / A.shape[0] - _img(ours).shape[1] / _img(ours).shape[0]) > .02:
        print("proof.tiles: the two pictures have different proportions; frame them the same first")
    s = A.shape[1] / across
    H, W = int(A.shape[0] / s), across
    cut = lambda x: np.array([[x[int(i * s):int((i + 1) * s), int(j * s):int((j + 1) * s)].mean() for j in range(W)] for i in range(H)])

    def busy(L):
        gy, gx = np.gradient(L)
        return np.sqrt(cut(gx ** 2 + gy ** 2))
    a, b = _tones(A), _tones(B)
    D = dict(lighter=cut(b[0] - a[0]), warmer=cut(b[1] - a[1]), greener=cut(b[2] - a[2]), busier=10 * np.log2((busy(b[0]) + .3) / (busy(a[0]) + .3)))
    if far is not None:
        D["farther"] = 20 * np.log2(cut(np.asarray(far[1], float)) / cut(np.asarray(far[0], float)))
    S = np.sqrt((D["lighter"] / 10) ** 2 + (D["warmer"] / 8) ** 2 + (D["greener"] / 8) ** 2 + (D["busier"] / 10) ** 2 + (D.get("farther", 0) / 10 if far is not None else 0) ** 2)
    other = dict(lighter="darker", warmer="colder", greener="redder", busier="emptier", farther="nearer")
    rows = []
    for k in np.argsort(-S.ravel())[:say]:
        i, j = divmod(int(k), W)
        w = sorted(((abs(v[i, j]), n if v[i, j] > 0 else other[n], v[i, j]) for n, v in D.items()), reverse=True)[:2]
        rows.append((f"{chr(65 + i)}{j + 1}", round(float(S[i, j]), 2), ", ".join(f"{n} by {x:.0f}" for x, n, _ in w if x > 2)))
    r = dict(worst=float(S.max()), mean=float(S.mean()), rows=rows, score=S)
    print(f"proof.tiles: mean {r['mean']:.2f}, worst {r['worst']:.2f} (1 = plainly visible)")
    for n, v, w in rows:
        print(f"  {n:4s} {v:5.2f}  ours is {w}")
    if out:
        from PIL import Image, ImageDraw
        heat = np.kron(np.clip(S / 3, 0, 1), np.ones((int(s), int(s))))
        k = Image.fromarray(np.uint8(np.stack([heat * 255, 90 * (1 - heat), 60 * (1 - heat)], -1))).resize((A.shape[1], A.shape[0]))
        three = Image.new("RGB", (A.shape[1] * 3, A.shape[0]))
        for q, im in enumerate((Image.fromarray(np.uint8(A)), Image.fromarray(np.uint8(np.clip(B, 0, 255))), Image.blend(Image.fromarray(np.uint8(np.clip(B, 0, 255))), k, .6))):
            d = ImageDraw.Draw(im)
            for n, v, _ in rows:
                i, j = ord(n[0]) - 65, int(n[1:]) - 1
                d.rectangle([j * s, i * s, (j + 1) * s, (i + 1) * s], outline=(255, 40, 40), width=3)
                d.text((j * s + 5, i * s + 4), n, fill=(255, 40, 40))
            three.paste(im, (q * A.shape[1], 0))
        three.thumbnail((3000, 3000))
        three.save(out, quality=90)
    return r


def materials(ref, ours, masks, most=6.):
    """masks: {name: (mask in ref, mask in ours)} or {name: one mask for both}. Compares the 10th, 50th and 90th part of lightness, warmth and greenness.
    Middle off: the colour or the light on it. Ends off with a true middle: roughness, relief or variation. Mend the material, never the whole picture's grade."""
    A = _img(ref)
    B = _img(ours, (A.shape[1], A.shape[0]))
    a, b = _tones(A), _tones(B)
    bad, r = [], {}
    for n, m in masks.items():
        m = m if isinstance(m, (tuple, list)) else (m, m)
        q = np.array([[np.percentile(y[m[1] > .5], p) - np.percentile(x[m[0] > .5], p) for p in (10, 50, 90)] for x, y in zip(a, b)])
        r[n] = q
        w = [f"{l} dark/middle/bright {v[0]:+.0f} {v[1]:+.0f} {v[2]:+.0f}" for l, v in zip(("lightness", "warmth", "greenness"), q) if np.abs(v).max() > most]
        if w:
            bad.append(n)
        print(f"  {'MEND' if w else 'ok  '} {n}: {'; '.join(w) if w else 'within ' + str(most)}")
    print("proof.materials:", "FAIL " + ", ".join(bad) if bad else "PASS")
    return dict(verdict="FAIL" if bad else "PASS", gaps=r)


def held(parts, ground=None, gap=.004, stands=()):
    """parts: {name: (n, 3) points of its surface}. ground: height, or a function (x, y) -> height. stands: names that are fixed anyway.
    Walks from what stands to whatever touches it, and names what hangs in the air. gap in your units (.004 = 4 mm)."""
    names = list(parts)
    P = {k: np.asarray(v, float).reshape(-1, 3) for k, v in parts.items()}
    lo, hi = {k: v.min(0) - gap for k, v in P.items()}, {k: v.max(0) + gap for k, v in P.items()}
    seen = set(stands)
    if ground is not None:
        for k, v in P.items():
            z = ground(v[:, 0], v[:, 1]) if callable(ground) else ground
            if (v[:, 2] - z).min() < gap:
                seen.add(k)
    try:
        from scipy.spatial import cKDTree
        T = {k: cKDTree(v) for k, v in P.items()}
        near = lambda a, b: T[a].query(P[b] if len(P[b]) < 60000 else P[b][::len(P[b]) // 60000 + 1], distance_upper_bound=gap)[0].min() < gap
    except ImportError:
        def near(a, b):
            x, y = P[a], P[b]
            x, y = (q[((q > np.maximum(lo[a], lo[b])) & (q < np.minimum(hi[a], hi[b]))).all(1)] for q in (x, y))
            return any((((x[i:i + 500, None] - y[None]) ** 2).sum(-1) < gap ** 2).any() for i in range(0, len(x), 500)) if len(x) and len(y) else False
    todo = list(seen)
    while todo:
        a = todo.pop()
        for b in names:
            if b not in seen and (lo[a] < hi[b]).all() and (lo[b] < hi[a]).all() and near(a, b):
                seen.add(b)
                todo.append(b)
    loose = [k for k in names if k not in seen]
    print("proof.held:", "PASS" if not loose else f"FAIL, {len(loose)} hang on nothing: " + ", ".join(loose[:20]))
    return dict(verdict="FAIL" if loose else "PASS", loose=loose)


def clear(way, things, wide=.35, low=None, high=None):
    """way: (n, 3) places of the lens (or of a body's middle), every frame. things: {name: (n, 3) points}. wide: what must stay free round it.
    low, high: for a body, free from so far below to so far above the way. Names what is in the way and when; move or turn that thing, not the way."""
    W = np.asarray(way, float)
    bad = []
    for k, v in things.items():
        v = np.asarray(v, float).reshape(-1, 3)
        v = v[((v > W.min(0) - wide - (abs(low or 0), ) * 3) & (v < W.max(0) + wide + (abs(high or 0), ) * 3)).all(1)]
        hit = [i for i, p in enumerate(W) if len(v) and (((np.linalg.norm(v[:, :2] - p[:2], axis=1) < wide) & (v[:, 2] > p[2] - low) & (v[:, 2] < p[2] + high)).any() if low is not None and high is not None
                                                         else (np.linalg.norm(v - p, axis=1) < wide).any())]
        if hit:
            bad.append((k, hit[0], hit[-1]))
    print("proof.clear:", "PASS" if not bad else "FAIL " + "; ".join(f"{k} in frames {a} to {b}" for k, a, b in bad[:12]))
    return dict(verdict="FAIL" if bad else "PASS", hits=bad)


def detail(things, eyes, lens, px, sensor=36., most=6.):
    """things: {name: (points, size of its smallest piece: an edge of the mesh, a texel, a leaf card)}. eyes: (n, 3) places of the lens, all frames. px: width of the picture.
    Says how many pixels that piece covers at the closest moment. A mesh edge over about 6 px shows as a corner, a texel over 1 px as blur (most=1)."""
    E, bad = np.asarray(eyes, float).reshape(-1, 3), []
    for k, (v, size) in things.items():
        v = np.asarray(v, float).reshape(-1, 3)
        v = v[::max(len(v) // 4000, 1)]
        d = np.linalg.norm(v[:, None] - E[None, ::max(len(E) // 400, 1)], axis=-1)
        i = np.unravel_index(d.argmin(), d.shape)
        p = size / d.min() * lens / sensor * px
        if p > most:
            bad.append((k, float(p), i[1] * max(len(E) // 400, 1)))
    print("proof.detail:", "PASS" if not bad else "FAIL " + "; ".join(f"{k} {p:.0f} px at frame {i}" for k, p, i in bad))
    return dict(verdict="FAIL" if bad else "PASS", coarse=bad)


def _own_view(A, m, size=(160, 14)):
    """A part turned straight: its lightness along (160) and across (14) its own length, and its thickness in pixels."""
    y, x = np.nonzero(m)
    P = np.c_[x, y].astype(float)
    c = P.mean(0)
    w, v = np.linalg.eigh(np.cov((P - c).T))
    a, b = v[:, 1], v[:, 0]
    s, t = (P - c) @ a, (P - c) @ b
    lo, hi = np.percentile(s, (2, 98))
    q = np.linspace(lo, hi, size[0])
    k = np.clip(((s - lo) / max(hi - lo, 1e-6) * 23.999).astype(int), 0, 23)                    # its middle line and thickness, bin by bin, so that perspective and a bend do no harm
    ok = np.bincount(k, minlength=24) > 3
    mid, thick = np.zeros(24), np.zeros(24)
    for i in np.flatnonzero(ok):
        l, h = np.percentile(t[k == i], (4, 96))
        mid[i], thick[i] = (l + h) / 2, h - l
    g = (np.flatnonzero(ok) + .5) / 24 * (hi - lo) + lo
    M, H = np.interp(q, g, mid[ok]), np.interp(q, g, thick[ok])
    u = np.linspace(-.40, .40, size[1])
    X = c + q[:, None, None] * a + (M[:, None] + H[:, None] * u)[..., None] * b
    i, j = np.clip(X[..., 1].round().astype(int), 0, m.shape[0] - 1), np.clip(X[..., 0].round().astype(int), 0, m.shape[1] - 1)
    return A[i, j], m[i, j], float(np.median(thick[ok])), hi - lo


def alike(picture, masks, tone=2.5, thick=.05, same=.40, most=.34, say=10):
    """Six or more neighbouring parts of one kind (boards, stones, tiles, slats, leaves of a book) as the lens sees them, some 60 pixels long at least. masks: {name: mask}, from `bm.part_masks`.
    Every part is laid straight and compared with its three nearest neighbours: middle tone, thickness, pattern. Two cannot be told apart when tone and thickness are the same; two wear the same picture when the pattern
    of one, moved along or turned round, falls on the other: shifting one picture along each part does not hide it. FAIL when more than `most` of the pairs are one or the other. Cure: three source pictures at least
    (three trees, three batches), then a tone, a thickness and a wear for each part. Measured: a photographed floor of old boards had 21% of its pairs too close in tone and no pattern above .18; one board stamped on every place, moved and re-toned, gave .48 to .96. A thing that is alike by its making (new tiles, machine parts) may fail with a reason."""
    A = _img(picture)
    L, W, G = _tones(A)
    R = {}
    for n, m in masks.items():
        m = np.asarray(m) > .5
        if m.sum() < 250:
            continue
        S, on, h, l = _own_view(L, m)
        if on.mean() < .7 or l < 40:
            continue
        S = np.where(on, S, np.median(S[on]))
        k = np.ones(25) / 25
        S = S - np.stack([np.convolve(np.pad(r, 12, mode="edge"), k, "valid") for r in S.T], 1)      # only the pattern: shade and light that change slowly go out
        y, x = np.nonzero(m)
        R[n] = (S, np.array([np.median(L[m]), np.median(W[m]), np.median(G[m])]), h, np.array([x.mean(), y.mean()]))
    names, pairs, seen = list(R), [], set()
    if len(names) < 4:
        print(f"proof.alike: only {len(names)} parts are large enough in the picture; go nearer or give more")
        return dict(verdict="CANNOT SAY", pairs=[])

    def match(a, b):                                                                                    # the best agreement over all shifts along the part and the four ways to turn it
        best = 0.
        for q in (b, b[::-1], b[:, ::-1], b[::-1, ::-1]):
            for s in range(-90, 91):
                x, y = (a[s:], q[:len(q) - s]) if s >= 0 else (a[:s], q[-s:])
                x, y = x - x.mean(), y - y.mean()
                best = max(best, float((x * y).sum() / (np.sqrt((x * x).sum() * (y * y).sum()) + 1e-9)))
        return best
    for a in names:
        for b in sorted(names, key=lambda n: np.linalg.norm(R[n][3] - R[a][3]))[1:4]:
            if (b, a) in seen:
                continue
            seen.add((a, b))
            d, t, c = float(np.linalg.norm(R[a][1] - R[b][1])), abs(R[a][2] / R[b][2] - 1), match(R[a][0], R[b][0])
            pairs.append((a, b, d, t, c, "one picture" if c > same else "cannot be told apart" if d < tone and t < thick else ""))
    bad = [p for p in pairs if p[5]]
    ok = len(bad) <= most * len(pairs)
    print(f"proof.alike: {'PASS' if ok else 'FAIL'}, {len(bad)} of {len(pairs)} pairs of neighbours are alike; tones differ by {np.median([p[2] for p in pairs]):.1f}, thickness by {np.median([p[3] for p in pairs]) * 100:.0f}%, "
          f"patterns agree {np.median([p[4] for p in pairs]):.2f} (middle values)")
    for a, b, d, t, c, w in sorted(bad, key=lambda p: -p[4])[:say]:
        print(f"  {a} / {b}: {w} (tone {d:.1f}, thickness {t * 100:.0f}%, pattern {c:.2f})")
    return dict(verdict="PASS" if ok else "FAIL", pairs=pairs)


def meter(light, fps=24, follow=.42, least=.74, most=1.32, slow=.8):
    """light: brightness of the middle of the picture, every frame (linear). Returns the gain for every frame: only part of the way, within limits, late and without overshoot, like an operator who opens the iris.
    Short shots keep one exposure; this is for one take that goes from sun to shade."""
    x = np.asarray(light, float)
    g = np.clip((np.median(x) / np.maximum(x, 1e-6)) ** follow, least, most)
    y, v, w = g.copy(), 0., 2 * np.pi / (slow * 2.5)
    y0 = g[0]
    for i in range(len(g)):
        for _ in range(4):
            v += (w * w * (g[i] - y0) - 2 * w * v) / fps / 4
            y0 += v / fps / 4
        y[i] = y0
    return y
