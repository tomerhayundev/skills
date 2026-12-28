"""kit.move: how anything moves. Numbers only (numpy), for whatever has parts: an animal, a hand, a machine on legs, a car, a lamp, a door.

The idea: nothing is keyed pose by pose. A part has WANTS (a goal and a moment), a WEIGHT (how fast it can answer, how far it swings past) and
CONSEQUENCES (what the rest of the body does because of it). A new want starts while the last one is still running, so moves melt into each other.

    c = move.Clock(8, fps=24)                              # c.t: fine time steps; c.frames(x): one value a frame
    law = move.law((.25, .33))                             # measured on footage: 25 cm took .33 s. Every other distance follows from it
    hand = move.Track((0, .2, .1), law)                    # any number of dimensions, any unit
    a = hand.go((0, .05, .4), begin=1.2, arc=.15)          # returns the arrival time; go(..., arrive=2.0) works backwards
    hand.go((.1, .1, .35), begin=a - .1)                   # begins before the last one ended: no stop between them
    head = move.trace(c, {0: (45, 5), .13: (60, 0), ...})  # or read off a real take, note by note: the best source there is
    x = hand(c.t) + .003 * move.unrest(c.t, 1, 3)          # never a constant
    chest = move.follow(c, x, share=.2, late=.08, f=2.2)   # the consequence, a little later and softer
    feet, load = move.steps(c, path, homes, ground)        # any number of legs: planted feet stay planted
    eyes = move.walker(c, way, ground)                     # a camera in somebody's hand: the way, the steps, the gaze
    feet, load, _ = move.gait(c, path, homes, stride, phase)  # the same at speed: trot, gallop, scuttle
    body = move.ride(c, heights, f=1.6, z=.3)              # what sits on springs, legs or tyres
    report = move.audit(parts, c.fps, ...)                 # what gives it away, with frame numbers. Ends in PASS or FAIL
    move.score(parts, c.fps, "score.png")                  # who moves when: one row a part
"""
import numpy as np


# ------------------------------------------------------------------------------------------------ time

class Clock:
    def __init__(s, seconds, fps=24, sub=10):
        s.fps, s.sub, s.n = fps, sub, int(round(seconds * fps))
        s.dt = 1 / fps / sub
        s.t = np.arange(s.n * sub + 1) * s.dt

    def frames(s, x):
        return np.asarray(x)[:s.n * s.sub:s.sub]


def law(measured=(1., .5), least=.4):
    """How long a move of a given size takes. measured: (distance, seconds) of ONE real move of this very part, timed on footage.
    Short moves are quicker but not in proportion: that is why slow small moves look like slow motion and quick big ones like a cartoon."""
    d0, t0 = measured
    return lambda d: t0 * (least + (1 - least) * np.sqrt(max(d, 0) / d0))


