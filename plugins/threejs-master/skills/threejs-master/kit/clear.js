// Clear things inside one another: a drink with ice, a perfume bottle, a gem, a paperweight. `transmission` shows a clear thing only the opaque scene behind it,
// never the ice in the tea in the glass. Here a ray walks through all of them, bends at every border, loses colour on the way and may meet solid things inside.
import * as THREE from 'three/webgpu';
import {
  Fn, If, Loop, Break, Continue, float, int, vec2, vec3, vec4, uniform, select, min, max, abs, dot, exp, pow, normalize, reflect, refract, length, smoothstep, mix, floor, fract, sin, atan, step, log2,
  positionLocal, cameraPosition, cameraProjectionMatrixInverse, screenUV, dFdx, dFdy, positionWorld, normalLocal, texture,
} from 'three/tsl';
import { noiseSheet } from './material.js';

// What a stretch of a clear stuff takes from the light, from how it looks: `tint` is the colour of white light after `depth` units of it.
export function takes(tint, depth) { const c = new THREE.Color(tint); return [c.r, c.g, c.b].map((v) => -Math.log(Math.min(0.999, Math.max(0.002, v))) / depth); }
export const IOR = { water: 1.333, tea: 1.335, alcohol: 1.36, oil: 1.47, ice: 1.31, glass: 1.5, crystal: 1.56, diamond: 2.42 };

// Distances for the usual shapes, all in units of the thing. A negative number is inside. Mix them freely with your own.
export const form = {
  ball: (p, at, r) => length(p.sub(at)).sub(r),
  // a box with round edges
  block: (p, half, round = 0) => { const q = abs(p).sub(half.sub(round)); return length(max(q, 0)).add(min(max(q.x, max(q.y, q.z)), 0)).sub(round); },
  // upright, round, from y0 to y1, radius r0 below and r1 above, round edges: a tumbler, a drink, a neck, a stopper
  cup: (p, y0, y1, r0, r1, round = 0) => {
    const k = (r1 - r0) / (y1 - y0), c = 1 / Math.hypot(1, k), q = vec2(length(p.xz).sub(p.y.sub(y0).mul(k).add(r0)).mul(c).add(round), abs(p.y.sub((y0 + y1) / 2)).sub((y1 - y0) / 2 - round));
    return length(max(q, 0)).add(min(max(q.x, q.y), 0)).sub(round);
  },
  // flat round slice, n is its axis
  disc: (p, at, n, r, half, round = 0) => { const o = p.sub(at), h = dot(o, n), q = vec2(length(o.sub(n.mul(h))).sub(r - round), abs(h).sub(half - round)); return length(max(q, 0)).add(min(max(q.x, q.y), 0)).sub(round); },
  // a rod from a to b
  rod: (p, a, b, r) => { const ab = b.sub(a), t = dot(p.sub(a), ab).div(dot(ab, ab)).clamp(0, 1); return length(p.sub(a).sub(ab.mul(t))).sub(r); },
  hollow: (outer, inner) => max(outer, inner.negate()),
};

const cloud = (p) => texture(noiseSheet(), p.xy.add(p.z.mul(vec2(0.37, 0.61)))).level(0);

/* bodies: a list, the FIRST that holds a point owns it. So let the drink reach a hair into the glass and the ice lie freely in the drink: no gaps, no cutting.
     { d: (p) => distance, ior, tint, depth,                    clear stuff
       milk, milkColor, milkSize,                               cloudiness per unit, uneven (the heart of an ice cube, a pearly soap)
       within: (a, b, d) => vec4(colour, cover),                what lies in it on the way from a to b: bubbles, cracks, flakes (see `ice`)
       skin: (p, n, at) => ({ n, veil, veilColor }),            the outside where it meets air: drops, frost, engraving
       solid: (p, n, d, at) => colour }                         or: a solid thing (a lemon slice, a straw, a pipette). Nothing lights it but you: see `lit`
     `at.into(x, y, z)` turns a direction in the world into the thing's own space: a lamp stays where it is while the thing turns. `at.px` is the size of a pixel there.
   around(from, d): the colour seen from a place in a direction, in the world. Paint the background with the same function (`backdrop`) and both always agree.
   box: [min, max] round everything, in the thing's own units. */
