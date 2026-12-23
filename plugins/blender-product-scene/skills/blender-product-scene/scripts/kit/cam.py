"""kit.cam: camera moves as an operator would name them, sized by the product.

Every move is a function of time written per frame (no curves to fight), eased like a person or a motion-control rig,
aimed slightly off centre, with focus that follows what the shot is about. Distances are in units of the subject, so
the same call works on a watch and on a sofa.

    cam = kit.cam.hero(objs, lens=85, az=-28, el=9)        # a good still first
    kit.cam.push_in(cam, objs, 1, 96)                      # then a move
    print(kit.cam.audit(cam, objs, 1, 96))                 # leaves the frame? passes through something? too slow?
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bm  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

from .light import aim_reflection, pick, screen_box, size_of  # noqa: E402


# ------------------------------------------------------------------------------------------------ easing


def ease(t, kind="smooth"):
    """0-1 to 0-1. smooth: a dolly with a person on it. settle: arrives fast, lands softly (reveals). launch: starts
    from rest and leaves at speed (cut on it). ramp: slam, hang, slam (an advert's speed ramp). linear."""
    t = max(0.0, min(1.0, t))
    if kind == "smooth":
        return t * t * t * (t * (t * 6 - 15) + 10)
    if kind == "settle":
        return 1 - (1 - t) ** 3.2
    if kind == "launch":
        return t ** 2.4
    if kind == "drift":  # never quite stops: for a cut in and a cut out on movement
        return 0.82 * t + 0.18 * (t * t * (3 - 2 * t))
    if kind == "ramp":
        a, b = 0.30, 0.72
        if t < a:
            return 0.42 * (1 - (1 - t / a) ** 3)
        if t < b:
            return 0.42 + 0.10 * (t - a) / (b - a)
        return 0.52 + 0.48 * ((t - b) / (1 - b)) ** 2.6
    return t


# ------------------------------------------------------------------------------------------------ stills


def place_at(c, dist, az, el):
    """A point `dist` from c. az 0 = in front (-Y side), positive = to the camera's right; el up from the table."""
    a, e = math.radians(az), math.radians(el)
    return c + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist


def hero(objs, lens=85, az=-25, el=8, fill=0.62, fstop=8, at=(0.5, 0.48), roll=0.0, focus=None, name="Camera", floor=0.004):
    """The still that sells: the subject spans `fill` of the frame's tighter side with its middle at `at` (0-1, from
    the bottom left), focus on its nearest face. Off-centre framing uses lens shift, so uprights stay upright."""
    s, c, lo, hi = size_of(objs)
    cam = bm.camera(place_at(c, s * 6, az, el), c, lens, fstop=fstop, name=name)
    bm.frame(cam, objs, margin=1 / fill, target=c)
    cam.location.z = max(cam.location.z, floor)
    bm.look_at(cam, c)
    cam.data.dof.aperture_blades = 0  # round discs; a rounded modern iris
    sc = bpy.context.scene
    big = max(sc.render.resolution_x, sc.render.resolution_y)
    cam.data.shift_x = (0.5 - at[0]) * sc.render.resolution_x / big
    cam.data.shift_y = (0.5 - at[1]) * sc.render.resolution_y / big
    if roll:
        cam.rotation_euler = (cam.rotation_euler.to_matrix() @ Matrix.Rotation(math.radians(roll), 3, "Z")).to_euler()
    focus_on(cam, objs, focus)
    return cam


def at(cam, u, v, dist):
    """The world point `dist` metres in front of the lens that lands at picture (u, v), 0-1 from the bottom left: for
    placing a background lamp, a tree, a second product by where it should be seen."""
    bpy.context.view_layer.update()
    fr = cam.data.view_frame(scene=bpy.context.scene)
    x0, x1, y0, y1 = min(p.x for p in fr), max(p.x for p in fr), min(p.y for p in fr), max(p.y for p in fr)
    p = Vector((x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, fr[0].z))
    return cam.matrix_world @ (p * (dist / -p.z))


def focus_on(cam, objs, spot=None, frame=None):
    """Focus on a point (Vector), a spot of the product's box on screen ((u, v)), or its nearest face (None)."""
    bpy.context.view_layer.update()
    o = cam.matrix_world.translation
    f = -(cam.matrix_world.to_3x3() @ Vector((0, 0, 1)))
    if isinstance(spot, Vector):
        d = (spot - o).dot(f)
    else:
        x0, y0, x1, y1 = screen_box(cam, objs)
        spots = [spot] if spot else [(u, v) for u in (0.3, 0.42, 0.5, 0.58, 0.7) for v in (0.3, 0.45, 0.6)]
        ds = [(h[0] - o).dot(f) for u, v in spots for h in [pick(cam, x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, objs)] if h]
        d = min(ds) if ds else (size_of(objs)[1] - o).length
    cam.data.dof.focus_distance = d
    if frame is not None:
        cam.data.dof.keyframe_insert("focus_distance", frame=frame)
    return d


def blur_mm(cam, dist):
    """The blur disc on the sensor (mm) of something `dist` metres away. Under .03 reads sharp on a 1080p frame,
    .2-.6 is a soft background that still says what it is, over 1.5 is a wash."""
    f, n, s = cam.data.lens, cam.data.dof.aperture_fstop, cam.data.dof.focus_distance * 1000
    x = dist * 1000
    return abs(f * f * (x - s) / (n * x * (s - f)))


# ------------------------------------------------------------------------------------------------ the engine of moves


def drive(cam, start, frames, path, aim, focus=None, lens=None, roll=None, hand=0.0, seed=0):
    """Key the camera on every frame. path(t), aim(t) give points for t from 0 to 1; focus(t) a point or a distance;
    lens(t) millimetres; roll(t) degrees; hand: sway of a person holding it (0 a rig, 1 handheld, 2 rough)."""
    rng = random.Random(seed)
    ph = [rng.uniform(0, 6.28) for _ in range(12)]
    fps = bpy.context.scene.render.fps
    prev = None
    for i in range(frames):
        t, s = i / max(1, frames - 1), i / fps
        p, a = Vector(path(t)), Vector(aim(t))
        d = (a - p).length
        if hand:
            def sway(k, f0):
                return sum(math.sin(2 * math.pi * f0 * m * s + ph[(k * 3 + j) % 12]) * w for j, (m, w) in enumerate(((1, 0.6), (2.3, 0.28), (5.1, 0.10))))
            p = p + Vector((sway(0, 0.23), sway(1, 0.19), sway(2, 0.27) * 0.7)) * d * 0.0035 * hand
            a = a + Vector((sway(2, 0.31), 0, sway(3, 0.37))) * d * 0.0030 * hand
        q = (a - p).to_track_quat("-Z", "Y")
        r = roll(t) if roll else 0.0
        if hand:
            r += math.sin(2 * math.pi * 0.17 * s + ph[5]) * 0.25 * hand
        e = (q.to_matrix() @ Matrix.Rotation(math.radians(r), 3, "Z")).to_euler("XYZ")
        if prev:
            e.make_compatible(prev)
        prev = e.copy()
        cam.location, cam.rotation_euler = p, e
        fr = start + i
        cam.keyframe_insert("location", frame=fr)
        cam.keyframe_insert("rotation_euler", frame=fr)
        if focus:
            v = focus(t)
            fd = v if isinstance(v, (int, float)) else (Vector(v) - p).dot((a - p).normalized())
            cam.data.dof.focus_distance = max(0.01, fd)
            cam.data.dof.keyframe_insert("focus_distance", frame=fr)
        if lens:
            cam.data.lens = lens(t)
            cam.data.keyframe_insert("lens", frame=fr)
    for idb in (cam, cam.data):
        if idb.animation_data:
            for fc in bm.fcurves(idb):
                for k in fc.keyframe_points:
                    k.interpolation = "LINEAR"
    return cam


def _now(cam, objs):
    s, c, lo, hi = size_of(objs)
    p = cam.location.copy()
    f = -(cam.rotation_euler.to_matrix() @ Vector((0, 0, 1)))
    d = max(0.01, (c - p).dot(f))
    return s, c, lo, hi, p, p + f * d, cam.data.dof.focus_distance


def _mix(a, b, t):
    return a.lerp(b, t)


# ------------------------------------------------------------------------------------------------ showcase


def push_in(cam, objs, start, frames, amount=0.30, to=None, kind="smooth", hand=0.0):
    """Closer by `amount` of the distance, ending on `to` (a point; the centre by default). The end of a story."""
    s, c, lo, hi, p, a, f = _now(cam, objs)
    tgt = Vector(to) if to is not None else a
    end = tgt + (p - a) * (1 - amount)
    return drive(cam, start, frames, lambda t: _mix(p, end, ease(t, kind)), lambda t: _mix(a, tgt, ease(t, kind)),
                 lambda t: f * (1 - ease(t, kind)) + ((tgt - end).length - (a - p).length + f) * ease(t, kind), hand=hand)


def arc(cam, objs, start, frames, degrees=35, rise=0.0, closer=0.0, kind="smooth", hand=0.0):
    """Part of an orbit: 25-45 degrees shows form and lets reflections travel; a full turn is a turntable. rise in
    subject sizes; closer as a share of the distance."""
    s, c, lo, hi, p, a, f = _now(cam, objs)
    v = p - a

    def path(t):
        e = ease(t, kind)
        q = Matrix.Rotation(math.radians(degrees * (e - 0.5)), 3, "Z") @ v
        return a + q * (1 - closer * e) + Vector((0, 0, rise * s * (e - 0.5)))

    return drive(cam, start, frames, path, lambda t: a, lambda t: f + (path(t) - a).length - v.length, hand=hand)


def slide(cam, objs, start, frames, amount=0.5, kind="drift", hand=0.0):
    """A lateral dolly with the lens square on: the foreground runs past, the background crawls. Put something close
    to the lens. amount in subject sizes."""
    s, c, lo, hi, p, a, f = _now(cam, objs)
    r = (a - p).cross(Vector((0, 0, 1))).normalized()
    return drive(cam, start, frames, lambda t: p + r * s * amount * (ease(t, kind) - 0.5), lambda t: a + r * s * amount * 0.72 * (ease(t, kind) - 0.5), lambda t: f, hand=hand)


def crane(cam, objs, start, frames, el0=62, el1=6, kind="settle", closer=0.12):
    """From above down to the product's own level: the plan first, then the presence."""
    s, c, lo, hi, p, a, f = _now(cam, objs)
    d = (p - a).length
    az = math.degrees(math.atan2((p - a).x, -(p - a).y))

    def path(t):
        e = ease(t, kind)
        return place_at(a, d * (1 + closer * (1 - e)), az, el0 + (el1 - el0) * e)

    return drive(cam, start, frames, path, lambda t: a, lambda t: f + (path(t) - a).length - d)


def skim(cam, objs, start, frames, p0, p1, dist=0.35, normal=None, kind="drift", fstop=5.6, lens=100):
    """A macro run along the surface from point p0 to p1 (use light.pick to choose them), `dist` subject sizes off it,
    slightly leaning into the direction of travel; focus rides on the surface."""
    s, c, lo, hi = size_of(objs)
    p0, p1 = Vector(p0), Vector(p1)
    n = Vector(normal).normalized() if normal else Vector((0, -1, 0.15)).normalized()
    cam.data.lens, cam.data.dof.aperture_fstop = lens, fstop
    go = (p1 - p0).normalized()
    return drive(cam, start, frames, lambda t: _mix(p0, p1, ease(t, kind)) + (n - go * 0.35).normalized() * dist * s, lambda t: _mix(p0, p1, ease(t, kind)), lambda t: _mix(p0, p1, ease(t, kind)))


def rack(cam, start, frames, near, far, at=0.45, take=0.8):
    """Pull focus from one point to another without moving: `take` seconds, starting at share `at` of the shot."""
    fps = bpy.context.scene.render.fps
    bpy.context.view_layer.update()
    o = cam.matrix_world.translation
    f = -(cam.matrix_world.to_3x3() @ Vector((0, 0, 1)))
    a, b = (Vector(near) - o).dot(f), (Vector(far) - o).dot(f)
    for i in range(frames):
        q = ease((i - at * frames) / max(1, take * fps))
        cam.data.dof.focus_distance = a + (b - a) * q
        cam.data.dof.keyframe_insert("focus_distance", frame=start + i)
    return cam


# ------------------------------------------------------------------------------------------------ reveals


def pull_out(cam, objs, start, frames, detail, close=0.22, kind="settle"):
    """Opens on a detail so close that nobody can name it, then backs away to the hero framing the camera has now."""
    s, c, lo, hi, p, a, f = _now(cam, objs)
    dt = Vector(detail)
    p0 = dt + (p - a).normalized() * (p - a).length * close
    return drive(cam, start, frames, lambda t: _mix(p0, p, ease(t, kind)), lambda t: _mix(dt, a, ease(t, kind)), lambda t: (dt - p0).length * (1 - ease(t, kind)) + f * ease(t, kind))


def rise_over(cam, objs, start, frames, drop=0.9, kind="settle"):
    """Starts below the edge of the table (or behind a foreground), rises until the product stands there."""
    s, c, lo, hi, p, a, f = _now(cam, objs)
    dn = Vector((0, 0, -drop * s))
    return drive(cam, start, frames, lambda t: p + dn * (1 - ease(t, kind)), lambda t: a + dn * 0.65 * (1 - ease(t, kind)), lambda t: f)


def snap_ramp(cam, objs, start, frames, degrees=110, closer=0.45):
    """The advert's signature: whips round, hangs on the product, leaves. Needs motion blur (shutter .5) and a set
    that holds from every angle."""
    s, c, lo, hi, p, a, f = _now(cam, objs)
    v = p - a

    def path(t):
        e = ease(t, "ramp")
        q = Matrix.Rotation(math.radians(degrees * (e - 0.47)), 3, "Z") @ v
        k = 1 - closer * math.exp(-((t - 0.5) / 0.22) ** 2)
        return a + q * k

    return drive(cam, start, frames, path, lambda t: a, lambda t: (path(t) - a).length - (v.length - f))


def reveal_light(lights, start, frames, order=None, gap=0.18, rise=0.5, kind="smooth", final=1.0, head=0.12):
    """The product comes out of the dark: lights fade up one after another. Give them in telling order: rim, edge,
    then key. Works with kit softboxes and lamps. gap and rise are shares of the shot. head: how
    far into its rise the first light already is, so that the clip never opens on a black frame (dark film: 0.2). Run light.meter first, at full light."""
    for n, ob in enumerate(order or lights):
        for i in range(frames):
            q = ease((i / max(1, frames - 1) - n * gap + head) / rise, kind) * final
            _level(ob, q, start + i)
    return lights


def dim(lights, frames, level):
    """Key any lamp or light card over time: level(f) gives 0-1 of the brightness it has now. dim(rims, range(1, 97),
    lambda f: 1 - f / 96) fades rims out as the sun comes up."""
    for ob in lights if isinstance(lights, (list, tuple)) else [lights]:
        for f in frames:
            _level(ob, level(f), f)


def cut_list(shots, lights=None, streak=None, apart=1000):
    """Several cameras in one set, each shot in its own block of frames, so motion blur and keys never cross a cut.
    shots: [{'sec': 1.5, 'lens': 100, 'fstop': 22, 'move': f}]; f(t), t 0-1, returns {'at': (az, el, dist), 'aim': (x, y, z)} and,
    when wanted, 'roll' (degrees), 'light': {name: level} (names of `lights`; one left out is off), 'streak': s
    (slides the card `streak`, see `light.streak`), 'focus' (metres), 'set': g, where g(frame) keys anything else.
    Returns [(camera, frame), ...] in film order, for `render_cuts`. Meter before calling it."""
    from .light import streak as stand

    fps, rows = bpy.context.scene.render.fps, []
    for i, sh in enumerate(shots):
        n, base = max(2, round(sh["sec"] * fps)), (i + 1) * apart
        c = bm.camera((0, -1, 0.1), (0, 0, 0), sh.get("lens", 85), fstop=sh.get("fstop", 16), name=f"Cut {i + 1}")
        c.rotation_mode = "QUATERNION"
        for j in range(-1, n + 1):  # one frame beyond each end: motion blur needs a neighbour
            f, q = base + j, sh["move"](min(1.0, max(0.0, j / (n - 1))))
            az, el, dist = q["at"]
            aim = Vector(q["aim"])
            c.location = place_at(aim, dist, az, el)
            r = (aim - c.location).to_track_quat("-Z", "Y") @ Matrix.Rotation(math.radians(q.get("roll", 0)), 3, "Z").to_quaternion()
            c.rotation_quaternion = -r if c.rotation_quaternion.dot(r) < 0 else r
            c.data.dof.focus_object = None
            c.data.dof.focus_distance = q.get("focus", dist)
            c.keyframe_insert("location", frame=f)
            c.keyframe_insert("rotation_quaternion", frame=f)
            c.data.dof.keyframe_insert("focus_distance", frame=f)
            for name, ob in (lights or {}).items():
                _level(ob, q.get("light", {}).get(name, 0.0), f)
            if streak is not None and "streak" in q:
                stand(streak, c.location, aim, q["streak"])
                streak.keyframe_insert("location", frame=f)
                streak.keyframe_insert("rotation_euler", frame=f)
            if "set" in q:
                q["set"](f)
        rows += [(c, base + j) for j in range(n)]
    return rows


def render_cuts(rows, folder, every=1, lane=0, lanes=1, only=None):
    """Render a `cut_list` to 0001.png, 0002.png ... in film order. Frames that exist are kept, so a stopped render goes on
    where it was. every=2 for a moving draft; lane/lanes splits the work over processes; only: frame numbers, for a board."""
    os.makedirs(folder, exist_ok=True)
    pick_ = [n for n in range(1, len(rows) + 1) if (n in only if only else (n - 1) % every == 0)][lane::lanes]
    for n in pick_:
        path = os.path.join(folder, f"{n:04d}.png")
        if not os.path.exists(path):
            bpy.context.scene.camera = rows[n - 1][0]
            bm.render_still(path, rows[n - 1][1])
    return len(pick_)


def _level(ob, q, frame):
    if ob.type == "LIGHT":
        if "kit_power" not in ob:
            ob["kit_power"] = ob.data.energy
        ob.data.energy = ob["kit_power"] * q
        ob.data.keyframe_insert("energy", frame=frame)
        return
    nt = ob.active_material.node_tree
    em = bm.node(nt, "EMISSION")
    dim = nt.nodes.get("kit_dim")
    if dim is None:
        dim = nt.nodes.new("ShaderNodeMath")
        dim.name, dim.operation = "kit_dim", "MULTIPLY"
        ln = em.inputs[1].links
        if ln:
            nt.links.new(ln[0].from_socket, dim.inputs[0])
        else:
            dim.inputs[0].default_value = em.inputs[1].default_value
        nt.links.new(dim.outputs[0], em.inputs[1])
    dim.inputs[1].default_value = q
    dim.inputs[1].keyframe_insert("default_value", frame=frame)


def sweep_light(light, objs, start, frames, az0=-110, az1=80, el=30, dist=1.8, kind="smooth", cam=None, span=None):
    """Carry one long softbox round the product: the highlight crosses it while the camera barely moves.
    cam: find where the product's front mirrors the light into this lens and travel `span` degrees centred there, so
    the line of light is on the product for the whole move (span None: 30 degrees for a flat face, more for a round one). Without it (az0 to az1) a flat face flashes once."""
    s, c, lo, hi = size_of(objs)
    if cam:
        x0, y0, x1, y1 = screen_box(cam, objs)
        for v in (0.4, 0.3, 0.55, 0.7):
            hit = pick(cam, (x0 + x1) / 2, y0 + (y1 - y0) * v, objs)
            if hit:
                d = aim_reflection(cam, hit[0], hit[1], 1.0) - hit[0]
                mid = math.degrees(math.atan2(d.x, -d.y))
                el = max(4.0, math.degrees(math.asin(max(-1, min(1, d.z)))))
                if span is None:
                    a, b = [pick(cam, x0 + (x1 - x0) * q, y0 + (y1 - y0) * v, objs) for q in (0.2, 0.8)]
                    span = 30 + (math.degrees(a[1].angle(b[1])) if a and b else 20)
                sign = 1 if az1 >= az0 else -1
                az0, az1 = mid - sign * span / 2, mid + sign * span / 2
                break
    prev = None
    for i in range(frames):
        e = ease(i / max(1, frames - 1), kind)
        light.location = place_at(c, dist * s, az0 + (az1 - az0) * e, el)
        bm.look_at(light, c)
        if prev:
            light.rotation_euler.make_compatible(prev)
        prev = light.rotation_euler.copy()
        light.keyframe_insert("location", frame=start + i)
        light.keyframe_insert("rotation_euler", frame=start + i)
    return light


def wipe(ob, cam, start, frames, axis=None, kind="smooth", travel=2.2):
    """Something close to the lens (a panel, a leaf, a hand of cloth) slides off and uncovers the shot. Stands `ob`
    where it already covers the frame; it leaves sideways by `travel` frame widths."""
    bpy.context.view_layer.update()
    d = (ob.matrix_world.translation - cam.matrix_world.translation).length
    r = cam.matrix_world.to_3x3() @ Vector((1, 0, 0)) if axis is None else Vector(axis)
    w = d * cam.data.sensor_width / cam.data.lens
    p = ob.location.copy()
    for i in range(frames):
        ob.location = p + r * w * travel * ease(i / max(1, frames - 1), kind)
        ob.keyframe_insert("location", frame=start + i)
    return ob


# ------------------------------------------------------------------------------------------------ checks


def grain(cam, objs):
    """Do the scans have enough pixels where the lens is sharp? For the ground just in front of the product: image
    pixels per metre against the scan's. Under 1 the surface looks smeared at full size: use a smaller `size`, a 4K
    scan, or more `fine`."""
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    x0, y0, x1, y1 = screen_box(cam, objs)
    tr, br, bl, tl = [cam.matrix_world @ q for q in cam.data.view_frame(scene=sc)]
    o, out = cam.matrix_world.translation, {}
    across = sc.render.resolution_x / ((tr - tl).length / ((tr + bl) / 2 - o).length)
    for u in (0.12, 0.5, 0.88):
        p = bl.lerp(br, u).lerp(tl.lerp(tr, u), max(0.02, y0 - 0.05))
        hit = sc.ray_cast(dg, o, (p - o).normalized())
        mats = [m for m in (hit[4].data.materials if hit[0] and hit[4].type == "MESH" else []) if m and "px_per_m" in m]
        if mats:
            out[mats[0].name] = round(mats[0]["px_per_m"] / (across / (hit[1] - o).length), 2)
    return out


def coverage(cam, objs, details=((0.4, 0.75), (0.6, 0.3)), start=1, seconds=(1.6, 1.6, 1.3, 3.0), side=1, close=0.27, hand=0.0):
    """One finished still becomes a four-shot film with hard cuts: a macro of the first detail, a low medium from the other side, a macro of the second detail from above, then the hero framing, held longest. details: two points, or two (u, v) spots of the product's box in the hero frame. Every move travels the same way on screen, so the cuts carry. side: 1 or -1, which way. Returns [(camera, first frame, frames, name)] and sets the cuts and the frame range."""
    s, c, lo, hi, p, a, f = _now(cam, objs)
    fps, D, v = bpy.context.scene.render.fps, (p - a).length, (p - a).normalized()
    box = screen_box(cam, objs)
    pts = []
    for q in details:
        if len(q) == 2:
            h = None
            for ring in range(13):  # thin parts are easy to miss: take the product's surface nearest to the spot
                for k in range(max(1, ring * 6)):
                    w = 2 * math.pi * k / max(1, ring * 6)
                    u, v2 = q[0] + ring * 0.02 * math.cos(w), q[1] + ring * 0.02 * math.sin(w)
                    h = h or pick(cam, box[0] + (box[2] - box[0]) * u, box[1] + (box[3] - box[1]) * v2, objs)
                if h:
                    break
            if not h:
                raise ValueError(f"coverage: no product near the spot {tuple(q)}; choose another")
            q = h[0]
        pts.append(Vector(q))
    az0, el0 = math.degrees(math.atan2(v.x, -v.y)), math.degrees(math.asin(v.z))
    n = [max(8, round(x * fps)) for x in seconds]
    first = [start + sum(n[:i]) for i in range(4)]

    def twin(name, lens, fstop):
        k = cam.copy()
        k.data = cam.data.copy()
        k.name, k.animation_data_clear(), k.data.animation_data_clear()
        k.name = name
        bpy.context.scene.collection.objects.link(k)
        k.data.shift_x = k.data.shift_y = 0
        k.data.lens, k.data.dof.aperture_fstop = lens, fstop
        return k

    L = cam.data.lens

    def around(name, k, i, at, dist, az, el, turn, lens, fstop, nearer):
        d = D * dist * lens / L

        def path(t):
            e = ease(t, "drift")
            return place_at(at, d * (1 - nearer * e), az + side * turn * (e - 0.5), el)
        drive(k, first[i], n[i], path, lambda t: at, lambda t: at, hand=hand, seed=i)
        return (k, first[i], n[i], name)
    out = [around("macro 1", twin("Shot 1", 100, 11), 0, pts[0], close, az0 - side * 22, max(4, el0), 16, 100, 11, 0.06),
           around("low medium", twin("Shot 2", L, cam.data.dof.aperture_fstop), 1, a.lerp(pts[0], 0.25), 0.76, az0 + side * 26, max(2.0, el0 * 0.35), 12, L, cam.data.dof.aperture_fstop, 0.05),
           around("macro 2", twin("Shot 3", 100, 11), 2, pts[1], close * 1.15, az0 - side * 8, el0 + 24, 14, 100, 11, 0.10)]
    push_in(cam, objs, first[3], n[3], 0.09, kind="settle", hand=hand)
    out.append((cam, first[3], n[3], "hero"))
    bm.cuts([(k, f0) for k, f0, _n, _q in out], end=first[3] + n[3] - 1)
    return out


def audit(cam, objs, start, frames, step=6):
    """What a board would show, in numbers: does the product leave the frame, does the lens pass through anything,
    does it look past the edge of the set (past_set: share of the frame that is bare world; right outdoors only),
    how much of the frame it spans, how far the picture really moves. Read it before rendering."""
    sc = bpy.context.scene
    was = sc.frame_current
    out, boxes = {"cut": [], "through": [], "past_set": []}, []
    prev = None
    dg = None
    for f in list(range(start, start + frames, step)) + [start + frames - 1]:
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        x0, y0, x1, y1 = screen_box(cam, objs)
        boxes.append((x0, y0, x1, y1))
        if min(x0, y0) <= 0 or max(x1, y1) >= 1:
            out["cut"].append(f)
        o = cam.matrix_world.translation.copy()
        if prev is not None and (o - prev).length > 1e-6:
            hit = sc.ray_cast(dg, prev, (o - prev).normalized(), distance=(o - prev).length)
            if hit[0]:
                out["through"].append((f, hit[4].name))
        prev = o
        tr, br, bl, tl = [cam.matrix_world @ q for q in cam.data.view_frame(scene=sc)]
        miss = 0
        for i in range(9):
            for j in range(6):
                p = bl.lerp(br, i / 8).lerp(tl.lerp(tr, i / 8), j / 5)
                miss += not sc.ray_cast(dg, o, (p - o).normalized())[0]
        if miss:
            out["past_set"].append((f, round(miss / 54, 2)))
    sc.frame_set(was)
    a, b = boxes[0], boxes[-1]
    out["span"] = [round(max(q[2] - q[0], q[3] - q[1]), 2) for q in (a, boxes[len(boxes) // 2], b)]
    out["moved"] = round(max(abs(p - q) for p, q in zip(a, b)), 2)
    c = size_of(objs)[1]
    v = []
    for f in (start, start + frames - 1):
        sc.frame_set(f)
        v.append(cam.matrix_world.translation - c)
    sc.frame_set(was)
    out["turned"] = round(math.degrees(v[0].angle(v[1])), 1)
    if out["moved"] < 0.04 and out["turned"] < 12:
        lit = any(("kit_dim" in n.name) for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes) or any(
            q.animation_data and q.animation_data.action and not q.visible_camera for q in sc.objects if q.type == "MESH")
        out["warn"] = "only the light moves: add a slow push_in of .08-.12 so the shot also breathes" if lit else (
            "the frame hardly changes: make the move bigger or let something happen")
    return out
