"""Mist, powder, sand, sparks: hundreds of thousands of drops placed by numpy every frame, rendered as real points.

    from kit import mist
    c = mist.Cloud("Scent", 300000, mist.drops([(0, (.36, .01, .04)), (.7, (.96, .44, .36)), (1, (1, .86, .74))]))
    P, tone = mist.on_mesh(rose, c.n)                 # any mesh is a target: a flower, a shoe, a word
    way = mist.Way(c.n, nozzle, axis=(1, 0, .1), reach=.085)
    def at(T):                                        # T in seconds of the story, not of the frame
        c.set(way.at(T, P + mist.swirl(P, T, 60)*.0003), way.radius(T))
    c.tone(tone); mist.live({frame: T, ...}, at)      # with `cam.film`, fill the dict from each shot's 'set'

Sizes are metres. A drop reads as mist at 1/400 of the frame's width or less; larger, it is beads. Light it from behind
against a dark wall. Render time hardly grows with the count: 400,000 points are a few seconds a frame.
"""
import math

import bpy
import numpy as np

from . import shade

rng = np.random.default_rng(12)


def drops(stops, through=0.55, gloss=0.10):
    """Material of a cloud. stops: ramp over the `tone` of each drop (0 deep inside, 1 at the lit edge). Half of the light
    passes through each drop, which is what lets a cloud glow when it is lit from behind."""
    m = shade.Mat("Drops")
    c = m.ramp(m.n("Attribute", attribute_name="tone").outputs["Fac"], stops)
    a, b, x, g, y = m.n("BsdfDiffuse"), m.n("BsdfTranslucent"), m.n("MixShader"), m.n("BsdfAnisotropic"), m.n("MixShader")
    m.set(a.inputs[0], c)
    m.set(b.inputs[0], c)
    m.set(next(q for q in g.inputs if q.name == "Roughness"), 0.25)
    x.inputs[0].default_value, y.inputs[0].default_value = through, gloss
    for o, i in ((a.outputs[0], x.inputs[1]), (b.outputs[0], x.inputs[2]), (x.outputs[0], y.inputs[1]), (g.outputs[0], y.inputs[2])):
        m.L.new(o, i)
    return m.done(y.outputs[0])


class Cloud:
    """n points with a radius and a tone each. `set(co, radius)` moves them all; a radius of 0 hides a drop."""

    def __init__(self, name, n, mat):
        self.n, self.me = n, bpy.data.meshes.new(name)
        self.me.vertices.add(n)
        for a in ("rad", "tone"):
            self.me.attributes.new(a, "FLOAT", "POINT")
        self.ob = bpy.data.objects.new(name, self.me)
        bpy.context.scene.collection.objects.link(self.ob)
        self.me.materials.append(mat)
        t = bpy.data.node_groups.new(name, "GeometryNodeTree")
        for d in ("INPUT", "OUTPUT"):
            t.interface.new_socket("Geometry", in_out=d, socket_type="NodeSocketGeometry")
        i, o, p, r, s = (t.nodes.new(k) for k in ("NodeGroupInput", "NodeGroupOutput", "GeometryNodeMeshToPoints", "GeometryNodeInputNamedAttribute", "GeometryNodeSetMaterial"))
        r.data_type = "FLOAT"
        r.inputs["Name"].default_value = "rad"
        s.inputs["Material"].default_value = mat
        t.links.new(i.outputs[0], p.inputs[0])
        t.links.new(next(q for q in r.outputs if q.enabled and q.name == "Attribute"), p.inputs["Radius"])
        t.links.new(p.outputs[0], s.inputs[0])
        t.links.new(s.outputs[0], o.inputs[0])
        self.ob.modifiers.new("Points", "NODES").node_group = t

    def tone(self, v):
        self.me.attributes["tone"].data.foreach_set("value", np.broadcast_to(v, self.n).astype(np.float32))

    def set(self, co, radius):
        self.me.vertices.foreach_set("co", np.asarray(co, np.float32).ravel())
        self.me.attributes["rad"].data.foreach_set("value", np.broadcast_to(radius, self.n).astype(np.float32))
        self.me.update()


