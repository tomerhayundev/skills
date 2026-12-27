"""kit.shade: real surfaces in code, at real scale, no image files.

Every function returns a material. Patterns run in metres (object coordinates, with the object's scale applied), so
a 3 cm cap and a 2 m wall both carry grain of the right size. Each surface has the three things a flat preset lacks:
a pattern with a cause, roughness that varies, and relief small enough to be felt rather than seen.

    from kit import shade
    bm.assign(ob, shade.travertine("Block"))
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bm  # noqa: E402
import bpy  # noqa: E402
import numpy as np  # noqa: E402


class Mat:
    """A tiny node language: values and sockets mix freely (m.f('ADD', socket, 0.2))."""

    def __init__(self, name):
        self.m = bpy.data.materials.new(name)
        nt = bm._nodes(self.m)
        self.N, self.L = nt.nodes, nt.links
        self.N.clear()
        self.out = self.N.new("ShaderNodeOutputMaterial")

    def n(self, kind, **attrs):
        o = self.N.new("ShaderNode" + kind)
        for a, v in attrs.items():
            setattr(o, a, v)
        return o

    def set(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.L.new(v, sock)
        elif isinstance(v, (tuple, list)) and len(v) == 3 and sock.type == "RGBA":
            sock.default_value = (*v, 1)
        else:
            sock.default_value = v

    def f(self, op, a, b=0.0, clamp=False):
        n = self.n("Math", operation=op, use_clamp=clamp)
        self.set(n.inputs[0], a)
        self.set(n.inputs[1], b)
        return n.outputs[0]

    def remap(self, v, lo, hi, a=0.0, b=1.0, smooth=True):
        n = self.n("MapRange", interpolation_type="SMOOTHSTEP" if smooth else "LINEAR")
        for name, x in (("Value", v), ("From Min", lo), ("From Max", hi), ("To Min", a), ("To Max", b)):
            self.set(n.inputs[name], x)
        return n.outputs[0]

    def mix(self, fac, a, b, blend="MIX"):
        n = self.n("Mix", data_type="RGBA", blend_type=blend)
        for i, x in ((0, fac), (6, a), (7, b)):
            self.set(n.inputs[i], x)
        return n.outputs[2]

    def hsv(self, c, h=0.5, sat=1.0, v=1.0):
        n = self.n("HueSaturation")
        for name, x in (("Hue", h), ("Saturation", sat), ("Value", v), ("Color", c)):
            self.set(n.inputs[name], x)
        return n.outputs[0]

    def ramp(self, fac, stops):
        n = self.n("ValToRGB")
        e = n.color_ramp.elements
        self.set(n.inputs[0], fac)
        while len(e) < len(stops):
            e.new(0.5)
        for q, (p, c) in zip(e, stops):
            q.position = p
            q.color = (*((c,) * 3 if isinstance(c, (int, float)) else c), 1)
        return n.outputs[0]

    def coord(self, scale=(1, 1, 1), which="Object", rot=(0, 0, 0), loc=(0, 0, 0)):
        n = self.n("Mapping")
        n.inputs["Scale"].default_value = scale
        n.inputs["Rotation"].default_value = rot
        n.inputs["Location"].default_value = loc
        self.L.new(self.n("TexCoord").outputs[which], n.inputs[0])
        return n.outputs[0]

    def xyz(self, v):
        n = self.n("SeparateXYZ")
        self.L.new(v, n.inputs[0])
        return n.outputs

    def coord_from(self, x):
        """A coordinate that varies along one value only."""
        c = self.n("CombineXYZ")
        self.set(c.inputs[0], x)
        return c.outputs[0]

    def noise(self, vec, scale, detail=5, rough=0.5, warp=0.0):
        n = self.n("TexNoise")
        self.L.new(vec, n.inputs["Vector"])
        for name, x in (("Scale", scale), ("Detail", detail), ("Roughness", rough), ("Distortion", warp)):
            self.set(n.inputs[name], x)
        return n.outputs[0]

    def voronoi(self, vec, scale, feature="F1", out="Distance", rand=1.0):
        n = self.n("TexVoronoi", feature=feature)
        self.L.new(vec, n.inputs["Vector"])
        self.set(n.inputs["Scale"], scale)
        self.set(n.inputs["Randomness"], rand)
        return n.outputs[out]

    def random(self):
        return self.n("ObjectInfo").outputs["Random"]

    def bump(self, h, dist, strength=1.0, normal=None):
        n = self.n("Bump")
        self.set(n.inputs["Distance"], dist)
        self.set(n.inputs["Strength"], strength)
        self.L.new(h, n.inputs["Height"])
        if normal is not None:
            self.L.new(normal, n.inputs["Normal"])
        return n.outputs[0]

    def bsdf(self, col, rough=0.5, normal=None, **k):
        """Principled; keyword names are the socket names with underscores (Specular_IOR_Level=0.1)."""
        p = self.n("BsdfPrincipled")
        self.set(p.inputs["Base Color"], col)
        self.set(p.inputs["Roughness"], rough)
        if normal is not None:
            self.L.new(normal, p.inputs["Normal"])
        for a, v in k.items():
            self.set(p.inputs[a.replace("_", " ")], v)
        return p.outputs[0]

    def thin(self, surf, col, share, normal=None):
        """Let light through a thin thing: leaves, petals, paper, lampshades, fruit slices."""
        t = self.n("BsdfTranslucent")
        self.set(t.inputs[0], col)
        if normal is not None:
            self.L.new(normal, t.inputs["Normal"])
        x = self.n("MixShader")
        self.set(x.inputs[0], share)
        self.L.new(surf, x.inputs[1])
        self.L.new(t.outputs[0], x.inputs[2])
        return x.outputs[0]

    def done(self, surf, volume=None):
        self.L.new(surf, self.out.inputs["Surface"])
        if volume is not None:
            self.L.new(volume, self.out.inputs["Volume"])
        return self.m


def _c(c):
    return bm.srgb(c) if isinstance(c, str) else tuple(c)


def _mul(c, k):
    return tuple(min(1.0, x * k) for x in c)


# ------------------------------------------------------------------------------------------------ coated and moulded


def soft_touch(name, base="#26282b", rough=0.52):
    """Soft-touch or bead-blasted plastic, matte paint on a device: a fine even tooth, faint handling marks."""
    m, b = Mat(name), _c(base)
    v = m.coord()
    tooth = m.noise(v, 5200, 3, 0.6)
    hand = m.noise(v, 28, 4, 0.55, 0.6)
    col = m.mix(m.remap(m.noise(v, 9, 2), 0.3, 0.7), _mul(b, 0.95), _mul(b, 1.05))
    r = m.f("ADD", rough - 0.05, m.f("MULTIPLY", hand, 0.12))
    return m.done(m.bsdf(col, r, m.bump(tooth, 0.00004, 0.5), Specular_IOR_Level=0.42))


def gloss(name, base="#101114", rough=0.045, peel=0.35, dust=0.0):
    """Lacquer, piano black, car paint, gloss plastic: clean but not perfect. `peel` is the soft waviness that bends
    a reflection's edge; `dust` (0-0.3) adds specks on upward faces for a macro."""
    m, b = Mat(name), _c(base)
    v = m.coord()
    wave = m.bump(m.noise(v, 190, 2), 0.00003, peel)
    smear = m.remap(m.noise(v, 22, 5, 0.6, 1.2), 0.42, 0.75)
    r = m.f("ADD", rough, m.f("MULTIPLY", smear, 0.035))
    col = b
    if dust:
        up = m.xyz(m.n("NewGeometry").outputs["Normal"])[2]
        d = m.f("MULTIPLY", m.remap(m.noise(v, 2600, 2), 0.70, 0.74), m.remap(up, 0.2, 0.9))
        d = m.f("MULTIPLY", d, dust)
        col = m.mix(d, b, (0.45, 0.43, 0.40))
        r = m.f("ADD", r, m.f("MULTIPLY", d, 0.5))
    return m.done(m.bsdf(col, r, wave, Coat_Weight=0.4, Coat_Roughness=0.02))


def hairlines(m, way="round"):
    """World direction of fine lines on a surface, for a shader's Tangent. way: 'round' (turned on a lathe, round Z), 'X', 'Y', 'Z' (drawn along that axis).
    Real grooves throw the light ACROSS themselves: a turned lid shows a ray through its middle, a plate brushed sideways a streak from top to bottom. So Anisotropic Rotation is .25 with it (0 for a dial whose rays run out from the middle).
    Not Blender's own Tangent node: that one asks the shape before its modifiers, and a turned shape (Screw) gets a dark wedge on one side."""
    c = m.n("CombineXYZ")
    if way == "round":
        x, y = m.xyz(m.coord())[:2]
        m.set(c.inputs[0], m.f("MULTIPLY", y, -1.0))
        m.set(c.inputs[1], x)
    else:
        m.set(c.inputs["XYZ".index(way)], 1.0)
    t = m.n("VectorTransform", vector_type="VECTOR", convert_from="OBJECT", convert_to="WORLD")
    m.L.new(c.outputs[0], t.inputs[0])
    return t.outputs[0]


