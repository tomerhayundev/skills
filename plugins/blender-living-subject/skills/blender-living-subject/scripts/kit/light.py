"""kit.light: light the way a photographer does, repeatably.

Three ideas make a rig work on any product:

1. **Place light by what the camera sees.** On a glossy surface a light is a reflection. `aim_reflection()` finds the
   surface point under a spot in the frame and puts a card exactly where that point reflects it to the lens.
2. **Soft boxes are gradients.** A real one is bright in the middle and falls off; a flat rectangle reads as CG.
   `softbox()` is an emitting card with a falloff you choose.
3. **Meter, never guess watts.** `meter()` renders a thumbnail, reads the light on the product and sets the exposure.
   The same rig then works on a ring and on a sofa.

Sizes and distances are given in units of the subject (`s` = its longest side), so a rig scales by itself.
"""
import math
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bm  # noqa: E402
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

from . import shade  # noqa: E402


def size_of(objs):
    lo, hi, c, _ = bm.bounds(objs)
    return max(hi - lo), Vector(c), lo, hi


# ------------------------------------------------------------------------------------------------ sources


def softbox(name, loc, target, w, h, strength=10.0, k=5600, edge=0.35, hot=0.0, grad=None, camera=False, shadow=False,
            only=None):
    """An emitting card that glossy things reflect as a real softbox.
    edge: share of the half-width over which it fades at the border (0 hard, 1 a pure glow).
    hot: extra brightness in the middle (0-1), the bulb behind the cloth.
    grad: None, or 'x'/'-x'/'y'/'-y': falls from full to near nothing along that side of the card (the gradient that
    makes glass, chrome and lacquer look expensive).
    only: objects this light may touch (light linking). k: kelvin, or a linear RGB colour such as one of `pair`."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(3, 2, 1, 0)])
    uv = me.uv_layers.new(name="UVMap")
    for lp, co in zip(uv.data, [(0, 1), (1, 1), (1, 0), (0, 0)]):
        lp.uv = co
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    bm.look_at(ob, target)
    m = shade.Mat(name)
    p = m.xyz(m.n("UVMap").outputs[0])

    def side(a):
        d = m.f("SUBTRACT", 1.0, m.f("MULTIPLY", m.f("ABSOLUTE", m.f("SUBTRACT", a, 0.5)), 2.0))
        return m.remap(d, 0.0, max(edge, 0.001))

    v = m.f("MULTIPLY", side(p[0]), side(p[1]))
    if hot:
        dx, dy = m.f("SUBTRACT", p[0], 0.5), m.f("SUBTRACT", p[1], 0.5)
        r2 = m.f("ADD", m.f("MULTIPLY", dx, dx), m.f("MULTIPLY", dy, dy))
        v = m.f("MULTIPLY", v, m.f("ADD", 1.0 - hot, m.f("MULTIPLY", m.f("EXPONENT", m.f("MULTIPLY", r2, -9.0)), 2 * hot)))
    if grad:
        a = p["xy".index(grad[-1])]
        a = m.f("SUBTRACT", 1.0, a) if grad[0] == "-" else a
        v = m.f("MULTIPLY", v, m.f("ADD", 0.03, m.f("POWER", a, 1.8)))
    e = m.n("Emission")
    e.inputs[0].default_value = (*(bm.kelvin(k) if isinstance(k, (int, float)) else tuple(k)[:3]), 1)
    m.set(e.inputs[1], m.f("MULTIPLY", v, strength))
    back = m.n("NewGeometry").outputs["Backfacing"]
    x = m.n("MixShader")
    m.L.new(back, x.inputs[0])
    m.L.new(e.outputs[0], x.inputs[1])
    m.L.new(m.n("BsdfTransparent").outputs[0], x.inputs[2])  # seen from behind it is not there
    bm.assign(ob, m.done(x.outputs[0]))
    ob.visible_camera = camera
    ob.visible_shadow = shadow
    if only:
        bm.light_link(ob, only=only)
    return ob


def unmirror(ground, lights=None):
    """Take the lamps out of a glossy floor. A polished slab in a wide frame mirrors every softbox as a white panel at
    the frame edge; the product's own reflection stays. ground: list of objects. lights: default all emitting cards."""
    for ob in lights or [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.visible_camera and any(
            m and m.use_nodes and any(n.type == "EMISSION" for n in m.node_tree.nodes) for m in o.data.materials)]:
        if not ob.light_linking.receiver_collection:
            bm.light_link(ob, exclude=ground)