export function clear({ bodies, around, box, rays = 2, bounces = 12, steps = 72, eps }) {
  const lo = new THREE.Vector3(...box[0]), hi = new THREE.Vector3(...box[1]), size = hi.clone().sub(lo), e = eps ?? size.length() * 1.6e-4;
  const u = { rays: uniform(rays, 'int'), bounces: uniform(bounces, 'int'), steps: uniform(steps, 'int'), into: uniform(new THREE.Matrix4()), out: uniform(new THREE.Matrix4()), px: uniform(0.01), four: uniform(4, 'int') };
  const at = { px: u.px, into: (x, y, z) => normalize(u.into.mul(vec4(x, y, z, 0)).xyz) };
  const stuff = bodies.map((b) => ({ ior: 1.5, milk: 0, milkColor: '#ffffff', milkSize: 0.3, ...b, sigma: b.solid ? [0, 0, 0] : takes(b.tint ?? '#ffffff', b.depth ?? size.length() * 30) }));

  // x: how far to the nearest border of anything, y: whose place this is (-1 is air)
  const field = Fn(([p]) => {
    const near = float(1e5).toVar(), who = float(-1).toVar();
    for (let i = stuff.length - 1; i >= 0; i--) { const d = float(stuff[i].d(p)).toVar(); near.assign(min(near, abs(d))); who.assign(select(d.lessThan(0), float(i), who)); }
    return vec2(near, who);
  }).setLayout({ name: 'clearField', type: 'vec2', inputs: [{ name: 'p', type: 'vec3' }] });
  const edge = Fn(([p, w]) => { const d = float(0).toVar(); stuff.forEach((s, i) => { If(abs(w.sub(i)).lessThan(0.5), () => { d.assign(s.d(p)); }); }); return d; }).setLayout({ name: 'clearEdge', type: 'float', inputs: [{ name: 'p', type: 'vec3' }, { name: 'w', type: 'float' }] });
  const iorOf = (w) => { let n = float(1); stuff.forEach((s, i) => { n = select(abs(w.sub(i)).lessThan(0.5), float(s.ior), n); }); return n; };
  const seen = Fn(([o, d]) => vec3(around(u.out.mul(vec4(o, 1)).xyz, normalize(u.out.mul(vec4(d, 0)).xyz)))).setLayout({ name: 'clearAround', type: 'vec3', inputs: [{ name: 'o', type: 'vec3' }, { name: 'd', type: 'vec3' }] });

  const trace = Fn(([from, dir]) => {
    const p = vec3(from).toVar(), d = vec3(dir).toVar(), col = vec3(0).toVar(), thr = vec3(1).toVar(), touched = float(0).toVar(), done = float(0).toVar(), wet = float(0).toVar();
    const here = field(p).y.toVar();
    Loop({ start: int(0), end: u.bounces, type: 'int', condition: '<', name: 'b' }, () => {
      const len = float(0).toVar(), there = float(here).toVar(), hit = float(0).toVar(), gone = float(0).toVar(), a = vec3(p).toVar();
      // a border is crossed when the ground under the ray has another owner. Asking for the distance alone lets a skimming ray slip through unseen: stripes on the wall
      Loop({ start: int(0), end: u.steps, type: 'int', condition: '<', name: 's' }, () => {
        const f = field(p).toVar();
        If(abs(f.y.sub(here)).greaterThan(0.5), () => { there.assign(f.y); hit.assign(1); Break(); });
        const go = max(f.x, e); p.addAssign(d.mul(go)); len.addAssign(go);
        const out = max(max(p.sub(vec3(hi.x, hi.y, hi.z)), vec3(lo.x, lo.y, lo.z).sub(p)), 0);
        If(here.lessThan(-0.5).and(dot(out, out).greaterThan(0)).and(dot(p.sub(vec3(...lo.clone().add(hi).multiplyScalar(0.5))), d).greaterThan(0)), () => { gone.assign(1); Break(); });
      });
      // what the way through took from the light, and what cloudiness gave back
      stuff.forEach((s, i) => { if (s.solid) return; If(abs(here.sub(i)).lessThan(0.5), () => {
        thr.mulAssign(exp(vec3(...s.sigma).mul(len).negate()));
        if (s.milk) { const c = new THREE.Color(s.milkColor), v = float(0).toVar(); for (const k of [0.3, 0.7]) v.addAssign(smoothstep(0.42, 0.78, cloud(mix(a, p, k).mul(s.milkSize)).r)); const m = exp(len.mul(v.mul(0.5).add(0.12)).mul(s.milk).negate()).oneMinus(); col.addAssign(thr.mul(m).mul(vec3(c.r, c.g, c.b))); thr.mulAssign(m.oneMinus()); }
        if (s.within) { const k = vec4(s.within(a, p, d)).toVar(); col.addAssign(thr.mul(k.w).mul(k.rgb)); thr.mulAssign(k.w.oneMinus()); }
      }); });
      If(gone.greaterThan(0.5), () => { Break(); });
      If(hit.lessThan(0.5), () => { Continue(); }); // a ray skimming a wall runs out of steps: it walks on, or the wall gets stripes
      touched.assign(1);
      // whose border it was: the one of the two that stands first in the list
      const mine = select(there.greaterThan(-0.5).and(here.lessThan(-0.5).or(there.lessThan(here))), there, here).toVar(), h = e * 1.6, n = vec3(0).toVar();
      Loop({ start: int(0), end: u.four, type: 'int', condition: '<', name: 'k' }, ({ k }) => { // the four corners of a tetrahedron, in a loop so that the card's compiler builds the shapes once
        const x = float(k), v = vec3(select(x.lessThan(0.5), 1, select(x.greaterThan(2.5), 1, -1)), select(x.greaterThan(1.5), 1, -1), select(abs(x.sub(2)).lessThan(1.5).and(abs(x.sub(2)).greaterThan(0.5)), 1, -1)).toVar();
        n.addAssign(v.mul(edge(p.add(v.mul(h)), mine)));
      });
      n.assign(normalize(n.add(d.mul(-1e-9)))); n.assign(select(dot(n, d).greaterThan(0), n.negate(), n));
      p.subAssign(d.mul(abs(edge(p, mine)).div(max(dot(n, d).negate(), 0.15)).min(e * 2))); // back onto the border itself
      const side = vec3(n).toVar(); // the wall itself; drops and frost may turn n, never this
      stuff.forEach((s, i) => {
        if (s.solid) If(abs(there.sub(i)).lessThan(0.5), () => { col.addAssign(thr.mul(vec3(s.solid(p, n, d, at)))); done.assign(1); });
        if (s.skin) If(abs(there.sub(i)).lessThan(0.5).and(here.lessThan(-0.5)).and(wet.lessThan(0.5)), () => {
          const k = s.skin(p, n, at); wet.assign(1); // only the side towards the eye, and once
          if (k.veil) { col.addAssign(thr.mul(vec3(k.veilColor ?? vec3(0.8))).mul(k.veil)); thr.mulAssign(float(k.veil).oneMinus()); }
          if (k.dark) thr.mulAssign(float(k.dark).oneMinus());
          if (k.add) col.addAssign(k.add);
          n.assign(normalize(k.n ?? n)); n.assign(select(dot(n, d).greaterThan(-0.04), normalize(n.sub(d.mul(0.3))), n));
        });
      });
      If(done.greaterThan(0.5), () => { Break(); });
      const n1 = iorOf(here).toVar(), n2 = iorOf(there).toVar(), eta = n1.div(n2), ci = dot(n, d).negate().clamp(0, 1), under = float(1).sub(eta.mul(eta).mul(float(1).sub(ci.mul(ci)))).toVar();
      If(under.lessThanEqual(0), () => { d.assign(reflect(d, n)); p.addAssign(side.mul(e * 1.5)); thr.mulAssign(0.97); }).Else(() => { // caught inside: this is what makes edges and thick feet sparkle
        const f0 = pow(n1.sub(n2).div(n1.add(n2)), 2), F = f0.add(f0.oneMinus().mul(pow(float(1).sub(select(n1.greaterThan(n2), under.sqrt(), ci)), 5))).toVar();
        If(F.greaterThan(0.012), () => { col.addAssign(thr.mul(F).mul(seen(p, reflect(d, n)))); thr.mulAssign(F.oneMinus()); });
        d.assign(normalize(refract(d, n, eta))); p.subAssign(side.mul(e * 1.5)); here.assign(there);
      });
      If(max(thr.x, max(thr.y, thr.z)).lessThan(0.01), () => { done.assign(1); Break(); });
    });
    If(done.lessThan(0.5).and(touched.greaterThan(0.5)), () => { col.addAssign(thr.mul(seen(p, d))); });
    return vec4(min(col, vec3(12)).mul(touched), touched);
  });

  const material = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false });
  material.fog = false;
  const picture = Fn(() => {
    const eye = u.into.mul(vec4(cameraPosition, 1)).xyz, to = positionLocal.sub(eye), dx = dFdx(to), dy = dFdy(to), sum = vec4(0).toVar();
    Loop({ start: int(0), end: u.rays, type: 'int', condition: '<', name: 'r' }, ({ r }) => {
      const j = fract(vec2(0.754877666, 0.569840291).mul(float(r).add(0.5))).sub(0.5), dir = normalize(to.add(dx.mul(j.x)).add(dy.mul(j.y))).toVar();
      sum.addAssign(trace(eye.add(dir.mul(max(length(to).sub(e * 2), 0))), dir));
    });
    return vec4(sum.rgb.div(max(sum.a, 1e-4)), sum.a.div(float(u.rays)));
  })().toVar();
  material.colorNode = picture.rgb; material.opacityNode = picture.a;
  const g = new THREE.BoxGeometry(size.x, size.y, size.z); g.translate(...lo.clone().add(hi).multiplyScalar(0.5));
  const mesh = new THREE.Mesh(g, material); mesh.renderOrder = 5;
  const eye = new THREE.Vector3(), middle = new THREE.Vector3(), buffer = new THREE.Vector2();
  mesh.onBeforeRender = (renderer, scene, camera) => {
    u.out.value.copy(mesh.matrixWorld); u.into.value.copy(mesh.matrixWorld).invert();
    const high = renderer.getRenderTarget()?.height ?? renderer.getDrawingBufferSize(buffer).y, away = camera.isPerspectiveCamera ? eye.setFromMatrixPosition(camera.matrixWorld).distanceTo(middle.copy(size).multiplyScalar(0.5).add(lo).applyMatrix4(mesh.matrixWorld)) : 1;
    u.px.value = (2 * away) / (camera.projectionMatrix.elements[5] * high * mesh.matrixWorld.getMaxScaleOnAxis());
  };
  const many = Math.max(rays, 7);
  return { mesh, u, fine(on) { u.rays.value = on ? many : rays; }, dispose() { g.dispose(); material.dispose(); } };
}

