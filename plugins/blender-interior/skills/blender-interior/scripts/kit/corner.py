"""corner: a room that is really there. Walls with thickness and a window cut in them, a frame with panes, a sill, a worktop, shelves and things standing
about; a garden photo outside, seen and lighting ONLY through the window; a low sun through the same opening. Nothing lights the product from the front.
assets: polyhaven:studio_garden polyhaven:garden_nook polyhaven:plastered_wall_04"""
import math
import bpy, bm
import numpy as np
from mathutils import Vector, Matrix
from . import light, props, room, sets, shade

Mat = shade.Mat


def C(h):
    """a hex colour as linear r, g, b"""
    return tuple(bm.srgb(h))[:3]


SKY = dict(garden=("studio_garden", .345), nook=("garden_nook", .42))


# ---------------------------------------------------------------- things
def thing(aid, loc, turn=0, h=None, tilt=None):
    """a scanned thing standing on its own lowest point at loc. h: height in metres (its real one)"""
    ms = props.model(aid, h, loc, turn); r = ms[0]
    while r.parent: r = r.parent
    if tilt: r.rotation_euler.x, r.rotation_euler.y = (math.radians(a) for a in tilt)
    bpy.context.view_layer.update(); lo = min(float(points(o)[:, 2].min()) for o in ms); r.location.z += loc[2] - lo; bpy.context.view_layer.update(); return ms


def points(o):
    """an object's vertices in the world, as rows: the real lowest point, where a turned bounding box lies"""
    n = len(o.data.vertices); a = np.empty(n*3, np.float32); o.data.vertices.foreach_get("co", a); m = np.array(o.matrix_world); return a.reshape(n, 3) @ m[:3, :3].T + m[:3, 3]


def loose(aid, spots, h):
    """the pieces of a scanned group (fruit, stones), each stood on its own body. spots: [(x, y, z, turn)], one piece each; the rest are left out.
    A group stands on whatever hangs lowest, often one drooping stem, and every fruit in it floats. Pieces that stand upright go first."""
    ms = props.model(aid, h, (0, 0, 0), 0); bpy.context.view_layer.update(); L = []
    for o in ms:
        P = points(o); c = np.median(P[:, :2], 0); d = np.linalg.norm(P[:, :2] - c, axis=1); body = P[d < np.percentile(d, 70)]; L.append((round(float(body[:, 2].min() - P[:, 2].min()), 5), o.name, o, c, float(body[:, 2].min())))
    L.sort(key=lambda q: q[:2]); out = []
    for (droop, _, o, c, low), (x, y, z, tn) in zip(L, spots):
        o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(tn), 4, "Z") @ Matrix.Translation((-c[0], -c[1], -low - .0003)) @ o.matrix_world; bpy.context.view_layer.update(); P = points(o)
        print("LOOSE", o.name, "droop mm", round(droop*1000, 2), "low mm over its spot", round((float(P[:, 2].min()) - z)*1000, 2), "wide mm", [round(float(v)*1000) for v in np.ptp(P, axis=0)], flush=True); out.append(o)
    for _, _, o, _, _ in L[len(spots):]: bpy.data.objects.remove(o)
    return out


def paint(name="Old paint", base="#e4ddcf", under="#8d7a63", rough=.40, worn=.5):
    """wood painted by hand more than once: brush lines along it, a skin that is never level, grime where nobody wipes, the wood showing at a few edges"""
    m = Mat(name); v = m.coord(); brush = m.noise(m.coord((900, 900, 14)), 1., 3, .6); wave = m.noise(v, 22, 3); big = m.noise(v, 5, 3)
    ao = m.n("AmbientOcclusion", samples=6); ao.inputs["Distance"].default_value = .022; grime = m.f("MULTIPLY", m.remap(ao.outputs["AO"], .75, .30), m.remap(m.noise(v, 30, 4), .30, .70))
    b = C(base); col = m.mix(m.remap(big, .3, .7), tuple(x*.90 for x in b), b); col = m.mix(m.f("MULTIPLY", grime, .55), col, C("#6b5d4a"))
    gm = m.n("NewGeometry"); edge = m.remap(gm.outputs["Pointiness"], .53, .60); chip = m.f("MULTIPLY", m.f("MULTIPLY", edge, m.remap(m.noise(v, 60, 5, .65), .54, .60)), worn); col = m.mix(chip, col, C(under))
    h = m.f("ADD", m.f("MULTIPLY", brush, .35), m.f("ADD", wave, m.f("MULTIPLY", chip, -1.5)))
    return m.done(m.bsdf(col, m.f("ADD", rough, m.f("MULTIPLY", m.f("SUBTRACT", big, .5), .25)), m.bump(h, .00035, .8), Specular_IOR_Level=.45))


