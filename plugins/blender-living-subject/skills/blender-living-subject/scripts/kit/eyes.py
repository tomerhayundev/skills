"""Eyes for anything that has them: ball, wet cornea, iris, lids with thickness that turn about the ball, wet line, lashes. numpy only; `skinned.eye` puts it into Blender.
Everything is in the eye's own frame, in radii of the ball: x where it looks at rest, y to its left, z up. `place` carries it into the head.

    L = eyes.Lids(wide=50, up=26, low=17)                       # half the opening, degrees seen from the middle of the ball: read them off a photo
    L.sit(v, f, centre, R, r)                                   # its outer skirt lies on the head's own skin (cut a socket of 1.3 r there first)
    V = L.at(shut, pitch)                                       # (frames, points, 3): shut 0 open to 1 closed (move.eyes gives both), pitch: degrees the gaze goes up

What makes a bought doll's eye: a ball lying in a hole. What makes an eye: a lid that has an edge, touches the ball, throws a shadow on it, holds a line of water, and moves with the look."""
import numpy as np


def _u(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)


def _ss(a, b, x):
    q = np.clip((x - a) / (b - a), 0, 1)
    return q * q * (3 - 2 * q)


def ball(r=1., na=96, nr=64, bulge=.09, iris=.62, dish=.06):
    """Two shells of one eye: the wet outside with a cornea that stands out by bulge, and the inside with the iris lying flat behind it (dish: how far back).
    iris: its half width in radians seen from the middle (.55 a person, .75 to 1.1 most animals: nearly no white shows).
    Returns dict: outer v, inner v, f (both alike) and polar (n, 3) = angle from the axis / iris, cos, sin of the way round: colour the iris by it."""
    th = np.r_[0, np.linspace(.02, np.pi * .8, nr - 1)]
    ph = np.linspace(0, 2 * np.pi, na, endpoint=False)
    T, P = np.meshgrid(th, ph, indexing="ij")
    way = np.stack([np.cos(T), np.sin(T) * np.cos(P), np.sin(T) * np.sin(P)], -1)
    k = T / (iris * 1.12)
    out = 1 + bulge * np.maximum(1 - k ** 2, 0) ** 1.5
    lies = np.cos(iris) * (1 - dish) / np.maximum(np.cos(T), .2)                    # the iris is a flat ring behind the cornea, a little hollow
    inn = np.where(T < iris, lies + dish * .8 * (T / iris) ** 2, .985)
    f = [(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j) for i in range(nr - 1) for j in range(na)]
    return dict(outer=(way * out[..., None]).reshape(-1, 3) * r, inner=(way * inn[..., None]).reshape(-1, 3) * r, f=np.array(f)[:, ::-1],
                polar=np.stack([T / iris, np.cos(P), np.sin(P)], -1).reshape(-1, 3))


