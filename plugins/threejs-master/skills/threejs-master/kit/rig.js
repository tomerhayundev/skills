// A body that is told where its hands, feet and hips should be, and works out the rest. Poses are plain numbers, so they mix.
import * as THREE from 'three/webgpu';
import { clamp } from './rand.js';

const V = () => new THREE.Vector3(), Q = () => new THREE.Quaternion(), a1 = V(), a2 = V(), a3 = V(), M = new THREE.Matrix4(), eu = new THREE.Euler();
// the turn that takes (dir0, side0) to (dir1, side1)
const frame = (d, s, out) => { a1.copy(d).normalize(); a2.copy(s).addScaledVector(a1, -s.dot(a1)).normalize(); a3.crossVectors(a1, a2); return out.setFromRotationMatrix(M.makeBasis(a1, a2, a3)); };
const q0 = Q(), q1 = Q();
export const aim = (d0, s0, d1, s1, out = Q()) => { frame(d0, s0, q0).invert(); return out.copy(frame(d1, s1, q1)).multiply(q0); };

export class Rig {
  // joints: name -> { at: [x, y, z], up: parent }, parents first. All at rest without any turn.
  constructor(joints) {
    this.names = Object.keys(joints); this.rest = {}; this.up = {}; this.bone = {}; this.pos = {}; this.rot = {};
    for (const n of this.names) { const { at, up } = joints[n], b = new THREE.Bone(); b.name = n; this.rest[n] = V().set(...at); this.up[n] = up; this.pos[n] = this.rest[n].clone(); this.rot[n] = Q(); this.bone[n] = b; if (up) { b.position.subVectors(this.rest[n], this.rest[up]); this.bone[up].add(b); } else b.position.copy(this.rest[n]); }
    this.root = this.bone[this.names[0]]; this.skeleton = null;
  }
  index(n) { return this.names.indexOf(n); }
  bind() { this.root.updateMatrixWorld(true); this.skeleton = new THREE.Skeleton(this.names.map((n) => this.bone[n])); return this.skeleton; }
  // a turn on top of the parent's
  turn(n, r = [0, 0, 0]) { const u = this.up[n]; this.rot[n].setFromEuler(eu.set(r[0], r[1], r[2], 'YXZ')); if (u) { this.rot[n].premultiply(this.rot[u]); this.follow(n); } return this; }
  follow(n) { const u = this.up[n]; this.pos[n].subVectors(this.rest[n], this.rest[u]).applyQuaternion(this.rot[u]).add(this.pos[u]); }
  // One body, one rig: the face hangs on its bone and is solved with everything else. The face's own origin lies at `at` in the rest pose
  join(face, bone = 'head', at = this.rest[bone].toArray()) { this.face = face; this.on = bone; this.origin = V().set(...at); this.faceAt = {}; return this; }
  // handles: see Face.solve. look: a place in the space of the rig; the eyes hold it while head and body move under them
  solveFace(handles = {}, look = null) {
    const r = this.rot[this.on], o = V().subVectors(this.origin, this.rest[this.on]), h = { ...handles }; if (look) { const e = this.face.to(V().copy(look).sub(this.pos[this.on]).applyQuaternion(Q().copy(r).invert()).sub(o)); h.look = e; }
    this.faceLocal = this.face.solve(h); this.handles = h; for (const k in this.faceLocal) this.faceAt[k] = this.faceLocal[k].clone().add(o).applyQuaternion(r).add(this.pos[this.on]); return this;
  }
  // two bones to a target; pole: the side the elbow or knee points to. fold: how far elbow or knee can close, in degrees; a target nearer than that is held off
  reach(A, B, C, target, pole, pole0, fold = 148) {
    this.follow(A); const P = this.pos[A], l1 = this.rest[A].distanceTo(this.rest[B]), l2 = this.rest[B].distanceTo(this.rest[C]), d = V().subVectors(target, P), far = d.length(), L = clamp(far, Math.max(Math.abs(l1 - l2) + 1e-3, Math.sqrt(l1 * l1 + l2 * l2 + 2 * l1 * l2 * Math.cos(fold * Math.PI / 180))), (l1 + l2) * 0.9995); d.normalize();
    const x = (l1 * l1 - l2 * l2 + L * L) / (2 * L), h = Math.sqrt(Math.max(0, l1 * l1 - x * x)), side = V().copy(pole).addScaledVector(d, -pole.dot(d)).normalize();
    const mid = V().copy(P).addScaledVector(d, x).addScaledVector(side, h), end = V().copy(P).addScaledVector(d, L);
    aim(V().subVectors(this.rest[B], this.rest[A]), pole0, V().subVectors(mid, P), side, this.rot[A]); aim(V().subVectors(this.rest[C], this.rest[B]), pole0, V().subVectors(end, mid), side, this.rot[B]);
    this.pos[B].copy(mid); this.pos[C].copy(end); this.missed = Math.max(0, far - L); return this;
  }
  // most: how far the joint bends away from the line of its parent, in degrees. A wrist asked for more gives way
  point(n, d0, s0, d1, s1, most = 180) { const u = this.up[n], d = V().copy(d1).normalize(), l = V().subVectors(this.pos[n], this.pos[u]).normalize(), a = l.angleTo(d), m = most * Math.PI / 180; if (a > m) { const ax = V().crossVectors(l, d).normalize(); d.copy(l).applyAxisAngle(ax, m); } aim(d0, s0, d, s1, this.rot[n]); return this; }
  write() { for (const n of this.names) { const u = this.up[n], b = this.bone[n]; if (u) { b.quaternion.copy(this.rot[u]).invert().multiply(this.rot[n]); b.position.copy(this.pos[n]).sub(this.pos[u]).applyQuaternion(q0.copy(this.rot[u]).invert()); } else { b.quaternion.copy(this.rot[n]); b.position.copy(this.pos[n]); } } }
}
export function mixPose(a, b, t, out = {}) { for (const k in a) { const x = a[k], y = b[k] ?? x; out[k] = typeof x === 'number' ? x + (y - x) * t : x.map((v, i) => v + (y[i] - v) * t); } return out; }

