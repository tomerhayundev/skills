"""kit.bag: leather goods: panels with thickness, painted edges, real thread, brass.

    objs = bag.satchel("#8a4b25", brand="NAME")      # a small top-handle bag with a flap, 25 cm wide, front to -Y
"""
import math

import bm
import numpy as np
from mathutils import Vector

from . import props, shade
from .kitchen import smooth_path, sweep
from .sets import fbm
from .shoe import _ring
from .textile import stitches


def _thread(base):
    m, b = shade.Mat("Thread"), np.array(bm.srgb(base)[:3])
    f = m.noise(m.coord(), 3000, 2)
    return m.done(m.bsdf(m.mix(f, tuple(b * 0.8), tuple(np.clip(b * 1.1, 0, 1))), 0.55, Specular_IOR_Level=0.35))


def satchel(colour="#8a4b25", edge="#3a1d10", thread="#d9c39a", brass=(0.83, 0.62, 0.32), brand="NAME", w=0.250, h=0.178, d=0.082, seed=0):
    """A structured top-handle bag: soft boxy body, a flap that rolls over the top, saddle-stitched and edge-painted, a rolled
    handle on brass loops, a turn lock, a blind-stamped name. Stands on z = 0, front to -Y."""
    hide, paint, th = shade.leather("Hide", colour, 0.44, 1.0), shade.gloss("Edge paint", edge, 0.32), _thread(thread)
    gold = shade.metal("Brass", brass, 0.20)
    W, out = w / 2, []
    G = fbm(*np.meshgrid(np.linspace(0, 3, 200), np.linspace(0, 3, 200), indexing="ij"), 4, seed)
    G = (G - G.mean()) / (G.std() + 1e-9)

    def wob(x, z, amp):  # nothing cut from a hide is flat
        i = np.clip((x / w + 0.5) * 199, 0, 199).astype(int)
        j = np.clip(z / h * 199, 0, 199).astype(int)
        return G[i, j] * amp
    from numpy.lib.stride_tricks import sliding_window_view as sw
    G = sw(np.pad(G, 6, "edge"), (13, 13)).mean((2, 3))

    def half_d(z):
        t = np.clip(z / h, 0, 1)
        return d / 2 * (1 - 0.30 * t ** 1.6 + 0.07 * np.sin(math.pi * np.clip(t * 1.25, 0, 1)))

    def half_w(z):
        t = np.clip(z / h, 0, 1)
        return W * (1 - 0.045 * t + 0.010 * np.sin(math.pi * t))

    def front(x, z):
        q = np.clip(np.abs(x) / half_w(z), 0, 1)
        return -half_d(z) * np.clip(1 - q ** 7, 0, 1) ** (1 / 7) - wob(x, z, 0.0011)
    # body
    a = np.linspace(0, 2 * math.pi, 240, endpoint=False)
    ca, sa = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** (2 / 7), np.sign(np.sin(a)) * np.abs(np.sin(a)) ** (2 / 7)
    rows = []
    for g, z in [(-0.012, 0.0), (-0.004, 0.0002), (-0.0012, 0.0014), (0, 0.004)] + [(0, 0.004 + (h - 0.010) * i / 40) for i in range(1, 41)] + [(-0.002, h - 0.003), (-0.008, h - 0.001)]:
        x, y = (half_w(z) + g) * ca, (half_d(z) + g) * sa
        pinch = np.clip(z / h, 0, 1) ** 2 * 0.012 * np.exp(-(y / (half_d(z) * 0.5)) ** 2)  # the gusset folds in towards the top
        x = x - np.sign(x) * pinch * (np.abs(x) > half_w(z) * 0.9)
        y = y + np.sign(y) * wob(x, np.full_like(x, z), 0.0011)
        rows.append(np.stack([x, y, np.full_like(x, z)], 1))
    out.append(_ring("Body", rows, hide))
    bm.smooth(out[-1], 60)

    def surf(f, x, z, e=0.0006):
        P = np.stack([x, f(x, z), z], -1)
        dx, dz = (f(x + e, z) - f(x - e, z)) / (2 * e), (f(x, z + e) - f(x, z - e)) / (2 * e)
        N = np.stack([dx, -np.ones_like(dx), dz], -1)
        return P, N / np.linalg.norm(N, axis=-1)[..., None]
    # front panel seam: painted edge outside, thread inside
    for ins, kind in ((0.0062, "edge"), (0.0108, "thread")):
        k = np.linspace(0, 1, 60)
        xb, r = W * 0.985 - ins, 0.020
        q = np.linspace(0, math.pi / 2, 24)[1:-1]
        path = np.concatenate([np.stack([-xb * np.ones(60), h * 0.93 - (h * 0.93 - ins - r) * k], 1), np.stack([-xb + r - r * np.cos(q), ins + r - r * np.sin(q)], 1),
                               np.stack([(-xb + r) + (2 * xb - 2 * r) * k, ins * np.ones(60)], 1), np.stack([xb - r + r * np.sin(q), ins + r - r * np.cos(q)], 1),
                               np.stack([xb * np.ones(60), ins + r + (h * 0.93 - ins - r) * k], 1)])
        P, N = surf(front, path[:, 0], path[:, 1])
        out.append(bm.tube("Seam edge", [tuple(p) for p in P + N * 0.0002], 0.0011, paint, 10) if kind == "edge" else stitches(P + N * 0.0003, N, th))
    # flap: runs from the back over the top and down the front; s is length along that path
    lift = 0.0030
    dt = float(half_d(np.array(h)))
    back = [(dt + lift, h - 0.050 + 0.004 * i) for i in range(11)]
    roof = [(math.cos(q) * (dt + lift), h - 0.008 + math.sin(q) * 0.0165) for q in np.linspace(0, math.pi, 30)[1:-1]]
    down = [(-(float(half_d(np.array(z))) + lift + 0.0012 * min(1, i / 10)), z) for i, z in enumerate(np.linspace(h - 0.010, 0.030, 70))]
    sec = np.array(back + roof + down)
    sl = np.concatenate([[0], np.linalg.norm(np.diff(sec, axis=0), axis=1).cumsum()])
    Wf, S0, S1 = W * 0.975, sl[-1] - 0.026, sl[len(back) + len(roof)] + 0.040

    def flap(x, s):
        y, z = np.interp(s, sl, sec[:, 0]), np.interp(s, sl, sec[:, 1])
        q = np.clip(np.abs(x) / (W * 1.02), 0, 1)
        k = np.clip(1 - q ** 9, 0, 1) ** (1 / 9)
        sag = 0.0016 * np.cos(x / Wf * math.pi / 2) * (z > h)  # the roof hangs a little between its ends
        fr = np.clip((s - sl[len(back)]) / 0.05, 0, 1)
        return np.stack([x, y * k - wob(x, np.clip(z, 0, h), 0.0013) * fr, z - sag], -1)

    def end(u, ins=0.0):
        return S1 + (S0 - ins - S1) * np.clip(1 - np.abs(u) ** 3.6, 0, 1) ** (1 / 3.6)

    def fnorm(x, s, e=0.0008):
        dx, ds = flap(x + e, s) - flap(x - e, s), flap(x, s + e) - flap(x, s - e)
        n = np.cross(ds, dx)
        n /= np.linalg.norm(n, axis=-1)[..., None] + 1e-12
        return n * np.where((n[..., 1:2] * flap(x, s)[..., 1:2] + n[..., 2:3] * np.clip(flap(x, s)[..., 2:3] - h, 0, 1) * 50) < 0, -1, 1)
    u, v = np.sin(np.linspace(-1, 1, 150) * math.pi / 2), np.linspace(0, 1, 170)
    U, V = np.meshgrid(u, v, indexing="ij")
    P = flap(U * Wf, V * end(U))
    F = [(i * 170 + j, (i + 1) * 170 + j, (i + 1) * 170 + j + 1, i * 170 + j + 1) for i in range(149) for j in range(169)]
    ob = props.mesh("Flap", P.reshape(-1, 3).tolist(), F, hide)
    n0 = ob.data.polygons[75 * 169 + 150].normal
    if n0.y > 0:
        ob.data.flip_normals()
    so = ob.modifiers.new("Hide", "SOLIDIFY")
    so.thickness, so.offset = 0.0021, 1
    bm.smooth(ob, 60)
    out.append(ob)
    for ins, kind in ((0.0, "edge"), (0.0046, "thread")):
        wi = Wf - ins
        uu = np.sin(np.linspace(-1, 1, 260) * math.pi / 2)
        side = np.linspace(sl[len(back)] - 0.01, S1, 60)[:-1]
        x = np.concatenate([np.full(59, -wi), uu * wi, np.full(59, wi)])
        s = np.concatenate([side, end(uu, ins), side[::-1]])
        Q, N = flap(x, s), fnorm(x, s)
        if kind == "edge":
            out.append(bm.tube("Flap edge", [tuple(p) for p in Q + N * 0.00105], 0.00125, paint, 12))
        else:
            out.append(stitches(Q + N * 0.00235, N, th))
    # turn lock
    s = S0 - 0.024
    c, n = flap(np.array([0.0]), np.array([s]))[0], fnorm(np.array([0.0]), np.array([s]))[0]
    rot = Vector(n).to_track_quat("Z", "X").to_euler()

    def on(o, up=0.0, sc=(1, 1, 1), turn=0.0):
        o.rotation_mode = "QUATERNION"
        from mathutils import Quaternion
        o.rotation_quaternion = rot.to_quaternion() @ Quaternion((0, 0, 1), turn)
        o.location, o.scale = Vector(c) + Vector(n) * (0.0021 + up), sc
        out.append(o)
    on(props.revolve("Lock plate", [(0, 0.0011), (0.0118, 0.0011), (0.0128, 0.0014), (0.0142, 0.0014), (0.0151, 0.0008), (0.0153, 0), (0.0150, -0.0004)], gold, 128, 40), sc=(0.78, 1.18, 1))
    on(props.revolve("Lock post", [(0, 0.0060), (0.0034, 0.0060), (0.0036, 0.0055), (0.0036, 0.0008)], gold, 64, 40))
    on(props.block("Lock key", 0.0205, 0.0062, 0.0034, 0.0026, 0.0009, gold, z=0.0050))
    for q in (-1, 1):
        r = props.revolve("Lock rivet", [(0, 0.0008), (0.0009, 0.0006), (0.0013, 0)], gold, 32, 50)
        on(r, 0.0011)
        r.location = Vector(c) + Vector(n) * 0.0032 + rot.to_matrix() @ Vector((0, q * 0.0128, 0) if abs((rot.to_matrix() @ Vector((0, 1, 0))).x) < 0.5 else (q * 0.0128, 0, 0))
    # handle: rolled leather on two brass loops
    hx, y0 = 0.058, h + 0.0085
    H = smooth_path([(-hx, 0, y0 + 0.004), (-hx - 0.002, 0, y0 + 0.018), (-hx * 0.86, 0, y0 + 0.043), (-hx * 0.45, 0, y0 + 0.060), (0, 0, y0 + 0.0645), (hx * 0.45, 0, y0 + 0.060), (hx * 0.86, 0, y0 + 0.043), (hx + 0.002, 0, y0 + 0.018), (hx, 0, y0 + 0.004)], 140)

    def roll(t):
        e = min(t, 1 - t)
        k = min(1.0, max(0.0, (e - 0.045) / 0.07))
        k = k * k * (3 - 2 * k)
        return 0.0085 - 0.0030 * k, 0.0016 + 0.0039 * k
    out.append(sweep("Handle", H, roll, shade.leather("Handle hide", colour, 0.40, 1.0), 40, 0.85))
    T = np.gradient(H, axis=0)
    N = np.cross(T, [0, 1.0, 0])
    N /= np.linalg.norm(N, axis=1)[:, None]
    mid = slice(12, 128)
    inner = N * -np.sign((N * (H - H.mean(0))).sum(1))[:, None]
    for sy in (-1,):  # the seam of a rolled handle sits low on its front
        R = np.array([roll(i / 139) for i in range(140)])
        nn = inner * 0.62 + np.array([0, sy * 0.78, 0])
        out.append(stitches((H + inner * (R[:, 1:2] * 0.66) + np.array([0, sy, 0]) * (R[:, :1] * 0.80))[mid], nn[mid], th))
    for sx in (-1, 1):
        a = np.linspace(0, 2 * math.pi, 48, endpoint=False)
        lp = bm.tube("Loop", [(sx * hx, 0.0118 * math.cos(q), y0 + 0.0030 + 0.0062 * math.sin(q)) for q in a], 0.0016, gold, 14)
        lp.data.splines[0].use_cyclic_u = True
        out.append(lp)
        out.append(props.block("Tab", 0.026, 0.021, 0.0022, 0.0040, 0.0007, hide, z=y0 - 0.0014))
        out[-1].location.x = sx * hx
        for q in (-1, 1):
            r = props.revolve("Tab rivet", [(0, 0.0013), (0.0017, 0.0011), (0.0024, 0.0004), (0.0025, -0.0004)], gold, 40, 50)
            r.location = (sx * hx + q * 0.0092, 0, y0 + 0.0008)
            out.append(r)
    if brand:
        t = props.text(brand, min(0.0060, 0.045 / max(3, len(brand))), shade.leather("Stamp", edge, 0.6, 1.0), (0, -0.2, h * 0.70), spacing=1.4)
        out += props.stick([t], ob, lift=0.00005, along=(0, 1, 0))
    return out
