"""Fire, smoke, steam, dust and blasts: gas that is pushed, rises because it is hot, rolls over itself, cools and thins out. And what a hit throws: debris, sparks, a ring of dust, the shake. numpy only, metres and seconds.
Gas is moved by a small solver, not by keys: feed it where and when something burns or bursts, it does the rest. picture() shows it at once; volumes go to Blender with save()."""
import numpy as np


def _at(F, x, y, z):
    """Values of the fields F (k, nx, ny, nz) between the grid's points."""
    s = F.shape[1:]
    x, y, z = np.clip(x, 0, s[0] - 1.001), np.clip(y, 0, s[1] - 1.001), np.clip(z, 0, s[2] - 1.001)
    i, j, k = x.astype(np.int32), y.astype(np.int32), z.astype(np.int32)
    a, b, c = (x - i).astype(np.float32), (y - j).astype(np.float32), (z - k).astype(np.float32)
    q = (i * s[1] + j) * s[2] + k
    G = F.reshape(len(F), -1)
    n = s[1] * s[2]
    lo = (G[:, q] * (1 - c) + G[:, q + 1] * c) * (1 - b) + (G[:, q + s[2]] * (1 - c) + G[:, q + s[2] + 1] * c) * b
    q = q + n
    hi = (G[:, q] * (1 - c) + G[:, q + 1] * c) * (1 - b) + (G[:, q + s[2]] * (1 - c) + G[:, q + s[2] + 1] * c) * b
    return lo * (1 - a) + hi * a


