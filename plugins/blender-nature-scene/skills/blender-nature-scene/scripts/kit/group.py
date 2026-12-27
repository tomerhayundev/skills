"""Many that act together: birds that take off, a herd, a crowd that turns, fish, children behind a ball. A group is believed when nobody gave the order: one notices first, the news travels from neighbour to neighbour, each answers in its own time, and nobody runs through anybody.
numpy only, metres and seconds. alarm(): who notices and goes, and when. together(): the ways they take. crowded(): the check."""
import numpy as np


def alarm(places, threat, seconds, near=4., sees=9., copies=.35, slow=.12, bold=.35, seed=0, dt=1 / 60):
    """places: (n, 2 or 3) where they are. threat: function of the second -> where the danger is, or None for a sound at one moment (give it as (point, second)).
    sees: from this far away one lifts its head. near: from here it goes, more or less by its nerve (bold = spread, .35 = some go at half the distance of others). copies: chance a second that ONE going neighbour takes it along, times the share of its seven nearest that went.
    slow: the least time between deciding and moving. Returns (notices, goes): seconds for each; inf = never. Those that never go walk a few steps aside: that is right, not a fault."""
    P = np.asarray(places, float)
    r = np.random.default_rng(seed)
    n = len(P)
    nerve = near * np.exp(r.normal(0, bold, n))
    see = np.maximum(sees * np.exp(r.normal(0, .25, n)), nerve * 1.15)
    lag = slow * np.exp(r.normal(0, .5, n)) + .03
    D = np.linalg.norm(P[:, None] - P[None], axis=2) + np.eye(n) * 1e9
    N = np.argsort(D, 1)[:, :min(7, n - 1)]
    notices, goes = np.full(n, np.inf), np.full(n, np.inf)
    path = threat if callable(threat) else (lambda t: threat[0] if t >= threat[1] else np.full(P.shape[1], 1e6))
    for t in np.arange(0, seconds, dt):
        d = np.linalg.norm(P - np.asarray(path(t), float)[:P.shape[1]], axis=1)
        gone = goes <= t
        share = gone[N].mean(1)
        looks = np.isinf(notices) & ((d < see) & (r.random(n) < 6 * dt) | (share > 0) & (r.random(n) < 12 * dt) | (d < nerve))
        notices[looks] = t
        fear = np.clip((see * 1.3 - d) / see, 0, 1)                                       # far from the danger a neighbour's fright convinces less
        go = np.isinf(goes) & ((d < nerve) | (r.random(n) < copies * 30 * share ** 1.3 * (.15 + fear) * dt))
        goes[go] = t + lag[go]
        notices = np.minimum(notices, np.where(np.isfinite(goes), goes - lag * .8, np.inf))
    return np.maximum(notices, 0), goes


def together(places, goes, seconds, fps, away=None, speed=9., gather=1.6, apart=.5, climb=0., same=1., turn=140., seed=0, sub=3):
    """Ways for those that go: each leaves on its own line away from the danger, then they fall in with their seven nearest: keep apart, fly the same way, stay together.
    away: point or function of the second to get away from. speed m/s, reached in `gather` seconds; climb m/s upward (0 = on the ground). apart: the room each needs in metres. same: how much they copy each other's direction (0 = a scattering, 2 = starlings). turn: most degrees a second.
    Returns P, V (frames, n, 3)."""
    r = np.random.default_rng(seed)
    p = np.asarray(places, float)
    p = np.c_[p, np.zeros((len(p), 3 - p.shape[1]))].copy()
    n = len(p)
    from_ = (lambda t: away) if not callable(away) else away
    own = np.exp(r.normal(0, .12, n))
    h = 1 / fps / sub
    v = np.zeros((n, 3))
    start = p.copy()
    side = r.normal(0, .45, n)
    head = np.zeros((n, 3))
    out, ov = [], []
    for i in range(int(round(seconds * fps))):
        out.append(p.copy())
        ov.append(v.copy())
        for q in range(sub):
            t = (i + q / sub) / fps
            on = t >= goes
            fresh = on & (np.abs(head).sum(1) == 0)
            if fresh.any():
                a = from_(t)
                d = p[fresh] - (p.mean(0) if a is None else np.r_[np.asarray(a, float), 0, 0][:3])
                d[:, 2] = 0
                d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
                c, s = np.cos(side[fresh]), np.sin(side[fresh])
                head[fresh] = np.c_[d[:, 0] * c - d[:, 1] * s, d[:, 0] * s + d[:, 1] * c, np.zeros(fresh.sum())]
            if not on.any():
                continue
            k = np.flatnonzero(on)
            age = np.clip((t - goes[k]) / gather, 0, 1)
            D = p[k][:, None] - p[None]
            L = np.linalg.norm(D, axis=2) + (np.arange(n)[None] == k[:, None]) * 1e9
            push = (D / (L[..., None] + 1e-9) * np.clip(1.6 * apart / (L[..., None] + 1e-9) - 1, 0, 3)).sum(1)
            Lk = np.where(on[None], L, 1e9)
            m = np.argsort(Lk, 1)[:, :min(7, n - 1)]
            ok = np.take_along_axis(Lk, m, 1) < 12 * apart + 3
            w = ok / np.maximum(ok.sum(1, keepdims=True), 1)
            way = (head[m] * w[..., None]).sum(1)
            mid = ((p[m] - p[k][:, None]) * w[..., None]).sum(1)
            want = head[k] + same * .8 * age[:, None] * way + 2.2 * push + .10 * age[:, None] * mid + r.normal(0, .05, (len(k), 3))
            want[:, 2] = 0 if climb == 0 else want[:, 2] * .5
            want /= np.linalg.norm(want, axis=1, keepdims=True) + 1e-9
            c = np.clip((want * head[k]).sum(1), -1, 1)
            g = np.minimum(1, np.deg2rad(turn) * h / (np.arccos(c) + 1e-6))
            new = head[k] + (want - head[k]) * g[:, None]
            head[k] = new / (np.linalg.norm(new, axis=1, keepdims=True) + 1e-9)
            pace = speed * own[k] * (1 - (1 - age) ** 2)
            v[k] = head[k] * pace[:, None] + np.array([0, 0, 1]) * (climb * own[k] * np.clip(age * 3, 0, 1) * np.clip(1.4 - .5 * (t - goes[k]) / gather, .25, 1))[:, None]
            p[k] = p[k] + v[k] * h
            if climb == 0:
                p[k, 2] = start[k, 2]
    return np.array(out), np.array(ov)


def crowded(P, room, goes=None, fps=24):
    """Who comes nearer to somebody than `room` allows, and whether they all start at once. Returns a list of complaints, empty = good."""
    bad = []
    for i, p in enumerate(P):
        D = np.linalg.norm(p[:, None] - p[None], axis=2) + np.eye(len(p)) * 9
        a, b = np.unravel_index(D.argmin(), D.shape)
        if D[a, b] < room * .999:
            bad.append((round(float(D[a, b]), 3), i, int(min(a, b)), int(max(a, b))))
    say = [f"{len(bad)} frames with two inside each other; worst: {k[2]} and {k[3]} at frame {k[1]}, {k[0]} m apart" for k in sorted(bad)[:1]]
    if goes is not None:
        g = np.sort(goes[np.isfinite(goes)])
        if len(g) > 4:
            f = np.unique(np.round(g * fps), return_counts=True)[1].max() / len(g)
            if f > .3:
                say.append(f"{f:.0%} start in the same frame: nobody gave that order")
            if (g[-1] - g[0]) < .25:
                say.append("all gone within a quarter second: a switch, not news that travels")
    return say
