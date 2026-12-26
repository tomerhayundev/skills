import * as THREE from 'three/webgpu';
import { instancedDynamicBufferAttribute, instancedBufferAttribute, uv, vec3, float, smoothstep, sin, time, positionGeometry, hash, instanceIndex, abs, vec2 } from 'three/tsl';
import { Builder, rng, bend } from '@kit/index.js';
import { KIND } from './house.js';
import { night, walkerMaterial } from './surfaces.js';

// leaf cards on a cloud of small shells. Normals point out of the crown, not out of the leaf: the tree is lit as one round thing.
export function crown(b, r, lobes, count, size, colors) {
  const tot = lobes.reduce((s, l) => s + l[3] * l[4], 0);
  for (const [x, y, z, R, H] of lobes) for (let i = 0, n = Math.round((count * R * H) / tot); i < n; i++) {
    const a = r.range(0, 6.283), q = Math.acos(r.range(-0.75, 1)), k = 0.72 + 0.32 * Math.sqrt(r()), X = Math.sin(q) * Math.sin(a), Y = Math.cos(q), Z = Math.sin(q) * Math.cos(a), s = size * r.range(0.65, 1.3);
    const deep = Math.min(1, Math.max(0, (k - 0.72) / 0.32)) * 0.55 + (Y + 0.75) / 1.75 * 0.45, first = b.n; b.color(r.pick(colors)).kind(KIND.leaf, deep, 0.4 + r() * 0.6);
    b.push(x + X * R * k, y + Y * H * k, z + Z * R * k, a + r.range(-0.7, 0.7), -q + 1.571 + r.range(-0.6, 0.6), r.range(-1.5, 1.5)).quad([0, -s, 0], [s * 0.62, 0, 0], [0, s, 0], [-s * 0.62, 0, 0]).pop();
    const l = Math.hypot(X, Y + 0.25, Z); for (let v = first; v < b.n; v++) b.nor.set([X / l, (Y + 0.25) / l, Z / l], v * 3);
  }
}
export function trees() {
  const make = (kind, count, size, sides) => { const r = rng(kind * 31 + 5), b = new Builder(8192);
    if (kind === 0) { b.color('#5b4330').kind(0).tube([[0, -0.6, 0], [0.03, 1, 0], [0, 7, 0]], (t) => 0.17 * (1 - t * 0.8), sides); crown(b, r, [[0, 2.6, 0, 0.75, 1.9], [0, 5, 0, 0.82, 2.4], [0.03, 8, 0, 0.6, 2.3], [0, 10.2, 0, 0.3, 1.2]], count, size, ['#26381f', '#2f4526', '#364c2a', '#22331d']); }
    else { b.color('#6b5a48').kind(0).tube([[0, -0.6, 0], [0.12, 0.8, 0.05], [-0.05, 1.7, 0], [0.1, 2.6, 0]], (t) => 0.23 * (1 - t * 0.55), sides); for (const [x, z] of [[1.2, 0.3], [-1, 0.8], [-0.4, -1.2]]) b.tube([[0, 1.6, 0], [x * 0.5, 2.4, z * 0.5], [x, 3.2, z]], (t) => 0.13 * (1 - t * 0.6), sides);
      crown(b, r, [[0, 4.1, 0, 1.5, 1.2], [1.3, 3.5, 0.4, 1.1, 0.85], [-1.1, 3.6, 0.9, 1.15, 0.9], [-0.5, 3.4, -1.3, 1.15, 0.85], [0.7, 4.3, -0.8, 0.9, 0.7]], count, size, ['#6d7d4f', '#5d7043', '#7c8a5c', '#51643a']); }
    return b.build(); };
  return [0, 1].map((k) => [make(k, 1500, k ? 0.17 : 0.16, 7), make(k, 420, k ? 0.32 : 0.29, 5), make(k, 90, k ? 0.68 : 0.6, 3)]);
}

