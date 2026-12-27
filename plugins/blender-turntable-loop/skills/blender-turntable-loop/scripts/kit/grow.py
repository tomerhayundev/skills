"""kit.grow: things that branch because they compete for room: a tree, a shrub, a hedge, roots, a vine on a wall, coral, frost, a river seen from above. numpy only, z up, metres.
A branch exists because there was light or water to reach, and it is as thick as what it carries. Both follow from the growing; nothing is a fractal and nothing is drawn by hand.

    t = grow.Tree(grow.crown([(0, .3), (.25, 2.2), (.6, 2.6), (1, .4)], low=2., high=7.), trunk=2., seed=3)
    v, f = t.skin()                                   # one mesh of tubes; UV by t.uv
    P, D, N = t.leaves(per=5)                          # where leaves sit, where they point, their upper side: for instancing
"""
import numpy as np


def _u(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)


def crown(profile, low, high, n=2600, shell=.55, lean=(0, 0), gaps=5, lobes=.0, seed=0):
    """The room a crown wants to fill, as n points. profile: [(share of the height, radius)] from a photograph of the outline: a spruce [(0, 1.8), (1, .05)], an oak [(0, .5), (.3, 4), (.7, 3.6), (1, .8)], a pine on the coast flat and to one side. low, high: metres above the ground.
    shell: 0 the whole inside alike, 1 only near the outside; leaves live where the light is, so the inside of an old crown is bare. lean: metres the top is pushed by years of wind. gaps: holes in it (a lost branch, a neighbour's shade); a crown without gaps is a lollipop.
    lobes: about .15 for an old broadleaf tree: every great limb carries a cloud of its own, with shadow between them; much more and it is a hollow cage. 0 for a spruce or a clipped tree."""
    g = np.random.default_rng(seed)
    p = np.asarray(profile, float)
    Z = g.uniform(0, 1, n * 6)
    R = np.interp(Z, p[:, 0], p[:, 1])
    k = g.uniform(0, 1, len(Z)) < (R / R.max()) ** 2                                       # wide parts hold more
    Z, R = Z[k], R[k]
    a = g.uniform(0, 2 * np.pi, len(Z))
    q = R * g.uniform(0, 1, len(Z)) ** (.5 - .35 * shell)
    X = np.c_[q * np.cos(a) + lean[0] * Z ** 2, q * np.sin(a) + lean[1] * Z ** 2, low + (high - low) * Z]
    size = p[:, 1].max()
    for _ in range(gaps):
        i = X[g.integers(len(X))]
        X = X[np.linalg.norm((X - i) / (1, 1, .7), axis=1) > size * g.uniform(.18, .38)]
    if lobes:                                                                            # clouds: near one of a few middles is kept, what lies between them is thinned
        far = X[np.linalg.norm(X[:, :2] - X[:, :2].mean(0), axis=1) > .3 * size]
        C = [far[g.integers(len(far))]]
        for _ in range(int(g.integers(9, 13))):                                          # each one well away from the others
            q = far[g.integers(len(far), size=60)]
            C.append(q[np.linalg.norm(q[:, None] - np.array(C)[None], axis=2).min(1).argmax()])
        d = np.sort(np.linalg.norm((X[:, None] - np.array(C)[None]) / (1, 1, .75), axis=2), axis=1)
        edge = (d[:, 1] - d[:, 0]) / size                                                # 0 half way between two clouds
        X = X[edge > lobes * .5 * g.uniform(.6, 1.2, len(X))]
    return X[g.permutation(len(X))[:n]]