def limewash(name="Limewash", base="#c9bda8", size=1.5, bump=1.0):
    """a plastered wall: the scan's relief, broken by clouds of tone wider than the scan's tile so it never repeats"""
    m = bpy.data.materials.get(name) or shade.scan(name, "plastered_wall_04", size, tint=base, bump=bump, rough=.05)
    nt = m.node_tree; p = bm.node(nt, "BSDF_PRINCIPLED"); ln = p.inputs["Base Color"].links
    if ln and not nt.nodes.get("clouds"):
        src = ln[0].from_socket; N, L = nt.nodes, nt.links; tc = N.new("ShaderNodeNewGeometry"); a = N.new("ShaderNodeTexNoise"); a.name = "clouds"; a.inputs["Scale"].default_value = 1.9; a.inputs["Detail"].default_value = 6; a.inputs["Roughness"].default_value = .62; L.new(tc.outputs["Position"], a.inputs["Vector"])
        r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value, r.inputs["From Max"].default_value, r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = .32, .68, .80, 1.10; L.new(a.outputs[0], r.inputs["Value"])
        k = N.new("ShaderNodeVectorMath"); k.operation = "SCALE"; L.new(src, k.inputs[0]); L.new(r.outputs[0], k.inputs["Scale"]); L.new(k.outputs[0], p.inputs["Base Color"])
    return m


def pane(name="Window glass"):
    """old float glass: it lets everything through, mirrors at a slant, bends a little, and nobody has cleaned its corners"""
    m = Mat(name); v = m.coord(); t = m.n("BsdfTransparent"); t.inputs[0].default_value = (.94, .965, .95, 1); g = m.n("BsdfGlossy"); g.inputs["Roughness"].default_value = .01; m.L.new(m.bump(m.noise(v, 5, 2), .0016, 1.), g.inputs["Normal"])
    fr = m.n("Fresnel"); fr.inputs[0].default_value = 1.5; lp = m.n("LightPath"); a = m.n("MixShader"); m.set(a.inputs[0], m.f("MULTIPLY", fr.outputs[0], m.f("SUBTRACT", 1., lp.outputs["Is Shadow Ray"]))); m.L.new(t.outputs[0], a.inputs[1]); m.L.new(g.outputs[0], a.inputs[2])
    d = m.n("BsdfTranslucent"); d.inputs[0].default_value = (.8, .78, .72, 1); film_ = m.f("ADD", .012, m.f("MULTIPLY", m.remap(m.noise(v, 7, 6, .7), .50, .80), .07)); b = m.n("MixShader"); m.set(b.inputs[0], film_); m.L.new(a.outputs[0], b.inputs[1]); m.L.new(d.outputs[0], b.inputs[2]); return m.done(b.outputs[0])


# ---------------------------------------------------------------- the shell
def wall_hole(name, x0, x1, z0, z1, hole, depth, mat, step=.03, r=.012, wave=.0026, seed=0):
    """a plastered wall in the plane y = 0, its room side towards -Y, with a window opening whose edge is rounded by the plasterer's float"""
    hx0, hx1, hz0, hz1 = hole; ex = lambda e: (hx0 - e, hx1 + e, hz0 - e, hz1 + e); a0, a1, c0, c1 = ex(r); ax = lambda lo, hi, *cut: np.unique(np.round(np.concatenate([np.arange(lo, hi, step), [hi], cut]), 5))
    xs, zs = ax(x0, x1, a0, a1), ax(z0, z1, c0, c1); X, Z = np.meshgrid(xs, zs); dy = wave*(sets.fbm(X*2.1 + 9, Z*2.1 + 9, 4, seed) - .5)*2 + .0009*(sets.fbm(X*11 + 9, Z*11 + 9, 3, seed + 1) - .5)*2
    V = [tuple(p) for p in np.stack([X, dy, Z], -1).reshape(-1, 3)]; n = len(xs); F = []
    for j in range(len(zs) - 1):
        for i in range(n - 1):
            cx, cz = (xs[i] + xs[i + 1])/2, (zs[j] + zs[j + 1])/2
            if not (a0 < cx < a1 and c0 < cz < c1): k = j*n + i; F.append((k, k + 1, k + n + 1, k + n))
    xi = [i for i, x in enumerate(xs) if a0 - 1e-6 <= x <= a1 + 1e-6]; zi = [j for j, z in enumerate(zs) if c0 - 1e-6 <= z <= c1 + 1e-6]
    loop = [(i, zi[0]) for i in xi] + [(xi[-1], j) for j in zi[1:]] + [(i, zi[-1]) for i in xi[-2::-1]] + [(xi[0], j) for j in zi[-2:0:-1]]; prev = [j*n + i for i, j in loop]
    for e, y in [(r*(1 - math.sin(a)), r*(1 - math.cos(a))) for a in (.4, .8, 1.2, math.pi/2)] + [(0, y) for y in np.linspace(.03, depth, 8)]:
        q0, q1, p0, p1 = ex(e); base = len(V)
        for i, j in loop: V.append((min(max(xs[i], q0), q1), y + .0012*math.sin(xs[i]*31 + zs[j]*23)*(y > r), min(max(zs[j], p0), p1)))
        cur = list(range(base, base + len(loop))); F += [(prev[k], prev[(k + 1) % len(loop)], cur[(k + 1) % len(loop)], cur[k]) for k in range(len(loop))]; prev = cur
    ob = props.mesh(name, V, F, mat); bm.smooth(ob, 60); return ob