def _shape(skew, over, n=400):
    """0 to 1 over the time 0 to 1, going on to 2: skew .5 = even, .35 = quick away and long arrival, .65 = gathers speed (a throw). over: how far it swings past."""
    u = np.linspace(0, 2, 2 * n + 1)
    w = np.clip(u, 0, 1)
    p = np.log(.5) / np.log(skew)
    w = w ** p
    m = w ** 3 * (10 - 15 * w + 6 * w * w)
    if over > 0:
        m = m + over * np.where(u > .62, np.exp(-4.2 * (u - .62)) * np.sin(np.clip((u - .62) * 7.5, 0, None)) * 1.9, 0)
        m[-n // 2:] += (1 - m[-1]) * np.linspace(0, 1, n // 2)
    return u, m


def _steady(share, n=400):
    """0 to 1 at a constant speed, with a soft ramp at both ends, each 'share' of the time (at most half)."""
    u = np.linspace(0, 2, 2 * n + 1)
    a = float(np.clip(share, .01, .5))
    v = np.clip(np.minimum(u, 1 - u) / a, 0, 1)
    m = np.cumsum(v * v * (3 - 2 * v))
    return u, m / m[-1]


class Track:
    """A value that is a sum of moves. Moves may overlap: the next takes over while the last is still running, and nothing brakes in between."""

    def __init__(s, start, law=None, skew=.42, over=0.):
        s.start = np.atleast_1d(np.asarray(start, float))
        s.one = np.ndim(start) == 0
        s.goal, s.law, s.skew, s.over = s.start.copy(), law or (lambda d: .4), skew, over
        s.moves, s.end = [], 0.

    def go(s, goal, begin=None, arrive=None, hurry=1., took=None, arc=0., side=(0, 0, 1), skew=None, over=None, ramp=None):
        """hurry 1.5 = half as fast again. ramp: seconds to gather speed and to stop, steady in between: motors and cylinders. arc: how far the path bows, as a part of its length, towards 'side'. Returns the moment it arrives."""
        goal = np.atleast_1d(np.asarray(goal, float))
        d = goal - s.goal
        n = float(np.linalg.norm(d))
        T = took or s.law(n) / hurry
        b = begin if begin is not None else (arrive - T if arrive is not None else s.end)
        bow = np.zeros_like(d)
        if arc and n > 1e-9 and len(d) == 3:
            k = np.asarray(side, float) - d * (np.asarray(side, float) @ d) / n ** 2
            bow = k / max(np.linalg.norm(k), 1e-9) * n * arc
        s.moves.append((b, T, d, bow, _steady(ramp / T) if ramp else _shape(skew or s.skew, s.over if over is None else over)))
        s.goal, s.end = goal, b + T
        return b + T

    def __call__(s, t):
        t = np.asarray(t, float)
        x = np.repeat(s.start[None], t.size, 0)
        for b, T, d, bow, (u, m) in s.moves:
            q = np.clip((t.ravel() - b) / T, 0, 2)
            k = np.interp(q, u, m)
            x += k[:, None] * d + (np.clip(k * (1 - k), 0, None) * 4)[:, None] * bow
        x = x.reshape(t.shape + (-1,))
        return x[..., 0] if s.one else x


# ------------------------------------------------------------------------------------------------ consequences

def life(c, seed=0, pace=1., reach=1., busy=(), hush=()):
    """What somebody alive does between the big acts, to be ADDED to them: looks that flick and stay, a seat that changes, breath, and the moments to put a foot or a resting hand down anew.
    pace: 1 a calm person, 2 a small nervous animal, .5 a cow or a tired man. reach: 1 = looks up to 45 degrees, seat up to 5 % of the body's height.
    busy: [(from, to)] seconds of a big act: life steps back to a third there. hush: [(from, to)] seconds of wanted stillness (it listens): only breath and the smallest looks stay.
    Returns dict: look (n, 3) yaw, pitch, tilt in degrees for the head (the eyes go .05 s earlier: move.shift(look, c.dt, -.05)); seat (n, 3) side, ahead, up as a share of body height; breath (n,) 0..1; again [seconds]."""
    r = np.random.default_rng(seed)
    end = c.t[-1]
    look = Track((0., 0., 0.), law((40, .30 / pace ** .5), .35), skew=.38, over=.06)
    at, last, t = np.zeros(3), 0., r.uniform(.2, .8) / pace
    while t < end:
        kind = r.random()
        size = (r.uniform(4, 11) if kind < .45 else r.uniform(13, 26) if kind < .85 else r.uniform(30, 45)) * reach
        side = -np.sign(last) if last and r.random() < .7 else r.choice([-1, 1])
        yaw = side * size
        if abs(yaw - at[0]) < 5 * reach:                                                  # the same place again is no look
            yaw += side * 9 * reach
        at = np.array([yaw, r.normal(0, 3.5) * reach - .06 * abs(yaw) * r.random(), r.normal(0, .09) * abs(yaw)])
        look.go(at, begin=t)
        last = yaw
        t += (r.uniform(.25, .7) if r.random() < .35 else r.uniform(.8, 2.3)) / pace      # two quick ones, then a long one
    seat, again, t = Track((0., 0., 0.), lambda d: r.uniform(.45, .8) / pace ** .5), [], r.uniform(.3, 1.4) / pace
    side = r.choice([-1, 1])
    while t < end:
        v = np.array([side * r.uniform(.015, .05), r.normal(0, .018), 0]) * reach
        e = seat.go(v, begin=t, arc=r.uniform(.12, .3))
        if r.random() < .75:                                                              # the side that was unloaded takes hold anew
            again.append(float(t + .45 * (e - t)))
        side = -side if r.random() < .75 else side
        t += r.uniform(1.6, 4.2) / pace
    k = np.ones(len(c.t))
    for w, f in ((busy, .33), (hush, .12)):
        for a, b in w:
            z = np.clip((c.t - a + .25) / .25, 0, 1) * np.clip((b + .25 - c.t) / .25, 0, 1)
            k = np.minimum(k, 1 - (1 - f) * z * z * (3 - 2 * z))
    beat = np.cumsum(.25 * pace ** .5 * (1 + .25 * unrest(c.t, seed + 5, 1, .2))) * c.dt
    q = beat % 1
    breath = np.where(q < .4, .5 - .5 * np.cos(np.pi * q / .4), .5 + .5 * np.cos(np.pi * np.minimum((q - .4) / .45, 1)))
    quiet = lambda s: any(a - .1 < s < b + .1 for a, b in tuple(busy) + tuple(hush))
    drift = unrest(c.t, seed + 21, 3, .45 * pace ** .5) * (2.2, 1.6, 1.3) * reach          # nobody holds a look or a seat like a clamp
    sway = unrest(c.t, seed + 22, 3, .3 * pace ** .5) * (.004, .004, .0015) * reach
    return dict(look=(look(c.t) + drift) * k[:, None], seat=(seat(c.t) + sway) * k[:, None], breath=breath, again=[s for s in again if not quiet(s)])


def trace(c, notes, begin=0., stretch=1., soft=20.):
    """What was read off real footage, as a movement: notes {second: value or tuple}, as dense as the thing is quick (every .13 s in a fast second, every .5 s in a slow one).
    It passes through what was read with its own uneven speed; nothing is eased, nothing brakes at a note. begin: when the first note falls in the film (its own second is not used: notes that are already in film seconds need begin=min(notes)). stretch: 1.4 = that much slower,
    for a bigger body (square root of the ratio of the sizes). soft: how often a second it may still change (takes the shake of the reading out)."""
    k = sorted(notes)
    x = (np.array(k, float) - k[0]) * stretch + begin
    y = np.array([np.atleast_1d(np.asarray(notes[q], float)) for q in k])
    if len(k) < 3:
        out = np.stack([np.interp(c.t, x, v) for v in y.T], 1)
    else:
        h, d = np.diff(x)[:, None], np.diff(y, axis=0) / np.diff(x)[:, None]
        g = np.concatenate([d[:1] * .5, (d[:-1] * h[1:] + d[1:] * h[:-1]) / (h[1:] + h[:-1]), d[-1:] * .5])
        low = np.concatenate([np.abs(d[:1]), np.minimum(np.abs(d[:-1]), np.abs(d[1:])), np.abs(d[-1:])])
        g = np.clip(g, -3 * low, 3 * low)                                             # two equal notes: it stays there, it does not swing out between them
        i = np.clip(np.searchsorted(x, c.t, "right") - 1, 0, len(x) - 2)
        u = np.clip((c.t - x[i]) / (x[i + 1] - x[i]), 0, 1)[:, None]
        H = h[i]
        out = (1 + 2 * u) * (1 - u) ** 2 * y[i] + u * (1 - u) ** 2 * H * g[i] + u * u * (3 - 2 * u) * y[i + 1] + u * u * (u - 1) * H * g[i + 1]
    if soft:
        out = shift(spring(out, c.dt, soft / 2, 1.), c.dt, -2 / (np.pi * soft))
    return out[:, 0] if np.ndim(notes[k[0]]) == 0 else out


def rests(c, x, dead, times, least=.22, life=.18, skew=.42, over=.03):
    """Looks and rests: a channel that wanders all the time (notes read off footage, unrest, several tracks added up) becomes what a head, a paw at rest or a turret does: it goes quickly, arrives, and stays there until something is worth a new move.
    A head that always glides is the commonest reason why a body with good poses still reads as keyed; so is one that is quiet because everything in it was made small.
    x (n,) or (n, k), one row a step of the clock; dead: how far it may stray before that counts as a new place (6 to 10 degrees for a head, a quarter of a hand's width for a hand); times: how long a way takes (move.law); least: the shortest stay in seconds.
    life: how much of the old to and fro is left while it stays (nothing alive is dead still). Returns the same shape. Big planned acts are laid over it afterwards, not put through it."""
    y = np.asarray(x, float)
    y = y[:, None] if y.ndim == 1 else y
    n, dt = len(y), c.dt
    cut, i = [0], 0
    while i < n:
        lo = hi = y[i].copy()
        j = i
        while j < n:
            lo2, hi2 = np.minimum(lo, y[j]), np.maximum(hi, y[j])
            if np.linalg.norm(hi2 - lo2) > 2 * dead and (j - i) * dt >= least:
                break
            lo, hi = lo2, hi2
            j += 1
        cut.append(j)
        i = j
    if len(cut) > 2 and (cut[-1] - cut[-2]) * dt < least:
        cut.pop(-2)
    keep = [np.median(y[a:b], 0) for a, b in zip(cut, cut[1:])]
    T, base = Track(keep[0], times, skew=skew, over=over), np.empty_like(y)
    for a, k in zip(cut[1:-1], keep[1:]):
        T.go(k, begin=max(a * dt - .04, 0))
    base[:] = np.asarray(T(c.t)).reshape(n, -1)
    m = max(int(.12 / dt), 1)
    left = np.stack([np.convolve(np.pad(y[:, k] - base[:, k], m, "edge"), np.ones(2 * m + 1) / (2 * m + 1), "valid") for k in range(y.shape[1])], 1)
    far = np.linalg.norm(left, axis=1, keepdims=True)
    out = base + life * left * np.minimum(1, dead / np.maximum(far, 1e-9))
    return out[:, 0] if np.ndim(x) == 1 else out


def settle(notes, near=5., keep=.2, cost=1.6):
    """Notes read off footage by eye, cleaned: {second: value or tuple} in, the same seconds out. A reading is a few degrees off each time, and those few degrees, joined by a curve, become a slow drift that never stops: the head floats.
    A low trace(soft=) takes it away and the quick turns with it. Here notes that lie within 'near' (how well you can read, in the unit of the notes; a tuple for each channel) become one HOLD at their middle,
    with 'keep' of what was read left in it, and the quick notes between two holds stay exactly as they were. cost: higher = fewer, longer holds. It can overdo it: with soft=14 the head of a tracked monkey stood still twenty times as often as the real one, with soft=4 it came near. Lay pace() of the result beside the tracked numbers and choose 'near' and soft by them; birds, lizards and robots hold and snap, mammals drift."""
    k = sorted(notes)
    y = np.array([np.atleast_1d(np.asarray(notes[q], float)) for q in k])
    z, n = y / np.asarray(near, float), len(k)
    best, back = [0.] + [np.inf] * n, [0] * (n + 1)
    for j in range(1, n + 1):
        for i in range(max(0, j - 40), j):
            q = z[i:j]
            e = best[i] + cost + ((q - q.mean(0)) ** 2).sum() + (1e6 if np.abs(q - q.mean(0)).max() > 1.5 else 0)
            if e < best[j]:
                best[j], back[j] = e, i
    out, j = y.copy(), n
    while j:
        i = back[j]
        if j - i > 1:
            m = y[i:j].mean(0)
            out[i:j] = m + keep * (y[i:j] - m)
        j = i
    return {q: (float(v[0]) if np.ndim(notes[q]) == 0 else tuple(float(a) for a in v)) for q, v in zip(k, out)}


def seen(read, eye, aim, size=1.):
    """A distance read off a picture, as a distance in the scene. read (n, 2) or (n, 3): to the right, up, and (if given) towards the lens, in lengths of the thing itself (heads, bodies). eye, aim: YOUR
    camera, z up. size: that length in scene units. Add the result to the place it was measured from: hand = mouth + seen(notes, eye, aim, head).
    A picture says nothing about the depth: leave it out and the point lies in the plane of the picture, or choose it (food in front of a chest: .2 to .3)."""
    q = np.atleast_2d(np.asarray(read, float))
    w = np.asarray(aim, float) - np.asarray(eye, float)
    w /= np.linalg.norm(w)
    a = np.cross(w, (0, 0, 1.))
    a /= np.linalg.norm(a)
    out = q[:, :1] * a + q[:, 1:2] * np.cross(a, w) - (q[:, 2:3] * w if q.shape[1] > 2 else 0)
    return size * (out if np.ndim(read) > 1 else out[0])


def pace(xyz, fps, size=1., eye=None, aim=None):
    """How a point travels, in numbers that can be laid beside real footage. xyz (n, 2 or 3): its place on each frame. size: a length of the thing itself in the same units (height of
    its head, length of its body), so that film and footage speak the same measure. eye, aim: the camera; then only what the picture shows is counted (footage is flat too).
    Returns sizes per second: typical (half of the time slower), quick (a tenth is faster), top, shake (the part quicker than three times a second), and still (share of the time under .15)."""
    x = np.asarray(xyz, float) / size
    if eye is not None and x.shape[1] == 3:
        w = np.asarray(aim, float) - np.asarray(eye, float)
        w /= np.linalg.norm(w)
        a = np.cross(w, (0, 0, 1.))
        a /= np.linalg.norm(a)
        x = np.stack([x @ a, x @ np.cross(a, w)], 1)
    v = np.diff(x, axis=0) * fps
    sp = np.linalg.norm(v, axis=1)
    s = fps * .062                                  # a bell this wide lets through half of what comes three times a second
    m = int(np.ceil(3 * s))
    g = np.exp(-.5 * (np.arange(-m, m + 1) / s) ** 2)
    few = np.stack([np.convolve(k, g, "same") / np.convolve(np.ones(len(k)), g, "same") if len(k) > 2 * m else np.full(len(k), k.mean()) for k in v.T], 1)
    return dict(typical=float(np.median(sp)), quick=float(np.percentile(sp, 90)), top=float(sp.max()), shake=float(np.median(np.linalg.norm(v - few, axis=1))), still=float(np.mean(sp < .15)))


def beside(ours, study, far=1.6, say=True):
    """Ours against the real thing. ours, study: {part: what pace() gave}. A line per part; what is more than 'far' times quicker or slower is named. Returns True when nothing is.
    Compare the same kind of moment (eating with eating), at least two seconds of it, and give the footage's own cuts and lost stretches a miss."""
    ok = True
    for k in ours:
        if k not in study:
            continue
        a, b, bad = ours[k], study[k], []
        for q in ("typical", "quick", "shake"):
            if q not in b:
                continue                                # not measured in the footage: say nothing about it
            r = max(a[q], .03) / max(b[q], .03)
            if r > far or r < 1 / far:
                bad.append(f"{q} {'x%.1f too much' % r if r > 1 else 'only %.0f%% of it' % (100 * r)}")
        if a["still"] - b.get("still", 1) > .25:
            bad.append("stands too often")
        ok &= not bad
        if say:
            print(f"{k:14s} " + "  ".join(f"{q} {a[q]:.2f}/" + (f"{b[q]:.2f}" if q in b else "?") for q in ("typical", "quick", "top", "shake", "still")) + ("   " + "; ".join(bad) if bad else "   ok"))
    if say:
        print("move.beside (ours/real):", "PASS" if ok else "FAIL")
    return ok


def spring(x, dt, f, z=.6, start=None):
    """What a weight does that is pulled towards x: f times a second is how fast it can answer (a number, or one per step of time), z how soon it calms (.2 rings, .6 passes once, 1 never passes)."""
    x = np.asarray(x, float)
    flat = x.ndim == 1
    x = x[:, None] if flat else x
    W, y = 2 * np.pi * np.broadcast_to(np.asarray(f, float), (len(x),)), np.empty_like(x)
    p, v = (x[0] if start is None else np.asarray(start, float)).copy(), np.zeros(x.shape[1])
    n = max(1, int(np.ceil(W.max() * dt / .3)))
    h = dt / n
    for i, w in enumerate(W):
        y[i] = p
        for _ in range(n):
            v = v + h * (w * w * (x[i] - p) - 2 * z * w * v)
            p = p + h * v
    return y[:, 0] if flat else y


def shift(x, dt, late):
    k = late / dt
    i = np.clip(np.arange(len(x)) - k, 0, len(x) - 1)
    a = np.floor(i).astype(int)
    u = (i - a).reshape((-1,) + (1,) * (np.ndim(x) - 1))
    return np.asarray(x)[a] * (1 - u) + np.asarray(x)[np.minimum(a + 1, len(x) - 1)] * u


def follow(c, x, share=1., late=0., f=2., z=.7):
    """A neighbour that is taken along: its share of the change, later, softer."""
    x = np.asarray(x, float)
    return share * (spring(shift(x, c.dt, late), c.dt, f, z) - x[0])


def drag(c, x, f=2.5, z=.25, much=1.):
    """What hangs on x and is thrown about by it (an ear, an aerial, a bag, hair): stays behind when x sets off, swings on when x stops. Add it to x or turn it into an angle."""
    x = np.asarray(x, float)
    return much * (spring(x, c.dt, f, z) - x)


STEP = 1 / 240                                                                    # seconds: what hangs is always reckoned at this step, whatever the film's


def _even(c, root, rest):
    """The same root and rest at the fixed step, and the way back to the film's own moments. Hanging things pull back a little each step, so another step would be another rope: slow motion, or 60 instead of 24 a second, would change how it swings."""
    root = np.asarray(root, float)
    n, T = len(root), np.arange(int(np.ceil((len(root) - 1) * c.dt / STEP - 1e-6)) + 1) * STEP
    x = np.clip(T / c.dt, 0, n - 1)
    i = np.minimum(x.astype(int), max(n - 2, 0))
    u = (x - i).reshape((-1,) + (1,) * (root.ndim - 1))
    at = lambda k: root[np.clip(i + k, 0, n - 1)]
    a, b, d0, d1 = at(0), at(1), .5 * (at(1) - at(-1)), .5 * (at(2) - at(0))                        # a smooth way between the moments, or every film frame would be a knock
    fine = a + u * d0 + u * u * (3 * (b - a) - 2 * d0 - d1) + u ** 3 * (2 * (a - b) + d0 + d1)
    r = rest
    if callable(rest):
        r = lambda k: (1 - (x[k] - i[k])) * np.asarray(rest(int(i[k])), float) + (x[k] - i[k]) * np.asarray(rest(int(min(i[k] + 1, n - 1))), float)
    y = np.clip(np.arange(n) * c.dt / STEP, 0, len(T) - 1)
    j = np.minimum(y.astype(int), max(len(T) - 2, 0))
    back = lambda o: o[j] + (y - j).reshape((-1,) + (1,) * (o.ndim - 1)) * (o[np.minimum(j + 1, len(T) - 1)] - o[j])
    return type("Fixed", (), dict(dt=STEP, t=T))(), fine, r, back


def _one(c, root, lengths, rest, g, stiff, air, solids, loose, bend):
    root, L = np.asarray(root, float), np.asarray(lengths, float)
    r = rest if callable(rest) else (lambda i: rest)
    p = root[0] + np.r_[np.zeros((1, 3)), np.cumsum(np.asarray(r(0), float) * L[:, None], 0)]
    q, out, h = p.copy(), np.empty((len(root), len(L) + 1, 3)), c.dt / 2
    k = (1 - (1 - stiff) ** (h * 100)) * np.linspace(1, 1 - .8 * min(loose, 1), len(L))[:, None]
    for n in range(-min(len(root), int(1 / c.dt)), len(root)):                    # one second before the film, so that it hangs already
        i = max(n, 0)
        R = np.asarray(r(i), float) * L[:, None]
        for s in (.5, 1.):
            v = (p - q) * np.exp(-air * h)
            q, p = p.copy(), p + v + np.array([0, 0, -g]) * h * h
            p[0] = root[max(i - 1, 0)] * (1 - s) + root[i] * s
            for j in range(len(L)):
                w = k[j] * (p[j] + R[j] - p[j + 1])                               # drawn back to its shape, without gaining speed by it
                p[j + 1] += w
                q[j + 1] += .92 * w
            for f in solids:
                p[1:] = f(p[1:])
            for _ in range(3):
                for j in range(len(L)):
                    d = p[j + 1] - p[j]
                    d = d * (1 - L[j] / max(np.linalg.norm(d), 1e-9))
                    w = 0. if j == 0 else .5
                    p[j] += w * d
                    p[j + 1] -= (1 - w) * d
                for j in range(len(L) - 1):                                       # it bends, it does not fold
                    d = p[j + 2] - p[j]
                    b = np.linalg.norm(d)
                    if b < bend * (L[j] + L[j + 1]):
                        d = d * (1 - bend * (L[j] + L[j + 1]) / max(b, 1e-9))
                        p[j + 2] -= d * (1. if j == 0 else .5)
                        p[j] += d * (0. if j == 0 else .5)
        out[i] = p
    return out


def wind(t, mean, to=(1., 0, 0), places=((0., 0, 0),), gusty=.5, seed=0, wander=14., slowest=9., up=.12):
    """The wind at every place at every moment, (len(t), places, 3), m/s: one wind for everything in the picture. mean: its average (a light day 2, washing dances at 4, 7 bends branches);
    gusty: .15 over open sea, .3 in a field, .5 between houses and trees. Not a sine and not a hum: most of the time it is weaker than its average, now and then a gust is half as strong again or double.
    A gust travels: whoever stands further downwind (metres, along 'to') gets the same one later. wander: how far the direction swings, degrees. slowest: seconds between the big gusts.
    Give the thing the wind AGAINST ITS OWN movement (wind - its speed): that is what stops it, and what makes cloth flutter. In a film choose the seed for the story: a lull first, so that the gust is seen to come."""
    t, d, rng = np.asarray(t, float), np.asarray(to, float) / np.linalg.norm(to), np.random.default_rng(seed)
    p = np.atleast_2d(np.asarray(places, float))
    late = t[:, None] - (p @ d)[None] / max(mean, .3)
    f = np.geomspace(1. / slowest, 6., 34)
    f = f * (1 + .06 * rng.uniform(-1, 1, len(f)))
    def noise(power, k):
        a = f ** power
        a = a / np.sqrt((a ** 2).sum() / 2)
        ph = rng.uniform(0, 2 * np.pi, len(f))
        return (a * np.sin(2 * np.pi * f * late[..., None] + ph)).sum(-1) * k
    v = mean * np.exp(gusty * 2.2 * np.tanh(noise(-.83, 1.) / 2.2) - gusty ** 2 / 2)
    w, z = np.radians(noise(-1.2, wander)), noise(-.6, up)
    side = np.cross((0, 0, 1.), d) if abs(d[2]) < .99 else np.array((0, 1., 0))
    side = side / np.linalg.norm(side)
    return v[..., None] * (np.cos(w)[..., None] * d + np.sin(w)[..., None] * side + z[..., None] * np.array((0, 0, 1.)))


def tether(c, a, b, long, kg=(75., 8.), strong=.8, arm=4., ground=0., n=24, g=9.81, loose=.55, seed=0):
    """Two bodies on one rope: a dog and its walker, a boat and its post, a kite, a goat, a tug of war, a tow. Neither knows about the other until the rope goes tight; then the pull arrives in both, on the same frame, and that is the event of the film.
    a, b: (n, 3) where the holding hand and the other end (collar, bow, hook) WANT to be for every c.t. long: the rope. kg: the two bodies. strong: how hard b can pull, in shares of its own weight (dog .8, child .4, boat 0). arm: kilos that give way first at a's end (4 an arm, 1000 a post).
    Returns a, b (where they really are), rope (n, points, 3): it sags, lies on the ground, whips straight; pull (n, 3): the force on a in shares of a's weight, for person.go(tug={side: pull}); tight: 1 where it carries.
    Order: both paths alone -> tether -> b's body moves by (T.b - b), its feet are set again for that path -> a's hand is T.a, a's trunk answers through tug. Never bend the paths by hand to 'match' the rope."""
    from types import SimpleNamespace
    a, b = np.asarray(a, float), np.asarray(b, float)
    T, dt = len(a), c.dt
    xa, va, xb, vb = (np.zeros(3) for _ in range(4))
    A, B, F = np.zeros((T, 3)), np.zeros((T, 3)), np.zeros((T, 3))
    va0, vb0 = np.gradient(a, dt, axis=0), np.gradient(b, dt, axis=0)
    K = 2600. * min(arm, kg[1]) * .5
    wa, m = 2 * np.pi * 1.7, 4
    h = dt / m
    for i in range(T):
        pull = np.zeros(3)
        for _ in range(m):
            d = b[i] + xb - a[i] - xa
            l = np.linalg.norm(d) + 1e-9
            u = d / l
            over = l - long
            f = max(0., K * over + .12 * np.sqrt(K * min(arm, kg[1])) * 2 * ((vb0[i] + vb - va0[i] - va) @ u)) if over > 0 else 0.
            back = -(2 * np.pi * 1.3) ** 2 * xb * kg[1]                                  # what b does to get where it wants, no harder than it can
            q = np.linalg.norm(back)
            back = back * min(1., strong * kg[1] * g / max(q, 1e-9)) if strong else 0 * back
            va = va + h * (f * u / arm - wa * wa * xa - 2 * .55 * wa * va)
            vb = vb + h * (-f * u / kg[1] + back / kg[1] - (1.2 if strong else .3) * 2 * vb)
            xa, xb = xa + h * va, xb + h * vb
            pull += f * u / m
        A[i], B[i], F[i] = a[i] + xa, b[i] + xb, pull / (kg[0] * g)
    s_ = np.linspace(0, 1, n)[:, None]                                                   # the rope itself: points that fall, keep their distance and are carried by both ends
    d0 = np.linalg.norm(B[0] - A[0])
    sag = np.sqrt(max(long ** 2 - d0 ** 2, 0)) * .55
    X = A[0] + (B[0] - A[0]) * s_ - np.array([0, 0, 1.]) * sag * 4 * s_ * (1 - s_)
    X[:, 2] = np.maximum(X[:, 2], ground)
    V, L, R = np.zeros_like(X), long / (n - 1), np.zeros((T, n, 3))
    for i in range(-int(2. / dt), T):                                                    # it hung there before the film began
        j = max(i, 0)
        old = X
        V = V * (1 - (loose if i >= 0 else 7.) * dt) - np.array([0, 0, g]) * dt
        low = X[:, 2] < ground + .004
        V[low, :2] *= 1 - min(1., 9 * dt)
        X = X + V * dt
        for _ in range(16):
            X[0], X[-1] = A[j], B[j]
            for o in (0, 1):
                e = X[o + 1::2] - X[o:-1:2][:len(X[o + 1::2])]
                k = np.linalg.norm(e, axis=1, keepdims=True) + 1e-9
                e = e * (.5 * np.maximum(k - L, 0) / k)
                X[o:-1:2][:len(e)] += e
                X[o + 1::2] -= e
            X[:, 2] = np.maximum(X[:, 2], ground + .003)
        X[0], X[-1] = A[j], B[j]
        V = (X - old) / dt
        R[j] = X
    return SimpleNamespace(a=A, b=B, rope=R, pull=F, tight=np.linalg.norm(F, axis=1) > 1e-4)


def chain(c, root, lengths, rest, g=9.81, stiff=.06, air=1.5, solids=(), loose=1., bend=.93):
    """A tail, a rope, a cable, a plait, a lamp on its cord: links hanging from a point that moves. root: (n, 3), one row for every c.t. lengths: of the links.
    rest: (links, 3) directions it would take by itself, or a function i -> those directions when the thing it grows from turns. g in your units per second squared
    (9.81 for metres, 9810 for millimetres). stiff: how much of the way back to 'rest' it goes in a hundredth of a second (0 = rope, .06 = tail, .3 = aerial); 'loose' makes the tip softer than the base;
    bend: how straight two links stay (.93 about 45 degrees at most between them, .99 = a rod, 0 = a chain that folds).
    solids: functions p -> p that push points out of things (act.capsule, act.floor). Returns (n, links + 1, 3).
    **Many at once** (a mane, a fringe, a row of flags): root (n, m, 3), lengths (links,) or (m, links), rest (links, 3) or (m, links, 3); returns (n, m, links + 1, 3) in little more time than one."""
    if abs(c.dt / STEP - 1) > 1e-6:
        e, root, rest, back = _even(c, root, rest)
        return back(chain(e, root, lengths, rest, g, stiff, air, solids, loose, bend))
    if np.ndim(root) == 2:
        return _one(c, root, lengths, rest, g, stiff, air, solids, loose, bend)            # by itself it is three times as quick
    root, L = np.asarray(root, float), np.asarray(lengths, float)
    m, N = root.shape[1], L.shape[-1]
    L = np.broadcast_to(L, (m, N))[..., None]                                          # one row a rope
    r = lambda i: np.broadcast_to(np.asarray(rest(i) if callable(rest) else rest, float), (m, N, 3))
    p = root[0][:, None] + np.concatenate([np.zeros((m, 1, 3)), np.cumsum(r(0) * L, 1)], 1)
    q, out, h = p.copy(), np.empty((len(root), m, N + 1, 3)), c.dt / 2
    k = (1 - (1 - stiff) ** (h * 100)) * np.linspace(1, 1 - .8 * min(loose, 1), N)
    size = lambda d: np.maximum(np.sqrt((d * d).sum(1, keepdims=True)), 1e-9)
    for n in range(-min(len(root), int(1 / c.dt)), len(root)):                    # one second before the film, so that it hangs already
        i = max(n, 0)
        R = r(i) * L
        for s in (.5, 1.):
            v = (p - q) * np.exp(-air * h)
            q, p = p.copy(), p + v + np.array([0, 0, -g]) * h * h
            p[:, 0] = root[max(i - 1, 0)] * (1 - s) + root[i] * s
            for j in range(N):
                w = k[j] * (p[:, j] + R[:, j] - p[:, j + 1])                      # drawn back to its shape, without gaining speed by it
                p[:, j + 1] += w
                q[:, j + 1] += .92 * w
            for f in solids:
                p[:, 1:] = np.asarray(f(p[:, 1:].reshape(-1, 3))).reshape(m, N, 3)
            for _ in range(3):
                for j in range(N):
                    d = p[:, j + 1] - p[:, j]
                    d = d * (1 - L[:, j] / size(d))
                    w = 0. if j == 0 else .5
                    p[:, j] += w * d
                    p[:, j + 1] -= (1 - w) * d
                for j in range(N - 1):                                            # it bends, it does not fold
                    d = p[:, j + 2] - p[:, j]
                    d = d * np.maximum(1 - bend * (L[:, j] + L[:, j + 1]) / size(d), -1e9) * (size(d) < bend * (L[:, j] + L[:, j + 1]))
                    p[:, j + 2] -= d * (1. if j == 0 else .5)
                    p[:, j] += d * (0. if j == 0 else .5)
        out[i] = p
    return out


def hang(c, root, cord, down, push=(), swing=(0., 0.), spin=0., loses=.05, small=.5, twist=6., g=9.81):
    """One stiff thing on a cord, a chain or a rod that is moved by a push, a draught or its own root: a lamp, a sign, a bell, a bucket, a load on a hook, a medal, a swing. It repeats itself and that is right: nothing of it is keyed.
    root: (3,) or (n, 3), where it hangs from (the ceiling, a hand, a hook that travels). cord: metres to the thing's top; down: metres from its top to its middle of weight (0: it has none of its own).
    push: [(second, (x, y) in metres a second given to the weight, how long the hand stays on it)]; swing: (x, y) metres it is already out at the start, a film begins in the middle of something. spin: degrees a second it turns at the start; twist: seconds of a full turn there and back on its cord.
    loses: share of the swing lost in one there and back (.02 a heavy lamp on a thin cord, .05 a light shade, .15 in water or with rubbing). small: how much the thing nods on its own at the end of the cord (1 a soft cord, 0 a rod that is one piece with it); a push shows it, a quiet swing hardly.
    Returns dict: at (n, 3) the thing's top, R (n, 3, 3) its turn (z up along it), line (n, 3) the cord's direction from the thing up to the root, weight (n, 3), period in seconds.
    Period: 2 pi sqrt((cord + down) / g); no other number looks like weight."""
    n, dt = len(c.t), c.dt
    P0 = np.broadcast_to(np.asarray(root, float), (n, 3))
    A = np.gradient(np.gradient(P0, dt, axis=0), dt, axis=0)
    L = cord + down
    w = np.sqrt(g / L)
    z = -np.log(max(1 - loses, 1e-3)) / (2 * np.pi)
    x, v = np.array([*swing, 0.], float), np.zeros(3)
    l2 = max(down, 1e-3) * 1.35                                                          # the nod: the thing about its own top, quicker than the swing
    w2, z2 = np.sqrt(g / l2), .035
    q, qv = x / L, np.zeros(3)
    a, av = 0., np.radians(spin)
    X, Q, S = np.empty((n, 3)), np.empty((n, 3)), np.empty(n)
    for i in range(n):
        f = np.zeros(3)
        for at, p, took in push:
            if at <= c.t[i] < at + took:
                f += np.array([p[0], p[1], 0.]) / took
        acc = -g / L * x * np.sqrt(max(1 - (x @ x) / L ** 2, .05)) - 2 * z * w * v - A[i] * (1, 1, 0) + f
        v = v + acc * dt
        x = x + v * dt
        qa = -w2 ** 2 * q - 2 * z2 * w2 * qv - (acc * cord / L + A[i] * (1, 1, 0)) / l2       # the thing's own lean, seen from its top, which the cord carries to and fro
        qv = qv + qa * dt
        q = q + qv * dt
        av += (-(2 * np.pi / twist) ** 2 * a - 2 * .03 * (2 * np.pi / twist) * av) * dt
        a += av * dt
        X[i], Q[i], S[i] = x, q, a
    up = np.c_[-X[:, :2], np.sqrt(np.maximum(L ** 2 - (X[:, :2] ** 2).sum(1), 1e-9))] / L
    lean = np.c_[-Q[:, :2], np.ones(n)]
    Z = up + small * (lean / np.linalg.norm(lean, axis=1, keepdims=True) - up) if down > 0 else up
    Z /= np.linalg.norm(Z, axis=1, keepdims=True)
    e = np.stack([np.cos(S), np.sin(S), 0 * S], 1)
    e = e - Z * (e * Z).sum(1, keepdims=True)
    e /= np.linalg.norm(e, axis=1, keepdims=True)
    at = P0 - up * cord
    return dict(at=at, R=np.stack([e, np.cross(Z, e), Z], -1), line=up, weight=at - Z * down, period=2 * np.pi / w)


def unrest(t, seed=0, dims=1, rate=.5):
    """Slow wandering that never repeats; about 1 in size. rate: how often a second it changes its mind. Different seed for every part."""
    r = np.random.default_rng(seed)
    f = rate * np.exp(r.uniform(-1.1, 1.1, (7, dims)))
    a = (f / rate) ** -.7
    a /= np.sqrt((a ** 2).sum(0) / 2)
    x = (a * np.sin(2 * np.pi * f * np.asarray(t)[:, None, None] + r.uniform(0, 6.283, (7, dims)))).sum(1)
    return x[:, 0] if dims == 1 else x


def give_way(need, dt, lead=.18):
    """How far something steps aside, so that it never passes through what is in its way: need = how much it lacks on each sample (0 = free), found with the thing's own shape. Back comes a smooth way that is never less than that,
    begins about `lead` seconds before and ends as long after. Add it along the free side: W += out * give_way(need, c.dt)[:, None]. Where it must arrive (a grip) need has to be 0 already, `lead` before."""
    need = np.maximum(np.asarray(need, float), 0)
    k = max(1, int(round(lead / dt / 2)))
    pad = np.pad(need, 2 * k, mode="edge")
    top = np.max(np.lib.stride_tricks.sliding_window_view(pad, 2 * k + 1), axis=1)          # the highest within half the lead, then an average as wide: never below what is needed
    w = np.hanning(2 * k + 3)[1:-1]
    return np.convolve(top, w / w.sum(), mode="valid")


def held(n, on=2, quick=(), still=()):
    """Drawn timing laid over a finished movement: which frame's pose is shown at frame i. Use it last, on the poses only: P[held(len(P), 2, quick=[(40, 47)], still=[(30, 38)])]; camera, effects and what flies stay on every frame.
    on: each drawing stays 2 or 3 frames. quick: (first, last) stretches where every frame is a new drawing (the blow, the leap, a whip of hair); a new drawing always falls on their first frame, so no blow is swallowed.
    still: stretches held on ONE drawing (the wind-up at its furthest, the pose after the hit). Hair, cloth and breath go on through a hold, with their own held(). The movement under it must be right on every frame first."""
    out, last = np.zeros(n, int), 0
    inside = lambda i, R: next((r for r in R if r[0] <= i <= r[1]), None)
    for i in range(n):
        q, h = inside(i, quick), inside(i, still)
        if i == 0 or q or (h and i == h[0]) or (not h and (i - last >= on or inside(i - 1, still) or inside(i - 1, quick))):
            last = i
        out[i] = last
    return out


def moments(a, b, every, seed=0, uneven=.6, least=.1):
    """Times between a and b, about 'every' seconds apart but never even: for blinks, glances, chews, sparks, drops."""
    r, t, out = np.random.default_rng(seed), a, []
    while True:
        t += max(least, every * np.exp(uneven * r.standard_normal()) * np.exp(-uneven ** 2 / 2))
        if t >= b:
            return out
        out.append(t)


# ------------------------------------------------------------------------------------------------ on the ground

def eyes(c, looks=(), shut=(), blinks=None, every=4., play=.06, restless=1., quick=1., seed=0):
    """What a living eye does by itself, for whatever has eyes: it jumps, it holds with a slow drift, its pupil is never of one size, it blinks when it looks elsewhere.
    looks: (second, yaw, pitch) in degrees, the places it must look at. shut: (from, to) when it is closed for longer. blinks: seconds, or None: on about half of the wide looks and about once in `every` seconds, some of them double.
    play: how far the pupil goes with interest (.03 to .06 people, .2 a parrot). restless: small looks of its own between yours. quick: 1 a person's blink (.3 s); 2 a bird's.
    Returns dict: gaze (n, 2) yaw and pitch; pupil (n,) as a share of its usual size; lid (n,) 0 open, 1 shut; pull (n,) how far the skin around goes along with the lids."""
    t, r, end = c.t, np.random.default_rng(seed), c.t[-1]
    L = sorted([(float(a), float(y), float(p), 1) for a, y, p in looks])
    own, last = [], (0., 0.)
    for m in moments(t[0] + .3, end, 1.5 / max(restless, 1e-3), seed + 1) if restless > 0 else ():
        near = [q for q in L if q[0] <= m]
        y, p = near[-1][1:3] if near else last
        if all(abs(m - q[0]) > .35 for q in L):
            own.append((float(m), y + r.normal() * 2.5, p + r.normal() * 1.2, 0))
    L = sorted(L + own)
    g, at, wide = np.zeros((len(t), 2)), np.array(L[0][1:3]) if L and L[0][0] <= t[0] else np.zeros(2), []
    size = np.ones(len(t))
    for a, y, p, given in L:
        to = np.array([y, p])
        d = np.linalg.norm(to - at)
        w = np.clip((t - a) / (.022 + .0022 * d), 0, 1)                                # an eye does not glide: it is there within one to three frames
        g += (w ** 3 * (10 - 15 * w + 6 * w * w))[:, None] * (to - at)
        if d > 8:
            wide.append(a)
        q = np.maximum(t - a, 0)
        size -= play * min(1., .3 + d / 25) * r.uniform(.6, 1.2) * (1 - np.exp(-q / .1)) * np.exp(-q / r.uniform(.4, .9)) * 1.5
        at = to
    g += np.zeros(2) if g.any() or not L else np.array(L[0][1:3])
    if L and L[0][0] <= t[0]:
        g += np.array(L[0][1:3])
    g += unrest(t, seed + 2, 2, .35) * .5
    if blinks is None:
        blinks = [a for a in wide if r.random() < .55]
        for m in moments(t[0] + .5, end, every, seed + 3):
            if all(abs(m - b) > every * .4 for b in blinks) and not any(a - .3 < m < b + .3 for a, b in shut):
                blinks.append(float(m))
        blinks += [b + .5 / quick for b in blinks if r.random() < .2]
    lid = np.zeros(len(t))
    for b in blinks:
        lid = np.maximum(lid, np.interp((t - b + .03) * quick, [0, .08, .13, .30], [0, 1, 1, 0]))
        q = np.maximum(t - b - .2 / quick, 0)
        size += play * .5 * (q > 0) * np.exp(-q / .35)                                  # wider after the dark, then it closes again
    for a, b in shut:
        lid = np.maximum(lid, np.interp(t, [a, a + .12 / quick, b, b + .28 / quick], [0, 1, 1, 0]))
    size += unrest(t, seed + 4, 1, .6).reshape(-1) * play * .35
    return dict(gaze=g, pupil=size, lid=lid, pull=spring(lid[:, None], c.dt, 9, .8)[:, 0], blinks=sorted(blinks))


def wave(c, places, begin, start=None, speed=.5, rise=.14, hold=.6, fall=.9, uneven=.25, seed=0):
    """Something that passes over a body: feathers or hair that rise, a shiver, goose bumps, petals that open, lamps that light, leaves in a gust. places: (k, 3) where each piece sits. begin: seconds, one per pass.
    start: where it begins (default the first place), or a direction as ("along", (x, y, z)). speed: metres a second over the body. Returns (n, k), 0 at rest, 1 raised: turn every piece about its own root by it.
    It rises fast and settles slowly, each piece a little in its own time; a crest that stands up as one is a lid."""
    P, r = np.asarray(places, float), np.random.default_rng(seed)
    if isinstance(start, tuple) and len(start) == 2 and isinstance(start[0], str):
        d = np.asarray(start[1], float)
        far = P @ (d / np.linalg.norm(d))
        far = far - far.min()
    else:
        far = np.linalg.norm(P - (P[0] if start is None else np.asarray(start, float)), axis=1)
    out = np.zeros((len(c.t), len(P)))
    for b in np.atleast_1d(begin):
        a = b + far / speed + r.normal(size=len(P)) * uneven * rise
        up, top, h, f = rise * r.uniform(1 - uneven, 1 + uneven, len(P)), r.uniform(1 - uneven, 1, len(P)), hold * r.uniform(1 - uneven, 1 + uneven, len(P)), fall * r.uniform(1 - uneven, 1 + uneven, len(P))
        q = c.t[:, None] - a
        w = np.clip(q / up, 0, 1)
        z = np.clip((q - up - h) / f, 0, 1)
        out = np.maximum(out, top * (w * w * (3 - 2 * w)) * (1 + .12 * np.exp(-((q - 1.3 * up) / (.5 * up)) ** 2)) * (1 - z * z * (3 - 2 * z)))
    return out


def shake(c, begin, took=.9, hz=6., deg=14., seed=0):
    """Shaking itself: a wet dog, a bird that settles its feathers, a head that refuses, a person who shivers. Degrees of turn about the long axis, (n,). It swells within a third, is strongest before the middle, runs out slower and smaller.
    hz: small 6 to 10 and more (a mouse 25), a big dog 4 to 5, a person 3 to 5. It travels: head first, trunk .1 s later, tail or skirt last, each with move.shift or follow(late=); what hangs swings twice as far as the bones. Eyes close before it and open after it.
    A roll about the line that points at the lens hardly shows, and one seen from the side shows only as ears, lips and hair flying: give the neck a third of the roll as a turn to the sides, let everything loose lag and swing past, and choose the view from the front quarter."""
    r = np.random.default_rng(seed)
    q = (c.t - begin) / took
    e = np.where((q > 0) & (q < 1), np.sin(np.pi * np.clip(q, 0, 1) ** .7) ** 1.2, 0)
    return deg * e * np.sin(2 * np.pi * (hz * (c.t - begin) * (1.08 - .16 * np.clip(q, 0, 1)) + r.uniform(0, .1)))


def steps(c, path, homes, ground=lambda x, y: 0 * x, reach=.3, took=.25, lift=.12, groups=None, ahead=.5, seed=0):
    """Feet for a body that travels. path: (n, 4) x, y, z, heading in radians, one row for every c.t. homes: (legs, 2) where each foot stands under the body, x ahead.
    A foot stays where it is until it is 'reach' away from its home, then it swings to where its home WILL be. groups: legs that may not be in the air
    with their neighbours, as [[0, 3], [1, 2]]; None = never two next to each other. Works for 2, 4, 6, 8 legs, on slopes, in turns and on the spot.
    Returns feet (n, legs, 3) and load (n, legs), 0 while the foot is in the air."""
    path, homes = np.asarray(path, float), np.asarray(homes, float)
    n, L = len(path), len(homes)
    r = np.random.default_rng(seed)
    g = {l: k for k, G in enumerate(groups or []) for l in G}

    def home(i):
        i = min(i, n - 1)
        a = path[i, 3]
        R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
        xy = homes @ R.T + path[i, :2]
        return np.c_[xy, ground(xy[:, 0], xy[:, 1])]
    foot, F, load = home(0), np.empty((n, L, 3)), np.ones((n, L))
    fly = [None] * L
    k = int(took / c.dt)
    for i in range(n):
        H = home(i)
        far = np.linalg.norm(foot[:, :2] - H[:, :2], axis=1)
        for l in np.argsort(-far):
            if fly[l] is not None:
                continue
            up = [m for m in range(L) if fly[m] is not None]
            free = all(g.get(m) == g.get(l) for m in up) if g else not any(abs(m - l) in (1, L - 1) for m in up)
            if far[l] > reach * (.85 + .3 * r.random()) * .5 and free:
                kk = max(2, int(k * (.9 + .2 * r.random())))
                e = home(i + kk + int(ahead * reach / max(np.linalg.norm(path[min(i + kk, n - 1), :2] - path[i, :2]) / kk, 1e-6) * .5) if np.linalg.norm(path[min(i + kk, n - 1), :2] - path[i, :2]) > 1e-4 else i + kk)[l]
                fly[l] = (i, kk, foot[l].copy(), e)
        for l in range(L):
            if fly[l] is not None:
                a, kk, p, e = fly[l]
                u = (i - a) / kk
                if u >= 1:
                    foot[l], fly[l] = e, None
                else:
                    w = u * u * u * (10 - 15 * u + 6 * u * u)
                    q = p + (e - p) * w
                    q[2] += lift * np.sin(np.pi * u ** .8) * min(1, .35 + np.linalg.norm(e - p) / reach)
                    q[2] = max(q[2], float(ground(q[0], q[1])))
                    foot[l] = q
                    load[i, l] = 0
        F[i] = foot
    return F, load


GAITS = dict(walk=((0, .5, .75, .25), .65), trot=((0, .5, .5, 0), .5), gallop=((0, .12, .55, .65), .25), walk2=((0, .5), .6), run2=((0, .5), .35))


def gait(c, path, homes, stride, phase, down=.6, lift=.12, ground=lambda x, y: 0 * x, least=None, uneven=.06, carried=(), seed=0, trail=0., past=0., skids=(), leg=None, change=.5):
    """Legs with a rhythm, for whatever runs, trots, gallops, scuttles: steps() is for careful feet, gait() for quick ones.
    path: (n, 4) x, y, z, heading for every c.t. homes: (legs, 2), x ahead, or (n, legs, 2) when the track changes on the way (a walker's feet run on two lines, a runner's on one). stride: way per full cycle (a number, or one value per c.t; longer when it is faster), so the beat follows from the speed.
    phase: 0..1 per leg, or the gaits by name as they follow each other, [(0, 'walk'), (1.2, 'gallop'), (3.1, 'walk')] (move.GAITS; from that second on, over 'change' seconds; 'down' then comes with them),
    or one row per c.t. Legs take a stride or two to find a new order, as real ones do. down (a number or one per c.t): share of the cycle a foot stands (.6 walk, .5 trot, .3 run: below 1 / groups there is a moment in the air). lift: a number, or one per c.t. least: slowest beat a second while it moves at all (default .8, and slower for a leg over 30 cm when 'leg' is given in metres: .45 / sqrt(leg), an elephant .33).
    leg: the leg's length: no foot can stand longer than its leg reaches (about its own length of way), so 'down' is cut to that at speed. Give it for whatever runs.
    trail, past (a number, or one per leg): how a foot swings. trail 0..1: it hangs behind before it comes forward (hind legs of a gallop .8, trot .2); past: it reaches beyond its landing place and comes back, share of the way it swings (fore legs of a gallop .12).
    skids: [(leg, second, metres, took)] a foot that slides on while it stands, quick at first and dying: brakes. Tell audit(slides=...) the same frames.
    A foot lands where its home will be in the middle of its stand and stays there. It only stops when every foot is down. carried: legs held up. Returns feet (n, legs, 3), load (n, legs), phase (n,).
    A thing that is already on its way in the first frame has been on its way before it: two cycles are run in front and cut off."""
    path, homes = np.asarray(path, float), np.asarray(homes, float)
    H = homes if homes.ndim == 3 else np.broadcast_to(homes, (len(path),) + homes.shape)        # where each leg belongs, at every moment
    high_ = np.broadcast_to(np.asarray(lift, float), (len(path),))
    homes = H[0]
    if len(np.shape(phase)) == 2 and isinstance(phase[0][1], str):
        ph, dn = np.zeros((len(path), len(homes))), np.zeros(len(path))
        for j, (at, name) in enumerate(phase):
            (a, b), k = GAITS[name], np.clip((np.arange(len(path)) * c.dt - at) / change, 0, 1)
            k = k * k * (3 - 2 * k) if j else np.ones(len(path))
            ph += k[:, None] * ((np.asarray(a, float) - ph + .5) % 1 - .5)                 # the short way round
            dn += k * (b - dn)
        phase, down = ph, dn
    phase = np.broadcast_to(np.asarray(phase, float), (len(path), len(homes)))
    down = np.broadcast_to(np.asarray(down, float), (len(path),))
    if leg is not None:
        down = np.minimum(down, 1.0 * leg / np.maximum(np.broadcast_to(np.asarray(stride, float), (len(path),)), 1e-9))
    least = (min(.8, .45 / np.sqrt(leg)) if leg else .8) if least is None else least
    trail, past = (np.broadcast_to(np.asarray(q, float), (len(homes),)) for q in (trail, past))
    v0 = (path[1] - path[0]) / c.dt
    first = max(np.linalg.norm(v0[:2]) / float(np.ravel(stride)[0]), least)
    if np.linalg.norm(v0[:2]) > .05 * np.linalg.norm(np.diff(path[:, :2], axis=0), axis=1).max() / c.dt + 1e-9 and not getattr(c, "_warm", False):
        m = int(round(2 / (first * c.dt)))
        early = path[0] - np.arange(m, 0, -1)[:, None] * c.dt * v0 * (1, 1, 0, 0)

        class Before:
            dt, _warm = c.dt, True
        far = np.r_[np.full(m, np.ravel(stride)[0]), stride] if np.ndim(stride) else stride
        F, load, P = gait(Before, np.r_[early, path], np.r_[np.repeat(H[:1], m, 0), H], far, np.r_[np.repeat(phase[:1], m, 0), phase], np.r_[np.full(m, down[0]), down], np.r_[np.full(m, high_[0]), high_], ground, least, uneven, carried, seed, trail, past,
                          [(l, b + m * c.dt, *q) for l, b, *q in skids])
        return F[m:], load[m:], P[m:]
    n, L, r = len(path), len(homes), np.random.default_rng(seed)
    v = np.r_[np.linalg.norm(np.diff(path[:, :2], axis=0), axis=1), 0] / c.dt
    turn = np.abs(np.r_[np.diff(path[:, 3]), 0]) / c.dt * np.linalg.norm(homes, axis=1).mean()
    v = np.maximum(v, turn)
    top = np.percentile(v, 95) + 1e-9
    beat = np.where(v > .02 * top, np.maximum(v / stride, least), 0)
    P = np.cumsum(beat) * c.dt
    land = .7 * np.median(beat[beat > 0]) if (beat > 0).any() else least              # a foot in the air when the body stops is still put down at about its usual pace

    def home(i, l):
        i = int(np.clip(i, 0, n - 1))
        a = path[i, 3]
        x, y = H[i, l]
        X = path[i, 0] + x * np.cos(a) - y * np.sin(a)
        Y = path[i, 1] + x * np.sin(a) + y * np.cos(a)
        return np.array([X, Y, float(ground(X, Y))])
    F, load, size = np.empty((n, L, 3)), np.ones((n, L)), np.median(stride)
    for l in range(L):
        q, foot, fly = phase[0, l] % 1. + r.uniform(-uneven, uneven) * .5, home(0, l), None
        if q % 1 >= down[0]:
            q = 0.
        for i in range(n):
            if l in carried:
                F[i, l], load[i, l] = home(i, l) + (0, 0, 2 * high_[i]), 0
                continue
            u = q - np.floor(q)
            if fly is None and beat[i] > 0 and (u >= down[i] or leg is not None and u > .1 and np.linalg.norm((foot - home(i, l))[:2]) > .75 * leg):      # its time is over, or the body has left it behind                             # it lifts; where will its home be in the middle of the next stand?
                fly = (u, np.floor(q) + 1, foot.copy(), np.r_[r.uniform(-1, 1, 2) * uneven * size * .4, 0], high_[i] * r.uniform(.8, 1.2))
            if fly is not None:
                u0, full, p, miss, high = fly
                e = home(np.searchsorted(P, P[i] + max(full - q, 0) + .5 * down[i]), l) + miss                          # aimed anew all the way: the body may brake or turn while the foot is in the air
                e[2] = float(ground(e[0], e[1]))
                w = min((q - (full - 1) - u0) / (1 - u0), 1)
                m = w ** (1 + trail[l])
                m = m * m * (3 - 2 * m) + past[l] * w ** 6 * (1 - w) ** 2 / .01112
                foot = p + (e - p) * m + (0, 0, high * np.sin(np.pi * w ** .75))
                load[i, l] = 0
                if q >= full:
                    foot, fly = e, None
            else:
                for l_, at, far_, *took in skids:
                    w = (i * c.dt - at) / (took[0] if took else .35)
                    if l_ == l and 0 <= w < 1 and v[i] > 1e-6:
                        g = far_ * 2 * (1 - w) * c.dt / (took[0] if took else .35)
                        d = path[min(i + 1, n - 1), :2] - path[max(i - 1, 0), :2]
                        foot = foot + np.r_[d / (np.linalg.norm(d) + 1e-12) * g, 0]
                        foot[2] = float(ground(foot[0], foot[1]))
            F[i, l] = foot
            off = (P[i] + phase[i, l] - q + .5) % 1 - .5                                 # a leg that lost the beat finds it again
            q += c.dt * (max(beat[i], least, land) if fly is not None else beat[i]) * (1 + np.clip(off, -.25, .25) + uneven * np.sin(7 * i * c.dt + 9 * l))
    return F, load, P


def soles(c, F, load, way, size, stand=25., peel=65., hang=25., reach=3., off=.5, heel=True, late=1.3):
    """The last short piece of a leg, between the ankle (or wrist) and the ground: a foot, a paw, a hoof with its pastern. Without it a leg ends in a stick.
    F, load: one foot, (n, 3) and (n,), from gait() or steps(); it is the place of the ball of the foot, the part that leaves last. way: heading in radians, (n,) or a number. size: length from the ball to the ankle.
    peel, hang, reach, off and late may be (n,): each step takes them at the moment it leaves or lands (a slow or an old walker peels less; whoever breaks into a run rolls off as a runner from that step on).
    Angles in degrees between that piece and the ground, seen from the ball backwards. stand: while it carries (a person 25: the heel is down, the ankle a hand's breadth up; a dog's front paw 55, its hind one 40, a horse's pastern 50). peel: as it leaves,
    the ankle rises over the ball during the last share 'off' of the stand (people .5: the heel leaves as soon as the hip has passed over it; too late and the body has to dip for the leg behind; a gallop .5). hang: added in the air just after leaving, when it folds and trails (a dog's front paw 80 at a gallop). reach: just before it lands.
    heel=True (people, bears): it lands on the heel with the ball still up, and the ball comes down after it; False (dogs, cats, horses, a runner on his toes): ball first, reach 25 to 35.
    late: how long the heel waits before it hurries: 1.3, a walking person 2.2 (a third of the way up after three fifths of the time).
    Returns the ankle's place (n, 3), where the leg above has to end; the ball's place (n, 3), lifted while only the heel is down; the angle (n,). Nothing slides: it turns about the ball, and about the heel while that is all that stands."""
    from .act import pchip
    F, on = np.asarray(F, float), np.asarray(load) > .5
    n, a = len(F), np.full(len(F), float(stand))
    Pe, Ha, Re, Of, La = (np.broadcast_to(np.asarray(x, float), (n,)) for x in (peel, hang, reach, off, late))   # each step takes them at the moment it leaves or lands
    ss = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
    runs = _runs(on)
    usual = np.median([e - b for b, e in runs]) if runs else 1
    for j, (b, e) in enumerate(runs):
        m = e - b
        peel, off, late, reach = Pe[min(e, n - 1)], Of[min(e, n - 1)], La[min(e, n - 1)], Re[b]
        if e < n:                                                                      # it leaves: the ankle comes up over the ball
            k = np.arange(b, e)
            a[b:e] = stand + (peel - stand) * ss((k - (e - off * max(m, .5 * usual))) / max(off * max(m, .5 * usual), 1)) ** late
        if b > 0:                                                                      # it lands: from the reach to the stand, within a tenth of a second, no more than a quarter of the stand
            q = max(int(min(.1 / c.dt, .25 * usual)), 1)
            w = 1 - ss(np.arange(min(q, m)) / q)
            a[b:b + len(w)] += (reach - stand) * w
    for (b0, e0), (b1, e1) in zip(runs, runs[1:]):
        u = (np.arange(b1 - e0) + .5) / max(b1 - e0, 1)
        peel, hang, reach = Pe[e0], Ha[e0], Re[b1]
        a[e0:b1] = np.interp(u, [0, 1], [peel, reach]) if b1 - e0 < 4 else pchip((0, .3, .72, 1), (peel, peel + hang, .5 * (stand + reach) + .25 * hang, reach))(u)
    if runs and runs[-1][1] < n:
        e0 = runs[-1][1]
        peel, hang = Pe[e0], Ha[e0]
        a[e0:] = peel + (stand + .4 * hang - peel) * ss(np.arange(n - e0) * c.dt / .3)
    if runs and runs[0][0] > 0:
        peel, hang, reach = Pe[0], Ha[0], Re[runs[0][0]]
        b1 = runs[0][0]                                                                # the film opens in the middle of a swing
        gap = max([y[0] - x[1] for x, y in zip(runs, runs[1:])] or [usual])
        a[:b1] = pchip((0, .3, .72, 1), (peel, peel + hang, .5 * (stand + reach) + .25 * hang, reach))(np.clip(1 - (b1 - np.arange(b1)) / gap, 0, 1))
    h, r = np.broadcast_to(np.asarray(way, float), (n,)), np.radians(a)
    back = np.stack([-np.cos(h), -np.sin(h), 0 * h], 1)
    ball = F + np.array([0, 0, 1.]) * (size * np.maximum(np.sin(np.radians(stand)) - np.sin(r), 0) * (1. if heel else 0.))[:, None]
    if heel:                                                                           # while the ball comes down it turns about the heel: the heel stays, the ball goes round it
        ball = ball + size * back * np.minimum(np.cos(np.radians(stand)) - np.cos(np.minimum(r, np.radians(stand))), 0)[:, None]
    return ball + size * (back * np.cos(r)[:, None] + np.array([0, 0, 1.]) * np.sin(r)[:, None]), ball, a


def stand(c, feet, load, height, f=2.2, z=.5):
    """The body that rests on those feet: height above them, pitch and roll in degrees, all answering like a weight on legs. Returns (n, 3)."""
    w = spring(load + .15, c.dt, 5, 1)
    w = w / w.sum(1, keepdims=True)
    m = (feet * w[..., None]).sum(1)
    q = feet - m[:, None]
    A = np.einsum("tl,tli,tlj->tij", w, q[..., :2], q[..., :2]) + 1e-6 * np.eye(2)
    s = np.linalg.solve(A, np.einsum("tl,tli,tl->ti", w, q[..., :2], q[..., 2])[..., None])[..., 0]
    return spring(np.c_[m[:, 2] + height, np.degrees(np.arctan(s))], c.dt, f, z)


def trunk(c, phase, leg, kind="trot", down=.5, lands=(.9, .35), much=1., seed=0, change=.5):
    """What the trunk of a four-legged runner does over its legs, from the phase gait() returned. leg: height of the hips. kind: walk, trot, gallop, or the same list of (second, name) that gait() had. lands: in a gallop, the phase at which the first front and the first hind foot land (1 - their phase in gait).
    Returns dict, each (n,): rise (add to the height), pitch (degrees, nose up +), bend (degrees over the whole back, rounded +), sway (to the side of the legs that stand first +), tail (degrees up, late).
    Tracked: a trotting dog goes up and down by 13 % of its leg twice a stride with a back that hardly bends; a galloping one rounds and stretches its back once a stride and its tail swings through about 90 degrees."""
    if not isinstance(kind, str):
        out = {}
        for j, (at, name) in enumerate(kind):
            k = np.clip((c.t - at) / change, 0, 1)
            k = k * k * (3 - 2 * k) if j else 1 + 0 * k
            for q, x in trunk(c, phase, leg, name, GAITS[name][1], lands, much, seed).items():
                out[q] = out.get(q, 0 * k) * (1 - k) + x * k
        return out
    P, o = np.asarray(phase, float), 2 * np.pi
    on = spring(np.clip(np.gradient(P, c.dt) / (np.percentile(np.gradient(P, c.dt), 90) + 1e-9), 0, 1)[:, None], c.dt, 3, 1)[:, 0]          # no running on the spot
    k = on * much * (1 + .18 * unrest(c.t, seed, 1, 1.2))
    z = 0 * P
    if kind == "gallop":
        b = np.cos(o * (P - lands[1] + .04))
        r, pit, ben, sw = .09 * leg * np.cos(o * (P - lands[1] + .12)), 6 * np.cos(o * (P - lands[0] + .10)), 24 * b, z
        tail = 45 * b
    else:
        A, B = (.065, 1.6) if kind == "trot" else (.02, 1.)
        r, pit, ben = -A * leg * np.cos(2 * o * (P - down / 2)), B * np.sin(2 * o * (P - down / 2)), 1.5 * np.cos(2 * o * (P - down / 2))
        sw = (.02 if kind == "trot" else .05) * leg * np.cos(o * (P - down / 2))
        tail = (18 if kind == "trot" else 6) * np.cos(2 * o * (P - down / 2))
    late = shift((tail * k)[:, None], c.dt, .07)[:, 0]
    return dict(rise=r * k, pitch=pit * k, bend=ben * k, sway=sw * k, tail=late)


def leap(c, start, end, leg, off, high=None, deep=.4, soft=.45, ready=1., g=9.81):
    """A jump of anything with legs (or a spring), from what weight allows. start, end: where the hips stand before and after (3,), z = standing height there. leg: hip height. off: the second it leaves the ground.
    high: how far the hips rise above the higher of the two (default a third of the leg, more for a long way). deep, soft: how far it sinks at most to load and to land, in legs (a small hop takes less by itself). ready: 1.6 = a careful one, .6 = startled.
    Returns dict: place (n,3) of the hips, sink (n,) how far the legs are folded, in legs, air (n,) True in flight, way (n,3) unit direction of travel (lay the body along it), and times: down, push, off, land, low, up.
    Nothing here is eased by taste: the push lasts 2 x its length / the speed at the take-off, the flight is a fall, the landing brakes that same speed over the give of the legs, once."""
    p, q = np.asarray(start, float), np.asarray(end, float)
    way = np.linalg.norm((q - p)[:2])
    high = high if high is not None else max(.33 * leg, .16 * way)
    top = max(p[2], q[2]) + high
    lift = max(.12 * leg, min((top - p[2] - 4 * deep * leg) / 5, .6 * leg))            # at the take-off the legs are straighter than in standing; for a high one the whole back stretches, so that the push stays near 4 g
    give = .12 * leg
    deep, soft = min(deep, max((top - p[2] - lift) / 1.2 / leg, .08)), min(soft, max((top - q[2] - give) / 1.2 / leg, .10))      # a small hop hardly folds
    soft = max(soft, min(((top - q[2]) / 4 - give) / leg, .85))                        # from high up it folds deeper
    vz = np.sqrt(2 * g * max(top - p[2] - lift, .01))
    fly = vz / g + np.sqrt(2 * max(top - q[2] - give, .01) / g)
    for what, a in (("take-off", vz ** 2 / 2 / (deep * leg + lift)), ("landing", max(top - q[2] - give, .01) * g / (soft * leg + give))):
        if a > 6 * g:
            print(f"move.leap: the {what} asks for {a / g:.0f} times its weight; an athlete gives 3, a cat 5, an insect far more. Lower it, or let it climb, roll or use its arms")
    vd = g * (fly - vz / g)
    flat = (q - p)[:2] / fly
    push = 2 * (deep * leg + lift) / vz                                                # an even push over the length of the legs
    lean, brake = flat * push / 2, 2 * (soft * leg + give) / vd
    slide = flat * brake / 2 * .8
    p0, q0 = p[:2] + lean * .35, q[:2] - slide * .5                                    # it leans out before it goes, and comes to rest a little further on
    flat = (q0 - p0 - lean) / fly
    t, down = c.t - off, max(.16, 2.4 * np.sqrt(2 * deep * leg / g)) * ready
    P, sink = np.zeros((len(t), 3)), np.zeros(len(t))
    P[:, :2], P[:, 2] = p[:2], p[2]
    e = lambda u: np.clip(u, 0, 1) ** 2 * (3 - 2 * np.clip(u, 0, 1))
    m = t < -push
    u = e((t[m] + push + down) / down)
    P[m, :2], sink[m] = p[:2] + u[:, None] * (p0 - p[:2]), deep * u
    m = (t >= -push) & (t < 0)
    u = ((t[m] + push) / push) ** 2
    P[m, :2], sink[m] = p0 + u[:, None] * flat * push / 2, deep - (deep + lift / leg) * u
    air = (t >= 0) & (t < fly)
    P[air, :2] = p0 + flat * push / 2 + t[air, None] * flat
    P[air, 2] = p[2] + lift + vz * t[air] - g * t[air] ** 2 / 2
    m = t >= fly
    w = t[m] - fly
    b = np.clip(w / brake, 0, 1)
    drop = (soft * leg + give) * (1 - (1 - b) ** 2)
    rise = max(.22, 1.5 * np.sqrt(leg / g))
    k = np.clip(w - brake, 0, None) / rise
    back = 1 - (1 + 3.4 * k) * np.exp(-3.4 * k)                                        # up again once, without a bounce
    P[m, 2] = q[2] + give - drop + back * soft * leg
    P[m, :2] = p0 + flat * (push / 2 + fly) + flat * brake / 2 * (1 - (1 - b[:, None]) ** 2) + e(k / 1.6)[:, None] * (q[:2] - p0 - flat * (push / 2 + fly) - flat * brake / 2)
    stand = np.where(t < 0, p[2], q[2])
    P[t < 0, 2] = p[2] - sink[t < 0] * leg
    sink[m] = (stand[m] - P[m, 2]) / leg
    v = np.gradient(P, c.dt, axis=0)
    n = np.linalg.norm(v, axis=1, keepdims=True)
    return dict(place=P, sink=sink, air=air, way=np.where(n > .05, v / np.maximum(n, 1e-9), 0), times=dict(down=off - push - down, push=off - push, off=off, land=off + fly, low=off + fly + brake, up=off + fly + brake + 1.6 * rise))


def falls(xyz, fps, air, unit=1., g=9.81, name="flight", say=True, most=0.):
    """Does it fly like something with weight? xyz (n,3): the centre of mass (centre()) of whatever jumped, was thrown or fell. air (n,) True while nothing holds it. unit: metres in one unit of xyz.
    In the air there is one pull, downwards, always the same: hanging at the top, or a curve drawn by hand, FAILS. For a flap, a parachute, a feather: not asked.
    most: for whoever jumps by its own strength: how many times its weight its push may be (6 for a cat or a spring, 4 for a person). The push is read from how far the centre of mass has risen before the feet leave,
    so xyz must be centre() of the body AS DRAWN, base and arms, not the curve you wanted: a parabola laid under a body whose legs hardly stretch flies well and was never thrown. 0 = something threw it, not asked."""
    x, a = np.asarray(xyz, float) * unit, np.asarray(air, bool)
    ok = True
    for i, j in _runs(a):
        if j - i < 5:
            continue
        t, y = np.arange(j - i) / fps, x[i:j]
        k = [np.polyfit(t, y[:, q], 2) for q in range(3)]
        pull, off = -2 * k[2][0], max(np.abs(np.polyval(k[q], t) - y[:, q]).max() for q in range(3))
        side = 2 * np.hypot(k[0][0], k[1][0])
        size = max(np.ptp(y[:, 2]), .02)
        bad = [w for w, z in ((f"falls with {pull:.1f} m/s2, the earth pulls {g:.1f}", abs(pull - g) > .2 * g), (f"leaves its curve by {100 * off:.1f} cm", off > .06 * size + .004), (f"is pushed sideways in the air ({side:.1f} m/s2)", side > .25 * g)) if z]
        note = ""
        if most and i > 2:
            z = x[max(0, i - int(1.2 * fps)):i + 1, 2]
            up, way = k[2][1], float(z[-1] - z[len(z) - 1 - int(np.argmin(z[::-1])):].min())      # the lowest it was just before, and how far it was lifted from there while it still stood
            if up > .3:
                n = up ** 2 / 2 / max(way, 1e-4) / g + 1
                note = f", pushed off at {up:.1f} m/s over {100 * way:.0f} cm, {n:.1f} times its weight"
                if n > most:
                    bad.append(f"leaves with {up:.1f} m/s after a push of only {100 * way:.1f} cm: that takes {min(n, 999):.0f} times its weight. Sink deeper before, or stretch further, or jump lower")
        ok &= not bad
        if say:
            print(f"move.falls, {name}, frames {i} to {j - 1}:", "FAIL: " + "; ".join(bad) if bad else f"PASS ({pull:.1f} m/s2{note})")
    return ok


def ride(c, wheels, base=1., track=.7, f=1.6, z=.3):
    """A body on springs over four wheels. wheels: (n, 4) ground height under front left, front right, back left, back right. Returns rise, pitch (nose up +), roll (left up +) in degrees."""
    w = np.asarray(wheels, float)
    raw = np.c_[w.mean(1), np.degrees(np.arctan2(w[:, :2].mean(1) - w[:, 2:].mean(1), base)), np.degrees(np.arctan2(w[:, [0, 2]].mean(1) - w[:, [1, 3]].mean(1), track))]
    return spring(raw, c.dt, f, z)


def on(at, R, p):
    """Where a point of a machine (a mount, a boat, a tray) is in the world. at (n, 3) and R (n, 3, 3): the machine's place and turn; p: (3,) or (n, 3) in its own frame. Hands on grips, feet on boards, a seat, a load: whatever the machine holds is given in ITS frame."""
    return np.asarray(at, float) + np.einsum("nij,nj->ni", np.asarray(R, float), np.broadcast_to(np.asarray(p, float), (len(R), 3)))


def off(at, R, x):
    """The other way: a place in the world seen from the machine. Give the checks (stays, stir, hovers) this for whoever rides: in the world everything travels, only against the machine does a frozen rider show."""
    return np.einsum("nji,nj->ni", np.asarray(R, float), np.asarray(x, float) - np.asarray(at, float))


def operator(xyz, fps, f=1.5, z=.8, keeps=.96, hand=.03, seed=3):
    """What somebody behind a camera points at while they follow something. xyz (n, 3): the middle of what they follow. They are late like any weight, but they know where it goes, so with its own speed they make up most of the lag (keeps); a sudden start or stop still catches them.
    hand: metres of unrest at the subject (0 on a good head). The pan is already going when the film begins. Then check with `grey.framed` that it never leaves the picture: too much lag loses a quick one."""
    p = np.asarray(xyz, float)
    n = int(2 * fps)
    run = np.concatenate([p[0] + (p[1] - p[0]) * np.arange(-n, 0)[:, None], p])
    v = spring(np.gradient(run, axis=0) * fps, 1 / fps, 1.4, 1.)
    return spring(run + keeps * z / (np.pi * f) * v, 1 / fps, f, z)[n:] + hand * unrest(np.arange(len(p)) / fps, seed, p.shape[1], .6)


def balance(c, way, base, high, ahead=None, held=None, soft=.10, g=9.81):
    """Two wheels, skates, a board, a runner in a bend: whatever stays up only by keeping its ground point under the weight. The WEIGHT has the movement; the wheels go where they must.
    way (n, 2): the path of the weight over the ground, with its speed in it, as smooth as a heavy thing goes. base: from rear wheel to front wheel. high: height of the weight of machine and rider together. ahead: how far it lies in front of the rear wheel (half of base).
    held (n,): radians it leans because something else holds it up (a foot on the ground, a stand), + to the left.
    Leaning in, steering the other way first (the tyres leave the line before the weight does) and the rear wheel cutting the bend all come out by themselves; none of them is keyed.
    Returns dict: at (n, 3) ground point of the rear wheel, R (n, 3, 3) the frame's turn (x ahead, y left, z up), front, lean (+ left), heading, steer (+ left), way (metres rolled, for `roll`), acc (ahead, left)."""
    w = np.asarray(way, float)[:, :2]
    b = base / 2 if ahead is None else ahead

    def smooth(x, bends=False):
        k = np.exp(-.5 * (np.arange(-int(4 * soft / c.dt), int(4 * soft / c.dt) + 1) * c.dt / soft) ** 2)
        m = len(k) // 2
        if bends:                                                                    # a way that starts or ends inside a bend goes on in the same bend outside the film
            u, o = np.arange(2 * m + 1.), np.arange(-m, 0.)
            f0, f1 = (np.polyfit(u, q, 2) for q in (x[:2 * m + 1], x[::-1][:2 * m + 1]))
            on_ = lambda f: np.stack([np.polyval(f[:, i], o) - np.polyval(f[:, i], 0) for i in range(x.shape[1])], 1)
            pad = np.concatenate([x[:1] + on_(f0), x, (x[-1:] + on_(f1))[::-1]])
        else:
            pad = np.concatenate([2 * x[:1] - x[m:0:-1], x, 2 * x[-1:] - x[-2:-m - 2:-1]])
        return np.stack([np.convolve(pad[:, i], k / k.sum(), "valid") for i in range(x.shape[1])], 1)
    w = smooth(w, True)
    v = np.gradient(w, c.dt, axis=0)
    a = np.gradient(v, c.dt, axis=0)
    fast = np.linalg.norm(v, axis=1)
    go = fast > max(.02 * fast.max(), 1e-6)
    h = np.unwrap(np.arctan2(v[go, 1], v[go, 0]))
    h = np.interp(np.arange(len(w)), np.flatnonzero(go), h)
    left = np.c_[-np.sin(h), np.cos(h)]
    side = (a * left).sum(1)
    lean = smooth(np.arctan2(side, g)[:, None])[:, 0] + (0 if held is None else np.asarray(held, float))
    p = w - left * (high * np.sin(lean - (0 if held is None else np.asarray(held, float))))[:, None]
    dp = np.gradient(p, axis=0)
    psi = np.empty(len(w))
    n0 = max(int(.1 / c.dt), 2)
    w0, q = (h[n0] - h[0]) / n0, h[0] - (h[n0] - h[0]) / n0 / c.dt                   # it was on its way for a second before the film began, in the same bend
    for i in range(int(1 / c.dt), 0, -1):
        g_ = h[0] - i * w0
        q += np.linalg.norm(dp[n0]) * np.sin(g_ - q) / b
    psi[0] = q
    for i in range(1, len(w)):                                                       # the rear wheel can only follow where the frame points: heading is what is left over, and at a standstill it rests
        q = psi[i - 1]
        psi[i] = q + (-np.sin(q) * dp[i, 0] + np.cos(q) * dp[i, 1]) / b
    e, n = np.c_[np.cos(psi), np.sin(psi)], np.c_[-np.sin(psi), np.cos(psi)]
    rear = p - b * e
    along = (dp * e).sum(1) / c.dt
    turn = np.gradient(psi, c.dt)
    steer = np.where(along > .25, np.arctan(base * turn / np.maximum(along, .25)), np.nan)
    ok = np.isfinite(steer)
    steer = spring(np.interp(np.arange(len(w)), np.flatnonzero(ok), steer[ok]) if ok.any() else np.zeros(len(w)), c.dt, 5., .9)
    cl, sl = np.cos(lean), np.sin(lean)
    z = np.zeros(len(w))
    R = np.stack([np.c_[e, z], np.c_[n * cl[:, None], -sl], np.c_[n * sl[:, None], cl]], 2)
    return dict(at=np.c_[rear, z], R=R, front=np.c_[rear + base * e, z], lean=lean, heading=psi, steer=steer, way=np.cumsum(np.maximum(along, 0)) * c.dt, acc=np.c_[(a * e).sum(1), side])


def carried(c, at, R, seat, tall=.5, gives=.5, rights=(.25, .5), slow=.7, f=1.7, z=.55, g=9.81):
    """What a trunk does on something that moves it: a rider, a driver, a passenger, a child on shoulders, somebody standing on a boat or a bus. One law for all: first it is thrown the way it was going, late and by its own weight; then the muscles bring it upright to what it FEELS as up.
    at, R: the carrier (see `on`); seat: where the body sits or stands on it, in its frame; tall: seat to top of the trunk. gives: how much a sudden push throws it (.2 braced on bars, .5 seated, .9 asleep); rights: how far it rights itself, fore and aft and sideways, slowly (slow, times a second): little against braking, where the arms and the seat hold it, about half in a bend or on a slope.
    On two wheels in a steady bend what is felt as up is the machine's own up, so the rider sits in line; in a quick flick the machine goes first and the trunk after it. In a car nothing leans, so the trunk goes outwards and comes back.
    Returns the trunk's turn in the world (n, 3, 3) and (fore, left) in radians against the carrier. Hips stay on the seat; add your own reasons (looking, reaching, tired) on top, and turn the head by the eyes: it keeps the horizon (about a third of the carrier's lean) and looks a second ahead of the way."""
    R = np.asarray(R, float)
    top = on(at, R, np.asarray(seat, float) + (0, 0, tall))
    m = int(.24 / c.dt)                                                              # shaking quicker than this is taken by the flesh and the seat, not by the trunk
    k = np.exp(-.5 * (np.arange(-m, m + 1) * c.dt / .08) ** 2)
    top = np.concatenate([2 * top[:1] - top[m:0:-1], top, 2 * top[-1:] - top[-2:-m - 2:-1]])
    top = np.stack([np.convolve(top[:, i], k / k.sum(), "valid") for i in range(3)], 1)
    acc = np.gradient(np.gradient(top, c.dt, axis=0), c.dt, axis=0)
    acc[:m], acc[-m:] = acc[m], acc[-m - 1]
    felt = np.einsum("nji,nj->ni", R, acc + (0, 0, g))
    ang = np.clip(np.arctan2(felt[:, :2], np.maximum(felt[:, 2:], .2 * g)), -.7, .7)
    calm = spring(ang, c.dt, slow, 1.)
    tilt = spring(np.asarray(rights) * calm - gives * (ang - calm), c.dt, f, z)
    cf, sf, cl, sl = np.cos(tilt[:, 0]), np.sin(tilt[:, 0]), np.cos(tilt[:, 1]), np.sin(tilt[:, 1])
    o, i = np.zeros(len(R)), np.ones(len(R))
    fore = np.stack([np.c_[cf, o, -sf], np.c_[o, i, o], np.c_[sf, o, cf]], 2)
    side = np.stack([np.c_[i, o, o], np.c_[o, cl, -sl], np.c_[o, sl, cl]], 2)
    return R @ side @ fore, tilt


def walker(c, way, ground=lambda x, y: 0 * x, eye=1.62, pace=1.24, begin=1.2, rest=2., looks=(), seed=0, much=1.):
    """Somebody who walks with a camera (or only the eyes of whoever walks). way: (k, 2) points on the ground, in metres. pace: metres a second on flat straight ground.
    looks: [(second, seconds, turn, pitch)] glances away from the way, in degrees. Speed follows slope and bends, steps follow the distance gone, height is lowest
    at the footfall, the gaze turns before the body. rest: seconds of standing at the end; the last change of weight is in there.
    Returns dict: eye (n, 3), turn, pitch, roll in degrees (turn 0 = along +y, to the left +), falls (seconds of the footfalls: put the sound of the steps there), gone."""
    way = np.asarray(way, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(way, axis=0), axis=1))]
    q = np.linspace(0, d[-1], max(int(d[-1] / .05), 8))
    X = np.stack([np.interp(q, d, way[:, k]) for k in (0, 1)], 1)
    w = np.hanning(2 * max(int(.6 / (q[1] - q[0])), 1) + 1)
    w /= w.sum()
    pad = len(w) // 2
    X = np.stack([np.convolve(np.pad(X[:, k], pad, mode="reflect", reflect_type="odd"), w, "valid") for k in (0, 1)], 1)
    a = np.unwrap(np.arctan2(*np.gradient(X, axis=0).T))
    z = np.array([float(ground(*p)) for p in X])
    z = np.convolve(np.pad(z, pad, mode="edge"), w, "valid")
    g, b = np.gradient(z, q), np.abs(np.gradient(a, q))
    v0 = pace / (1 + np.where(g < 0, -1.05 * g, .55 * g) * 2 + .75 * b)
    n, dt = len(c.t), c.dt
    s, v, S, V = 0., 0., np.zeros(n), np.zeros(n)
    for i in range(n):                                                             # it starts and stops with what legs can do, and the stop is planned
        want = 0. if c.t[i] < begin else min(np.interp(s, q, v0), np.sqrt(max(2 * .9 * (q[-1] - s), 0)))
        v += np.clip(want - v, -1.3 * dt, 1.1 * dt)
        s = min(s + v * dt, q[-1])
        S[i], V[i] = s, v
    r = np.random.default_rng(seed)
    fall, k, at = [], 0, 0.
    ph = np.zeros(n)
    while True:                                                                    # steps from the way gone, not from the clock
        i = min(np.searchsorted(S, at), n - 1)
        long = np.clip(.41 + .21 * V[min(i + 3, n - 1)], .45, 1.) * r.uniform(.94, 1.06)
        j = np.searchsorted(S, at + long)
        if j >= n or at + long > q[-1]:
            break
        ph[i:j] = k + (S[i:j] - at) / long
        ph[j:] = k + 1
        fall.append(c.t[j])
        at += long
        k += 1
    go = spring(np.clip(V / pace, 0, 1.2), dt, 1.5, 1.)
    st = 1 + .22 * unrest(c.t, seed + 5, 1, 1.)
    up = .021 * much * go * st * (.5 - .5 * np.cos(2 * np.pi * ph) - .5)
    side = .023 * much * go * st * np.sin(np.pi * ph)
    knock = np.zeros(n)
    for f in fall:
        u = c.t - f
        knock += np.where(u >= 0, np.exp(-np.clip(u, 0, 9) / .075) * np.sin(2 * np.pi * 7.3 * u), 0) * r.uniform(.6, 1.2)
    i_ = lambda x, s_: np.interp(s_, q, x)
    ahead = np.minimum(S + 1.35 + .55 * V, q[-1])
    body, gaze = i_(a, S), i_(a, ahead)
    turn, pit = np.degrees(gaze), np.degrees(np.interp(ahead, q, np.arctan(g))) * .6 - 9 * go - 3
    for t0, lasts, dy, dp in looks:
        e = Track((0., 0.), law((40, .5)), skew=.4)
        e.go((dy, dp), begin=t0)
        e.go((0, 0), begin=t0 + lasts)
        turn, pit = turn + e(c.t)[:, 0], pit + e(c.t)[:, 1]
    turn, pit = spring(turn, dt, 1.2, .95), spring(pit, dt, 1.2, .95)
    end = Track(0., lambda x: .9, over=.05)
    last = c.t[np.searchsorted(S, q[-1] - .02)] if S[-1] > q[-1] - .02 else 1e9
    if last + .6 < c.t[-1]:
        end.go(1., begin=last + .5)
    h = unrest(c.t, seed + 1, 3, .7) * (.35 + .65 * go)[:, None]
    P = np.stack([i_(X[:, 0], S), i_(X[:, 1], S)], 1)
    nrm = np.stack([np.cos(body), -np.sin(body)], 1)
    P = P + nrm * (side + .035 * end(c.t) + .010 * h[:, 0])[:, None]
    eye_ = np.c_[P, i_(z, S) + eye + up - .005 * much * go * np.abs(knock) + .004 * np.sin(2 * np.pi * .27 * c.t) * (1 - .6 * go) - .006 * end(c.t)]
    return dict(eye=eye_, turn=-(turn + .75 * much * go * np.sin(np.pi * ph) + .35 * h[:, 1]), pitch=pit + .36 * go * knock + .30 * h[:, 2] + .4 * go * np.cos(2 * np.pi * ph),
                roll=1.05 * much * go * np.sin(np.pi * ph) - .10 * np.gradient(turn, dt) * go, falls=np.array(fall), gone=S)


