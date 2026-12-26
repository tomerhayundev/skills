// The glass and all that is in and on it, as bodies for kit/clear.js. 1 unit = 1 cm. The first body that holds a point owns it.
import * as THREE from 'three/webgpu';
import { Fn, If, vec2, vec3, vec4, float, mix, smoothstep, length, dot, normalize, max, min, abs, pow, sin, cos, atan, fract, floor, mod, uniform, select, texture, reflect } from 'three/tsl';
import { form, IOR, sweat, ice as iceCubes, lit as light } from '@kit/clear.js';
import { noiseSheet } from '@kit/material.js';

const sheet = (p) => texture(noiseSheet(), p).level(0);
const V = (v) => vec3(v.x, v.y, v.z);
const vec = (x, y, z) => new THREE.Vector3(x, y, z);

export function makeBodies() {
  const live = { ice: uniform(0) };
  // floating things stay where they are in the world while the glass starts to turn
  const drift = (p, k = 1) => { const a = live.ice.mul(k), c = cos(a), s = sin(a); return vec3(p.x.mul(c).add(p.z.mul(s)), p.y, p.z.mul(c).sub(p.x.mul(s))); };
  // the low sun behind comes through thin things, the window in front lies on them
  const lit = (n, d, colour, at, through = 0.3, gloss = 0.4, sharp = 40) => light(n, d, colour, { lamp: at.into(-0.6, 0.45, 0.65), behind: at.into(-0.42, 0.5, -0.76), through, gloss, sharp, fill: 0.42 });

  // what the cut face of a lemon looks like, the middle at 0 and the peel at 1. Written once for all slices: the card's compiler would build every copy anew
  const lemonFace = Fn(([x, y, parts, seed]) => { // x: juice sacs, y: soft unevenness, z: how thick and pale here, w: how much wall
    const r = length(vec2(x, y)).toVar(), a = atan(y, x).div(2 * Math.PI).add(0.5).toVar(), turn = a.mul(2 * Math.PI);
    // nine or ten segments, none as wide as the next, walls that waver
    const s = a.mul(parts).add(sin(turn.add(seed)).mul(0.3)).add(sin(turn.mul(3).add(seed.mul(2))).mul(0.13)).add(sheet(vec2(r.mul(0.35), a.add(seed.mul(0.17)))).r.sub(0.5).mul(0.2)).toVar(), seg = mod(floor(s), parts), side = fract(s).sub(0.5).abs().oneMinus().sub(0.5);
    const gap = side.mul(r).mul(float(2 * Math.PI).div(parts)), tip = smoothstep(0.62, 0.8, r).mul(smoothstep(0.17, 0.02, gap)), wall = max(smoothstep(0.034, 0.012, gap), tip); // round shoulders where a segment meets the peel
    // juice sacs: long drops that point at the middle, clear inside, a pale skin round each
    const sac = sheet(vec2(a.mul(5).add(sheet(vec2(r, a.mul(2))).r.mul(0.09)), r.mul(0.34).add(seg.mul(0.37)))).b, soft = sheet(vec2(x, y).mul(0.25).add(seg.mul(0.21))).r;
    return vec4(sac, soft, max(wall.mul(0.5), smoothstep(0.84, 0.9, r).mul(0.8)), wall);
  }).setLayout({ name: 'lemonFace', type: 'vec4', inputs: ['x', 'y', 'parts', 'seed'].map((name) => ({ name, type: 'float' })) });
  const lemonTone = Fn(([x, y, h, parts, seed]) => {
    const f = lemonFace(x, y, parts, seed).toVar(), r = length(vec2(x, y)).toVar(), a = atan(y, x).div(2 * Math.PI).add(0.5).toVar(), heart = smoothstep(0.15, 0.07, r.add(sheet(vec2(a, 0.3)).g.sub(0.5).mul(0.08)));
    const pith = vec3(0.93, 0.89, 0.62), bright = sheet(vec2(x.add(y), h.mul(0.45).add(y)).mul(0.9)).g.mul(0.35).add(0.8), rind = sheet(vec2(a.mul(3), 0.5)).r.sub(0.5).mul(0.03);
    let face = mix(mix(vec3(0.74, 0.55, 0.035), vec3(0.93, 0.8, 0.2), smoothstep(0.1, 0.75, f.x.mul(0.7).add(f.y.mul(0.45)))), pith, max(f.w, heart).mul(0.8));
    for (const [px, py] of [[0.2, 0.12], [-0.16, -0.19]]) { const k = 1 / Math.hypot(px, py), qx = x.sub(px), qy = y.sub(py); face = mix(face, vec3(0.8, 0.66, 0.36), smoothstep(1.1, 0.85, length(vec2(qx.mul(px).add(qy.mul(py)).mul(k / 0.075), qx.mul(py).sub(qy.mul(px)).mul(k / 0.034))))); } // two pips
    face = mix(face, pith, smoothstep(0.845, 0.87, r.add(rind))); face = mix(face, vec3(0.9, 0.7, 0.025).mul(bright), smoothstep(0.93, 0.955, r.add(rind.mul(0.4))));
    return vec4(face, bright);
  }).setLayout({ name: 'lemonTone', type: 'vec4', inputs: ['x', 'y', 'h', 'parts', 'seed'].map((name) => ({ name, type: 'float' })) });

  // ---- lemon: a slice with rind, pith, nine segments and juice sacs ----
  function lemon(at, axis, R, half, wet, { parts = 9, seed = 0, tone = [1, 1, 1] } = {}) {
    const A = axis.clone().normalize(), U = vec(0, 1, 0).cross(A).normalize(), Vv = A.clone().cross(U);
    const d = (p) => {
      const o = p.sub(V(at)), h = dot(o, V(A)), x = dot(o, V(U)), y = dot(o, V(Vv)), a = atan(y, x);
      const r = length(vec2(x, y)).sub(float(R).add(sin(a.mul(23)).mul(0.012)));
      const q = vec2(r.add(0.16), abs(h).sub(half - 0.16));
      return length(max(q, 0)).add(min(max(q.x, q.y), 0)).sub(0.16);
    };
    const solid = (p, n, ray, eye) => {
      const o = p.sub(V(at)), x = dot(o, V(U)).div(R), y = dot(o, V(Vv)).div(R), h = dot(o, V(A)), f = lemonFace(x, y, float(parts), float(seed)).toVar(), f2 = lemonTone(x, y, h, float(parts), float(seed)).toVar();
      const r = length(vec2(x, y)), zest = vec3(0.9, 0.7, 0.025).mul(f2.w), edgeOn = smoothstep(0.75, 0.45, abs(dot(n, V(A))));
      const c = mix(f2.rgb, zest, edgeOn.mul(smoothstep(0.84, 0.92, r))), thin = max(edgeOn, f.z).oneMinus(), bn = normalize(n.add(V(U).mul(f.x.sub(0.5).mul(0.5))).add(V(Vv).mul(f.y.sub(0.5).mul(0.8))));
      return lit(bn, ray, c, eye, thin.mul(0.75).add(0.05), wet, 50).mul(vec3(...tone));
    };
    return { d, solid };
  }

  // ---- mint ----
  function leaf(base, tip, up, width) {
    const along = tip.clone().sub(base), len = along.length(); along.normalize();
    const across = up.clone().cross(along).normalize(), nor = along.clone().cross(across).normalize();
    const local = (p) => { const o = p.sub(V(base)); return vec3(dot(o, V(along)).div(len), dot(o, V(across)), dot(o, V(nor))); };
    const d = (p) => {
      const q = local(p), u = q.x, t = u.clamp(0, 1);
      const w = pow(max(sin(t.mul(Math.PI)), 0), 0.75).mul(float(1.05).sub(t.mul(0.3))).mul(width).mul(float(1).add(abs(fract(t.mul(11).sub(abs(q.y).div(width).mul(2.5))).sub(0.5)).mul(0.09))); // teeth
      const bend = q.y.mul(q.y).mul(0.3 / width).add(sin(t.mul(Math.PI)).mul(len * 0.11)).add(sin(t.mul(34).add(abs(q.y).mul(9))).mul(0.008));
      const inPlane = max(abs(q.y).sub(w), max(u.negate(), u.sub(1)).mul(len));
      return max(inPlane, abs(q.z.sub(bend)).sub(0.024)).mul(0.6);
    };
    return { d, where: (p) => { const q = local(p); return vec2(q.x.clamp(0, 1), q.y.div(width)); } };
  }
  // a tip of mint pushed in between the cubes: small leaves in the middle, larger ones round them, no bare stalk
  const stem = vec(0.75, 12.2, -0.5), leaves = [];
  for (const [turn, lift, long, wide, high] of [[2.7, 0.35, 2.9, 0.98, 0], [0.4, 0.5, 2.6, 0.9, 0.1], [4.5, 0.3, 2.5, 0.92, 0.05], [1.5, 0.75, 2.4, 0.82, 0.35], [3.6, 0.95, 2.1, 0.74, 0.5], [5.7, 0.9, 2.2, 0.72, 0.45], [2.2, 1.25, 1.6, 0.5, 0.8]]) {
    const go = vec(Math.cos(turn) * Math.cos(lift), Math.sin(lift), Math.sin(turn) * Math.cos(lift)), base = stem.clone().addScaledVector(go, 0.1).setY(stem.y + high);
    leaves.push(leaf(base, base.clone().addScaledVector(go, long), vec(-go.x * go.y, 1 - go.y * go.y, -go.z * go.y).normalize(), wide));
  }
  const mintD = (p) => leaves.reduce((m, l) => min(m, l.d(p)), form.rod(p, V(vec(0.6, 10.2, -0.7)), V(vec(0.75, 13.0, -0.5)), 0.1));
  const mint = {
    d: mintD,
    solid: (p, n, ray, at) => {
      const w = vec2(0.5, 0.9).toVar(), best = float(0.09).toVar(); // which leaf, and where on it; the colour is worked out once
      for (const l of leaves) { const d = l.d(p).toVar(); If(d.lessThan(best), () => { best.assign(d); w.assign(l.where(p)); }); }
      const t = w.x, y = w.y, rib = fract(t.mul(5.5).sub(abs(y).mul(1.7))).sub(0.5), old = sheet(p.xz.mul(0.05).add(0.3)).r, mid = smoothstep(0.09, 0.02, abs(y)), veins = smoothstep(0.11, 0.01, abs(fract(t.mul(5.5).sub(abs(y).mul(1.7))).sub(0.5))).mul(smoothstep(0.95, 0.5, abs(y)));
      const c = mix(mix(vec3(0.03, 0.12, 0.022), vec3(0.17, 0.36, 0.075), smoothstep(0.2, 0.8, sheet(vec2(t.mul(0.8), y.mul(0.35))).r.mul(0.7).add(t.mul(0.25)).add(abs(y).mul(0.12)))), vec3(0.36, 0.52, 0.17), max(mid.mul(0.8), veins.mul(0.42)));
      // between the veins the leaf swells like a quilt; young leaves are yellower
      const bn = normalize(n.add(vec3(sin(rib.mul(6.28)), 0, cos(rib.mul(6.28))).mul(0.32).mul(mid.oneMinus())));
      return lit(bn, ray, c.mul(mix(vec3(0.75, 0.85, 0.9), vec3(1.5, 1.3, 0.95), smoothstep(0.25, 0.75, old))), at, veins.mul(-0.5).add(1.35), 0.2, 22);
    },
  };

  // ---- straw: paper, with two thin lines winding up it ----
  const s0 = vec(-1.55, 1.3, 0.7), s1 = vec(4.75, 17.6, -1.55), sAxis = s1.clone().sub(s0).normalize(), sU = vec(0, 0, 1).cross(sAxis).normalize(), sV = sAxis.clone().cross(sU);
  const straw = {
    d: (p) => { const o = p.sub(V(s0)), h = dot(o, V(sAxis)), q = vec2(length(o.sub(V(sAxis).mul(h))).sub(0.33), abs(h.sub(s1.distanceTo(s0) / 2)).sub(s1.distanceTo(s0) / 2)); const rod = length(max(q, 0)).add(min(max(q.x, q.y), 0)), bore = float(0.24).sub(length(o.sub(V(sAxis).mul(h)))); return select(h.greaterThan(s1.distanceTo(s0) - 0.7), max(rod, bore), rod); },
    solid: (p, n, ray, at) => {
      const o = p.sub(V(s0)), turn = atan(dot(o, V(sV)), dot(o, V(sU))).div(2 * Math.PI), s = fract(dot(o, V(sAxis)).mul(0.62).add(turn));
      const stripe = smoothstep(0.17, 0.2, abs(s.sub(0.5))).oneMinus();
      return lit(n, ray, mix(vec3(0.93, 0.87, 0.72), vec3(0.05, 0.24, 0.13), stripe), at, 0.25, 0.15);
    },
  };

  // ---- ice: seven cubes, none like another ----
  const cubes = [
    // x, y, z, half size, turn
    [-1.35, 10.85, 0.75, 1.2, [0.35, 0.5, -0.2]],
    [1.2, 11.35, 0.2, 1.1, [-0.25, 1.1, 0.3]],
    [-0.1, 9.9, -1.6, 1.1, [0.5, 0.2, 0.45]],
    [0.55, 8.35, 1.55, 1.05, [-0.4, 0.3, -0.5]],
    [-1.5, 8.0, -0.55, 1.1, [0.15, 0.9, 0.6]],
    [1.2, 7.35, -0.85, 1.0, [0.75, -0.4, 0.1]],
    [-0.35, 5.85, 0.7, 1.05, [-0.6, 0.6, 0.35]],
  ].map(([x, y, z, half, turn]) => ({ at: [x, y, z], half, turn }));
  // where a cube stands out of the tea it is wet and a little white: bare clear ice there shows only a tangle of the dark things behind it
  const frost = (p) => ({ veil: smoothstep(0.15, 0.85, sheet(p.xy.add(p.z.mul(0.7)).mul(0.13)).r).mul(0.36).add(0.34), veilColor: vec3(0.86, 0.87, 0.84) });
  const ice = iceCubes(cubes, { move: drift, color: '#fff0d2', heart: 1.5, skin: frost });

  // ---- glass: a tall tumbler, thick foot ----
  // the floor swells upwards in the middle and the underside is hollow: a flat slab between two planes shows one dull colour, curved faces sparkle
  const swell = (p, high) => vec3(p.x, p.y.sub(smoothstep(2.7, 0, length(p.xz)).mul(smoothstep(4, 1, p.y)).mul(high)), p.z);
  const outer = (p) => max(form.cup(p, 0, 13, 3.1, 3.85, 0.3), float(4.6).sub(length(p.sub(vec3(0, -4.25, 0)))));
  const inner = (p) => form.cup(swell(p, 0.42), 1.0, 14, 2.84, 3.68, 0.6).mul(0.92);
  const glass = { d: (p) => form.hollow(outer(p), inner(p)), ior: IOR.glass, tint: '#f6faf7', depth: 9, skin: sweat({ from: 1.0, to: 11.0, r: 3.6, size: 0.5, amount: 0.72, mist: 0.09, mistColor: '#f0ebe0', light: [-0.55, 0.55, 0.62], glint: 2.6 }) };
  const tea = { d: (p) => form.cup(swell(p, 0.42), 0.97, 11.1, 2.86, 3.55, 0.45).mul(0.92), ior: IOR.tea, tint: '#d9780a', depth: 6.2, milk: 0.006, milkColor: '#c46a10', milkSize: 0.1 };

  // nothing may reach through the wall: a solid thing that does is seen in front of the glass, like a sticker
  // lemon on the rim, cut to sit on it
  const rimA = 1.12, rimR = 3.78; // where round the rim, from the front to the right
  const out = vec(-Math.sin(rimA), 0, Math.cos(rimA));
  const onRim = lemon(out.clone().multiplyScalar(rimR + 0.25).setY(13.3), vec(Math.cos(rimA), 0.1, Math.sin(rimA)).applyAxisAngle(vec(0, 1, 0), 0.3), 2.0, 0.27, 0.5, { seed: 1 });
  const slit = (p) => max(abs(length(p.xz).sub(3.76)).sub(smoothstep(13.75, 12.6, p.y).mul(0.13).add(0.02)), p.y.sub(13.65)); // a wedge that goes on above the rim: only there can one see that it is cut
  const rimLemon = { d: (p) => max(onRim.d(p), slit(p).negate()), solid: onRim.solid };
  const inTea = lemon(vec(0.5, 4.6, 0.9), vec(0.35, 0.62, 0.72), 2.0, 0.27, 0.05, { seed: 4, parts: 10, tone: [1.0, 0.95, 0.6] });
  const under = lemon(vec(-0.75, 7.4, -0.6), vec(-0.7, 0.75, 0.35), 1.95, 0.26, 0.05, { seed: 9, tone: [1.0, 0.92, 0.55] });

  return {
    live,
    bodies: [straw, mint, rimLemon, inTea, under, ice, tea, glass],
  };
}