def flag(name, loc, target, w, h):
    """A black card: draws the dark edge that separates glass or chrome from its background. Unseen by the camera."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    bm.look_at(ob, target)
    m = shade.Mat(name)
    bm.assign(ob, m.done(m.bsdf((0.002, 0.002, 0.002), 1.0, Specular_IOR_Level=0.0)))
    ob.visible_camera = ob.visible_shadow = ob.visible_diffuse = False  # it lives in reflections only
    return ob


# ------------------------------------------------------------------------------------------------ the family of angles


def pick(cam, u, v, objs=None):
    """The surface under a spot of the frame (u, v from 0 to 1, left to right and bottom to top): (point, normal,
    object), or None. `objs` limits the hit to the product."""
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    tr, br, bl, tl = [cam.matrix_world @ c for c in cam.data.view_frame(scene=sc)]
    p = bl.lerp(br, u).lerp(tl.lerp(tr, u), v)
    o = cam.matrix_world.translation.copy()
    d = (p - o).normalized()
    names = {ob.name for ob in objs} if objs else None
    for _ in range(40):
        hit, loc, nrm, _i, ob, _m = sc.ray_cast(dg, o, d)
        if not hit:
            return None
        if names is None or ob.name in names:
            return loc, (nrm if nrm.dot(d) < 0 else -nrm).normalized(), ob
        o = loc + d * 1e-4
    return None


def aim_reflection(cam, point, normal, dist):
    """Where a card must stand so the lens sees it mirrored at this point."""
    d = (point - cam.matrix_world.translation).normalized()
    r = d - 2 * d.dot(normal) * normal
    return point + r.normalized() * dist


def highlight(cam, objs, u, v, w, h, dist, strength=12.0, name="Highlight", **kw):
    """Put a softbox's reflection at a chosen spot of the product: u, v are inside the PRODUCT's own box on screen
    (0.3, 0.6 = left of the middle, a little high). Returns the softbox, or None when that spot is empty."""
    x0, y0, x1, y1 = screen_box(cam, objs)
    hit = pick(cam, x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, objs)
    if hit is None:
        return None
    return softbox(name, aim_reflection(cam, hit[0], hit[1], dist), hit[0], w, h, strength, **kw)


def screen_box(cam, objs):
    """The objects' box in the frame, 0-1, y upwards."""
    from bpy_extras.object_utils import world_to_camera_view as w2c

    bpy.context.view_layer.update()
    pts = [w2c(bpy.context.scene, cam, o.matrix_world @ Vector(c)) for o in objs if o.type in {"MESH", "CURVE", "FONT"} for c in o.bound_box]
    xs, ys = [p.x for p in pts], [p.y for p in pts]
    return max(0, min(xs)), max(0, min(ys)), min(1, max(xs)), min(1, max(ys))


# ------------------------------------------------------------------------------------------------ the meter


