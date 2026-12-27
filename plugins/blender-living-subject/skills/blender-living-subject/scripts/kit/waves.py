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


def foam(x, y, H, fps, start=2., thin=.8, thick=4., flow=(0., 0.), depth=.3):
    """How much foam lies on the water, (frames, len(y), len(x)), 0 to 1. Nothing is painted: it is born where the water is squeezed together AND moves fast, drifts with it, and dies. H: heights from `pool`, or any moving surface of your own on the same grid.
    start: squeeze times speed (m/s2) at which it begins; lower for soapy, salt or dirty water, which foams sooner. thin, thick: seconds a thin veil and a dense raft live; a raft lasts longer, so a sheet tears into holes and strings, which noise never shows.
    flow: metres a second of a current that carries it. Drawing it: a little foam only lightens the water, the water's own colour shows through; only what is piled up is white and rough. Bubbles sit IN the water, caps and not pearls."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    H = np.asarray(H, float)
    d = x[1] - x[0]
    n, ny, nx = H.shape
    KX, KY = np.meshgrid(2 * np.pi * np.fft.rfftfreq(nx, d), 2 * np.pi * np.fft.fftfreq(ny, d))
    k = np.hypot(KX, KY)
    k1 = np.where(k > 0, k, 1)
    c = np.where(k > 0, 1 / np.tanh(np.maximum(k1 * depth, 1e-6)), 0)
    up = np.gradient(H, 1 / fps, axis=0) if n > 1 else np.zeros_like(H)
    J, I = np.meshgrid(np.arange(ny), np.arange(nx), indexing="ij")
    F, out = np.zeros((ny, nx)), np.zeros((n, ny, nx), np.float32)
    back = lambda a: np.fft.irfft2(a, s=(ny, nx))
    for t in range(n):
        w = np.fft.rfft2(up[t])
        u, v = back(-1j * KX / k1 * c * w), back(-1j * KY / k1 * c * w)                    # the surface runs together where it rises
        squeeze = np.maximum(back(k * c * w), 0)
        born = np.maximum(squeeze * np.sqrt(u * u + v * v + up[t] ** 2) / start - 1, 0)
        a = np.clip(I - (u + flow[0]) / fps / d, 0, nx - 1.001)
        b = np.clip(J - (v + flow[1]) / fps / d, 0, ny - 1.001)
        i, j = a.astype(int), b.astype(int)
        p, q = a - i, b - j
        F = (F[j, i] * (1 - p) + F[j, i + 1] * p) * (1 - q) + (F[j + 1, i] * (1 - p) + F[j + 1, i + 1] * p) * q
        F = F * np.exp(-1 / fps / (thin + (thick - thin) * np.clip(F, 0, 1) ** 2))
        F = 1 - (1 - F) * np.exp(-3. * born / fps)
        out[t] = F
    return out


def spray(hits, fps, frames, level=0., much=1., seed=0):
    """Drops thrown up where something strikes the water. hits: [(second, (x, y), radius of what struck, its speed in m/s)]. How many, how fast and how high all come from the blow: a slow dip throws nothing.
    Every drop has its own size and so its own drag from the air: large ones fly on, small ones stop short and sink, which opens the splash into a fan. Equal drops keep it a ring that moves as one piece, the mark of a computer.
    Returns places (frames, drops, 3), radii (drops,), and `drops` for `pool`, so each one leaves its ring where it falls. Before and after its flight a drop lies under the water."""
    g = np.random.default_rng(seed)
    P, r, land, sub = [], [], [], 8
    for at, (a, b), big, fast in hits:
        n = int(much * 90 * np.clip((fast - .6) / 2., 0, 3) * np.clip(big / .05, .1, 6))     # under about .6 m/s water closes without a drop
        for _ in range(n):
            s = float(np.clip(np.exp(g.normal(np.log(.0011), .55)), .0003, .006))
            turn, lift, q = g.uniform(0, 7), np.radians(g.normal(64, 10)), fast * g.uniform(.25, 1.)
            v = q * np.array([np.cos(turn) * np.cos(lift), np.sin(turn) * np.cos(lift), np.sin(lift)])
            p = np.array([a + big * np.cos(turn), b + big * np.sin(turn), level])
            z, off, way = level - 8 * s, at + abs(g.normal(0, .02)), np.empty((frames, 3))
            way[:] = [p[0], p[1], z]
            t0, done = int(np.ceil(off * fps)), False
            p = p + v * max(t0 / fps - off, 0)
            for t in range(max(t0, 0), frames):
                way[t] = p if not done else (p[0], p[1], z)
                for _ in range(sub if not done else 0):
                    v = v - (np.array([0, 0, G]) + 2.25e-4 / s * np.linalg.norm(v) * v) / fps / sub      # drag of a ball in air: .5 x its cross-section, over its weight
                    p = p + v / fps / sub
                    if p[2] < level and v[2] < 0:
                        done = True
                        land.append(((t + 1) / fps, (float(p[0]), float(p[1])), s))
                        break
            P.append(way)
            r.append(s)
    return (np.stack(P, 1) if P else np.empty((frames, 0, 3))), np.array(r), land


def flung(places, fps, floor=0., holds=6., much=1., size=.0012, dry=.35, seed=0):
    """Water thrown off by a thing that shakes, spins or stops short: a wet dog, hair, an umbrella, a wheel, a brush, a hand. places: (frames, n, 3) metres, points of its wet outside (tips of the locks, the rim). Drops let go where the pull out of the curve is more than `holds` times their weight (fur and hair about 6, smooth things 2),
    and then fly STRAIGHT ON the way that point was moving: a tangent, never outward from the middle. dry: seconds of such pull until a point has lost about two thirds of its water, so the first swings throw most. size: usual radius of a drop.
    Returns places (frames, drops, 3), radii, born (the frame each one lets go), lands [(second, (x, y), radius)] for `marks`, spots or `pool`. Before and after its flight a drop lies under the floor. They are seen only against something dark with the light behind them."""
    x, g, sub = np.asarray(places, float), np.random.default_rng(seed), 6
    n, m = x.shape[:2]
    v = np.gradient(x, 1 / fps, axis=0)
    pull = np.linalg.norm(np.gradient(v, 1 / fps, axis=0) + np.array([0, 0, G]), axis=2) / G
    water, P, R, born, lands = np.ones(m), [], [], [], []
    for i in range(1, n - 1):
        loss = water * (1 - np.exp(-np.clip(pull[i] / holds - 1, 0, 3) / fps / dry))
        water = water - loss
        for j in np.repeat(np.arange(m), g.poisson(loss * 14 * much)):
            s = float(np.clip(np.exp(g.normal(np.log(size), .5)), .0003, .005))
            p, w = x[i, j].copy(), v[i, j] * g.uniform(.85, 1.05) + g.normal(0, .06 * np.linalg.norm(v[i, j]) + 1e-9, 3)
            way = np.tile([p[0], p[1], floor - 8 * s], (n, 1))
            for f in range(i, n):
                way[f] = p
                for _ in range(sub):
                    w = w - (np.array([0, 0, G]) + 2.25e-4 / s * np.linalg.norm(w) * w) / fps / sub
                    p = p + w / fps / sub
                if p[2] < floor:
                    lands.append(((f + 1) / fps, (float(p[0]), float(p[1])), s))
                    break
            P.append(way)
            R.append(s)
            born.append(i)
    return (np.stack(P, 1) if P else np.empty((n, 0, 3))), np.array(R), np.array(born, int), lands


def wet(touched, fps, film=6., dark=600., before=None):
    """What water leaves behind. touched: (frames, ...) true or 0 to 1, where water lies on a thing on each frame (for a shore: H + level > ground). Returns (film, dark), same shape, 0 to 1.
    film: the shine, gone in seconds as it runs off. dark: the soaked colour, which stays for minutes to hours on stone, sand, wood and cloth: in a short film it only ever grows, and its edge is the highest reach of the water. film, dark: seconds until about a
    third is left, one number or one for each place (hollows keep it longer, ridges and thin edges dry first). Glazed, metal, plastic: no dark at all, only film and beads. before: how dark each place was at the start."""
    T = np.clip(np.asarray(touched, float), 0, 1)
    a, b = np.exp(-1 / fps / np.asarray(film, float)), np.exp(-1 / fps / np.asarray(dark, float))
    A, B = np.zeros_like(T), np.zeros_like(T)
    x, y = np.zeros(T.shape[1:]), np.zeros(T.shape[1:]) if before is None else np.asarray(before, float) * 1.
    for t in range(len(T)):
        x, y = np.maximum(T[t], x * a), np.maximum(T[t], y * b)
        A[t], B[t] = x, y
    return A, B


def stream(depth=.03, speed=.5, half=.12, fall=.02, ripple=.004, stones=(), seed=0):
    """Water that runs along x: a gutter, a brook, a wake behind a ship. Returns (height, flow): height(x, y, t) in metres, flow(x, y, t) -> (u, v) in m/s; use both for the surface you draw AND for what floats on it, so that they agree.
    half: half the width; the middle runs fastest, the edge almost stands. fall: how much it drops for each metre. stones: list of (x, y, r): the water piles up before each, splits, and stands in waves behind it."""
    r = np.random.default_rng(seed)
    K = [(2 * np.pi / l, r.uniform(-.7, .7), r.uniform(0, 6.3)) for l in depth * np.array([2.2, 3.1, 4.3, 6.1, 8.7])]

    def flow(x, y, t):
        x, y = np.asarray(x, float), np.asarray(y, float)
        u = speed * np.clip(1 - (np.abs(y) / half) ** 2.6, .06, 1) * (1 + .10 * np.sin(1.7 * t + 9 * x))
        v = speed * .10 * np.sin(6 * x / max(half, 1e-3) * .5 - 1.3 * t) * np.clip(1 - np.abs(y) / half, 0, 1)
        for a, b, q in stones:
            dx, dy = x - a, y - b
            d2 = np.maximum(dx * dx + dy * dy, q * q)
            u = u - speed * q * q * (dx * dx - dy * dy) / d2 ** 2                        # it parts before the stone and closes behind it
            v = v - speed * q * q * 2 * dx * dy / d2 ** 2
            behind = np.exp(-(dy / (.9 * q)) ** 2) * np.exp(-np.clip(dx, 0, None) / (5 * q)) * (dx > 0)
            u = u * (1 - .85 * behind)
        return u, v

    def height(x, y, t):
        x, y = np.asarray(x, float), np.asarray(y, float)
        h = -fall * x
        for k, a, f in K:                                                               # short waves carried along by the water, slower than it
            h = h + ripple / 2.4 * np.sin(k * (x * np.cos(a) + y * np.sin(a) - .72 * speed * t) + f)
        for a, b, q in stones:
            dx, dy = x - a, y - b
            rise = speed ** 2 / 19.62
            h = h + 1.2 * rise * np.exp(-((dx + q) ** 2 + dy ** 2) / (.8 * q) ** 2)
            lam = 2 * np.pi * speed ** 2 / 9.81                                           # waves that stand still in running water have this length
            h = h + .9 * rise * np.exp(-np.clip(dx - q, 0, None) / (3 * lam + q)) * (dx > q * .5) * np.cos(2 * np.pi * (np.hypot(dx, dy) - q) / max(lam, .01)) * np.exp(-(dy / (np.abs(dx) * .5 + q)) ** 2)
        return h
    return height, flow


def afloat(height, flow, size, seconds, fps, at=(0, 0), heading=0., weighs=.3, wind=(0, 0), stones=(), bank=None, drinks=0., sub=8, v0=None):
    """What a floating thing does: it is lifted, tipped and carried by the water under it, late, by its own weight, and turned when bow and stern lie in water of different speed.
    height, flow: from stream(), or your own functions of (x, y, t). size: length, width, height in metres. weighs: share of its height that lies under water when it is quiet (paper boat .1, full bottle .9). wind: m/s on the part above water. bank: half the width it can go; stones: (x, y, r) it knocks against.
    drinks: share of its height it sinks deeper by the end (soaked paper, a leak). Returns dict: P (frames, 3) the middle of its waterline, R (frames, 3, 3) with columns bow, left, up; under (frames,) deepest share of the hull under water; hits: [(frame, where)]."""
    L, W, H = size
    gx, gy = [k.ravel() for k in np.meshgrid(np.linspace(-.42, .42, 5) * L, np.linspace(-.38, .38, 3) * W, indexing="ij")]
    p = np.array([*at, 0.], float)
    d0 = weighs * H
    p[2] = np.mean(height(p[0] + gx, p[1] + gy, 0.))
    yaw, pitch, roll = np.deg2rad(heading), 0., 0.
    u, v = flow(p[0], p[1], 0.)
    s = np.array([u, v, 0.]) if v0 is None else np.r_[v0, 0.][:3]
    wy = wp = wr = 0.
    h, g = 1 / fps / sub, 9.81
    n = int(round(seconds * fps))
    P, R, under, hits = [], [], [], []
    for i in range(n):
        cy, sy, cp, sp, cr, sr = np.cos(yaw), np.sin(yaw), np.cos(pitch), np.sin(pitch), np.cos(roll), np.sin(roll)
        bow = np.array([cy * cp, sy * cp, sp])
        left = np.array([-sy * cr - cy * sp * sr, cy * cr - sy * sp * sr, cp * sr])
        P.append(p.copy())
        R.append(np.stack([bow, left, np.cross(bow, left)], 1))
        deep = 0.
        for q in range(sub):
            t = i / fps + q * h
            d = d0 * (1 + 0 * t) + drinks * H * t / seconds
            c, z = np.cos(yaw), np.sin(yaw)
            x, y = p[0] + gx * c - gy * z, p[1] + gx * z + gy * c
            w = height(x, y, t) - (p[2] + gx * np.sin(pitch) + gy * np.sin(roll)) + d       # how deep each place lies
            deep = max(deep, float(w.max() / H))
            wet = np.clip(w, 0, H) / max(d, 1e-4)
            lift = g * (wet - 1)
            mass = 1.6                                                                     # it also has to move the water beside it
            s[2] += (lift.mean() / mass - 2 * .28 * np.sqrt(g / max(d, .004) / mass) * (s[2] - (np.mean(height(x, y, t + h)) - np.mean(height(x, y, t))) / h)) * h
            k = np.sqrt(g / max(d, .004) / mass)
            wp += ((lift * gx).mean() / (L * L * .11 * mass) - 2 * .25 * k * wp) * h
            wr += ((lift * gy).mean() / (W * W * .11 * mass) - 2 * .16 * k * wr) * h
            u, v = flow(x, y, t)
            a = np.array([np.mean(u), np.mean(v)]) - s[:2]
            f, l = a @ (c, z), a @ (-z, c)
            tau = np.sqrt(L * max(d, .004)) / .35                                          # metres of water that must pass before it goes along: longer along the hull than across
            f, l = f * (.35 + abs(f)) / tau, 3 * l * (.35 + abs(l)) / tau
            air = np.array(wind, float) - s[:2]
            s[:2] += (np.array([c * f - z * l, z * f + c * l]) + .0012 * .9 * np.hypot(*air) * air * (H - min(d, H)) / (L * max(d, .004)) * 2) * h
            spin = np.mean((u - u.mean()) * -(gx * z + gy * c) + (v - v.mean()) * (gx * c - gy * z)) / np.mean(gx ** 2 + gy ** 2)
            wy += (spin - wy) * min(1, h * 3 * max(abs(np.mean(u)), .1) / L)
            g_ = np.array([-(height(p[0] + .02, p[1], t) - height(p[0] - .02, p[1], t)), -(height(p[0], p[1] + .02, t) - height(p[0], p[1] - .02, t))]) / .04
            s[:2] += g * np.clip(g_, -.3, .3) * .5 * h
            p += s * h
            yaw, pitch, roll = yaw + wy * h, pitch + wp * h, roll + wr * h
            for a_, b_, q_ in stones:
                e = np.array([gx * c - gy * z + p[0] - a_, gx * z + gy * c + p[1] - b_]).T
                m = np.linalg.norm(e, axis=1)
                j = m.argmin()
                if m[j] < q_:
                    o = e[j] / (m[j] + 1e-9)
                    arm = np.array([gx[j] * c - gy[j] * z, gx[j] * z + gy[j] * c])
                    p[:2] += o * (q_ - m[j])
                    into = min(0., (s[:2] + wy * np.array([-arm[1], arm[0]])) @ o)
                    J = -1.25 * into / (1 + (arm[0] * o[1] - arm[1] * o[0]) ** 2 / (L * L / 10))
                    s[:2] += o * J
                    wy += J * (arm[0] * o[1] - arm[1] * o[0]) / (L * L / 10)
                    if into < -.02:
                        hits.append((i, (float(a_), float(b_))))
            if bank is not None:
                yy = gx * z + gy * c
                j = np.argmax(np.abs(p[1] + yy))
                over = abs(p[1] + yy[j]) - bank
                if over > 0:
                    o = -np.sign(p[1] + yy[j])
                    arm = gx[j] * c - gy[j] * z
                    p[1] += o * over
                    into = min(0., (s[1] + wy * arm) * o)
                    J = -1.2 * into / (1 + arm ** 2 / (L * L / 10))
                    s[1] += o * J
                    s[0] *= 1 - min(.5, 4 * h)
                    wy += J * arm * o / (L * L / 10)
                    if into < -.02:
                        hits.append((i, "bank"))
        under.append(deep)
    return dict(P=np.array(P), R=np.array(R), under=np.array(under), hits=sorted(set(hits), key=lambda k: k[0]))


def thread(seconds, fps, top, floor, r, speed=.12, thick=1., melt=1.2, seed=0, g=9.81):
    """Honey, syrup, caramel, thick paint, melted chocolate falling in one string: metres, seconds. top: (3,) the mouth; floor: height it lands on; r: radius of the string at the mouth; speed: how fast it leaves. thick: 0 oil, .5 syrup, 1 honey, 2 cold honey.
    A thick string gets thin as it speeds up and does not break; just above the heap it cannot fold straight down, so it winds itself up: small quick coils, always the same way round, that lie on each other like rope, stand a moment and sink into the mass (`melt`: seconds). Thin liquids do not coil, they run away in rings.
    Returns one dict a frame: line (n, 3) from the mouth to the newest coil and on through those still to be seen, r (n,), heap (radius, height) of the mound under it, whose volume is all that has fallen. Skin: `Flesh().rope(line, r)` melted into a flat `ball` for the heap."""
    g_, top = np.random.default_rng(seed), np.asarray(top, float)
    nu = np.interp(thick, [0, .5, 1, 2], [1e-4, 1e-3, 8e-3, 4e-2])                         # how thick it is, m2 a second
    out, drop0 = [], max(top[2] - floor, 1e-6)

    def fall(s):                                                                          # it falls freely, but a thick one has to be pulled long first
        s = np.maximum(s, 1e-9)
        free, held = np.sqrt(speed ** 2 + 2 * g * s) - speed, g * s * s / (6 * nu)
        return speed + free * held / (free + held)
    way = np.linspace(0, drop0, 400)
    when = np.r_[0, np.cumsum(np.diff(way) / fall((way[1:] + way[:-1]) / 2))]
    v_end, tau = float(fall(drop0)), when[-1]                                             # tau: when the first of it lands
    a_end = r * np.sqrt(speed / v_end)
    wide = a_end * (3.2 + 1.3 * min(thick, 2.)) * (thick >= .3)
    turn = v_end / max(wide, 1e-9) if wide else 0.
    if turn / 6.28 > fps / 3:
        print(f"waves.thread: {turn / 6.28:.0f} coils a second at {fps} frames: the film cannot show them, they will flicker or turn backwards. Pour from lower, a thicker string, or in slow motion")
    slow = g_.uniform(0, 6.28, 2)
    drift = lambda q: 1 + .12 * np.sin(2.1 * q + slow[0]) + .08 * np.sin(5.3 * q + slow[1])   # no coil is as wide as the last
    angle = lambda q: turn * q + .25 * np.sin(1.7 * q + slow[1])
    for i in range(int(round(seconds * fps))):
        q = i / fps
        reach = np.interp(q, when, way)
        old = max(q - tau, 0.)
        V = np.pi * r * r * speed * old
        flat = .55 / (1 + .9 * old / melt) ** .35 * (.5 + .5 * min(thick, 1.)) + .04      # height against radius: it stands, then spreads
        R = (V / (.5 * np.pi * flat)) ** (1 / 3) if V > 0 else 0.
        H = flat * R
        zone, ground = 3.5 * wide, floor + H
        z = np.linspace(top[2], max(top[2] - reach, ground), 60)
        s = top[2] - z
        up = np.clip(1 - (z - ground) / max(zone, 1e-9), 0, 1) ** 2 if wide and old > 0 else np.zeros(60)
        L = np.c_[top[0] + wide * drift(q) * up * np.cos(angle(q)), top[1] + wide * drift(q) * up * np.sin(angle(q)), z]
        A = r * np.sqrt(speed / fall(s))
        if wide and old > 0:                                                             # what has just been laid down
            back = np.linspace(0, min(old, melt), 1 + int(64 * min(turn * min(old, melt) / 6.28, 12)))[1:]
            if len(back):
                k = back / melt
                S = q - back
                w = wide * drift(S) * (1 + .5 * k)
                sink = -2.2 * a_end * back * turn / 6.28 * (1 - .75 * k)                  # each turn lies on the one before, pressed flatter with age
                sink = np.maximum(sink, -2.2 * a_end * 4) - 1.5 * a_end * k
                L = np.r_[L, np.c_[top[0] + w * np.cos(angle(S)), top[1] + w * np.sin(angle(S)), ground + sink]]
                A = np.r_[A, a_end * (1 - .55 * k)]
        out.append(dict(line=L, r=A, heap=(float(R), float(H)), coil=float(wide), turns=float(turn / 6.28)))
    return out