def metal(name, base=(0.80, 0.80, 0.81), rough=0.24, brushed=None, spun=False, tooth=0.0):
    """Metal. brushed='X'|'Y'|'Z': hairlines along that axis. spun=True: circular hairlines round Z (caps, dials,
    knobs). tooth (0-1): bead-blasted and anodised. Colours: aluminium (.80,.80,.81), steel (.56,.55,.53),
    brass (.80,.58,.28), gold (1,.72,.32), rose gold (.90,.60,.48), black anodised (.045,.045,.05)."""
    m, b = Mat(name), _c(base)
    v = m.coord()
    marks = m.noise(v, 30, 4, 0.55, 0.8)
    k = {}
    if brushed or spun:
        if spun:
            x, y, z = m.xyz(v)[:3]
            rad = m.f("SQRT", m.f("ADD", m.f("MULTIPLY", x, x), m.f("MULTIPLY", y, y)))
            c = m.n("CombineXYZ")
            m.set(c.inputs[0], m.f("MULTIPLY", rad, 5200.0))
            m.set(c.inputs[1], m.f("MULTIPLY", m.f("ARCTAN2", y, x), 1.2))
            m.set(c.inputs[2], m.f("MULTIPLY", z, 5200.0))
            line = m.noise(c.outputs[0], 1.0, 3, 0.6)
        else:
            s = [4200.0] * 3
            s["XYZ".index(brushed)] = 18.0
            line = m.noise(m.coord(tuple(s)), 1.0, 3, 0.6)
        r = m.f("ADD", m.f("ADD", rough - 0.06, m.f("MULTIPLY", line, 0.16)), m.f("MULTIPLY", marks, 0.05))
        nrm = m.bump(line, 0.000006, 0.55)
        col = m.mix(line, _mul(b, 0.90), _mul(b, 1.04))
        k = {"Anisotropic": 0.65, "Tangent": hairlines(m, "round" if spun else brushed), "Anisotropic Rotation": 0.25}
    else:
        r = m.f("ADD", rough - 0.03, m.f("MULTIPLY", marks, 0.09))
        nrm = m.bump(m.noise(v, 6500, 2), 0.00003, tooth) if tooth else None
        col = b
    p = m.bsdf(col, r, nrm, Metallic=1.0, **{a.replace(" ", "_"): x for a, x in k.items()})
    return m.done(p)


# ------------------------------------------------------------------------------------------------ glass and liquid


def glass(name, tint=(1, 1, 1), density=0.0, ior=1.5, rough=0.0, smears=0.02, shadow=None, wave=0.0):
    """Clear or tinted glass with real walls. Colour lives in the volume (`tint`, `density` per metre: 40-90 for
    a hint of colour, 190-270 for a dark wine or oil bottle), so thick parts are deeper than thin ones, as in life. The
    shadow is tinted and as deep as the glass; `shadow` (r, g, b per wall) overrides it.
    wave: blown or moulded glass ripples, so its highlights are never ruler straight (bottles .5-1, crystal 0)."""
    m = Mat(name)
    v = m.coord()
    r = m.f("ADD", rough, m.f("MULTIPLY", m.remap(m.noise(v, 40, 5, 0.6, 1.0), 0.5, 0.8), smears))
    g = m.n("BsdfPrincipled")
    for a, x in (("Base Color", (1, 1, 1, 1)), ("Roughness", r), ("IOR", ior), ("Transmission Weight", 1.0)):
        m.set(g.inputs[a], x)
    if wave:
        soft = m.f("ADD", m.noise(m.coord((1, 1, 0.45)), 38, 2, 0.5), m.f("MULTIPLY", m.noise(v, 130, 2), 0.18))
        m.set(g.inputs["Normal"], m.bump(soft, 0.0011 * wave, 1.0))
    tr = m.n("BsdfTransparent")
    if shadow is None:
        shadow = [0.93 * math.exp(-density * (1 - c) * 0.006) for c in _c(tint)]
    tr.inputs[0].default_value = (*shadow, 1)
    x = m.n("MixShader")
    m.L.new(m.n("LightPath").outputs["Is Shadow Ray"], x.inputs[0])
    m.L.new(g.outputs[0], x.inputs[1])
    m.L.new(tr.outputs[0], x.inputs[2])
    vol = None
    if density:
        a = m.n("VolumeAbsorption")
        a.inputs[0].default_value = (*_c(tint), 1)
        a.inputs[1].default_value = density
        vol = a.outputs[0]
    return m.done(x.outputs[0], vol)


def liquid(name, tint="#d98a2b", density=60.0, ior=1.36):
    """Perfume, whisky, tea, juice. The body must overlap the glass wall by a hair (0.2 mm), never leave a gap."""
    return glass(name, _c(tint), density, ior, 0.0, 0.0)


def depth_colour(at, colour):
    """Tint and density for `liquid` or `glass` from what is known: this linear colour is what is left of white light after `at` metres. Then a thin film is pale and a deep pool dark, by itself. depth_colour(.01, (.80, .38, .04)) for amber honey, `liquid(name, *depth_colour(...), ior=1.49)`."""
    a = [-math.log(min(max(q, 1e-4), .9999)) / at for q in colour]
    d = max(a) * 1.0001
    return tuple(1 - q / d for q in a), d


def cork(name, base="#b98b58"):
    """Natural cork: pale body, long dark pits, warm flecks, no shine."""
    m, b = Mat(name), _c(base)
    v = m.coord()
    big = m.noise(v, 190, 4, 0.6)
    pit = m.remap(m.noise(m.coord((420, 420, 1100)), 1.0, 3, 0.6), 0.60, 0.66)
    fleck = m.remap(m.voronoi(v, 520), 0.30, 0.18)
    col = m.mix(big, _mul(b, 0.65), _mul(b, 1.35))
    col = m.mix(m.f("MULTIPLY", fleck, 0.5), col, _mul(b, 1.6))
    col = m.mix(m.f("MULTIPLY", pit, 0.85), col, _mul(b, 0.18))
    return m.done(m.bsdf(col, 0.82, m.bump(m.f("SUBTRACT", m.f("MULTIPLY", big, 0.5), pit), 0.0006, 0.9), Specular_IOR_Level=0.2))


def water_drops(name="Drops"):
    return glass(name, ior=1.333, smears=0.0)


# ------------------------------------------------------------------------------------------------ stone and earth


def marble(name, base="#e9e6e0", vein="#6d6a68", rough=0.16, scale=1.0):
    """Honed or polished marble: a few long veins that branch, cloudy body, light entering a little."""
    m, b, q = Mat(name), _c(base), _c(vein)
    v = m.coord(rot=(0.4, 0.3, 0.7))
    cloud = m.noise(v, 7 * scale, 6, 0.55, 0.4)
    w = m.noise(v, 5.0 * scale, 8, 0.58, 1.1)
    big = m.remap(m.f("ABSOLUTE", m.f("SUBTRACT", w, 0.5)), 0.0, 0.030, 1.0, 0.0)
    w2 = m.noise(v, 17 * scale, 8, 0.6, 1.6)
    fine = m.remap(m.f("ABSOLUTE", m.f("SUBTRACT", w2, 0.5)), 0.0, 0.016, 1.0, 0.0)
    gate = m.remap(m.noise(v, 3.0 * scale, 3), 0.42, 0.62)
    vm = m.f("ADD", m.f("MULTIPLY", big, m.f("ADD", 0.25, m.f("MULTIPLY", gate, 0.6))), m.f("MULTIPLY", fine, m.f("MULTIPLY", gate, 0.32)), True)
    col = m.mix(vm, m.mix(cloud, _mul(b, 0.80), _mul(b, 1.03)), q)
    r = m.f("ADD", rough - 0.03, m.f("MULTIPLY", m.noise(v, 60, 4), 0.09))
    return m.done(m.bsdf(col, r, m.bump(cloud, 0.00004, 0.4), Subsurface_Weight=0.08, Subsurface_Scale=0.004))


def travertine(name, base="#d8c9b2", rough=0.62, scale=1.0):
    """Filled-and-honed travertine: soft beds of colour across Z, open pits stretched along the beds."""
    m, b = Mat(name), _c(base)
    bed = m.coord((3.0 * scale, 3.0 * scale, 34.0 * scale))
    beds = m.noise(bed, 1.0, 6, 0.62, 0.5)
    tone = m.noise(m.coord(), 11 * scale, 4)
    pv = m.coord((70 * scale, 70 * scale, 210 * scale))
    pit = m.noise(pv, 1.0, 4, 0.62)
    where = m.remap(beds, 0.40, 0.62)
    pits = m.f("MULTIPLY", m.remap(pit, 0.62, 0.69), where)
    grain = m.noise(m.coord(), 1500 * scale, 4)
    col = m.ramp(beds, [(0.25, _mul(b, 0.62)), (0.45, _mul(b, 0.88)), (0.62, _mul(b, 1.02)), (0.8, _mul(b, 0.80))])
    col = m.mix(m.f("MULTIPLY", tone, 0.30), col, _mul(b, 1.10))
    col = m.mix(m.f("MULTIPLY", pits, 0.75), col, _mul(b, 0.22))
    h = m.f("SUBTRACT", m.f("MULTIPLY", grain, 0.05), pits)
    return m.done(m.bsdf(col, m.f("ADD", rough, m.f("MULTIPLY", grain, 0.12)), m.bump(h, 0.0016, 0.9), Specular_IOR_Level=0.28))


def stone(name, base="#8b857c", rough=0.78, scale=1.0, speck=0.5):
    """Sandstone, limestone, river pebbles, slate: mineral specks, soft beds, a dry tooth."""
    m, b = Mat(name), _c(base)
    v = m.coord()
    rnd = m.random()
    big = m.noise(v, 14 * scale, 6, 0.6, 0.4)
    sp = m.noise(v, 900 * scale, 3, 0.7)
    col = m.mix(big, _mul(b, 0.66), _mul(b, 1.18))
    col = m.mix(m.f("MULTIPLY", m.remap(sp, 0.60, 0.70), speck), col, _mul(b, 1.7))
    col = m.mix(m.f("MULTIPLY", m.remap(sp, 0.40, 0.30), speck), col, _mul(b, 0.35))
    col = m.hsv(col, m.f("ADD", 0.488, m.f("MULTIPLY", rnd, 0.024)), 0.9, m.f("ADD", 0.72, m.f("MULTIPLY", rnd, 0.5)))
    h = m.f("ADD", m.noise(v, 130 * scale, 8, 0.62), m.f("MULTIPLY", sp, 0.22))
    return m.done(m.bsdf(col, m.f("ADD", rough - 0.06, m.f("MULTIPLY", big, 0.14)), m.bump(h, 0.0011, 0.75), Specular_IOR_Level=0.22))