class Lids:
    """The skin round one eye as a net of rings: from inside the lid over its edge, over the bulge the ball makes, into the fold, out onto the face.
    wide: half width of the opening; up, low: how far it opens above and below the middle; all in degrees. tilt: outer corner higher (+). peak, dip: where along the way the upper lid is highest and the lower deepest (-1 inner to 1 outer corner).
    thick: of the lid's edge, in radii (.10 a person, .16 thick hide). fold: how deep the crease above lies. out: how far the skirt reaches (radii from the axis). heavy: how much the upper lid hangs over at the outer side (0 to 1).
    na, rows: fineness."""

    def __init__(self, wide=50., up=26., low=17., tilt=4., peak=-.1, dip=.15, thick=.12, fold=.07, out=1.9, heavy=0., gap=.012, na=120):
        self.wide, self.up, self.low, self.tilt, self.peak, self.dip = wide, up, low, tilt, peak, dip
        self.thick, self.fold, self.out, self.heavy, self.gap, self.na = thick, fold, out, heavy, gap, na
        # rows: (share of the way out, kind). The first ones are the lid itself, the later ones the face
        self.inside = np.array([.55, .30, .10, .0])                                    # behind the edge, against the ball
        self.edge = np.linspace(0, 1, 6)[1:]                                           # round the edge, from the ball outwards
        self.over = np.array([.06, .14, .24, .36, .50, .62, .70, .78, .86, .93, 1.])    # over the ball, the fold, the face
        self.rows = len(self.inside) + len(self.edge) + len(self.over)
        a = np.arange(self.na)
        self.f = np.array([(i * na + j, (i + 1) * na + j, (i + 1) * na + (j + 1) % na, i * na + (j + 1) % na) for i in range(self.rows - 1) for j in a])
        self.skirt = None
        self.row = np.repeat(np.arange(self.rows), na)

    def _margin(self, shut, pitch):
        """The edge of the opening: (na, 2) degrees left and up on the ball. Going round: 0 = the corner on the left, then over the top."""
        q = np.linspace(0, 2 * np.pi, self.na, endpoint=False)
        x = np.cos(q)
        top = np.sin(q) >= 0
        s = lambda p: np.clip(1 - np.abs((x - p) / np.where(x > p, 1 - p, 1 + p)) ** 2.1, 0, 1) ** .72
        meet = -self.low * .62 * s(self.dip)                                           # shut, the upper lid comes down to meet the lower: it does nearly all of the way
        hi = self.up * s(self.peak) * (1 - .35 * self.heavy * _ss(-.1, 1, x)) + .55 * pitch * s(0.)
        lo = -self.low * s(self.dip) + .30 * pitch * s(0.)
        hi = np.maximum(hi, meet)
        hi, lo = hi * (1 - shut) + meet * shut, lo * (1 - shut) + (meet - .35) * shut
        y = np.where(top, hi, lo)
        c, n = np.cos(np.radians(self.tilt)), np.sin(np.radians(self.tilt))
        X, Y = x * self.wide, y
        return np.stack([X * c - Y * n, X * n + Y * c], 1), top, q

    def _dir(self, a):
        """degrees (left, up) -> a way out of the ball"""
        x, y = np.radians(a[..., 0]), np.radians(a[..., 1])
        return np.stack([np.cos(y) * np.cos(x), np.cos(y) * np.sin(x), np.sin(y)], -1)

    def one(self, shut=0., pitch=0.):
        """(rows * na, 3) for one moment, in radii."""
        m, top, q = self._margin(float(shut), float(pitch))
        rim = np.stack([np.cos(q), np.sin(q)], 1)
        far = np.degrees(np.arctan2(self.out, 1.05))
        end = rim * np.array([far * 1.08, far])
        R0 = 1 + self.gap
        rows = []
        for k in self.inside:                                                          # against the ball, going in under the lid
            rows.append(self._dir(m + (end - m) * k * .5) * R0)
        for k in self.edge:                                                            # the edge is round, and as thick as skin is
            a = np.pi / 2 * k
            rows.append(self._dir(m + (end - m) * (.035 * (1 - np.cos(a)) - .012 * np.sin(2 * a))) * (R0 + self.thick * np.sin(a)))
        open_ = (1 - shut) if np.isscalar(shut) else 1.
        for k in self.over:
            d = self._dir(m + (end - m) * (.035 + .965 * k))
            up_ = np.where(top, 1., .55)
            crease = self.fold * up_ * (.35 + .65 * open_) * np.exp(-((k - .30) / .085) ** 2)
            bag = .35 * self.fold * np.where(top, .3, 1.) * np.exp(-((k - .48) / .10) ** 2)
            rad = R0 + self.thick * (1 + .25 * np.sin(np.pi * min(k / .3, 1))) - crease - bag
            p = d * rad[:, None]
            x_face = .52 + 0 * q                                                       # further out the ball does not carry the skin any more: it goes over into the face
            y_ = d[:, 1:] / np.maximum(np.linalg.norm(d[:, 1:], axis=1), 1e-9)[:, None] * (.95 + (self.out - .95) * _ss(.45, 1., k))
            face = np.c_[x_face, y_] if self.skirt is None else None
            w = _ss(.50, .92, k)
            if self.skirt is not None:
                j = int(np.argmin(np.abs(self.over - k)))
                face = self.skirt[j]
            rows.append(p * (1 - w) + face * w)
        return np.concatenate(rows)

    def sit(self, v, f, centre, R, r, sink=.03, normals=None):
        """Lay the skirt on the head: v, f the head's skin at rest, centre the ball, R (3, 3) the eye's frame there (columns: look, left, up), r its radius. The outermost ring ends just under the skin (sink, radii), so no seam shows; give both the same material."""
        v = np.asarray(v, float)
        L = (v - centre) @ R / r
        keep = np.flatnonzero((np.linalg.norm(L[:, 1:], axis=1) < self.out * 1.5) & (L[:, 0] > -.9))
        L = L[keep]
        q = np.linspace(0, 2 * np.pi, self.na, endpoint=False)
        rim = np.stack([np.cos(q), np.sin(q)], 1)
        beyond = np.linalg.norm(L[:, 1:], axis=1) > 1.25                                # what lies in the socket does not count
        A = L[beyond]
        if len(A) < 12:
            raise ValueError("eyes.sit: no skin round the eye: is centre in the head's own frame, and r in its unit?")
        G = np.c_[np.ones(len(A)), A[:, 1:], A[:, 1] ** 2, A[:, 2] ** 2, A[:, 1] * A[:, 2]]
        self.skirt = {}
        for j, k in enumerate(self.over):
            rad = .95 + (self.out - .95) * _ss(.45, 1., k)
            P = rim * rad * (1.08, 1.)
            d = np.linalg.norm(P[:, None] - A[None, :, 1:], axis=-1)
            w = np.exp(-(d / .22) ** 2) + 1e-9
            near = d.min(1) < .35
            smooth = G @ np.linalg.lstsq(G, A[:, 0], rcond=None)[0]
            coef = np.linalg.lstsq(G, A[:, 0], rcond=None)[0]
            guess = np.c_[np.ones(len(P)), P, P[:, 0] ** 2, P[:, 1] ** 2, P[:, 0] * P[:, 1]] @ coef
            x = guess + np.where(near, (w * (A[:, 0] - smooth)[None]).sum(1) / w.sum(1), 0)
            self.skirt[j] = np.c_[x + .02 - (sink + .02) * _ss(.80, 1., k), P]
        return self

    def at(self, shut, pitch=0.):
        """(frames, points, 3) in radii of the ball."""
        shut = np.atleast_1d(np.asarray(shut, float))
        pitch = np.broadcast_to(np.asarray(pitch, float), shut.shape)
        return np.stack([self.one(s, p) for s, p in zip(shut, pitch)])

    def water(self, V):
        """The line of water where the lower lid meets the ball, for frames of `at`: (frames, k, 3) middle line and its thickness in radii. Draw it as a thin clear wet tube: it is the brightest line of an eye."""
        n0 = len(self.inside) + 1
        q = np.linspace(0, 2 * np.pi, self.na, endpoint=False)
        low = np.flatnonzero(np.sin(q) < -.05)
        p = V[:, n0 * self.na + low]
        return _u(p) * (1 + self.gap + .018), .030

    def lashes(self, V, shut=0., count=90, long=.5, low=.35, curl=.6, uneven=.35, seed=0, points=7):
        """Curves rooted on the edge, for frames of `at` (give it the same shut): (frames, count, points, 3). long: in radii; low: share of that on the lower lid. Animals have few and straight ones, mostly above."""
        g = np.random.default_rng(seed)
        n0 = len(self.inside) + 2
        nu = int(count * .7)
        q = np.r_[g.uniform(.10, np.pi - .10, nu), g.uniform(np.pi + .3, 2 * np.pi - .3, count - nu)]
        j = q / (2 * np.pi) * self.na
        a, k = np.floor(j).astype(int) % self.na, (j % 1)[None, :, None]
        E = V[:, n0 * self.na + a] * (1 - k) + V[:, n0 * self.na + (a + 1) % self.na] * k
        up = np.r_[np.ones(nu), -np.ones(count - nu)]
        L = long * np.where(up > 0, 1, low) * np.exp(g.normal(0, uneven, count))
        t = np.linspace(0, 1, points)
        out = _u(E * (1, .85, .3))
        c_ = np.broadcast_to(np.asarray(shut, float), (len(V),))[:, None] * (up > 0)[None]            # shut, the upper ones turn with their lid and point down
        side = np.stack([np.zeros(count), np.cos(q) * .55 + g.normal(0, .16, count), up * .45 + g.normal(0, .08, count)], 1)
        side = np.repeat(side[None], len(V), 0)
        side[..., 2] -= 1.0 * c_
        way = _u(out + side)
        rise = np.zeros(3) + (0, 0, 1.)
        return E[:, :, None] + (way[:, :, None] * t[None, None, :, None] + (rise * curl * .5)[None, None, None] * (up[None, :, None] * (1 - .6 * c_)[..., None] * t[None, None] ** 2)[..., None]) * L[None, :, None, None]


def place(P, centre, R, r):
    """From radii in the eye's frame to the world: P (..., k, 3), centre (frames, 3) or (3,), R (frames, 3, 3) or (3, 3)."""
    P, c, R = np.asarray(P, float), np.asarray(centre, float), np.asarray(R, float)
    if R.ndim == 2:
        return c + r * P @ R.T
    return np.asarray(c)[:, None] + r * np.einsum("nij,nkj->nki", R, P)