def roll(c, xyz, radius):
    """How far a wheel has turned (radians) after travelling along xyz: never a guessed spin."""
    d = np.linalg.norm(np.diff(xyz, axis=0), axis=1)
    return np.r_[0, np.cumsum(d)] / radius


# ------------------------------------------------------------------------------------------------ what gives it away

def heard(ends, fps, eye=None, unit=1., least=.35, full=9., files=None):
    """Every blow you can see, as cues for `encode.py --cues`: the frame, and how loud from how hard. ends: {name: (frames, 3)} the places that touch (soles, a ball, a cup, a claw). A blow is where the speed changes by more than `least` metres a second within two frames,
    much faster than the thing changed it before and after (a hand that only turns round is silent). full: the change of speed that is as loud as it gets (9: a ball dropped from a metre and a half; a footstep about 2); half of it is a quarter as loud. eye: (3,) or (frames, 3), where one listens: far off is weaker, and later by 340 m a second (at 50 m the axe falls silent, then sounds).
    unit: metres in one of your units. files: {name: "step.wav"}. Returns [{"file", "frame", "gain", "lead", "name"}], in order. Give a row of equal blows two or three different sounds: the same one twice is heard at once."""
    out = []
    for name, x in ends.items():
        x = np.asarray(x, float) * unit
        v = np.gradient(x, 1 / fps, axis=0) if len(x) < 4 else np.diff(x, axis=0) * fps
        jump = np.linalg.norm(v[1:] - v[:-1], axis=1)                                      # between frame i and i + 1 against i + 1 and i + 2: it happens at i + 1
        two = np.maximum(jump, np.r_[jump[1:] + jump[:-1], jump[-1:]] * .7)
        wide = max(2, int(round(.12 * fps)))
        last = -99
        for i in np.argsort(-two):
            around_ = np.r_[jump[max(0, i - wide):max(0, i - 1)], jump[i + 3:i + 3 + wide]]
            usual = np.median(around_) if len(around_) else 0.
            if two[i] < least:
                break
            if two[i] < 3. * usual + .5 * least or any(abs(i + 1 - q["at"]) < .07 * fps for q in out if q["name"] == name):
                continue
            far = 0. if eye is None else np.linalg.norm(x[i + 1] - np.asarray(eye, float).reshape(-1, 3)[min(i + 1, np.asarray(eye).reshape(-1, 3).shape[0] - 1)] * unit)
            out.append({"file": (files or {}).get(name, f"{name}.wav"), "frame": int(round(i + 1 + far / 340. * fps)), "gain": round(float(min(two[i] / full, 1.) ** 2 / max(far / 3., 1.)), 3), "lead": 0, "name": name, "at": int(i + 1)})
    return sorted(out, key=lambda q: q["frame"])