def painted(name, base="#a92f1c", under="#c99a62", wear=1.0, rough=0.5):
    """Brushed paint on wood: strokes along the grain, a tone that drifts, corners rubbed down to bare wood. For toys,
    offcuts, frames, furniture. wear 0 is new, 2 is an old toy."""
    m, b, u = Mat(name), _c(base), _c(under)
    v = m.coord()
    stroke = m.noise(m.coord((90, 90, 7)), 9, 4, 0.6)
    bev, geo, dot = m.n("Bevel", samples=6), m.n("NewGeometry"), m.n("VectorMath", operation="DOT_PRODUCT")
    bev.inputs["Radius"].default_value = 0.0022
    m.L.new(bev.outputs[0], dot.inputs[0])
    m.L.new(geo.outputs["Normal"], dot.inputs[1])
    edge = m.remap(dot.outputs["Value"], 0.995, 0.86)
    chip = m.remap(m.noise(v, 190, 5, 0.7), 0.60 - 0.12 * wear, 0.66 - 0.12 * wear)
    bare = m.f("MAXIMUM", m.f("MULTIPLY", edge, chip), m.f("MULTIPLY", m.remap(m.noise(v, 60, 6, 0.75), 0.735, 0.75), min(1.0, wear)))
    col = m.mix(m.noise(v, 14, 4), _mul(b, 0.80), tuple(min(1, x * 1.12) for x in b))
    grain = m.mix(m.noise(m.coord((60, 60, 4)), 6, 5, 0.6), _mul(u, 0.65), _mul(u, 1.1))
    h = m.f("SUBTRACT", m.f("MULTIPLY", stroke, 0.5), m.f("MULTIPLY", bare, 0.9))
    return m.done(m.bsdf(m.mix(bare, col, grain), m.f("ADD", rough, m.f("MULTIPLY", bare, 0.25)), m.bump(h, 0.00025, 0.8), Specular_IOR_Level=0.4))


def plaster(name, base="#d9cfc1", rough=0.88, trowel=0.6):
    """Hand-trowelled lime plaster or microcement: broad overlapping strokes, chalky tone drift, a few pin holes."""
    m, b = Mat(name), _c(base)
    v = m.coord()
    st = m.noise(m.coord((5.0, 5.0, 9.0), rot=(0.2, 0.35, 0.5)), 1.0, 5, 0.55, 1.4)
    st2 = m.noise(m.coord((26, 26, 11), rot=(0.1, -0.5, 0.2)), 1.0, 4, 0.6, 0.8)
    fine = m.noise(v, 900, 5, 0.6)
    pin = m.remap(m.noise(v, 420, 2), 0.735, 0.775)
    col = m.mix(st, _mul(b, 0.86), _mul(b, 1.05))
    col = m.mix(m.f("MULTIPLY", st2, 0.16), col, _mul(b, 0.80))
    h = m.f("SUBTRACT", m.f("ADD", m.f("MULTIPLY", st, 1.0), m.f("ADD", m.f("MULTIPLY", st2, 0.35), m.f("MULTIPLY", fine, 0.05))), m.f("MULTIPLY", pin, 0.25))
    return m.done(m.bsdf(col, m.f("ADD", rough - 0.05, m.f("MULTIPLY", st2, 0.1)), m.bump(h, 0.0016, trowel), Specular_IOR_Level=0.2))


def concrete(name, base="#8d8b87", rough=0.82, wet=0.0):
    """Cast concrete: cloudy tone, air holes, fine sand. wet 0-1 darkens it and lays a film in the low places."""
    m, b = Mat(name), _c(base)
    v = m.coord()
    cloud = m.noise(v, 5, 7, 0.6, 0.5)
    sand = m.noise(v, 1100, 3, 0.7)
    hole = m.remap(m.voronoi(v, 75), 0.0, 0.17, 1.0, 0.0)
    hole = m.f("MULTIPLY", hole, m.remap(m.noise(v, 24, 2), 0.52, 0.60))
    col = m.mix(cloud, _mul(b, 0.68), _mul(b, 1.12))
    col = m.mix(m.f("MULTIPLY", sand, 0.25), col, _mul(b, 0.6))
    col = m.mix(m.f("MULTIPLY", hole, 0.7), col, _mul(b, 0.25))
    h = m.f("SUBTRACT", m.f("ADD", m.f("MULTIPLY", cloud, 0.9), m.f("MULTIPLY", sand, 0.12)), hole)
    r = m.f("ADD", rough - 0.05, m.f("MULTIPLY", cloud, 0.12))
    k = dict(Specular_IOR_Level=0.3)
    if wet:
        film = m.f("MULTIPLY", m.remap(m.noise(v, 3.2, 4, 0.55, 0.4), 0.55, 0.40), wet)
        col = m.mix(m.f("MULTIPLY", wet, 0.45), col, _mul(b, 0.28))
        r = m.f("SUBTRACT", r, m.f("MULTIPLY", film, 0.78), True)
        k = dict(Specular_IOR_Level=0.5)
        h = m.f("MULTIPLY", h, m.f("SUBTRACT", 1.0, m.f("MULTIPLY", film, 0.94)))
    return m.done(m.bsdf(col, r, m.bump(h, 0.0022, 0.7), **k))


def asphalt(name, wet=0.0, base="#3a3a3b"):
    """Road surface: 6-10 mm stones in dark binder, worn paler on top. wet: puddles with mirror-flat water."""
    m, b = Mat(name), _c(base)
    v = m.coord()
    # stones of three sizes with flat, slightly tilted tops, sunk to different depths in the binder. Rounded cells
    # (a plain F1 bump) read as hammered metal the moment the road is wet.
    j = m.n("VectorMath", operation="ADD")
    k = m.n("VectorMath", operation="SCALE")
    nn = m.n("TexNoise")
    nn.inputs["Scale"].default_value = 300
    m.L.new(v, nn.inputs["Vector"])
    m.L.new(nn.outputs["Color"], k.inputs[0])
    k.inputs["Scale"].default_value = 0.0045
    m.L.new(v, j.inputs[0])
    m.L.new(k.outputs[0], j.inputs[1])
    w = j.outputs[0]
    top, tone, h = 0.0, 0.0, 0.0
    for sc, amp in ((105, 1.0), (230, 0.62), (520, 0.34)):
        c = m.xyz(m.voronoi(w, sc, "F1", "Color"))
        up = m.remap(c[0], 0.35, 0.60)  # only some cells of each size are stones that reach the surface
        t = m.f("MULTIPLY", m.remap(m.voronoi(w, sc, "DISTANCE_TO_EDGE"), 0.02, 0.16), up)
        sink = m.f("MULTIPLY", t, m.f("MULTIPLY", amp, m.f("ADD", 0.55, m.f("MULTIPLY", c[1], 0.45))))
        gt = m.f("GREATER_THAN", sink, h)
        tone = m.f("ADD", m.f("MULTIPLY", tone, m.f("SUBTRACT", 1.0, gt)), m.f("MULTIPLY", c[2], gt))
        h = m.f("MAXIMUM", h, sink)
        top = m.f("MAXIMUM", top, t)
    big = m.noise(v, 2.2, 6, 0.55, 0.3)
    mid = m.noise(v, 14, 4)
    col = m.mix(top, _mul(b, 0.30), m.mix(tone, _mul(b, 0.55), _mul(b, 1.9)))
    col = m.mix(m.f("MULTIPLY", big, 0.35), col, _mul(b, 0.55))
    h = m.f("ADD", h, m.f("ADD", m.f("MULTIPLY", m.noise(v, 1700, 4, 0.65), 0.30), m.f("MULTIPLY", mid, 0.5)))
    r = m.f("ADD", 0.80, m.f("MULTIPLY", m.noise(v, 900, 2), 0.15))
    if wet:
        lvl = m.f("ADD", big, m.f("MULTIPLY", m.f("SUBTRACT", mid, 0.5), 0.10))
        pud = m.f("MULTIPLY", m.remap(lvl, 0.545, 0.485), wet)
        col = m.mix(m.f("MULTIPLY", wet, 0.70), col, _mul(b, 0.13))
        damp = m.f("SUBTRACT", 0.72, m.f("MULTIPLY", wet, m.f("ADD", 0.22, m.f("MULTIPLY", m.noise(v, 420, 3), 0.25))))
        r = m.f("ADD", m.f("MULTIPLY", damp, m.f("SUBTRACT", 1.0, pud)), m.f("MULTIPLY", pud, 0.015))
        h = m.f("MULTIPLY", h, m.f("SUBTRACT", 1.0, m.f("MULTIPLY", pud, 0.995)))
    return m.done(m.bsdf(col, r, m.bump(h, 0.0030, 0.8), Specular_IOR_Level=0.5))


def wet_road(name, wet=0.9, base="#3d3c3b"):
    """The surface for sets.road, whose relief is real: stones a little paler than the binder, a water film on top."""
    m, b = Mat(name), _c(base)
    v = m.coord()
    c = m.xyz(m.voronoi(v, 120, "F1", "Color"))
    col = m.mix(c[0], _mul(b, 0.35), _mul(b, 2.4))
    col = m.mix(m.f("MULTIPLY", m.remap(c[1], 0.70, 0.76), 0.6), col, _c("#7d6a55"))  # one stone in four is a warm one
    col = m.mix(m.f("MULTIPLY", m.noise(v, 900, 4), 0.6), col, _mul(b, 0.5))
    col = m.mix(m.f("MULTIPLY", wet, 0.50), col, _mul(b, 0.12))
    r = m.f("ADD", 0.80 - 0.52 * wet, m.f("MULTIPLY", m.noise(v, 260, 4), 0.22))
    return m.done(m.bsdf(col, r, m.bump(m.noise(v, 2200, 4, 0.65), 0.00025, 0.6), Specular_IOR_Level=0.5))