def flat(name, x0, x1, y0, y1, step, mat, wave=.002, seed=0):
    """a wall, floor or ceiling as a sheet, a little out of true: lies in x, y"""
    xs, ys = np.linspace(x0, x1, max(2, int((x1 - x0)/step))), np.linspace(y0, y1, max(2, int((y1 - y0)/step))); X, Y = np.meshgrid(xs, ys); Z = wave*(sets.fbm(X*2 + 5, Y*2 + 5, 3, seed) - .5)*2; n = len(xs)
    return props.mesh(name, [tuple(p) for p in np.stack([X, Y, Z], -1).reshape(-1, 3)], [(j*n + i, j*n + i + 1, (j + 1)*n + i + 1, (j + 1)*n + i) for j in range(len(ys) - 1) for i in range(n - 1)], mat)


def window(x0, x1, z0, z1, mat, bars=(0, 2), leaves=2, ajar=0, metal=None):
    """a wooden casement window filling the opening, its room face at y = 0: outer frame, sashes with rails and glazing bars, panes, a turning handle. ajar: degrees the right sash stands open into the room"""
    out = []; B = lambda a, b, w, d, r=.004, side=(1, 0, 0): out.append(room.beam("Frame", a, b, w, d, r=r, mat=mat, side=side)) or out[-1]; f, dp = .050, .070; y = dp/2
    for x in (x0 + f/2, x1 - f/2): B((x, y, z0), (x, y, z1), f, dp)
    for z in (z0 + f/2, z1 - f/2): B((x0, y, z), (x1, y, z), dp - .004, f, side=(0, 1, 0))
    w = (x1 - x0 - 2*f + .004)/leaves; g = pane(); s, t = .046, .044
    for k in range(leaves):
        a, b = x0 + f - .002 + k*w, x0 + f - .002 + (k + 1)*w; lo, hi = z0 + f - .004, z1 - f + .004; mine = len(out); yy = .006
        for x in (a + s/2 + .001, b - s/2 - .001): B((x, yy, lo), (x, yy, hi), s, t, .005)
        for z, q in ((lo + .032, .064), (hi - s/2, s)): B((a + s - .003, yy, z), (b - s + .003, yy, z), t - .003, q, .005, (0, 1, 0))
        for i in range(bars[1]): z = lo + (hi - lo)*(i + 1)/(bars[1] + 1); B((a + s - .004, yy, z), (b - s + .004, yy, z), .030, .021, .005, (0, 1, 0))
        for i in range(bars[0]): x = a + (b - a)*(i + 1)/(bars[0] + 1); B((x, yy, lo + .05), (x, yy, hi - .04), .021, .029, .005)
        gl = flat("Pane", a + .02, b - .02, lo + .02, hi - .02, .05, g, .0004, 3 + k); gl.rotation_euler.x = math.pi/2; gl.location.y = yy + .008; out.append(gl)
        if k == leaves - 1 and metal:
            hz = mix(lo, hi, .42); hx = a + .022; pl = props.block("Handle plate", .020, .003, .072, .003, .0008, metal, z=hz - .036); pl.location = (hx, yy - t/2 - .001, 0); st = props.lathe("Handle stem", [(0, 0), (.0062, 0), (.0052, .010), (.0052, .026), (0, .027)], metal, 40, 1); st.rotation_euler.x = math.pi/2; st.location = (hx, yy - t/2 - .002, hz)
            lv = room.beam("Handle lever", (hx, yy - t/2 - .024, hz + .008), (hx + .004, yy - t/2 - .029, hz - .098), .013, .0085, .010, .007, r=.0035, mat=metal); out += [pl, st, lv]
        if ajar and k == leaves - 1:
            piv = bpy.data.objects.new("Hinge", None); bpy.context.scene.collection.objects.link(piv); piv.location = (b, 0, 0); bpy.context.view_layer.update()
            for o in out[mine:]: o.parent = piv; o.matrix_parent_inverse = piv.matrix_world.inverted()
            piv.rotation_euler.z = math.radians(ajar)
    return out
def mix(a, b, t):
    return a + (b - a)*t


