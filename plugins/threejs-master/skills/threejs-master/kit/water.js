// Water that meets things: waves that steepen, break, climb a beach or a rock and run back, and the foam, milky air, wet line and spray that follow from it.
// A sheet of water on a flat grid (shallow-water equations, second order, dry ground allowed). Everything is drawn into small pictures, so it runs on WebGL2 too.
// It cannot curl over itself, pour through the air or fill a glass. Units are metres and seconds; x and z run from -size/2 to size/2.
import * as THREE from 'three/webgpu';
import {
  Fn, float, ivec2, vec2, vec3, vec4, uniform, uv, texture, textureLoad, attribute, varying, positionGeometry, positionWorld, cameraPosition, cameraViewMatrix, cameraProjectionMatrix, min, max, abs, sign, sqrt, exp, mix, smoothstep, select, dot, normalize, length, floor, fract, sin, pow, clamp, refract, transformNormalToView,
} from 'three/tsl';
import { grain } from './material.js';
import { rng } from './rand.js';

const G = 9.81;

// The ground under and round the water as one map of heights: a function for the land, and any meshes that stand in it (rocks, a pier, a boat), looked at from above.
export function heights({ size, cells, land, solids = [] }) {
  const top = new Float32Array(cells * cells), solid = new Uint8Array(cells * cells), step = size / cells, half = size / 2;
  for (let j = 0; j < cells; j++) for (let i = 0; i < cells; i++) top[j * cells + i] = land((i + 0.5) * step - half, (j + 0.5) * step - half);
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
  for (const mesh of solids) {
    mesh.updateMatrixWorld(true); const p = mesh.geometry.attributes.position, ix = mesh.geometry.index, n = ix ? ix.count : p.count;
    for (let k = 0; k < n; k += 3) {
      const at = (v, q) => { v.fromBufferAttribute(p, ix ? ix.getX(k + q) : k + q).applyMatrix4(mesh.matrixWorld); v.x = (v.x + half) / step - 0.5; v.z = (v.z + half) / step - 0.5; };
      at(a, 0); at(b, 1); at(c, 2); const d = (b.z - c.z) * (a.x - c.x) + (c.x - b.x) * (a.z - c.z); if (Math.abs(d) < 1e-9) continue;
      const x0 = Math.max(0, Math.ceil(Math.min(a.x, b.x, c.x))), x1 = Math.min(cells - 1, Math.floor(Math.max(a.x, b.x, c.x))), z0 = Math.max(0, Math.ceil(Math.min(a.z, b.z, c.z))), z1 = Math.min(cells - 1, Math.floor(Math.max(a.z, b.z, c.z)));
      for (let j = z0; j <= z1; j++) for (let i = x0; i <= x1; i++) {
        const s = ((b.z - c.z) * (i - c.x) + (c.x - b.x) * (j - c.z)) / d, t = ((c.z - a.z) * (i - c.x) + (a.x - c.x) * (j - c.z)) / d; if (s < 0 || t < 0 || s + t > 1) continue;
        const y = s * a.y + t * b.y + (1 - s - t) * c.y, q = j * cells + i; if (y > top[q]) { top[q] = y; solid[q] = 1; }
      }
    }
  }
  return { size, cells, top, solid, at(x, z) { const i = Math.min(cells - 1, Math.max(0, Math.floor((x + half) / step))), j = Math.min(cells - 1, Math.max(0, Math.floor((z + half) / step))); return top[j * cells + i]; } };
}

// Small waves as slopes, one tile that repeats without a seam: r, g the slope along x and z, b the height. Many short waves with a common wind, not noise.
export function rippleSheet(n = 256, wind = 0, seed = 5) {
  const r = rng(seed), W = []; for (let k = 0; k < 70; k++) { const m = 2 + Math.pow(r(), 1.7) * 26, a = wind + r.gauss() * 0.8, x = Math.round(Math.cos(a) * m), y = Math.round(Math.sin(a) * m), q = Math.hypot(x, y); if (q > 1) W.push([x, y, Math.pow(q, -1.55), r() * 6.283]); }
  const f = new Float32Array(n * n * 3); let big = 0;
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { let h = 0, sx = 0, sy = 0; for (const [x, y, amp, ph] of W) { const p = 6.283185 * (x * i + y * j) / n + ph, c = Math.cos(p) * amp; h += Math.sin(p) * amp; sx += c * x; sy += c * y; } const o = (j * n + i) * 3; f[o] = sx; f[o + 1] = sy; f[o + 2] = h; big = Math.max(big, Math.abs(sx), Math.abs(sy)); }
  const d = new Uint8Array(n * n * 4); let hi = 0; for (let i = 2; i < f.length; i += 3) hi = Math.max(hi, Math.abs(f[i]));
  for (let i = 0; i < n * n; i++) { d[i * 4] = 127.5 + 127.5 * f[i * 3] / big; d[i * 4 + 1] = 127.5 + 127.5 * f[i * 3 + 1] / big; d[i * 4 + 2] = 127.5 + 127.5 * f[i * 3 + 2] / hi; d[i * 4 + 3] = 255; }
  const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t;
}