// The surroundings as one picture, from the same function the clear thing sees through itself.
export function backdrop(around, radius = 200) {
  const m = new THREE.MeshBasicNodeMaterial({ side: THREE.BackSide, depthWrite: false }); m.fog = false;
  m.colorNode = vec3(around(cameraPosition, normalize(positionWorld.sub(cameraPosition))));
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(radius, 48, 24), m); mesh.renderOrder = -10; mesh.frustumCulled = false; mesh.onBeforeRender = (r, s, c) => { mesh.position.setFromMatrixPosition(c.matrixWorld); mesh.updateMatrixWorld(); };
  return mesh;
}

// Light on a solid thing in there: a lamp, and the light that comes through it from behind when it is thin (fruit, a leaf, a petal). `lamp`, `behind`: directions from `at.into`.
export function lit(n, d, colour, { lamp, behind, fill = 0.45, through = 0.4, gloss = 0.4, sharp = 40 }) {
  const c = vec3(colour), front = max(dot(n, lamp), 0).mul(0.6).add(n.y.mul(0.15)).add(fill), wet = pow(max(dot(reflect(d, n), lamp), 0), sharp).mul(gloss);
  const glow = behind ? max(dot(d, behind), 0).mul(0.7).add(max(dot(n.negate(), behind), 0).mul(0.3)).mul(through) : float(0);
  return c.mul(front).add(c.mul(c.add(0.35)).mul(glow)).add(vec3(wet));
}

