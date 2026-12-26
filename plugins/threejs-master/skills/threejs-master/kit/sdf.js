// Bodies out of simple rounded parts that melt into each other: write where the parts are, get one smooth skin.
import * as THREE from 'three/webgpu';

const len = Math.hypot;
export const ball = (c, r, k) => ({ k, f: (x, y, z) => len(x - c[0], y - c[1], z - c[2]) - r, c });
// stretched ball; r = [x, y, z]
export const egg = (c, r, k) => ({ k, f: (x, y, z) => { const a = (x - c[0]) / r[0], b = (y - c[1]) / r[1], d = (z - c[2]) / r[2], p = len(a, b, d), q = len(a / r[0], b / r[1], d / r[2]); return q < 1e-9 ? -Math.min(...r) : (p * (p - 1)) / q; } });
// a limb: thick at one end, thin at the other
export const limb = (a, b, ra, rb, k) => { const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], L = dx * dx + dy * dy + dz * dz; return { k, f: (x, y, z) => { const px = x - a[0], py = y - a[1], pz = z - a[2], t = Math.min(1, Math.max(0, (px * dx + py * dy + pz * dz) / L)); return len(px - dx * t, py - dy * t, pz - dz * t) - (ra + (rb - ra) * t); } }; };
// a block with rounded edges from a to b: half width wa to wb along `across`, half thickness ha to hb. Fingers, palms, planks: whatever has planes and not only curves
export const slab = (a, b, across, [wa, ha], [wb, hb], r = 0.004, k) => {
  const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], L = len(...d), D = d.map((e) => e / L), q = across[0] * D[0] + across[1] * D[1] + across[2] * D[2]; let U = across.map((e, i) => e - q * D[i]); const l = len(...U); U = U.map((e) => e / l); const N = [D[1] * U[2] - D[2] * U[1], D[2] * U[0] - D[0] * U[2], D[0] * U[1] - D[1] * U[0]];
  return { k, f: (x, y, z) => { const p = x - a[0], s = y - a[1], c = z - a[2], t = p * D[0] + s * D[1] + c * D[2], h = Math.min(1, Math.max(0, t / L)), X = Math.abs(t - L / 2) - L / 2 + r, Y = Math.abs(p * U[0] + s * U[1] + c * U[2]) - (wa + (wb - wa) * h) + r, Z = Math.abs(p * N[0] + s * N[1] + c * N[2]) - (ha + (hb - ha) * h) + r; return len(Math.max(X, 0), Math.max(Y, 0), Math.max(Z, 0)) + Math.min(Math.max(X, Y, Z), 0) - r; } };
};
// everything past the point c in the direction d (unit), within r of that line: cut(past(...)) ends a sleeve, a leg or a neck with a flat edge
export const past = (c, d, r = 0.15, k = 0.008) => ({ k, f: (x, y, z) => { const a = x - c[0], b = y - c[1], e = z - c[2], t = a * d[0] + b * d[1] + e * d[2]; return Math.max(-t, len(a - t * d[0], b - t * d[1], e - t * d[2]) - r); } });
export const cut = (part) => ({ ...part, cut: true });

export function melt(parts, k0 = 0.03) {
  return (x, y, z) => { let d = 1e9; for (const p of parts) { const e = p.f(x, y, z), k = p.k ?? k0; if (p.cut) { const h = Math.max(k - Math.abs(d + e), 0) / k; d = Math.max(d, -e) + h * h * k * 0.25; } else if (d > 1e8) d = e; else { const h = Math.max(k - Math.abs(d - e), 0) / k; d = Math.min(d, e) - h * h * k * 0.25; } } return d; };
}

