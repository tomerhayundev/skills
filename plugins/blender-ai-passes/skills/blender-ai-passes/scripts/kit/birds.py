"""Birds, one or a hundred: they walk and peck, one sees something, they burst up, find each other in the air and wheel round. Numpy only, metres and seconds, for the grey stage; the points go to skinned.Body afterwards.
    B = birds.Flock(places, goes, 5., 24, kind='pigeon', away=(0, 0), seed=1)      places (n, 2) on the ground, goes: the second each one leaves (group.alarm(...)[1]; inf = stays)
    B.shapes(i, eye)                                                                shapes for grey.Look on frame i
One bird that acts alone and near the lens (sits, leaves, lands) wants its own notes: examples/wings.py. How to look at a bird you do not know: experts/motion/travel.md."""
import numpy as np

from . import act, grey

# span, length bill to tail, beats a second when it climbs, cruising speed, height of the body's middle when it stands: metres. A bird not in the list: look up span and length, the beat goes with 1 / length
KIND = dict(sparrow=(.24, .15, 15., 8., .065), pigeon=(.66, .33, 8.5, 13., .150), crow=(.95, .47, 5., 11., .22), gull=(1.25, .42, 4.2, 10., .20), goose=(1.65, .85, 4.4, 15., .42))
UP = np.array([0, 0, 1.])
_u = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)
_ss = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))


def _soft(x, dt, f):
    """Smooth along the first axis, both ways: no lag."""
    k = 1 - np.exp(-6.283 * f * dt)
    y = np.array(x, float)
    for s in (slice(None), slice(None, None, -1)):
        z = y[s]
        for i in range(1, len(z)):
            z[i] = z[i - 1] + (z[i] - z[i - 1]) * k
    return y


