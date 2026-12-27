"""A load that must not tip: a tray, a full cup, a cake, a stack of books, a lorry's bed, a shelf in an earthquake. Three parts: the hand (or machine) that keeps it level, the things that stand on it and slide, rock or fall, and the liquid in them.
numpy only, metres; c is move.Clock (its fine steps, c.t and c.dt)."""
import numpy as np
from . import move

G = np.array([0, 0, -9.81])


def _acc(P, dt, soft=.03):
    k = np.hanning(2 * max(int(soft / dt), 1) + 3)[1:-1]
    k /= k.sum()
    m = len(k) // 2
    Q = np.pad(P, ((m, m), (0, 0)), "reflect", reflect_type="odd")
    Q = np.stack([np.convolve(Q[:, i], k, "valid") for i in range(3)], 1)
    return np.gradient(np.gradient(Q, dt, axis=0), dt, axis=0)


def _turn(tx, ty, yaw):
    """Turns (n, 3, 3) that lean the up axis by tx, ty (radians, towards x and y) and then head for yaw."""
    n = np.stack([np.sin(tx), np.sin(ty), np.sqrt(np.maximum(1 - np.sin(tx) ** 2 - np.sin(ty) ** 2, .01))], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    x = np.stack([np.cos(yaw), np.sin(yaw), 0 * yaw], -1)
    x = x - (x * n).sum(-1, keepdims=True) * n
    x /= np.linalg.norm(x, axis=-1, keepdims=True)
    return np.stack([x, np.cross(n, x), n], -1)


def _on(x, dt, *a, lead=0., before=1.5):
    """A spring that was already moving before the first frame, and does not run out at the last."""
    m = min(int(before / dt), len(x) - 1)
    y = np.pad(x, ((m, m), (0, 0)), "reflect", reflect_type="odd")
    y = move.spring(y, dt, *a)
    return (move.shift(y, dt, lead) if lead else y)[m:-m]


def level(c, want, yaw=0., weighs=2., skill=.7, react=.14, seed=0, startled=()):
    """The way of a load on a living hand. want: (n, 3) where the body would take it (chest plus the arm's length). The hand lets the body bob under it and keeps the load quiet; it leans the tray INTO a turn or a start (skill 1 = a trained waiter, 0 = a child with soup), a little late, and is never quite done finding level.
    weighs: kg; heavy loads come later. startled: seconds in which it is caught out: for .3 s after each it only follows. Returns P (n, 3), R (n, 3, 3)."""
    want = np.asarray(want, float)
    f = 2.6 / (1 + .12 * weighs)
    side = _on(want[:, :2], c.dt, f, .85, lead=-.27 / f)                                 # it knows its own way: most of the lag is taken back
    up = _on(want[:, 2:], c.dt, f * (.55 - .25 * skill) + .25, .9)               # up and down it hardly follows: the elbow takes the steps
    P = np.concatenate([side, up], 1)
    a = _acc(P, c.dt, .06)
    lean = np.arctan2(a[:, :2], 9.81) * skill
    calm = np.ones(len(c.t))
    for s in startled:
        calm = np.minimum(calm, 1. - ((c.t > s) & (c.t < s + .3)))
    lean = move.shift(move.spring(lean * calm[:, None], c.dt, 3.2, .7), c.dt, react - .10)
    hunt = np.radians(1.1 - .5 * skill) * move.unrest(c.t, seed, 2, 1.3)
    return P, _turn(lean[:, 0] + hunt[:, 0], lean[:, 1] + hunt[:, 1], np.broadcast_to(np.asarray(yaw, float), (len(c.t),)))


def on_top(c, P, R, items, grip=.35, edge=None, uneven=.12, seed=0):
    """What things do that stand on something that moves. P, R: the support's top (level() or any machine). items: [(x, y, radius of the foot, height, height of the centre of mass)] in the support's own directions. grip: friction (glass on a wet tray .15, on a rubber mat .8, books .4). edge: radius or (half x, half y) of the support: beyond it they fall.
    Each slides when the push is more than its grip, rocks on its rim when it is taller than wide, knocks into its neighbour, tips when it has gone too far, and falls with the speed it had; uneven: no two alike.
    Returns dict: P (n, m, 3), R (n, m, 3, 3) of every foot's middle in the world; lean (n, m) degrees against the support; events [(second, item, 'slides' | 'tips' | 'falls')]."""
    r = np.random.default_rng(seed)
    I = np.asarray(items, float)
    m = len(I)
    q, rad, tall, hc = I[:, :2].copy(), I[:, 2], I[:, 3], I[:, 4]
    mu = grip * np.exp(r.normal(0, uneven, m))
    hc = hc * np.exp(r.normal(0, uneven * .4, m))
    v, th, w = np.zeros((m, 2)), np.zeros((m, 2)), np.zeros((m, 2))
    down, free = np.zeros(m, bool), np.zeros(m, bool)
    W, U, wq = np.zeros((m, 3)), np.zeros((m, 3)), np.zeros((m, 2))
    slid = np.zeros(m, bool)
    A = _acc(P, c.dt)
    n, dt = len(c.t), c.dt
    Rt = np.swapaxes(R, 1, 2)
    dR = np.gradient(R, dt, axis=0)
    ddR = np.gradient(np.stack([np.convolve(np.pad(dR[:, i, j], 6, "edge"), np.ones(13) / 13, "valid") for i in range(3) for j in range(3)], 1).reshape(n, 3, 3), dt, axis=0)
    oP, oR, oL, ev = np.zeros((n, m, 3)), np.zeros((n, m, 3, 3)), np.zeros((n, m)), []
    lim = np.arctan2(rad, hc)
    J = 4 / 3 * hc ** 2 + 1.25 * rad ** 2
    spin = r.uniform(-1, 1, m)
    for i in range(n):
        loc = np.c_[q, 0 * rad]
        g = (G - A[i] - (ddR[i] @ loc.T).T) @ R[i]                                        # what each feels, in the support's directions
        push, load = g[:, :2], np.maximum(-g[:, 2], 0)
        L = np.linalg.norm(push, axis=1)
        s = np.linalg.norm(v, axis=1)
        go = (s > 1e-3) | (L > mu * load)
        roll = np.where(down, .25, 1.)
        f = np.where((s > 1e-3)[:, None], v / (s[:, None] + 1e-9), push / (L[:, None] + 1e-9)) * (mu * roll * load * .85)[:, None]
        nv = v + (push - f) * dt
        nv = np.where(((nv * v).sum(1) < 0)[:, None] & (L <= mu * load)[:, None], 0, nv)
        v = np.where((go & ~free)[:, None], nv, np.where(free[:, None], v, 0))
        for k in np.flatnonzero((s > .03) & ~slid & ~free):
            slid[k] = True
            ev.append((round(float(c.t[i]), 2), int(k), "slides"))
        a = np.linalg.norm(th, axis=1)
        d = np.where((a > 1e-4)[:, None], th / (a[:, None] + 1e-12), push / (L[:, None] + 1e-9))
        felt = push - np.where((go & ~down)[:, None], push - f, 0)                         # while it slides only the friction tips it
        up = (a > 1e-4) | ((felt * d).sum(1) * hc > load * rad)
        t2 = (felt * hc[:, None] - d * (load * rad)[:, None] + d * (load * hc * np.sin(a))[:, None]) / J[:, None]
        nw = np.where(up[:, None], w + t2 * dt, 0) * np.exp(-.5 * dt)
        nth = th + nw * dt
        back = ((nth * d).sum(1) < 0) & (a > 1e-4)                                        # it comes back onto its foot and goes over to the other side, weaker
        nw = np.where(back[:, None], nw * .55, nw)
        nw = np.where((back & (np.linalg.norm(nw, axis=1) < .12))[:, None], 0, nw)
        nth = np.where((back & (np.linalg.norm(nw, axis=1) == 0))[:, None], 0, nth)
        th, w = np.where((down | free)[:, None], th, nth), np.where((down | free)[:, None], w, nw)
        a = np.linalg.norm(th, axis=1)
        for k in np.flatnonzero((a > lim) & ~down & ~free):
            down[k] = True
            ev.append((round(float(c.t[i]), 2), int(k), "tips"))
        dn = down & ~free
        if dn.any():                                                                     # over the edge of its own foot it goes on by itself, until it lies
            e = th[dn] / a[dn][:, None]
            wa = np.maximum((w[dn] * e).sum(1), .3) + (load[dn] * hc[dn] * np.maximum(np.sin(a[dn] - lim[dn]), .05) / J[dn]) * dt
            na = np.minimum(a[dn] + wa * dt, np.pi / 2)
            w[dn], th[dn] = e * np.where(na < np.pi / 2, wa, 0)[:, None], e * na[:, None]
        q = q + np.where(free[:, None], 0, v * dt)
        if m > 1:                                                                         # neighbours
            D = q[:, None] - q[None]
            l = np.linalg.norm(D, axis=2) + np.eye(m) * 9
            into = rad[:, None] + rad[None] - l
            into = np.where((into > 0) & ~free[:, None] & ~free[None], into, 0)
            if into.any():
                e = D / l[..., None]
                q = q + (e * into[..., None] * .5).sum(1)
                rel = ((v[:, None] - v[None]) * e).sum(2)
                v = v - (e * (np.minimum(rel, 0) * (into > 0) * .6)[..., None]).sum(1)
        if edge is not None:
            over = (np.linalg.norm(q, axis=1) > edge) if np.isscalar(edge) else (np.abs(q) > np.asarray(edge)).any(1)
            for k in np.flatnonzero(over & ~free):
                free[k] = True
                ev.append((round(float(c.t[i]), 2), int(k), "falls"))
                vel = np.gradient(P[max(i - 2, 0):i + 3], dt, axis=0)[min(i, 2)] if n > 3 else np.zeros(3)
                W[k], U[k] = P[i] + R[i] @ loc[k], vel + R[i] @ np.r_[v[k], 0]
                o = q[k] / (np.linalg.norm(q[k]) + 1e-9)
                wq[k] = w[k] + o * 3.5                                                   # the rim holds its inner side a moment longer
        if free.any():
            U[free] += G * dt
            W[free] += U[free] * dt
            th[free] += wq[free] * dt
        a = np.linalg.norm(th, axis=1)
        e = np.where((a > 1e-9)[:, None], th / (a[:, None] + 1e-12), np.array([1., 0]))
        ax = np.stack([-e[:, 1], e[:, 0], 0 * a], 1)                                      # it turns about the line across its lean
        K = np.zeros((m, 3, 3))
        K[:, 0, 2], K[:, 1, 2], K[:, 2, 0], K[:, 2, 1] = ax[:, 1], -ax[:, 0], -ax[:, 1], ax[:, 0]
        T = np.eye(3) + np.sin(a)[:, None, None] * K + (1 - np.cos(a))[:, None, None] * (K @ K)
        rim = np.c_[e * rad[:, None], 0 * a]                                             # and about the edge of its foot, not its middle
        mid = np.c_[q, 0 * a] + rim - np.einsum("kij,kj->ki", T, rim)
        oP[i] = np.where(free[:, None], W, P[i] + mid @ R[i].T)
        oR[i] = R[i] @ T
        oL[i] = np.degrees(a)
    return dict(P=oP, R=oR, lean=oL, events=ev)


def slosh(c, P, R, radius, deep, rim=.02, thick=0., seed=0):
    """The surface of a liquid in a cup, a bowl, a tank that is carried. radius, deep: of the liquid; rim: how far the vessel goes on above it; thick 0 water, 1 syrup.
    It swings like a pendulum (a glass three to four times a second, a bucket under two), late against the vessel, and dies slowly. Returns N (n, 3): the surface's normal in the world, high (n,): how far up the wall it stands in metres, spills [(second, direction)]: where it goes over the rim."""
    a = _acc(np.asarray(P, float), c.dt)
    k = 1.84 / radius
    w2 = 9.81 * k * np.tanh(k * deep)
    z = .035 + .5 * thick
    f = a[:, :2] / 9.81
    s, v = np.zeros(2), np.zeros(2)
    out, w = np.zeros((len(c.t), 2)), np.sqrt(w2)
    for i in range(len(c.t)):
        v += (w2 * (-f[i] - s) - 2 * z * w * v - .8 * w * np.linalg.norm(s) * v) * c.dt     # large swings break and lose more
        s += v * c.dt
        out[i] = s
    up = np.asarray(R)[:, :, 2]
    tilt = out + up[:, :2] / up[:, 2:]                                                  # slope of the water against the vessel's own rim
    high = radius * np.linalg.norm(tilt, axis=1)
    N = np.concatenate([out, np.ones((len(out), 1))], 1)
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    over = high > rim
    first = np.flatnonzero(over & ~np.r_[False, over[:-1]])
    return N, high, [(round(float(c.t[i]), 2), tuple(np.round(-tilt[i] / np.linalg.norm(tilt[i]), 2))) for i in first]


def clear(P, R, outline, bodies, say=True):
    """Does a tray, a box, a wheel go into the one who carries it? outline: (k, 3) points round the thing in its own directions (add the middle of a large face); bodies as for move.through: {name: (from (n, 3), to (n, 3), radius)}. Returns the list of (name, first frame, last frame, how deep)."""
    X = P[:, None] + np.einsum("nij,kj->nki", R, np.asarray(outline, float))
    bad = []
    for name, (a, b, r) in bodies.items():
        ab = (b - a)[:, None]
        t = np.clip(((X - a[:, None]) * ab).sum(2) / np.maximum((ab ** 2).sum(2), 1e-12), 0, 1)
        d = (r - np.linalg.norm(X - a[:, None] - t[..., None] * ab, axis=2)).max(1)
        for i, j in move._runs(d > .004):
            bad.append((name, i, j - 1, round(float(d[i:j].max()), 3)))
    if say:
        print("carry.clear:", "PASS" if not bad else "; ".join(f"{k} {1000 * d:.0f} mm deep, frames {i}-{j}" for k, i, j, d in bad))
    return bad
