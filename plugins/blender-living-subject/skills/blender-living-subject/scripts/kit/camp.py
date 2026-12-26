"""kit.camp: a night outdoors, and a product that is itself the lamp.

    n = nature.wood(clear=.20, log=False, haze=0, wet=.35, palette=nature.LATE)
    stone, _top = nature.boulder((.30, .22, .12), seed=3, moss=.9); stone.location.z -= .04
    o = camp.lantern(); z = camp.rest(stone, .043); props.place(o, (0, 0, z))
    camp.moonlit(n)                                   # blue, low, from behind; the leaves lose their colour
    c = cam.hero(camp.solid(o), 70, 0, 9, .52, 3.2)
    camp.fire(c, .13, 6.0); camp.tent(c, .80, 5.2)    # somebody's camp, melted by the lens
"""
import math
import random

import bm
import bpy
import numpy as np
from mathutils import Matrix, Vector

from . import cam as kcam
from . import light, props, shade


def enamel(name, base="#3c4a3a", under="#a89c84", rough=0.38, worn=1.0):
    """Paint on metal: orange peel, gloss that drifts, chips and rubbed edges that show the steel. worn 0-2."""
    m = shade.Mat(name)
    v, b, u = m.coord(), tuple(bm.srgb(base)[:3]), tuple(bm.srgb(under)[:3])
    edge = m.remap(m.n("NewGeometry").outputs["Pointiness"], 0.52, 0.60)
    chips = m.remap(m.noise(v, 190, 6, 0.7, 1.0), 0.62, 0.66)
    k = m.f("MULTIPLY", m.f("MAXIMUM", m.f("MULTIPLY", edge, m.remap(m.noise(v, 60, 4), 0.42, 0.62)), m.f("MULTIPLY", chips, 0.7)), worn, True)
    ro = m.f("ADD", rough - 0.08, m.f("MULTIPLY", m.noise(v, 45, 5, 0.65, 1.0), 0.16))
    return m.done(m.bsdf(m.mix(k, b, u), ro, m.bump(m.noise(v, 700, 3), 0.0002, 1.0), Metallic=k))


def _ring(name, R, z, r, mat, n=96, k=10):
    V, F = [], []
    for i in range(n):
        a = i * math.tau / n
        for j in range(k):
            b = j * math.tau / k
            q = R + r * math.cos(b)
            V.append((q * math.cos(a), q * math.sin(a), z + r * math.sin(b)))
            F.append((i * k + j, (i + 1) % n * k + j, (i + 1) % n * k + (j + 1) % k, i * k + (j + 1) % k))
    return props.mesh(name, V, F, mat)


def _bar(name, p0, p1, r, mat, edge=0.0004):
    """A short round bar from p0 to p1 with broken edges."""
    p0, p1 = Vector(p0), Vector(p1)
    L = (p1 - p0).length
    e = min(edge, r * 0.4, L * 0.4)
    o = props.revolve(name, [(0, 0), (r - e, 0), (r, e), (r, L - e), (r - e, L), (0, L)], mat, 48, 40)
    o.data.transform((p1 - p0).to_track_quat("Z", "Y").to_matrix().to_4x4())
    o.data.transform(Matrix.Translation(p0))
    return o