def on_mesh(obj, n, edges=0.35, jitter=0.0004):
    """n places on a mesh, in world space, and a tone for each. edges: share of the drops that sit on its sharp or open edges;
    a form made of drops is read by its edges, evenly spread it is a blur."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = obj.evaluated_get(dg).to_mesh()
    me.calc_loop_triangles()
    M = np.array(obj.matrix_world)
    V = np.array([v.co for v in me.vertices]) @ M[:3, :3].T + M[:3, 3]
    T = np.array([t.vertices for t in me.loop_triangles])
    A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    w = np.linalg.norm(np.cross(B - A, C - A), axis=1)
    faces, N = {}, [p.normal.copy() for p in me.polygons]
    for p in me.polygons:
        for k in p.edge_keys:
            faces.setdefault(k, []).append(p.index)
    E = np.array([k for k, f in faces.items() if len(f) == 1 or N[f[0]].dot(N[f[1]]) < 0.75], int).reshape(-1, 2)
    ne = int(n * edges) if len(E) else 0
    i = rng.choice(len(T), n - ne, p=w / w.sum())
    u, v = rng.random((2, n - ne, 1))
    f = u + v > 1
    u, v = np.where(f, 1 - u, u), np.where(f, 1 - v, v)
    P, tone = [A[i] + (B[i] - A[i]) * u + (C[i] - A[i]) * v], [np.full(n - ne, 0.35)]
    if ne:
        a, b = V[E[:, 0]], V[E[:, 1]]
        ln = np.linalg.norm(b - a, axis=1)
        j = rng.choice(len(E), ne, p=ln / ln.sum())
        P.append(a[j] + (b[j] - a[j]) * rng.random((ne, 1)))
        tone.append(np.full(ne, 0.9))
    P, tone = np.concatenate(P), np.concatenate(tone)
    o = rng.permutation(n)
    loose = np.where(rng.random((n, 1)) < 0.05, 7.0, 1.0)  # a few strays keep it from looking cut out
    return P[o] + rng.normal(0, 1, (n, 3)) * jitter * loose, np.clip(tone[o] + rng.normal(0, 0.10, n), 0, 1)


def swirl(P, T, k=80.0):
    """A cheap curling wind at places P: add it times a small length. k: about 6 / the size of a curl in metres."""
    s, c = np.sin, np.cos
    x, y, z = P[:, 0] * k, P[:, 1] * k, P[:, 2] * k
    return np.stack([s(y + T * 1.9) + c(z * 1.3 - T * 1.2), s(z + T * 1.4 + 1) + c(x * 1.2 + T), s(x + T * 1.6 + 2) + c(y * 1.1 - T * 1.5)], 1)


class Way:
    """How drops travel from one point to their places: out along the axis in a cone, then drawn in, curling on the way."""

    def __init__(self, n, start, axis=(1, 0, 0), reach=0.085, cone=0.012, first=0.2, over=1.75, sec=(1.0, 1.7), size=(0.000075, 0.000165), curl=0.010):
        self.a = np.array(start, float)
        ax = np.array(axis, float)
        self.c = self.a + ax / np.linalg.norm(ax) * reach + rng.normal(0, cone, (n, 3))
        self.born, self.take, self.size, self.curl = first + rng.random(n) ** 0.8 * over, rng.uniform(*sec, n), rng.uniform(*size, n), curl

    def part(self, T):
        return np.clip((T - self.born) / self.take, 0, 1)

    def at(self, T, places):
        q = (1 - (1 - self.part(T)) ** 2.4)[:, None]
        P = (1 - q) ** 2 * self.a + 2 * q * (1 - q) * self.c + q * q * places
        return P + swirl(P, T, 95) * self.curl * (q * (1 - q)) ** 0.8

    def radius(self, T):
        s = self.part(T)
        return self.size * (s > 0) * (0.5 + 0.5 * np.minimum(1, s * 1.6))  # fine at the nozzle, or it sprays beads


def leave(P, radius, T, start, over=1.9, sec=1.6, wind=(0.05, 0.03, 0.045)):
    """The form lets go, a drop at a time, and drifts off. Returns new places and radii."""
    seed = np.random.default_rng(5).random((len(P), 4))
    g = np.clip((T - start - seed[:, 0] * over) / sec, 0, 1)
    return P + g[:, None] * (np.array(wind) * (0.5 + seed[:, 1:]) + swirl(P, T, 70) * 0.012), radius * (1 - g)


def live(times, fn):
    """Call fn(T) whenever a frame listed in `times` ({frame: T}) is reached. The dict may be filled later."""

    def go(sc, dg=None):
        f, q = sc.frame_current, sc.frame_subframe  # the shutter asks for moments between frames: give it the true ones
        if f in times:
            fn(times[f] + q * (times.get(f + 1, times[f]) - times[f]))

    bpy.app.handlers.frame_change_pre.append(go)
    return go
