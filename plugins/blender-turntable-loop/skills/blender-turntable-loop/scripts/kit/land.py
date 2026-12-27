"""kit.land: ground that water has worked on. Hills, valleys, a slope behind a house, a dry river, a mountain in the distance. numpy only, z up, metres.
Noise alone is a crumpled sheet: it has pits that drain nowhere and slopes that lead nowhere, and the eye knows. Rain finds the lowest way, ways meet, and where much water passes the ground is cut deep: so every valley leads to a larger one.

    h, flow, soil = land.eroded(land.hills(256, 900, 160), 900)       # 900 m wide, 160 m high
    v, f = land.sheet(h, 900)                                          # flow for streams and green, soil for grass; bare rock where soil is 0 and it is steep
"""
import heapq
import numpy as np


def _noise(n, cells, g):
    a = g.uniform(-1, 1, (cells + 3, cells + 3))
    x = np.linspace(0, cells, n, endpoint=False)
    i, t = x.astype(int), x % 1
    t = t * t * t * (t * (6 * t - 15) + 10)
    r = a[i][:, i] * (1 - t) + a[i][:, i + 1] * t
    q = a[i + 1][:, i] * (1 - t) + a[i + 1][:, i + 1] * t
    return r * (1 - t[:, None]) + q * t[:, None]


def hills(n, wide, high, cells=3, rough=.48, fall=(0., -.35), seed=0):
    """Raw ground before the rain, (n, n), rows along y: soft noise in seven sizes. cells: how many large hills across. fall: how much the whole land leans, in shares of high along x and y; land without a lean has nowhere to send its water."""
    g = np.random.default_rng(seed)
    h, a, c = np.zeros((n, n)), 1., cells
    while c < n / 3:
        h += a * _noise(n, c, g)
        a, c = a * rough, c * 2
    x = np.linspace(-.5, .5, n)
    h = (h - h.min()) / np.ptp(h) + fall[0] * x[None] + fall[1] * x[:, None]
    return (h - h.min()) / np.ptp(h) * high


def _drained(h, g):
    """No pit without a way out, and for each cell the neighbour its water goes to, in an order from the mouth upwards.
    Which lower neighbour is a throw of dice, the steeper the likelier: always the steepest makes combs of parallel gullies along the grid."""
    n, m = h.shape
    H, done, to, order = h.copy().ravel().tolist(), bytearray(n * m), np.arange(n * m).tolist(), []
    q = []
    for i in range(n):
        for j in range(m):
            if i in (0, n - 1) or j in (0, m - 1):
                q.append((H[i * m + j], i * m + j))
                done[i * m + j] = 1
    heapq.heapify(q)
    tiny = float(np.ptp(h)) * 1e-6 + 1e-9
    near = [(-1, 0, 1.), (1, 0, 1.), (0, -1, 1.), (0, 1, 1.), (-1, -1, .7), (-1, 1, .7), (1, -1, .7), (1, 1, .7)]
    while q:
        z, k = heapq.heappop(q)
        order.append(k)
        i, j = divmod(k, m)
        for a, b, _ in near:
            x, y = i + a, j + b
            if 0 <= x < n and 0 <= y < m and not done[p := x * m + y]:
                done[p] = 1
                H[p] = max(H[p], z + tiny)
                heapq.heappush(q, (H[p], p))
    H = np.array(H).reshape(n, m)
    P = np.pad(H, 1, constant_values=np.inf)
    S = np.stack([(H - P[1 + a:n + 1 + a, 1 + b:m + 1 + b]) * w for a, b, w in near])
    best = (np.maximum(S, 0) ** 1.5 * g.exponential(1., S.shape)).argmax(0)
    step = np.array([a * m + b for a, b, _ in near])
    to = np.arange(n * m).reshape(n, m) + np.where(S.max(0) > 0, step[best], 0)
    edge = np.zeros((n, m), bool)
    edge[[0, -1]] = edge[:, [0, -1]] = True
    to = np.where(edge, np.arange(n * m).reshape(n, m), to)
    return H, to.ravel(), np.array(order), np.where(np.isin(best, (4, 5, 6, 7)), 1.414, 1.).ravel()