def meter(cam=None, objs=None, mid=0.18, high=None, scene=1.5, keep=0.0, width=192, spp=24, apply=True):
    """A light meter: renders a thumbnail in linear light and sets the scene exposure.
    mid: the linear level the product's middle tone should land on (0.18 a normal subject; 0.30-0.45 a white product;
    0.06-0.10 a black one or a night scene). high: a ceiling for its brightest 2% (0.9 keeps a white product
    unburnt). scene: a ceiling for the brightest 5% of the whole frame, so a black product at night does
    not burn the street behind it (light the product instead). keep: stops to add by taste. Without `objs` the whole frame is metered.
    Returns {'ev', 'mid', 'high', 'frame'}: levels before exposure, for lighting ratios."""
    sc = bpy.context.scene
    cam = cam or sc.camera
    r, im, cy = sc.render, sc.render.image_settings, sc.cycles
    old = (r.resolution_x, r.resolution_y, r.resolution_percentage, r.filepath, im.file_format, cy.samples, r.use_motion_blur, r.film_transparent)
    depth, mode = im.color_depth, im.color_mode
    k = width / max(old[0], old[1])
    path = os.path.join(tempfile.gettempdir(), f"kit_meter_{os.getpid()}.exr")
    r.resolution_x, r.resolution_y, r.resolution_percentage = max(16, round(old[0] * k)), max(16, round(old[1] * k)), 100
    cy.samples, r.use_motion_blur = spp, False
    im.file_format, im.color_depth, im.color_mode = "OPEN_EXR", "32", "RGB"
    r.filepath = path
    cam_was, sc.camera = sc.camera, cam
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(path)
    img.colorspace_settings.name = "Non-Color"
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)[..., :3] @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    bpy.data.images.remove(img)
    os.remove(path)
    r.resolution_x, r.resolution_y, r.resolution_percentage, r.filepath, im.file_format, cy.samples, r.use_motion_blur, r.film_transparent = old
    im.color_mode, im.color_depth = mode, depth
    sc.camera = cam_was
    area = px
    if objs:
        x0, y0, x1, y1 = screen_box(cam, objs)
        gx, gy = np.meshgrid((np.arange(w) + 0.5) / w, (np.arange(h) + 0.5) / h)
        inside = (gx > x0) & (gx < x1) & (gy > y0) & (gy < y1)
        names, step = [], max(1, w // 64)
        sel = np.zeros_like(inside)
        for j in range(0, h, step):
            for i in range(0, w, step):
                if inside[j, i]:
                    hit = pick(cam, (i + 0.5) / w, (j + 0.5) / h)
                    if hit and hit[2].name in {o.name for o in objs}:
                        sel[j:j + step, i:i + step] = True
        area = px[sel] if sel.any() else px[inside] if inside.any() else px
    area = np.asarray(area).ravel()
    level = float(np.exp(np.mean(np.log(area + 1e-5))))
    top = float(np.percentile(area, 98))
    ev = math.log2(mid / max(level, 1e-6))
    if high:
        ev = min(ev, math.log2(high / max(top, 1e-6)))
    if scene:
        ev = min(ev, math.log2(scene / max(float(np.percentile(px, 95)), 1e-6)))
    ev += keep
    if apply:
        sc.view_settings.exposure = max(-10, min(10, ev))
    got = {"ev": round(ev, 2), "mid": level, "high": top, "frame": float(np.exp(np.mean(np.log(px + 1e-5))))}
    print("METER", got)
    if objs:
        _sun_check(objs)
    return got


def _sun_check(objs):
    """Says so when a wall or a prop keeps the whole sun off the product: a wider set often closes the window's light."""
    names = [o.name for o in objs]
    lo, hi, _c, _s = bm.bounds(objs)
    pts = [Vector((lo[0] + (hi[0] - lo[0]) * a, lo[1] + (hi[1] - lo[1]) * b, lo[2] + (hi[2] - lo[2]) * c)) for a in (0.1, 0.5, 0.9) for b in (0.1, 0.5, 0.9) for c in (0.3, 0.98)]
    for lamp in [o for o in bpy.context.scene.objects if o.type == "LIGHT" and o.data.type == "SUN" and not o.hide_render and o.data.energy > 0]:
        got = [hit for _p, hit in bm.sun_reaches(lamp, pts, ignore=names)]
        if True not in got:
            print(f"SUN: none of {lamp.name} reaches the product; {max(set(got), key=got.count)} is in the way.")


def ratio(cam, objs, lights):
    """Each light's own level on the product, in stops under the strongest: the honest key-to-fill ratio."""
    was = [o.hide_render for o in lights]
    got = {}
    for o in lights:
        for q in lights:
            q.hide_render = q is not o
        got[o.name] = meter(cam, objs, apply=False)["mid"]
    for o, h in zip(lights, was):
        o.hide_render = h
    top = max(got.values())
    return {n: round(math.log2(max(v, 1e-6) / top), 1) for n, v in got.items()}


# ------------------------------------------------------------------------------------------------ rigs by surface


def _axes(cam, c):
    """Right, up and towards-the-camera at the subject, so rigs follow the lens."""
    f = (cam.matrix_world.translation - c)
    f.z = 0
    f.normalize()
    return Vector((0, 0, 1)).cross(f).normalized(), Vector((0, 0, 1)), f


def rig_gloss(cam, objs, k=5600, side=-1, contrast=1.0, rim=1.0):
    """Lacquer, gloss plastic, painted metal, screens. One big graduated box whose reflection rolls across the shape,
    a thin strip that draws the far edge, almost no fill. side: -1 key from the left, 1 from the right."""
    s, c, lo, hi = size_of(objs)
    r, u, f = _axes(cam, c)
    key = softbox("Key gradient", c + (r * side * 1.7 + u * 1.5 + f * 0.7) * s, c, 2.4 * s, 2.4 * s, 9, k, 0.5, grad="x" if side > 0 else "-x")
    top = softbox("Top", c + (u * 2.3 - f * 0.5) * s, c, 2.2 * s, 1.2 * s, 5 / contrast, k, 0.6, hot=0.3)
    strip = softbox("Edge strip", c + (-r * side * 1.5 - f * 1.1 + u * 0.3) * s, c, 0.35 * s, 2.6 * s, 16 * rim, k + 500, 0.5)
    return [key, top, strip]


def rig_glass_dark(cam, objs, k=5600, strength=14.0, glow=0.0):
    """Dark-field glass and liquid: a dark set, light only from the two sides and behind, so every edge draws itself
    in light. glow: a small patch behind the bottle that lights the liquid through (0-1)."""
    s, c, lo, hi = size_of(objs)
    r, u, f = _axes(cam, c)
    out = [softbox("Side L", c + (-r * 1.25 - f * 0.55) * s, c, 0.55 * s, 2.0 * s, strength, k, 0.6),
           softbox("Side R", c + (r * 1.25 - f * 0.75) * s, c, 0.40 * s, 2.0 * s, strength * 0.65, k, 0.6),
           softbox("Top back", c + (u * 1.9 - f * 0.9) * s, c, 1.1 * s, 0.7 * s, strength * 0.5, k, 0.7)]
    if glow:
        out.append(softbox("Through", c - f * 1.25 * s - u * 0.1 * s, c, 0.75 * s, 0.95 * s, strength * 0.35 * glow, k - 900, 1.0))
    return out


def rig_glass_bright(cam, objs, k=5600, strength=6.0):
    """Bright-field glass: a lit background just wider than the frame, black flags outside it that draw dark, crisp
    edges, a weak front strip so labels read. The background is part of the picture."""
    s, c, lo, hi = size_of(objs)
    r, u, f = _axes(cam, c)
    return [softbox("Field", c - f * 2.2 * s, c, 3.6 * s, 3.0 * s, strength, k, 0.7, hot=0.5, camera=True),
            flag("Flag L", c + (-r * 1.15 - f * 0.1) * s, c, 1.1 * s, 2.4 * s),
            flag("Flag R", c + (r * 1.15 - f * 0.1) * s, c, 1.1 * s, 2.4 * s),
            softbox("Label strip", c + (-r * 1.1 + f * 1.8 + u * 0.6) * s, c, 0.5 * s, 1.6 * s, strength * 1.3, k, 0.5)]


def rig_metal(cam, objs, k=5600, strength=8.0, warm=0):
    """Polished and brushed metal: metal shows only its room, so build one: a wide overhead tent with a falloff, a
    side card, and a black flag for the dark line that says 'metal'."""
    s, c, lo, hi = size_of(objs)
    r, u, f = _axes(cam, c)
    return [softbox("Tent", c + (u * 1.9 + f * 0.25) * s, c, 3.4 * s, 2.6 * s, strength * 0.7, k, 0.8, hot=0.2, grad="y"),
            softbox("Side card", c + (-r * 1.7 + f * 0.6 + u * 0.4) * s, c, 1.0 * s, 2.2 * s, strength, k - warm, 0.45, grad="-x"),
            softbox("Back strip", c + (r * 1.3 - f * 1.3 + u * 0.6) * s, c, 0.4 * s, 2.0 * s, strength * 1.6, k + 600, 0.5),
            flag("Black line", c + (r * 1.0 + f * 1.4 + u * 0.2) * s, c, 0.6 * s, 2.0 * s)]


def rig_matte(cam, objs, k=5200, side=-1, hard=0.4, fill=0.12):
    """Matte plastic, ceramic, paper, fabric, food: there is no reflection to shape, so shape the shadow. A key from
    the side and behind the subject's shoulder skims the surface; hard 0-1 shrinks it (texture and crisp shadow)."""
    s, c, lo, hi = size_of(objs)
    r, u, f = _axes(cam, c)
    q = 2.2 * (1 - hard) + 0.35
    key = softbox("Skimming key", c + (r * side * 2.0 + u * 1.45 - f * 0.55) * s, c, q * s, q * s, 60 / (q * q), k, 0.5, hot=0.3)
    fl = softbox("Fill", c + (-r * side * 2.4 + u * 0.8 + f * 1.4) * s, c, 2.8 * s, 2.8 * s, 60 / 7.8 * fill, k + 900, 0.8)
    return [key, fl]


def rig_white_glaze(objs):
    """White glazed ceramic on a dark set, so it reads as ceramic and never as metal: a soft light on the body that the
    glaze does not mirror, and one thin hard-edged card that only the glaze sees. Returns {'key', 'fill', 'rim', 'rim2',
    'streak'}. Place the streak with `light.streak`, use `shade.porcelain`, and meter with the streak dimmed to 0 (mid .62, high .95)."""
    s, c, lo, hi = size_of(objs)
    v = lambda x, y, z: c + Vector((x, y, z)) * s
    out = {"key": softbox("Body light", v(-2.1, -1.25, 1.05), c, 1.2 * s, 1.65 * s, 34, 6100, 0.25, only=objs),
           "fill": softbox("Fill", v(2.3, -1.6, 0.4), c, 2.3 * s, 2.3 * s, 1.0, 7600, 0.6, only=objs),
           "rim": softbox("Rim", v(1.36, 1.55, 0.4), c, 0.27 * s, 3.6 * s, 12, 6300, 0.4, only=objs),
           "rim2": softbox("Rim 2", v(-1.36, 1.64, 0.4), c, 0.27 * s, 3.6 * s, 11, 6500, 0.4, only=objs),
           "streak": softbox("Streak", v(0, -4.5, 0.9), c, 0.068 * s, 2.8 * s, 34, 6000, 0.04, only=objs)}
    out["key"].visible_glossy = out["fill"].visible_glossy = False
    out["streak"].visible_diffuse = False
    return out


def streak(card, eye, aim, s=0.0, normal=(0, -1, 0), dist=0.55):
    """Stand a thin card where the face at `aim` mirrors it into a lens at `eye`; s slides it sideways, so a line of
    light crosses the glaze (about -.13 to .13, off to off). Key the card's location and rotation after every call. dist: metres."""
    a, n = Vector(aim), Vector(normal).normalized()
    v = (Vector(eye) - a).normalized()
    m = (2 * n.dot(v) * n - v).normalized()
    side = m.cross(Vector((0, 0, 1))).normalized()
    card.location = a + (m + side * s) * dist
    bm.look_at(card, a)
    return card


# ------------------------------------------------------------------------------------------------ rigs by place


def window(loc, target, w=1.1, h=1.4, strength=40.0, k=5800, bars=(2, 3), bar=0.045, sun=None, curtain=0.0):
    """A window as a light: a soft sky pane, glazing bars that cut real shadows, and, if `sun` = (elevation,
    azimuth, strength), direct sun through it, or just a strength: then it is aimed through the opening at the target.
    The wall round it is 12 m wide and stops any other sun (and says so when yours misses the opening): give the sun here, or use `softbox` for the sky and `bm.sun` alone. Returns the pane, the frame and the sun."""
    pane = softbox("Sky pane", loc, target, w, h, strength, k + 900, 0.08, grad="y")
    out = [pane]
    f = (Vector(target) - Vector(loc)).normalized()
    fr = bpy.data.objects.new("Window frame", bpy.data.meshes.new("Window frame"))
    bpy.context.scene.collection.objects.link(fr)
    vs, fs = [], []

    def box(x0, x1, y0, y1, d=0.05):
        b = len(vs)
        vs.extend([(x, y, z) for z in (0, -d) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])
        fs.extend([tuple(b + i for i in q) for q in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0))])

    nx, ny = bars
    # an even count puts a bar exactly on the line to the target, and the product in its shadow: shift the inner bars
    sx, sy = (0 if nx % 2 else w / nx / 2), (0 if ny % 2 else h / ny / 2)
    for i in range(nx + 1):
        x = -w / 2 + w * i / nx + (sx if 0 < i < nx else 0)
        box(x - bar / 2, x + bar / 2, -h / 2, h / 2)
    for j in range(ny + 1):
        y = -h / 2 + h * j / ny + (sy if 0 < j < ny else 0)
        box(-w / 2, w / 2, y - bar / 2, y + bar / 2)
    W = 6.0
    for a in ((-W, -w / 2, -W, W), (w / 2, W, -W, W), (-w / 2, w / 2, -W, -h / 2), (-w / 2, w / 2, h / 2, W)):
        box(*a, d=0.02)
    fr.data.from_pydata(vs, [], fs)
    fr.location = Vector(loc) + f * 0.10
    fr.rotation_euler = pane.rotation_euler
    bm.assign(fr, shade.soft_touch("Frame paint", "#d8d5cd", 0.6))
    fr.visible_camera = False
    fr.visible_glossy = False
    out.append(fr)
    if sun:
        q = Vector(loc) + f * 0.10 - Vector(target)
        el, az = math.degrees(math.asin(max(-1.0, min(1.0, q.normalized().z)))), math.degrees(math.atan2(q.x, q.y)) % 360
        if isinstance(sun, (int, float)):
            sun = (el, az, sun)
        a, b = math.radians(sun[0]), math.radians(sun[1])
        s = Vector((math.cos(a) * math.sin(b), math.cos(a) * math.cos(b), math.sin(a)))
        k = q.dot(f) / s.dot(f) if s.dot(f) < -1e-4 else -1
        at = pane.rotation_euler.to_matrix().transposed() @ (s * k - q)
        if k < 0 or abs(at.x) > w / 2 or abs(at.y) > h / 2:
            print(f"WINDOW: the sun ({sun[0]:.0f}, {sun[1]:.0f}) hits the wall, not the opening, so none reaches the target. Through the middle it is ({el:.0f}, {az:.0f}).")
        out.append(bm.sun(sun[0], sun[1], sun[2], 0.6)[0])
        pane.visible_shadow = False
    return out


