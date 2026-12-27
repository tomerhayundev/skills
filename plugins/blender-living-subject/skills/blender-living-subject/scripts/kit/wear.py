"""Clothes on a body that moves: a shirt, trousers, a skirt, a coat, on a person, an animal or a robot. They are cut from the body's own skin a little larger than it, hang from where they really hang (collar, shoulders, waistband), and the body pushes them from inside.
Plain numpy, on the grey stage and in the final scene alike: hand the points of every frame to skinned.Body or a mesh with the same faces, and give it thickness there.
Order: the body's movement first (person.dress gives its skin on every frame), then this, never the other way round. What is thrown, waved or hung up: kit/cloth.py."""
import numpy as np

from . import cloth, flesh


def _border(f):
    """Points on the open edges, in loops of index arrays."""
    E = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1)
    u, k = np.unique(E, axis=0, return_counts=True)
    e = u[k == 1]
    near = {}
    for a, b in e:
        near.setdefault(int(a), []).append(int(b))
        near.setdefault(int(b), []).append(int(a))
    out, seen = [], set()
    for a in near:
        if a in seen:
            continue
        L, todo = [], [a]
        while todo:
            q = todo.pop()
            if q in seen:
                continue
            seen.add(q)
            L.append(q)
            todo += near[q]
        out.append(np.array(L))
    return out


def cut(v, f, where, ease=.012):
    """A garment from a coarse skin: v, f of the body at rest with cells of 2.5 to 3 cm (flesh.skin(h=.027 k)), where: True for every point it covers. ease: how far it stands off the body: .004 leggings, .012 a shirt, .03 a loose coat (a number, or one per point).
    Returns points, faces and, for each point, which point of the skin it came from (its weights: w[of])."""
    keep = where[f].all(1)
    g = f[keep]
    if g.shape[1] == 4:                                                                  # squares into two threes, the diagonal changing sides, or the whole garment pulls one way
        o = (g.sum(1) % 2).astype(bool)[:, None]
        g = np.concatenate([np.where(o, g[:, [0, 1, 2]], g[:, [0, 1, 3]]), np.where(o, g[:, [0, 2, 3]], g[:, [1, 2, 3]])])
        g = g[(g[:, 0] != g[:, 1]) & (g[:, 1] != g[:, 2]) & (g[:, 0] != g[:, 2])]
    used = np.unique(g)
    to = -np.ones(len(v), int)
    to[used] = np.arange(len(used))
    g = to[g]
    n = flesh.normals(v, f)[used]
    p = v[used] + n * (np.broadcast_to(ease, (len(v),))[used])[:, None]
    return p, g, used                                                                    # a sawn edge is straightened by straighten()


def straighten(p, f, much=6):
    """The cut edges (hem, cuffs, collar) run along the cells in steps: each is smoothed along itself."""
    p = p.copy()
    E = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1)
    u, k = np.unique(E, axis=0, return_counts=True)
    e = u[k == 1]
    for _ in range(much):
        s, c = np.zeros_like(p), np.zeros(len(p))
        for a, b in ((0, 1), (1, 0)):
            np.add.at(s, e[:, a], p[e[:, b]])
            np.add.at(c, e[:, a], 1)
        m = c > 1
        p[m] = .5 * p[m] + .5 * s[m] / c[m][:, None]
    return p