/* Ice from a tray. cubes: [{ at: [x, y, z], half, turn: [x, y, z] }], in units of the thing; move: (p) => p for ice that floats and lags.
   A cube wider above than below, its top swollen, edges melted round. Inside: a clear shell, a cloudy heart where the last air was caught, threads of bubbles
   that point at it, a crack that flashes when seen from the side. Real ice (1.31) in a drink (1.33) all but vanishes: hence the lower `ior`. */
export function ice(cubes, { move = (p) => p, ior = 1.23, heart = 1, cracks = 1, color = '#ffffff', tint = '#f3fafc', depth = 12, skin } = {}) {
  const all = cubes.map(({ at, half, turn = [0, 0, 0] }) => { const x = new THREE.Vector3(), y = x.clone(), z = x.clone(); new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(...turn)).extractBasis(x, y, z); return { at, half, x, y, z }; });
  const own = (p, k) => { const o = p.sub(vec3(...k.at)); return vec3(...[k.x, k.y, k.z].map((v) => dot(o, vec3(v.x, v.y, v.z)))).div(k.half); };
  const shape = Fn(([q, id]) => {
    const wide = q.y.mul(0.055).add(0.965), swell = max(q.x.mul(q.x).oneMinus(), 0).mul(max(q.z.mul(q.z).oneMinus(), 0)).mul(0.1).mul(step(0, q.y)), w = q.mul(2.7).add(id.mul(1.7));
    return form.block(vec3(q.x.div(wide), q.y.sub(swell), q.z.div(wide)), vec3(0.96), 0.3).add(sin(w.x.add(w.y.mul(0.6))).mul(sin(w.y.sub(w.z.mul(0.8)))).mul(sin(w.z.add(w.x.mul(0.5)))).mul(0.055)).mul(0.86);
  }).setLayout({ name: 'iceShape', type: 'float', inputs: [{ name: 'q', type: 'vec3' }, { name: 'id', type: 'float' }] });
  // which cube a place belongs to, and the place inside that cube, -1 to 1. A straight way stays straight in there: two ends are enough for the whole stretch
  const which = Fn(([p]) => { const w = vec3(move(p)).toVar(), near = float(1e5).toVar(), id = float(0).toVar(); all.forEach((k, i) => { const q = own(w, k), d = max(abs(q.x), max(abs(q.y), abs(q.z))).toVar(); If(d.lessThan(near), () => { near.assign(d); id.assign(i); }); }); return id; }).setLayout({ name: 'iceWhich', type: 'float', inputs: [{ name: 'p', type: 'vec3' }] });
  const place = Fn(([p, id]) => { const w = vec3(move(p)).toVar(), q = vec3(0).toVar(); all.forEach((k, i) => { If(abs(id.sub(i)).lessThan(0.5), () => { q.assign(own(w, k)); }); }); return q; }).setLayout({ name: 'icePlace', type: 'vec3', inputs: [{ name: 'p', type: 'vec3' }, { name: 'id', type: 'float' }] });
  const within = Fn(([a, b]) => {
    const thick = float(0).toVar(), id = which(mix(a, b, 0.5)).toVar(), qa = place(a, id).toVar(), qb = place(b, id).toVar(), go = length(b.sub(a)).div(all[0].half).toVar(), n = 7;
    Loop({ start: int(0), end: int(n), type: 'int', condition: '<', name: 'k' }, ({ k }) => {
      const q = mix(qa, qb, float(k).add(0.5).div(n)).toVar(), far = length(q).toVar(), dir = q.div(max(far, 1e-3)), shell = smoothstep(0.84, 0.66, max(abs(q.x), max(abs(q.y), abs(q.z))));
      const rough = cloud(q.mul(0.22).add(id.mul(0.317))).r.mul(0.6).add(cloud(q.mul(0.7).add(id.mul(0.211))).g.mul(0.4)).sub(0.5);
      const core = smoothstep(0.86, 0.2, length(q.mul(vec3(1.15, 0.95, 1.15)).add(vec3(0, 0.12, 0))).add(rough.mul(1.5)));
      const threads = smoothstep(0.62, 0.8, cloud(dir.mul(0.9).add(id.mul(0.13))).g).mul(smoothstep(0.15, 0.4, far)).mul(smoothstep(0.35, 0.75, cloud(vec3(far.mul(1.7), dir.x.mul(0.4), dir.z.mul(0.4))).g));
      thick.addAssign(core.mul(1.5).add(threads.mul(1.4)).mul(shell));
    });
    const cover = exp(thick.mul(go).mul(heart / n).negate()).oneMinus().toVar(), bright = float(1).toVar();
    // one crack through the cube: seen from the front it is nearly nothing, along its face it is silver
    const turn = id.mul(2.399).add(0.7), c = normalize(vec3(sin(turn), sin(turn.mul(1.7)).mul(0.6), sin(turn.add(1.571)))), s0 = dot(qa, c).sub(0.12), s1 = dot(qb, c).sub(0.12);
    If(s0.mul(s1).lessThan(0), () => {
      const at = mix(qa, qb, s0.div(s0.sub(s1))), reach = cloud(at.mul(0.45).add(id.mul(0.4))).r.mul(0.75).add(0.28), edge = smoothstep(reach, reach.sub(0.1), length(at));
      const slant = abs(dot(normalize(qb.sub(qa)), c)).oneMinus(), m = edge.mul(slant.mul(slant).mul(0.75).add(0.07)).mul(cloud(at.mul(1.6)).g.mul(0.6).add(0.6)).mul(cracks).clamp(0, 0.9);
      cover.assign(cover.oneMinus().mul(m.oneMinus()).oneMinus()); bright.addAssign(m.mul(0.5));
    });
    return vec2(cover, bright);
  }).setLayout({ name: 'iceWithin', type: 'vec2', inputs: [{ name: 'a', type: 'vec3' }, { name: 'b', type: 'vec3' }] });
  const c = new THREE.Color(color);
  return {
    ior, tint, depth, skin,
    d: (p) => { const w = vec3(move(p)).toVar(); let near = float(1e5); all.forEach((k, i) => { near = min(near, shape(own(w, k), float(i)).mul(k.half)); }); return near; },
    within: (a, b) => { const w = within(a, b).toVar(); return vec4(vec3(c.r, c.g, c.b).mul(w.y), w.x); },
  };
}