def sized(xyz, fps, was, now):
    """Movement studied on a body of one size, given to another: lengths go with the leg (or the arm, the wing: was, now, in the same unit), time with its square root. A cat's walk stretched to a tiger at the cat's own tempo looks like a toy; at sqrt(4) = twice as slow it has weight.
    xyz: (frames, ..., 3) from the ground up. Returns it at the same fps, with other length. Then let `whole` or the leg solver put the feet down again: never carry angles over to a body with other proportions and leave it at that."""
    x, k = np.asarray(xyz, float), float(now) / float(was)
    n = max(2, int(round((len(x) - 1) * k ** .5)) + 1)
    s = np.linspace(0, len(x) - 1, n)
    i = np.minimum(s.astype(int), len(x) - 2)
    t = (s - i).reshape(-1, *[1] * (x.ndim - 1))
    a, b = x[np.maximum(i - 1, 0)], x[np.minimum(i + 2, len(x) - 1)]                      # a curve through the frames, or every old frame shows as a corner
    p, q = x[i], x[i + 1]
    return k * (p + .5 * t * (q - a + t * (2 * a - 5 * p + 4 * q - b + t * (3 * (p - q) + b - a))))


def climb(c, holds, order, out=(0, -1, 0), size=.7, hang=.3, feet=(), rest=.35, seed=0):
    """A body that climbs: a wall, a tree, a rope ladder, a table leg. holds: {limb: [places it holds, one after the other]} (3,), z up. order: whose turn it is, one name a move, each taking its next hold. out: away from the wall. size: length of an arm in metres: a tiny climber is quicker, a giant slower. feet: which limbs are feet (they carry two thirds).
    The law: three hold while one moves. BEFORE a limb lets go the weight goes over to the others (that shift is what is seen as effort); the limb leaves the wall, comes from above or outside, feels, takes; only then do the legs push the body up. A body that rises while a hand is in the air is being pulled by a string.
    hang: how far the body's middle stands off the wall. Returns {limb: (frames, 3)}, body (frames, 3), load {limb: (frames,)} (share of the weight: press fingers, bend the hold and tighten the arm by it), moves [(name, lets go, takes hold)] in seconds. Then the limb solver, `whole` for the trunk, and the head: it looks at the next hold a third of a second before the hand goes."""
    g, k = np.random.default_rng(seed), np.sqrt(size / .7)
    names, away, t = list(holds), np.asarray(out, float) / np.linalg.norm(out), c.t
    ease = lambda a, b: (lambda q: q * q * q * (q * (6 * q - 15) + 10))(np.clip((t - a) / max(b - a, 1e-9), 0, 1))
    at = {n: np.repeat(np.asarray(holds[n][0], float)[None], len(t), 0) for n in names}
    part = {n: np.full(len(t), (2. if n in feet else 1.)) for n in names}
    now, moves, clock = {n: 0 for n in names}, [], .3 * k
    mean = lambda: np.mean([np.asarray(holds[n][now[n]], float) for n in names], 0)
    high = np.full(len(t), mean()[2])
    for n in order:
        a, b = (np.asarray(holds[n][now[n] + q], float) for q in (0, 1))
        far = np.linalg.norm(b - a)
        shift, reach = .45 * k * g.uniform(.8, 1.25), k * (.25 + .35 * np.sqrt(far / size)) * g.uniform(.85, 1.2)
        go, there = clock + shift, clock + shift + reach
        part[n] = part[n] * (1 - ease(clock, go) + ease(there, there + .4 * k))
        q = ease(go, there)
        lift = np.sin(np.pi * q)[:, None]
        at[n] = at[n] + q[:, None] * (b - a) + lift * (away * .16 * far + np.array([0, 0, .10 * far * (b[2] >= a[2])]))
        before = mean()[2]
        now[n] += 1
        push = .45 * k * g.uniform(.85, 1.2)
        high = high + ease(there + .1 * k, there + .1 * k + push) * (mean()[2] - before)
        moves.append((n, float(go), float(there)))
        clock = there + .1 * k + push + rest * k * g.uniform(.0, 1.)                       # uneven: now and then it hangs and looks
    if clock > t[-1]:
        print(f"move.climb: these {len(order)} moves take {clock:.1f} s, the clock has {t[-1]:.1f}")
    whole_ = sum(part.values())
    load = {n: part[n] / whole_ for n in names}
    body = sum(load[n][:, None] * at[n] for n in names)
    body[:, 2] = high
    body = body + away * hang * size
    return {n: c.frames(at[n]) for n in names}, c.frames(body), {n: c.frames(load[n]) for n in names}, moves


