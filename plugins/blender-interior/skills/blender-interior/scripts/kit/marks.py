"""Ground that remembers: footprints, wheel tracks, a finger through dough, a ball in sand, a hand on a velvet seat, a drag line. numpy only.
What touches something changes it, and the change stays when the thing has gone. It is the cheapest proof that a body had weight."""
import numpy as np


def _blur(a, k):
    """Mean over a square of 2k+1 cells, twice (nearly round)."""
    for _ in range(2):
        for ax in (0, 1):
            p = np.cumsum(np.pad(a, [(k + 1, k) if q == ax else (0, 0) for q in (0, 1)], "edge"), ax)
            a = (np.take(p, range(2 * k + 1, p.shape[ax]), ax) - np.take(p, range(0, p.shape[ax] - 2 * k - 1), ax)) / (2 * k + 1)
    return a


def ball(r):
    """The underside of a ball of radius r: heights above its lowest point (np.inf where it is not)."""
    return lambda u, v: np.where(u * u + v * v < r * r, r - np.sqrt(np.maximum(r * r - u * u - v * v, 0)), np.inf)


def sole(length, width, heel=.25, edge=.15):
    """The underside of a shoe or a paw, longer along u: flat, round at its edge, the heel end a little deeper. The point it is given by is its middle."""
    def f(u, v):
        q = np.clip(2 * u / length, -1, 1)
        wide = width * (.86 + .14 * q - .16 * np.exp(-((q + .15) / .3) ** 2))                    # wide at the ball, a waist, a round heel
        d = (np.abs(2 * u / length) ** 3 + np.abs(2 * v / wide) ** 3) ** (1 / 3)
        return np.where(d < 1, edge * width * np.clip((d - .7) / .3, 0, 1) ** 2 + heel * .1 * width * (.5 + u / length), np.inf)
    return f


def press(x, y, fps, frames, bodies, rim=.6, back=(0., 1.), slope=38., ground=None, sub=3, seed=0):
    """x, y: the grid's coordinates (1-D, same step both ways). bodies: [(places, shape, heading)]: places (frames, 3) where the LOWEST point of it is, shape ball(r), sole(l, w) or your own f(u, v) -> height of the underside above that point,
    heading: degrees, one or per frame. It sinks as deep as you let it: say how deep in the movement (a person: 5 mm in firm soil, 30 in wet sand, 80 in fresh snow), and slower towards the end.
    rim: how much of what is pushed away stands up round the hole (wet sand .8, soil .6, fresh snow .1: it is squeezed, not pushed). back: (share that comes back, seconds it takes): 0 for soil, (.9, 1.5) for a cushion, (.5, 6) for grass.
    slope: the steepest it can stand, degrees (dry sand 33, damp 45, clay 70). ground: heights at the start (len(y), len(x)).
    Returns dict: H (frames, len(y), len(x)) heights; touched (same shape) 0 to 1, stays: use it for what else changed there (darker and smoother where pressed, wet, bare, dust gone)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    d = x[1] - x[0]
    X, Y = np.meshgrid(x, y)
    H = np.zeros_like(X) if ground is None else np.asarray(ground, float).copy()
    rest, M = H.copy(), np.zeros_like(H)
    low = np.zeros_like(H)                                                             # what was pressed and may come back
    top = np.tan(np.radians(slope)) * d
    crumbs = np.random.default_rng(seed).normal(size=H.shape)
    crumbs = sum(b / b.std() for b in (_blur(crumbs, 1), _blur(crumbs[::-1], 3)))
    crumbs = np.clip(1 + .3 * crumbs, .1, 2.6)                                         # nothing is pushed up evenly
    out, mark = [], []
    for i in range(frames):
        for s in range(sub):
            w = (s + 1) / sub
            busy = np.zeros_like(H, bool)
            for at, shape, *h in bodies:
                at = np.asarray(at, float)
                p = at[max(i - 1, 0)] * (1 - w) + at[min(i, len(at) - 1)] * w
                a = np.radians(np.broadcast_to(np.asarray(h[0] if h else 0., float), len(at))[min(i, len(at) - 1)])
                u, v = (X - p[0]) * np.cos(a) + (Y - p[1]) * np.sin(a), (Y - p[1]) * np.cos(a) - (X - p[0]) * np.sin(a)
                under = p[2] + shape(u, v)
                gone = np.maximum(H - under, 0)
                busy |= np.isfinite(under) & (under <= H + 1e-9)
                if gone.max() > 1e-9:
                    H = H - gone
                    low += gone
                    M = np.maximum(M, np.clip(gone / (.15 * d) + (gone > 0) * .5, 0, 1))
                    k = max(int(np.sqrt((gone > 0).sum()) * .16), 1)                      # the rim is a sixth of the hole wide
                    near = _blur(gone, k) * crumbs * ~(np.isfinite(under) & (under < H + 2 * d))
                    if rim and near.sum() > 0:
                        H = H + near * rim * gone.sum() / near.sum()
            if back[0]:
                r = low * (1 - np.exp(-1 / (fps * sub * back[1]))) * ~busy
                H, low = H + r * back[0], low - r
            for _ in range(4):                                                             # what stands too steep slides down until it holds
                for ax in (0, 1):
                    g = np.diff(H, axis=ax)
                    m = np.sign(g) * np.maximum(np.abs(g) - top, 0) * .25
                    free = ~busy
                    m = m * (np.take(free, range(1, free.shape[ax]), ax) & np.take(free, range(0, free.shape[ax] - 1), ax))
                    H = H + np.pad(m, [(0, 1) if q == ax else (0, 0) for q in (0, 1)]) - np.pad(m, [(1, 0) if q == ax else (0, 0) for q in (0, 1)])
        out.append(H.copy())
        mark.append(M.copy())
    return dict(H=np.array(out), touched=np.array(mark), rest=rest)