// A sheet of drops, laid once with a random number, never on a grid: a grid reads as soda bubbles. Large ones first, each new one keeps off the others, a few ran down,
// wiped the mist and left beads behind. Slope in r and g, the body of a drop in b, mist in a. Smaller mips turn the finest into haze by themselves.
let drops = null;
export function dropSheet(px = 1024) {
  if (drops) return drops;
  let seed = 20260719; const rnd = () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const high = new Float32Array(px * px), mist = new Float32Array(px * px).fill(1), taken = new Uint8Array(px * px), w = (v) => ((v % px) + px) % px;
  // y grows downwards here. A drop is a cap whose outline is never a true circle; a heavy one hangs
  const drop = (x, y, r, hang, bare) => {
    const a = rnd() * 6.283, k = 0.05 + rnd() * 0.12, b = rnd() * 6.283, R = Math.ceil(r * (1.5 + hang) * bare);
    for (let j = -R; j <= R; j++) for (let i = -R; i <= R; i++) {
      const t = Math.atan2(j, i), lim = r * (1 + k * Math.cos(2 * t + a) + k * 0.5 * Math.cos(3 * t + b)), up = j < 0 ? 1 + hang * 1.1 : 1 + hang * 0.15, l = Math.hypot(i * (j < 0 ? 1 - (hang * 0.45 * j) / (r * up) : 1), j / up) / lim, o = w(y + j | 0) * px + w(x + i | 0);
      if (l < 1) { const h = Math.sqrt(1 - l * l) * lim * 0.62; if (h > high[o]) high[o] = h; mist[o] = 0; }
      else if (l < bare) mist[o] = Math.min(mist[o], (l - 1) / (bare - 1));
      if (l < 1.12) taken[o] = 1;
    }
  };
  for (let n = 0; n < 6; n++) {
    let x = rnd() * px, y = rnd() * px, lean = 0; const long = px * (0.18 + rnd() * 0.5), r = px * (0.0065 + rnd() * 0.004);
    for (let s = 0; s < long; s++, y++) {
      lean = lean * 0.97 + (rnd() - 0.5) * 0.09; x += lean; const wide = r * (0.55 + 0.35 * (s / long));
      for (let i = -Math.ceil(wide * 1.3); i <= wide * 1.3; i++) { const o = w(y | 0) * px + w(x + i | 0), e = Math.abs(i) / wide; mist[o] = Math.min(mist[o], e > 1 ? 0.6 : 0.04); if (e <= 1) taken[o] = 1; }
      if (rnd() < 0.03) drop(x + (rnd() - 0.5) * wide, y, r * (0.12 + rnd() * 0.3), 0, 1.1);
    }
    drop(x, y, r * 1.15, 0.55, 1.25);
  }
  for (const [n, from, to, hang, bare] of [[60, 0.0062, 0.0135, 0.3, 1.45], [900, 0.0026, 0.0062, 0.08, 1.35], [5200, 0.0012, 0.0026, 0, 1.25], [16000, 0.0005, 0.0011, 0, 1]])
    for (let i = 0; i < n; i++) { const x = rnd() * px, y = rnd() * px; if (taken[(y | 0) * px + (x | 0)]) continue; const r = px * (from + (to - from) * rnd() ** 2.2); drop(x, y, r, hang * rnd(), bare); }
  const data = new Uint8Array(px * px * 4);
  for (let y = 0; y < px; y++) for (let x = 0; x < px; x++) {
    const i = y * px + x, o = ((px - 1 - y) * px + x) * 4, sx = high[y * px + w(x + 1)] - high[y * px + w(x - 1)], sy = high[w(y - 1) * px + x] - high[w(y + 1) * px + x], l = Math.hypot(sx, sy, 1.4);
    data[o] = 127.5 - (sx / l) * 127; data[o + 1] = 127.5 - (sy / l) * 127; data[o + 2] = high[i] > 0 ? 255 : 0; data[o + 3] = mist[i] * (190 + rnd() * 65);
  }
  drops = new THREE.DataTexture(data, px, px, THREE.RGBAFormat); drops.wrapS = drops.wrapT = THREE.RepeatWrapping; drops.magFilter = THREE.LinearFilter; drops.minFilter = THREE.LinearMipmapLinearFilter; drops.generateMipmaps = true; drops.needsUpdate = true;
  return drops;
}