def eroded(h, wide, much=1., steep=38., rounds=(14, 8, 4), seed=0):
    """h (n, n) after long rain; n a multiple of 4. It is worked coarse first, for the great valleys, then finer. much: .3 young ground, 1 old hills, 3 badlands and gorges. steep: degrees at which loose ground slides (sand 33, soil 38, rock 60 and more).
    Returns the ground, flow (0 to 1, by the square root of the area that drains through each place: over .1 a rill, over .4 a stream) and soil (0 to 1: what the slides and the slow water left; grass and trees stand there, not on bare rock)."""
    n = len(h)
    if n % 4 or h.shape != (n, n):
        raise ValueError(f"land.eroded: give a square grid with a side that divides by 4, not {h.shape}")
    g = np.random.default_rng(seed)
    H = h.astype(float)
    for k, times in zip((4, 2, 1), rounds):
        m = n // k
        low = H.reshape(m, k, m, k).mean((1, 3))
        z, d = low.copy(), wide / m
        limit = np.tan(np.radians(steep)) * d / 1.25
        for _ in range(times):
            full, to, order, far = _drained(z + g.normal(0, .03 * limit, z.shape), g)
            z = z + .5 * np.minimum(full - z, .4 * limit)                                # what the water carries settles in the hollows, a little each time
            area = np.ones(m * m).tolist()
            T = to.tolist()
            for c in order[::-1].tolist():                                               # from the ridges down
                if T[c] != c:
                    area[T[c]] += area[c]
            A = np.array(area) * d * d
            K = (much * .06 * np.maximum(np.sqrt(A) - wide / 40, 0) / (far * d)).tolist()        # a slope sheds its rain without a channel until enough has met: smooth shoulders, then the first gully
            Z = z.ravel().tolist()
            for c in order.tolist():                                                     # from the mouth up: each place cuts down towards the one below it
                if T[c] != c:
                    Z[c] = (Z[c] + K[c] * Z[T[c]]) / (1 + K[c])
            z = np.array(Z).reshape(m, m)
            for _ in range(16):                                                          # what is too steep slides
                move = np.zeros_like(z)
                for a in (0, 1):
                    q = np.diff(z, axis=a)
                    s = np.sign(q) * np.maximum(np.abs(q) - limit, 0) * .24
                    lo, hi = [slice(None)] * 2, [slice(None)] * 2
                    lo[a], hi[a] = slice(0, -1), slice(1, None)
                    move[tuple(lo)] += s
                    move[tuple(hi)] -= s
                z = z + move
            q = np.pad(z, 1, mode="edge")                                                # and all of it creeps: rounded shoulders, filled hollows
            z = z + .06 * (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:] - 4 * z)
        change = z - low
        x = (np.arange(n) + .5) / k - .5
        i = np.clip(np.floor(x).astype(int), 0, m - 2)
        t = np.clip(x - i, 0, 1)
        t = t * t * (3 - 2 * t) if k > 1 else t
        up = (change[i][:, i] * (1 - t) + change[i][:, i + 1] * t) * (1 - t[:, None]) + (change[i + 1][:, i] * (1 - t) + change[i + 1][:, i + 1] * t) * t[:, None]
        H = H + (up if k > 1 else change)
    flow = np.zeros(n * n)
    for _ in range(6):                                                                   # the mean of several rains
        _, to, order, _ = _drained(H, g)
        area, T = np.ones(n * n).tolist(), to.tolist()
        for c in order[::-1].tolist():
            if T[c] != c:
                area[T[c]] += area[c]
        flow += np.sqrt(area) / 6
    flow = flow.reshape(n, n)
    flow = flow / flow.max()
    gy, gx = np.gradient(H, wide / n)
    slope = np.degrees(np.arctan(np.hypot(gx, gy)))
    B = H
    for _ in range(6):
        q = np.pad(B, 1, mode="edge")
        B = .2 * (B + q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:])
    hollow = -(np.roll(B, 1, 0) + np.roll(B, -1, 0) + np.roll(B, 1, 1) + np.roll(B, -1, 1) - 4 * B)
    hollow = np.clip(-hollow / (np.percentile(np.abs(hollow), 90) + 1e-9), -1, 1)
    soil = np.clip((steep * .95 - slope) / (steep * .45), 0, 1) * np.clip(.75 + .35 * hollow, 0, 1) * (1 - np.clip((flow - .35) / .2, 0, 1))
    return H, flow, soil


def sheet(h, wide, centre=(0, 0)):
    """The ground as a mesh: v, f (squares), row after row."""
    n, m = h.shape
    x = np.linspace(-.5, .5, m) * wide
    y = np.linspace(-.5, .5, n) * wide * n / m
    X, Y = np.meshgrid(x + centre[0], y + centre[1])
    i = np.arange(n * m).reshape(n, m)[:-1, :-1].ravel()
    return np.c_[X.ravel(), Y.ravel(), h.ravel()], np.stack([i, i + 1, i + m + 1, i + m], 1)