export function people(plan, ground, count = 90) {
  const b = new Builder(2048), T = (part, pivot, tint) => b.color('#fff').kind(part, pivot / 2, tint / 4);
  T(0, 0, 1).push(0, 0.88, 0).lathe([[0.14, -0.02], [0.155, 0.05], [0.138, 0.2], [0.172, 0.42], [0.185, 0.5], [0.13, 0.555], [0.055, 0.6]], 12).pop(); T(0, 0, 0).lathe([[0.055, 1.44], [0.05, 1.52], [0.075, 1.56], [0.093, 1.63], [0.088, 1.7], [0.05, 1.755]], 10); T(0, 0, 3).lathe([[0.06, 1.52], [0.098, 1.58], [0.112, 1.66], [0.104, 1.74], [0.06, 1.795], [0.001, 1.805]], 10, 0, 0, -0.026); T(5, 0, 1).lathe([[0.215, 0.62], [0.2, 0.7], [0.165, 0.95], [0.16, 1.02]], 12); T(6, 0, 4).lathe([[0.19, 1.705], [0.19, 1.715], [0.112, 1.72], [0.104, 1.81], [0.001, 1.825]], 14, 0, 0, -0.01); T(7, 0, 3).box(0.11, 0.26, 0.22, 0.27, 0.62, 0.02, '');
  for (const [k, x] of [[1, 0.085], [2, -0.085]]) { T(k, 0.9, 2).tube([[x, 0.93, 0], [x, 0.5, 0.01], [x, 0.08, 0]], (t) => 0.082 - t * 0.034, 7); T(k, 0.9, 4).box(0.085, 0.075, 0.24, x, 0, 0.05, ''); }
  for (const [k, x] of [[3, 0.2], [4, -0.2]]) { T(k, 1.38, 1).tube([[x * 0.88, 1.42, 0], [x * 1.06, 1.15, 0], [x * 1.1, 0.95, 0.04]], (t) => 0.052 - t * 0.014, 6); T(k, 1.38, 0).tube([[x * 1.1, 0.95, 0.04], [x * 1.1, 0.86, 0.06]], 0.032, 6, true); }
  const g = b.build(), r = rng(99), walked = new THREE.InstancedBufferAttribute(new Float32Array(count), 1); walked.setUsage(THREE.DynamicDrawUsage);
  const mesh = new THREE.InstancedMesh(g, walkerMaterial(instancedDynamicBufferAttribute(walked, 'float')), count); mesh.castShadow = true; mesh.frustumCulled = false;
  const list = Array.from({ length: count }, (_, i) => { if (i < count * 0.22) return { a: r.range(0, 6.28), R: r.range(8, 20), v: r.range(0.5, 1.2) * r.sign(), s: r.range(0.92, 1.06), w: r.range(0, 9) }; const s = r.chance(0.7) ? plan.streets[0] : r.pick(plan.streets), side = r.sign(); return { st: s, d: r.range(5, s.length - 5), side, off: s.half + (s.main ? r.range(0, 0.35) : -0.5), v: r.range(0.85, 1.45) * r.sign(), s: r.range(0.92, 1.06), w: r.range(0, 9) }; });
  const o = new THREE.Object3D();
  return { mesh, list, update(dt, bike) {
    list.forEach((p, i) => { let x, z, fx, fz, go = Math.abs(p.v);
      if (p.st) { const q = p.st.at(p.d); x = q.x + q.tz * p.side * p.off; z = q.z - q.tx * p.side * p.off; fx = q.tx * Math.sign(p.v); fz = q.tz * Math.sign(p.v); } else { x = Math.sin(p.a) * p.R; z = Math.cos(p.a) * p.R; fx = Math.cos(p.a) * Math.sign(p.v); fz = -Math.sin(p.a) * Math.sign(p.v); }
      const bx = x - bike.x, bz = z - bike.z, near = Math.hypot(bx, bz); p.side2 = p.side2 ?? 0; const dodge = near < 3 ? (3 - near) * 0.35 : 0; p.side2 += (dodge - p.side2) * Math.min(1, dt * 4); if (near > 0.1) { x += (bx / near) * p.side2; z += (bz / near) * p.side2; }
      if (p.st) { p.d += p.v * dt; if (p.d < 4 || p.d > p.st.length - 4) { p.v *= -1; p.d = Math.max(4, Math.min(p.st.length - 4, p.d)); } } else p.a += (p.v * dt) / p.R;
      p.w += go * dt; walked.array[i] = p.w; o.position.set(x, ground(x, z), z); o.rotation.y = Math.atan2(fx, fz); o.scale.setScalar(p.s); o.updateMatrix(); mesh.setMatrixAt(i, o.matrix); });
    walked.needsUpdate = mesh.instanceMatrix.needsUpdate = true; } };
}