def move(objs, loc, turn=0):
    """put a group built at the origin somewhere else, by a parent"""
    e = bpy.data.objects.new("Group", None); bpy.context.scene.collection.objects.link(e); s = set(objs); bpy.context.view_layer.update()
    for o in objs:
        if o.parent is None: o.parent = e
        elif o.parent not in s and o.parent.parent is None: o.parent.parent = e
    e.location, e.rotation_euler.z = loc, math.radians(turn); return objs


# ---------------------------------------------------------------- the room
class Corner:
    """A kitchen worktop under a window (or a table near one). Three calls: swap(on), sunlight(k), base(); and expose(at, objs, mid) that sets
    the daylight so that the film's exposure stays where the studio put it.
    win: x0, x1, z0, z1 of the opening. yw: the wall's room face. sun: (elevation, azimuth from straight ahead, + to the right). fill: a second window, far behind the camera on the right."""
    def __init__(self, top, wall="#c9bda8", win=(-.66, .42, .15, 1.33), yw=.46, front=-.40, left=-1.15, right=2.3, thick=.27, sky="garden", sun=(38, -28), sunk=4600, sunp=17., level=1., seen=.55, fill=.10, tiles=None, tile=(.10, .10), bond=0., ajar=0, frame="#e4ddcf", bars=(0, 2), sill=None, leaves=None, clean=.45, floor="#5b4632", counter=True, extra=(), side=False, tz=None, door="#59605a", turn=None):
        S = bpy.context.scene; (None if S.world else bm.world_colour((.80, .88, 1.), .30)); before = set(bpy.data.objects); self.sweep = bpy.data.objects.get("Backdrop"); W = limewash("Wall", wall); P = paint(base=frame); brass = shade.metal("Aged brass", (.60, .47, .27), .34, tooth=.6)
        x0, x1, z0, z1 = win; FL, CE = -.92, 1.72; BACK = -2.9
        yb = yw; yw = 0. if side else yw; mark = set(bpy.data.objects)                                # side: the window is in the LEFT wall and win's x runs along y; the wall behind the product is whole
        w = wall_hole("Window wall", *((BACK, yb + .02) if side else (left, right)), FL, CE, win, thick, W); w.location.y = yw
        for q in window(x0, x1, z0, z1, P, bars, 2, ajar, brass):
            if q.parent is None: q.location.y += yw + thick*.62
            elif not q.parent.get("moved"): q.parent.location.y += yw + thick*.62; q.parent["moved"] = 1
        sb = props.block("Sill board", x1 - x0 + .09, thick*.62 + .045, .026, .006, .004, sill or P, z=z0 - .022); sb.location = ((x0 + x1)/2, yw + (thick*.62 - .045)/2 + .001, 0); self.sill = z0 + .004
        self.M = Matrix.Translation((left, 0, 0)) @ Matrix.Rotation(math.pi/2, 4, "Z") if side else Matrix.Identity(4); po = self.portal(win, yw + thick + .02)
        if side:
            bpy.context.view_layer.update()
            for o in [o for o in bpy.data.objects if o not in mark and o.parent is None]: o.matrix_world = self.M @ o.matrix_world
        yw = yb; L_ = flat("Whole wall", left, right, FL, CE, .05, W, .003, 4) if side else flat("Left wall", BACK, yw + .02, FL, CE, .05, W, .003, 4); L_.rotation_euler = (math.pi/2, 0, 0 if side else math.pi/2); L_.location = (0, yw, 0) if side else (left, 0, 0)
        R_ = flat("Right wall", BACK, yw + .02, FL, CE, .2, W, .003, 5); R_.rotation_euler = (math.pi/2, 0, math.pi/2); R_.location.x = right
        K_ = flat("Back wall", left, right, FL, CE, .2, W, .003, 6); K_.rotation_euler = (math.pi/2, 0, 0); K_.location.y = BACK
        ce = flat("Ceiling", left, right, BACK, yw + .02, .2, limewash("Ceiling paint", "#ddd6ca"), .003, 7); ce.location.z = CE
        wm = Mat("Floor"); v = wm.coord((1, 1, 1)); wm.done(wm.bsdf(wm.mix(wm.noise(wm.coord((3, 40, 1)), 1, 4), tuple(x*.7 for x in C(floor)), C(floor)), .45)); fl = flat("Floor", left, right, BACK, yw + .02, .2, wm.m, .001, 8); fl.location.z = FL
        if counter and callable(top): self.top = top(left + .002, right - .002, front, yw)
        elif counter:
            t = props.block("Worktop", right - left - .004, yw - front - .002, .038, r=.006, edge=.004, mat=top, z=-.038); t.location = ((left + right)/2, (yw + front)/2, 0)
        if counter:
            cm = paint("Cupboard paint", door, "#8a7358", .42, .6); n = 6; cw = (right - left)/n
            for i in range(n): d = props.block("Cupboard door", cw - .006, .022, .70, .003, .002, cm, z=-.76); d.location = (left + (i + .5)*cw, front + .045, 0)
        if tiles: tw = sets.tile_wall(yw - .009, (left - .02, right), (0.002, tz or z0 - .024), tile, .0032, tiles, bond, 3, 1.0)
        # --- light: the garden outside, only through the hole
        aid, u = SKY[sky]; u = turn if turn is not None else u; ph = light.photo_room(aid, u, level, .55, (1, 1, 1), clean, seen); self.fac, self.ph, self.lev = ph["share"], ph, ph["strength"].default_value; self.fac.default_value = 0
        el, az = (math.radians(a) for a in sun); to = Vector((math.cos(el)*math.sin(az), math.cos(el)*math.cos(az), math.sin(el))); self.sun, self.way = bm.sun(sun[0], sun[1] % 360, sunp, .55, sunk); self.sp = sunp
        if leaves: bm.leaf_canopy(self.way, **leaves)
        fd = bpy.data.lights.new("Far window", "AREA"); fd.shape, fd.size, fd.size_y, fd.energy, fd.color = "RECTANGLE", .9, 1.3, 100*fill, bm.kelvin(6200); self.fill = bpy.data.objects.new("Far window", fd); S.collection.objects.link(self.fill); self.fill.location = (1.7, BACK + .1, .75); self.fill.rotation_euler = (Vector((0, 0, .1)) - self.fill.location).to_track_quat("-Z", "Y").to_euler(); self.fp = fd.energy; self.fill.visible_camera = False
        self.objs = [o for o in bpy.data.objects if o not in before] + list(extra); self.k = 0.; self.on = False; self.gain = 1.; self.bg = bm.node(S.world.node_tree, "BACKGROUND"); self.swap(False)
        print("CORNER", sky, "objects", len(self.objs), flush=True)
    def portal(self, win, y):
        x0, x1, z0, z1 = win; pd = bpy.data.lights.new("Portal", "AREA"); pd.shape, pd.size, pd.size_y = "RECTANGLE", x1 - x0, z1 - z0; pd.cycles.is_portal = True; po = bpy.data.objects.new("Portal", pd); bpy.context.scene.collection.objects.link(po); po.location = ((x0 + x1)/2, y, (z0 + z1)/2); po.rotation_euler = (-math.pi/2, 0, 0); return po
    def by_window(self, objs):
        """things built as if the window wall were straight ahead (its room face at y = 0), carried to where the window is"""
        bpy.context.view_layer.update()
        top = set()
        for o in objs:
            while o.parent: o = o.parent
            top.add(o)
        for o in top: o.matrix_world = self.M @ o.matrix_world
        return self.add(objs)
    def add(self, objs): self.objs += list(objs); return objs
    def base(self): pass
    def swap(self, on):
        self.on = on
        for o in self.objs: o.hide_render = not on
        if self.sweep: self.sweep.hide_render = on
        self.fac.default_value = 1.*on
    def sunlight(self, k):
        g = self.gain; self.k = k; self.sun.data.energy = self.sp*g*k; self.fill.data.energy = self.fp*g*k; self.ph["strength"].default_value = self.lev*g*k
    def expose(self, at, aim, lens, objs, mid=.34, high=1.1, scene=6., lights=()):
        """one test exposure at the place's own camera: how much daylight would put the product at mid under the exposure the studio chose"""
        vs = bpy.context.scene.view_settings; ev = vs.exposure; self.swap(True); self.sunlight(1); [setattr(q, "hide_render", True) for q in lights]; from . import cam
        me = bm.camera(cam.place_at(Vector(aim), at[2], at[0], at[1]), aim, lens, fstop=16, name="Place meter"); got = light.meter(me, objs, mid, high=high, scene=scene, apply=False)
        self.gain *= 2**(got["ev"] - ev); print("EXPOSE", got, "studio ev", round(ev, 2), "gain", round(self.gain, 3), flush=True); self.swap(False); self.sunlight(0); [setattr(q, "hide_render", False) for q in lights]