// Water on a cold round wall. A skin for a body that stands upright.
//   The mist is thickest in a band under the level: spread evenly it only makes the drink grey.
//   from, to: the cold part (up to the level of the drink); r: the wall's radius there; size: the largest drop; amount: how much of the wall is wet; light: towards the lamp, in the world
export function sweat({ from, to, r, size, amount = 0.6, mist = 0.2, mistColor = '#d9dcd8', light = [-0.5, 0.7, 0.5], glint = 1.6 }) {
  const sheet = dropSheet(), px = sheet.image.width, round = 2 * Math.PI * r, tile = round / Math.max(1, Math.round((round / size) * 0.03)), c = new THREE.Color(mistColor);
  return (p, n, at) => {
    const q = vec2(atan(p.x, p.z).div(2 * Math.PI).add(0.5).mul(round), p.y).div(tile), ragged = cloud(vec3(q.x.mul(0.9), 0.2, 0.4)).r.sub(0.5).mul(size * 2.2);
    const cold = smoothstep(to + size * 0.5, to - size * 0.8, p.y.add(ragged)).mul(smoothstep(from, from + size * 2, p.y)), patch = smoothstep(0.62 - amount * 0.55, 0.82 - amount * 0.55, cloud(vec3(q.mul(vec2(0.5, 0.7)), 0.3)).r).toVar();
    const lod = max(log2(at.px.mul(px / tile)).sub(0.4), 0), s = texture(sheet, q).level(lod).toVar(), on = s.z.mul(smoothstep(0.35, 0.6, cold.mul(patch.mul(0.6).add(0.4)))).toVar();
    const tu = normalize(vec3(p.z, 0, p.x.negate())), slope = tu.mul(s.x.mul(2).sub(1)).add(vec3(0, 1, 0).mul(s.y.mul(2).sub(1))).mul(on).toVar(), nn = normalize(n.add(slope.mul(1.05)));
    return { n: nn, veil: cold.mul(s.w).mul(on.oneMinus()).mul(patch.mul(0.7).add(0.3)).mul(smoothstep(to - (to - from) * 0.4, to, p.y).mul(0.75).add(0.25)).mul(mist), veilColor: vec3(c.r, c.g, c.b), dark: on.mul(smoothstep(0.55, 0.95, length(slope))).mul(0.3), add: vec3(pow(max(dot(nn, at.into(...light)), 0), 60).mul(on).mul(smoothstep(0.2, 0.5, length(slope))).mul(glint)) };
  };
}