def gobo_leaves(sun_dir, target, distance=1.2, spread=1.0, count=260, clear=None, clear_r=0.10, seed=3):
    """Leaf shadows across a set: the quickest way to put a studio product somewhere. Real leaves, out of shot."""
    return bm.leaf_canopy(sun_dir, target, distance=distance, spread=spread, count=count, clear=clear, clear_r=clear_r, seed=seed)


def sky(kind="golden", azimuth=120, strength=1.0, haze_=2.5):
    """A physical outdoor sky by time of day. azimuth: where the sun stands (degrees, 0 = +X, 90 = +Y: behind the
    subject when the camera looks along +Y). `bm.sun` counts as a compass does (0 = +Y, 90 = +X): its angle is 90 - this. Returns {'sun', 'k'}; meter afterwards.
    noon 60 deg; afternoon 32; golden 9; low 4; overcast: no sun, a bright grey dome; dusk: blue dome, no sun."""
    el = {"noon": 60, "afternoon": 32, "golden": 9, "low": 4}.get(kind)
    if el is None:
        w = bpy.data.worlds.new("Sky")
        nt = bm._nodes(w)
        bg = bm.node(nt, "BACKGROUND") or nt.nodes.new("ShaderNodeBackground")
        outn = bm.node(nt, "OUTPUT_WORLD") or nt.nodes.new("ShaderNodeOutputWorld")
        nt.links.new(bg.outputs[0], outn.inputs[0])
        geo = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        rmp = nt.nodes.new("ShaderNodeValToRGB")
        nt.links.new(geo.outputs["Generated"], sep.inputs[0])
        nt.links.new(sep.outputs[2], rmp.inputs[0])
        e = rmp.color_ramp.elements
        a, b = ((0.62, 0.66, 0.72), (1.25, 1.30, 1.38)) if kind == "overcast" else ((0.95, 0.52, 0.34), (0.05, 0.10, 0.26))
        e[0].color, e[1].color = (*a, 1), (*b, 1)
        e[0].position, e[1].position = 0.0, 0.95 if kind == "overcast" else 0.45
        if kind != "overcast":
            q = e.new(0.14)
            q.color = (0.34, 0.33, 0.47, 1)
        nt.links.new(rmp.outputs[0], bg.inputs[0])
        bg.inputs[1].default_value = strength * (1.0 if kind == "overcast" else 0.35)
        bpy.context.scene.world = w
        return {"sun": None, "k": 6800 if kind == "overcast" else 9000}
    bm.world_sky(el, 90 - azimuth, strength)
    sk = bm.node(bpy.context.scene.world.node_tree, "TEX_SKY")
    for at, v in (("aerosol_density", haze_), ("dust_density", haze_), ("sun_size", math.radians(0.545))):
        if hasattr(sk, at):
            setattr(sk, at, v)
    if kind in ("golden", "low"):  # the physical sky opposite a low sun goes grey-green on film; real air there is rosy
        nt = bpy.context.scene.world.node_tree
        bg = bm.node(nt, "BACKGROUND")
        geo, sep = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ")
        rmp, mul = nt.nodes.new("ShaderNodeValToRGB"), nt.nodes.new("ShaderNodeMix")
        mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
        mul.inputs[0].default_value = 1.0
        nt.links.new(geo.outputs["Generated"], sep.inputs[0])
        nt.links.new(sep.outputs[2], rmp.inputs[0])
        e = rmp.color_ramp.elements
        e[0].position, e[0].color = 0.0, (1.75, 1.05, 0.72, 1)
        e[1].position, e[1].color = 0.42, (0.95, 0.96, 1.12, 1)
        q = e.new(0.12)
        q.color = (1.42, 0.98, 0.88, 1)
        nt.links.new(sk.outputs[0], mul.inputs[6])
        nt.links.new(rmp.outputs[0], mul.inputs[7])
        nt.links.new(mul.outputs[2], bg.inputs[0])
    return {"sun": (el, azimuth), "k": {"noon": 5600, "afternoon": 5200, "golden": 3600, "low": 2900}[kind]}