def crumbs(n, at, spread, mat, seed=0, size=(.0004, .0036), clear=(), z=0., clump=.6):
    """what falls off food and nobody wiped: many tiny, a few large, thick near the thing and thin away from it. clear: [(x, y, r)] kept free"""
    import bmesh
    r = np.random.default_rng(seed); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=1, radius=1.); S = np.array([v.co for v in b.verts]); T = [tuple(v.index for v in f.verts) for f in b.faces]; b.free(); V, F = [], []; made = 0
    while made < n:
        a, d = r.uniform(0, 2*math.pi), spread*abs(r.normal())**(1 + clump*.5); x, y = at[0] + d*math.cos(a), at[1] + d*math.sin(a)
        if any(math.hypot(x - q[0], y - q[1]) < q[2] for q in clear): made += .2; continue
        s = size[0] + (size[1] - size[0])*r.uniform()**5; P = S*(1 + r.normal(0, .22, S.shape))*s*np.array([1, r.uniform(.6, 1), r.uniform(.45, .8)]); q = r.uniform(0, 6.28); P[:, :2] = P[:, :2] @ np.array([[math.cos(q), -math.sin(q)], [math.sin(q), math.cos(q)]]); P[:, 2] -= P[:, 2].min() + s*.08
        k = len(V); V += [tuple(p + np.array((x, y, z))) for p in P]; F += [tuple(k + j for j in f) for f in T]; made += 1
    return props.mesh("Crumbs", V, F, mat, smooth=False)