def lantern(colour="#3c4a3a", metal="#8d877c", trim="#b08a4e", grip="#8a5a32", power=7.0, k=2300, on=True):
    """A small rechargeable camping lantern, 23 cm to the top of its handle, on z = 0: painted body and cap, glass
    globe, a cage of six bent wires and two hoops, warm filaments that really light the place, a knurled dimmer, a port flap. Its front looks to -Y.
    Returns the objects; the last is the lamp (camp.solid drops it when a camera or a meter wants shapes only)."""
    paint = enamel("Lantern paint", colour)
    steel = shade.metal("Lantern steel", tuple(bm.srgb(metal)[:3]), 0.30, tooth=0.3)
    brass = shade.metal("Lantern trim", tuple(bm.srgb(trim)[:3]), 0.28)
    rubber = shade.soft_touch("Lantern rubber", "#1b1b19", 0.62)
    out = []

    def rev(name, prof, mat):
        out.append(props.revolve(name, prof, mat, steps=128, sharp=35))
        return out[-1]
    rev("Foot", [(0, 0), (0.0455, 0), (0.0480, 0.0012), (0.0485, 0.003), (0.0485, 0.0065), (0.046, 0.009), (0, 0.009)], rubber)
    rev("Body", [(0, 0.009), (0.0445, 0.009), (0.0458, 0.0098), (0.0462, 0.012), (0.0462, 0.0355), (0.0482, 0.0375), (0.0487, 0.0390), (0.0483, 0.0425), (0.044, 0.0452), (0.036, 0.050), (0, 0.050)], paint)
    rev("Collar", [(0, 0.050), (0.0340, 0.050), (0.0345, 0.0505), (0.0345, 0.0555), (0.032, 0.058), (0, 0.058)], brass)
    rev("Top collar", [(0, 0.130), (0.0305, 0.130), (0.033, 0.1325), (0.033, 0.137), (0, 0.137)], brass)
    rev("Cap", [(0, 0.137), (0.0465, 0.137), (0.0486, 0.1378), (0.049, 0.139), (0.048, 0.142), (0.038, 0.148), (0.028, 0.150), (0.026, 0.151), (0.026, 0.158), (0, 0.158)], paint)
    rev("Lid", [(0, 0.1585), (0.0355, 0.1585), (0.0368, 0.1592), (0.0368, 0.1603), (0.034, 0.163), (0.022, 0.168), (0.008, 0.170), (0, 0.170)], paint)
    rev("Knob", [(0, 0.170), (0.006, 0.170), (0.0055, 0.173), (0.0076, 0.1748), (0.008, 0.1755), (0.008, 0.1775), (0.0072, 0.1788), (0.005, 0.180), (0, 0.180)], brass)
    for i in range(16):
        a = i * math.tau / 16
        out.append(_bar("Vent", (0.0262 * math.cos(a), 0.0262 * math.sin(a), 0.1525), (0.0262 * math.cos(a), 0.0262 * math.sin(a), 0.157), 0.0013, rubber))
    wall = [(0.0285, 0.058), (0.0325, 0.066), (0.0350, 0.080), (0.0352, 0.096), (0.0335, 0.112), (0.0300, 0.124), (0.0285, 0.130)]
    globe = rev("Globe", wall + [(r - 0.0016, z) for r, z in reversed(wall)] + [wall[0]], shade.glass("Lantern glass", smears=0.09, wave=0.15))
    globe.visible_shadow = False  # Cycles gives no light through glass from a lamp this small: the shadow must go
    for i in range(6):
        a = math.radians(i * 60 + 13)
        w = [(0.0405, 0.046), (0.0432, 0.060), (0.0446, 0.092), (0.0436, 0.118), (0.0400, 0.139)]
        out.append(bm.tube("Cage", [(r * math.cos(a), r * math.sin(a), z) for r, z in w], 0.00165, steel))
        for r, z in ((0.0405, 0.0465), (0.0402, 0.1372)):
            out.append(_bar("Ferrule", (r * math.cos(a), r * math.sin(a), z - 0.0022), (r * math.cos(a), r * math.sin(a), z + 0.0022), 0.0028, brass))
    out += [_ring("Hoop", 0.0462, z, 0.0015, steel) for z in (0.078, 0.108)]
    for s in (-1, 1):
        out.append(_bar("Ear", (s * 0.046, 0, 0.142), (s * 0.0525, 0, 0.146), 0.0040, steel))
    out.append(bm.tube("Bail", [(-0.049, 0, 0.145), (-0.057, 0, 0.147), (-0.058, 0.002, 0.172), (-0.048, 0.006, 0.205), (-0.024, 0.009, 0.224), (0, 0.010, 0.228), (0.024, 0.009, 0.224), (0.048, 0.006, 0.205), (0.058, 0.002, 0.172), (0.057, 0, 0.147), (0.049, 0, 0.145)], 0.0022, steel))
    out.append(bm.tube("Grip", [(-0.022, 0.0092, 0.2244), (0, 0.010, 0.228), (0.022, 0.0092, 0.2244)], 0.0062, shade.wood("Grip wood", grip, along="X", rough=0.42, coat=0.2)))

    def face(deg, r, z):
        a = math.radians(deg)
        return Vector((r * math.cos(a), r * math.sin(a), z)), Vector((math.cos(a), math.sin(a), 0))
    up = Vector((0, 0, 1))
    p, d = face(-90, 0.045, 0.0232)
    out.append(_bar("Dial", p, p + d * 0.0090, 0.0092, steel, 0.0007))
    for i in range(28):
        t = i * math.tau / 28
        q = p + (d.cross(up) * math.cos(t) + up * math.sin(t)) * 0.0093
        out.append(_bar("Knurl", q + d * 0.0025, q + d * 0.0080, 0.0005, steel))
    out += [_bar("Dial face", p + d * 0.0088, p + d * 0.0096, 0.0066, brass), _bar("Pointer", p + d * 0.0098 + up * 0.0018, p + d * 0.0098 + up * 0.0056, 0.0005, rubber)]
    p, d = face(-48, 0.0462, 0.0225)
    sd = d.cross(up)
    out += [_bar("Port flap", p - sd * 0.0062, p + sd * 0.0062, 0.0033, rubber, 0.0012), _bar("Port tab", p + d * 0.003 - sd * 0.0072, p + d * 0.003 - sd * 0.0052, 0.0012, rubber)]
    p, d = face(-64, 0.0458, 0.0225)
    out.append(_bar("Charge light", p, p + d * 0.0008, 0.0010, shade.glow("Charge", strength=2.5 if on else 0.0, rgb=(1.0, 0.35, 0.03))))
    hot = shade.glow("Filament", strength=3.0 if on else 0.0, rgb=(1.0, 0.36, 0.05))
    for i in range(5):
        a = i * math.tau / 5 + 0.3
        out.append(bm.tube("Filament", [(r * math.cos(a + z * 14), r * math.sin(a + z * 14), z) for r, z in ((0.0070, 0.066), (0.0125, 0.082), (0.0115, 0.100), (0.0045, 0.112))], 0.00095, hot))
    out += [_bar("Stem", (0, 0, 0.058), (0, 0, 0.113), 0.0022, brass), props.revolve("Filament base", [(0, 0.058), (0.0138, 0.058), (0.012, 0.064), (0, 0.065)], brass, 96, 35)]
    lamp = bm.point_light("Lantern lamp", (0, 0, 0.1185), power if on else 0.0, k, 0.0016)  # small, and above its own stem: a lamp inside the stem lights nothing, a small one throws the cage on the ground
    lamp.visible_camera = lamp.visible_transmission = False  # or it shows through the globe as a white bead
    return out + [lamp]


