// Heads from measured outlines, and hair from a cap and locks. Nothing here decides who it is: every number of the likeness comes in from outside.
import * as THREE from 'three/webgpu';
import { Builder } from './geo.js';

const bump = (x, s) => Math.exp(-(x * x) / (s * s)), V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
// a smooth line through measured points [[x, y], ...]
export const curve = (t) => { const n = t.length, m = t.map((_, i) => { const a = t[Math.max(0, i - 1)], b = t[Math.min(n - 1, i + 1)]; return (b[1] - a[1]) / (b[0] - a[0]); }); return (x) => { if (x <= t[0][0]) return t[0][1]; for (let i = 0; i < n - 1; i++) if (x <= t[i + 1][0]) { const h = t[i + 1][0] - t[i][0], s = (x - t[i][0]) / h, s2 = s * s, s3 = s2 * s; return (2 * s3 - 3 * s2 + 1) * t[i][1] + (s3 - 2 * s2 + s) * h * m[i] + (3 * s2 - 2 * s3) * t[i + 1][1] + (s3 - s2) * h * m[i + 1]; } return t[n - 1][1]; }; };

// u runs from the chin (0) to the crown (1), a runs round the head from the nose (0) to the nape (pi), the character's left is +x. Metres.
// Tables over u: width (half, from the front), front and back (z, from the side), core (z where it is widest), nose (how far it stands out), square (2 round, 3 boxy, of the front half).
// dents: soft hollows and swellings { x, u, deep, wide: [x, u] } on both sides: eye sockets, hollow under the cheek, cheekbone (deep below 0).
export class Skull {
  constructor({ chin = 0, tall = 0.235, width, front, back, core, nose = [[0, 0], [1, 0]], noseWide = 0.0062, noseBase = 0.36, square = [[0, 2], [1, 2]], dents = [] }) { Object.assign(this, { chin, tall, noseWide, noseBase, dents, W: curve(width), F: curve(front), B: curve(back), C: curve(core), N: curve(nose), Q: curve(square) }); }
  point(u, a, off = 0, nose = false) {
    const s = Math.sin(a), k = Math.cos(a), p = 2 / (k > 0 ? this.Q(u) : 2), w = this.W(u) + off, x = Math.sign(s) * Math.abs(s) ** p * w, c = this.C(u); let z = k > 0 ? c + (this.F(u) + off - c) * k ** p : c - (c - this.B(u) + off) * Math.abs(k);
    if (k > 0) { const ax = Math.abs(x); for (const d of this.dents) z -= d.deep * bump(ax - d.x, d.wide[0]) * bump(u - d.u, d.wide[1]) * (d.fade ? k : 1); if (nose) z += this.N(u) * bump(x, this.noseWide + 0.014 * Math.max(0, this.noseBase - u)); }
    return V(x, this.chin + u * this.tall + off * Math.max(0, (u - 0.8) / 0.2), z);
  }
  normal(u, a) { const e = 0.012, U = Math.min(0.985, Math.max(0.015, u)), p = this.point(U + e, a).sub(this.point(U - e, a)), q = this.point(U, a + 0.03).sub(this.point(U, a - 0.03)); return q.cross(p).normalize(); }
  // the skin of the front under a place seen from ahead: x aside, h over the chin, metres
  front(x, h) { const u = h / this.tall, s = Math.min(1, Math.abs(x) / Math.max(1e-6, this.W(u))) ** (this.Q(u) / 2); return this.point(u, Math.sign(x) * Math.asin(s), 0, true); }
  // The profile in numbers: what a human middle line must have, as shares of the head's height. Returns what is missing; empty: nothing found.
  // The least amounts are low on purpose, a toy or a child passes them. A being without a human face is not measured with this.
  profile({ nose = 0.045, root = 0.008, under = 0.025, lips = 0.004, chin = 0.004 } = {}) {
    const z = (u) => this.point(u, 0, 0, true).z / this.tall, span = (a, b, best) => { let at = a; for (let u = a; u <= b; u += 0.004) if (best(z(u), z(at))) at = u; return at; }, far = (a, b) => span(a, b, (x, y) => x > y), deep = (a, b) => span(a, b, (x, y) => x < y), said = [], need = (what, has, least) => { if (has < least) said.push(`profile: ${what} (${has.toFixed(3)} of the head's height, at least ${least})`); };
    const tip = far(0.22, 0.42), top = deep(tip + 0.06, 0.56), base = deep(0.2, tip), brow = far(top, 0.75), line = z(base) + (z(top) - z(base)) * (tip - base) / (top - base);
    need('the nose does not stand out', z(tip) - line, nose); need('the nose has no underside, it runs straight into the lip', z(tip) - z(base), under); need('no dip between brow and nose', z(brow) - z(top), root);
    const fold = deep(0.085, 0.165), lip = far(fold, base); need('no fold under the lower lip', z(lip) - z(fold), lips); need('no chin', z(far(0.03, fold)) - z(fold), chin); return said;
  }
  // moves p outwards until it stands `gap` clear of the skull. Hair, hats and glasses are never allowed inside
  clear(p, gap) { const u = (p.y - this.chin) / this.tall; if (u < 0.03 || u > 0.985) return p; const c = this.C(u), z = p.z - c, f = z > 0 ? this.F(u) - c : c - this.B(u), s = this.point(u, Math.atan2(p.x / this.W(u), z / f), gap), r = Math.hypot(p.x, z), R = Math.hypot(s.x, s.z - c); if (r < R && r > 1e-5) { p.x *= R / r; p.z = c + z * R / r; } return p; }
  // The skin. calm: how much of its light comes from a smooth egg instead of its true surface (drawn faces want 0.85, others 0).
  // hinge: [z, u] of the jaw's joint. The jaw is everything under a line from the lips to it, the whole jawline up to the ear and not only the chin.
  // Attributes: jaw = [how far this point goes with the lower jaw, how deep the open mouth cuts in]; fine = 0..1, for a thinner outline round nose and lips.
  shape({ calm = 0.85, across = 104, up = 100, lips = 0.18, mouth = 0.021, hinge = [-0.008, 0.37] } = {}) {
    const front = this.F(lips);
    const g = new THREE.BufferGeometry(), pos = [], nor = [], fine = [], jaw = [], idx = [];
    for (let j = 0; j <= up; j++) for (let i = 0; i <= across; i++) {
      const t = (i / across) * 2 - 1, a = Math.sign(t) * Math.PI * (0.32 * Math.abs(t) + 0.68 * t * t), v = j / up, u = v < 0.06 ? v * 0.6 : 0.036 + (v - 0.06) / 0.94 * 0.964, p = this.point(u, a, 0, true), n = this.normal(u, a);
      if (calm) n.multiplyScalar(1 - calm).add(V(Math.sin(a), (u - 0.42) * 1.15 - 0.9 * Math.max(0, 0.1 - u) / 0.1, Math.cos(a)).normalize().multiplyScalar(calm)).normalize();
      pos.push(p.x, p.y, p.z); nor.push(n.x, n.y, n.z); const s = Math.min(1, Math.max(0, (lips + (hinge[1] - lips) * Math.min(1, Math.max(0, (front - p.z - 0.004) / (front - hinge[0]))) + 0.055 - u) / 0.125)), k = Math.cos(a) > -0.2 ? 1 : Math.max(0, 1 + (Math.cos(a) + 0.2) * 2), ahead = Math.cos(a) > 0;
      jaw.push(s * s * (3 - 2 * s) * k, ahead ? bump(p.x, mouth) * bump(u - lips + 0.012, 0.03) : 0); fine.push(ahead ? 1 - 0.65 * bump(p.x, 0.02) * bump(u - lips - 0.09, 0.13) : 1);
    }
    for (let j = 0; j < up; j++) for (let i = 0; i < across; i++) { const A = j * (across + 1) + i, D = A + across + 1; idx.push(A, A + 1, D + 1, A, D + 1, D); }
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('jaw', new THREE.Float32BufferAttribute(jaw, 2)); g.setAttribute('fine', new THREE.Float32BufferAttribute(fine, 1)); g.setIndex(idx); return g;
  }
}

