// Cameras with a body. All of them are springs, so nothing starts or stops dead, at any frame rate.
import * as THREE from 'three/webgpu';
import { damp, noise2, clamp, smooth } from './rand.js';

export class Spring {
  constructor(value = 0, freq = 3, damping = 0.8) { this.x = value; this.v = 0; this.to = value; this.freq = freq; this.damping = damping; }
  // exact enough at any dt: small inner steps
  step(dt, to = this.to) { this.to = to; const w = this.freq * 6.2831853, n = Math.max(1, Math.ceil(dt / 0.008)), h = dt / n; for (let i = 0; i < n; i++) { this.v += (w * w * (to - this.x) - 2 * this.damping * w * this.v) * h; this.x += this.v * h; } return this.x; }
  kick(v) { this.v += v; }
}

// Shake that is a blow, not a noise: one push away from the hit that swings out, plus a little unrest. trauma 0..1
export class Shake {
  constructor(max = { move: 0.12, turn: 0.02 }) { this.max = max; this.trauma = 0; this.push = new THREE.Vector3(); this.t = 0; }
  hit(strength, direction) { this.trauma = Math.min(1, this.trauma + strength); if (direction) this.push.addScaledVector(direction, strength); }
  apply(camera, dt, calm = false) {
    this.t += dt; this.trauma = damp(this.trauma, 0, 5, dt); this.push.multiplyScalar(Math.exp(-9 * dt)); if (calm) return;
    const s = this.trauma * this.trauma, n = (k) => noise2(this.t * 22, k * 7.7);
    camera.position.addScaledVector(this.push, this.max.move).add(_v.set(n(1), n(2), n(3)).multiplyScalar(s * this.max.move));
    camera.rotateZ(n(4) * s * this.max.turn); camera.rotateX(n(5) * s * this.max.turn);
  }
}
const _v = new THREE.Vector3(), _a = new THREE.Vector3(), _b = new THREE.Vector3();

// Orbit for a subject: limits, a gentle rest movement, and a frame that holds the subject on a tall phone as well as on a wide desk.
export class Orbit {
  constructor({ target = [0, 0, 0], radius = 1, az = 25, el = 12, fill = 0.8, min = 0.6, max = 1.8, elMin = -5, elMax = 70, idle = 0.06 } = {}) {
    Object.assign(this, { radius, fill, min, max, idle, elMin, elMax }); this.target = new THREE.Vector3(...target);
    this.az = az; this.el = el; this.zoom = 1; this.sAz = new Spring(az, 1.4, 1); this.sEl = new Spring(el, 1.4, 1); this.sZoom = new Spring(1, 1.6, 1); this.rest = 9;
  }
  static fit(camera, radius, fill = 0.8) { const v = THREE.MathUtils.degToRad(camera.fov) / 2, h = Math.atan(Math.tan(v) * camera.aspect); return radius / Math.sin(Math.min(v, h)) / fill; }
  update(camera, dt, input) {
    const moved = input && (input.dx || input.dy || input.pinch); this.rest = moved ? 0 : this.rest + dt;
    if (moved) { this.az -= input.dx * 0.35; this.el = clamp(this.el + input.dy * 0.25, this.elMin, this.elMax); this.zoom = clamp(this.zoom * Math.exp(-input.pinch * 0.004), this.min, this.max); }
    else if (this.rest > 2.5) this.az += this.idle * 60 * dt * smooth((this.rest - 2.5) / 2);
    const a = THREE.MathUtils.degToRad(this.sAz.step(dt, this.az)), e = THREE.MathUtils.degToRad(this.sEl.step(dt, this.el)), d = Orbit.fit(camera, this.radius, this.fill) * this.sZoom.step(dt, this.zoom);
    camera.position.set(Math.cos(e) * Math.sin(a), Math.sin(e), Math.cos(e) * Math.cos(a)).multiplyScalar(d).add(this.target); camera.lookAt(this.target);
  }
}

// A film or a scroll story: shots on a line of 0..1, each { at, eye, look, fov }. Between shots the camera glides; hold: 0..1 of the way stays still at each stop.
export class Track {
  constructor(shots, { hold = 0.35 } = {}) { this.shots = shots; this.hold = hold; this.eye = new THREE.Vector3(); this.look = new THREE.Vector3(); }
  sample(p) {
    const s = this.shots; let k = 0; while (k < s.length - 2 && p > s[k + 1].at) k++;
    const A = s[k], B = s[k + 1], raw = clamp((p - A.at) / (B.at - A.at)), h = this.hold / 2, t = smooth(clamp((raw - h) / (1 - 2 * h)));
    // turn round what we look at instead of cutting straight through it
    _a.set(...A.eye).sub(_v.set(...A.look)); const ra = _a.length(), aa = Math.atan2(_a.x, _a.z), ea = Math.asin(_a.y / ra);
    _b.set(...B.eye).sub(_v.set(...B.look)); const rb = _b.length(); let ab = Math.atan2(_b.x, _b.z); const eb = Math.asin(_b.y / rb);
    while (ab - aa > Math.PI) ab -= 2 * Math.PI; while (ab - aa < -Math.PI) ab += 2 * Math.PI;
    const az = aa + (ab - aa) * t, el = ea + (eb - ea) * t, r = ra * Math.pow(rb / ra, t);
    this.look.set(...A.look).lerp(_v.set(...B.look), t);
    this.eye.set(Math.cos(el) * Math.sin(az), Math.sin(el), Math.cos(el) * Math.cos(az)).multiplyScalar(r).add(this.look);
    this.fov = A.fov + (B.fov - A.fov) * t; this.index = k; this.t = t; return this;
  }
}

// Make room for words: slide the whole camera sideways so the subject sits x, y of the frame away from the middle (0.2 = a fifth of the width).
// Never move the subject for the layout: its light, shadow and reflections would move with it.
export function shift(camera, distance, x = 0, y = 0) {
  const h = 2 * distance * Math.tan(THREE.MathUtils.degToRad(camera.fov) / 2); camera.updateMatrix();
  camera.position.addScaledVector(_a.setFromMatrixColumn(camera.matrix, 0), -x * h * camera.aspect).addScaledVector(_b.setFromMatrixColumn(camera.matrix, 1), -y * h);
}