def _speed(x, fps):
    x = np.asarray(x, float)
    if x.ndim == 3 and x.shape[1:] == (3, 3):
        D = np.einsum("tji,tjk->tik", x[:-1], x[1:])
        return np.degrees(np.arccos(np.clip((np.trace(D, axis1=1, axis2=2) - 1) / 2, -1, 1))) * fps
    x = x[:, None] if x.ndim == 1 else x
    return np.linalg.norm(np.diff(x, axis=0), axis=1) * fps


def _way(x):
    """Velocity as a vector a frame: of a position, or of a turn."""
    x = np.asarray(x, float)
    if x.ndim == 3 and x.shape[1:] == (3, 3):
        D = np.einsum("tij,tkj->tik", x[1:], x[:-1])
        return np.stack([D[:, 2, 1] - D[:, 1, 2], D[:, 0, 2] - D[:, 2, 0], D[:, 1, 0] - D[:, 0, 1]], 1)
    return np.diff(x[:, None] if x.ndim == 1 else x, axis=0)


def _runs(m):
    m = np.r_[False, m, False].astype(int)
    a, b = np.nonzero(np.diff(m) == 1)[0], np.nonzero(np.diff(m) == -1)[0]
    return [(int(p), int(q)) for p, q in zip(a, b)]


PERSON = dict(trunk=.50, head=.08, uarm=.028, farm=.016, hand=.006, thigh=.10, shank=.046, foot=.014)      # shares of a grown person's mass, one arm and one leg; textbook values, rounded


