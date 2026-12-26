// Many small shapes baked into one mesh: a street is one draw call, not nine hundred.
// Every face carries: colour, uv in METRES (so patterns keep their true size), and aux = a kind (0..15) and three numbers 0..1 for the shader.
// Packed to 32 bytes a corner instead of 60: read colour and aux in a material through packed() below, never through vertexColors.
import * as THREE from 'three/webgpu';
import { attribute } from 'three/tsl';

const v = [0, 1, 2, 3].map(() => new THREE.Vector3()), e1 = new THREE.Vector3(), e2 = new THREE.Vector3(), nn = new THREE.Vector3();
const tint = new THREE.Color(), turnM = new THREE.Matrix4(), turnE = new THREE.Euler();
const known = new Map(); // reading '#c9b896' ten thousand times is slower than drawing it

export class Builder {
  constructor(capacity = 4096) {
    this.n = 0; this.t = 0; this.cap = capacity;
    this.pos = new Float32Array(capacity * 3); this.nor = new Float32Array(capacity * 3); this.col = new Float32Array(capacity * 3);
    this.uv = new Float32Array(capacity * 2); this.aux = new Float32Array(capacity * 4); this.idx = new Uint32Array(capacity * 2);
    this.m = new THREE.Matrix4(); this.stack = []; this.c = [1, 1, 1]; this.a = [0, 0, 0, 0];
  }
  grow() {
    this.cap *= 2;
    for (const k of ['pos', 'nor', 'col', 'uv', 'aux', 'idx']) { const next = new this[k].constructor(this[k].length * 2); next.set(this[k]); this[k] = next; }
  }
  color(c, shade = 1) { let k = known.get(c); if (!k) { tint.set(c); known.set(c, k = [tint.r, tint.g, tint.b]); } this.c = [k[0] * shade, k[1] * shade, k[2] * shade]; return this; }
  kind(...a) { this.a = [(a[0] ?? 0) / 16, a[1] ?? 0, a[2] ?? 0, a[3] ?? 0]; return this; }
  push(x = 0, y = 0, z = 0, ry = 0, rx = 0, rz = 0) {
    this.stack.push(this.m.clone());
    this.m.multiply(turnM.makeRotationFromEuler(turnE.set(rx, ry, rz, 'YXZ')).setPosition(x, y, z));
    return this;
  }
  pop() { this.m = this.stack.pop(); return this; }
  vert(p, n, u, w) {
    if (this.n + 1 >= this.cap || this.t + 6 >= this.idx.length) this.grow();
    const i = this.n++;
    const { pos, nor, col, uv, aux, c, a } = this, j = i * 3, k = i * 4;
    pos[j] = p.x; pos[j + 1] = p.y; pos[j + 2] = p.z; nor[j] = n.x; nor[j + 1] = n.y; nor[j + 2] = n.z; col[j] = c[0]; col[j + 1] = c[1]; col[j + 2] = c[2];
    uv[i * 2] = u; uv[i * 2 + 1] = w; aux[k] = a[0]; aux[k + 1] = a[1]; aux[k + 2] = a[2]; aux[k + 3] = a[3];
    return i;
  }
  tri(a, b, c) { if (this.t + 6 >= this.idx.length) this.grow(); this.idx[this.t++] = a; this.idx[this.t++] = b; this.idx[this.t++] = c; }
  // corners counter-clockwise as seen from outside; uv runs in metres along a->b and a->d
  quad(a, b, c, d, u0 = 0, w0 = 0) {
    const e = this.m.elements, put = (q, p) => { const x = p[0], y = p[1], z = p[2]; q.x = e[0] * x + e[4] * y + e[8] * z + e[12]; q.y = e[1] * x + e[5] * y + e[9] * z + e[13]; q.z = e[2] * x + e[6] * y + e[10] * z + e[14]; };
    put(v[0], a); put(v[1], b); put(v[2], c); put(v[3], d);
    e1.subVectors(v[1], v[0]); e2.subVectors(v[3], v[0]); nn.crossVectors(e1, e2);
    if (nn.lengthSq() < 1e-14) nn.crossVectors(e1, e2.subVectors(v[2], v[0]));
    nn.normalize();
    const w = e1.length(), h = e2.length();
    const i = this.vert(v[0], nn, u0, w0); this.vert(v[1], nn, u0 + w, w0); this.vert(v[2], nn, u0 + w, w0 + h); this.vert(v[3], nn, u0, w0 + h);
    this.tri(i, i + 1, i + 2); this.tri(i, i + 2, i + 3);
    return this;
  }
  // x, z centred, y from the bottom. skip: letters of faces nobody can see (b bottom, t top, n back, s front, w left, e right)
  box(w, h, d, x = 0, y = 0, z = 0, skip = 'b') {
    const a = x - w / 2, b = x + w / 2, c = z - d / 2, f = z + d / 2, t = y + h;
    if (!skip.includes('s')) this.quad([a, y, f], [b, y, f], [b, t, f], [a, t, f], 0, y);
    if (!skip.includes('n')) this.quad([b, y, c], [a, y, c], [a, t, c], [b, t, c], 0, y);
    if (!skip.includes('e')) this.quad([b, y, f], [b, y, c], [b, t, c], [b, t, f], 0, y);
    if (!skip.includes('w')) this.quad([a, y, c], [a, y, f], [a, t, f], [a, t, c], 0, y);
    if (!skip.includes('t')) this.quad([a, t, f], [b, t, f], [b, t, c], [a, t, c]);
    if (!skip.includes('b')) this.quad([a, y, c], [b, y, c], [b, y, f], [a, y, f]);
    return this;
  }
  // round things: profile = [[radius, height], ...] from bottom to top, smooth sideways and upwards
  lathe(profile, sides = 10, x = 0, y = 0, z = 0) {
    const first = this.n, p = new THREE.Vector3(), n = new THREE.Vector3(), nm = new THREE.Matrix3().getNormalMatrix(this.m);
    let run = 0;
    profile.forEach(([r, h], k) => {
      const A = profile[Math.max(0, k - 1)], B = profile[Math.min(profile.length - 1, k + 1)];
      const dr = B[0] - A[0], dh = B[1] - A[1], l = Math.hypot(dr, dh) || 1;
      if (k) run += Math.hypot(r - profile[k - 1][0], h - profile[k - 1][1]);
      for (let i = 0; i <= sides; i++) {
        const a = (i / sides) * Math.PI * 2, s = Math.sin(a), c = Math.cos(a);
        this.vert(p.set(x + r * s, y + h, z + r * c).applyMatrix4(this.m), n.set((s * dh) / l, -dr / l, (c * dh) / l).applyMatrix3(nm).normalize(), a * r, run);
      }
    });
    const row = sides + 1;
    for (let k = 0; k < profile.length - 1; k++) for (let i = 0; i < sides; i++) { const q = first + k * row + i; this.tri(q, q + 1, q + row + 1); this.tri(q, q + row + 1, q + row); }
    return this;
  }
  // machined round things: corners stay corners, with a small rounded edge that catches the light. A knife-sharp edge is what gives CG away.
  turned(profile, { bevel = 0.006, sides = 64, steps = 3 } = {}) {
    const rows = [], N = (a, b) => { const r = b[0] - a[0], h = b[1] - a[1], l = Math.hypot(r, h) || 1; return [h / l, -r / l, l]; };
    profile.forEach((q, i) => {
      if (!i || i === profile.length - 1) { const n = i ? N(profile[i - 1], q) : N(q, profile[1]); rows.push([q[0], q[1], n[0], n[1]]); return; }
      const a = N(profile[i - 1], q), b = N(q, profile[i + 1]), e = Math.min(bevel, a[2] * 0.49, b[2] * 0.49);
      for (let k = 0; k <= steps; k++) { const t = k / steps, s = 1 - t, A = [q[0] + a[1] * e, q[1] - a[0] * e], B = [q[0] - b[1] * e, q[1] + b[0] * e]; let x = a[0] * s + b[0] * t, y = a[1] * s + b[1] * t; const l = Math.hypot(x, y) || 1; rows.push([A[0] * s * s + 2 * q[0] * s * t + B[0] * t * t, A[1] * s * s + 2 * q[1] * s * t + B[1] * t * t, x / l, y / l]); }
    });
    const first = this.n, p = new THREE.Vector3(), n = new THREE.Vector3(), nm = new THREE.Matrix3().getNormalMatrix(this.m), w = sides + 1; let run = 0;
    rows.forEach(([r, h, x, y], k) => { if (k) run += Math.hypot(r - rows[k - 1][0], h - rows[k - 1][1]); for (let i = 0; i <= sides; i++) { const a = (i / sides) * Math.PI * 2, s = Math.sin(a), c = Math.cos(a); this.vert(p.set(r * s, h, r * c).applyMatrix4(this.m), n.set(s * x, y, c * x).applyMatrix3(nm).normalize(), a * Math.abs(r), run); } });
    for (let k = 0; k < rows.length - 1; k++) for (let i = 0; i < sides; i++) { const q = first + k * w + i; this.tri(q, q + 1, q + w + 1); this.tri(q, q + w + 1, q + w); }
    return this;
  }
  // a tube through points; radius may be a number or a function of 0..1
  tube(points, radius = 0.05, sides = 6, cap = false) {
    const P = points.map((q) => new THREE.Vector3(...q)), first = this.n;
    const T = P.map((_, i) => new THREE.Vector3().subVectors(P[Math.min(P.length - 1, i + 1)], P[Math.max(0, i - 1)]).normalize());
    let N = Math.abs(T[0].y) < 0.9 ? new THREE.Vector3(0, 1, 0) : new THREE.Vector3(1, 0, 0);
    const nm = new THREE.Matrix3().getNormalMatrix(this.m), p = new THREE.Vector3(), n = new THREE.Vector3(); let run = 0;
    P.forEach((c, k) => {
      N = N.clone().addScaledVector(T[k], -N.dot(T[k])).normalize();
      const B = new THREE.Vector3().crossVectors(T[k], N), r = typeof radius === 'function' ? radius(k / (P.length - 1)) : radius;
      if (k) run += c.distanceTo(P[k - 1]);
      for (let i = 0; i <= sides; i++) {
        const a = (i / sides) * Math.PI * 2;
        n.copy(N).multiplyScalar(Math.cos(a)).addScaledVector(B, Math.sin(a));
        this.vert(p.copy(c).addScaledVector(n, r).applyMatrix4(this.m), n.applyMatrix3(nm).normalize(), a * r, run);
      }
    });
    const row = sides + 1;
    for (let k = 0; k < P.length - 1; k++) for (let i = 0; i < sides; i++) { const q = first + k * row + i; this.tri(q, q + 1, q + row + 1); this.tri(q, q + row + 1, q + row); }
    if (cap) for (const [k, s] of [[0, -1], [P.length - 1, 1]]) {
      const n2 = T[k].clone().multiplyScalar(s).applyMatrix3(nm).normalize(), mid = this.vert(P[k].clone().applyMatrix4(this.m), n2, 0, 0), ring = [];
      for (let i = 0; i <= sides; i++) { const j = (first + k * row + i) * 3; ring.push(this.vert(new THREE.Vector3(this.pos[j], this.pos[j + 1], this.pos[j + 2]), n2, 0, 0)); }
      for (let i = 0; i < sides; i++) s > 0 ? this.tri(mid, ring[i], ring[i + 1]) : this.tri(mid, ring[i + 1], ring[i]);
    }
    return this;
  }
  get empty() { return this.t === 0; }
  build() {
    const g = new THREE.BufferGeometry(), n = this.n, nor = new Int8Array(n * 4), col = new Uint8Array(n * 4), aux = new Uint8Array(n * 4);
    for (let i = 0; i < n; i++) {
      for (let k = 0; k < 3; k++) { nor[i * 4 + k] = this.nor[i * 3 + k] * 127; col[i * 4 + k] = Math.sqrt(Math.min(1, this.col[i * 3 + k])) * 255 + 0.5; }
      for (let k = 0; k < 4; k++) aux[i * 4 + k] = Math.min(1, Math.max(0, this.aux[i * 4 + k])) * 255 + 0.5;
      col[i * 4 + 3] = 255;
    }
    g.setAttribute('position', new THREE.BufferAttribute(this.pos.slice(0, n * 3), 3));
    g.setAttribute('normal', new THREE.BufferAttribute(nor, 4, true));
    g.setAttribute('color', new THREE.BufferAttribute(col, 4, true));
    g.setAttribute('uv', new THREE.BufferAttribute(this.uv.slice(0, n * 2), 2));
    g.setAttribute('aux', new THREE.BufferAttribute(aux, 4, true));
    g.setIndex(new THREE.BufferAttribute(this.n < 65535 ? new Uint16Array(this.idx.subarray(0, this.t)) : this.idx.slice(0, this.t), 1));
    g.computeBoundingSphere();
    return g;
  }
}

export function packed() {
  const c = attribute('color', 'vec4'), a = attribute('aux', 'vec4');
  return { color: c.rgb.mul(c.rgb), kind: a.x.mul(16).round(), a: a.y, b: a.z, c: a.w };
}