class Flock:
    """Everything of every bird on every frame: P the body's middle, R its axes (ahead, right, up), head, face, W and F the wings (act.wing), feet, air (it flies)."""

    def __init__(s, places, goes, seconds, fps, kind="pigeon", away=None, notices=None, round_=None, wheel=8., height=(4., 8.), room=None, speed=.7, busy=.7, seed=0, sub=6):
        """away: point, or function of the second, they get away from. notices: second each lifts its head (group.alarm(...)[0]). round_: the middle of the circle they fly (default: over the place they left), wheel: its radius; None: they go for good.
        height: how high, from and to. speed: share of cruising speed they reach. busy: how much pecking and walking there is before."""
        s.kind = KIND.get(kind, kind)
        span, L, hz, cruise, tall = s.kind
        s.fps, s.L, s.span = fps, L, span
        r = np.random.default_rng(seed)
        p0 = np.asarray(places, float)[:, :2]
        n, dt = len(p0), 1 / fps / sub
        T = int(round(seconds * fps)) * sub
        t = np.arange(T) * dt
        asked = np.asarray(goes, float)
        goes = np.minimum(asked, seconds + 60)                                            # who stays leaves long after the film
        notices = goes - .35 - .3 * r.random(n) if notices is None else np.minimum(np.asarray(notices, float), goes - .16)
        at = away if callable(away) else (lambda q: away)
        room = room or .62 * span
        # ---- on the ground: small acts, each with its own reason and its own pause
        yaw, go, peck, tallness = (np.zeros((T, n)) for _ in range(4))
        for k in range(n):
            y, q = r.uniform(0, 6.283), -r.uniform(0, 1.5)
            yaw[:, k] = y
            while q < seconds:
                what = r.random()
                on = q < notices[k]
                if on and what < .5 * busy + .15:                                         # pecks, two to five times, never evenly
                    for _ in range(r.integers(2, 6)):
                        d = r.uniform(.20, .34) * (L / .33) ** .5
                        peck[:, k] = np.maximum(peck[:, k], np.where((t > q) & (t < q + d) & (t < notices[k]), np.sin(np.pi * np.clip((t - q) / d, 0, 1)) ** .8, 0))
                        q += d + r.exponential(.10) + .03
                else:                                                                     # walks a little, another way than it stood
                    d = r.uniform(.5, 1.6)
                    y2 = y + r.normal(0, .8)
                    a = None if on else at(q)
                    if a is not None:
                        e = p0[k] - np.asarray(a, float)[:2]
                        y2 = np.arctan2(e[1], e[0]) + r.normal(0, .5)
                    y2 = y + (y2 - y + np.pi) % (2 * np.pi) - np.pi
                    yaw[:, k] = np.where(t > q, y2, yaw[:, k])
                    pace = r.uniform(.7, 1.1) * (1. if on else 1.9)
                    go[:, k] = np.where((t > q) & (t < q + d), pace, go[:, k])
                    y, q = y2, q + d
                q += r.exponential(.35 if on else .12)
            tallness[:, k] = _ss(notices[k], notices[k] + .12, t)
        yaw = _soft(yaw, dt, 1.6)
        step = .30 * L
        v = _soft(go, dt, 2.5) * step * 3.4                                              # some three steps a second
        v *= (t[:, None] < goes - .14)
        far = np.cumsum(v, 0) * dt
        ahead = np.stack([np.cos(yaw), np.sin(yaw), 0 * yaw], 2)
        G = np.cumsum(ahead * v[..., None], 0) * dt + np.c_[p0, np.zeros(n)]
        # ---- into the air: legs first, steep, then along; then each looks for its neighbours and for the turn
        P, V = G + UP * tall, np.zeros((T, n, 3))
        x, w = P[0].copy(), np.zeros((n, 3))
        own, steep, high = np.exp(r.normal(0, .10, n)), np.radians(r.uniform(42, 68, n)), r.uniform(*height, n)
        side = r.normal(0, .5, n)
        mid = None if round_ is None and wheel is None else np.r_[(p0.mean(0) if round_ is None else np.asarray(round_, float)[:2]), 0]
        way = np.where(r.random() < .5, 1, -1)
        aim, up0 = np.zeros((n, 3)), np.zeros(n)
        fly = t[:, None] >= goes
        for i in range(T):
            on = fly[i]
            x[~on] = P[i][~on]
            new = on & ((t[i] - dt) < goes)
            if new.any() or (i == 0 and on.any()):
                q = np.flatnonzero(new | (on & (i == 0)))
                a = at(t[i])
                e = x[q] - (x.mean(0) if a is None else np.r_[np.asarray(a, float)[:2], 0]) if a is not None or n > 1 else ahead[i][q]
                g = np.arctan2(e[:, 1], e[:, 0]) + side[q]
                aim[q] = np.stack([np.cos(g), np.sin(g), 0 * g], 1)
                w[q] = aim[q] * (1.3 * own[q])[:, None] + UP * (2.5 * own[q])[:, None] * (L / .33) ** .3
            k = np.flatnonzero(on)
            if len(k):
                age = (t[i] - goes[k])[:, None]
                full = speed * cruise * own[k][:, None]
                climb = aim[k] * np.cos(steep[k])[:, None] + UP * np.sin(steep[k])[:, None]
                out = aim[k] * 1.
                if mid is not None:
                    d = x[k] - mid
                    d[:, 2] = 0
                    l = np.linalg.norm(d, axis=1, keepdims=True)
                    d = d / np.maximum(l, 1e-6)
                    round__ = np.cross(UP, d) * way + d * np.clip((wheel - l) / wheel * 1.4, -1.2, .8)
                    out = _u(round__)
                D = x[k][:, None] - x[k][None]
                l = np.linalg.norm(D, axis=2) + np.eye(len(k)) * 1e6
                m = np.argsort(l, 1)[:, :min(7, max(len(k) - 1, 1))]
                same = _u(w[k][m].mean(1)) if len(k) > 1 else out
                together = (x[k][m].mean(1) - x[k]) if len(k) > 1 else 0
                push = (D / l[..., None] * np.clip(2.6 * room / l[..., None] - 1, 0, 4)).sum(1)
                late = _ss(.5, 1.5, age)
                cruiseway = _u(out + .8 * same + .05 * together + .25 * r.normal(size=(len(k), 3)) * (1, 1, .4))
                cruiseway[:, 2] = np.clip((high[k] - x[k][:, 2]) * .30, -.35, .75)
                want = climb * (1 - late) * np.minimum(3.6 + 2. * age, full) + cruiseway * late * full + 2.2 * push
                a = (want - w[k]) / .30
                g = np.linalg.norm(a, axis=1, keepdims=True)
                w[k] += a * np.minimum(1, 15 / np.maximum(g, 1e-6)) * dt
                x[k] += w[k] * dt
                close = np.clip(room - l, 0, None)[..., None] * D / l[..., None]              # nobody goes through anybody
                x[k] += np.clip(.25 * close.sum(1), -.004, .004)
            P[i], V[i] = x, w * on[:, None]
        age = t[:, None] - goes
        crouch = _ss(-.15, -.05, age) * (1 - _ss(-.05, .0, age))
        P = P - UP * ((.42 * tall * crouch + .22 * tall * peck) * ~fly)[..., None]
        # ---- how it stands in the air: slow is upright, fast lies flat; it leans into the turn before it turns
        pace = np.linalg.norm(V, axis=2)
        flat = np.linalg.norm(V[..., :2], axis=2)
        yv = np.unwrap(np.arctan2(V[..., 1], np.where(flat > .3, V[..., 0], 1e-6)), axis=0)
        yv = np.where(fly, yv, yaw)
        join = _ss(0, .25, age)
        ya = np.where(fly, yaw + ((yv - yaw + np.pi) % (2 * np.pi) - np.pi) * join, yaw)
        ya = _soft(np.unwrap(ya, axis=0), dt, 3.)
        path = np.degrees(np.arctan2(V[..., 2], np.maximum(flat, .3)))
        ground = 18 + 22 * tallness - 60 * peck                                          # it tips from the hips to reach the ground: a bird that only bends its neck grows a trunk
        pitch = np.where(fly, np.where(pace > 0, .75 * path * _ss(3, 8, pace) + (58 - 46 * _ss(2.5, 8, pace)), 0), ground)
        pitch = _soft(pitch - 25 * crouch, dt, 7.)
        bank = _soft(np.degrees(np.arctan(np.gradient(np.unwrap(ya, axis=0), dt, axis=0) * pace / 9.81)) * fly, dt, 2.5).clip(-65, 65)
        # ---- the beat: widest and quickest at the start; bigger birds rest between beats when they are up to speed
        f = hz * np.exp(r.normal(0, .05, n)) * (1 - .28 * _ss(.8, 2.2, age)) * (age > -.05)
        ph = np.cumsum(f, 0) * dt
        amp = 150 - 66 * _ss(.5, 2., age)
        rest = _ss(.55, .8, np.sin(t[:, None] * r.uniform(.8, 1.5, n) + r.uniform(0, 6.28, n))) * _ss(1.8, 2.6, age) * (.9 if L > .2 else 1.)
        amp = amp * (1 - rest)
        P = P + UP * (.045 * L * np.cos(2 * np.pi * (ph - .30)) * fly * (1 - rest) * (8.5 / hz) ** .7)[..., None]
        shut = 1 - _ss(-.13, -.03, age)
        a_, b_, c_ = np.radians(ya), np.radians(pitch), np.radians(bank)
        a_ = ya
        f0 = np.stack([np.cos(a_), np.sin(a_), 0 * a_], 2)
        r0 = np.stack([np.sin(a_), -np.cos(a_), 0 * a_], 2)
        fw = f0 * np.cos(b_)[..., None] + UP * np.sin(b_)[..., None]
        u0 = UP * np.cos(b_)[..., None] - f0 * np.sin(b_)[..., None]
        rt = r0 * np.cos(c_)[..., None] - u0 * np.sin(c_)[..., None]
        up = u0 * np.cos(c_)[..., None] + r0 * np.sin(c_)[..., None]
        # ---- head: held still in the world while the body walks on, then thrown forward; down to the ground for a peck; level in flight
        cyc = (far / step) % 1.
        bob = .16 * L * (np.where(cyc < .68, .5 - cyc / .68, (cyc - .68) / .32 - .5)) * np.clip(v / (step * 1.2), 0, 1)
        neck = P + fw * (.19 * L) + up * (.04 * L)
        stand = neck + f0 * (.03 * L + bob)[..., None] + UP * ((.20 + .13 * tallness) * L)[..., None]
        food = G + f0 * (.33 * L) + UP * .07 * L
        sit = stand + (food - stand) * peck[..., None]
        reach = sit - neck
        long = np.linalg.norm(reach, axis=-1, keepdims=True)
        sit = neck + reach * np.minimum(1, .345 * L / np.maximum(long, 1e-9))                 # a neck has a length
        s.neck = (np.linalg.norm(sit - neck, axis=-1) / L).max()
        air = P + fw * (.31 * L) + UP * (.05 * L)
        g = _ss(-.05, .2, age)[..., None]
        head = sit * (1 - g) + air * g
        glance = _soft(np.repeat(r.normal(0, .5, (T // (sub * 9) + 1, n)), sub * 9, 0)[:T], dt, 5.) * (1 - peck) * (1 - .7 * g[..., 0])
        down = 1.15 * peck
        face = np.stack([np.cos(a_ + glance) * np.cos(down), np.sin(a_ + glance) * np.cos(down), -np.sin(down) - .08], 2)
        # ---- feet: each stands where it was put until it is its turn
        feet = []
        for j, o in ((0, 0.), (1, .5)):
            q = far / (2 * step) + o
            z = np.floor(q)
            m = _ss(.62, 1., q - z)
            back = (z + m - q + .31) * 2 * step
            h = G + f0 * back[..., None] + r0 * ((1 - 2 * j) * .075 * L) + UP * (.10 * L * np.sin(np.pi * np.clip((q - z - .62) / .38, 0, 1)) * (v > .02))[..., None]
            tuck = P - fw * (.22 * L) - up * (.10 * L) + rt * ((1 - 2 * j) * .04 * L)
            hang = P - fw * (.12 * L) - UP * (.40 * L)
            q = _ss(.02, .10, age)[..., None]
            h = h * (1 - q) + hang * q
            q = _ss(.15, .55, age)[..., None]
            feet.append(h * (1 - q) + tuck * q)
        k = slice(0, T, sub)
        s.P, s.V, s.R, s.head, s.face, s.feet = P[k], V[k], np.stack([fw, rt, up], 3)[k], head[k], face[k], np.stack(feet, 2)[k]
        s.air, s.n, s.ph, s.goes = fly[k], n, ph[k], asked
        amp, shut, age = amp[k], shut[k], age[k]
        half = span / 2 - .10 * L
        bones = (.21 * half, .26 * half, .53 * half)
        N = len(s.P)
        s.W, s.F, s.shut = np.empty((N, n, 2, 4, 3)), np.empty((N, n, 2, 3, 3)), shut
        lean = 34 * (1 - _ss(.5, 1.6, age))
        fold = .55 * (1 - rest[k])
        for i in range(N):
            for b in range(n):
                f_, r_, u_ = s.R[i, b].T
                for j, sg in ((0, 1), (1, -1)):
                    S = s.P[i, b] + f_ * .14 * L + r_ * sg * .115 * L + u_ * .06 * L
                    s.W[i, b, j], s.F[i, b, j] = act.wing(S, s.ph[i, b], *bones, out=r_ * sg, front=f_, up=u_, amp=amp[i, b], mid=12 if amp[i, b] > 8 else 6, fold=fold[i, b], shut=shut[i, b], tilt=lean[i, b] * (1 - shut[i, b]))

    def body(s, i, who=None, ring=12):
        """One closed skin from bill to rump for each bird, and its tail: vertices, faces, how many vertices a bird has."""
        w = np.arange(s.n) if who is None else np.asarray(who)
        L, P, (f, r, u) = s.L, s.P[i, w], np.moveaxis(s.R[i, w], 2, 0)
        h, c = s.head[i, w], s.face[i, w]
        n1 = P + f * .19 * L + u * .035 * L
        K = np.stack([h + c * .165 * L - UP * .012 * L, h + c * .085 * L, h + c * .045 * L, h, h - c * .045 * L * .6 + (n1 - h) * .20, h + (n1 - h) * .60, P + f * .165 * L + u * .012 * L, P + f * .05 * L - u * .004 * L, P - f * .10 * L, P - f * .24 * L + u * .01 * L, P - f * .34 * L + u * .012 * L], 1)
        W_ = np.array([.006, .022, .050, .062, .058, .066, .118, .142, .118, .066, .030]) * L
        H_ = np.array([.006, .022, .052, .064, .062, .072, .122, .140, .108, .055, .018]) * L
        a = np.arange(ring) / ring * 6.2832
        T_ = _u(np.gradient(K, axis=1))
        S = _u(r[:, None] - T_ * (r[:, None] * T_).sum(2, keepdims=True))
        N_ = np.cross(S, T_)
        v = K[:, :, None] + (W_[:, None] * np.cos(a))[None, ..., None] * S[:, :, None] + (H_[:, None] * np.sin(a))[None, ..., None] * N_[:, :, None]
        m = len(W_)
        k = np.arange(m * ring).reshape(m, ring)
        q = np.stack([k[:-1], np.roll(k, -1, 1)[:-1], np.roll(k, -1, 1)[1:], k[1:]], -1).reshape(-1, 4)
        slow = 1 - _ss(3, 8, np.linalg.norm(s.V[i, w], axis=1))
        fan = np.radians(np.where(s.air[i, w], 12 + 34 * slow, 5))[:, None] * np.linspace(-1, 1, 7)
        root = P - f * .26 * L + u * .012 * L
        tail = -f - u * (.30 * slow * s.air[i, w])[:, None]
        E = root[:, None] + .42 * L * (tail[:, None] * np.cos(fan)[..., None] + r[:, None] * np.sin(fan)[..., None])
        B = root[:, None] + r[:, None] * (np.linspace(-1, 1, 7) * .035 * L)[None, :, None]
        tq = np.array([[j, j + 1, 7 + j + 1, 7 + j] for j in range(6)])
        return v.reshape(len(w), -1, 3), q, np.concatenate([B, E], 1), tq

    def wings(s, i, who=None):
        """The wings as arched sheets (thick in front, thin behind), or an end-on wing is a wire: vertices (birds, 2, points, 3), faces."""
        w = np.arange(s.n) if who is None else np.asarray(who)
        half = s.span / 2
        X, F, z = s.W[i, w], s.F[i, w], s.shut[i, w][:, None, None]
        u = np.concatenate([np.linspace(0, 1, 5)[:-1] + j for j in range(3)] + [[3.]])
        j = np.minimum(u.astype(int), 2)
        q = u - j
        front = X[:, :, j] + (X[:, :, j + 1] - X[:, :, j]) * q[:, None]
        to = F[:, :, j] * (1 - .5 * q)[:, None] + F[:, :, np.minimum(j + 1, 2)] * (.5 * q)[:, None]
        hand = _u(X[:, :, 3] - X[:, :, 2])[:, :, None]
        to = _u(to + hand * np.where(j == 2, 1.5 * q, 0)[:, None])
        chord = np.interp(u, [0, .5, 1, 2, 2.4, 2.8, 3], [.32, .36, .37, .34, .29, .15, .03]) * half * (1 - .45 * z)
        n = _u(np.cross(_u(np.gradient(front, axis=2)), to)) * np.array([1., -1.])[:, None, None]
        n = n * np.sign((n * s.R[i, w][:, None, None, :, 2]).sum(-1, keepdims=True) + 1e-9)
        rows = [front + to * (chord * k)[..., None] + n * (chord * h)[..., None] for k, h in ((0, 0), (.12, .055), (.35, .075), (.7, .04), (1., -.01))]
        low = [front + to * (chord * k)[..., None] + n * (chord * h)[..., None] for k, h in ((0, 0), (.12, -.02), (.35, .025))]
        v = np.concatenate(rows + low, 2)
        m = len(u)
        f = lambda a, b: [[a * m + k, a * m + k + 1, b * m + k + 1, b * m + k] for k in range(m - 1)]
        return v, np.array(f(0, 1) + f(1, 2) + f(2, 3) + f(3, 4) + f(5, 6) + f(6, 7))

    def shapes(s, i, eye, tone=(.50, .36, .62), lens=40, wide=960):
        """The whole flock for grey.Look: tone of body, wings, tail. Drawn as finely as each is near."""
        d = np.linalg.norm(s.P[i] - np.asarray(eye, float), axis=1)
        out = []
        lim = [0, 3, 6, 12, 1e9]
        for a, b in zip(lim[:-1], lim[1:]):
            w = np.flatnonzero((d >= a) & (d < b))
            if not len(w):
                continue
            step = max(.0035, 1.0 * d[w].min() * 36 / lens / wide)
            glue = lambda v, q: (v.reshape(-1, 3), (q[None] + np.arange(len(v))[:, None, None] * v.shape[1]).reshape(-1, q.shape[1]))
            v, q, tv, tq = s.body(i, w)
            out += [grey.mesh(*glue(v, q), step, tone[0]), grey.mesh(*glue(tv, tq), step, tone[2], both=True)]
            v, q = s.wings(i, w)
            out.append(grey.mesh(*glue(v.reshape(-1, v.shape[2], 3), q), step, tone[1], both=True))
            if a < 12:
                for k in w:
                    for j in (0, 1):
                        hip = s.P[i, k] - s.R[i, k][:, 0] * .10 * s.L - s.R[i, k][:, 2] * .08 * s.L
                        out.append(grey.tube(hip, s.feet[i, k, j], .018 * s.L, .012 * s.L, 400, .3))
        return out

    def check(s):
        """Complaints, empty = good: two inside each other, all at once, a planted foot that slides, a flight that climbs without beating."""
        bad = []
        near = [(np.linalg.norm(p[:, None] - p[None], axis=2) + np.eye(s.n) * 9).min() for p in s.P[::2]]
        if s.n > 1 and min(near) < .20 * s.span:
            bad.append(f"two birds {min(near):.2f} m apart at frame {2 * int(np.argmin(near))}")
        g = np.sort(s.goes[np.isfinite(s.goes)])
        if len(g) > 5 and np.unique(np.round(g * s.fps), return_counts=True)[1].max() > .35 * len(g):
            bad.append("more than a third leave on one frame")
        first = [np.interp(.25, np.arange(len(s.P)) / s.fps - q, s.P[:, k, 2]) - s.kind[4] for k, q in enumerate(s.goes) if np.isfinite(q) and 0 < q < len(s.P) / s.fps - .3]
        if first and np.median(first) < .35 * (s.L / .33) ** .3:
            bad.append(f"a quarter second after leaving they are only {np.median(first):.2f} m up: no burst")
        return bad