def centre(pieces):
    """The centre of mass. pieces: [(from, to, share)] with from and to (n, 3) for a bone and its share of the mass (any scale: it is divided by the sum; PERSON is a start, a heavy
    head, a big belly, a load in the hand change it). Returns (n, 3). Goes into audit(weight=(centre, (supports, load))): slow and standing, it has to stay over what carries it."""
    w = sum(k for _, _, k in pieces)
    return sum((np.asarray(a, float) + .45 * (np.asarray(b, float) - np.asarray(a, float))) * k for a, b, k in pieces) / w


def stir(parts, fps, least=None, say=True):
    """Which parts of the rig never do anything? parts: {name: (n, 3) places or (n, 3, 3) turns}; a face's marks in the head's own frame, a hand's in the hand's. For each: how far it gets from its
    usual place, the share of the time it is on its way, how many separate moves. least: {name: reach it should have}. A part at 0 is not a rule broken, it is a question: would the real
    one stay still here? Returns {name: (reach, busy, moves)}."""
    out = {}
    for k, p in parts.items():
        p = np.asarray(p, float)
        p = p.reshape(len(p), -1)
        if p.shape[1] == 9:                                                              # turns: in degrees
            p = np.degrees(p) / 2 ** .5
        far = np.linalg.norm(p - np.median(p, 0), axis=1)
        reach = np.percentile(far, 99)
        v = np.r_[0, np.linalg.norm(np.diff(p, axis=0), axis=1)] * fps
        on = v > max(.5 * reach, 1e-6)
        out[k] = (reach, on.mean(), int((np.diff(on.astype(int)) == 1).sum()))
    if say:
        for k, (r, b, m) in sorted(out.items(), key=lambda q: q[1][1]):
            print(f"  {k:16s} reach {r:7.2f}   on its way {b:4.0%}   moves {m:3d}" + ("   DEAD" if r < 1e-3 else "   LITTLE" if least and r < least.get(k, 0) else ""))
    return out