// The folds inside an ear as thin tubes lying on its surface: the rim, and the ridge round the hollow. ear: the smooth shape (melt, egg ...) it was made from. q: -1 right, 1 left.
// at: [y, z] of its middle, tall: its height, out: a place on x surely outside it, lean: degrees it leans back
export function earFolds(ear, q, [y0, z0], tall, { out = 0.13, lean = 12, thick = 0.0006 } = {}) {
  const r = lean * Math.PI / 180, on = (a, b) => { const y = y0 + tall * (a * Math.cos(r) + b * Math.sin(r)), z = z0 + tall * (b * Math.cos(r) - a * Math.sin(r)); let x = out; for (let i = 0; i < 120 && x > out - 0.08; i++) { const d = ear(q * x, y, z); if (d < 2e-4) break; x -= Math.max(2e-4, d * 0.8); } return V(q * (x + thick * 0.2), y, z); }, b = new Builder(4096).color('#fff');
  for (const [L, w] of [[[[0.02, 0.2], [0.2, 0.22], [0.34, 0.1], [0.36, -0.06], [0.24, -0.19], [0.02, -0.2], [-0.16, -0.12]], 1], [[[0.2, 0.05], [0.18, -0.07], [0.03, -0.1], [-0.1, -0.02], [-0.12, 0.09]], 0.9], [[[0.04, 0.17], [-0.02, 0.11], [-0.07, 0.15]], 0.8]]) b.tube(new THREE.CatmullRomCurve3(L.map(([a, c]) => on(a, c))).getPoints(20).map((p) => p.toArray()), (t) => thick * w * (0.25 + 0.75 * Math.sin(Math.PI * Math.min(1, Math.max(0, t)))), 6);
  return b.build();
}