export function glows(points, size = 1.5) {
  const a = new Float32Array(points.length * 3); points.forEach((p, i) => a.set([p.x, p.y, p.z], i * 3));
  const m = new THREE.SpriteNodeMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }); m.positionNode = instancedBufferAttribute(new THREE.InstancedBufferAttribute(a, 3)); m.scaleNode = float(size);
  const d = uv().sub(0.5).length().mul(2); m.colorNode = vec3(1, 0.55, 0.22).mul(smoothstep(1, 0, d).pow(2.6)).mul(night).mul(0.85); const s = new THREE.Sprite(m); s.count = points.length; s.frustumCulled = false; return s;
}

export function flock(count = 34) {
  const b = new Builder(256); b.color('#4b4a4c').kind(0).push(0, 0, 0, 0, Math.PI / 2).lathe([[0.001, -0.22], [0.045, -0.1], [0.055, 0.02], [0.035, 0.13], [0.001, 0.2]], 6).pop(); for (const q of [-1, 1]) b.quad([0, 0.01, 0.09], [q * 0.33, 0.01, 0.02], [q * 0.3, 0.01, -0.08], [0, 0.01, -0.07]);
  const m = new THREE.MeshStandardNodeMaterial({ color: '#6b6a6c', roughness: 0.8, side: THREE.DoubleSide }); const ph = time.mul(11).add(hash(instanceIndex).mul(30)); bend(m, positionGeometry.add(vec3(0, abs(positionGeometry.x).mul(sin(ph)), 0)));
  const mesh = new THREE.InstancedMesh(b.build(), m, count); mesh.frustumCulled = false; const r = rng(4), o = new THREE.Object3D(), k = Array.from({ length: count }, () => [r.range(-5, 5), r.range(-2.5, 2.5), r.range(-5, 5), r.range(0, 6)]);
  return { mesh, update(t) { const a = t * 0.24, R = 34 + 9 * Math.sin(t * 0.13), cx = Math.sin(a) * R, cz = Math.cos(a) * R - 14, cy = 45 + 5 * Math.sin(t * 0.37); k.forEach(([x, y, z, p], i) => { const w = Math.sin(t * 0.9 + p); o.position.set(cx + x * (1 + 0.3 * w), cy + y + w, cz + z * (1 - 0.3 * w)); o.rotation.set(0, a + Math.PI / 2 + 0.15 * w, -0.35 + 0.2 * w, 'YXZ'); o.updateMatrix(); mesh.setMatrixAt(i, o.matrix); }); mesh.instanceMatrix.needsUpdate = true; } };
}

