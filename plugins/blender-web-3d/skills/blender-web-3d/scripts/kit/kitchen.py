"""kit.kitchen: things that heat, pour and plug in.

    objs = kitchen.kettle("#1f2123", brand="NAME")      # a swan-neck pouring kettle on its electric base, spout to +X
"""
import math

import bm
import numpy as np

from . import props, shade
from .shoe import _ring


def smooth_path(pts, n=120):
    """A Catmull-Rom curve through points, evenly spaced."""
    P = np.asarray(pts, float)
    P = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]])
    out = []
    for i in range(1, len(P) - 2):
        t = np.linspace(0, 1, 40, endpoint=False)[:, None]
        a, b, c, d = P[i - 1:i + 3]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    Q = np.concatenate(out + [P[-2:-1]])
    s = np.concatenate([[0], np.linalg.norm(np.diff(Q, axis=0), axis=1).cumsum()])
    u = np.linspace(0, s[-1], n)
    return np.stack([np.interp(u, s, Q[:, k]) for k in range(3)], 1)


def sweep(name, path, size, mat, sides=40, square=1.0, close=True):
    """A bar along a path in the XZ plane. size: (half width across the plane, half thickness in it) or a function of 0-1 that
    returns that pair. square: 1 round, 0.4 a soft-cornered strap."""
    P = np.asarray(path, float)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    B = np.array([0, 1.0, 0])
    N = np.cross(T, B)
    a = np.linspace(0, 2 * math.pi, sides, endpoint=False)
    ca, sa = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** square, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** square
    rows = []
    for i in range(len(P)):
        w, t = size(i / (len(P) - 1)) if callable(size) else size
        rows.append(P[i] + B * (ca * w)[:, None] + N[i] * (sa * t)[:, None])
    ob = _ring(name, rows, mat, close)
    import bmesh
    b = bmesh.new()
    b.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(ob.data)
    b.free()
    bm.smooth(ob, 45)
    return ob