def sand(name, base="#cdb089", grain=2600):
    """Beach or desert sand for close and middle distance; the ripples belong in the geometry, not here."""
    m, b = Mat(name), _c(base)
    v = m.coord()
    c = m.xyz(m.voronoi(v, grain, "F1", "Color"))
    col = m.mix(c[0], _mul(b, 0.55), _mul(b, 1.25))
    col = m.mix(m.remap(c[1], 0.93, 0.95), col, _mul(b, 0.16))
    col = m.mix(m.f("MULTIPLY", m.noise(v, 4, 5), 0.5), col, _mul(b, 0.82))
    h = m.f("ADD", m.voronoi(v, grain), m.f("MULTIPLY", m.noise(v, 60, 5), 2.0))
    return m.done(m.bsdf(col, 0.92, m.bump(h, 0.0006, 0.8), Specular_IOR_Level=0.18))


# ------------------------------------------------------------------------------------------------ wood, cloth, paper


def wood(name, base="#a87b4f", dark=0.42, along="X", rough=0.46, coat=0.0, heart=(0.0, 0.11, -0.06)):
    """Solid wood cut from a real log: growth rings round an axis (`heart`, metres off the board's centre), so the
    long face shows cathedrals, the end shows arcs, and both agree. Pores and fibres run along the board."""
    m, b = Mat(name), _c(base)
    rnd = m.random()
    ax = "XYZ".index(along)
    v = m.coord(loc=tuple(heart))
    n = m.n("VectorMath", operation="ADD")
    shift = m.n("CombineXYZ")
    for i in range(3):
        m.set(shift.inputs[i], m.f("MULTIPLY", m.f("SUBTRACT", m.f("FRACT", m.f("MULTIPLY", rnd, 7.0 + 5.3 * i)), 0.5), 0.9 if i == ax else 0.05))
    m.L.new(v, n.inputs[0])
    m.L.new(shift.outputs[0], n.inputs[1])
    v = n.outputs[0]

    def st(s_along, s_cross):
        q = m.n("Mapping")
        q.inputs["Scale"].default_value = tuple(s_along if i == ax else s_cross for i in range(3))
        m.L.new(v, q.inputs[0])
        return q.outputs[0]

    p = m.xyz(v)
    a, c = [p[i] for i in range(3) if i != ax]
    bend = m.f("MULTIPLY", m.f("SUBTRACT", m.noise(st(1.6, 5.0), 1.0, 3, 0.5), 0.5), 0.060)
    wob = m.f("MULTIPLY", m.f("SUBTRACT", m.noise(st(5.0, 34.0), 1.0, 3, 0.5), 0.5), 0.006)
    rad = m.f("SQRT", m.f("ADD", m.f("MULTIPLY", a, a), m.f("MULTIPLY", c, c)))
    years = m.f("MULTIPLY", m.f("SUBTRACT", m.noise(m.coord_from(m.f("MULTIPLY", m.f("ADD", rad, bend), 70.0)), 1.0, 2), 0.5), 2.6)  # wet years and dry years
    ring = m.f("FRACT", m.f("ADD", m.f("MULTIPLY", m.f("ADD", rad, m.f("ADD", bend, wob)), 210.0), years))
    late = m.f("MULTIPLY", m.remap(ring, 0.25, 0.93), m.remap(ring, 1.0, 0.95))
    fib = m.noise(st(26.0, 1500.0), 1.0, 4, 0.6)
    pore = m.f("MULTIPLY", m.remap(m.noise(st(55.0, 2100.0), 1.0, 2, 0.5), 0.64, 0.70), m.f("ADD", 0.35, m.f("MULTIPLY", late, 0.65)))
    drift = m.noise(st(2.2, 9.0), 1.0, 3)
    col = m.mix(m.f("MULTIPLY", late, m.f("ADD", 0.30, m.f("MULTIPLY", m.noise(st(3.0, 60.0), 1.0, 3), 0.65))), _mul(b, 1.10), _mul(b, dark + 0.14))
    col = m.mix(m.f("MULTIPLY", fib, 0.42), col, _mul(b, 0.62))
    col = m.mix(m.f("MULTIPLY", drift, 0.35), col, _mul(b, 0.80))
    col = m.mix(m.f("MULTIPLY", pore, 0.80), col, _mul(b, 0.20))
    col = m.hsv(col, m.f("ADD", 0.494, m.f("MULTIPLY", rnd, 0.012)), 1.0, m.f("ADD", 0.84, m.f("MULTIPLY", rnd, 0.32)))
    h = m.f("SUBTRACT", m.f("MULTIPLY", fib, 0.35), pore)
    r = m.f("ADD", rough - 0.06, m.f("ADD", m.f("MULTIPLY", fib, 0.10), m.f("MULTIPLY", m.noise(v, 19, 4, 0.5, 0.6), 0.10)))
    return m.done(m.bsdf(col, r, m.bump(h, 0.00022, 0.8), Specular_IOR_Level=0.38, Coat_Weight=coat, Coat_Roughness=0.12))


def weave(name, base="#cfc4b2", threads=900, rough=0.95, slub=0.5, sheen=0.25, rest=None):
    """Linen, cotton or canvas on UVs in metres (kit.sets.cloth makes them): over-and-under threads, slubs, fuzz.
    threads per metre: fine cotton 2500, linen 1200-1600, canvas 700, denim 1100. rest: for clothes on a body (kit.wear, skinned.Body): name of the attribute with the places at rest ("rest"), used instead of UVs."""
    m, b = Mat(name), _c(base)
    if rest:
        q, uv_ = m.n("Attribute"), m.n("CombineXYZ")
        q.attribute_name = rest
        x_ = m.xyz(q.outputs["Vector"])
        m.set(uv_.inputs[0], m.f("ADD", m.f("MULTIPLY", x_[0], 0.6), m.f("MULTIPLY", x_[1], 0.8)))
        m.set(uv_.inputs[1], x_[2])
        uv = uv_.outputs[0]
    else:
        uv = m.n("UVMap").outputs[0]
    warp = m.n("VectorMath", operation="ADD")
    jit = m.n("VectorMath", operation="SCALE")
    nn = m.n("TexNoise")
    m.L.new(uv, nn.inputs["Vector"])
    nn.inputs["Scale"].default_value = threads * 0.10
    m.L.new(nn.outputs["Color"], jit.inputs[0])
    jit.inputs["Scale"].default_value = 0.55 / threads
    m.L.new(uv, warp.inputs[0])
    m.L.new(jit.outputs[0], warp.inputs[1])
    p = m.xyz(warp.outputs[0])
    u, w = m.f("MULTIPLY", p[0], threads * math.pi), m.f("MULTIPLY", p[1], threads * math.pi)
    su, sw = m.f("ABSOLUTE", m.f("SINE", u)), m.f("ABSOLUTE", m.f("SINE", w))
    iu = m.f("FLOOR", m.f("MULTIPLY", p[0], threads))
    iw = m.f("FLOOR", m.f("MULTIPLY", p[1], threads))
    over = m.f("MODULO", m.f("ABSOLUTE", m.f("ADD", iu, iw)), 2.0)
    ha = m.f("MULTIPLY", su, m.f("ADD", 0.55, m.f("MULTIPLY", over, m.f("MULTIPLY", sw, 0.45))))
    hb = m.f("MULTIPLY", sw, m.f("ADD", 0.55, m.f("MULTIPLY", m.f("SUBTRACT", 1.0, over), m.f("MULTIPLY", su, 0.45))))
    h = m.f("MAXIMUM", ha, hb)
    cu, cw = m.n("CombineXYZ"), m.n("CombineXYZ")
    m.set(cu.inputs[0], m.f("MULTIPLY", iu, 0.37))
    m.set(cu.inputs[1], m.f("MULTIPLY", p[1], 24.0))
    m.set(cw.inputs[0], m.f("MULTIPLY", p[0], 24.0))
    m.set(cw.inputs[1], m.f("MULTIPLY", iw, 0.37))
    tone = m.f("ADD", m.f("MULTIPLY", m.noise(cu.outputs[0], 1.0, 2), 0.5), m.f("MULTIPLY", m.noise(cw.outputs[0], 1.0, 2), 0.5))
    col = m.mix(m.remap(tone, 0.32, 0.68), _mul(b, 1.0 - 0.36 * slub), _mul(b, 1.0 + 0.16 * slub))
    col = m.mix(m.remap(h, 0.75, 0.25), col, _mul(b, 0.40))
    s = m.bsdf(col, rough, m.bump(m.f("ADD", h, m.f("MULTIPLY", tone, slub)), 0.55 / threads, 0.85), Specular_IOR_Level=0.12, Sheen_Weight=sheen, Sheen_Roughness=0.45)
    return m.done(m.thin(s, _mul(b, 1.0), 0.14))


def paper(name, base="#efeae0", rough=0.86, through=0.12):
    """Label stock, a carton, a book page: fibre tooth, a little light through."""
    m, b = Mat(name), _c(base)
    v = m.coord()
    fib = m.noise(v, 2400, 5, 0.65)
    col = m.mix(m.noise(v, 16, 4), _mul(b, 0.95), _mul(b, 1.02))
    s = m.bsdf(col, rough, m.bump(fib, 0.00005, 0.7), Specular_IOR_Level=0.25)
    return m.done(m.thin(s, b, through) if through else s)


def ink(name, base="#2a2c1c", rough=0.6):
    """Printed ink, not a decal: a little thinner in places, tiny pinholes, a tone that drifts across a word."""
    m, b = Mat(name), _c(base)
    v = m.coord()
    col = m.mix(m.noise(v, 700, 4, 0.7), _mul(b, 0.85), tuple(min(1, x * 1.18 + 0.004) for x in b))
    lay = m.remap(m.noise(v, 9000, 2, 0.6), 0.24, 0.36, 0.45, 1.0)
    return m.done(m.bsdf(col, rough, Alpha=m.f("MULTIPLY", lay, 0.96), Specular_IOR_Level=0.35))


