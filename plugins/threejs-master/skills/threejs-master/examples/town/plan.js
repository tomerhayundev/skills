// The town as a plan: land, streets, plots. Pure numbers, nothing is drawn here.
import { rng, fbm2, smooth, clamp, lerp, Field } from '@kit/index.js';

export const SIZE = 480, SEA = -7;
export function ground(x, z) {
  const r = Math.hypot(x, z);
  let h = 27 * Math.exp(-((r / 160) ** 2)) + fbm2(x / 90, z / 90, 3, 5) * 5 * smooth((r - 60) / 160);
  h = lerp(h, 26.2, smooth(1 - (r - 21) / 16));
  h += smooth((r - 330) / 700) * (90 + 190 * fbm2(x / 420, z / 420, 5, 9)) * smooth((x + 260) / 500);
  return h - smooth((-x - 215) / 190) * (24 + Math.max(0, h * 0.6));
}

export function makePlan(seed = 7) {
  const R = rng(seed), streets = [];
  const spiral = []; for (let i = 0; i <= 420; i++) { const t = i / 420, a = 0.9 + t * 2.55 * 2 * Math.PI, r = 182 - 154 * t + Math.sin(t * 31) * 3; spiral.push([Math.sin(a) * r, Math.cos(a) * r]); }
  streets.push({ half: 3.1, pts: spiral, main: true });
  for (let k = 0; k < 6; k++) { const a0 = k * 1.047 + R.range(-0.15, 0.15), bend = R.range(-0.5, 0.5), pts = []; for (let i = 0; i <= 90; i++) { const t = i / 90, r = 26 + t * 150, a = a0 + bend * Math.sin(t * 2.6) * t; pts.push([Math.sin(a) * r, Math.cos(a) * r]); } streets.push({ half: 1.75, pts }); }
  for (const s of streets) { s.len = [0]; for (let i = 1; i < s.pts.length; i++) s.len.push(s.len[i - 1] + Math.hypot(s.pts[i][0] - s.pts[i - 1][0], s.pts[i][1] - s.pts[i - 1][1])); s.length = s.len.at(-1);
    s.at = (d) => { d = clamp(d, 0, s.length - 0.01); let lo = 0, hi = s.len.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (s.len[m] <= d) lo = m; else hi = m; } const f = (d - s.len[lo]) / (s.len[hi] - s.len[lo]), a = s.pts[lo], b = s.pts[hi], l = Math.hypot(b[0] - a[0], b[1] - a[1]); return { x: lerp(a[0], b[0], f), z: lerp(a[1], b[1], f), tx: (b[0] - a[0]) / l, tz: (b[1] - a[1]) / l }; }; }

  // distance to the kerb, everywhere: the ground shader, the plots and the trees all read this one map
  const N = 1024, step = SIZE / N, kerb = new Float32Array(N * N).fill(9);
  const stamp = (x, z, half) => { const ci = Math.floor((x + SIZE / 2) / step), cj = Math.floor((z + SIZE / 2) / step), n = Math.ceil((half + 8) / step);
    for (let j = Math.max(0, cj - n); j <= Math.min(N - 1, cj + n); j++) for (let i = Math.max(0, ci - n); i <= Math.min(N - 1, ci + n); i++) { const d = Math.hypot((i + 0.5) * step - SIZE / 2 - x, (j + 0.5) * step - SIZE / 2 - z) - half; if (d < kerb[j * N + i]) kerb[j * N + i] = d; } };
  for (const s of streets) for (let d = 0; d < s.length; d += 0.9) { const p = s.at(d); stamp(p.x, p.z, s.half); }
  stamp(0, 0, 22);
  const kerbAt = (x, z) => { const i = Math.floor((x + SIZE / 2) / step), j = Math.floor((z + SIZE / 2) / step); return i < 0 || j < 0 || i >= N || j >= N ? 9 : kerb[j * N + i]; };

  const used = new Uint8Array(N * N), houses = [];
  const each = (h, grow, fn) => { const c = Math.cos(h.ry), s = Math.sin(h.ry); for (let u = -h.w / 2 - grow; u <= h.w / 2 + grow; u += step * 0.7) for (let v = -h.d / 2 - grow; v <= h.d / 2 + grow; v += step * 0.7) { const x = h.x + u * c + v * s, z = h.z - u * s + v * c; const i = Math.floor((x + SIZE / 2) / step), j = Math.floor((z + SIZE / 2) / step); if (i < 0 || j < 0 || i >= N || j >= N) return false; if (fn(j * N + i, x, z) === false) return false; } return true; };
  const tryHouse = (h) => {
    if (!each(h, -0.15, (k) => !used[k] && kerb[k] > 0.35)) return false;
    each(h, 0, (k) => { used[k] = 1; });
    let lo = 1e9, hi = -1e9; for (const [u, v] of [[-1, -1], [1, -1], [-1, 1], [1, 1], [0, 0]]) { const c = Math.cos(h.ry), s = Math.sin(h.ry), g = ground(h.x + (u * h.w * c + v * h.d * s) / 2, h.z + (-u * h.w * s + v * h.d * c) / 2); lo = Math.min(lo, g); hi = Math.max(hi, g); }
    const fx = h.x + Math.sin(h.ry) * h.d / 2, fz = h.z + Math.cos(h.ry) * h.d / 2;
    h.y = Math.max(ground(fx, fz), (lo + hi) / 2 - 0.4) + 0.12; h.drop = h.y - lo + 0.5; h.seed = R.int(1, 1e9); houses.push(h); return true;
  };
  tryHouse({ x: 0, z: -34, w: 15, d: 21, ry: 0, floors: 3, church: true });
  for (const s of streets) for (const side of [-1, 1]) for (let d = 4; d < s.length - 4;) {
    const w = R.range(5.2, 9.5), depth = R.range(7, 10.5), p = s.at(d + w / 2), nx = p.tz * side, nz = -p.tx * side, off = s.half + 0.75 + (R.chance(0.2) ? R.range(0.4, 1.4) : 0) + depth / 2;
    const near = 1 - Math.hypot(p.x, p.z) / 190, keep = R.chance(0.9 + near * 0.1);
    const ok = keep && tryHouse({ x: p.x + nx * off, z: p.z + nz * off, w, d: depth, ry: Math.atan2(-nx, -nz), floors: R.chance(0.25 + near * 0.6) ? 3 : 2, front: s.main ? 1 : 0.4 });
    d += ok ? w + (R.chance(0.72) ? 0.02 : R.range(0.8, 2.6)) : 1.6;
  }
  for (let k = 0; k < 900; k++) { const a = R.range(0, 6.283), r = 30 + 140 * Math.sqrt(R()); const x = Math.sin(a) * r, z = Math.cos(a) * r; if (kerbAt(x, z) < 6) continue; tryHouse({ x, z, w: R.range(5, 8), d: R.range(5, 8), ry: a + R.pick([0, 1.571, 3.142]) + R.range(-0.1, 0.1), floors: R.pick([1, 2, 2]), front: 0 }); }

  const field = new Field({ size: SIZE, cells: 640, ground });
  for (const h of houses) field.block(h.x, h.z, h.w - 0.3, h.d - 0.3, h.ry, h.y + h.floors * 3.1 + 1);
  field.block(0, 0, 6.4, 6.4, 0.785, 27); // the fountain

  const lamps = []; for (const s of streets) for (let d = 9, k = 0; d < s.length - 5; d += s.main ? 21 : 17, k++) { const p = s.at(d), side = k % 2 ? 1 : -1, off = s.half + 0.32; const x = p.x + p.tz * side * off, z = p.z - p.tx * side * off; if (kerbAt(x, z) < 0.1) continue; lamps.push({ x, z, y: ground(x, z), ry: Math.atan2(-p.tz * side, p.tx * side) }); }
  for (let k = 0; k < 8; k++) { const a = k * 0.785 + 0.39, x = Math.sin(a) * 19, z = Math.cos(a) * 19; lamps.push({ x, z, y: ground(x, z), ry: a + Math.PI }); }

  const trees = [];
  const spot = (x, z, need = 1.6) => { const i = Math.floor((x + SIZE / 2) / step), j = Math.floor((z + SIZE / 2) / step); if (i < 0 || j < 0 || i >= N || j >= N) return true; if (kerb[j * N + i] < need) return false; for (const [a, b] of [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]]) if (used[(j + b * 4) * N + i + a * 4]) return false; return true; };
  for (let k = 0; k < 5200; k++) { const a = R.range(0, 6.283), r = 24 + 560 * R() ** 1.2, x = Math.sin(a) * r, z = Math.cos(a) * r, y = ground(x, z); if (y < SEA + 3 || !spot(x, z)) continue; const grove = fbm2(x / 60, z / 60, 3, 21); if (r > 175 && grove < 0.02) continue; if (r <= 175 && R.chance(0.35)) continue; trees.push({ x, y, z, kind: R.chance(r < 175 ? 0.4 : 0.55) && fbm2(x / 45, z / 45, 2, 33) > 0 ? 0 : 1, s: R.range(0.75, 1.3), ry: R.range(0, 6.28) }); }
  for (let k = 0; k < 6; k++) { const a = k * 1.047 + 0.52, x = Math.sin(a) * 15.5, z = Math.cos(a) * 15.5; trees.push({ x, y: ground(x, z), z, kind: 1, s: 1.25, ry: a }); }
  return { streets, houses, field, lamps, trees, kerb, kerbCells: N, kerbAt, R };
}