// Hair on a skull: cap() first, then lock() for each large lock, then build(). In a shader packed() gives a = how far the wind may move it, b = across the lock 0..1, c = root 0 to tip 1.
export class Hair {
  // line: the hairline, u over a (0 at the forehead, pi at the nape)
  constructor(skull, line, { room = 32768 } = {}) { this.skull = skull; this.line = curve(line); this.b = new Builder(room).color('#ffffff'); this.heart = V(0, skull.chin + 0.6 * skull.tall, -0.015); this.turn = 0; }
  cap(thick = 0.012) {
    const { b, skull } = this, N = 72, M = 16, at = []; for (let j = 0; j <= M; j++) for (let i = 0; i <= N; i++) { const a = (i / N) * 2 * Math.PI - Math.PI, l = this.line(Math.abs(a)), t = j / M, u = l + (1 - l) * t; b.kind(0, 0, 0.5); at.push(b.vert(skull.point(u, a, -0.002 + thick * Math.min(1, t * 6) ** 0.5), skull.normal(u, a), 0, 0)); }
    for (let j = 0; j < M; j++) for (let i = 0; i < N; i++) { const A = at[j * (N + 1) + i], D = at[(j + 1) * (N + 1) + i]; b.tri(A, A + 1, D + 1); b.tri(A, D + 1, D); } return this;
  }
  // One lock with one point. a, u: its root on the skull. tip: from the root to the point, [x, y, z] in centimetres. lift: how far it stands off before it goes there. wide: half its width. loose: how much wind moves it
  blade(a, u, tip, lift, wide, { loose = 1, thick = 0.42, n = 14 } = {}) {
    const { b, skull, heart } = this, P0 = skull.point(u, a, 0.002), out = skull.normal(u, a), T = V(...tip).multiplyScalar(0.01), P1 = P0.clone().addScaledVector(out, lift * 0.01).addScaledVector(T, 0.5), P2 = P0.clone().add(T), K = 10; let last = -1;
    for (let i = 0; i <= n; i++) {
      const t = i / n, q = 1 - t, c = skull.clear(V().addScaledVector(P0, q * q).addScaledVector(P1, 2 * q * t).addScaledVector(P2, t * t), t < 0.12 ? 0.001 : 0.0025 + wide * 0.01 * thick * 0.55 * (1 - t)), d = P1.clone().sub(P0).multiplyScalar(2 * q).addScaledVector(P2.clone().sub(P1), 2 * t).normalize(), round = c.clone().sub(heart).normalize(), side = d.clone().cross(out.clone().lerp(round, t)).normalize(), up = side.clone().cross(d).normalize();
      const w = wide * 0.01 * (0.72 + 0.28 * Math.sin(Math.min(1, t / 0.35) * Math.PI / 2)) * (t < 0.22 ? 1 : Math.max(0, 1 - (t - 0.22) / 0.78) ** 1.12) + 0.00012; let first = -1;
      for (let k = 0; k < K; k++) { const g = (k / K) * 2 * Math.PI, x = Math.cos(g), y = Math.sin(g), nn = side.clone().multiplyScalar(x * 0.75).addScaledVector(up, y).normalize().multiplyScalar(0.7).addScaledVector(round, 0.45).normalize(); b.kind(0, t * t * loose, x * 0.5 + 0.5, t); const id = b.vert(c.clone().addScaledVector(side, x * w).addScaledVector(up, (y * thick + (1 - x * x) * 0.12) * w), nn, 0, 0); if (k === 0) first = id; }
      if (last >= 0) for (let k = 0; k < K; k++) { const k2 = (k + 1) % K; b.tri(last + k, first + k2, last + k2); b.tri(last + k, first + k, first + k2); } last = first;
    } return this;
  }
  // A lock splits: a second, thinner point leaves it on one side and ends earlier. That is what keeps drawn hair from looking like leaves. split 0: a single point
  lock(a, u, tip, lift, wide, { split = 0.2, ...o } = {}) {
    this.blade(a, u, tip, lift, wide, o); if (!split) return this; const q = this.turn++ % 2 ? -1 : 1, L = Math.hypot(...tip), T = V(...tip), s = T.clone().cross(this.skull.normal(u, a)).normalize().multiplyScalar(q * L * split), k = 0.7 + 0.1 * ((this.turn * 7) % 3 - 1), t2 = T.multiplyScalar(k).add(s);
    return this.blade(a + q * 0.05, u, [t2.x, t2.y, t2.z], lift * 0.8, wide * 0.72, o);
  }
  // Combed hair: a broad flat strand that lies on the head all the way. path: [[a, u], ...] from the parting to where it ends. high: how thick, in cm; rise: over which other strand it lies; end 0: it runs out to a point, 1: it stays wide (it goes into a knot or a bun)
  lay(path, wide, { high = 0.5, rise = 0.6, end = 0, loose = 0, n = 26 } = {}) {
    const { b, skull } = this, way = new THREE.CatmullRomCurve3(path.map(([a, u]) => V(a, u, 0))), at = (t) => { const p = way.getPoint(Math.min(1, Math.max(0, t))); return { c: skull.point(p.y, p.x, 0.004 + rise * 0.01), up: skull.normal(p.y, p.x) }; }, K = 8; let last = -1;
    for (let i = 0; i <= n; i++) { const t = i / n, { c, up } = at(t), d = at(t + 0.02).c.sub(at(t - 0.02).c).normalize(), side = d.clone().cross(up).normalize(), w = wide * 0.01 * Math.min(1, 0.35 + 2.6 * t) * (1 - (1 - end) * Math.max(0, (t - 0.45) / 0.55) ** 1.7) + 0.0002; let first = -1;
      for (let k = 0; k <= K; k++) { const x = 1 - 2 * k / K, h = Math.sqrt(1 - x * x), p = c.clone().addScaledVector(side, x * w).addScaledVector(up, (h - 0.35) * high * 0.01 * Math.min(1, w / (wide * 0.005))); skull.clear(p, 0.0012); b.kind(0, t * t * loose, x * 0.5 + 0.5, t); const id = b.vert(p, side.clone().multiplyScalar(x * 0.55).addScaledVector(up, 0.4 + h).normalize(), 0, 0); if (k === 0) first = id; }
      if (last >= 0) for (let k = 0; k < K; k++) { b.tri(last + k, first + k + 1, last + k + 1); b.tri(last + k, first + k, first + k + 1); } last = first; } return this;
  }
  build() { return this.b.build(); }
}
