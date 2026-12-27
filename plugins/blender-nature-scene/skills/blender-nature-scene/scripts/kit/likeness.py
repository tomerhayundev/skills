"""Is it THIS being, and not something like it? Lays the body you built beside places read off a photo (scripts/measure.js): lengths against lengths, then outline over outline. numpy, PIL.

    photo = dict(crown=(71, 22), brow=(78, 30), jaw=(74, 45), shoulder=(58, 25), rump=(20, 30), foot_front=(60, 78), ...)          # per cent of the picture's width, x to the right, y DOWN
    ours = likeness.seen(points, eye, aim)                                                 # the same places on your body, {name: (x, y, z)}, seen from the photo's side
    likeness.compare(photo, ours, dict(head=("crown", "jaw"), back=("shoulder", "rump"), ...), whole=("shoulder", "foot_front"))
    likeness.over(photo_outline, look, shape, "over.jpg")                                  # 25 or more points round the edge of the photo's subject

Do this on the bare grey body BEFORE skin, coat and light. Size of the head, length of legs, depth of the chest, where neck and jaw begin: a viewer who never thinks about anatomy sees at once when one of them is wrong, and no surface hides it.
From memory everybody makes the head too small on big animals and too big on small ones, legs too short and too straight, and joins the neck too high."""
import numpy as np


def seen(points, eye, aim, up=(0, 0, 1)):
    """Places in the world as they stand in a picture: {name: (x, y down)}, in no unit. Take eye far away (a long lens) as the photo was; a photo from three metres shows a bigger head."""
    eye, aim, up = (np.asarray(q, float) for q in (eye, aim, up))
    d = (aim - eye) / np.linalg.norm(aim - eye)
    r = np.cross(d, up)
    r /= np.linalg.norm(r)
    u = np.cross(r, d)
    out = {}
    for k, p in points.items():
        q = np.asarray(p, float) - eye
        out[k] = np.stack([q @ r, -(q @ u)], -1) / (q @ d)[..., None]
    return out


def fit(photo, ours):
    """What moves, turns and scales ours onto the photo best: returns a function for more places, and the names used."""
    names = [k for k in photo if k in ours]
    P, Q = np.array([photo[k] for k in names], float), np.array([ours[k] for k in names], float)
    p, q = P.mean(0), Q.mean(0)
    a, b = (P - p) @ (1, 1j), (Q - q) @ (1, 1j)
    s = (np.conj(b) @ a) / (np.conj(b) @ b)

    def to(x):
        z = (np.asarray(x, float) - q) @ np.array([1, 1j]) * s
        return np.stack([z.real, z.imag], -1) + p
    return to, names


def compare(photo, ours, lengths, whole, most=.08, say=True):
    """Every length as a share of `whole`, ours against the photo's, worst first; then every place, how far off after the best fit. most: what still passes (.08: the eye sees about a tenth on a head, less on a face; two animals of one kind differ by .05).
    lengths: {name: (from, to)}; whole: (from, to), the length all others are measured by: height at the shoulder is good, never the head. Returns True when all pass."""
    d = lambda S, a, b: float(np.linalg.norm(np.subtract(S[a], S[b])))
    wp, wo = d(photo, *whole), d(ours, *whole)
    rows = [(d(ours, a, b) / wo / (d(photo, a, b) / wp) - 1, k, d(photo, a, b) / wp, d(ours, a, b) / wo) for k, (a, b) in lengths.items()]
    rows.sort(key=lambda r: -abs(r[0]))
    ok = True
    for e, k, p, o in rows:
        bad = abs(e) > most
        ok &= not bad
        if say:
            print(f"  {k:22s} photo {p:5.2f}   ours {o:5.2f}   {e:+5.0%}" + (f"   MEND: {'shorter' if e > 0 else 'longer'}, x {p / o:.2f}" if bad else ""))
    to, names = fit(photo, ours)
    off = sorted(((np.linalg.norm(to(ours[k]) - photo[k]) / wp, k, to(ours[k]) - photo[k]) for k in names), key=lambda r: -r[0])
    for e, k, v in off:
        bad = e > most
        ok &= not bad
        if say and bad:
            print(f"  {k:22s} lies {e:.0%} of the whole off: move it {abs(v[0]) / wp:.2f} {'left' if v[0] > 0 else 'right'}, {abs(v[1]) / wp:.2f} {'up' if v[1] > 0 else 'down'}   MEND")
    if say:
        print("likeness.compare:", "PASS" if ok else "FAIL")
    return ok


def over(outline, photo, ours, mask, to_mask, out, size=900):
    """The photo's edge drawn over your body's shadow. outline: (n, 2) round the subject in the photo; photo, ours: the named places (for the fit); mask: (h, w) True where your body is, from any grey picture of it; to_mask: function from a place as `seen` gives it to (column, row) of the mask.
    Saves the picture (yours grey, only in the photo red, only in yours blue) and returns the share both have in common; .9 is like, .8 is a relative."""
    from PIL import Image, ImageDraw
    to, _ = fit(ours, photo)
    P = np.asarray(to_mask(to(np.asarray(outline, float))), float)
    h, w = mask.shape
    im = Image.new("L", (w, h))
    ImageDraw.Draw(im).polygon([tuple(p) for p in P], fill=1)
    A = np.asarray(im) > 0
    M = np.asarray(mask, bool)
    pic = np.full((h, w, 3), 245, np.uint8)
    pic[A & M], pic[A & ~M], pic[~A & M] = (120, 120, 120), (215, 60, 50), (60, 110, 215)
    Image.fromarray(pic).resize((size, int(size * h / w))).save(out, quality=92)
    share = (A & M).sum() / max((A | M).sum(), 1)
    print(f"likeness.over: {share:.0%} in common" + ("" if share > .88 else "   MEND: red is missing, blue is too much"))
    return share