def solid(objs):
    """Only the meshes and curves of a list: what a camera frames, a meter reads and bm.qa checks."""
    return [o for o in objs if o.type in ("MESH", "CURVE")]


def rest(ground, r, x=0.0, y=0.0):
    """The height at which a foot of radius r comes to rest on an uneven thing (a boulder, a log) at (x, y): most of
    its edge touches, the high grains bite in a millimetre."""
    bpy.context.view_layer.update()
    mi, zs = ground.matrix_world.inverted(), []
    for i in range(24):
        a = i * math.tau / 24
        hit = ground.ray_cast(mi @ Vector((x + r * math.cos(a), y + r * math.sin(a), 5)), mi.to_3x3() @ Vector((0, 0, -1)))
        if hit[0]:
            zs.append((ground.matrix_world @ hit[1]).z)
    if not zs:
        raise ValueError("rest: nothing under that point")
    if max(zs) - min(zs) > 0.35 * r:
        print(f"REST: the ground falls {1000 * (max(zs) - min(zs)):.0f} mm under this foot; turn the stone or pick a flatter spot.")
    return sorted(zs)[int(len(zs) * 0.85)] - 0.0012


def moonlit(n, strength=1.3, sky=0.16, fade=0.55, wash=1.0):
    """Night over a kit.nature place: a low blue moon from behind, a sky that is nearly off, moonlight falling far back
    so the dark is blue and deep instead of a black card, and leaves that lose their colour (gold leaves read as day).
    A high Kelvin number alone does not read as moonlight; this sets the colour itself. Returns the moon."""
    from . import nature
    moon = nature.sun(n, strength=strength, k=9500, size=1.5, sky=sky)
    moon = moon[0] if isinstance(moon, (list, tuple)) else moon
    moon.data.use_temperature, moon.data.color = False, (0.16, 0.36, 1.0)
    nt = bpy.context.scene.world.node_tree
    bg = bm.node(nt, "BACKGROUND")
    for lk in list(bg.inputs["Color"].links):
        nt.links.remove(lk)
    bg.inputs["Color"].default_value = (0.07, 0.15, 0.40, 1)
    for m in bpy.data.materials:
        if m.use_nodes and m.name.lower().startswith(("live", "fern", "moss", "beech", "oak", "grass", "clover")):
            t = m.node_tree
            for p in [x for x in t.nodes if x.type in ("BSDF_PRINCIPLED", "BSDF_TRANSLUCENT") and x.inputs[0].is_linked]:
                h = t.nodes.new("ShaderNodeHueSaturation")
                h.inputs["Saturation"].default_value = fade
                t.links.new(p.inputs[0].links[0].from_socket, h.inputs["Color"])
                t.links.new(h.outputs[0], p.inputs[0])
    if wash:
        for nm, at, to, size, w in (("Moon wash", (2.5, 7, 6), (-0.5, 6, 0), 5.0, 260), ("Moon wash far", (-4, 16, 9), (0, 14, 0), 10.0, 1500)):
            q = bm.area_light(nm, at, to, size, w * wash, 20000)
            q.data.use_temperature = False
            q.data.color = (0.12, 0.30, 1.0)
    return moon