def place_photo(aid, turn=0.0, strength=1.0, visible=True, backdrop="#1a1a1a"):
    """Light, reflections and a blurred background from a real place: a 360-degree photo (HDRI) in the local library.
    The best cure for metal, glass and lacquer that mirror an empty world. turn: degrees, to bring the sun to the side
    (try four quarters at 20 percent size). As a background it needs f/4 or wider; visible=False keeps only its light."""
    man = shade.library("hdri", aid)
    if not man:
        raise FileNotFoundError(f"{aid} is not in the library: python fetch_asset.py get {aid}")
    path = next(v for v in man["files"].values() if str(v).endswith((".hdr", ".exr")))
    return bm.world_hdri(path, strength, turn, visible, backdrop)


def practical(loc, k=2400, power=12.0, radius=0.03, near=(), share=0.08):
    """The light of a lamp that belongs to the scene (bulb, candle, sign). The lens does not see it: pair it with something visible at the same spot (a dim emitter).
    near: the things a hand's breadth away (the inside of the shade, the holder, the glass). They would burn white long before the table has light, because light falls with the square of the way; so they get a second light of their own with `share` of the
    power, and the first one leaves them out. Returns the light, or [room light, near light] when near is given: dim both together (`cam.dim`, `wake`)."""
    a = bm.point_light("Practical", loc, power, k, radius)
    a.visible_camera = False
    if not near:
        return a
    b = bm.point_light("Practical near", loc, power * share, k, radius)
    b.visible_camera = False
    bm.light_link(a, exclude=list(near))
    bm.light_link(b, only=list(near))
    return [a, b]