def _along(line, n=60):
    p = np.asarray(line, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    t = np.linspace(0, s[-1], n)
    return np.stack([np.interp(t, s, p[:, k]) for k in (0, 1)], 1), s[-1]


def lines(photo, ours, drawn, whole, out=None, most=.025, picture=None, say=True):
    """The lines INSIDE the outline: upper and lower lid, mouth, wing of the nose, hairline, edge of a muscle, a seam, a panel gap. A face can have every length right and be somebody else, because it is these that people know each other by.
    photo, ours: the named places, for the fit (corners of the eyes, tip of the nose, chin: places that do not move with the expression). drawn: {name: (line in the photo, the same line on yours as `seen` gives it)}, from the same end, five or more points each.
    whole: (from, to) in photo, as in `compare`. most: .025 of it for a face, .05 for a body. Says for each line where it lies wrong, whether it is too long or short, and whether it is bent too much or too little; saves both drawn over each other (photo red, yours blue; picture: the photo's file, underneath)."""
    to, _ = fit(photo, ours)
    size = float(np.linalg.norm(np.subtract(photo[whole[0]], photo[whole[1]])))
    ok, pairs = True, []
    for k, (a, b) in drawn.items():
        A, la = _along(a)
        B, lb = _along(to(np.asarray(b, float)))
        if np.linalg.norm(A - B, axis=1).mean() > np.linalg.norm(A - B[::-1], axis=1).mean() * 1.5:
            B = B[::-1]
        pairs.append((A, B))
        off = B - A
        mean = off.mean(0) / size
        far = np.linalg.norm(off, axis=1).mean() / size
        bow = lambda X: np.cross(np.r_[X[-1] - X[0], 0], np.c_[X - X[0], 0 * X[:, 0]])[:, 2] / max(np.linalg.norm(X[-1] - X[0]), 1e-9) / size
        ba, bb = (q[np.abs(q).argmax()] for q in (bow(A), bow(B)))
        turn = np.degrees(np.angle(((B[-1] - B[0]) @ (1, 1j)) / ((A[-1] - A[0]) @ (1, 1j))))
        bad, word = far > most, []
        if abs(mean[0]) > most / 2:
            word.append(f"move it {abs(mean[0]):.3f} {'left' if mean[0] > 0 else 'right'}")
        if abs(mean[1]) > most / 2:
            word.append(f"move it {abs(mean[1]):.3f} {'up' if mean[1] > 0 else 'down'}")
        if abs(lb / la - 1) > .12:
            word.append(f"{'shorter' if lb > la else 'longer'}, x {la / lb:.2f}")
        if abs(turn) > 5:
            word.append(f"turn it {abs(turn):.0f} degrees {'back' if turn > 0 else 'on'} (against the clock is back)")
        if abs(bb - ba) > most / 2:
            word.append(f"its bow is {bb:+.3f}, should be {ba:+.3f}")
        bad |= any("bow" in w for w in word) or abs(turn) > 10
        ok &= not bad
        if say:
            print(f"  {k:18s} {far:.3f} of the whole off" + ("   MEND: " + "; ".join(word) if bad else ""))
    if out:
        from PIL import Image, ImageDraw
        every = np.concatenate([q for p in pairs for q in p])
        if picture:
            im = Image.open(picture).convert("RGB")
            z, o = im.width / 100, np.zeros(2)                                             # places are per cent of the picture's width
        else:
            o = every.min(0) - .08 * size
            z = 900 / max(np.ptp(every[:, 0]) + .16 * size, 1e-9)
            im = Image.new("RGB", (900, int((np.ptp(every[:, 1]) + .16 * size) * z)), (245, 245, 245))
        pen = ImageDraw.Draw(im)
        for A, B in pairs:
            for X, c in ((A, (215, 60, 50)), (B, (50, 100, 215))):
                pen.line([tuple(q) for q in (X - o) * z], fill=c, width=max(2, im.width // 300))
        im.save(out, quality=92)
    if say:
        print("likeness.lines:", "PASS" if ok else "FAIL")
    return ok


def shadow(v, f, eye, aim, wide=700, up=(0, 0, 1)):
    """Your mesh as a black shape from one side, for `over`: returns (mask, to_mask). `likeness.over(outline, photo, seen(places, eye, aim), *likeness.shadow(v, f, eye, aim), "over.jpg")`"""
    from PIL import Image, ImageDraw
    p = seen({"v": v}, eye, aim, up)["v"]
    lo, hi = p.min(0), p.max(0)
    edge = .06 * (hi - lo).max()
    z = wide / (hi[0] - lo[0] + 2 * edge)
    to = lambda x: (np.asarray(x, float) - lo + edge) * z
    im = Image.new("L", (wide, int((hi[1] - lo[1] + 2 * edge) * z) + 1))
    pen, q = ImageDraw.Draw(im), to(p)
    for t in q[np.asarray(f)].reshape(len(f), -1).tolist():
        pen.polygon(t, fill=1, outline=1)
    return np.asarray(im) > 0, to