class Gas:
    def __init__(s, low, high, step, rise=9., weight=.4, cools=1.6, fades=.25, curl=.35, wind=(0, 0, 0), ground=None, seed=0):
        """low, high: corners of the box in metres (leave room: gas stops at the walls); step: size of a cell; 60 x 60 x 90 cells take about a quarter second a step.
        rise: upward pull in m/s2 of the hottest gas (flame 15, fireball 9, steam 4, cold dust 0); weight: how much smoke or dust pulls down. cools, fades: share a second that heat and smoke lose. curl: how much of the small rolling is given back (0 soft steam, .35 fire, .7 a violent blast). ground: height of the floor."""
        s.low, s.step = np.asarray(low, float), float(step)
        s.n = np.maximum(((np.asarray(high, float) - s.low) / step).astype(int), 8)
        good = np.array(sorted(2 ** a * 3 ** b * 5 ** c for a in range(1, 10) for b in range(5) for c in range(3)))
        s.n = np.array([good[good >= q][0] for q in s.n])                                   # sizes that are quick to solve
        s.F = np.zeros((2, *s.n), np.float32)                                              # heat 0..1 and more, smoke
        s.V = np.zeros((3, *s.n), np.float32)
        s.rise, s.weight, s.cools, s.fades, s.curl, s.wind, s.ground = rise, weight, cools, fades, curl, np.asarray(wind, float), ground
        s.grid = np.stack(np.meshgrid(*[np.arange(k, dtype=np.float32) for k in s.n], indexing="ij"))
        k = [np.fft.fftfreq(s.n[0]) * 2 * np.pi, np.fft.fftfreq(s.n[1]) * 2 * np.pi, np.fft.rfftfreq(s.n[2]) * 2 * np.pi]
        s.k = [np.sin(q).astype(np.float32) for q in np.meshgrid(*k, indexing="ij")]
        s.k2 = np.maximum(sum(q * q for q in s.k), 1e-6)
        s.soft = np.prod([np.cos(q / 2) ** 2 for q in np.meshgrid(*k, indexing="ij")], axis=0).astype(np.float32)
        s.r = np.random.default_rng(seed)
        edge = np.minimum.reduce([np.minimum(g, m - 1 - g) for g, m in zip(s.grid, s.n)])
        s.wall = np.clip(edge / 4, 0, 1)
        if ground is not None:
            z = s.low[2] + s.grid[2] * step
            s.floor = z < ground + step * .5
            s.wall = np.where(z < ground + 5 * step, np.clip(np.minimum.reduce([np.minimum(g, m - 1 - g) for g, m in zip(s.grid[:2], s.n[:2])]) / 4, 0, 1), s.wall)
        else:
            s.floor = None

    def feed(s, at, r, heat=1., smoke=.6, push=(0, 0, 0), burst=0., rough=.5, h=1.):
        """Put burning or bursting gas into a ball at `at` with radius r, now. push: m/s it is thrown with. burst: m/s outward from the middle (a blast). rough: how uneven the ball is. h: how much of it (use the time step times a rate for a steady source)."""
        c = (np.asarray(at, float) - s.low) / s.step
        m = r / s.step * (1 + rough) + 3
        box = tuple(slice(int(np.clip(q - m, 0, n - 1)), int(np.clip(q + m, 0, n - 1)) + 1) for q, n in zip(c, s.n))                     # only the cells it can reach
        F, V = s.F[(slice(None), *box)], s.V[(slice(None), *box)]
        d = [g - q for g, q in zip(s.grid[(slice(None), *box)], c)]
        l = np.sqrt(sum(q * q for q in d)) + 1e-6
        a = [s.r.normal(size=3) for _ in range(5)]
        lump = sum(np.sin((d[0] * k[0] + d[1] * k[1] + d[2] * k[2]) / l * (2 + i) + i * 1.7 + 9 * k[0]) for i, k in enumerate(a)) / 2.6
        R = r / s.step * (1 + rough * .5 * lump)
        w = np.clip((R - l) / max(1.5, .35 * r / s.step) + .5, 0, 1).astype(np.float32)
        k = min(1., h)
        F[0] += np.maximum(heat - F[0], 0) * w * k
        F[1] += np.maximum(smoke - F[1], 0) * w * k
        g = np.clip(1 - np.exp(-3 * k), 0, 1)
        for q in range(3):
            V[q] += ((push[q] + burst * d[q] / l * np.clip(l / np.maximum(R, 1), 0, 1) * (1 + rough * lump)) - V[q]) * w * g

    def hold(s, at, r, v=(0, 0, 0), heat=1., smoke=.2, h=1., licks=9., spin=2.):
        """A fire that belongs to something that moves (a ball between two hands, a torch, a burning arrow): call it every time step instead of feed. It goes with v (m/s, of whatever holds it) and turns in itself (spin, m/s at its rim);
        what the wind of the move leaves behind has no fuel and dies within 1 / licks seconds: short tongues, never a copy of the ball where it was."""
        at = np.asarray(at, float)
        s.feed(at, r, heat, smoke, v, h=h, rough=.6)
        c = (at - s.low) / s.step
        d = [(g - q) * s.step for g, q in zip(s.grid, c)]
        l = np.sqrt(sum(q * q for q in d))
        out = np.clip((l - r) / r, 0, 1)
        s.F[0] *= np.exp(-h * licks * out)
        s.F[1] *= np.exp(-h * licks * .6 * out)
        w = np.clip(1.4 - l / r, 0, 1)
        k = 1 - np.exp(-12 * h)
        whirl = (-d[1] * spin / r, d[0] * spin / r, 0 * l)
        for q in range(3):
            s.V[q] += (v[q] + whirl[q] - s.V[q]) * w * k

    def go(s, h, swell=0.):
        """One time step. swell: how fast hot gas grows (1/s): a blast's first tenth of a second 6 to 15, a flame 1."""
        V, F, dx = s.V, s.F, s.step
        back = s.grid - V * (h / dx)
        mid = _at(V, *(s.grid - V * (.5 * h / dx)))
        back = s.grid - mid * (h / dx)
        N = _at(np.concatenate([F, V]), *back)
        F, V = N[:2], N[2:]
        F[0] *= np.exp(-h * s.cools * (.4 + F[0]))                                          # the hottest cools fastest
        F[1] *= np.exp(-h * s.fades)
        V[2] += h * (s.rise * F[0] - s.weight * F[1])
        if s.curl:
            g = lambda a, q: (np.roll(a, -1, q) - np.roll(a, 1, q)) * (.5 / dx)
            w = np.stack([g(V[2], 1) - g(V[1], 2), g(V[0], 2) - g(V[2], 0), g(V[1], 0) - g(V[0], 1)])
            m = np.sqrt((w ** 2).sum(0)) + 1e-6
            e = np.stack([g(m, q) for q in range(3)])
            e /= np.sqrt((e ** 2).sum(0)) + 1e-3
            live = np.clip(F.sum(0) * 4, 0, 1)
            V += h * s.curl * dx * 8 * live * np.cross(e, w, axis=0)
        V += (s.wind[:, None, None, None] - V) * (1 - np.exp(-h * .5)) * np.any(s.wind != 0)
        V *= s.wall * np.exp(-.12 * h)
        if s.floor is not None:
            V[2] = np.where(s.floor, np.maximum(V[2], 0), V[2])
        f = [np.fft.rfftn(q) for q in V]
        src = 0
        if swell:
            src = np.fft.rfftn(swell * np.clip(F[0], 0, 2)) * s.soft
        p = (1j * sum(a * b for a, b in zip(s.k, f)) - src * dx) / -s.k2
        V = np.stack([np.fft.irfftn(a - 1j * b * p, s.n, axes=(0, 1, 2)) for a, b in zip(f, s.k)]).astype(np.float32)
        if s.floor is not None:
            V[2] = np.where(s.floor, np.maximum(V[2], 0), V[2])
        s.V, s.F = V * s.wall, F.astype(np.float32)