def leather(name, base="#5b3a26", rough=0.46, grain=1.0, creases=None):
    """Full-grain leather: pebbled cells of uneven size, darker creases, handled sheen on the high spots."""
    m, b = Mat(name), _c(base)
    v = m.coord()
    q = m.n("VectorMath", operation="ADD")
    j = m.n("VectorMath", operation="SCALE")
    nn = m.n("TexNoise")
    nn.inputs["Scale"].default_value = 260 * grain
    m.L.new(v, nn.inputs["Vector"])
    m.L.new(nn.outputs["Color"], j.inputs[0])
    j.inputs["Scale"].default_value = 0.0012 / grain
    m.L.new(v, q.inputs[0])
    m.L.new(j.outputs[0], q.inputs[1])
    big = m.noise(v, 18, 5, 0.55, 0.5)
    # a hide is not one pattern: tight on the back, open and flatter towards the belly
    open_ = m.remap(m.noise(v, 9, 3, 0.5), 0.38, 0.62)
    c1 = m.remap(m.voronoi(q.outputs[0], 1050 * grain, "DISTANCE_TO_EDGE"), 0.0, 0.20)
    c2 = m.remap(m.voronoi(q.outputs[0], 620 * grain, "DISTANCE_TO_EDGE"), 0.0, 0.16)
    cell = m.f("ADD", m.f("MULTIPLY", c1, m.f("SUBTRACT", 1.0, open_)), m.f("MULTIPLY", c2, open_))
    col = m.mix(cell, _mul(b, 0.62), m.mix(big, _mul(b, 0.74), _mul(b, 1.20)))
    h = m.f("ADD", cell, m.f("MULTIPLY", big, 0.8))
    if creases:  # wear across a strap: fine folds at right angles to its length ("X" or "Y")
        q2 = m.noise(m.coord((30, 420, 30) if creases == "Y" else (420, 30, 30)), 1.0, 4, 0.6)
        fold = m.f("MULTIPLY", m.remap(q2, 0.60, 0.68), m.remap(m.noise(v, 55, 2), 0.45, 0.6))
        h = m.f("SUBTRACT", h, m.f("MULTIPLY", fold, 1.6))
        col = m.mix(m.f("MULTIPLY", fold, 0.5), col, _mul(b, 0.45))
    r = m.f("SUBTRACT", rough + 0.16, m.f("MULTIPLY", cell, 0.16))
    return m.done(m.bsdf(col, r, m.bump(h, 0.00022, 0.75), Specular_IOR_Level=0.45))


def skin(name, tone="#c08a6c", rough=0.46, tint=None, rest="rest", pores=1.0, through=0.12):
    """Bare human skin from about a metre away and further: three faint hues in patches of different size, light that goes in a little, sheen that differs by region, a net of fine creases. Nearer than that: experts/character/skin.md.
    tone: the skin in even daylight ("#e0b496" pale, "#c08a6c" middle, "#8a5a3f" brown, "#4e3225" dark). tint: a colour attribute that is laid over it (1 = leave as it is; redder at ears, nose, knuckles, elbows, knees). rest: the attribute with the places at rest."""
    m, b = Mat(name), _c(tone)
    q = m.n("Attribute")
    q.attribute_name = rest
    v = q.outputs["Vector"]
    warm = m.mix(m.remap(m.noise(v, 9, 3), 0.35, 0.65), (*(np.array(b[:3]) * (1.07, 0.95, 0.90)), 1.0), (*(np.array(b[:3]) * (0.95, 1.02, 1.05)), 1.0))
    col = m.mix(m.remap(m.noise(v, 42, 4), 0.42, 0.72), warm, (*(np.array(b[:3]) * (0.86, 0.76, 0.72)), 1.0))
    if tint:
        a, x = m.n("Attribute"), m.n("Mix", data_type="RGBA", blend_type="MULTIPLY")
        a.attribute_name = tint
        x.inputs["Factor"].default_value = 1
        m.L.new(col, x.inputs[6])
        m.L.new(a.outputs["Color"], x.inputs[7])
        col = x.outputs[2]
    h = m.f("ADD", m.noise(v, 900, 2), m.f("MULTIPLY", m.noise(v, 260, 3), 0.8))
    sheen = m.f("ADD", rough - 0.09, m.f("MULTIPLY", m.noise(v, 14, 3), 0.18))
    s = m.bsdf(col, sheen, m.bump(h, 0.00007 * pores, 0.6), Subsurface_Weight=through, Subsurface_Scale=0.0035, Specular_IOR_Level=0.42)
    return m.done(s)


def hide(name, base="#746a60", size=0.05, deep=0.006, dust=0.5, dust_tone="#96806a", wet=0.0, rough=0.72, tint=None, rest=None, squash=(0.6, 0.6, 1.8), dark=0.3):
    """Thick bare hide (elephant, rhino, hippo, tortoise, an old hand at a small size): long wrinkles that wander and end (lines, never cells), two finer nets of small plates between them, each broken and uneven, dust that lies on the plates and not in the creases.
    size: a middle-sized plate in metres; deep: the deepest crease in metres; squash: how plates and wrinkles are drawn out on this animal (they lie across the way the skin is pulled). dark: how much light a crease loses; past .4 it is dried mud.
    Measure a plate on a close photo before you set size: an elephant's are one to two centimetres (size .02), not five. wet 0 to 1: dark, smooth, glossy.
    tint: name of a colour attribute (skinned.Body gives "tint") instead of base; rest: name of the attribute with the places at rest ("rest"): without it the creases swim over a moving body.
    An even net of cells reads as a football or a dry lake: that is why each net is faded by its own patches, and why the big folds belong into the mesh (flesh.folds)."""
    m, b = Mat(name), _c(base)
    if rest:
        q = m.n("Attribute")
        q.attribute_name = rest
        v = q.outputs["Vector"]
    else:
        v = m.coord()
    # bend space first, so that no crease runs straight
    w = m.n("VectorMath", operation="ADD")
    k = m.n("VectorMath", operation="SCALE")
    nn = m.n("TexNoise")
    nn.inputs["Scale"].default_value, nn.inputs["Detail"].default_value = 0.45 / size, 4
    m.L.new(v, nn.inputs["Vector"])
    half = m.n("VectorMath", operation="SUBTRACT")
    m.L.new(nn.outputs["Color"], half.inputs[0])
    half.inputs[1].default_value = (0.5, 0.5, 0.5)
    m.L.new(half.outputs[0], k.inputs[0])
    k.inputs["Scale"].default_value = size * 1.7
    m.L.new(v, w.inputs[0])
    m.L.new(k.outputs[0], w.inputs[1])
    w = w.outputs[0]
    mp = m.n("Mapping")
    m.L.new(w, mp.inputs["Vector"])
    mp.inputs["Scale"].default_value = squash
    long_ = mp.outputs[0]
    net = lambda at, s, wide: m.remap(m.voronoi(at, 1 / s, "DISTANCE_TO_EDGE"), 0.0, wide, 1.0, 0.0)        # 1 in the crease
    patch = lambda s, lo, hi: m.remap(m.noise(v, 1 / s, 3, 0.6), lo, hi)
    far = m.n("Mapping")
    m.L.new(long_, far.inputs["Vector"])
    far.inputs["Scale"].default_value = (0.55, 0.55, 1.3)
    line = lambda s, wide: m.remap(m.f("ABSOLUTE", m.f("SUBTRACT", m.noise(far.outputs[0], 1 / s, 3, 0.5), 0.5)), 0.0, wide, 1.0, 0.0)      # where a noise passes its middle: a wrinkle that wanders, forks and ends
    c1 = m.f("MULTIPLY", m.f("MAXIMUM", line(size * 7, 0.016), m.f("MULTIPLY", line(size * 3.2, 0.028), 0.7)), patch(size * 14, 0.36, 0.58))
    c2 = m.f("MULTIPLY", net(long_, size * 0.75, 0.10), m.remap(m.noise(v, 1 / (size * 5), 3, 0.6), 0.32, 0.62, 0.25, 1.0))
    c3 = m.f("MULTIPLY", net(w, size * 0.22, 0.16), patch(size * 3, 0.35, 0.65))
    crease = m.f("MAXIMUM", c1, m.f("MULTIPLY", c2, 0.7))
    col = b
    if tint:
        t = m.n("Attribute")
        t.attribute_name = tint
        col = t.outputs["Color"]
    big, mid = m.noise(v, 0.11 / size, 5, 0.6), m.noise(v, 1.1 / size, 4, 0.6)
    col = m.hsv(col, 0.5, 1.0, m.remap(m.f("ADD", big, m.f("MULTIPLY", mid, 0.4)), 0.45, 0.95, 0.72, 1.22))
    lies = m.f("MULTIPLY", m.f("MULTIPLY", m.f("SUBTRACT", 1.0, crease), m.remap(m.noise(v, 0.16 / size, 5, 0.65, 0.5), 0.42, 0.66)), dust * (1 - wet))
    col = m.mix(lies, col, _c(dust_tone))
    col = m.hsv(col, 0.5, 1.0, m.remap(crease, 0, 1, 1.0, 1.0 - dark))                                          # little light comes out of a crease
    if wet:
        col = m.hsv(col, 0.5, 1.0 + 0.15 * wet, 1 - 0.45 * wet)
    h = m.f("SUBTRACT", m.f("MULTIPLY", m.noise(v, 5 / size, 3), 0.10), m.f("ADD", m.f("ADD", c1, m.f("MULTIPLY", c2, 0.55)), m.f("MULTIPLY", c3, 0.16)))
    r = m.f("ADD", m.remap(mid, 0.3, 0.7, rough - 0.10, rough + 0.10), -0.42 * wet)
    return m.done(m.bsdf(col, r, m.bump(h, deep, 0.9), Specular_IOR_Level=0.35 + 0.15 * wet, Coat_Weight=0.5 * wet, Coat_Roughness=0.12))