def skirt(v, at, drop, flare=.6, cell=.03, ease=.01, wave=.05, n=None, folds=9, slit=None):
    """A skirt or the lower half of a dress or coat, as a tube: v: the body's skin at rest, at: height of the waist, drop: length, flare: how much wider each metre down (0 a pencil skirt, .6 a summer dress, 1.5 a dancer's), wave: folds in it at rest. Returns points, faces; the first ring is the waist."""
    q = v[(np.abs(v[:, 2] - at) < .02) & (np.abs(v[:, 1]) < .25)]
    mid = np.array([(q[:, 0].min() + q[:, 0].max()) / 2, (q[:, 1].min() + q[:, 1].max()) / 2])
    reach = np.ptp(q[:, 1]) / 2
    low = v[(v[:, 2] < at + .02) & (v[:, 2] > at - drop) & (np.abs(v[:, 1] - mid[1]) < 1.6 * reach)]
    n = n or max(24, int(2 * np.pi * (reach + .4 * flare * drop) / cell))
    m = max(4, int(drop / cell))
    a = np.arange(n) / n * 2 * np.pi
    D = np.stack([np.cos(a), np.sin(a)])
    turn = np.cos(a[:, None] - a[None])

    def outline(z, tall):
        """A string pulled round the body at that height: its distance from the middle in each direction."""
        s = low[np.abs(low[:, 2] - z) < tall]
        if len(s) < 3:
            return np.zeros(n)
        far = ((s[:, :2] - mid) @ D).max(0)
        return np.where(turn > .05, far[None] / np.maximum(turn, .05), 9.).min(1)
    first, P = outline(at, .02) + ease, []
    for i in range(m + 1):
        d = drop * i / m
        R = np.maximum((first + flare * d) * (1 + wave * min(1, d / .15) * np.sin(folds * a)), outline(at - d, cell) + ease)
        P.append(np.stack([mid[0] + R * D[0], mid[1] + R * D[1], 0 * a + at - d], 1))
    k = np.arange(n * (m + 1)).reshape(m + 1, n)
    A, B, C, D = k[:-1], np.roll(k, -1, 1)[:-1], k[1:], np.roll(k, -1, 1)[1:]
    odd = (np.add.outer(np.arange(m), np.arange(n)) % 2).astype(bool)
    F = np.concatenate([np.stack(q, -1)[x] for q, x in (((A, C, D), odd), ((A, D, B), odd), ((A, C, B), ~odd), ((B, C, D), ~odd))])
    if slit is not None:                                                                 # open in front (+x), from this far below the waist to the hem
        col, row = F % n, F // n
        F = F[~((np.ptp(col, axis=1) > n / 2) & (row.min(1) >= slit / drop * m))]
    return np.concatenate(P), F