def wake(t, on, warm=0.35, k=2700, kind="filament"):
    """A lamp that is switched on at second `on`: (share of its power 0-1, colour in kelvin) at second t (a number or an array). filament: dark red first, the light far behind the glow (power goes with the fourth power of the heat);
    'led': there at once, or as slowly as a dimmer is turned (warm seconds), its colour stays; 'tube': two dead flickers, then on. Key the emitter you see and the light it gives from the same numbers; the emitter leads: use the square root of the share for it."""
    t = np.asarray(t, float) - on
    if kind == "filament":
        heat = np.where(t > 0, 1 - np.exp(-np.maximum(t, 0) / (warm / 2.6)), 0)
        kel = 1100 + (k - 1100) * heat
        return np.where(t > 0, (kel / k) ** 6 * heat, 0.0), kel
    if kind == "tube":
        return np.where(t > warm, 1 - 0.25 * np.exp(-(t - warm) / 0.5), np.where(((t > 0) & (t < 0.05)) | ((t > warm * 0.55) & (t < warm * 0.55 + 0.07)), 0.6, 0.0)), np.full(np.shape(t), float(k))
    u = np.clip(t / max(warm, 1e-3), 0, 1)
    return u * u * (3 - 2 * u), np.full(np.shape(t), float(k))