def iris(name="Iris", ring="#0e0704", colour="#3a2414", inner="#5a3a1e", white="#8d7468", pupil=0.36, vein=0.4):
    """The inside of an eye for kit/eyes.ball (its `polar` as the attribute "eye": 1 at the rim of the iris): deep pupil, a paler ring round it, fibres, a dark outer ring, then the white, which is never white: greyish pink, darker towards the corners.
    pupil: share of the iris (.25 in sun, .5 in the dark). Returns the material and the pupil's node: key `node.outputs[0].default_value`, a pupil is never of one size."""
    m = Mat(name)
    at = m.n("Attribute")
    at.attribute_name = "eye"
    xyz = m.n("SeparateXYZ")
    m.L.new(at.outputs["Vector"], xyz.inputs[0])
    r = xyz.outputs[0]
    size = m.n("Value")
    size.outputs[0].default_value = pupil
    way = m.n("CombineXYZ")
    m.L.new(m.f("MULTIPLY", r, 0.35), way.inputs[0])
    m.L.new(xyz.outputs[1], way.inputs[1])
    m.L.new(xyz.outputs[2], way.inputs[2])
    fibre = m.f("ADD", m.f("MULTIPLY", m.noise(way.outputs[0], 11, 4, 0.7), 0.7), m.f("MULTIPLY", m.noise(way.outputs[0], 34, 2), 0.3))
    k = m.f("DIVIDE", m.f("SUBTRACT", r, size.outputs[0]), m.f("SUBTRACT", 1.0, size.outputs[0]))                 # 0 at the pupil, 1 at the rim
    k = m.f("ADD", k, m.f("MULTIPLY", m.f("SUBTRACT", fibre, 0.5), 0.35))
    col = m.mix(m.remap(k, 0.10, 0.55), _c(inner), _c(colour))
    col = m.hsv(col, 0.5, 1.0, m.remap(fibre, 0.3, 0.7, 0.45, 1.6))
    col = m.mix(m.remap(k, 0.62, 0.98), col, _c(ring))
    vn = m.remap(m.voronoi(way.outputs[0], 3.2, "DISTANCE_TO_EDGE"), 0.0, 0.05, vein, 0.0)
    out = m.mix(vn, m.hsv(_c(white), 0.5, 1.0, m.remap(r, 1.0, 2.0, 1.05, 0.45)), _c("#6e2a20"))
    col = m.mix(m.remap(r, 0.97, 1.07), col, out)
    col = m.mix(m.remap(m.f("SUBTRACT", r, size.outputs[0]), -0.02, 0.02), _c("#010101"), col)
    return m.done(m.bsdf(col, 0.45, m.bump(fibre, 0.0002, 0.5), Specular_IOR_Level=0.0)), size


def cornea(name="Cornea"):
    """The wet clear outside of an eye, and the line of water on the lid: glass that lets light through to the iris without making a black shadow."""
    m = Mat(name)
    g, t, w = m.n("BsdfGlass"), m.n("BsdfTransparent"), m.n("LightPath")
    g.inputs["IOR"].default_value, g.inputs["Roughness"].default_value = 1.376, 0.0
    x = m.n("MixShader")
    m.L.new(w.outputs["Is Shadow Ray"], x.inputs[0])
    m.L.new(g.outputs[0], x.inputs[1])
    m.L.new(t.outputs[0], x.inputs[2])
    return m.done(x.outputs[0])


# ------------------------------------------------------------------------------------------------ made and grown


def ceramic(name, base="#d9d2c4", rough=0.30, speck=0.6, coat=0.25, thrown=0.0, lip=None):
    """Stoneware: satin glaze, iron specks of several sizes, a wheel's faint rings round Z, glaze thinning.
    thrown 0-1: made by hand; finger rings that bend the reflections, clay showing warm through the thin glaze.
    lip: the height of the rim in object metres; glaze runs off it, so the edge breaks to warm clay."""
    m, b = Mat(name), _c(base)
    v = m.coord()
    sp = m.remap(m.voronoi(v, 330), 0.0, 0.13, 1.0, 0.0)
    sp = m.f("MULTIPLY", sp, m.remap(m.noise(v, 210, 1), 0.50, 0.62))
    sp2 = m.f("MULTIPLY", m.remap(m.voronoi(v, 900), 0.0, 0.15, 1.0, 0.0), m.remap(m.noise(v, 500, 1), 0.52, 0.64))
    s = m.f("MULTIPLY", m.f("MAXIMUM", sp, sp2), speck)
    big = m.noise(v, 20, 5, 0.55, 0.6)
    ring = m.noise(m.coord((3, 3, 330)), 1.0, 2)
    col = m.mix(big, _mul(b, 0.88), _mul(b, 1.05))
    col = m.mix(s, col, (0.10, 0.060, 0.035))
    h = m.f("ADD", m.f("MULTIPLY", ring, 0.5), m.f("MULTIPLY", big, 0.7))
    dist = 0.0004
    if thrown:
        z = m.xyz(v)[2]
        # a hand climbs unevenly: the rings crowd, spread and in places vanish. An even pitch reads as a printed stripe
        drift = m.f("ADD", z, m.f("MULTIPLY", m.f("SUBTRACT", m.noise(m.coord((6, 6, 38), loc=(3.1, 0.7, 0)), 1.0, 2), 0.5), 0.030))
        firm = m.remap(m.noise(m.coord((9, 9, 46), loc=(0, 5.0, 1.3)), 1.0, 2), 0.34, 0.66, 0.10, 1.25)
        turn = m.f("SINE", m.f("ADD", m.f("MULTIPLY", drift, 2 * math.pi / 0.0085), m.f("ADD", m.f("ARCTAN2", m.xyz(v)[1], m.xyz(v)[0]), m.f("MULTIPLY", big, 7.0))))
        turn = m.f("MULTIPLY", turn, firm)
        run = m.noise(m.coord((60, 60, 14)), 1.0, 4, 0.6)
        thin = m.f("MULTIPLY", m.remap(m.f("ADD", m.f("MULTIPLY", turn, 0.25), run), 0.45, 0.85), 0.55 * thrown)
        col = m.mix(thin, col, _mul((b[0], b[1] * 0.80, b[2] * 0.58), 0.72))
        if lip:
            edge = m.remap(m.f("ADD", z, m.f("MULTIPLY", m.f("SUBTRACT", m.noise(v, 90, 3), 0.5), 0.0035)), lip - 0.0030, lip - 0.0004)
            col = m.mix(m.f("MULTIPLY", edge, 0.80), col, _mul((b[0], b[1] * 0.62, b[2] * 0.36), 0.42))
        pin = m.f("MULTIPLY", m.remap(m.voronoi(v, 160), 0.0, 0.05, 1.0, 0.0), m.remap(m.noise(v, 90, 1), 0.55, 0.65))
        h = m.f("SUBTRACT", m.f("ADD", m.f("ADD", h, m.f("MULTIPLY", turn, 0.55 * thrown)), m.f("MULTIPLY", run, 0.8 * thrown)), pin)
        dist = 0.0007
    return m.done(m.bsdf(col, m.f("ADD", rough - 0.05, m.f("MULTIPLY", big, 0.13)), m.bump(h, dist, 0.5), Coat_Weight=coat, Coat_Roughness=0.12, Subsurface_Weight=0.04, Subsurface_Radius=(1, 0.8, 0.65), Subsurface_Scale=0.0008))


def porcelain(name, base="#f1eee8", uneven=1.0):
    """White gloss glaze that reads as fired ceramic: the coat alone mirrors, over a pale body with a little depth. uneven: the
    slow waviness of a hand-dipped piece. Light it with `light.rig_white_glaze`."""
    m, b = Mat(name), _c(base)
    v = m.coord()
    big, slow = m.noise(v, 26, 4, 0.55, 0.5), m.noise(v, 11, 2)
    ao = m.n("AmbientOcclusion", samples=8)
    ao.inputs["Distance"].default_value = 0.0028
    pool = m.remap(ao.outputs["AO"], 0.93, 0.50)  # glaze gathers in the grooves
    col = m.mix(big, _mul(b, 0.955), _mul(b, 1.02))
    col = m.mix(m.f("MULTIPLY", pool, 0.75), col, _mul((b[0], b[1] * 0.96, b[2] * 0.88), 0.74))
    h = m.f("ADD", m.f("MULTIPLY", slow, 2.2), big)
    return m.done(m.bsdf(col, m.f("ADD", 0.30, m.f("MULTIPLY", big, 0.12)), m.bump(h, 0.0008, 0.75 * uneven), Specular_IOR_Level=0.12, Coat_Weight=1.0, Coat_Roughness=0.03,
                         Subsurface_Weight=0.25, Subsurface_Radius=(1.5, 1.1, 0.7), Subsurface_Scale=0.001))


def leaf(name, base="#4d6b3f", rough=0.48, bloom=0.0, through=0.38):
    """A living leaf on UVs (u across, v along): midrib and side veins drive colour, relief and light through.
    bloom 0-1: the pale waxy film of eucalyptus or olive."""
    m, b = Mat(name), _c(base)
    rnd = m.random()
    p = m.xyz(m.n("UVMap").outputs[0])
    x = m.f("ABSOLUTE", m.f("SUBTRACT", p[0], 0.5))
    rib = m.remap(x, 0.0, 0.022, 1.0, 0.0)
    side = m.f("ABSOLUTE", m.f("SUBTRACT", m.f("FRACT", m.f("SUBTRACT", m.f("MULTIPLY", p[1], 9.0), m.f("MULTIPLY", x, 7.0))), 0.5))
    veins = m.f("MAXIMUM", rib, m.f("MULTIPLY", m.remap(side, 0.0, 0.07, 1.0, 0.0), 0.45))
    blot = m.noise(m.coord(), 60, 5)
    col = m.mix(blot, _mul(b, 0.76), _mul(b, 1.15))
    col = m.mix(m.f("MULTIPLY", veins, 0.40), col, _mul(b, 1.9))
    if bloom:
        col = m.mix(m.f("MULTIPLY", m.remap(blot, 0.25, 0.7), bloom), col, (0.36, 0.44, 0.40))
    col = m.hsv(col, m.f("ADD", 0.485, m.f("MULTIPLY", rnd, 0.03)), 1.0, m.f("ADD", 0.78, m.f("MULTIPLY", rnd, 0.42)))
    nrm = m.bump(veins, 0.0005, 0.6)
    s = m.bsdf(col, m.f("ADD", rough, m.f("MULTIPLY", blot, 0.14)), nrm, Specular_IOR_Level=0.36)
    return m.done(m.thin(s, m.hsv(col, 0.49, 1.15, 1.7), through, nrm))