export class Shallows {
  // map: from heights(). level: the still water. waves: [{ height, period, toward (radians, 0 is +x), phase }] come in from the edges where it is deeper than `open`.
  // dry: seconds in which the wet line on a rock or a beach sinks by one metre. loose, raft: how much of its life a speck of thin foam and of thick foam uses in a second. drops: about how many spray clusters.
  constructor(stage, { map, level = 0, waves = [], open = 1.2, band = 0.1, dry = 45, rough = 0.028, soak = 0.004, loose = 0.6, raft = 0.16, drops = 4096, step = 1 / 120 } = {}) {
    const { renderer } = stage, N = map.cells, size = map.size, dx = size / N; Object.assign(this, { renderer, map, cells: N, size, level, dx, step, debt: 0, time: 0, stepped: 0 });
    // how deep the open sea is at the edge: the waves there move as fast as that depth lets them
    let deep = 0; for (let i = 0; i < N; i++) for (const q of [i, (N - 1) * N + i, i * N, i * N + N - 1]) deep = Math.max(deep, level - map.top[q]); this.deep = deep = Math.max(deep, 0.5);
    const u = this.u = { t: uniform(0), dt: uniform(step), long: uniform(1 / 60), swell: uniform(1), dry: uniform(dry), loose: uniform(loose), raft: uniform(raft), turn: uniform(0), foam: uniform(1), spray: uniform(1), poke: uniform(new THREE.Vector4(0, 0, 1, 0)) };

    const target = (type, filter) => { const t = new THREE.RenderTarget(N, N, { type, format: THREE.RGBAFormat, magFilter: filter, minFilter: filter, depthBuffer: false, generateMipmaps: false }); t.texture.colorSpace = THREE.NoColorSpace; return t; };
    const F32 = THREE.FloatType, F16 = THREE.HalfFloatType, NEAR = THREE.NearestFilter, LIN = THREE.LinearFilter;
    this.S = [target(F32, NEAR), target(F32, NEAR)]; // depth, flow along x, flow along z, ground
    this.F = [target(F16, LIN), target(F16, LIN)];   // foam on top, air below, the highest recent water, air being beaten in right now
    this.P = [target(F32, NEAR), target(F32, NEAR)]; // how far the pattern of the foam has been carried, twice, taking turns to start afresh
    this.W = target(F16, LIN); this.V = target(F16, LIN);                       // for the eye: height of the surface (carried on under dry ground), its two slopes, depth
    const g = new Float32Array(N * N * 4); for (let i = 0; i < N * N; i++) { g[i * 4] = map.top[i]; g[i * 4 + 1] = map.solid[i]; }
    this.ground = new THREE.DataTexture(g, N, N, THREE.RGBAFormat, F32); this.ground.needsUpdate = true;
    const half = new Uint16Array(N * N * 4); for (let i = 0; i < half.length; i++) half[i] = THREE.DataUtils.toHalfFloat(g[i]);
    this.groundSoft = new THREE.DataTexture(half, N, N, THREE.RGBAFormat, F16, undefined, undefined, undefined, LIN, LIN); this.groundSoft.needsUpdate = true;

    const S = this.nS = textureLoad(this.S[0].texture, ivec2(0)), Fo = this.nF = texture(this.F[0].texture), P = this.nP = textureLoad(this.P[0].texture, ivec2(0)), V = this.nV = texture(this.V.texture), W = texture(this.W.texture), ground = textureLoad(this.ground, ivec2(0)), soft = texture(this.groundSoft);
    const cell = ivec2(floor(uv().mul(N))), keep = (c) => clamp(c, ivec2(0), ivec2(N - 1)), s = (i, j) => S.load(keep(cell.add(ivec2(i, j)))), minmod = (a, b) => select(a.mul(b).greaterThan(0), sign(a).mul(min(abs(a), abs(b))), float(0)), mm4 = (a, b) => sign(a).add(sign(b)).mul(0.5).mul(min(abs(a), abs(b)));
    // between cells of a picture that cannot be filtered by the card
    const between = (node, q) => { const f = q.sub(0.5).toVar(), i = ivec2(floor(f)).toVar(), r = fract(f), at = (x, y) => node.load(keep(i.add(ivec2(x, y)))); return mix(mix(at(0, 0), at(1, 0), r.x), mix(at(0, 1), at(1, 1), r.x), r.y); };
    const place = uv().sub(0.5).mul(size);

    // The sea outside: its height at a place and time. Crests are narrower than troughs. Also used for the far water, so there is no seam.
    this.swell = (p, t) => { let sum = float(0); for (const w of waves) { const c = Math.sqrt(G * deep), k = 6.283185 / (w.period * c), ph = p.x.mul(Math.cos(w.toward) * k).add(p.y.mul(Math.sin(w.toward) * k)).sub(t.mul(6.283185 / w.period)).add(w.phase ?? 0), over = p.x.mul(-Math.sin(w.toward)).add(p.y.mul(Math.cos(w.toward))), n = waves.indexOf(w), far = sin(over.mul(0.19 + n * 0.07).add(n * 2.1).add(t.mul(0.23))).mul(0.6).add(sin(over.mul(0.43 + n * 0.05).add(n * 4.7).sub(t.mul(0.31))).mul(0.4)), q = sin(ph.add(far.mul(0.55))).mul(0.5).add(0.5); sum = sum.add(q.mul(q).sub(0.375).mul(w.height).mul(sin(over.mul(0.127 + n * 0.04).add(ph.mul(0.21)).add(n * 1.9)).mul(0.38).add(0.92))); } return sum.mul(u.swell); };
    const way = waves.reduce((v, w) => v.add(new THREE.Vector2(Math.cos(w.toward), Math.sin(w.toward)).multiplyScalar(w.height)), new THREE.Vector2()).normalize(); this.way = way;
    const edge = (p) => { const d = min(min(p.x, p.x.oneMinus()), min(p.y, p.y.oneMinus())); return smoothstep(band, band * 0.15, d); };

    // --- the water: one step ---
    const speedOf = (q) => { const h2 = q.x.mul(q.x); return q.yz.mul(q.x.mul(2)).div(h2.add(max(h2, 4e-4))); };
    const prim = (q) => { const v = speedOf(q); return vec4(q.x, v.x, v.y, q.x.add(q.w)).toVar(); };
    // what flows through the border between two cells, a on the low side, b on the high side; m is the speed across it, n along it. Ground may jump: a wall lets nothing through.
    const border = (a, b, m, n) => {
      const za = a.w.sub(a.x), zb = b.w.sub(b.x), z = max(za, zb), ha = max(a.w.sub(z), 0).toVar(), hb = max(b.w.sub(z), 0).toVar(), ua = a[m], ub = b[m], ca = sqrt(ha.mul(G)), cb = sqrt(hb.mul(G));
      const lo = min(min(ua.sub(ca), ub.sub(cb)), 0).toVar(), hi = max(max(ua.add(ca), ub.add(cb)), 0).toVar(), w = hi.sub(lo).max(1e-5), qa = ha.mul(ua), qb = hb.mul(ub);
      const mass = hi.mul(qa).sub(lo.mul(qb)).add(hi.mul(lo).mul(hb.sub(ha))).div(w).toVar(), push = hi.mul(qa.mul(ua).add(ha.mul(ha).mul(G / 2))).sub(lo.mul(qb.mul(ub).add(hb.mul(hb).mul(G / 2)))).add(hi.mul(lo).mul(qb.sub(qa))).div(w).toVar();
      return { mass, low: push.add(a.x.mul(a.x).sub(ha.mul(ha)).mul(G / 2)), high: push.add(b.x.mul(b.x).sub(hb.mul(hb)).mul(G / 2)), side: mass.mul(select(mass.greaterThan(0), a[n], b[n])) };
    };
    const water = Fn(() => {
      const c0 = s(0, 0).toVar(), c = prim(c0), old = c0.x.toVar(), out = { h: float(0), x: float(0), y: float(0) };
      for (const [i, j, m, n] of [[1, 0, 'y', 'z'], [0, 1, 'z', 'y']]) {
        const a2 = prim(s(-2 * i, -2 * j)), a = prim(s(-i, -j)), b = prim(s(i, j)), b2 = prim(s(2 * i, 2 * j)), half1 = (l, q, r) => mm4(q.sub(l), r.sub(q)).mul(0.5).toVar(), da = half1(a2, a, c), dc = half1(a, c, b), db = half1(c, b, b2);
        const left = border(a.add(da).toVar(), c.sub(dc).toVar(), m, n), right = border(c.add(dc).toVar(), b.sub(db).toVar(), m, n), lo = c.sub(dc), hi = c.add(dc), lean = lo.x.add(hi.x).mul(hi.w.sub(hi.x).sub(lo.w.sub(lo.x))).mul(-G / 2);
        out.h = out.h.sub(right.mass).add(left.mass); const main = left.high.sub(right.low).add(lean), along = left.side.sub(right.side); if (i) { out.x = out.x.add(main); out.y = out.y.add(along); } else { out.y = out.y.add(main); out.x = out.x.add(along); }
      }
      const k = u.dt.div(dx), h = max(old.add(out.h.mul(k)), 0).toVar(), q = c0.yz.add(vec2(out.x, out.y).mul(k)).toVar();
      const far2 = place.sub(u.poke.xy), s2 = dot(far2, far2).div(u.poke.z.mul(u.poke.z)); h.assign(max(h.add(u.poke.w.mul(s2.oneMinus()).mul(exp(s2.negate())).mul(smoothstep(0.02, 0.2, h))), 0)); // a push: as much goes down in the middle as comes up round it
      const v = length(q).div(max(h, 0.01)); q.divAssign(u.dt.mul(G * rough * rough).mul(v).div(pow(max(h, 0.01), 4 / 3)).add(1)); q.mulAssign(min(float(9).div(v.max(1e-4)), 1)); // the bottom holds thin water back
      h.assign(max(h.sub(u.dt.mul(soak).mul(smoothstep(level, level + 0.05, c0.w))), 0)); // a beach drinks what is left on it
      const want = this.swell(place, u.t).toVar(), pull = edge(uv()).mul(smoothstep(open * 0.7, open, float(level).sub(c0.w))).mul(u.dt.mul(5)).clamp(0, 1), H = float(level).sub(c0.w).add(want), sea = H.mul(want).mul(Math.sqrt(G / deep));
      h.assign(mix(h, max(H, 0), pull)); q.assign(mix(q, vec2(way.x, way.y).mul(sea), pull)); q.assign(select(h.lessThan(0.002), vec2(0), q));
      return vec4(h, q, c0.w);
    });

    // --- what the water carries: once a frame ---
    const carry = Fn(() => {
      const c0 = s(0, 0).toVar(), wet = smoothstep(0.004, 0.03, c0.x), v = speedOf(c0).toVar(), vr = speedOf(s(1, 0)), vl = speedOf(s(-1, 0)), vu = speedOf(s(0, 1)), vd = speedOf(s(0, -1)), ax = vr.sub(vl).mul(0.5).toVar(), ay = vu.sub(vd).mul(0.5).toVar();
      const back = uv().sub(v.mul(u.long).div(size)), was = Fo.sample(back).level(0).toVar(), here = Fo.sample(uv()).level(0);
      // Where is air trapped? Where water runs into water (full weight), shears or turns (less), and only if it is fast.
      const squeeze = min(vec2(ax.x, ay.y), 0), shear = ax.y.add(ay.x).mul(0.5), spin = ax.y.sub(ay.x).mul(0.5), clash = sqrt(dot(squeeze, squeeze).mul(2.6).add(shear.mul(shear).mul(0.45)).add(spin.mul(spin).mul(0.12))), fast = length(v), e = (q) => select(q.x.greaterThan(0.01), q.x.add(q.w), c0.x.add(c0.w)), lean = length(vec2(e(s(1, 0)).sub(e(s(-1, 0))), e(s(0, 1)).sub(e(s(0, -1))))).div(2 * dx);
      const dryBy = min(min(s(1, 0).x, s(-1, 0).x), min(s(0, 1).x, s(0, -1).x)), over = soft.sample(uv()).y.mul(smoothstep(0.9, 0.15, c0.x)).mul(smoothstep(0.3, 1.2, fast)).mul(0.4), rim = smoothstep(0.02, 0.004, dryBy).mul(smoothstep(0.012, 0.03, c0.x)).mul(smoothstep(0.35, 1.3, fast)).mul(0.5);
      const beat = max(smoothstep(0.12, 0.6, clash).mul(smoothstep(0.4, 1.7, fast)), smoothstep(0.03, 0.12, squeeze.x.add(squeeze.y).negate()).mul(smoothstep(0.16, 0.42, lean))).mul(wet).max(rim).max(over.mul(wet)).mul(edge(uv()).oneMinus()).toVar();
      // Air below comes up and is foam only then: so foam goes on welling up behind a wave that has passed.
      const up = was.y.mul(exp(u.long.mul(-0.55)).oneMinus()), air = was.y.sub(up).add(beat.mul(u.long).mul(2.6)).min(1.6);
      // Thick foam drains slowly, thin foam tears fast: a hole that opens grows, and sheets end as lace instead of fading.
      const age = mix(u.loose, u.raft, smoothstep(0.15, 0.95, was.x)), foam = was.x.mul(exp(u.long.mul(age).negate())).toVar(); foam.addAssign(up.mul(0.8).add(beat.mul(u.long).mul(2.7)).mul(u.foam).mul(foam.oneMinus().max(0)));
      const by = max(max(soft.sample(uv().add(vec2(2 / N, 0))).y, soft.sample(uv().sub(vec2(2 / N, 0))).y), max(soft.sample(uv().add(vec2(0, 2 / N))).y, soft.sample(uv().sub(vec2(0, 2 / N))).y)), line = max(select(c0.x.greaterThan(0.012), c0.x.add(c0.w).add(beat.mul(0.9).add(fast.mul(fast).mul(1.1 / G)).mul(by).mul(1.5)), float(-50)), max(here.z.sub(u.long.div(u.dry)), c0.w.sub(0.6))); // the wet line sinks as things dry
      return vec4(foam.mul(wet), air.mul(wet), line, beat);
    });
    const drift = Fn(() => {
      const v = speedOf(s(0, 0)), back = v.mul(u.long).negate().toVar(), was = between(P, uv().mul(N).add(back.div(dx))).toVar(), a = was.xy.add(back), b = was.zw.add(back);
      return vec4(select(u.turn.equal(1), vec2(0), a), select(u.turn.equal(2), vec2(0), b));
    });
    // --- for the eye ---
    const bent = this.bent = (p) => { const a = grain(p.mul(0.017).add(vec2(0, u.t.mul(0.004)))).level(0), b = grain(p.mul(0.061).sub(vec2(u.t.mul(0.011), 0))).level(0); return p.add(a.ra.sub(0.5).mul(3.4)).add(b.ar.sub(0.5).mul(1.5)); };
    const smoothS = (q) => between(S, q.div(size).add(0.5).mul(N));
    const view = Fn(() => {
      const c = s(0, 0).toVar(), here = bent(place).toVar(), hard = soft.sample(uv()).y.max(soft.sample(here.div(size).add(0.5)).y), from = mix(here, place, smoothstep(0.02, 0.3, hard)).toVar();
      const beat = Fo.sample(from.div(size).add(0.5)).level(0).w, wide = max(beat, Fo.sample(from.sub(vec2(way.x, way.y).mul(0.7)).div(size).add(0.5)).level(0).w).mul(smoothstep(0.3, 0, hard)).toVar();
      const sum = float(0).toVar(), n = float(0).toVar(), add = (o, k) => { const q = smoothS(from.add(o)).toVar(), w = smoothstep(0.004, 0.03, q.x).mul(k).toVar(); sum.addAssign(q.x.add(q.w).mul(w)); n.addAssign(w); };
      add(vec2(0), 1); for (const [x, z] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { add(vec2(x, z).mul(0.5), wide); add(vec2(x, z).mul(1.25), wide.mul(0.75)); }
      const near = float(0).toVar(), m = float(0).toVar(); for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) if (i || j) { const q = s(i, j).toVar(), w = smoothstep(0.004, 0.03, q.x); near.addAssign(q.x.add(q.w).mul(w)); m.addAssign(w); }
      const got = smoothstep(0.02, 0.4, n), dry = select(m.greaterThan(0.01), min(near.div(m.max(1e-3)), c.w.sub(0.03)), min(c.w.sub(0.15), level)), y = mix(dry, sum.div(n.max(1e-3)), got);
      return vec4(select(hard.greaterThan(0.3), mix(dry, c.x.add(c.w), smoothstep(0.05, 0.16, c.x)), y), wide, 0, c.w);
    });
    // slopes and depth from that surface, not from the water underneath
    const lean = Fn(() => { const o = 1 / N, at = (x, y) => W.sample(uv().add(vec2(x * o, y * o))).level(0).x, c = W.sample(uv()).level(0); return vec4(c.x, at(1, 0).sub(at(-1, 0)).div(2 * dx), at(0, 1).sub(at(0, -1)).div(2 * dx), c.x.sub(c.w).max(0)); });
    const start = Fn(() => { const z = ground.load(cell).x, h = max(float(level).sub(z), 0); return vec4(h, 0, 0, z); });

    // --- spray: each cluster lives in one point of a small picture; a dead one looks at one random cell a frame and is born there if air is being beaten in ---
    const M = this.M = Math.max(8, Math.round(Math.sqrt(drops))), small = () => { const t = new THREE.RenderTarget(M, M, { type: F32, format: THREE.RGBAFormat, magFilter: NEAR, minFilter: NEAR, depthBuffer: false, count: 1 }); t.texture.colorSpace = THREE.NoColorSpace; return t; };
    this.A = [small(), small()]; this.B = [small(), small()]; const A = this.nA = textureLoad(this.A[0].texture, ivec2(0)), B = this.nB = textureLoad(this.B[0].texture, ivec2(0)), me = ivec2(floor(uv().mul(M)));
    const chance = (k) => fract(sin(dot(vec3(vec2(me), u.t.mul(7.13).add(k)), vec3(12.9898, 78.233, 37.719))).mul(43758.5453));
    const flight = (which) => Fn(() => {
      const a = A.load(me).toVar(), b = B.load(me).toVar(), r = vec2(chance(1.7), chance(5.3)).toVar(), q = keep(ivec2(floor(r.mul(N)))), beat = Fo.sample(r).level(0).w, w = S.load(q).toVar(), v = speedOf(w).toVar(), fast = length(v), e = vec3(chance(9.1), chance(2.9), chance(6.7)).toVar();
      // does the way lead into a wall? then the push goes up
      const ahead = S.load(keep(ivec2(floor(r.add(normalize(v.add(1e-4)).mul(dx * 2.5 / size)).mul(N))))).w, wall = smoothstep(0.3, 1.2, ahead.sub(w.x.add(w.w))), born = a.w.lessThanEqual(0).and(chance(3.3).lessThan(beat.mul(smoothstep(0.6, 2.2, fast)).mul(u.spray).mul(wall.mul(9).add(smoothstep(0.25, 0.9, w.x).mul(0.6))))).and(w.x.greaterThan(0.05));
      const pos = vec3(r.x.sub(0.5).mul(size), w.x.add(w.w), r.y.sub(0.5).mul(size)), out = vec3(v.x.mul(mix(1.05, 0.1, wall)).add(e.x.sub(0.5).mul(fast).mul(0.7)), fast.mul(mix(0.5, 1.7, wall)).mul(e.y.mul(0.85).add(0.35)), v.y.mul(mix(1.05, 0.1, wall)).add(e.z.sub(0.5).mul(fast).mul(0.7)));
      const drag = mix(0.5, 1.9, b.w), dt = u.long, nv = b.xyz.mul(exp(drag.mul(dt).negate())).add(vec3(0, -G, 0).mul(dt)), np = a.xyz.add(nv.mul(dt)), under = S.load(keep(ivec2(floor(np.xz.div(size).add(0.5).mul(N))))), left = select(np.y.lessThan(under.x.add(under.w).sub(0.05)), float(0), a.w.sub(dt)); // it ends on water and on rock
      return which ? select(born, vec4(out, e.x), vec4(nv, b.w)) : select(born, vec4(pos.add(e.sub(0.5).mul(vec3(0.5, 0.3, 0.5))), mix(0.7, 1.7, e.z)), vec4(np, left));
    });

    const pass = (fn) => { const m = new THREE.NodeMaterial(); m.fragmentNode = fn(); m.depthTest = m.depthWrite = false; m.blending = THREE.NoBlending; m.toneMapped = false; m.fog = false; return m; };
    this.m = { start: pass(start), water: pass(water), carry: pass(carry), drift: pass(drift), view: pass(view), lean: pass(lean), a: pass(flight(0)), b: pass(flight(1)), zero: pass(Fn(() => vec4(0))), line: pass(Fn(() => vec4(0, 0, ground.load(cell).x.sub(0.6), 0))) };
    this.quad = new THREE.QuadMesh(); this.soft = soft; this.between = between; this.reset();
  }
  into(target, material) { this.quad.material = material; this.renderer.setRenderTarget(target); this.quad.render(this.renderer); }
  guard(work) { const r = this.renderer, t = r.getRenderTarget(), m = r.getMRT(), c = r.autoClear; r.setMRT(null); r.autoClear = false; work(); r.setRenderTarget(t); r.setMRT(m); r.autoClear = c; }
  swap(pair, node, material) { this.into(pair[1], material); pair.reverse(); node.value = pair[0].texture; }
  reset() {
    this.time = this.debt = this.stepped = 0; this.u.t.value = 0; const { m } = this;
    this.guard(() => { for (const t of this.S) this.into(t, m.start); for (const t of this.F) this.into(t, m.line); for (const t of [...this.P, ...this.A, ...this.B]) this.into(t, m.zero); this.into(this.W, m.view); this.into(this.V, m.lean); });
  }
  // Equal small steps, however long the frame was. After a long pause it does not try to catch up.
  update(dt) {
    this.debt = Math.min(this.debt + dt, 0.05); let n = Math.floor(this.debt / this.step + 1e-6); if (!n) return; this.debt -= n * this.step; const { u, m } = this;
    this.guard(() => {
      for (let i = 0; i < n; i++) { this.time += this.step; u.t.value = this.time; this.swap(this.S, this.nS, m.water); u.poke.value.w = 0; }
      u.long.value = n * this.step; const life = 7, half = Math.floor(this.time / (life / 2)), was = Math.floor((this.time - u.long.value) / (life / 2)); u.turn.value = half !== was ? (half % 2 ? 2 : 1) : 0; // which of the two patterns starts afresh, always while it is unseen
      this.swap(this.F, this.nF, m.carry); this.swap(this.P, this.nP, m.drift); this.into(this.B[1], m.b); this.into(this.A[1], m.a); this.A.reverse(); this.B.reverse(); this.nA.value = this.A[0].texture; this.nB.value = this.B[0].texture; this.into(this.W, m.view); this.into(this.V, m.lean);
      const k = (this.time / life) % 1; this.blend.value = 1 - Math.abs(k * 2 - 1); // the first pattern is full in the middle of its life
    });
  }
  blend = uniform(0);
  // Something falls in, a hand strikes the water: rings run out from there. lift under 0 pushes the middle down.
  poke(x, z, { radius = 0.8, lift = -0.4 } = {}) { this.u.poke.value.set(x, z, radius, lift); }
  // Let it run before anybody looks: a sea does not begin when the page opens.
  run(seconds) { for (let t = 0; t < seconds; t += 1 / 60) this.update(1 / 60); }
  // Nodes for any surface that stands by the water. All take a place in the world.
  at(p) { return p.div(this.size).add(0.5); }
  look(p) { return this.nV.sample(this.at(p)); }       // surface, slope x, slope z, depth
  froth(p) { return this.nF.sample(this.at(this.bent(p))); } // the same, read from the same bent place as the surface
  life(p) { return this.nF.sample(this.at(p)); }       // foam, air below, wet line, air being beaten in
  floor(p) { return this.soft.sample(this.at(p)); }    // ground, 1 where something solid stands
  // How wet is this point? For a rock ask a little outside of it, along its normal.
  wet(point, normal) { const by = (k) => this.life(point.xz.add(normal.xz.mul(this.dx * k))).z; return smoothstep(-0.45, 0.1, max(by(2), by(4.5)).sub(point.y).add(grain(point.xz.add(point.y).mul(0.13)).r.sub(0.5).mul(0.5))); }
  dispose() { for (const t of [...this.S, ...this.F, ...this.P, ...this.A, ...this.B, this.V, this.W, this.ground, this.groundSoft]) t.dispose(); for (const k of Object.values(this.m)) k.dispose(); }
}