def fire(cam, u=0.13, dist=6.0, embers=9, seed=0, power=9.0):
    """A campfire far behind the product: a few flames of different size and heat and sparks above them, only light, for
    the lens to melt into discs of different brightness. u: where it stands across the picture, 0 left to 1 right; keep it off the product and off the middle."""
    rng, out = random.Random(seed), []

    def spot(uu, z, r, rgb, s):
        p = kcam.at(cam, uu, 0.5, dist + rng.uniform(-0.3, 0.4))
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=r, location=(p.x, p.y, z))
        o = bpy.context.active_object
        o.name = "Fire"
        o.scale.z = rng.uniform(1.2, 2.4)
        bm.assign(o, shade.glow("Fire", strength=s, rgb=rgb))
        out.append(o)
    for _ in range(4):
        spot(u + rng.uniform(-0.028, 0.028), rng.uniform(0.07, 0.2), rng.uniform(0.010, 0.024), (1, rng.uniform(0.12, 0.36), 0.02), rng.uniform(6, 20))
    for _ in range(embers):
        spot(u + rng.gauss(0.02, 0.035), rng.uniform(0.25, 0.75), rng.uniform(0.0016, 0.0045), (1, 0.3, 0.03), rng.uniform(8, 60))
    p = kcam.at(cam, u, 0.5, dist - 0.2)
    out.append(bm.point_light("Fire light", (p.x, p.y, 0.3), power, 1900, 0.15))
    return out