def wear(p, f, v, vf, V, G, hold, fps=24, kg="shirt", slack=.04, bend=.05, crease=.008, skin=.006, far=.10, wind=(0, 0, 0), sub=12, it=9, inward=.006, wake=.6, warm=1., seed=0, quick=False, over=()):
    """The garment on every frame (n, points, 3).
    p, f: garment at rest. v, vf, V: the body's skin at rest, its faces, and on every frame. G: (n, points, 3) where the garment's points would be if they were painted on the body (flesh.pose with the skin's weights, or a rigid carry). hold: indices sewn to the body: collar, waistband, a cuff with elastic.
    skin: how far the cloth is kept off it (a number, or one per point: what is worn over something else a centimetre more there).
    kg: cloth.KG by name or a number. slack: more cloth than body (.02 tailored, .04 a shirt, .10 baggy): this is what makes folds. far: metres a point may get away from where it would be painted (a skirt 1). inward: how far a point may sink towards the bone from where it was painted (it slides round a limb by that much). warm: seconds it hangs before the film begins.
    wake: the share of the body's own speed that the air round it already has: without it a runner's skirt stands out behind like a flag.
    over: what is worn underneath, [(p, f, P)] of each garment already done: put the trousers on first, then the shirt over them.
    It is the slowest part of a grey film (15 to 40 s a garment): save the result."""
    kg = cloth.KG.get(kg, kg)
    NV = [flesh.normals(x, vf) for x in V]
    if over:                                                                             # what is worn underneath is part of the body for this one
        NV = [np.concatenate([n, *[flesh.normals(q[2][i], q[1]) for q in over]]) for i, n in enumerate(NV)]
        V = np.concatenate([V, *[q[2][:len(V)] for q in over]], 1)
        v = np.concatenate([v, *[q[0] for q in over]])
    s = cloth.Sheet(p, f, kg=kg, bend=bend, crease=crease, seed=seed)
    s.l = s.l * (1 + slack)
    s.p = np.array(G[0], float)
    s.q = s.p.copy()
    hold = np.asarray(hold, int)
    m = min(24 if far < .3 else 6, len(v))
    near = np.empty((len(p), m), int)                                                    # the skin each point can ever meet: found once, at rest
    for i in range(0, len(p), 256):
        d = ((p[i:i + 256, None] - v[None]) ** 2).sum(2)
        near[i:i + 256] = np.argpartition(d, m - 1, axis=1)[:, :m]
    k = np.arange(len(p))
    loose = far >= .3                                                                    # a skirt meets whatever leg comes by: its neighbours are looked up again every third step (a running leg moves 25 cm in a frame)
    free = np.ones(len(p)) if far < .3 else np.zeros(len(p))                             # a skirt hangs from its waist and has no inside to keep to
    NG = [flesh.normals(x, f) for x in G]
    out_ = np.sign((NG[0] * NV[0][near[:, 0]]).sum(1).mean()) or 1.       # which side of the garment is its outside
    now = dict(i=0, t0=0., n=0)
    some = np.arange(0, V.shape[1], 2 if V.shape[1] > 5000 else 1)

    def meet(x, B):
        c = some[((B[some] > x.min(0) - .10) & (B[some] < x.max(0) + .10)).all(1)]
        b2 = (B[c] ** 2).sum(1)
        for a in range(0, len(x), 256):
            q = x[a:a + 256]
            near[a:a + 256] = c[np.argpartition(b2 - 2 * q @ B[c].T, m - 1, axis=1)[:, :m]]

    def body(x):
        """Out of the skin, along the skin, and never too far away."""
        i = now["i"]
        w = np.clip((s.t - now["t0"]) * fps, 0, 1)
        j = max(i - 1, 0)
        B, N = V[j] * (1 - w) + V[i] * w, NV[i]
        if loose and now["n"] % 3 == 0:
            meet(x, B)
        now["n"] += 1
        c = B[near]
        d = ((x[:, None] - c) ** 2).sum(2)
        b = near[k, d.argmin(1)]
        n = N[b]
        h = ((x - B[b]) * n).sum(1)
        inside = (h < skin) & (~loose | (d.min(1) < .0064))                                                                # however deep: the skin a point can meet is only the piece it lay on, so the way out is always the right one
        move = (V[i][b] - V[j][b]) / sub
        y = x + inside[:, None] * (skin - h)[:, None] * n
        T = G[j] * (1 - w) + G[i] * w
        e = y - T
        deep = (e * NG[i]).sum(1) * out_                                                 # the front of a trouser leg stays in front: it may slide round the limb, never be left behind it
        e = e + (np.maximum(-inward - deep, 0) * out_)[:, None] * NG[i] * free[:, None]
        y = T + e
        l = np.linalg.norm(e, axis=1)
        return np.where((l > far)[:, None], T + e * (far / np.maximum(l, 1e-9))[:, None], y), move
    out = np.empty((len(V), len(p), 3))
    for _ in range(int(warm * fps)):
        now.update(i=0, t0=s.t)
        s.step(1 / fps, held=hold, at=G[0][hold], solids=(body,), sub=max(4, sub // 2), it=it, apart=0, air=4.)
    s.q = s.p - (G[min(1, len(G) - 1)] - G[0]) / sub * 1.                                # it is already on its way when the film begins
    for i in range(len(V)):
        now.update(i=i, t0=s.t)
        blow = np.asarray(wind(i) if callable(wind) else wind, float) + wake * fps * (G[i][hold] - G[max(i - 1, 0)][hold]).mean(0)
        s.step(1 / fps, wind=blow, held=hold, at=G[i][hold], solids=(body,), sub=sub, it=it, apart=0 if quick else .6)
        out[i] = s.p
    wear.last = s
    return out


def check(P, G, v_frames, vf, L=None):
    """How much of a garment goes through the skin (share of points deeper than 4 mm, worst frame), and how much it moves by itself against a painted one (metres, median and the largest hundredth): 0 is paint, a shirt on a walker about .01 and .04."""
    worst = 0
    for i in range(0, len(P), max(1, len(P) // 12)):
        n = flesh.normals(v_frames[i], vf)
        q = 0
        for a in range(0, P.shape[1], 256):
            x = P[i, a:a + 256]
            b = ((x[:, None] - v_frames[i][None]) ** 2).sum(2).argmin(1)
            q += (((x - v_frames[i][b]) * n[b]).sum(1) < -.004).sum()
        worst = max(worst, q / P.shape[1])
    own = np.linalg.norm((P - G) - (P - G).mean(0), axis=2)
    return dict(through=round(float(worst), 3), own=round(float(np.median(own)), 4), most=round(float(np.quantile(own, .99)), 3))


def clothe(p, J, items, fps=24, body=None, say=True, cell=.027, **how):
    """Clothes for a person.Person in one call, from the inside out: each lies over the one before. J: person.frames(c, J). body: (v, f, V) if the skin was made already.
    items, dicts: kind 'top' (sleeves 0 to 1.9: 0 none, .6 a T-shirt, 1.9 to the wrist; down: how far below the waist in metres, .06 a shirt, .35 a tunic), 'trousers' (legs 0 to 1.95: .35 shorts, 1 to the knee, 1.93 long), 'skirt' (drop, flare; with a top it is a dress), 'coat' (over trousers; drop below the waist, .55 to the knee, flare .22, sleeves, slit: open in front from the waist down; comes back as 'coat' and 'coat_low');
    cell: size of the cloth's squares on a grown person: .027 for a grey film, .020 for a render from the middle distance (folds smaller than two cells cannot form; four times the time).
    and for each: ease, kg, slack, and anything wear() takes. A child, an old person, a heavy one: the same call, the cut comes from the body. Returns {'body': (v, f, V), kind: (p, f, P), ...}, ready for grey.mesh or skinned.Body."""
    k = p.k
    if body is None:
        v, f, w, rest = p.skin(h=.0155 * k)
        body = (v, f, p.dress(J, v, f, w, rest, fps))
    v, f, V = body
    cv, cf, cw, (names, A, E, S) = p.skin(h=cell * k)
    B = p.bones(J)
    now = tuple(np.stack([B[n][i] for n in names], 1) for i in range(3))
    top = np.array(names)[cw.argmax(1)]
    along = lambda n, x: ((x - A[names.index(n)]) @ (E[names.index(n)] - A[names.index(n)])) / ((E[names.index(n)] - A[names.index(n)]) ** 2).sum()
    z, waist, collar = cv[:, 2], A[names.index("spine0")][2] + .10 * k, A[names.index("neck")][2] + .02 * k
    out, under, done = {"body": body}, [], 0
    sewn = []
    for it in items:                                                                     # a coat hangs in one sheet round both legs: a top as far as the waist, a skirt of the same cloth from there. A top cut down to the knees is an overall
        if it["kind"] == "coat":
            it = {"kg": "denim", "bend": .10, "crease": .01, **it}
            low, fl, sl = it.pop("drop", .55), it.pop("flare", .22), it.pop("sleeves", 1.88)
            slit = it.pop("slit", True)
            sewn += [dict(it, kind="top", name="coat", sleeves=sl, down=.0, ease=it.get("ease", .028)), dict(it, kind="skirt", name="coat_low", skin=it.get("skin", .014), drop=low, flare=fl, slit=slit, wave=.02, folds=5)]
        else:
            sewn.append(it)
    for it in sewn:
        it = dict(it)
        kind, ease = it.pop("kind"), it.pop("ease", None)
        name, slit = it.pop("name", kind), it.pop("slit", False)
        set_ = dict(kg="shirt", slack=.03, far=.09, skin=.006, seed=len(under), **how)
        if kind == "skirt":
            g, gf = skirt(v, waist - .02 * k, it.pop("drop", .5) * k, it.pop("flare", .6), cell=.03 * k, ease=.006 + .010 * len(under), wave=it.pop("wave", .05), folds=it.pop("folds", 9), slit=.05 * k if slit else None)
            i = names.index("spine0")
            R, R0 = flesh.frame(now[0][:, i], now[1][:, i], now[2][:, i]), flesh.frame(A[i], E[i], S[i])
            G = np.einsum("nij,pj->npi", np.einsum("nij,kj->nik", R, R0), g - A[i]) + now[0][:, i][:, None]
            hold = np.flatnonzero(g[:, 2] > waist - .021 * k)
            set_.update(far=1.5)
        else:
            m = np.zeros(len(cv), bool)
            if kind == "top":
                sl, down = it.pop("sleeves", .6), it.pop("down", .06) * k
                m |= np.isin(top, ["spine0", "spine1", "spine2", "clav0", "clav1", "neck", "thigh0", "thigh1"]) & (z > waist - .10 * k - down) & (z < collar)
                for q in "01":
                    m |= (top == "uarm" + q) & (along("uarm" + q, cv) < sl) | (top == "farm" + q) & (along("farm" + q, cv) < sl - 1)
                low = np.clip((waist + .10 * k - z) / (.13 * k), 0, 1) * bool(under)
                e_ = (ease or .012) + .012 * low
                at = lambda x: np.flatnonzero((x[:, 2] > collar - .035 * k) & (np.abs(x[:, 1]) < .10 * k))
                gap = lambda x: .006 + .006 * np.clip((waist + .10 * k - x[:, 2]) / (.13 * k), 0, 1) * bool(under)
            else:
                lg = it.pop("legs", 1.93)
                m |= np.isin(top, ["spine0", "thigh0", "thigh1"]) & (z < waist + .02 * k)
                for q in "01":
                    m &= ~((top == "thigh" + q) & (along("thigh" + q, cv) > lg))
                    m |= (top == "shank" + q) & (along("shank" + q, cv) < lg - 1)
                e_, at, gap = ease or .013, lambda x: np.flatnonzero(x[:, 2] > waist - .03 * k), lambda x: .005
                set_.update(kg="denim", far=.055)
            g, gf, of = cut(cv, cf, m, e_)
            g = straighten(g, gf)
            hold, set_["skin"] = at(g), gap(g)
            G = flesh.pose(g, gf, cw[of], (A, E, S), now)
        set_.update(it)
        P = wear(g, gf, v, f, V, G, hold, fps, over=under, **set_)
        if say:
            print("wear:", name, len(g), "points", check(P, G, V, f) if kind != "skirt" else "", flush=True)
        under.append((g, gf, P))
        out[name if name not in out else name + str(len(under))] = under[-1]
    return out