// what the rider sees of themselves: bars, bell, basket, front wheel, sleeves and hands
export function cockpit() {
  const g = new THREE.Group(), b = new Builder(4096), steel = (c = '#c9c6be') => b.color(c).kind(KIND.metal), arc = (n, f) => Array.from({ length: n }, (_, i) => f(i / (n - 1)));
  steel().tube(arc(17, (t) => { const s = t * 2 - 1, a = Math.abs(s); return [s * 0.31, 0.05 * Math.sin(a * 2.2), -0.02 + 0.13 * a * a * a]; }), 0.0125, 10); b.color('#5a3420').kind(KIND.wood);
  for (const q of [-1, 1]) b.tube([[q * 0.235, 0.045, 0.035], [q * 0.315, 0.028, 0.115], [q * 0.335, 0.02, 0.15]], 0.019, 10, true); steel('#8f9090'); for (const q of [-1, 1]) b.tube([[q * 0.2, 0.05, 0.0], [q * 0.25, 0.03, -0.045], [q * 0.33, 0.015, 0.03]], 0.0055, 6);
  steel('#d2b25a').lathe([[0.03, 0], [0.03, 0.008], [0.026, 0.02], [0.012, 0.029], [0.001, 0.031]], 18, 0.12, 0.05, -0.012); steel('#33605e').tube([[0, 0, -0.02], [0, -0.12, -0.035], [0, -0.3, -0.09]], 0.017, 10); for (const q of [-1, 1]) b.tube([[q * 0.02, -0.28, -0.085], [q * 0.05, -0.36, -0.12], [q * 0.05, -0.7, -0.3]], 0.0105, 8);
  b.color('#a9793f').kind(KIND.wood); const W = (t, y) => { const a = t * 6.283, c = Math.cos(a), s = Math.sin(a), k = 0.82 + 0.18 * y; return [Math.sign(c) * Math.abs(c) ** 0.55 * 0.17 * k, -0.2 + y * 0.19, -0.24 + Math.sign(s) * Math.abs(s) ** 0.55 * 0.115 * k]; };
  for (let y = 0; y <= 10; y++) b.tube(arc(37, (t) => { const p = W(t, y / 10), w = 1 + 0.018 * Math.sin(t * 113 + y * 3.14); return [p[0] * w, p[1], (p[2] + 0.24) * w - 0.24]; }), y === 10 ? 0.0085 : 0.0068, 5); for (let k = 0; k < 28; k++) b.tube([W(k / 28, 0), W(k / 28, 0.5), W(k / 28, 1)], 0.004, 4); b.box(0.28, 0.008, 0.19, 0, -0.2, -0.24, '');
  const r = rng(12); b.color('#c98d4a').kind(0); for (const [x, z, a] of [[-0.07, -0.26, 0.3], [-0.02, -0.23, 0.12], [-0.1, -0.22, 0.45]]) b.push(x, -0.12, z, 0, 0, -a).lathe([[0.001, 0], [0.024, 0.02], [0.027, 0.1], [0.028, 0.24], [0.02, 0.29], [0.001, 0.305]], 9).pop();
  for (let k = 0; k < 6; k++) { b.color(r.pick(['#d86a24', '#e0862c'])).kind(0).lathe([[0.001, 0], [0.024, 0.009], [0.034, 0.033], [0.024, 0.058], [0.001, 0.066]], 12, 0.045 + (k % 3) * 0.052, -0.09 + (k > 2 ? 0.045 : 0), -0.28 + (k % 2) * 0.06); }
  b.color('#e9e4d8').kind(0).quad([-0.02, 0.0, -0.17], [0.17, -0.005, -0.15], [0.16, -0.04, -0.3], [0, -0.03, -0.31]);
  // sleeves and hands: a palm, four fingers over the grip, a thumb under it
  for (const q of [-1, 1]) { b.color('#3f5873').kind(KIND.cloth).tube([[q * 0.36, -0.16, 0.62], [q * 0.372, -0.05, 0.42], [q * 0.345, 0.035, 0.235]], (t) => 0.062 - t * 0.02 + 0.003 * Math.sin(t * 40), 14); b.color('#c98f6c').kind(KIND.skin).tube([[q * 0.345, 0.035, 0.24], [q * 0.332, 0.046, 0.185], [q * 0.316, 0.05, 0.135], [q * 0.296, 0.046, 0.1]], (t) => 0.026 + 0.012 * Math.sin(t * 2.8), 12, true);
    for (let k = 0; k < 4; k++) { const f = k / 3, X = q * (0.327 - f * 0.062), Z = 0.128 - f * 0.056, L = 1 - Math.abs(f - 0.6) * 0.25; b.tube([[X, 0.055, Z], [X - q * 0.012, 0.062, Z - 0.03 * L], [X - q * 0.022, 0.04, Z - 0.05 * L], [X - q * 0.02, 0.008, Z - 0.045 * L], [X - q * 0.008, -0.004, Z - 0.022]], (t) => 0.0112 - t * 0.0022, 8, true); }
    b.tube([[q * 0.296, 0.045, 0.13], [q * 0.268, 0.03, 0.112], [q * 0.252, 0.012, 0.085]], (t) => 0.0135 - t * 0.003, 8, true); }
  const geo = b.build(), wheel = new Builder(2048); wheel.color('#1d1b1a').kind(0).tube(arc(49, (t) => [0, Math.sin(t * 6.283) * 0.335, Math.cos(t * 6.283) * 0.335]), 0.019, 8); wheel.color('#c9c6be').kind(KIND.metal).tube(arc(49, (t) => [0, Math.sin(t * 6.283) * 0.312, Math.cos(t * 6.283) * 0.312]), 0.009, 6); for (let k = 0; k < 24; k++) { const a = (k / 24) * 6.283; wheel.tube([[(k % 2 ? 1 : -1) * 0.025, 0, 0], [0, Math.sin(a) * 0.31, Math.cos(a) * 0.31]], 0.0012, 3); }
  return { group: g, geo, wheel: wheel.build() };
}
// the bird sees its own wings: long feathers fan out at the tip, short ones lie over them like tiles
export function wings() {
  const r = rng(3), out = [];
  for (const q of [-1, 1]) { const b = new Builder(4096);
    const feather = (x, y, z, len, w, turn, tilt, color, shade) => { const n = 7, c = Math.cos(turn), s = Math.sin(turn); let last = null; for (let i = 0; i <= n; i++) { const t = i / n, half = w * Math.sin(Math.min(1, 0.22 + t * 1.15) * 3.1416 * (t < 0.7 ? 0.5 / 0.7 : 0.5)) * (t > 0.75 ? Math.sqrt(Math.max(0, 1 - ((t - 0.75) / 0.25) ** 2)) : 1), d = t * len, Y = y - tilt * t * t; const P = (k) => [q * (x + s * d + c * half * k), Y - Math.abs(k) * 0.004, z + c * d - s * half * k]; const now = [P(-1), P(0), P(1)]; if (last) { b.color(color, shade * (1 - 0.22 * (t > 0.86))).kind(0); q > 0 ? b.quad(last[0], now[0], now[1], last[1]).quad(last[1], now[1], now[2], last[2]) : b.quad(last[1], now[1], now[0], last[0]).quad(last[2], now[2], now[1], last[1]); } last = now; } };
    const bone = (t) => [0.05 + t * 0.62, 0.05 * Math.sin(t * 2.6), 0.1 - 0.17 * Math.sin(t * 2.2)];
    for (let k = 0; k < 19; k++) { const t = k / 18, [x, y, z] = bone(t), tip = Math.max(0, (t - 0.5) / 0.5); feather(x, y + 0.001 * k, z, 0.2 + 0.05 * t + tip * 0.16, 0.026, 0.06 + t * 0.35 + tip * tip * 0.85, 0.03 + tip * 0.03, k % 2 ? '#5d4f41' : '#4c4137', r.range(0.85, 1.1)); }
    for (const [row, len, color] of [[0, 0.13, '#806c55'], [1, 0.08, '#a28c70']]) for (let k = 0; k < 26; k++) { const t = k / 25, [x, y, z] = bone(t); feather(x, y + 0.009 + row * 0.006, z - 0.012, len * r.range(0.9, 1.1), 0.02, 0.05 + t * 0.6, 0.012, color, r.range(0.85, 1.12)); }
    b.color('#c4b299').kind(0).tube(Array.from({ length: 9 }, (_, i) => { const [x, y, z] = bone(i / 8); return [q * x, y + 0.012, z - 0.012]; }), (t) => 0.017 - t * 0.011, 6); out.push(b.build()); }
  return out;
}