// surface nets: one point per cell the skin passes through, normals straight from the shape
export function skin(f, lo, hi, cell) {
  const n = [0, 1, 2].map((i) => Math.ceil((hi[i] - lo[i]) / cell) + 1), [nx, ny, nz] = n, V = new Float32Array(nx * ny * nz), at = (i, j, k) => i + nx * (j + ny * k);
  // blocks far from the skin are filled with one value: only the shell is measured point by point
  const Q = 5, far = cell * Q * 0.866 * 1.7;
  for (let K = 0; K < nz; K += Q) for (let J = 0; J < ny; J += Q) for (let I = 0; I < nx; I += Q) { const h = (Q - 1) / 2, m = f(lo[0] + (I + h) * cell, lo[1] + (J + h) * cell, lo[2] + (K + h) * cell), skip = Math.abs(m) > far, k1 = Math.min(nz, K + Q), j1 = Math.min(ny, J + Q), i1 = Math.min(nx, I + Q); for (let k = K; k < k1; k++) for (let j = J; j < j1; j++) for (let i = I; i < i1; i++) V[at(i, j, k)] = skip ? m : f(lo[0] + i * cell, lo[1] + j * cell, lo[2] + k * cell); }
  const id = new Int32Array(V.length).fill(-1), pos = [], nor = [], idx = [], E = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]], c = new Float32Array(8), e = cell * 0.4;
  for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
    let m = 0; for (let q = 0; q < 8; q++) { c[q] = V[at(i + (q & 1), j + ((q >> 1) & 1), k + (q >> 2))]; if (c[q] < 0) m |= 1 << q; } if (m === 0 || m === 255) continue;
    let x = 0, y = 0, z = 0, s = 0; for (const [a, b] of E) { if ((c[a] < 0) === (c[b] < 0)) continue; const t = c[a] / (c[a] - c[b]); x += (a & 1) + ((b & 1) - (a & 1)) * t; y += ((a >> 1) & 1) + (((b >> 1) & 1) - ((a >> 1) & 1)) * t; z += (a >> 2) + ((b >> 2) - (a >> 2)) * t; s++; }
    x = lo[0] + (i + x / s) * cell; y = lo[1] + (j + y / s) * cell; z = lo[2] + (k + z / s) * cell;
    let gx = f(x + e, y, z) - f(x - e, y, z), gy = f(x, y + e, z) - f(x, y - e, z), gz = f(x, y, z + e) - f(x, y, z - e), l = len(gx, gy, gz) || 1; gx /= l; gy /= l; gz /= l; const d = f(x, y, z); // pull the point exactly onto the skin
    id[at(i, j, k)] = pos.length / 3; pos.push(x - gx * d, y - gy * d, z - gz * d); nor.push(gx, gy, gz);
  }
  for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) {
    const a = V[at(i, j, k)] < 0; for (let ax = 0; ax < 3; ax++) { const o = [i, j, k]; o[ax]++; if (a === V[at(...o)] < 0) continue; const u = (ax + 1) % 3, w = (ax + 2) % 3, P = (du, dw) => { const q = [i, j, k]; q[u] -= du; q[w] -= dw; return id[at(...q)]; }; const A = P(1, 1), B = P(0, 1), C = P(0, 0), D = P(1, 0); if (A < 0 || B < 0 || C < 0 || D < 0) continue; a ? idx.push(A, B, C, A, C, D) : idx.push(A, C, B, A, D, C); }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setIndex(idx); return g;
}

// weights from distance to the bones' lines: near one bone it follows that bone, at a joint it is shared
export function weigh(geometry, bones, sharp = 5) {
  const p = geometry.attributes.position, I = new Uint16Array(p.count * 4), W = new Float32Array(p.count * 4), parts = bones.map((b) => ({ i: b.index, f: limb(b.a, b.b, 0, 0).f }));
  for (let v = 0; v < p.count; v++) { const l = parts.map((b) => ({ i: b.i, w: 1 / Math.max(0.004, b.f(p.getX(v), p.getY(v), p.getZ(v))) ** sharp })).sort((a, b) => b.w - a.w).slice(0, 4), s = l.reduce((a, b) => a + b.w, 0); l.forEach((b, k) => { I[v * 4 + k] = b.i; W[v * 4 + k] = b.w / s; }); }
  geometry.setAttribute('skinIndex', new THREE.BufferAttribute(I, 4)); geometry.setAttribute('skinWeight', new THREE.BufferAttribute(W, 4)); return geometry;
}