// A square ring of ground round the sheet, its steps growing with distance
function ring(inner, outer, side = 96) {
  const pos = [], ix = [], rings = 46, grow = Math.pow(outer / inner, 1 / rings), n = side * 4;
  for (let k = 0; k <= rings; k++) { const h = inner * Math.pow(grow, k); for (let i = 0; i < n; i++) { const e = Math.floor(i / side), f = (i % side) / side * 2 - 1; const [x, z] = [[f, -1], [1, f], [-f, 1], [-1, -f]][e]; pos.push(x * h, 0, z * h); } }
  for (let k = 0; k < rings; k++) for (let i = 0; i < n; i++) { const a = k * n + i, b = k * n + (i + 1) % n, c = a + n, d = b + n; ix.push(a, b, c, b, d, c); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(pos.map((_, i) => (i % 3 === 1 ? 1 : 0)), 3)); g.setIndex(ix); return g;
}

// The sheet of water as a mesh. far: metres; then it is the sea outside instead, out to there, with the same look. bottom(xz, y, solid): the colour of the ground there, as a node (solid is 1 on what stands in the water): it is seen through the water, so shores have no edge.
// absorb: what a metre of water takes from red, green and blue. body: the colour it scatters back. milk: the colour of air under the surface.
export function waterSheet(water, { bottom, absorb = [0.8, 0.19, 0.14], body = '#06485e', milk = '#7cc7c6', foam = '#fbfcfb', ripple = 0.16, lumps = 0.42, ripples = rippleSheet(), through = 0.5, sun = null, far = 0 } = {}) {
  const N = water.cells, size = water.size, L = water.dx, t = water.u.t, g = far ? ring(size / 2 - 4 * L, far) : new THREE.PlaneGeometry(size - L, size - L, N - 1, N - 1).rotateX(-Math.PI / 2);
  const u = { absorb: uniform(new THREE.Vector3(...absorb)), body: uniform(new THREE.Color(body)), milk: uniform(new THREE.Color(milk)), foam: uniform(new THREE.Color(foam)), ripple: uniform(ripple), lumps: uniform(lumps), through: uniform(through) };
  const m = new THREE.MeshStandardNodeMaterial({ roughness: 0.05, metalness: 0 }), sheet = texture(ripples);
  const p = positionWorld.xz, tall = (q) => water.swell(q, t).mul(smoothstep(far || 1, (far || 1) * 0.3, length(q))).add(water.level), q0 = positionGeometry.xz, lump = (q) => grain(q.mul(0.09).add(vec2(0, t.mul(0.05)))).level(0).r.sub(0.5).add(grain(q.mul(0.24).sub(vec2(t.mul(0.09), 0))).level(0).a.sub(0.5).mul(0.6)), up = far ? tall(q0).sub(smoothstep(size / 2 + L, size / 2 - L * 2, max(abs(q0.x), abs(q0.y))).mul(0.06)) : water.look(q0).level(0).x.add(lump(q0).mul(water.froth(q0).level(0).w.min(0.8)).mul(u.lumps)); m.positionNode = vec3(positionGeometry.x, up, positionGeometry.z);
  const v = (far ? vec4(tall(p), tall(p.add(vec2(0.5, 0))).sub(tall(p.sub(vec2(0.5, 0)))), tall(p.add(vec2(0, 0.5))).sub(tall(p.sub(vec2(0, 0.5)))), water.deep) : water.look(p)).toVar(), life = (far ? vec4(0, 0, -50, 0) : water.froth(p)).toVar(), ground = (far ? vec4(water.level - water.deep, 0, 0, 0) : water.floor(p)).toVar(), depth = max(positionWorld.y.sub(ground.x), 0).toVar();
  const d = (far ? vec4(0) : water.between(water.nP, water.at(p).mul(N))).toVar(), dist = length(cameraPosition.sub(positionWorld));
  // small waves ride on the water: carried by it, and blown over it
  const turned = (q, a) => vec2(q.x.mul(Math.cos(a)).sub(q.y.mul(Math.sin(a))), q.x.mul(Math.sin(a)).add(q.y.mul(Math.cos(a)))), rip = (scale, a, vz) => turned(sheet.sample(turned(p, a).div(scale).add(vec2(0, vz).mul(t))).xy.sub(0.5).mul(2), -a), off = (a, b) => smoothstep(b, a, dist), chop = rip(47, -0.35, -0.02).mul(0.5).add(rip(9.7, 0.25, -0.05).mul(off(60, 260).mul(0.65).add(0.15))).add(rip(3.7, -0.6, -0.1).mul(off(25, 90))).add(rip(1.31, 0.95, -0.21).mul(0.75).mul(off(10, 40))).toVar();
  const pp = p.sub(vec2(water.way.x, water.way.y).mul(positionWorld.y.sub(water.level)).mul(1.1)).toVar(), boil = smoothstep(0.1, 0.5, life.w).toVar(), churn = pp.add(vec2(water.way.x, water.way.y).mul(t.mul(-0.8))).add(grain(pp.mul(0.06).add(t.mul(0.03))).ra.mul(1.2)).toVar();
  // The foam. Two patterns, each carried by the water for seven seconds; how much foam there is decides how much of the pattern shows.
  const lace = (q) => { const w = grain(q.mul(0.031).add(0.37)).rg.sub(0.5).mul(0.55), a = grain(q.mul(0.052).add(w.mul(0.1))), b = grain(q.mul(0.137).add(w.mul(0.16)).add(0.31)), c = grain(q.mul(0.41).add(0.7)); return a.b.mul(0.42).add(b.b.mul(0.36)).add(c.b.mul(0.16)).add(a.r.mul(0.22)).add(c.g.mul(0.1)); };
  const net = mix(mix(lace(pp.add(d.zw)), lace(pp.add(d.xy)), water.blend), lace(churn.mul(1.6)), boil.mul(0.85)).toVar(), fq = mix(pp.add(mix(d.zw, d.xy, water.blend)), churn, select(boil.greaterThan(0.5), 1, 0)).toVar(), fine = grain(fq.mul(0.9)).toVar(), fall = smoothstep(0.9, 1.9, length(v.yz)).mul(far ? 0 : 0.8), have = max(life.x.add(life.w.mul(0.52)), fall).min(1.05).toVar(), film = smoothstep(0, 0.2, net.sub(float(0.88).sub(have.mul(0.53)))).mul(smoothstep(0.02, 0.14, have)).toVar();
  const specks = smoothstep(0.2, 0.6, fine.b.mul(0.7).add(fine.g.mul(0.5))), cover = film.mul(mix(specks.mul(0.75).add(0.25), 1, smoothstep(0.35, 1, film.mul(have.add(0.25))))).clamp(0, 1).toVar();
  const steep = vec2(v.y, v.z), calm = cover.oneMinus(), normal = normalize(vec3(steep.x.negate(), 1, steep.y.negate()).sub(vec3(chop.x, 0, chop.y).mul(u.ripple).mul(calm).mul(smoothstep(0.02, 0.3, depth)))).toVar();
  // Foam has a little height of its own, so light catches its lumps. The slope is read from the pattern, never from screen derivatives: those break into squares.
  const e1 = 0.05, e2 = 0.16, h1 = (o) => grain(fq.add(o).mul(0.9)).r, h2 = (o) => grain(fq.add(o).mul(0.27)).a, m1 = h1(vec2(0)), m2 = h2(vec2(0)), lumpy = vec2(h1(vec2(e1, 0)).sub(m1), h1(vec2(0, e1)).sub(m1)).mul(0.045 / e1).mul(smoothstep(40, 8, dist)).add(vec2(h2(vec2(e2, 0)).sub(m2), h2(vec2(0, e2)).sub(m2)).mul(0.2 / e2).mul(smoothstep(110, 30, dist))).mul(have.mul(0.6).add(0.4));
  const foamN = normalize(vec3(steep.x.add(lumpy.x).negate(), 1, steep.y.add(lumpy.y).negate()));
  m.normalNode = transformNormalToView(normalize(mix(normal, foamN, cover)));
  // What is seen through it: the way down and back, bent at the surface.
  const eye = normalize(cameraPosition.sub(positionWorld)), down = refract(eye.negate(), normal, float(0.75)), way = depth.div(max(down.y.negate(), 0.25)).min(14).toVar(), foot = p.add(down.xz.mul(way.min(3))), under = far ? vec4(water.level - water.deep, 0, 0, 0) : water.floor(foot);
  const clear = exp(u.absorb.mul(way.add(depth.mul(0.8))).negate()).toVar(), nets = sheet.sample(turned(foot, 0.7).div(4.3).add(vec2(0.02, 0.03).mul(t))).b.sub(sheet.sample(turned(foot, -0.9).div(3.4).sub(vec2(0.03, 0.02).mul(t))).b), light = exp(abs(nets).mul(-11)).mul(0.55).add(0.86), shine = mix(float(1), light, smoothstep(0.05, 0.5, depth).mul(smoothstep(6, 1.5, depth)));
  const seen = bottom(foot, under.x, under.y).mul(clear).mul(shine), scatter = u.body.mul(clear.g.oneMinus().mul(0.85).add(clear.r.oneMinus().mul(0.15))), air = life.y.mul(depth.min(1.2)).mul(1.5), cloudy = air.div(air.add(0.55)).mul(smoothstep(0.03, 0.4, depth));
  const deepColour = mix(seen.add(scatter), u.milk, cloudy.mul(0.72)).toVar(), white = mix(mix(deepColour, u.foam, 0.72), u.foam, smoothstep(0.3, 1, have.mul(film).mul(specks.mul(0.35).add(0.75)))).mul(specks.mul(0.2).add(0.8));
  m.colorNode = vec4(mix(deepColour, white, cover.mul(smoothstep(0.004, 0.03, depth))), 1);
  m.roughnessNode = mix(smoothstep(12, 220, dist).mul(0.24).add(0.05), float(0.75), cover); // small waves lost to distance become roughness
  if (sun) { const back = max(dot(eye.negate().xz.normalize(), sun.dir.xz.normalize()), 0), lift = smoothstep(0.1, 0.9, positionWorld.y.sub(water.level)).mul(smoothstep(0.08, 0.5, length(steep))); m.emissiveNode = u.milk.mul(u.body.add(0.12)).mul(sun.colour).mul(back.mul(back)).mul(lift).mul(u.through).mul(cover.oneMinus()); } // sun through a thin crest
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.receiveShadow = true; mesh.name = 'water'; mesh.userData.u = u; mesh.userData.parts = { net, cover, have, cloudy }; return mesh;
}