def glow(heat):
    """Colour (linear light) of hot gas: dark red, orange, yellow, nearly white. heat 0..1.2. Gas below a fifth is hot but dark: it is smoke by then, and a cloud that stays orange as it thins is the first thing that says 'effect'."""
    h = np.clip((np.asarray(heat, float) - .2) / .8, 0, 1.4)[..., None]
    return np.clip(np.concatenate([h * 1.6, h ** 2.1 * .9, h ** 4.2 * .55], -1), 0, None) * h * 3


def picture(gas, axis=1, dark=9., bright=26., back=.55, light=(-.5, .75)):
    """A quick look along an axis (1 = from the front): fire that shines, smoke that hides and has a lit side. Returns an image (h, w, 3), 0..255."""
    H, S = [np.moveaxis(f, axis, 0) for f in gas.F]
    dx = gas.step
    shade = np.exp(-np.cumsum(S[:, :, ::-1], 2)[:, :, ::-1] * dx * dark * .6)                 # light from above
    T = np.ones(S.shape[1:])
    C = np.zeros((*S.shape[1:], 3))
    for h, d, l in zip(H, S, shade):
        a = 1 - np.exp(-d * dx * dark)
        C += T[..., None] * (a[..., None] * (.07 + .5 * l[..., None]) + glow(h) * dx * bright * .12)
        T = T * (1 - a)
    C += T[..., None] * back
    C = np.clip(1 - np.exp(-1.25 * C), 0, 1) ** (1 / 2.2)
    return (255 * np.moveaxis(C, 0, 1)[::-1]).astype(np.uint8)


