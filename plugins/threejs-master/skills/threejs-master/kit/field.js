// The world seen from straight above, as a grid. One pass over it answers four questions that would each be expensive on their own:
// how much sky does this spot see, how much lamp light falls here, may I walk here, and what does the map look like.
import * as THREE from 'three/webgpu';
import { texture, positionWorld, uniform, vec2, vec3, float, smoothstep, mix, max, exp } from 'three/tsl';

export class Field {
  constructor({ size = 640, cells = 512, ground = () => 0 } = {}) {
    this.size = size; this.cells = cells; this.step = size / cells; this.ground = ground;
    const n = cells * cells;
    this.base = new Float32Array(n); this.top = new Float32Array(n); this.solid = new Uint8Array(n); this.lamp = new Float32Array(n * 3); this.sky = new Float32Array(n).fill(1);
    for (let j = 0, k = 0; j < cells; j++) for (let i = 0; i < cells; i++, k++) this.base[k] = this.top[k] = ground(this.x(i), this.x(j));
  }
  x(i) { return (i + 0.5) * this.step - this.size / 2; }
  i(x) { return Math.floor((x + this.size / 2) / this.step); }
  at(x, z) { const i = this.i(x), j = this.i(z); return i < 0 || j < 0 || i >= this.cells || j >= this.cells ? -1 : j * this.cells + i; }
  // a turned rectangle with a height: a house, a wall
  block(x, z, w, d, ry, top, solid = true) {
    const c = Math.cos(ry), s = Math.sin(ry), r = Math.hypot(w, d) / 2;
    for (let j = Math.max(0, this.i(z - r)); j <= Math.min(this.cells - 1, this.i(z + r)); j++) for (let i = Math.max(0, this.i(x - r)); i <= Math.min(this.cells - 1, this.i(x + r)); i++) {
      const dx = this.x(i) - x, dz = this.x(j) - z;
      if (Math.abs(dx * c - dz * s) > w / 2 + 0.2 || Math.abs(dx * s + dz * c) > d / 2 + 0.2) continue;
      const k = j * this.cells + i; this.top[k] = Math.max(this.top[k], top); if (solid) this.solid[k] = 1;
    }
  }
  light(x, y, z, color, reach = 9, power = 1) {
    const c = new THREE.Color(color);
    for (let j = Math.max(0, this.i(z - reach)); j <= Math.min(this.cells - 1, this.i(z + reach)); j++) for (let i = Math.max(0, this.i(x - reach)); i <= Math.min(this.cells - 1, this.i(x + reach)); i++) {
      const k = j * this.cells + i, d = Math.hypot(this.x(i) - x, this.x(j) - z); if (d > reach) continue;
      // walk from the lamp to the spot: a house in between stops the light
      let open = 1; const n = Math.ceil(d / this.step);
      for (let q = 1; q < n && open; q++) { const h = this.at(x + ((this.x(i) - x) * q) / n, z + ((this.x(j) - z) * q) / n); if (h >= 0 && this.solid[h] && this.top[h] > y) open = 0; }
      const f = open * power * Math.pow(1 - d / reach, 2) / (1 + d * d * 0.06);
      this.lamp[k * 3] += c.r * f; this.lamp[k * 3 + 1] += c.g * f; this.lamp[k * 3 + 2] += c.b * f;
    }
  }
  // how far up the horizon is blocked in eight directions; narrow streets get less sky
  shade(reach = 14) {
    const n = this.cells, dirs = Array.from({ length: 8 }, (_, i) => [Math.cos((i * Math.PI) / 4), Math.sin((i * Math.PI) / 4)]), hops = [1.5, 3, 6, 10, reach];
    for (let j = 0, k = 0; j < n; j++) for (let i = 0; i < n; i++, k++) {
      let open = 0;
      for (const [a, b] of dirs) {
        let slope = 0;
        for (const h of hops) { const q = this.at(this.x(i) + a * h, this.x(j) + b * h); if (q >= 0) slope = Math.max(slope, (this.top[q] - this.base[k]) / h); }
        open += 1 - slope / Math.hypot(1, slope);
      }
      this.sky[k] = open / 8;
    }
    return this;
  }
  // slide a round body of radius r out of solid cells
  push(p, r = 0.45) {
    for (let pass = 0; pass < 3; pass++) {
      let px = 0, pz = 0, hit = 0; const n = Math.ceil(r / this.step) + 1, ci = this.i(p.x), cj = this.i(p.z);
      for (let j = cj - n; j <= cj + n; j++) for (let i = ci - n; i <= ci + n; i++) {
        if (i < 0 || j < 0 || i >= this.cells || j >= this.cells || !this.solid[j * this.cells + i]) continue;
        const dx = p.x - this.x(i), dz = p.z - this.x(j), d = Math.hypot(dx, dz), far = r + this.step * 0.5;
        if (d < far && d > 1e-4) { const f = (far - d) / d; if (Math.abs(dx * f) > Math.abs(px)) px = dx * f; if (Math.abs(dz * f) > Math.abs(pz)) pz = dz * f; hit++; }
      }
      if (!hit) return pass > 0;
      p.x += px; p.z += pz;
    }
    return true;
  }
  // one texture: rgb lamp light (square root, so 8 bits are enough), a sky
  bake() {
    const n = this.cells, data = new Uint8Array(n * n * 4);
    for (let k = 0; k < n * n; k++) { for (let c = 0; c < 3; c++) data[k * 4 + c] = Math.min(255, Math.sqrt(this.lamp[k * 3 + c] / 4) * 255); data[k * 4 + 3] = this.sky[k] * 255; }
    const t = new THREE.DataTexture(data, n, n, THREE.RGBAFormat);
    t.magFilter = t.minFilter = THREE.LinearFilter; t.needsUpdate = true;
    this.texture = t; return this;
  }
  // floor: walls and paving hand light on to each other, so even a narrow lane never gets less than this share.
  // For a material: .sky multiplies the ambient light, .lamp is light to add. rise: how fast both forget the ground with height.
  nodes({ height = float(0), power = uniform(0), reach = 7, floor = 0.3 } = {}) {
    const s = texture(this.texture, positionWorld.xz.div(this.size).add(0.5));
    return { sky: mix(mix(float(floor), float(1), s.a), float(1), smoothstep(0, reach, height)), lamp: s.rgb.mul(s.rgb).mul(4).mul(power).mul(exp(max(height.sub(1.5), 0).mul(-0.55))), power };
  }
  dispose() { this.texture?.dispose(); }
}