class Tree:
    def __init__(s, room, start=(0, 0, 0), trunk=2., leader=0., twigs=1.5, step=None, near=1.7, see=9., up=.10, wander=.16, tip=.0025, foot=None, carry=2.35, droop=.0, seed=0, most=14000):
        """room: the points to reach (`crown`, or any cloud of your own: the front of a wall for ivy, the ground below for roots). trunk: metres that run free before the first branch. leader: how far up one trunk runs on through the crown, 0 to 1: spruce, fir, larch, a young poplar 1, birch .7, an old oak or a shrub 0;
        without it a conifer forks like a goblet. twigs: short last shoots for each thin stretch. step: length of one stretch, default 1/45 of the size.
        near: a point is reached at this many steps. see: how many steps far a shoot can find its way; small = many small dense shoots, large = long clean limbs. up: pull towards the light (minus: roots, weeping). wander: how crooked.
        tip: radius of the last twig. foot: radius of the trunk; measure it, or leave it: height / 45, a tree in the open; / 80 for one in a dense wood, / 25 for a very old one.
        carry: the law of thickness, r ** carry of a limb = the sum of the same of all it carries; 2 to 2.5 on real trees. droop: metres the limbs have sunk under their weight at a third of the tree's size from the trunk."""
        g = np.random.default_rng(seed)
        A = np.asarray(room, float)
        start = np.asarray(start, float)
        size = np.ptp(np.r_[A, start[None]], axis=0).max()
        h = s.step = size / 45 if step is None else step
        P, par = [start], [-1]
        d = _u((A.mean(0) - start) * (.25, .25, 1)) if trunk > 0 else np.array([0, 0, 1.])
        w, free = np.zeros(3), int(round(trunk / h))
        top = A[A[:, 2] > np.quantile(A[:, 2], .98)].mean(0)
        while len(P) <= free or (leader and P[-1][2] < start[2] + trunk + leader * (A[:, 2].max() - start[2] - trunk) - h):
            w = .8 * w + g.normal(0, wander * .22, 3)
            aim = d if len(P) <= free else _u(((top - P[-1]) / max(size, 1e-9)) * (3, 3, 0) + (0, 0, 1))
            P.append(P[-1] + h * _u(aim + w * (1 if len(P) <= free else .5)))
            par.append(len(P) - 2)
        P = np.array(P)
        best, who = np.full(len(A), np.inf), np.full(len(A), -1)

        def look(new, first):
            for i in range(0, len(new), 400):
                q = np.linalg.norm(A[:, None] - new[None, i:i + 400], axis=2)
                j = q.argmin(1)
                m = q[np.arange(len(A)), j]
                k = m < best
                best[k], who[k] = m[k], first + i + j[k]
        look(P[free:], free)
        heads = {}
        far = see
        for _ in range(900):
            k = best > near * h
            A, best, who = A[k], best[k], who[k]
            if not len(A) or len(P) > most:
                break
            on = best < far * h
            if not on.any():                                                             # nobody sees anything: the nearest shoot sets out for it (the first limb, a gap crossed)
                on = best <= best.min() + h
            tips = np.unique(who[on])
            S = np.zeros((len(P), 3))
            np.add.at(S, who[on], _u(A[on] - P[who[on]]))
            v = _u(_u(S[tips]) + (0, 0, up) + g.normal(0, wander, (len(tips), 3)))
            new = P[tips] + v * h * np.exp(g.normal(0, .12, (len(tips), 1)))
            ok = np.array([heads.setdefault(int(t), []) == [] or min(np.linalg.norm(np.array(heads[int(t)]) - q, axis=1)) > .45 * h for t, q in zip(tips, new)])   # not twice the same way
            if not ok.any():                                                             # two points pull one shoot to and fro: give the nearest up
                best[on] = 0
                continue
            for t, q in zip(tips[ok], new[ok]):
                heads[int(t)].append(q)
            first = len(P)
            P, par = np.r_[P, new[ok]], par + [int(t) for t in tips[ok]]
            look(new[ok], first)
        if twigs:
            par = np.array(par)
            over = np.ones(len(P))
            for i in range(len(P) - 1, 0, -1):
                over[par[i]] += over[i]
            on = np.flatnonzero((over < 12) & (par >= 0))
            on = np.repeat(on, g.poisson(twigs, len(on)))
            T = _u(P[on] - P[par[on]])
            o = g.normal(size=T.shape)
            v = _u(T + .95 * _u(o - (o * T).sum(1, keepdims=True) * T) + (0, 0, up))
            at, foot_, long = P[on], on, h * g.uniform(.35, .9, (len(on), 1))
            for _ in range(2):
                new = at + v * long
                P, par = np.r_[P, new], np.r_[par, foot_]
                foot_, at, v, long = np.arange(len(P) - len(new), len(P)), new, _u(v + (0, 0, up) + g.normal(0, wander * 1.3, v.shape)), long * .75
        s.P, s.parent, s.left = P, np.array(par), len(A)
        kids = np.bincount(s.parent[1:], minlength=len(P))
        load = np.ones(len(P))                                                            # every stretch also bears twigs too small to be built here
        for i in range(len(P) - 1, 0, -1):                                               # children always come after their parent
            load[s.parent[i]] += load[i]
        foot = np.ptp(P[:, 2]) / 45 if foot is None else foot
        s.r = (tip ** carry + (load - 1) / max(load[0] - 1, 1) * max(foot ** carry - tip ** carry, 0)) ** (1 / carry)
        s.kids = kids
        s._chains()
        for _ in range(2):                                                               # wood has no corner at every stretch
            Q = s.P.copy()
            for c in s.chains:
                if len(c) > 2:
                    Q[c[1:-1]] = .5 * s.P[c[1:-1]] + .25 * (s.P[c[:-2]] + s.P[c[2:]])
            s.P = Q
        if droop:
            out = np.linalg.norm(s.P[:, :2] - start[:2], axis=1)
            s.P[:, 2] -= droop * (out / (.3 * size)) ** 2
        s.flare = trunk > 0

    def _chains(s):
        """Each limb from its foot to its tip: at a fork it goes on along the thickest child, the others begin there."""
        main = np.full(len(s.P), -1)
        for i in np.argsort(s.r[1:], kind="stable") + 1:
            main[s.parent[i]] = i
        s.chains = []
        for i in range(len(s.P)):
            if i == 0 or main[s.parent[i]] != i:
                c = [] if i == 0 else [s.parent[i]]
                j = i
                while j >= 0:
                    c.append(j)
                    j = main[j]
                s.chains.append(np.array(c))

    def skin(s, sides=(4, 14), thin=0., flare=1.5, knots=.10, P=None):
        """The wood as tubes: v, f (squares); s.uv (along in metres, round in metres) for bark that does not stretch; s.node: which node each point belongs to, so a sway of the nodes carries the skin. sides: corners of a twig and of the trunk. thin: leave out what is thinner.
        flare: how much wider the foot stands, in ridges that run into roots. knots: how lumpy old wood is (a share of its thickness): swellings, scars, hollows; 0 a young smooth stem, .2 an ancient one. P: other places of the nodes (one frame of `sway`)."""
        P = s.P if P is None else P
        V, F, U, W, n = [], [], [], [], 0
        top = s.r.max()
        g = np.random.default_rng(len(s.P))
        for c in s.chains:
            r = s.r[c].copy()
            if len(c) > 1 and c[0] != 0:
                r[0] = min(r[0], r[1] * 1.25)                                            # a limb leaves the trunk with a collar, not with the trunk's own width
            if r[1:].max(initial=r[0]) < thin or len(c) < 2:
                continue
            X = P[c]
            m = int(np.clip(round(sides[0] + (sides[1] - sides[0]) * (r.max() / top) ** .6), *sides))
            T = _u(np.gradient(X, axis=0))
            a = np.cross(T[0], (1., 0, 0) if abs(T[0, 0]) < .7 else (0, 1., 0))
            a = _u(a)
            al = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]
            q = 2 * np.pi * np.arange(m) / m
            L_ = g.normal(size=(len(c), 5))                                                 # lumps: soft along the limb and round it
            for _ in range(2):
                L_[1:-1] = (L_[:-2] + 1.2 * L_[1:-1] + L_[2:]) / 2.
            for i in range(len(c)):
                a = _u(a - (a @ T[i]) * T[i])                                            # carried along, never twisted
                b = np.cross(T[i], a)
                k = r[i] * (1 + knots * min(r[i] / (.25 * top), 1) * np.clip(L_[i, 0] + L_[i, 1] * np.cos(q) + L_[i, 2] * np.sin(q) + L_[i, 3] * np.cos(2 * q) + L_[i, 4] * np.sin(2 * q), -2., 2.))
                if c[0] == 0 and s.flare:
                    z = al[i] / (5 * top)
                    k = k * (1 + (flare - 1) * np.exp(-3 * z) * (.75 + .45 * np.sin(5 * q + 1.) + .2 * np.sin(3 * q)))
                V.append(X[i] + k[:, None] * (np.cos(q)[:, None] * a + np.sin(q)[:, None] * b))
                U.append(np.c_[np.full(m, al[i]), q * r[i]])
                W.append(np.full(m, c[i]))
                if i:
                    j = np.arange(m)
                    F.append(n + (i - 1) * m + np.stack([j, (j + 1) % m, (j + 1) % m + m, j + m], 1))
            V[-1] = X[-1] + (V[-1] - X[-1]) * .25                                             # the end runs out to a point
            n += len(c) * m
        s.uv, s.node = np.concatenate(U), np.concatenate(W)
        return np.concatenate(V), np.concatenate(F)

    def leaves(s, per=4, thick=None, spread=.9, up=.6, seed=0):
        """Places for leaves, needles in tufts, blossom, fruit: on wood no thicker than `thick` (default three twigs). Returns places, the way each points (out from the twig, a little up to the light) and its upper side (turned to the sky as `up` says). s.leaf_node: the node that carries each."""
        g = np.random.default_rng(seed)
        k = np.flatnonzero((s.r <= (3 * s.r.min() if thick is None else thick)) & (s.parent >= 0))
        k = np.repeat(k, per)
        a, b = s.P[s.parent[k]], s.P[k]
        t = g.uniform(0, 1, (len(k), 1))
        T = _u(b - a)
        o = g.normal(size=(len(k), 3))
        o = _u(o - (o * T).sum(1, keepdims=True) * T)
        D = _u(T * (1 - spread * .5) + o * spread + (0, 0, .15))
        N = np.array([0, 0, 1.]) * up + g.normal(0, .5, (len(k), 3)) * (1.2 - up)
        N = _u(N - (N * D).sum(1, keepdims=True) * D)
        s.leaf_node = k
        return a + (b - a) * t + o * s.r[k][:, None], D, N

    def sway(s, seconds, fps, wind=4., heading=0., gusts=.5, soft=1., seed=0):
        """The places of all nodes on every frame, (frames, nodes, 3), in a wind of so many metres a second. Every stretch bends by its own thinness and swings in its own time: a twig shivers several times a second, a limb goes to and fro in one or two, the trunk hardly at all.
        A gust crosses the tree, it does not take it all at once. Lengths are kept. Skin a frame with skin(P=...), or move the points by `node`; leaves ride on `leaf_node` and flutter faster still."""
        n = int(round(seconds * fps)) + 1
        t = np.arange(n) / fps
        g = np.random.default_rng(seed)
        way = np.array([np.cos(heading), np.sin(heading), 0.])
        q = np.maximum(s.parent, 0)
        S = s.P - s.P[q]
        L = np.linalg.norm(S, axis=1)
        reach = np.zeros(len(s.P))                                                       # how far beyond a node its limb still goes: that sets the beat
        for i in range(len(s.P) - 1, 0, -1):
            reach[s.parent[i]] = max(reach[s.parent[i]], reach[i] + L[i])
        beat = np.clip(.55 * np.sqrt(s.r / s.r.min()) / np.maximum(reach + s.step, .05) ** 1.1 * 1.2, .16, 3.5)
        push = soft * .0022 * wind ** 2 * L / s.step * (s.r / s.r.min()) ** -.62
        late = (s.P @ way) / max(wind, .5)
        f = g.uniform(.05, .32, 5)
        ph, tw = g.uniform(0, 7, 5), g.uniform(0, 7, len(s.P))
        chain = np.zeros(len(s.P), int)
        for i, c in enumerate(s.chains):
            chain[c[1:] if i else c] = i
        ph2 = g.uniform(0, 7, len(s.chains))[chain]
        out = np.empty((n, len(s.P), 3), np.float32)
        side = _u(np.cross(way, (0, 0, 1.)))
        for j in range(n):
            G = 1 + gusts * np.sin(2 * np.pi * f[:, None] * (t[j] - late)[None] + ph[:, None]).sum(0) / 2.2
            a = push * np.maximum(G, 0) * (1 + .55 * np.sin(2 * np.pi * beat * t[j] + ph2))
            b = push * .45 * np.maximum(G, 0) * np.sin(2 * np.pi * beat * .83 * t[j] + ph2 * 2.1 + .3 * np.sin(tw))
            X = np.zeros((len(s.P), 3))
            B = np.zeros((len(s.P), 3))                                                  # how far each stretch is turned, all those below it added
            X[0] = s.P[0]
            for lo, hi in s._layers():
                B[lo] = B[hi] + a[lo][:, None] * way + b[lo][:, None] * side
                X[lo] = X[hi] + _u(S[lo] / np.maximum(L[lo], 1e-9)[:, None] + B[lo]) * L[lo][:, None]
            out[j] = X
        return out

    def _layers(s):
        if not hasattr(s, "_lay"):
            d = np.zeros(len(s.P), int)
            for i in range(1, len(s.P)):
                d[i] = d[s.parent[i]] + 1
            s._lay = [(k, s.parent[k]) for k in (np.flatnonzero(d == j) for j in range(1, d.max() + 1))]
        return s._lay


