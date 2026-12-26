// Surfaces without picture files: one small noise sheet made at start-up feeds every pattern, and relief comes from a height, not from a normal map.
import * as THREE from 'three/webgpu';
import { Fn, float, vec2, vec3, dFdx, dFdy, positionView, normalView, cross, dot, faceDirection, sign, abs, normalize, smoothstep, texture, uniform, mix, max, fract, floor, min, length, positionWorld, normalWorld, select, positionLocal } from 'three/tsl';
import { hash2 } from './rand.js';

let sheet = null;
// A tile that repeats without a seam. r: soft clouds, g: fine grain, b: distance to the nearest of scattered points (cells), a: clouds of another seed
export function noiseSheet(size = 512) {
  if (sheet) return sheet;
  const data = new Uint8Array(size * size * 4);
  const grid = (cells, seed) => { const g = new Float32Array(cells * cells); for (let i = 0; i < g.length; i++) g[i] = hash2(i % cells, (i / cells) | 0, seed); return g; };
  const layer = (start, octaves, seed) => {
    const out = new Float32Array(size * size); let amp = 0.5, sum = 0;
    for (let o = 0; o < octaves; o++, amp *= 0.55) {
      const cells = start << o, g = grid(cells, seed + o), k = cells / size; sum += amp;
      for (let y = 0; y < size; y++) {
        const fy = y * k, y0 = fy | 0, ty = fy - y0, v = ty * ty * (3 - 2 * ty), r0 = (y0 % cells) * cells, r1 = ((y0 + 1) % cells) * cells;
        for (let x = 0; x < size; x++) {
          const fx = x * k, x0 = fx | 0, tx = fx - x0, u = tx * tx * (3 - 2 * tx), x1 = (x0 + 1) % cells;
          const a = g[r0 + x0], b = g[r0 + x1], c = g[r1 + x0], d = g[r1 + x1];
          out[y * size + x] += amp * (a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v);
        }
      }
    }
    for (let i = 0; i < out.length; i++) out[i] = Math.min(1, Math.max(0, (out[i] / sum - 0.5) * 1.7 + 0.5));
    return out;
  };
  const soft = layer(4, 5, 11), fine = layer(32, 4, 47), other = layer(4, 5, 91), cells = 16;
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    const fx = (x / size) * cells, fy = (y / size) * cells, cx = fx | 0, cy = fy | 0; let best = 9;
    for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) {
      const gx = (cx + i + cells) % cells, gy = (cy + j + cells) % cells;
      const dx = cx + i + hash2(gx, gy, 5) - fx, dy = cy + j + hash2(gx, gy, 6) - fy; best = Math.min(best, dx * dx + dy * dy);
    }
    const k = (y * size + x) * 4;
    data[k] = soft[y * size + x] * 255; data[k + 1] = fine[y * size + x] * 255; data[k + 2] = Math.min(1, Math.sqrt(best)) * 255; data[k + 3] = other[y * size + x] * 255;
  }
  sheet = new THREE.DataTexture(data, size, size, THREE.RGBAFormat);
  sheet.wrapS = sheet.wrapT = THREE.RepeatWrapping; sheet.magFilter = THREE.LinearFilter; sheet.minFilter = THREE.LinearMipmapLinearFilter;
  sheet.generateMipmaps = true; sheet.anisotropy = 4; sheet.needsUpdate = true;
  sheet.addEventListener('dispose', () => { sheet = null; });
  return sheet;
}
export const grain = (p) => texture(noiseSheet(), p); // p in tiles

// Relief from any height (metres), fading out before it can shimmer.
export const relief = Fn(([height, far]) => {
  const px = dFdx(positionView), py = dFdy(positionView), n = normalView;
  const r1 = cross(py, n), r2 = cross(n, px), det = dot(px, r1).mul(faceDirection);
  const g = r1.mul(dFdx(height)).add(r2.mul(dFdy(height))).mul(sign(det));
  const near = smoothstep(far, far.mul(0.35), positionView.z.negate());
  return normalize(n.mul(abs(det)).sub(g.mul(near)));
});

// Rows of blocks: returns (distance to the joint in metres, a random number per block, 0)
export const blocks = Fn(([p, size]) => {
  const row = floor(p.y.div(size.y));
  const shift = fract(row.mul(0.5)).add(fract(row.mul(0.37).sin().mul(43.7)).mul(0.35));
  const q = vec2(p.x.div(size.x).add(shift), p.y.div(size.y));
  const f = fract(q), edge = min(min(f.x, f.x.oneMinus()).mul(size.x), min(f.y, f.y.oneMinus()).mul(size.y));
  const id = fract(dot(floor(q), vec2(12.9898, 78.233)).sin().mul(43758.5453));
  return vec3(edge, id, 0);
});

// Bend a thing in its own space BEFORE an instance is put in its place. material.positionNode runs after the placing:
// built from positionGeometry there, every copy lands on the origin; built from positionLocal it moves in the space of the group.
export function bend(material, node) {
  const place = material.setupPosition;
  material.setupPosition = function (builder) { positionLocal.assign(node); return place.call(this, builder); };
  return material;
}