// cloth, hair tails, ropes: a chain of points that hangs from something that moves
export class Chain {
  constructor(n, step, { damping = 0.93, gravity = -5 } = {}) { this.p = Array.from({ length: n }, () => V()); this.o = this.p.map((v) => v.clone()); this.step = step; this.damping = damping; this.gravity = gravity; this.fresh = true; }
  update(anchor, dt, wind, floor = -1e9) {
    if (this.fresh) { this.p.forEach((v, i) => { v.copy(anchor).addScaledVector(wind, (i * this.step) / (wind.length() || 1)); this.o[i].copy(v); }); this.fresh = false; }
    const n = Math.max(1, Math.ceil(dt / 0.012)), h = dt / n; for (let s = 0; s < n; s++) { const keep = this.damping ** (h * 60);
      for (let i = 1; i < this.p.length; i++) { const p = this.p[i], o = this.o[i]; a1.copy(p); p.x += (p.x - o.x) * keep + wind.x * h * h; p.y += (p.y - o.y) * keep + (wind.y + this.gravity) * h * h; p.z += (p.z - o.z) * keep + wind.z * h * h; o.copy(a1); if (p.y < floor) p.y = floor; }
      this.p[0].copy(anchor); for (let k = 0; k < 4; k++) for (let i = 1; i < this.p.length; i++) { a1.subVectors(this.p[i], this.p[i - 1]); const l = a1.length() || 1, e = (l - this.step) / l; if (i === 1) this.p[1].addScaledVector(a1, -e); else { this.p[i].addScaledVector(a1, -e * 0.5); this.p[i - 1].addScaledVector(a1, e * 0.5); } } this.p[0].copy(anchor); }
  }
}
