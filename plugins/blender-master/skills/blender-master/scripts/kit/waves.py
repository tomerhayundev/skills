"""Still water that is touched: a trunk, a paw, a hull, a finger, rain. Every ring comes from what goes in, moves and comes out, by the law of small waves; nothing is keyed. numpy only, metres and seconds.
Small ripples run ahead of the large ones, a thing drawn through the water leaves a wake, a drop leaves a ring with finer rings outside it. For water that pours or splashes over an edge use the pour tools."""
import numpy as np

G, SKIN = 9.81, 7.3e-5                                                                   # gravity; surface tension over density of water


def pool(x, y, fps, frames, bodies=(), drops=(), depth=.3, calm=1., sub=4, before=1.5, breeze=0., seed=0):
    """Heights of the water, (frames, len(y), len(x)), about 0. x, y: evenly spaced places in metres; a step of a third of the finest ring you want to see (.01 to .015 for a drinking animal, .003 for a cup).
    bodies: [(path (frames, 3), radius)]: the round ends of whatever touches the water, on the film's own frames, z measured from the water; radius a number or per frame. Several balls make a hand, a muzzle, a hull.
    drops: [(second, (x, y), radius of the drop)]: second when it lands. before: seconds of the past, so a thing already in the water at the first frame has its rings out.
    calm: 1 clean water, 3 thick with mud or weed. breeze: height in metres of the small waves that were there before (.0005 is a sheltered pool)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    d = x[1] - x[0]
    m = max(12, int(.12 * max(len(x), len(y))))                                          # a margin that swallows waves, so nothing comes back from the edge of the grid
    X, Y = np.meshgrid(np.arange(-m, len(x) + m) * d + x[0], np.arange(-m, len(y) + m) * d + y[0])
    ny, nx = X.shape
    k = np.hypot(*np.meshgrid(2 * np.pi * np.fft.rfftfreq(nx, d), 2 * np.pi * np.fft.fftfreq(ny, d)))
    w = np.sqrt((G * k + SKIN * k ** 3) * np.tanh(k * depth))
    dt = 1 / fps / sub
    fade = np.exp(-(.25 * calm + 4e-6 * calm * k ** 2 + (k * d / 2.2) ** 8) * dt)
    c, s = np.cos(w * dt) * fade, np.sin(w * dt) * fade
    w1 = np.where(w > 0, w, 1)
    e = np.minimum.reduce([np.arange(nx)[None] + 0 * Y, np.arange(nx)[::-1][None] + 0 * Y, np.arange(ny)[:, None] + 0 * X, np.arange(ny)[::-1][:, None] + 0 * X]) / m
    edge = 1 - .10 * (1 - np.clip(e, 0, 1)) ** 2
    H = np.zeros(k.shape, complex)
    U = np.zeros(k.shape, complex)
    paths = [(np.asarray(p, float), np.broadcast_to(np.asarray(r, float), (len(p),))) for p, r in bodies]

    def under(p, r):                                                                     # how much of a ball stands under the surface, over every place
        q2 = r * r - (X - p[0]) ** 2 - (Y - p[1]) ** 2
        h = np.sqrt(np.maximum(q2, 0))
        return np.clip(np.minimum(h - p[2], 2 * h), 0, None)

    def where(P, t):
        t = float(np.clip(t, 0, len(P[0]) - 1))
        i = min(int(t), len(P[0]) - 2)
        return P[0][i] + (P[0][i + 1] - P[0][i]) * (t - i), P[1][i]
    old = [under(*where(P, 0)) for P in paths]
    out = np.empty((frames, len(y), len(x)), np.float32)
    n0 = int(round(before * fps * sub))
    fell = [False] * len(drops)
    for n in range(-n0, (frames - 1) * sub + 1):
        t = n * dt
        push = 0
        for i, P in enumerate(paths):
            now = under(*where(P, t * fps))
            push = push + .45 * (old[i] - now) if np.any(now) or np.any(old[i]) else push
            old[i] = now
        for i, (at, (a, b), r) in enumerate(drops):
            if not fell[i] and t >= at > t - dt - 1e-9:
                fell[i] = True
                q = ((X - a) ** 2 + (Y - b) ** 2) / (max(2.2 * r, 1.2 * d)) ** 2
                push = push - 1.6 * r * (1 - q) * np.exp(-q)                             # a dent with its rim: no water is lost
        if np.ndim(push):
            H = H + np.fft.rfft2(push)
        H, U = H * c + U / w1 * s, -H * w * s + U * c
        if n % sub == 0:
            h = np.fft.irfft2(H, s=(ny, nx)) * edge
            gy, gx = np.gradient(h, d)
            h = h / np.sqrt(1 + (gx * gx + gy * gy) / .30 ** 2 + (h / (4 * d + .02)) ** 2)     # water steeper than this breaks and loses its height
            H = np.fft.rfft2(h)
            U = np.fft.rfft2(np.fft.irfft2(U, s=(ny, nx)) * edge)
            if n >= 0:
                out[n // sub] = h[m:-m, m:-m]
    if breeze:
        g = np.random.default_rng(seed)
        X, Y = np.meshgrid(x, y)
        for j in range(24):
            K, a = 2 * np.pi / g.uniform(.06, .5), g.normal(.6, .5)
            W, f = np.sqrt((G * K + SKIN * K ** 3) * np.tanh(K * depth)), g.uniform(0, 7)
            out += (breeze / 3.5 * np.cos(K * (np.cos(a) * X + np.sin(a) * Y)[None] - W * np.arange(frames)[:, None, None] / fps + f)).astype(np.float32)
    return out


def sheet(x, y, H, level=0.):
    """The pool as a moving skin: v, f, V for `skinned.Body(name, v, f, V, fps, mat)`."""
    X, Y = np.meshgrid(x, y)
    nx, ny = len(x), len(y)
    i = np.arange((ny - 1) * nx).reshape(ny - 1, nx)[:, :-1].ravel()
    V = np.empty((len(H), nx * ny, 3), np.float32)
    V[..., 0], V[..., 1], V[..., 2] = X.ravel(), Y.ravel(), H.reshape(len(H), -1) + level
    return V[0].copy(), np.stack([i, i + 1, i + nx + 1, i + nx], 1), V


def falling(lets_go, path, fps, frames, level=0., size=.004, seed=0):
    """Drops that let go of something moving (a wet chin, a trunk, a hand, an oar). lets_go: the seconds; path (frames, 3): the place they leave. Each takes that place's own speed with it.
    Returns places (frames, drops, 3), radii (drops,), and `drops` for `pool`. Before it lets go a drop waits inside that place, afterwards it lies under the water: never hide it by moving it far away, a blurred frame draws the way as a streak."""
    g = np.random.default_rng(seed)
    P, t = np.asarray(path, float), np.arange(frames) / fps
    v = np.gradient(P, 1 / fps, axis=0)
    out, r, land = np.repeat(P[:frames, None], len(lets_go), 1), size * g.uniform(.6, 1.25, len(lets_go)), []
    for i, b in enumerate(lets_go):
        at = lambda q: np.array([np.interp(b, t, q[:, j]) for j in range(3)])
        p0, v0 = at(P) + g.normal(0, size, 3), at(v) * .8
        fall = (v0[2] + np.sqrt(max(v0[2] ** 2 + 2 * G * (p0[2] - level), 0))) / G
        a = t - b
        k = (a >= 0) & (a < fall)
        out[k, i] = p0 + v0 * a[k, None] - np.array([0, 0, .5 * G]) * a[k, None] ** 2
        out[a >= fall, i] = np.append((p0 + v0 * fall)[:2], level - 8 * size)
        land.append((b + fall, tuple((p0 + v0 * fall)[:2]), float(r[i])))
    return out, r, land