def rolling_pin(loc, turn, wood):
    """beech, 40 cm, one piece, its grain along it"""
    p = [(0, -.200), (.008, -.200), (.0125, -.196), (.0135, -.180), (.0110, -.150), (.0105, -.137), (.0170, -.132), (.0228, -.126), (.0238, -.118), (.0240, 0)]; p = p + [(r, -z) for r, z in p[-2::-1]]; o = props.lathe("Rolling pin", p, wood, 96, 2); o.rotation_euler = (0, math.pi/2, math.radians(turn)); o.location = (loc[0], loc[1], loc[2] + .0242); return [o]


def folds(w, d, seed=0, n=5, amp=.011, wide=.017):
    """the height field of a cloth that was shaken out and dropped: a few long ridges that start somewhere, bend and die out, and a slow swell under them. Returns z(x, y) and the pull (dx, dy) the ridges put on the sheet"""
    r = np.random.default_rng(seed); R = [(r.uniform(-.42, .42)*w, r.uniform(-.42, .42)*d, r.normal(.5, .55), r.uniform(.35, .75)*w, amp*r.uniform(.45, 1.15), wide*r.uniform(.6, 1.3), r.uniform(-2.2, 2.2)) for _ in range(n)]
    def f(x, y):
        z = .0065*np.clip(sets.fbm(x*5.5 + seed, y*5.5 + 7, 3, seed) - .42, 0, 1)*2; dx, dy = 0*x, 0*y
        for cx, cy, a, L, h, q, bend in R:
            u = (x - cx)*math.cos(a) + (y - cy)*math.sin(a); v = -(x - cx)*math.sin(a) + (y - cy)*math.cos(a) - bend*u*u; t = np.clip(1 - (u/(L*.5))**2, 0, 1)**2.0; g = np.exp(-(v/(q*(.55 + .6*t)))**2)*t; z = z + h*g; k = .55*h*np.tanh(v/q)*t*np.exp(-(v/(q*4))**2); dx, dy = dx + k*math.sin(a), dy - k*math.cos(a)
        return z, dx, dy
    return f


def towel(loc, turn, w=.30, d=.21, seed=3, colour="#cbc2b0", stripe=None, n=6, amp=.0095, layers=2, threads=900):
    """a linen towel folded over once and put down in passing: soft ridges, a rolled fold on one side, the under layer showing, a sewn hem, two woven stripes if you like"""
    m = shade.weave("Towel linen", colour, threads, .95, .6, .2); out = []; f = folds(w, d, seed, n, amp); g = folds(w, d, seed + 50, 3, amp*.5)
    if stripe:
        nt = m.node_tree; p = bm.node(nt, "BSDF_PRINCIPLED"); ln = p.inputs["Base Color"].links; N, L = nt.nodes, nt.links; uv = N.new("ShaderNodeUVMap"); sx = N.new("ShaderNodeSeparateXYZ"); L.new(uv.outputs[0], sx.inputs[0]); last = None
        for c, hw in ((w*.36, .0022), (w*.40, .0060), (w*.44, .0022)):
            a = N.new("ShaderNodeMath"); a.operation = "SUBTRACT"; a.inputs[1].default_value = c; L.new(sx.outputs[0], a.inputs[0]); b = N.new("ShaderNodeMath"); b.operation = "ABSOLUTE"; L.new(a.outputs[0], b.inputs[0]); q = N.new("ShaderNodeMath"); q.operation = "LESS_THAN"; q.inputs[1].default_value = hw; L.new(b.outputs[0], q.inputs[0])
            if last: s_ = N.new("ShaderNodeMath"); s_.operation = "MAXIMUM"; L.new(last, s_.inputs[0]); L.new(q.outputs[0], s_.inputs[1]); last = s_.outputs[0]
            else: last = q.outputs[0]
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; L.new(last, mx.inputs["Factor"]); (L.new(ln[0].from_socket, mx.inputs["A"]) if ln else mx.inputs["A"].__setattr__("default_value", p.inputs["Base Color"].default_value)); mx.inputs["B"].default_value = (*C(stripe), 1); L.new(mx.outputs["Result"], p.inputs["Base Color"])
    nx, ny = 230, 170; U, W = np.meshgrid(np.linspace(-.5, .5, nx), np.linspace(-.5, .5, ny))
    for k in range(layers):                                                                      # the lowest first
        top = k == layers - 1; x, y = U*w*(1 - .012*k) + .004*k, W*d*(1 - .02*k) - .003*k; z, dx, dy = f(x, y); z2, _, _ = g(x, y); hem = np.clip(1 - np.abs(np.minimum(.5 - np.abs(U), 9)*w - .006)/.0045, 0, 1); roll = np.clip((W + .5)*d/.0065, 0, 1)
        h = .0008 + .0024*k*np.sqrt(np.clip(1 - (1 - roll)**2, 0, 1)) + z*(1 if top else .86) + (z2*.6 if top else 0) + .0005*hem; e = 6e-3*(sets.fbm(x*7 + 3*k, y*7, 3, seed + k) - .5)
        V = np.stack([x + dx + e, y + dy + e[::-1], h], -1).reshape(-1, 3); out.append(props.mesh("Towel", [tuple(map(float, v)) for v in V], [(j*nx + i, j*nx + i + 1, (j + 1)*nx + i + 1, (j + 1)*nx + i) for j in range(ny - 1) for i in range(nx - 1)], m, uv=[(float(a), float(b)) for a, b in zip(x.ravel(), y.ravel())]))
        so = out[-1].modifiers.new("Thick", "SOLIDIFY"); so.thickness, so.offset = .0009, 0
    return props.place(out, loc, turn) or out