def kettle(colour="#1f2123", brand="NAME", grip="#6e4526", metal=(0.70, 0.69, 0.67), base=True, bare=False, ink="#d9d4c8"):
    """A swan-neck pouring kettle, 0.9 l: coated steel body (bare=True: brushed steel), rolled foot and rim, thin tapering
    spout welded low on the body with a cut lip, strap handle with a wooden grip, lid with a wooden knob and a steam
    hole, a flat electric base with a dial and a cord. Spout to +X; stands on z = 0."""
    z = 0.0215 if base else 0.0
    steel = shade.metal("Steel", metal, 0.24, spun=True)
    pin = shade.metal("Rivet steel", tuple(x * 0.55 for x in metal), 0.38)  # small domes catch the sun: bright steel burns to white dots
    coat = steel if bare else bm.powder_coat("Kettle coat", colour, rough=0.42, peel=0.28, tone=0.05)
    dark, wood = shade.soft_touch("Handle black", "#1b1c1d", 0.5), shade.wood("Grip", grip, along="Z", rough=0.42, coat=0.1)
    R0, R1, H = 0.0800, 0.0560, 0.112

    def rad(t):  # a cone with a little belly
        return R0 + (R1 - R0) * t + 0.0022 * math.sin(math.pi * t)
    wall = [(rad(i / 24), z + 0.006 + (H - 0.010) * i / 24) for i in range(25)]
    out = [props.revolve("Body", [(0, z + 0.0012), (R0 - 0.008, z + 0.0010), (R0 - 0.0035, z), (R0 - 0.0008, z + 0.0014), (R0 + 0.0002, z + 0.0036)] + wall
                         + [(R1 - 0.0006, z + H - 0.0020), (R1 - 0.0022, z + H - 0.0006), (R1 - 0.0050, z + H), (R1 - 0.0066, z + H - 0.0012), (R1 - 0.0070, z + H - 0.008), (R1 - 0.004, z + H * 0.5), (R0 - 0.004, z + 0.010), (0, z + 0.008)], coat, 224, 42)]
    # lid: a shallow dish with a rolled edge, a steam hole, a turned knob
    y = z + H
    out.append(props.revolve("Lid", [(0, y + 0.0062), (0.012, y + 0.0060), (0.030, y + 0.0046), (0.043, y + 0.0020), (0.0468, y + 0.0010), (0.0486, y + 0.0014), (0.0496, y + 0.0008),
                                     (0.0494, y - 0.0003), (0.0482, y - 0.0009), (0.0480, y - 0.010), (0.0470, y - 0.010), (0.0466, y - 0.001), (0, y + 0.003)], coat, 192, 40))
    out.append(props.revolve("Knob collar", [(0, y + 0.0056), (0.0064, y + 0.0056), (0.0068, y + 0.0062), (0.0068, y + 0.0090), (0.0060, y + 0.0096), (0, y + 0.0096)], steel, 96, 40))
    out.append(props.revolve("Knob", [(0, y + 0.0094), (0.0066, y + 0.0095), (0.0076, y + 0.0104), (0.0090, y + 0.0160), (0.0112, y + 0.0215), (0.0116, y + 0.0245), (0.0108, y + 0.0268), (0.0086, y + 0.0280), (0, y + 0.0284)], wood, 128, 50))
    h = props.revolve("Steam hole", [(0, 0), (0.0015, 0), (0.0019, 0.0004), (0.0024, 0.0004), (0.0026, 0)], shade.gloss("Hole", "#050505", 0.6), 32, 40)
    h.location = (0.024, -0.016, y + 0.0051)
    out.append(h)
    # spout: leaves low, dips under itself, rises and nods over
    P = smooth_path([(rad(0.17) - 0.010, 0, z + 0.0245), (rad(0.17) + 0.010, 0, z + 0.0275), (0.1090, 0, z + 0.0410), (0.1210, 0, z + 0.0680), (0.1265, 0, z + 0.0960),
                     (0.1370, 0, z + 0.1215), (0.1560, 0, z + 0.1335), (0.1730, 0, z + 0.1290)], 150)

    def bore(t):
        r = 0.0040 + 0.0105 * max(0.0, 1 - t / 0.42) ** 1.7 + 0.0006 * max(0.0, (t - 0.94) / 0.06)
        return r, r
    sp = sweep("Spout", P, bore, coat, 56, close=False)
    so = sp.modifiers.new("Wall", "SOLIDIFY")
    so.thickness, so.offset = 0.0009, -1
    out.append(sp)
    w = P[int(150 * 0.055)]
    weld = bm.tube("Weld", [(w[0] + 0.0004 + 0.0040 * math.sin(a), 0.0148 * math.cos(a), w[2] + 0.0004 + 0.0148 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 60, endpoint=False)], 0.0011, coat, 10)
    weld.data.splines[0].use_cyclic_u = True
    out.append(weld)
    # handle: a strap from the rim, a wooden grip bolted in it
    s = -1
    hp = smooth_path([(s * (rad(0.90) - 0.001), 0, z + H * 0.885), (s * (R1 + 0.018), 0, z + H * 0.945), (s * (R1 + 0.044), 0, z + H * 0.965), (s * (R1 + 0.0585), 0, z + H * 0.880), (s * (R1 + 0.0615), 0, z + H * 0.70),
                      (s * (R1 + 0.0600), 0, z + H * 0.42), (s * (R1 + 0.0560), 0, z + H * 0.24), (s * (R1 + 0.0420), 0, z + H * 0.155), (s * (rad(0.14) + 0.001), 0, z + H * 0.140)], 170)
    out.append(sweep("Strap", hp, (0.0084, 0.0022), coat, 32, 0.4))
    g = hp[60:128]

    def grip_size(t):
        e = min(1.0, t / 0.05, (1 - t) / 0.05)
        q = 0.55 + 0.45 * math.sqrt(max(0.0, 1 - (1 - e) ** 2))
        return (0.0104 + 0.0008 * math.sin(math.pi * t)) * q, (0.0078 + 0.0011 * math.sin(math.pi * t)) * q
    out.append(sweep("Grip wood", g, grip_size, wood, 48, 0.72))
    for k in (0.16, 0.84):
        p = g[int(len(g) * k)]
        for sy in (-1, 1):
            b = props.revolve("Rivet", [(0, 0.0010), (0.0018, 0.0009), (0.0026, 0.0004), (0.0028, -0.0006)], pin, 40, 50)
            b.rotation_euler, b.location = (-sy * math.pi / 2, 0, 0), (p[0], sy * 0.0109, p[2])
            out.append(b)
    plate = sweep("Strap foot", smooth_path([(s * (rad(0.96) + 0.0009), 0, z + H * 0.950), (s * (rad(0.72) + 0.0009), 0, z + H * 0.715)], 20), (0.0112, 0.0015), coat, 28, 0.4)
    out.append(plate)
    out.append(sweep("Strap foot low", smooth_path([(s * (rad(0.20) + 0.0009), 0, z + H * 0.300), (s * (rad(0.08) + 0.0009), 0, z + H * 0.085)], 20), (0.0112, 0.0015), coat, 28, 0.4))
    for f in (plate, out[-1]):  # rolled to the body's own curve: a flat plate on a round pot stands off at its edges
        for v in f.data.vertices:
            R = rad(min(1, max(0, (v.co.z - z) / H)))
            v.co.x += -s * (R - math.sqrt(max(0, R * R - v.co.y ** 2)))
    for t in (0.790, 0.235):  # what carries the weight has to be seen: two rivets through each foot
        for sy in (-1, 1):
            b = props.revolve("Foot rivet", [(0, 0.0013), (0.0016, 0.0012), (0.0027, 0.0006), (0.0030, -0.0006)], pin, 40, 50)
            b.rotation_euler, b.location = (0, -math.pi / 2, 0), (s * (rad(t) + 0.0026), sy * 0.0056, z + H * t)
            out.append(b)
    if base:
        r = 0.0855
        out.append(props.revolve("Base", [(0, 0.0004), (r - 0.006, 0.0002), (r - 0.0022, 0.0012), (r - 0.0004, 0.0040), (r, 0.0070), (r, 0.0148), (r - 0.0008, 0.0170), (r - 0.0030, 0.0186), (r - 0.0065, 0.0190),
                                          (r - 0.0085, 0.0180), (0.030, 0.0180), (0.028, 0.0212), (0, 0.0212)], dark, 224, 42))
        d = props.revolve("Dial", [(0.0112, -0.004), (0.0112, 0.0030), (0.0106, 0.0040), (0.0094, 0.0043), (0.0085, 0.0038), (0, 0.0036)], steel, 96, 40)
        d.rotation_euler, d.location, d.scale = (math.pi / 2, 0, 0), (0, -r + 0.0006, 0.0098), (0.66, 0.66, 1)
        out.append(d)
        led = props.revolve("Light", [(0, 0.0004), (0.0011, 0.0003), (0.0012, -0.0006)], shade.glow("Lamp", rgb=(1.0, 0.42, 0.12), strength=5), 24, 40)
        a = math.radians(14)
        led.rotation_euler, led.location = (math.pi / 2, 0, a), (r * math.sin(a), -r * math.cos(a) - 0.0001, 0.0098)
        out.append(led)
        c = smooth_path([(-0.050, 0.066, 0.0052), (-0.066, 0.092, 0.0040), (-0.105, 0.140, 0.0032), (-0.190, 0.165, 0.0032), (-0.300, 0.215, 0.0032), (-0.420, 0.330, 0.0032)], 120)
        out.append(bm.tube("Cord", [tuple(p) for p in c], 0.0030, dark, 14))
    if brand:
        out.append(props.text(brand, min(0.0070, 0.050 / max(3, len(brand))), shade.ink("Kettle print", ink, 0.45), (0, 0, z + H * 0.60), wrap_r=rad(0.58) + 0.0001, spacing=1.35))
    shade.lived_in([o for o in out if o.name.startswith(("Body", "Lid", "Base", "Spout"))], wave=0.35, smudge=0.45, scuffs=0.8, edges=0.8)  # more smudge than this reads as a dirty grey sheen on a dark coat
    return out