def tent(cam, u=0.82, dist=5.2, w=1.05, h=0.78, deep=1.3, turn=24, colour="#e0701c", level=1.0, seed=0):
    """A ridge tent lit from inside, for the soft distance: cloth that sags between its poles, brighter near the lamp
    in it, dark seams, a door half open, guy lines, light spilled on the ground at its foot. Hold it to a blur of about its own pole's width (f/2.8-4 at 5 m): it is a background."""
    rng = np.random.default_rng(seed)
    p = kcam.at(cam, u, 0.5, dist)
    M = Matrix.Translation((p.x, p.y, -0.03)) @ Matrix.Rotation(math.radians(turn), 4, "Z")
    m, c = shade.Mat("Tent cloth"), tuple(bm.srgb(colour)[:3])
    v = m.coord()
    away = m.n("VectorMath", operation="DISTANCE")
    m.L.new(v, away.inputs[0])
    away.inputs[1].default_value = (0.05, deep * 0.45, h * 0.30)
    near = m.f("DIVIDE", 0.12, m.f("ADD", 0.05, m.f("MULTIPLY", away.outputs["Value"], away.outputs["Value"])))
    e = m.n("Emission")
    m.set(e.inputs["Color"], (c[0], c[1] * 0.75, c[2] * 0.5))
    m.set(e.inputs["Strength"], m.f("MULTIPLY", m.f("MULTIPLY", near, m.remap(m.noise(v, 5, 4), 0.25, 0.75, 0.6, 1.1)), 0.50 * level))
    add = m.n("AddShader")
    m.L.new(e.outputs[0], add.inputs[0])
    m.L.new(m.bsdf(c, 0.8), add.inputs[1])
    m.done(add.outputs[0])
    dark, out = shade.glow("Tent seam", strength=1.0, rgb=(0.03, 0.010, 0.003)), []

    def cloth(name, a, b, d, e_, sag):  # a quad with a hollow between its edges
        N, V, F = 18, [], []
        a, b, d, e_ = map(Vector, (a, b, d, e_))
        nor = (b - a).cross(e_ - a).normalized()
        wr = rng.uniform(0, 6.28, 3)
        for j in range(N + 1):
            for i in range(N + 1):
                s, t = i / N, j / N
                q = (a * (1 - s) + b * s) * (1 - t) + (e_ * (1 - s) + d * s) * t
                V.append(q + nor * (-sag * 4 * s * (1 - s) * (0.3 + t * (1 - t) * 3) + 0.006 * math.sin(9 * s + 5 * t + wr[0]) * math.sin(3 * t + wr[1])))
        for j in range(N):
            for i in range(N):
                k = j * (N + 1) + i
                F.append((k, k + 1, k + N + 2, k + N + 1))
        o = props.mesh(name, V, F, m.m)
        o.matrix_world = M
        out.append(o)
    T0, T1, L0, L1, R0, R1 = (0, 0, h), (0, deep, h * 0.92), (-w / 2, 0, 0), (-w / 2, deep, 0), (w / 2, 0, 0), (w / 2, deep, 0)
    cloth("Tent side", L0, L1, T1, T0, -0.05)
    cloth("Tent side", R0, R1, T1, T0, 0.05)
    cloth("Tent door", L0, (-0.09, -0.01, 0), (-0.004, 0, h), T0, 0.02)
    cloth("Tent door", (0.20, -0.05, 0), R0, T0, (0.03, -0.01, h * 0.96), 0.03)
    for q0, q1, r in ((L0, T0, 0.011), (R0, T0, 0.011), (T0, T1, 0.013), (L1, T1, 0.011), (T0, (0.02, -0.75, 0), 0.0025), (T0, (-0.5, -0.55, 0), 0.0025)):
        o = bm.tube("Tent line", [q0, tuple((Vector(q0) + Vector(q1)) / 2), q1], r, dark)
        o.matrix_world = M
        out.append(o)
    q = M @ Vector((0.05, -0.30, 0.22))
    out.append(bm.point_light("Tent spill", tuple(q), 0.9 * level, 2000, 0.2))
    return out


def spill(at, r=0.36, power=0.6, k=2100, seed=0):
    """The product's own light on the ground round it: hidden lamps for the bounce that the edge of a stone or a table
    cuts off. at: the lamp's own place; r: how far round."""
    out, rng = [], random.Random(seed)
    for i in range(3):
        a = 0.6 + i * math.tau / 3 + rng.uniform(-0.3, 0.3)
        q = bm.point_light("Spill", (at[0] + r * math.cos(a), at[1] + r * math.sin(a), at[2] - 0.07), power * rng.uniform(0.7, 1.3), k, 0.05)
        q.visible_camera = q.visible_transmission = q.visible_glossy = False
        out.append(q)
    return out


def cards(at, moon=1.0):
    """Three small helpers a night portrait of a lamp needs: a cool fill from the front left, a thin moon rim from behind on
    the right, a faint warm card low in front so that dials and print can be read."""
    x, y, z = at
    t = (x, y, z)
    return [light.softbox("Cool fill", (x - 0.55, y - 0.45, z + 0.26), t, 0.3, 0.5, 0.7 * moon, 9500), light.softbox("Moon rim", (x + 0.45, y + 0.30, z + 0.13), t, 0.06, 0.5, 9.0 * moon, 11000),
            light.softbox("Front card", (x + 0.10, y - 0.55, z + 0.01), (x, y, z - 0.06), 0.30, 0.10, 3.2, 4300)]
