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