def boards(aid, size, tint=None, w=(.105, .150), thick=.040, seed=2, worn=1.1, rough=.02, value=1., sat=1., turn=0, proud=.0007):
    """a worktop of real boards: each one its own piece of the scan, a hair higher or lower than the next, edges rubbed round, a dark gap you could lose crumbs in"""
    def build(x0, x1, y0, y1):
        r = np.random.default_rng(seed); m = shade.scan("Worktop boards", aid, size, turn=turn, tint=tint, value=value, sat=sat, bump=1.4, rough=rough, worn=worn, each=True); out = []; y = y0
        while y < y1 - .02:
            b = min(r.uniform(*w), y1 - y); b = y1 - y if y1 - y - b < .04 else b
            o = props.block("Board", x1 - x0, b - .0011, thick, r=.0035, edge=.0022, mat=m, z=-thick + r.normal(0, proud)); o.location = ((x0 + x1)/2, y + b/2, 0); o.rotation_euler = (r.normal(0, .0016), 0, 0); out.append(o); y += b
        d = Mat("Gap"); d.done(d.bsdf(C("#1d150e"), .9)); g = props.block("Under the boards", x1 - x0 - .01, y1 - y0 - .012, .01, mat=d.m, z=-.018); g.location = ((x0 + x1)/2, (y0 + y1)/2, 0); return out + [g]
    return build


def curtain(x0, x1, z0, z1, y=-.06, n=9, amp=.026, seed=0, colour="#e9e2d4", thin=.55):
    """a thin linen curtain hanging from a rod: folds gathered at the top, wider and lazier at the hem, light coming through it. Room face of the wall at y = 0"""
    r = np.random.default_rng(seed); nx, nz = 420, 90; U, W = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, nz)); ph = np.cumsum(np.concatenate([[0], r.uniform(.6, 1.5, 24)])); ph = np.interp(U*24, np.arange(25), ph/ph[-1])*2*math.pi*n
    d = 1 - W; a = amp*(.45 + .75*d)*(.75 + .5*sets.fbm(U*4 + seed, 0*U + 3, 3, seed)); wob = .5*sets.fbm(U*3 + 2, W*2.2 + seed, 3, seed + 1); X = x0 + (x1 - x0)*(U + .012*np.sin(ph*.5 + 2*W)) + .012*d*np.sin(ph*.37 + 1); Y = y + a*np.sin(ph + wob*2.2) + .35*a*np.sin(2*ph + 1.2 + W); Z = z0 + (z1 - z0)*W + .004*np.sin(ph*.5)*(W < .02)
    m = shade.weave("Curtain linen", colour, 700, .95, .5, .2); nt = m.node_tree; p = bm.node(nt, "BSDF_PRINCIPLED"); o_ = next(q for q in nt.nodes if q.type == "OUTPUT_MATERIAL"); t = nt.nodes.new("ShaderNodeBsdfTranslucent"); t.inputs[0].default_value = (*C(colour), 1); g = nt.nodes.new("ShaderNodeBsdfTransparent"); a1, a2 = nt.nodes.new("ShaderNodeMixShader"), nt.nodes.new("ShaderNodeMixShader"); a1.inputs[0].default_value = thin; a2.inputs[0].default_value = .16
    nt.links.new(p.outputs[0], a1.inputs[1]); nt.links.new(t.outputs[0], a1.inputs[2]); nt.links.new(a1.outputs[0], a2.inputs[1]); nt.links.new(g.outputs[0], a2.inputs[2]); nt.links.new(a2.outputs[0], o_.inputs[0])
    V = np.stack([X, Y, Z], -1).reshape(-1, 3); w = abs(x1 - x0)*1.7; o = props.mesh("Curtain", [tuple(map(float, v)) for v in V], [(j*nx + i, j*nx + i + 1, (j + 1)*nx + i + 1, (j + 1)*nx + i) for j in range(nz - 1) for i in range(nx - 1)], m, uv=[(float(u*w), float(v*(z1 - z0))) for u, v in zip(U.ravel(), W.ravel())])
    rod = bm.tube("Rod", [(x0 - .5, y, z1 + .012), (x1 + .5, y, z1 + .012)], .009, shade.metal("Black iron", (.05, .05, .05), .45, tooth=.6)); return [o, rod]