def over(im, look, fields, low, step, night=.35, dark=22., bright=26., flash=0., less=3, power=1.):
    """Fire and smoke in a grey picture, in front of and behind what is there, and its light on everything around. im: what grey.Look returned, look: that Look (it remembers depth). fields: gas.F of that frame, low, step: of the gas.
    night: how much of the ordinary light is left. flash: 0..1 light of the burst itself, for its one or two frames."""
    from PIL import Image
    img = np.asarray(im.convert("RGB"), float) / 255
    H, W = look.depth.shape
    r, u, f = look.axes()
    k = look.lens / 36 * max(W, H)
    X, Y = np.meshgrid((np.arange(W) + .5 - W / 2) / k, (np.arange(H) + .5 - H / 2) / k)
    d = f + X[..., None] * r - Y[..., None] * u
    z = np.minimum(look.depth, 60.)
    place = look.eye + d * z[..., None]
    hot = np.clip(fields[0], 0, None) ** 2
    total = float(hot.sum()) * step ** 3
    g = np.stack(np.meshgrid(*[np.arange(n) for n in fields.shape[1:]], indexing="ij")).reshape(3, -1)
    mid = np.asarray(low) + step * (g * hot.ravel()).sum(1) / max(hot.sum(), 1e-9)
    size2 = max(total, 1e-4) ** (2 / 3) + .05
    n = np.cross(np.gradient(place, axis=1), np.gradient(place, axis=0))
    n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-12
    n *= np.sign((n * (look.eye - place)).sum(2, keepdims=True))
    to = mid - place
    l2 = (to ** 2).sum(2)
    lit = power * (18 * total + 6 * flash) / (l2 + size2) * (.25 + .75 * np.clip((n * to).sum(2) / np.sqrt(l2 + 1e-9), 0, 1)) * (look.depth < 60)
    lin = img ** 2.2
    lin = lin * night + lin * lit[..., None] * np.array([1., .55, .22])
    hi = np.asarray(low) + step * (np.array(fields.shape[1:]) - 1)
    D = d[::less, ::less]
    with np.errstate(divide="ignore", invalid="ignore"):
        a, b = (np.asarray(low) - look.eye) / D, (hi - look.eye) / D
    t0, t1 = np.nanmax(np.minimum(a, b), 2).clip(.05), np.nanmin(np.maximum(a, b), 2)
    t1 = np.minimum(t1, z[::less, ::less])
    T, C = np.ones(t0.shape), np.zeros((*t0.shape, 3))
    m = np.flatnonzero((t1 > t0).ravel())
    if len(m):
        N = 64
        Dm, a, h = D.reshape(-1, 3)[m], t0.ravel()[m], ((t1 - t0).ravel()[m]) / N
        Tm, Cm = np.ones(len(m)), np.zeros((len(m), 3))
        for i in range(N):
            q = (look.eye + Dm * (a + h * (i + .5))[:, None] - low) / step
            v = _at(fields, *q.T)
            c = 1 - np.exp(-np.clip(v[1], 0, None) * h * dark * .8)
            up = np.clip(_at(fields, *(q + np.array([-.12, -.10, .20]) / step).T)[1], 0, None)      # smoke shades itself: its lit side is paler
            Cm += Tm[:, None] * (c[:, None] * ((.012 + .062 * np.exp(-3.5 * up))[:, None] + 2.2 * v[0][:, None] ** 2 * np.array([1., .4, .12])) + glow(v[0]) * (h * bright * .10)[:, None])
            Tm *= 1 - c
        T.ravel()[m] = Tm
        C.reshape(-1, 3)[m] = Cm
    big = lambda x: np.asarray(Image.fromarray(x.astype(np.float32)).resize((W, H), Image.BILINEAR))
    T, C = big(T), np.stack([big(C[..., i]) for i in range(3)], 2)
    out = lin * T[..., None] + C
    glare = np.stack([np.asarray(Image.fromarray(np.clip(out[..., i] - .9, 0, 4).astype(np.float32)).resize((W // 24, H // 24), Image.BOX).resize((W, H), Image.BICUBIC)) for i in range(3)], 2)
    out = out + .25 * np.maximum(glare, 0) + flash * .5
    out = np.where(out < .6, out, .6 + .4 * (1 - np.exp(-(out - .6) / .4)))
    return Image.fromarray((np.clip(out, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))


def save(gas, path):
    """For Blender: the two fields as an OpenVDB file (Blender's own Python has the module). Volume Info > heat for the glow, > density for the smoke."""
    import openvdb as vdb
    out = []
    for f, name in zip(gas.F, ("heat", "density")):
        g = vdb.FloatGrid()
        g.copyFromArray(f, tolerance=.003)
        g.transform = vdb.createLinearTransform([[gas.step, 0, 0, 0], [0, gas.step, 0, 0], [0, 0, gas.step, 0], [*gas.low, 1]])
        g.name = name
        out.append(g)
    vdb.write(str(path), grids=out)


def throw(at, n, speed, seconds, fps, away=(0, 0, 1), wide=60., size=(.01, .06), heavy=2400., ground=0., bounce=.3, seed=0, sub=6, v0=(0, 0, 0)):
    """What a hit throws out: pieces that fly, slow in the air by their size (dust stops at once, a brick does not), bounce, roll and lie. speed: m/s of the small ones; large ones start slower. away: main direction, wide: degrees round it.
    Returns dict P (frames, n, 3), R (frames, n, 3, 3), size (n,), rest (n,): second when each lies still (inf: still moving)."""
    r = np.random.default_rng(seed)
    u = r.random(n)
    d = size[0] * (size[1] / size[0]) ** (u ** 2.2)                                       # many small, few large
    a = np.asarray(away, float) / np.linalg.norm(away)
    b = np.cross(a, (1, 0, 0) if abs(a[0]) < .8 else (0, 1, 0))
    b /= np.linalg.norm(b)
    th, ph = np.deg2rad(wide) * np.sqrt(r.random(n)), r.uniform(0, 2 * np.pi, n)
    w = np.cos(th)[:, None] * a + np.sin(th)[:, None] * (np.cos(ph)[:, None] * b + np.sin(ph)[:, None] * np.cross(a, b))
    v = w * (speed * (size[0] / d) ** .35 * np.exp(r.normal(0, .35, n)))[:, None] + np.asarray(v0, float)
    p = np.repeat(np.asarray(at, float)[None], n, 0) + w * d[:, None]
    drag = .75 * 1.2 * 1.05 / (heavy * d)
    ax = r.normal(size=(n, 3))
    ax /= np.linalg.norm(ax, axis=1, keepdims=True)
    om = np.linalg.norm(v, axis=1) / d * r.uniform(.05, .3, n)
    om = np.minimum(om, 60)
    ang = r.uniform(0, 6.28, n)
    rest = np.full(n, np.inf)
    h = 1 / fps / sub
    P, A = [], []
    for i in range(int(round(seconds * fps))):
        P.append(p.copy())
        A.append(ang.copy())
        for q in range(sub):
            t = (i + q / sub) / fps
            on = np.isinf(rest)
            v[on] += (np.array([0, 0, -9.81]) - (drag * np.linalg.norm(v, axis=1))[on, None] * v[on]) * h
            p[on] += v[on] * h
            ang[on] += om[on] * h
            low = on & (p[:, 2] < ground + d * .4)
            if low.any():
                p[low, 2] = ground + d[low] * .4
                fall = -v[low, 2]
                v[low, 2] = np.where(fall > .35, fall * bounce * r.uniform(.5, 1.3, low.sum()), 0)
                keep = np.where(fall > .35, .72, np.exp(-h * 9))
                v[low, :2] *= keep[:, None]
                om[low] = np.linalg.norm(v[low, :2], axis=1) / (d[low] * .5)
                still = np.flatnonzero(low)[(np.abs(v[low, 2]) < .02) & (np.linalg.norm(v[low, :2], axis=1) < .05)]
                rest[still] = t
    A = np.array(A)[..., None, None]
    K = np.zeros((n, 3, 3))
    K[:, 0, 1], K[:, 0, 2], K[:, 1, 0], K[:, 1, 2], K[:, 2, 0], K[:, 2, 1] = -ax[:, 2], ax[:, 1], ax[:, 2], -ax[:, 0], -ax[:, 1], ax[:, 0]
    R = np.eye(3) + np.sin(A) * K + (1 - np.cos(A)) * (K @ K)
    return dict(P=np.array(P), R=R, size=d, rest=rest)


def shake(t, hits, lens, strong=1., sound=340., seed=0):
    """Camera shake (degrees: pan, tilt, roll) for blasts: hits = [(second, place, strength)]; it reaches the lens with the sound, not with the light, is hardest at once and dies in about half a second. Add it to the camera, never to the set."""
    r = np.random.default_rng(seed)
    out = np.zeros((len(t), 3))
    for when, place, much in hits:
        far = np.linalg.norm(np.asarray(place, float) - lens)
        q = t - when - far / sound
        a = strong * much * .9 / (1 + far / 6)
        for k in range(3):
            f = r.uniform(7, 12, 3)
            out[:, k] += np.where(q > 0, a * (.4 if k == 2 else 1) * np.exp(-np.clip(q, 0, 9) / .16) * sum(np.sin(2 * np.pi * g * q) / (j + 1) for j, g in enumerate(f)), 0)
    return out