def wax(name, base="#efe6d4", rough=0.42):
    """Candle, soap, cream: light enters and comes out softened."""
    m, b = Mat(name), _c(base)
    v = m.coord()
    h = m.noise(v, 45, 5, 0.5, 0.4)
    return m.done(m.bsdf(m.mix(h, _mul(b, 0.96), b), m.f("ADD", rough - 0.05, m.f("MULTIPLY", h, 0.12)), m.bump(h, 0.0007, 0.5), Subsurface_Weight=0.55, Subsurface_Radius=(1.0, 0.75, 0.5), Subsurface_Scale=0.006, Specular_IOR_Level=0.4))


def glow(name, k=2700, strength=20.0, rgb=None):
    """A lit filament, LED, screen or sign. Judge it with the exposure set for the scene, not alone."""
    m = Mat(name)
    e = m.n("Emission")
    e.inputs[0].default_value = (*(rgb or bm.kelvin(k)), 1)
    e.inputs[1].default_value = strength
    return m.done(e.outputs[0])


# ------------------------------------------------------------------------------------------------ the maker's hand


def lived_in(objs, wave=1.0, smudge=1.0, scuffs=1.0, edges=1.0, seam=None):
    """The last pass on ANY product, built here or imported from the client's file: what a factory, a hand and a shelf
    leave on it. Works on the Principled shader of every material the objects use (copied first, so the set keeps its
    own), on top of whatever is there.
    wave: walls are never flat; bends reflections by a hair. smudge: skin and handling, in the gloss only. scuffs:
    hairlines in a few places. edges: corners rubbed lighter and rougher. seam: 'X' or 'Y': a mould's parting line, in
    the plane through each object's origin across that axis. Values 0.3 (new, luxury) to 2 (used)."""
    done = {}
    for ob in objs:
        if ob.type != "MESH":
            continue
        for slot in ob.material_slots:
            src = slot.material
            if not src or not src.use_nodes or src.name.startswith(("Ink", "Lens cut", "Flame")):
                continue
            if src not in done:
                done[src] = _hand(src.copy(), wave, smudge, scuffs, edges, seam)
            slot.material = done[src]
    return objs


def _hand(mat, wave, smudge, scuffs, edges, seam):
    m = Mat.__new__(Mat)
    m.m, nt = mat, mat.node_tree
    m.N, m.L = nt.nodes, nt.links
    v = m.coord()
    big = m.noise(v, 42, 2, 0.4)
    grease = m.f("MULTIPLY", m.remap(m.noise(v, 34, 5, 0.6, 1.1), 0.47, 0.72), m.remap(m.noise(v, 420, 3, 0.6), 0.25, 0.7, 0.35, 1.0))
    lines = 0.0
    for rot, sc in (((0.3, 0.9, 0.5), 1.0), ((1.1, 0.2, 2.2), 1.4), ((0.7, 2.0, 1.2), 0.8)):
        h = m.noise(m.coord((26 * sc, 2600 * sc, 2600 * sc), rot=rot), 1.0, 1)
        lines = m.f("MAXIMUM", lines, m.remap(h, 0.80, 0.86))
    lines = m.f("MULTIPLY", lines, m.remap(m.noise(v, 30, 2), 0.52, 0.66))
    bev, geo, dot = m.n("Bevel", samples=4), m.n("NewGeometry"), m.n("VectorMath", operation="DOT_PRODUCT")
    bev.inputs["Radius"].default_value = 0.0007
    m.L.new(bev.outputs[0], dot.inputs[0])
    m.L.new(geo.outputs["Normal"], dot.inputs[1])
    worn = m.f("MULTIPLY", m.remap(dot.outputs["Value"], 0.99, 0.80), m.remap(m.noise(v, 260, 4, 0.7), 0.40, 0.62))
    hgt = m.f("ADD", m.f("MULTIPLY", big, wave), m.f("MULTIPLY", lines, -0.03 * scuffs))
    if seam:
        a = m.f("ABSOLUTE", m.xyz(v)["XY".index(seam)])
        hgt = m.f("ADD", hgt, m.f("MULTIPLY", m.remap(a, 0.00022, 0.00006), 0.30))
    for p in [n for n in m.N if n.type == "BSDF_PRINCIPLED"]:
        clear = p.inputs["Transmission Weight"].default_value > 0.5
        k = 0.25 if clear else 1.0
        ro = p.inputs["Roughness"]
        was = ro.links[0].from_socket if ro.is_linked else ro.default_value
        add = m.f("ADD", m.f("MULTIPLY", grease, 0.07 * smudge), m.f("ADD", m.f("MULTIPLY", lines, 0.10 * scuffs), m.f("MULTIPLY", worn, 0.14 * edges)))
        m.L.new(m.f("ADD", was, m.f("MULTIPLY", add, k), True), ro)
        nor = p.inputs["Normal"]
        old = nor.links[0].from_socket if nor.is_linked else None
        m.L.new(m.bump(hgt, 0.00022 * k, 1.0, old), nor)
        bc = p.inputs["Base Color"]
        if not clear and p.inputs["Metallic"].default_value < 0.5:
            col = bc.links[0].from_socket if bc.is_linked else tuple(bc.default_value)[:3]
            lift = m.n("Mix", data_type="RGBA", blend_type="SCREEN")
            m.set(lift.inputs[0], m.f("MULTIPLY", worn, 0.30 * edges))
            m.set(lift.inputs[6], col)
            m.set(lift.inputs[7], (0.35, 0.34, 0.32))
            m.L.new(lift.outputs[2], bc)
    return mat


# ------------------------------------------------------------------------------------------------ scans

def library(kind, aid):
    """The manifest of a CC0 asset already in the local library (fetch_asset.py get <id>), or None."""
    import json
    import os

    root = os.path.expanduser(os.environ.get("BLENDER_MASTER_LIBRARY", "~/.blender-master/library"))
    for src in ("polyhaven", "ambientcg"):
        p = os.path.join(root, kind, src, aid, "manifest.json")
        if os.path.exists(p):
            with open(p, encoding="utf8") as fh:
                return json.load(fh)
    return _station(kind, aid)


def _station(kind, aid):
    """The same asset from a render station's own store, when the job named it (`assets`): a manifest made from the
    files as they lie there. None anywhere else."""
    import json

    try:
        import house_scene
    except ImportError:
        return None
    for src in ("polyhaven", "ambientcg"):
        try:
            d = house_scene.asset(f"{src}:{aid}")
        except (FileNotFoundError, ValueError):
            continue
        man = {}
        try:
            man = json.loads((d.parent / "manifest.json").read_text(encoding="utf8"))
        except (OSError, ValueError):
            pass
        fs = sorted(p for p in d.rglob("*") if p.is_file())
        low = [(p, p.name.lower()) for p in fs]
        find = lambda ext, *keys: next((str(p) for k in keys for p, n in low if k in n and n.endswith(ext)), None)
        pic = (".jpg", ".jpeg", ".png", ".exr", ".tif")
        files = dict(color=find(pic, "_diff", "_color", "_col_", "albedo"), normal=find(pic, "nor_gl", "normalgl"), rough=find(pic, "_rough", "roughness"),
                     disp=find(pic, "_disp", "displacement"), ao=find(pic, "_ao", "ambientocclusion"), gltf=find((".gltf", ".glb"), ""), hdri=find((".hdr", ".exr"), ""))
        files = {k: v for k, v in files.items() if v}
        print("ASSET", f"{src}:{aid}", sorted(files), flush=True)
        return dict(man, id=f"{src}:{aid}", files=files)
    return None