def shelf(x0, x1, z, y, d=.20, mat=None, thick=.028):
    """a thick board on two iron brackets, on the wall whose room face is at y"""
    ir = shade.metal("Black iron", (.05, .05, .05), .45, tooth=.6); b = props.block("Shelf", x1 - x0, d, thick, r=.004, edge=.0025, mat=mat, z=z - thick); b.location = ((x0 + x1)/2, y - d/2 - .001, 0); out = [b]
    for x in (x0 + .12*(x1 - x0), x1 - .12*(x1 - x0)): out += [room.beam("Bracket", (x, y - .003, z - thick - .15), (x, y - .003, z - thick), .024, .005, r=.001, mat=ir, side=(1, 0, 0)), room.beam("Bracket arm", (x, y, z - thick - .003), (x, y - d*.86, z - thick - .003), .024, .005, r=.001, mat=ir, side=(1, 0, 0))]
    return out


def print_frame(loc, turn, w=.30, h=.40, lean=7, wood="#a98c66", ink="#4d5a52", seed=0):
    """a framed print leaning on the wall: a thin oak frame, a cream mount, one quiet painted shape, glass that catches the window. Built facing -Y, its foot at loc"""
    f, dp = .014, .020; m = shade.wood("Frame oak", wood, .35, "Z", .5); out = [room.beam("Print frame", (x, 0, 0), (x, 0, h), f, dp, r=.0015, mat=m, side=(1, 0, 0)) for x in (-w/2 + f/2, w/2 - f/2)] + [room.beam("Print frame", (-w/2 + f - .001, 0, z), (w/2 - f + .001, 0, z), dp, f, r=.0015, mat=m, side=(0, 1, 0)) for z in (f/2, h - f/2)]
    p = Mat("Print"); v = p.coord((1, 1, 1)); sp = p.n("SeparateXYZ"); p.L.new(v, sp.inputs[0]); wob = p.noise(v, 9, 1, .4); ax, az = p.f("DIVIDE", sp.outputs["X"], w*.24), p.f("DIVIDE", p.f("SUBTRACT", sp.outputs["Z"], h*.53), h*.21)
    r_ = p.f("ADD", p.f("SQRT", p.f("ADD", p.f("MULTIPLY", ax, ax), p.f("MULTIPLY", az, az))), p.f("MULTIPLY", p.f("SUBTRACT", wob, .5), .22)); k = p.f("MULTIPLY", p.remap(r_, 1.02, .97), p.remap(p.noise(v, 90, 5, .7), .12, .34)); p.done(p.bsdf(p.mix(k, C("#e9e2d2"), C(ink)), .9))
    b = props.block("Print paper", w - .012, .002, h - .012, .0004, .0002, p.m, z=.006); b.location.y = .002; g = shade.glass("Print glass") if False else Mat("Print glass"); gl = g.n("BsdfGlossy"); gl.inputs["Roughness"].default_value = .015; t = g.n("BsdfTransparent"); fr = g.n("Fresnel"); x = g.n("MixShader"); lp = g.n("LightPath"); g.set(x.inputs[0], g.f("MULTIPLY", fr.outputs[0], g.f("SUBTRACT", 1., lp.outputs["Is Shadow Ray"]))); g.L.new(t.outputs[0], x.inputs[1]); g.L.new(gl.outputs[0], x.inputs[2]); g.done(x.outputs[0])
    gp = props.block("Print pane", w - .020, .0016, h - .020, .0004, .0002, g.m, z=.010); gp.location.y = -.005; out += [b, gp]; bpy.context.view_layer.update(); M = Matrix.Translation(loc) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(-lean), 4, "X")
    for o in out: o.matrix_world = M @ o.matrix_world
    return out