def audit(parts, fps, cuts=(), alive=True, middle=(), angles={}, planted={}, weight=None, passive=(), holds=(), slip=None, speeds=None, still=None, say=True, first=0, grips={}, hits=(), slides={}, props=()):
    """parts: {name: (frames, 3) positions or (frames, 3, 3) turns}, one row a frame, every part that a viewer can see move.
    alive: a being, or a machine that behaves like one. middle: names of the parts everything hangs on (hips, chest, the car's body).
    angles: {joint: dict(deg=series, easy=(low, high), most=(low, high), free=series of True where nothing pushes on it)}. 'easy' is where the joint lies when it rests.
    holds: [(first, last)] frames in which it is MEANT to be still (it listens, it freezes, it lies in wait). Then only this is asked: that something in it still lives (breath, eyes, a finger).
    grips: {part: [(first, last)]} a hand or a foot that holds on to something there (move.hovers says whether it truly touches). Up to 3 s it may do nothing else; longer than that nobody holds without taking hold again. The feet of somebody who sits or stands at work may be named here too: then they may stay for twenty.
    hits: frames where something strikes or lets go: a landing, a knock, a push off the ground, a catch. There a part may change its speed in one frame (one frame before to one after). Name each with its cause in the notes; a jump nobody can name is a fault.
    slip: how far a planted foot may move in one frame, in your units (default: a hundredth of its usual step). Give the feet as they are DRAWN, after the reach was solved, not as they were wanted.
    slides: {foot: [(first, last)]} frames in which a loaded foot is MEANT to slide (a brake, ice, a ski): told, not failed.
    passive: names of what only hangs or swings: a pendulum may repeat itself.
    props: names of things that are used and have no will: a stick, a crutch, a ladder, a tool put down. While they stand they do nothing, and that is right; jumps and sliding are still asked of them.
    speeds: what beside() answered. This audit finds what is dead or broken; only the real speeds show what is too quick or too busy, so without them it says so.
    still: how much of the time the real one stood still in your study (0 to 1, the 'still' of pace() on its trunk). A heron that stalks: .9. The measured animal overrules the limits written here. For one stretch only, audit that stretch by itself: a film of several acts (walks, sits, listens) is audited act by act, each with its own 'still', and then once more as a whole with still=.9, which leaves only what is broken: jumps, joints, sliding feet, the same move again.
    Left out, calm is only listed under LOOK: go and count the real one in the same state. Never cure it by adding small moves to a calm subject; one film did, and its animal looked ill.
    planted: {foot: (positions (n, 3), load (n,))}. weight: (centre of mass (n, 3), (supports (n, how many, 3), load (n, how many))): per frame first, not per support.
    first: the film's number of your first row, when you audit one stretch by itself: every frame it names is then a frame of the film.
    cuts: frames where a new shot starts: between two shots a jump is allowed. Returns a dict; 'fail' holds what must be mended, 'look' what must be looked at."""
    if passive and set(parts) <= set(passive):                                        # a lamp on its cord, a flag, a chain: starting together and repeating is its nature
        print("move.audit: PASS | everything here only hangs or swings: nothing to judge as a will. Check its period and its loss (move.hang), and that something in the film acts")
        return dict(verdict="PASS", fail=[], look=[], numbers={})
    S = {k: _speed(v, fps) for k, v in parts.items()}
    n = len(next(iter(S.values())))
    ok = np.ones(n, bool)
    for q in cuts:
        ok[max(q - 1, 0):q] = False
    guess, still = still is None, still or 0.
    fail, look, num = [], [], {}
    calmly = look if guess else fail                                             # how still is too still only the real one can say: without its number calm is told, never failed
    if {q for q in set(planted) - set(parts) if not str(q).startswith(("heel", "ball"))}:
        look.append((f"planted {sorted(set(planted) - set(parts))}: no part has that name. Give a foot one name in both, or its steady beat is taken for a clock", 0))
    # a single frame that does not belong
    for k, s in S.items():
        near = np.stack([np.roll(s, 1), np.roll(s, -1), np.roll(s, 2), np.roll(s, -2)])
        top = np.percentile(s[ok], 90) + 1e-9
        for i in np.nonzero(ok & (s > 3.5 * near[:2].max(0)) & (s > 1.5 * top))[0]:
            if not any(abs(int(i) + 1 + first - h) <= 1 for h in hits):
                fail.append((f"{k} jumps for one frame", int(i) + 1))
        if np.asarray(parts[k]).ndim == 3:
            for i in np.nonzero(ok & (s / fps > 75))[0]:
                fail.append((f"{k} turns {s[i] / fps:.0f} degrees in one frame", int(i) + 1))
        v = _way(parts[k])
        back = np.r_[(v[1:] * v[:-1]).sum(1) < 0, False] & (s > .15 * top) & ok
        for a, b in _runs(back):
            if b - a >= 4:
                fail.append((f"{k} trembles from frame to frame ({b - a} frames): two solvers fighting, or noise too quick for this frame rate", a + 1))
    # who moves when
    ref = {k: max(np.percentile(s[ok], 95), 1e-9) for k, s in S.items()}
    M = np.stack([s > .06 * ref[k] for k, s in S.items()])
    M = np.stack([m & (s > 1e-6) for m, s in zip(M, S.values())])
    share = M[:, ok].mean(0)
    num["everything still"] = float((share == 0).mean())
    num["one part alone"] = float((M[:, ok].sum(0) == 1).mean()) if len(S) > 2 else 0.
    num["parts moving at once"] = float(share.mean())
    E = np.stack([s / ref[k] for k, s in S.items()]).mean(0)[ok]
    num["unevenness"] = float(E.std() / max(E.mean(), 1e-9))
    busy = np.ones(n, bool)
    for a, b in holds:
        busy[a:b] = False
    E = np.stack([s / ref[k] for k, s in S.items()]).mean(0)[ok & busy]
    wide = max(1, int(1.5 * fps))                                                     # beside the seconds around it: one great leap does not turn a calm listener into a statue
    near = np.array([E[max(0, i - wide):i + wide + 1].mean() for i in range(len(E))]) if len(E) else E
    calm = np.zeros(len(E), bool)
    for i, j in _runs(E < near / 3) if len(E) else []:
        calm[i:j] = j - i > .13 * fps                                                 # the turn of a swing passes through zero as well: only a stop that lasts is a stop
    num["nearly still"] = float(calm.mean()) if len(E) else 0.
    for a, b in holds:
        for i, j in _runs(np.stack([s for s in S.values()]).max(0)[a:b] < 1e-6) if alive else []:
            if j - i > .15 * fps:
                fail.append((f"in the hold nothing lives for {(j - i) / fps:.1f} s: breath, eyes, one small part", a + i))
    if alive:
        for a, b in _runs((M.sum(0) == 0 if still < .5 else np.stack(list(S.values())).max(0) < 1e-6) & ok & busy):       # a real stalker stands for seconds, but it breathes
            if b - a > (.25 + still) * fps:
                calmly.append((f"everything stands still for {(b - a) / fps:.1f} s", a))
        if num["nearly still"] > max(.08, still):
            low = np.zeros(n, bool)
            low[np.nonzero(ok & busy)[0][calm]] = True
            dead = sorted(((int(i), int(j) - 1) for i, j in _runs(low)), key=lambda q: q[0] - q[1])[:3]
            calmly.append((f"move, stop, move, stop: nearly still {num['nearly still']:.0%} of the time (aim under {max(.08, still):.0%}), longest in frames " + ", ".join(f"{i + first}-{j + first}" for i, j in sorted(dead)), dead[0][0]))
        if num["one part alone"] > max(.12, still):
            calmly.append((f"one part moves while the rest waits {num['one part alone']:.0%} of the time", 0))
        for k in middle:
            q = float((~M[list(S).index(k)][ok & busy]).mean())
            if q > max(.35, still):
                calmly.append((f"{k} takes no part {q:.0%} of the time: the middle of the body answers every move", 0))
        for k, s in S.items():
            if not np.any(s > 1e-6) and k not in planted and k not in props:                              # a foot may stand through a whole stretch
                fail.append((f"{k} never moves at all", 0))
    # starts that fall on the same frame
    B, own = next((np.asarray(parts[k], float) for k in middle if k in parts and np.asarray(parts[k]).ndim == 2), None), S
    P3 = {k: np.asarray(p, float) for k, p in parts.items() if np.asarray(p).ndim == 2}
    walks_ = sum(int((np.diff((np.asarray(l) > .5).astype(int)) > 0).sum()) for _, l in planted.values()) >= 3                              # feet that are set down again and again: it goes somewhere, however long its trunk or its neck
    if B is not None and len(B) == n + 1 and np.linalg.norm(np.ptp(B, 0)) > (.4 if walks_ else 1.5) * max(np.percentile(np.linalg.norm(p - B, axis=1), 90) for p in P3.values() if p.shape == B.shape):
        own = {k: _speed(np.asarray(p, float) - B, fps) if k in P3 and P3[k].shape == B.shape and k not in planted and P3[k] is not B else S[k] for k, p in parts.items()}      # who travels is asked what its parts do beside the way they all go
    big = {k: max(np.percentile(s[ok], 95), 1e-9) for k, s in own.items()}
    on = {k: [a for a, b in _runs((s > .25 * big[k]) & ok) if b - a > .08 * fps] for k, s in own.items()}
    beats = dict(on)
    for k, (_, l) in planted.items():                                                    # the beat of the feet, also of feet that are only given as planted: what swings with them may keep time
        if k not in on:
            beats[k] = [a for a, b in _runs(np.asarray(l) > .5) if a > 0]
    each = {k: np.mean(np.diff(beats[k])) for k in planted if len(beats.get(k, ())) >= 3 and np.std(np.diff(beats[k])) < .3 * np.mean(np.diff(beats[k]))}
    timed = set(planted) | {k for k in on if len(on[k]) >= 4 and any(abs(np.mean(np.diff(on[k])) / g / m - 1) < .12 for g in each.values() for m in (.5, 1))}      # parts that go with the feet of a steady gait
    pair = [abs(a - b) for k in on for l in on if k < l if not (k in timed and l in timed) for a in on[k] for b in on[l] if abs(a - b) <= .25 * fps]
    if len(pair) >= 6:
        num["starts on the same frame"] = float(np.mean(np.array(pair) == 0))
        if num["starts on the same frame"] > .45:
            same = {}
            for k in on:
                for a in on[k]:
                    if not k in timed:
                        same.setdefault(a, []).append(k)
            worst = sorted(((a, v) for a, v in same.items() if len(v) > 1), key=lambda q: -len(q[1]))[:3]
            fail.append((f"{num['starts on the same frame']:.0%} of the starts fall on one frame: the middle leads, the ends follow. Together: " + "; ".join(f"frame {a + first}: {', '.join(v)}" for a, v in worst), int(worst[0][0]) if worst else 0))
    # repeats like a clock
    for k, a in on.items():
        g = np.diff(a)
        if len(g) >= 4 and np.std(g) / np.mean(g) < (.02 if k in planted else .15):
            (look if not alive or k in timed else fail).append((f"{k} repeats every {np.mean(g) / fps:.2f} s like a clock", a[0]))
    # the same way again, and parts that nobody uses
    if alive:
        for k, a in on.items():
            x = np.asarray(parts[k], float).reshape(n + 1, -1) if len(parts[k]) == n + 1 else None
            w = int(.5 * fps)
            a = [i for i in a if i + w <= n]
            if k in passive or x is None or len(a) < 3:
                continue
            seg = np.stack([x[i:i + w] for i in a])
            size = np.ptp(x, 0).max() + 1e-9
            big = [i for i in range(len(a)) if np.ptp(seg[i], 0).max() > .25 * size]
            twin = {i: [j for j in big if abs(a[i] - a[j]) >= w and np.sqrt(((seg[i] - seg[j]) ** 2).sum(-1).mean()) < .07 * size] for i in big}
            i = max(twin, key=lambda i: len(twin[i]), default=None)
            if i is not None and len(twin[i]) >= 2:
                fail.append((f"{k} makes the same move {len(twin[i]) + 1} times (frames {', '.join(str(int(a[j]) + first) for j in sorted([i] + twin[i]))}): another way, size and tempo each time", a[i]))
        for k, s in S.items():
            if k in props:
                continue
            for a, b in _runs((s < .06 * ref[k]) & ok & busy):
                held = any(p - 2 <= a + first and b + first <= q + 2 for p, q in grips.get(k, ()))
                if b - a > ((20 if held else 5) if k in planted else 3 if held else min(1.5 / (1.001 - still), 6)) * fps:          # what stands may stand, but not for a whole film
                    (fail if k in planted or held else calmly).append((f"{k} does nothing for {(b - a) / fps:.1f} s", a))
    # joints
    for k, j in angles.items():
        d = np.asarray(j["deg"], float)
        if "most" in j:
            for a, b in _runs((d < j["most"][0]) | (d > j["most"][1])):
                fail.append((f"{k} bent to {d[a:b][np.argmax(np.abs(d[a:b] - np.mean(j['most'])))]:.0f}, it goes from {j['most'][0]} to {j['most'][1]}", a))
        if "easy" in j:
            free = np.broadcast_to(np.asarray(j.get("free", True)), d.shape)
            for a, b in _runs(free & ((d < j["easy"][0]) | (d > j["easy"][1]))):
                if b - a > .6 * fps:
                    fail.append((f"{k} held at {np.median(d[a:b]):.0f} for {(b - a) / fps:.1f} s with nothing pushing on it (rests between {j['easy'][0]} and {j['easy'][1]})", a))
    # feet that slide
    for k, (p, l) in planted.items():
        p, l = np.asarray(p, float), np.asarray(l) > .5
        s = np.linalg.norm(np.diff(p, axis=0), axis=1)
        at = np.array([p[a:b].mean(0) for a, b in _runs(l)])
        step = np.median(np.linalg.norm(np.diff(at, axis=0), axis=1)) if len(at) > 2 else np.ptp(p, 0).max()
        for a, b in _runs(l[1:] & l[:-1] & ok[:len(s)] & (s > (slip if slip is not None else .01 * step + 1e-9))):
            if slip is None and s[a:b].sum() < .025 * step:                                # a few millimetres of give: skin and sole do that
                continue
            meant = any(p_ - 1 <= a + 1 + first and b + first <= q_ + 1 for p_, q_ in slides.get(k, ()))
            (look if meant else fail).append((f"{k} slides {s[a:b].sum() / max(step, 1e-9):.0%} of a step while it carries weight", a + 1))
    if weight is not None:
        com, (sup, l) = weight
        off = np.array([not np.any(np.asarray(l[i]) > .5) for i in range(len(com))])
        for a, b in _runs(off):
            if b - a > .15 * fps:
                look.append((f"nothing carries it for {(b - a) / fps:.1f} s: it falls like a stone (9.8 m a second, every second) unless wings, water or a rope hold it", a))
        far = np.array([_out(com[i, :2], sup[i][np.asarray(l[i]) > .5][:, :2]) for i in range(len(com))])
        for a, b in _runs(~off & (far > 0)):
            caught = b < len(com) and b - a < .7 * fps and np.linalg.norm(com[b, :2] - com[a, :2]) > far[a:b].max()    # a walk IS a fall that the next foot catches
            if b - a > .3 * fps and not caught:
                look.append((f"the weight is outside its feet for {(b - a) / fps:.1f} s: falling, or a push is missing", a))
    if speeds is None and alive:
        look.append(("not asked here: is anything too quick or too busy? Lay it beside real footage (scripts/track.js, move.pace, move.beside)", 0))
    elif speeds is not None and not speeds:
        fail.append(("speeds are not those of the real thing: see move.beside", 0))
    fail, look = ([(w, int(i) + first) for w, i in q] for q in (fail, look))
    r = dict(verdict="FAIL" if fail else "PASS", fail=fail, look=look, numbers=num)
    if say:
        print("move.audit:", r["verdict"], "|", ", ".join(f"{k} {v:.2f}" for k, v in num.items()))
        for w, L in (("MEND", fail), ("LOOK", look)):
            for text, at in L[:24]:
                print(f"  {w} frame {at:4d}  {text}")
    return r


def stays(ends, fps, size, most=.4, near=.3, long=3., rests=(), say=True):
    """Which hand, foot, tail tip or tool always comes back to one place? ends: {name: (n,3)}, also those that only rest or hold on. size: height of the head (or another length of the thing itself).
    For each: the share of the whole film it spends within near x size of its favourite place, and the longest time there without leaving. most: the largest share, one number or {name: share};
    long: the longest stretch in seconds, the same way. Take both from the study of this one; the defaults are a guess (a resting hand at .57 was seen as nailed at once).
    rests: names with a reason to stay for good (feet that stand, a hand that holds a rail): printed, not judged.
    Measure the share, not only the stretch: a hand that shifts by a finger and returns never stands still, passes every other test, and is still always in the same place. Returns True when none is."""
    ok = True
    for k, p in ends.items():
        p = np.asarray(p, float)
        m, lg = (q.get(k, d) if isinstance(q, dict) else q for q, d in ((most, .4), (long, 3.)))
        close = np.array([np.linalg.norm(p - q, axis=1) < near * size for q in p])
        i = int(close.sum(1).argmax())
        here = close[i]
        edge = np.flatnonzero(np.diff(np.r_[0, here.astype(int), 0]))
        runs = list(zip(edge[::2], edge[1::2] - 1))
        a, b = max(runs, key=lambda q: q[1] - q[0])
        share, t = here.mean(), (b - a + 1) / fps
        bad = k not in rests and (share > m or t > lg)
        ok &= not bad
        if say:
            print(f"  {k:16s} in one place {share:4.0%} of the time, longest {t:4.1f} s (frames {a}-{b}), comes back {len(runs) - 1} times" + ("   rests" if k in rests else "   MEND: give it something to do" if bad else ""))
    if say:
        print("move.stays:", "PASS" if ok else "FAIL")
    return ok


def elbows(arms, fps, size, body=(), high=68., slow=1.5, long=.4, works=(), say=True):
    """Which resting arm holds its own elbow up? The hand lies well, `hovers` is content, and the picture still looks wrong: nobody at rest carries the upper arm level with the shoulder, it hangs, or something carries the elbow. Same for a bird's or a machine's idle limb.
    arms: {name: (shoulder, elbow, hand)}, each (n, 3). body: [(a, b, radius)] what an elbow can lie on (a table, a rail, a knee, a back rest). high: degrees of the upper arm from straight down that nobody holds idly (90 = level). slow: hand and elbow calmer than this many sizes a second. works: as in hovers, frames where the arm does something."""
    ok = True
    for k, (a, e, h) in arms.items():
        a, e, h = (np.asarray(q, float) for q in (a, e, h))
        u = e - a
        lift = np.degrees(np.arccos(np.clip(-u[:, 2] / np.maximum(np.linalg.norm(u, axis=1), 1e-9), -1, 1)))
        v = np.maximum(*(np.linalg.norm(np.gradient(q, axis=0), axis=1) for q in (e, h))) * fps / size
        lies = np.zeros(len(e), bool)
        for q in (body.values() if isinstance(body, dict) else body):
            p0, p1, r = q[-3:]
            p0, p1 = np.broadcast_to(np.asarray(p0, float), e.shape), np.broadcast_to(np.asarray(p1, float), e.shape)
            d = p1 - p0
            w = np.clip(((e - p0) * d).sum(1) / np.maximum((d * d).sum(1), 1e-9), 0, 1)
            lies |= np.linalg.norm(e - p0 - w[:, None] * d, axis=1) - r < .22 * size
        up = (lift > high) & (v < slow) & ~lies
        for q, b in _runs(~up):                                                          # a twitch on the way does not make it work
            if 0 < q and b < len(up) and b - q <= .22 * fps and (lift[q:b] > high).all():
                up[q:b] = True
        if isinstance(works, dict) and k in works:
            for q, b in [works[k]] if np.ndim(works[k][0]) == 0 else works[k]:
                up[q:b + 1] = False
        elif k in works:
            up[:] = False
        bad = [(q, b - 1) for q, b in _runs(up) if b - q > long * fps]
        ok &= not bad
        if say:
            print(f"  {k:16s} " + ("; ".join(f"frames {q}-{b} at rest with the upper arm {np.median(lift[q:b + 1]):.0f} degrees up" for q, b in bad) + "   MEND: bring the hand's resting place nearer or lower, point the pole down (act.drape), or lay the elbow on something" if bad else "hangs, lies or works"))
    return ok


def hovers(ends, body, fps, size, near=.18, slow=.6, long=.4, works=(), say=True):
    """Which hand (paw, foot, wing tip, tail) hangs still in the air with nothing under it? A resting limb lies on something; the solver will just as gladly hold it half a head above the knee, and no speed, share or joint check sees that.
    ends: {name: (n, 3) or (n, k, 3)} a few points of the limb that may lie (palm, wrist, middle of the forearm). body: [(a (n, 3), b (n, 3), radius)] what it can lie on, as thick sticks: thighs, shins, trunk, a rail, a table edge; never the limb itself.
    With a name in front, (name, a, b, radius), it also prints the contact plan the film really has: what each limb touches, and from which second. Lay that beside the plan you wrote.
    A fault: slower than slow x size a second for longer than 'long' seconds while every point is more than near x size from every surface. works: names or {name: (from, to)} or {name: [(from, to), ...]} frames where it holds or does something up there on purpose. Returns True when none is."""
    ok = True
    if isinstance(body, dict):                                                       # the same dict `through` takes
        body = [(k, *q) for k, q in body.items()]
    for k, p in ends.items():
        p = np.asarray(p, float)
        p = p[:, None] if p.ndim == 2 else p
        gap, what = np.full(len(p), np.inf), np.full(len(p), "", dtype=object)
        for q in body:
            nm, a, b, r = q if len(q) == 4 else ("", *q)
            a, b = np.broadcast_to(np.asarray(a, float), (len(p), 3)), np.broadcast_to(np.asarray(b, float), (len(p), 3))
            d = b - a
            u = np.clip(((p - a[:, None]) * d[:, None]).sum(-1) / np.maximum((d * d).sum(-1), 1e-9)[:, None], 0, 1)
            g = (np.linalg.norm(p - a[:, None] - u[..., None] * d[:, None], axis=-1) - r).min(1)
            what[g < gap] = nm
            gap = np.minimum(gap, g)
        v = np.linalg.norm(np.gradient(p.mean(1), axis=0), axis=1) * fps / size
        up = (gap > near * size) & (v < slow)
        if isinstance(works, dict) and k in works:
            for a, b in [works[k]] if np.ndim(works[k][0]) == 0 else works[k]:
                up[a:b + 1] = False
        elif k in works:
            up[:] = False
        bad = [(a, b - 1) for a, b in _runs(up) if b - a > long * fps]
        ok &= not bad
        if say:
            print(f"  {k:16s} " + ("; ".join(f"frames {a}-{b} still in the air, {np.median(gap[a:b + 1]) / size:.1f} x size from anything" for a, b in bad) + "   MEND: lay it down (act.drape) or give it work" if bad else "lies or works"))
            if any(len(q) == 4 for q in body):
                on = [w if g <= near * size else "air" for w, g in zip(what, gap)]
                cut = [0] + [i for i in range(1, len(on)) if on[i] != on[i - 1]] + [len(on)]
                print("      touches: " + " | ".join(f"{a / fps:.1f} {on[a]}" for a, b in zip(cut[:-1], cut[1:]) if b - a > .12 * fps))
    if say:
        print("move.hovers:", "PASS" if ok else "FAIL")
    return ok