def scan(name, aid, size=None, turn=0, tint=None, value=1.0, sat=1.0, bump=1.0, rough=0.0, relief=0.0, coat=0.0, offset=(0, 0, 0), each=False, fine=1.0, worn=0.0, fallback=None):
    """A scanned surface from the local library at its real size, box-projected in object metres. The first choice for
    wood, travertine, concrete, plaster and fabric seen close: a scan carries accidents that no formula has.
    size: metres one tile covers (default: from the manifest, else 1). turn: degrees round Z, to run the grain along X
    or Y. tint: hex the scan's average is pulled to, keeping its figure. rough: added to the scan's roughness.
    each: every object takes its own piece of the scan (floorboards, bricks, planks), never the same knot twice.
    fine: detail under the scan's own pixels (wood pores along the grain, grit in stone). A 2K scan over 1.3 m has half
    the pixels a table-top close-up needs, and the whole surface turns to mush; this puts the missing half back.
    worn: 0.5-1.5 for a table in use: scratches that cross, small nicks, rubbed patches in the gloss.
    fallback: a material to use when the asset is not in the library."""
    man = library("texture", aid)
    if not man:
        if fallback:
            return fallback
        raise FileNotFoundError(f"{aid} is not in the library: python fetch_asset.py get {aid}")
    fl = man["files"]
    get = lambda *ks: next((fl[k] for k in ks if k in fl), None)
    size = size or (man.get("dimensions_mm") or [1000])[0] / 1000
    m = Mat(name)
    co = m.n("Mapping")
    src = m.n("TexCoord").outputs["Object"]
    if each:
        a = m.n("VectorMath", operation="ADD")
        k = m.n("CombineXYZ")
        for i, q in enumerate((7.31, 13.7, 3.9)):
            m.set(k.inputs[i], m.f("MULTIPLY", m.random(), q))
        m.L.new(src, a.inputs[0])
        m.L.new(k.outputs[0], a.inputs[1])
        src = a.outputs[0]
    wood = any(k in aid.lower() for k in ("wood", "oak", "veneer", "walnut", "plank", "parquet", "bark"))
    if wood:  # a board is never sawn dead along its grain: lines wander and run out at the edge, or the edge looks extruded
        drift, a = m.n("TexNoise"), m.n("VectorMath", operation="ADD")
        drift.inputs["Scale"].default_value, drift.inputs["Detail"].default_value = 2.6, 2
        k = m.n("VectorMath", operation="MULTIPLY_ADD")
        m.L.new(src, drift.inputs["Vector"])
        m.L.new(drift.outputs["Color"], k.inputs[0])
        k.inputs[1].default_value, k.inputs[2].default_value = (0.012, 0.012, 0.070), (-0.006, -0.006, -0.035)
        m.L.new(src, a.inputs[0])
        m.L.new(k.outputs[0], a.inputs[1])
        src = a.outputs[0]
    m.L.new(src, co.inputs[0])
    co.inputs["Scale"].default_value = (1 / size,) * 3
    co.inputs["Rotation"].default_value = (0, 0, math.radians(turn))
    co.inputs["Location"].default_value = offset

    def tex(path, data):
        t = m.n("TexImage")
        t.image = bpy.data.images.load(path, check_existing=True)
        t.image.colorspace_settings.name = "Non-Color" if data else "sRGB"
        t.projection, t.projection_blend = "BOX", 0.12
        m.L.new(co.outputs[0], t.inputs[0])
        return t

    ct = tex(get("color", "diff"), False)
    col = m.hsv(ct.outputs[0], 0.5, sat, value)
    if tint:
        px = np.empty(len(ct.image.pixels), np.float32)
        ct.image.pixels.foreach_get(px)
        avg = px.reshape(-1, 4)[::97, :3].astype(float)
        avg = np.where(avg <= 0.04045, avg / 12.92, ((avg + 0.055) / 1.055) ** 2.4).mean(0)
        k = m.n("VectorMath", operation="MULTIPLY")
        m.L.new(col, k.inputs[0]) if hasattr(col, "links") else m.set(k.inputs[0], col)
        k.inputs[1].default_value = tuple(float(a / max(1e-3, b)) for a, b in zip(_c(tint), avg))
        col = k.outputs[0]
    r = get("rough")
    ro = m.f("ADD", tex(r, True).outputs[0], rough, True) if r else 0.6 + rough
    hgt = None
    if fine:
        def cut(*mm):  # a noise in the scan's own frame, its cells given in millimetres
            k = m.n("Mapping")
            k.inputs["Scale"].default_value = [size * 1000 / x for x in mm]
            m.L.new(co.outputs[0], k.inputs[0])
            return k.outputs[0]

        if wood:
            px = np.empty(len(ct.image.pixels), np.float32)
            ct.image.pixels.foreach_get(px)
            g = px.reshape(ct.image.size[1], ct.image.size[0], 4)[..., 1]
            b = max(1, g.shape[0] // 256)
            g = g[: g.shape[0] // b * b, : g.shape[1] // b * b].reshape(g.shape[0] // b, b, -1, b).mean((1, 3))
            along_x = np.abs(np.diff(g, axis=1)).mean() < np.abs(np.diff(g, axis=0)).mean()  # which way the scan's grain runs
            up = m.f("GREATER_THAN", m.f("ABSOLUTE", m.xyz(m.n("TexCoord").outputs["Normal"])[2]), 0.7)

            def run(thin, long):  # box projection turns the picture on level faces: its U is their Y
                level = cut(thin, long, thin) if along_x else cut(long, thin, thin)
                wall = cut(long, long, thin) if along_x else cut(thin, thin, long)
                k = m.n("Mix", data_type="VECTOR")
                m.L.new(up, k.inputs[0])
                m.L.new(wall, k.inputs[4])
                m.L.new(level, k.inputs[5])
                return k.outputs[1]

            fibre = m.noise(run(0.45, 14), 1.0, 3, 0.6)
            pore = m.f("MULTIPLY", m.remap(m.noise(run(0.40, 6.5), 1.0, 1), 0.63, 0.70), m.remap(m.noise(run(9, 60), 1.0, 2), 0.38, 0.60, 0.25, 1.0))
            dark = m.f("SUBTRACT", m.f("ADD", 0.86, m.f("MULTIPLY", fibre, 0.28 * fine)), m.f("MULTIPLY", pore, 0.34 * fine))
            hgt = m.f("SUBTRACT", m.f("MULTIPLY", fibre, 0.25), pore)
        else:
            grit = m.noise(cut(0.55, 0.55, 0.55), 1.0, 4, 0.7)
            pit = m.remap(m.voronoi(cut(2.6, 2.6, 2.6), 1.0), 0.16, 0.06)
            dark = m.f("SUBTRACT", m.f("ADD", 0.90, m.f("MULTIPLY", grit, 0.20 * fine)), m.f("MULTIPLY", pit, 0.22 * fine))
            hgt = m.f("SUBTRACT", m.f("MULTIPLY", grit, 0.5), pit)
        k = m.n("VectorMath", operation="SCALE")
        m.L.new(col, k.inputs[0])
        m.set(k.inputs["Scale"], dark)
        col = k.outputs[0]
    if worn:
        lines = 0.0
        for q, wide in ((0.35, 0.10), (1.9, 0.07), (2.75, 0.13)):
            h = m.noise(m.coord((1000 / 190, 1000 / wide / 6, 1), rot=(0, 0, q)), 1.0, 1)
            lines = m.f("MAXIMUM", lines, m.remap(h, 0.80, 0.83))
        lines = m.f("MULTIPLY", lines, m.remap(m.noise(m.coord(), 11, 3), 0.42, 0.62))
        nick = m.f("MULTIPLY", m.remap(m.voronoi(m.coord(), 55), 0.075, 0.045), m.remap(m.noise(m.coord(), 9, 2), 0.50, 0.60))
        rub = m.remap(m.noise(m.coord(), 13, 5, 0.6), 0.38, 0.68, -0.10, 0.12)
        ro = m.f("ADD", ro, m.f("ADD", m.f("MULTIPLY", rub, worn), m.f("MULTIPLY", lines, 0.15 * worn)), True)
        pale = m.mix(m.f("MULTIPLY", lines, 0.22 * worn), col, tuple(min(1, x * 1.6 + 0.05) for x in _c(tint or "#a08a70")))
        col = m.mix(m.f("MULTIPLY", nick, 0.55 * worn), pale, tuple(x * 0.35 for x in _c(tint or "#6a5a48")))
        dent = m.f("MULTIPLY", m.f("ADD", lines, m.f("MULTIPLY", nick, 2.0)), -worn)
        hgt = m.f("ADD", hgt, dent) if hgt is not None else dent
    s = m.bsdf(col, ro, None, Coat_Weight=coat, Coat_Roughness=0.15)
    b = s.node if hasattr(s, "node") else s
    nor = get("normal")
    if nor:
        nm = m.n("NormalMap")
        nm.inputs["Strength"].default_value = bump
        m.L.new(tex(nor, True).outputs[0], nm.inputs["Color"])
        m.L.new(nm.outputs[0], b.inputs["Normal"])
    if hgt is not None:
        m.L.new(m.bump(hgt, 0.00012, 0.8, nm.outputs[0] if nor else None), b.inputs["Normal"])
    ob = m.done(s)
    ob["px_per_m"] = ct.image.size[0] / size
    ob["source"] = man.get("page", aid)
    return ob


def gate(mat, below=True, rag=0.010, scale=130.0, detail=3.0, bead=0.0):
    """Let a material exist only below (or above) a height that moves: raw clay growing up through dust, glaze running down a
    cup, paint, a dip, frost. Returns the socket that holds the height in object metres: set its `default_value` each frame.
    rag: how uneven the edge is, in metres (subtract half of it from the level). scale 130 with detail 3 is a crumbling edge;
    scale 60 with detail 0 and rag 0.02 runs in drips. Make the upper layer a copy of the object 0.3-0.5 mm fatter.
    bead: metres of roll at that edge (0.0006 for glaze), so a liquid ends in a round lip and not in a cut."""
    t = mat.node_tree
    o = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL")
    src = o.inputs[0].links[0].from_socket
    x, clear, g, sp, no, a, b, lv = (t.nodes.new("ShaderNode" + k) for k in ("MixShader", "BsdfTransparent", "TexCoord", "SeparateXYZ", "TexNoise", "Math", "Math", "Value"))
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = scale, detail
    a.operation, b.operation = "MULTIPLY_ADD", "LESS_THAN" if below else "GREATER_THAN"
    a.inputs[1].default_value = rag
    for p, q in ((g.outputs["Object"], sp.inputs[0]), (g.outputs["Object"], no.inputs["Vector"]), (no.outputs[0], a.inputs[0]), (sp.outputs["Z"], a.inputs[2]), (a.outputs[0], b.inputs[0]), (lv.outputs[0], b.inputs[1]), (b.outputs[0], x.inputs[0]), (clear.outputs[0], x.inputs[1]), (src, x.inputs[2]), (x.outputs[0], o.inputs[0])):
        t.links.new(p, q)
    if bead:
        d, e, bp = t.nodes.new("ShaderNodeMath"), t.nodes.new("ShaderNodeMapRange"), t.nodes.new("ShaderNodeBump")
        d.operation, e.interpolation_type = "SUBTRACT", "SMOOTHERSTEP"
        e.inputs[1].default_value, e.inputs[2].default_value = 0.0, 0.0035 if not below else -0.0035
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 1.0, bead
        for p, q in ((a.outputs[0], d.inputs[0]), (lv.outputs[0], d.inputs[1]), (d.outputs[0], e.inputs[0]), (e.outputs[0], bp.inputs["Height"])):
            t.links.new(p, q)
        pr = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
        for k in ("Normal", "Coat Normal"):
            if pr.inputs[k].is_linked and not bp.inputs["Normal"].is_linked:
                t.links.new(pr.inputs[k].links[0].from_socket, bp.inputs["Normal"])
            t.links.new(bp.outputs[0], pr.inputs[k])
    return lv.outputs[0]