def haze(size=8.0, density=0.02, centre=(0, 0, 1), aniso=0.55, colour=(1, 1, 1)):
    """Air that shows the beams. density per metre: 0.01-0.03 for a room, 0.1-0.4 for a table-top set."""
    bpy.ops.mesh.primitive_cube_add(size=size, location=centre)
    ob = bpy.context.active_object
    ob.name = "Air"
    m = shade.Mat("Air")
    v = m.n("VolumeScatter")
    v.inputs["Color"].default_value = (*colour, 1)
    v.inputs["Density"].default_value = density
    v.inputs["Anisotropy"].default_value = aniso
    m.L.new(v.outputs[0], m.out.inputs["Volume"])
    bm.assign(ob, m.m)
    ob.visible_shadow = False
    return ob


def blinds(sun_dir, target, n=16, width=1.6, slat=0.05, pitch=0.045, tilt=35, away=0.9, name="Blinds"):
    """Real slats between a sun and the set: bars of light across the wall, the floor and a matte product (on gloss they hardly
    show). sun_dir: `bm.sun_direction(lamp)`. Keep the sun small (angle 0.3-0.8). Returns the slats, all children of the first
    entry, an empty: move it along its own Z by one pitch for a crawl that loops, or turn each slat for blinds that open."""
    d = Vector(sun_dir).normalized()
    hub = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(hub)
    hub.location = Vector(target) - d * away
    x = d.cross(Vector((0, 0, 1))).normalized()
    y = Vector((0, 0, 1)).cross(x).normalized()
    hub.rotation_mode = "QUATERNION"
    hub.rotation_quaternion = Matrix((x, y, Vector((0, 0, 1)))).transposed().to_quaternion()
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    me = bpy.data.meshes.new(name)
    a, b = width / 2, slat / 2
    me.from_pydata([(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(m)
    out = [hub]
    for i in range(n):
        o = bpy.data.objects.new(f"{name} {i}", me)
        bpy.context.scene.collection.objects.link(o)
        o.parent, o.location, o.rotation_euler.x = hub, (0, 0, (i - (n - 1) / 2) * pitch), math.radians(tilt)
        o.visible_camera = o.visible_glossy = o.visible_diffuse = False
        out.append(o)
    return out


def pair(name="evening"):
    """Two colour temperatures or tints that belong together, as (key, rim or backdrop) in linear RGB: 'evening' 3200/9000 K, 'window'
    5600/2400 K, 'neon' magenta/cyan, 'leaf' warm white/green, 'ember' amber/deep red. On matte keep the coloured side one or two
    stops under the key; never tint the key when the product's colour must be true."""
    return {"evening": (bm.kelvin(3200), bm.kelvin(9000)), "window": (bm.kelvin(5600), bm.kelvin(2400)), "neon": ((1, .16, .55), (.10, .62, 1)),
            "leaf": (bm.kelvin(4300), (.30, 1, .42)), "ember": (bm.kelvin(2700), (1, .12, .05))}[name]


def _props():
    from . import props; return props


def window_gobo(way, w=.60, h=.80, bars=(2, 3), bar=.030, at=1.3, target=(0, 0, .02), shift=(.0, .0)):
    """an opening with glazing bars between the sun and the table: the light comes in as window light, with the bars' soft shadows. Seen by nothing but the sun."""
    q = way.to_track_quat("-Z", "Y"); c = Vector(target) - way*at; P, F = [], []
    def box(x0, x1, y0, y1):
        b = len(P); P.extend(c + q @ Vector((x + shift[0], y + shift[1], 0)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))); F.append((b, b + 1, b + 2, b + 3))
    for i in range(1, bars[0]): x = -w/2 + w*i/bars[0]; box(x - bar/2, x + bar/2, -h/2, h/2)
    for j in range(1, bars[1]): y = -h/2 + h*j/bars[1]; box(-w/2, w/2, y - bar/2, y + bar/2)
    for a in ((-3, -w/2, -3, 3), (w/2, 3, -3, 3), (-w/2, w/2, -3, -h/2), (-w/2, w/2, h/2, 3)): box(*a)
    ob = _props().mesh("Window gobo", [tuple(p) for p in P], F, shade.soft_touch("Gobo", "#000000", .9))
    ob.visible_camera = ob.visible_glossy = ob.visible_diffuse = ob.visible_transmission = False; return ob


def photo_room(aid, look, level=.42, balance=.9, tint=(1, 1, 1), clean=.75, seen=1.):
    """the photographed room as light, reflections and background, mixed over the world that is there. Returns (its share 0-1, its Background node, sockets to drive)."""
    man = shade.library("hdri", aid)
    if not man: raise FileNotFoundError(f"photo {aid} is not on this machine: name it in the job's assets")
    nt = bpy.context.scene.world.node_tree; N, L = nt.nodes, nt.links; bg = bm.node(nt, "BACKGROUND")
    env = N.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(man["files"]["hdri"], check_existing=True)
    w, h = env.image.size; px = np.empty(w*h*4, np.float32); env.image.pixels.foreach_get(px); px = px.reshape(h, w, 4)[::4, ::4, :3]; lat = np.cos((np.arange(px.shape[0]) + .5)/px.shape[0]*math.pi - math.pi/2)[:, None, None]
    lum = px.mean(2, keepdims=True); px = px*np.minimum(1, np.median(lum)*25/np.maximum(lum, 1e-6)); avg = (px*lat).sum((0, 1))/(lat.sum()*px.shape[1]); g = float(avg.mean()); wb = (g/np.maximum(avg, 1e-6))**balance
    mp = N.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value[2] = math.radians(90 - 360*look); tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["Generated"], mp.inputs[0]); L.new(mp.outputs[0], env.inputs[0])
    mu = N.new("ShaderNodeVectorMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = tuple(float(a*b) for a, b in zip(wb, tint)); cp = N.new("ShaderNodeVectorMath"); cp.operation = "MINIMUM"; cp.inputs[1].default_value = (float(np.median(lum))*25,)*3; L.new(env.outputs[0], cp.inputs[0]); L.new(cp.outputs[0], mu.inputs[0])   # the picture's own sun is cut off: the set has its own
    t2 = N.new("ShaderNodeVectorMath"); t2.operation = "MULTIPLY"; t2.inputs[1].default_value = (1, 1, 1); L.new(mu.outputs[0], t2.inputs[0])
    # a room's coloured walls dye a white product: what lights it is taken most of the way to neutral, what the camera sees keeps its colours
    bw = N.new("ShaderNodeRGBToBW"); L.new(t2.outputs[0], bw.inputs[0]); gm = N.new("ShaderNodeMix"); gm.data_type = "RGBA"; gm.inputs["Factor"].default_value = clean; L.new(t2.outputs[0], gm.inputs["A"]); L.new(bw.outputs[0], gm.inputs["B"])
    lp = N.new("ShaderNodeLightPath"); cm = N.new("ShaderNodeMix"); cm.data_type = "RGBA"; L.new(lp.outputs["Is Camera Ray"], cm.inputs["Factor"]); L.new(gm.outputs["Result"], cm.inputs["A"]); up = N.new("ShaderNodeVectorMath"); up.operation = "MULTIPLY"; up.inputs[1].default_value = (seen,)*3; L.new(t2.outputs[0], up.inputs[0]); L.new(up.outputs[0], cm.inputs["B"])   # seen: how much brighter the camera sees it than the set is lit by it (a garden outside, a dim room inside)
    b2 = N.new("ShaderNodeBackground"); L.new(cm.outputs["Result"], b2.inputs[0]); b2.inputs[1].default_value = level/g
    ms = N.new("ShaderNodeMixShader"); o = next(n for n in N if n.type == "OUTPUT_WORLD"); L.new(bg.outputs[0], ms.inputs[1]); L.new(b2.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], o.inputs[0]); ms.inputs[0].default_value = 1
    print("PHOTO", aid, "look", look, "avg", [round(float(x), 3) for x in avg], flush=True)
    return dict(share=ms.inputs[0], strength=b2.inputs[1], tint=t2.inputs[1], unit=1/g)