// The spray as clusters of drops, stretched along their flight, torn as they age.
export function sprayOf(water, { size = 0.62, colour = '#ffffff', light = 1 } = {}) {
  const M = water.M, g = new THREE.InstancedBufferGeometry(), q = new THREE.PlaneGeometry(1, 1); g.setIndex(q.index); g.setAttribute('position', q.attributes.position); g.setAttribute('uv', q.attributes.uv); g.setAttribute('normal', q.attributes.normal); g.instanceCount = M * M;
  const id = new Float32Array(M * M * 2); for (let i = 0; i < M * M; i++) { id[i * 2] = i % M; id[i * 2 + 1] = Math.floor(i / M); } g.setAttribute('slot', new THREE.InstancedBufferAttribute(id, 2));
  const m = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide }), slot = attribute('slot', 'vec2'), at = ivec2(slot), a = water.nA.load(at), b = water.nB.load(at), tint = uniform(new THREE.Color(colour)), power = uniform(light), left = varying(a.w), seed = varying(b.w);
  m.vertexNode = Fn(() => {
    const c = cameraViewMatrix.mul(vec4(a.xyz, 1)), v = cameraViewMatrix.mul(vec4(b.xyz, 0)).xy, fast = length(v), up = select(fast.greaterThan(0.05), v.div(fast.max(0.01)), vec2(0, 1)), wide = b.w.mul(0.9).add(0.5).mul(size).mul(smoothstep(1.7, 0.9, a.w).mul(0.9).add(0.45)), long = wide.mul(fast.mul(0.22).add(1));
    return select(a.w.greaterThan(0), cameraProjectionMatrix.mul(c.add(vec4(vec2(up.y, up.x.negate()).mul(positionGeometry.x).mul(wide).add(up.mul(positionGeometry.y).mul(long)), 0, 0))), vec4(0, 0, -10, 1));
  })();
  const p = uv().sub(0.5).mul(2), n = grain(uv().mul(vec2(1.5, 1.1)).add(vec2(seed, seed.mul(5.7)))), torn = grain(uv().mul(0.33).add(vec2(seed.mul(3.1), seed))), r = length(p).add(torn.r.sub(0.5).mul(1.5)), body = r.oneMinus().max(0).mul(smoothstep(1, 0.8, length(p))), big = grain(uv().mul(vec2(0.62, 0.45)).add(vec2(seed.mul(2.3), seed.mul(9.1)))).b, dots = max(smoothstep(0.27, 0.1, n.b), smoothstep(0.16, 0.07, big)).mul(smoothstep(0.02, 0.35, body)), mist = body.mul(body).mul(0.2).mul(smoothstep(0.3, 0.8, n.r));
  m.colorNode = tint.mul(power); m.opacityNode = dots.mul(1.2).add(mist).mul(smoothstep(0, 0.35, left)).mul(smoothstep(0, 0.4, body)); m.toneMapped = true;
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.renderOrder = 5; mesh.name = 'spray'; mesh.userData.u = { tint, power }; return mesh;
}