def walks(hips, loads, fps, leg, say=True, slow=.35, old=0.):
    """Is this a walk or a puppet being carried? Two legs or four. hips: (frames, 3), loads: (frames, feet), 1 = it carries; only the frames in which it walks on steadily. leg: hip to ground.
    Asked, in shares that hold for any size (people measured: speed within a step changes by 10 to 20 %, the hips rise and sink by 3 to 6 % of the leg, both feet are down 20 to 25 % of the time, 30 to 40 % when old):
    does it go ahead evenly, does it rise and sink at all, does the weight pass over both feet or does it leap from one to the next, is the rhythm human but not a clock. Returns True when nothing is far off.
    old: 0 to 1, frail, hurt, on a stick or heavily loaded: small flat steps, long on both feet, uneven in pace. What is a fault in a young walk is the truth in this one."""
    h, l = np.asarray(hips, float), np.asarray(loads, float) > .5
    v = np.linalg.norm(np.diff(h[:, :2], axis=0), axis=1) * fps
    if v.mean() < .15 * leg:                                                          # under a sixth of a leg a second nobody walks
        print("move.walks: it stands, or shifts its feet: nothing to say about a walk. Give only the frames in which it goes on")
        return True
    land = np.sort(np.concatenate([np.nonzero(np.diff(l[:, k].astype(int)) > 0)[0] for k in range(l.shape[1])]))
    if len(land) < 4:
        print("move.walks: fewer than four steps, nothing to say")
        return True
    pairs = l.shape[1] / 2                                                            # four legs land four times in a stride: a step is half of a stride for them too
    gap = np.diff(land) * pairs if pairs == 1 else np.concatenate([np.diff(np.nonzero(np.diff(l[:, k].astype(int)) > 0)[0]) / 2 for k in range(l.shape[1])])
    if not len(gap):
        print("move.walks: no foot lands twice, nothing to say")
        return True
    w = max(int(np.mean(gap)), 2)
    trend = np.convolve(np.pad(v, w, "edge"), np.ones(2 * w + 1) / (2 * w + 1), "same")[w:-w]
    trend = np.maximum(trend, .05 * leg)
    uneven = (np.percentile(v / trend, 95) - np.percentile(v / trend, 5)) / 2
    base = np.convolve(np.pad(h[:, 2], w, "edge"), np.ones(2 * w + 1) / (2 * w + 1), "same")[w:-w]
    bob = np.ptp(np.percentile(h[:, 2] - base, [4, 96])) / leg
    both = float((l.sum(1) >= 2).mean())
    step = float(np.mean(v)) * np.mean(gap) / fps / leg
    rows = [("pace within a step", f"+- {uneven:.0%}", uneven < .25 + .2 * old, "it lurches: the hips go from foot to foot instead of between them"), ("rise and sink", f"{bob:.1%} of the leg", .012 - .007 * old < bob < .09, "it glides like on a rail" if bob <= .012 else "it bounces"),
            ("both feet down", f"{both:.0%}", .1 < both < .6 + .15 * old or l.shape[1] > 2, "it runs" if both <= .1 else "it shuffles"), ("steps", f"{step:.2f} of the leg, {np.mean(gap) / fps:.2f} s, uneven by {np.std(gap) / np.mean(gap):.0%}", slow < step < 1.15, "the length of the steps does not fit the leg")]
    ok = all(r[2] for r in rows)
    if say:
        for n_, x, good, why in rows:
            print(f"  {n_:20s} {x}" + ("" if good else f"   MEND: {why}"))
        print("move.walks:", "PASS" if ok else "FAIL")
    return ok


def tall(feet, loads, hips, reach, dt, still=.12, rolls=.09):
    """How high may the body be so that every standing leg still reaches its foot? feet: (n, legs, 3), loads: (n, legs), hips: (n, legs, 3) where each leg hangs on the body as it is now, reach: length of the leg when it stands (one number or one per leg):
    for a person about .995 of its bones, for pillars like an elephant's .985, for legs that always stay bent .93 and less (measure the angle of the knee in a side photo of one that stands).
    Returns (n,): what to add to the height of the whole body. Mostly below zero: it sinks between two feet that stand far apart and rises over one that stands under it. This is what makes legs look loaded; hips that ride on a fixed height bend the knees and nothing else says so.
    rolls: in its last moments a foot only rolls off over the toes and does not hold the body down. Never above the limit, and smooth."""
    feet, on, hips = np.asarray(feet, float), np.asarray(loads, float) > .5, np.asarray(hips, float)
    reach = np.broadcast_to(np.asarray(reach, float), (feet.shape[1],))
    k = max(int(rolls / dt), 1)
    on = on & np.r_[on[k:], np.repeat(on[-1:], k, 0)]
    far = np.linalg.norm((feet - hips)[..., :2], axis=-1)
    room = np.where(on, np.sqrt(np.maximum(reach ** 2 - far ** 2, (.3 * reach) ** 2)) + feet[..., 2] - hips[..., 2], np.inf).min(1)
    held_ = np.isfinite(room)
    if not held_.any():
        return np.zeros(len(room))
    room = np.interp(np.arange(len(room)), np.flatnonzero(held_), room[held_])              # in the air nothing holds it: straight on between two stands
    w = max(int(still / dt), 1)
    low = np.array([room[max(0, i - w):i + w + 1].min() for i in range(len(room))])
    h = np.hanning(2 * w + 3)[1:-1]
    return np.convolve(np.pad(low, w, "edge"), h / h.sum(), "valid")


def apart(p, q, a, b):
    """Nearest way between two straight pieces p-q and a-b, each (n, 3): (n,)."""
    p, q, a, b = (np.asarray(k, float) for k in (p, q, a, b))
    u, v, w = q - p, b - a, p - a
    A, B, C, D, E = (u * u).sum(-1), (u * v).sum(-1), (v * v).sum(-1), (u * w).sum(-1), (v * w).sum(-1)
    d = A * C - B * B
    s = np.clip(np.where(d > 1e-9 * A * C, (B * E - C * D) / np.maximum(d, 1e-12), .5), 0, 1)
    t = np.clip((B * s + E) / np.maximum(C, 1e-12), 0, 1)
    s = np.clip((B * t - D) / np.maximum(A, 1e-12), 0, 1)
    return np.linalg.norm(w + s[:, None] * u - t[:, None] * v, axis=-1)


def through(limbs, bodies, fps, allow=.25, say=True):
    """Does an arm, a leg, a tail or a held thing go through the body, the head or another limb? The commonest fault that no speed shows: on its way from one place to the next a hand takes the short way, straight through the chest.
    limbs, bodies: {name: (from (n, 3), to (n, 3), radius)}, straight pieces with a thickness: forearms and hands against trunk, thighs, head, the other arm. Give the forearm from the elbow on (an upper arm lies against its own trunk by right).
    allow: share of the two radii that may press together (flesh gives, fur more). Prints where and how deep. The mend is a way round (Track.go(arc=, side=)), an elbow led outwards, or the body turning out of the way; not a push in the last step. Returns True when none does."""
    ok = True
    for k, (p, q, r) in limbs.items():
        for m, (a, b, r2) in bodies.items():
            if m == k or min(np.abs(np.asarray(e, float) - np.asarray(f, float)).max() for e in (p, q) for f in (a, b)) < 1e-6:
                continue                                                               # itself, or its neighbour at a joint
            deep = (r + r2) * (1 - allow) - apart(p, q, a, b)
            for i, j in _runs(deep > 0):
                ok = False
                if say:
                    w = i + int(deep[i:j].argmax())
                    print(f"  {k} goes through {m} in frames {i} to {j - 1}, deepest at {w}: {deep[w] / (2 * r):.0%} of its own thickness   MEND")
    if say:
        print("move.through:", "PASS" if ok else "FAIL")
    return ok


def footing(soles, load, ground, fps, size, near=.12, sinks=.10, say=True):
    """Is there something under the part of the foot that carries? The heel can stand on the plank, the step or the rock while the ball, which has to push off next, stands on air: the foot does not slide, so no other check sees it.
    soles: {name: (n, points, 3)} the UNDERSIDE of each foot, paw or hand at two points or more (heel, ball, both edges of a broad one), as it is drawn. load: {name: (n,)} from gait, steps or G["on"]. ground(x, y): the height of what is really drawn there, nan where it ends. size: the foot's length.
    Asked only of the points that are down at that moment (the lowest of that foot): a heel that has risen needs nothing. near, sinks: how far above or in the ground still counts, in foot lengths. Returns {name: complaints}."""
    out = {}
    for name, P in soles.items():
        P, on = np.asarray(P, float), np.asarray(load[name], float) > .5
        g = np.array([[float(ground(x, y)) for x, y, _ in f] if o else [0.] * P.shape[1] for f, o in zip(P, on)])
        down = P[:, :, 2] <= P[:, :, 2].min(1, keepdims=True) + near * size
        gap = P[:, :, 2] - g
        bad = {"over the edge, nothing under it": np.isnan(g), "in the air": gap > near * size, "in the ground": gap < -sinks * size}
        out[name] = []
        for what, x in bad.items():
            hit = x & on[:, None] & (down | (what == "in the ground"))
            for a, b in _runs(hit.any(1)):
                if b - a >= max(2, round(.06 * fps)):
                    much = "" if "edge" in what else f", up to {np.nanmax(np.abs(np.where(hit, gap, 0))[a:b]) / size:.2f} foot lengths"
                    out[name].append(f"frames {a}-{b - 1}, point {'/'.join(str(i) for i in np.flatnonzero(hit[a:b].any(0)))}: {what}{much}")
        if say:
            print(f"footing, {name}: " + ("ok" if not out[name] else "MEND " + "; ".join(out[name])))
    return out


def turns(rots, fps, most=60., say=True):
    """Does a hand, a foot or a head flip? rots: {name: (n, 3, 3) turns in the world, as drawn}. 'most': degrees from one frame to the next at 24 a second. A quick act may turn far, but its neighbours turn too;
    a flip stands alone (142 between 24 and 44 once: the hand's next hold was asked for the long way round). Mend it at the hold: choose one that needs less twist, and spread the turn over the way. Returns True when none does."""
    ok, lim = True, most * 24. / fps
    for k, R in rots.items():
        R = np.asarray(R, float)
        a = np.degrees(np.arccos(np.clip((np.einsum("nij,nij->n", R[:-1], R[1:]) - 1) / 2, -1, 1)))
        e = np.r_[0, a, 0]
        bad = (a > lim) & ((a > 2 * np.maximum(e[:-2], e[2:])) | (a > 1.8 * lim))
        ok &= not bad.any()
        if say:
            i = int(a.argmax())
            print(f"  {k:16s} most {a[i]:4.0f} degrees in one frame, at {i + 1}" + (f"   MEND frames {(np.flatnonzero(bad) + 1).tolist()}: it flips" if bad.any() else ""))
    if say:
        print("move.turns:", "PASS" if ok else "FAIL")
    return ok


def minds(rots, fps, real=None, step=8., most=1.6, say=True):
    """How often does a part change its mind? rots: {name: (n, 3, 3) turns in the world}, forward is +y, up +z in the part's own frame. Counts new directions, side to side and up and down, that differ by more than 'step' degrees; a swing back counts again.
    real: {name: (side, updown)} counted on footage of the same kind in the same state, for as many seconds as this film; more than 'most' times that, with two to spare, is a FAIL. Right speeds do not help a body that turns forty times where the real one turns seven.
    Without 'real' it only counts: go and count. Returns {name: (side, updown)}, and prints PASS or FAIL when it has something to compare with."""
    def count(a):
        n, ext, d = 0, a[0], 0
        for v in a:
            if d == 0:
                if abs(v - a[0]) > step:
                    n, d, ext = n + 1, np.sign(v - a[0]), v
            elif (v - ext) * d > 0:
                ext = v
            elif (ext - v) * d > step:
                n, d, ext = n + 1, -d, v
        return n
    out, ok = {}, True
    for k, R in rots.items():
        f = np.asarray(R, float)[:, :, 1]
        out[k] = (count(np.degrees(np.unwrap(np.arctan2(f[:, 0], f[:, 1])))), count(np.degrees(np.arcsin(np.clip(f[:, 2], -1, 1)))))
        good = real is None or k not in real or all(o <= most * r + 2 for o, r in zip(out[k], real[k]))
        ok &= good
        if say:
            print(f"  {k:10s} new directions in {len(f) / fps:.1f} s: side to side {out[k][0]:3d}, up and down {out[k][1]:3d}" + (f"   real one {real[k][0]}, {real[k][1]}" if real and k in real else "") + ("" if good else "   MEND: it cannot sit still"))
    if say and real:
        print("move.minds:", "PASS" if ok else "FAIL")
    return out


def home(rots, fps, before, after, most=14., say=True):
    """Does the body come home after a big act? rots: {name: (n, 3, 3) turns in the world}; before, after: (from, to) seconds of rest on both sides. A trunk or shoulder that rests more than 'most' degrees from where it rested before is stuck, often on a hand
    that was given a place its arm cannot reach. Leave out what the story moved on purpose. Returns {name: degrees}."""
    mid = lambda R, w: (lambda m: (lambda u, v: u @ np.diag([1, 1, np.sign(np.linalg.det(u @ v))]) @ v)(*np.linalg.svd(m)[::2]))(np.asarray(R, float)[int(w[0] * fps):int(w[1] * fps) + 1].mean(0))
    out = {k: float(np.degrees(np.arccos(np.clip((np.trace(mid(R, before).T @ mid(R, after)) - 1) / 2, -1, 1)))) for k, R in rots.items()}
    if say:
        for k, v in out.items():
            print(f"  {k:10s} rests {v:4.0f} degrees from where it rested before" + ("   MEND: it is stuck" if v > most else ""))
        print("move.home:", "PASS" if all(v <= most for v in out.values()) else "FAIL")
    return out


def big_act(end, body, at, fps, name="act", say=True, windup=1.2):
    """A throw, a kick, a blow, a jump, a pull: is it made by the whole body, or only by the end of the limb? end: places (frames, 3) of hand, foot, tool or, in a jump, the head; body: places of hips or chest;
    at: the frame of the release or the hit. Asks four things, with one tracked thrower as the yardstick: does it go away from the target first (a third of the way at least), does the body start towards it before the hand,
    does the body come along (a tenth of the way), does something go on afterwards. Light and lazy acts may fail one of them on purpose: say which, and why.
    windup: how many seconds before the release to look for the going away; longer (2 to 3) when the furthest point is held, as in drawn films."""
    end, body, at = np.asarray(end, float), np.asarray(body, float), int(round(at))
    v = np.gradient(end, axis=0) * fps
    d = v[max(at - 1, 0):at + 1].mean(0)
    d /= np.linalg.norm(d) + 1e-12
    x, b = end @ d, body @ d
    def turn(q):                                                                     # walks back from the release to where it turned towards the target
        i, low, k = at, at, max(0, at - int(windup * fps))
        while i > k and q[i] < q[low] + .06 * (q[at] - q[low]) + 1e-9:
            i -= 1
            low = i if q[i] < q[low] else low
        return low
    s = turn(x)
    way = x[at] - x[s] + 1e-9
    r = max(0, s - int(windup * fps))
    p = np.linalg.norm(end[r:s + 1] - end[s], axis=1).max() / np.linalg.norm(end[at] - end[s])
    e = min(len(x), at + int(.6 * fps) + 1)
    bs = turn(b)
    rise = lambda q, i: i + int(np.argmax(q[i:at + 1] - q[i] >= .3 * (q[at] - q[i])))     # when a third of the way is done
    lead = (rise(x, s) - rise(b, bs)) / fps
    num = {"goes away first": float(p), "body leads by": float(lead), "body comes along": float((b[bs:e].max() - b[bs]) / way), "goes on after": float(np.linalg.norm(np.diff(end[at:e], axis=0), axis=1).sum() / way)}
    fail = [t for t, bad in ((f"no preparation: it goes away from the target by {p:.0%} of the way only", p < .3), (f"the end leads and the body follows ({lead:+.2f} s): hips first, then chest, then the limb", lead <= 0),
                             (f"the body stays where it is ({num['body comes along']:.0%} of the way): it is thrown by an arm, not by somebody", num["body comes along"] < .08), ("it stops dead at the release", num["goes on after"] < .15)) if bad]
    if say:
        print(f"move.big_act: {name} {'FAIL' if fail else 'PASS'} |", ", ".join(f"{k} {v:.2f}" for k, v in num.items()))
        for t in fail:
            print("  MEND", t)
    return dict(verdict="FAIL" if fail else "PASS", fail=fail, numbers=num)


def _out(p, S):
    """How far p is outside the area that the points S span (0 = inside)."""
    if len(S) == 0:
        return 1.
    if len(S) < 3:
        a, b = S[0], S[-1]
        u = np.clip((p - a) @ (b - a) / max((b - a) @ (b - a), 1e-12), 0, 1)
        return max(np.linalg.norm(p - a - u * (b - a)) - .15 * max(np.linalg.norm(b - a), 1e-9), 0)
    H = []                                                                           # only the outline carries: toes and heels in the middle of it do not count
    for Q in (sorted(map(tuple, S)), sorted(map(tuple, S), reverse=True)):
        L = []
        for q in Q:
            while len(L) > 1 and (L[-1][0] - L[-2][0]) * (q[1] - L[-2][1]) - (L[-1][1] - L[-2][1]) * (q[0] - L[-2][0]) <= 1e-12:
                L.pop()
            L.append(q)
        H += L[:-1]
    H = np.array(H)
    if len(H) < 3:
        return _out(p, H)
    e = np.roll(H, -1, 0) - H
    d = e[:, 0] * (p[1] - H[:, 1]) - e[:, 1] * (p[0] - H[:, 0])
    return max(float((-d / np.maximum(np.linalg.norm(e, axis=1), 1e-9)).max()), 0)


def score(parts, fps, out, cuts=()):
    """The picture to look at before any render: one row a part, bright where it is quick. Blocks with black between them = one thing after another. Woven = alive."""
    from PIL import Image, ImageDraw
    S = {k: _speed(v, fps) for k, v in parts.items()}
    n, w, h = len(next(iter(S.values()))), 1500, 34
    im = Image.new("RGB", (w + 150, h * len(S) + 130), (16, 16, 18))
    d = ImageDraw.Draw(im)
    E = 0
    for r, (k, s) in enumerate(S.items()):
        v = np.clip(s / max(np.percentile(s, 97), 1e-9), 0, 1)
        E = E + v
        row = (np.interp(np.linspace(0, n - 1, w), np.arange(n), v) ** .6 * 255).astype(np.uint8)
        im.paste(Image.fromarray(np.repeat(row[None], h - 4, 0)), (150, r * h))
        d.text((6, r * h + 9), k, fill=(230, 230, 230))
    E = np.interp(np.linspace(0, n - 1, w), np.arange(n), E / len(S))
    y0 = h * len(S) + 100
    d.line([(150 + i, y0 - 85 * e / max(E.max(), 1e-9)) for i, e in enumerate(E)], fill=(255, 140, 60), width=2)
    d.text((6, y0 - 50), "all together", fill=(255, 140, 60))
    for q in range(0, int(n / fps) + 1):
        d.line([(150 + q * fps * w / n, y0), (150 + q * fps * w / n, y0 + 6)], fill=(200, 200, 200))
        d.text((153 + q * fps * w / n, y0 + 5), f"{q}s", fill=(200, 200, 200))
    for q in cuts:
        d.line([(150 + q * w / n, 0), (150 + q * w / n, y0)], fill=(255, 60, 60))
    im.save(out)