def bolt(start, end, fps, seconds=.45, rough=.16, sides=9, strokes=4, seed=0):
    """Lightning, an electric arc, a crack that runs: a way that finds itself, jump by jump. start, end: (3,). rough: how far each jump strays (a share of its length; .16 lightning, .06 an arc between two poles, .10 a crack in glass). sides: side ways; they lean the way the main one goes, get thinner, and end in the air.
    Returns (main (n, 3), [(line, strength)], shine (frames,), reach (frames,)). reach: how far along the main way the leader has come (0 to 1, faint, in the first tenth); shine: the light of the main way, which comes in several strokes through the SAME channel, never a new shape for each flash. The side ways shine only in the first.
    Make it a thin tube with strong emission (a few centimetres wide at any size; the camera's glow makes it broad) and let its light fall on everything around: a lamp that follows `shine`. Without that flash on the ground it is a drawing in front of the picture."""
    g = np.random.default_rng(seed)

    def way(a, b, much):
        p = np.array([a, b], float)
        while np.linalg.norm(p[1] - p[0]) > np.linalg.norm(np.subtract(b, a)) / 70 and len(p) < 400:
            d = p[1:] - p[:-1]
            o = g.normal(size=d.shape)
            o = _u(o - (o * _u(d)).sum(1, keepdims=True) * _u(d)) * np.linalg.norm(d, axis=1, keepdims=True) * much * np.abs(g.normal(1, .5, (len(d), 1)))
            q = np.empty((2 * len(p) - 1, 3))
            q[::2], q[1::2] = p, p[:-1] + d * g.uniform(.38, .62, (len(d), 1)) + o
            p = q
        return p
    a, b = np.asarray(start, float), np.asarray(end, float)
    main, full, side = way(a, b, rough), np.linalg.norm(b - a), []
    for k in np.sort(g.uniform(.08, .85, sides)):
        i = int(k * (len(main) - 1))
        d = _u(_u(b - a) + g.normal(0, .55, 3))
        long = full * g.uniform(.10, .38) * (1 - .6 * k)
        line = way(main[i], main[i] + d * long, rough * 1.2)
        side.append((line, float(g.uniform(.2, .5))))
        if g.random() < .6:
            j = int(len(line) * g.uniform(.3, .7))
            side.append((way(line[j], line[j] + _u(d + g.normal(0, .5, 3)) * long * .45, rough * 1.3), .5 * side[-1][1]))
    n = int(round(seconds * fps))
    t = np.arange(n) / fps
    first = min(.1 * seconds + .02, .06)
    at = first + np.r_[0, np.cumsum(g.uniform(.035, .09, max(strokes - 1, 0)))]
    shine = np.zeros(n)
    for m, (q, much) in enumerate(zip(at, np.r_[1., g.uniform(.35, .85, max(strokes - 1, 0))])):
        late = t + .5 / fps - q
        shine = np.maximum(shine, np.where(late >= 0, much * np.exp(-np.maximum(late, 0) / .035), 0))
    return main, side, shine, np.clip((t + .5 / fps) / first, 0, 1)
