// One house from a few numbers. b: what is always drawn. d: what only a neighbour can see.
import { rng } from '@kit/index.js';
export const KIND = { plain: 0, stone: 1, plaster: 2, tile: 3, wood: 4, glass: 5, cloth: 6, leaf: 7, metal: 8, lamp: 9, skin: 10, water: 11 };
const STONE = ['#cdb58a', '#c2a679', '#d6c39d', '#b99c70', '#cbb491'], PLASTER = ['#d9b48a', '#cf8f6d', '#d8a85f', '#e3d6bd', '#c98873', '#dcc7a0', '#a9b3a0'], PAINT = ['#2f5d62', '#3c6e52', '#6b3b2e', '#8a5a34', '#35557d', '#7d8c6a', '#54382a'], CLOTH = ['#e9e4d8', '#c9503f', '#e0b04a', '#5b87a8', '#e7d3c3', '#7f9a74', '#d98a6a', '#f4f1ea'];
const FL = 3.1;

function facade(b, d, r, L, floors, o) {
  const n = Math.max(1, Math.floor(L / 2.55)), cell = L / n, doorAt = o.front ? r.int(0, n - 1) : -1;
  for (let f = 0; f < floors; f++) for (let i = 0; i < n; i++) {
    const x0 = -L / 2 + i * cell, x1 = x0 + cell, y0 = f * FL, y1 = y0 + FL, xm = (x0 + x1) / 2;
    const door = f === 0 && i === doorAt, shop = f === 0 && !door && o.front && r.chance(o.shop), has = door || shop || r.chance(o.open);
    b.color(o.wall).kind(o.kind, o.id);
    if (!has) { b.quad([x0, y0, 0], [x1, y0, 0], [x1, y1, 0], [x0, y1, 0], x0, y0); continue; }
    const tall = !shop && !door && f > 0 && o.front && r.chance(0.3);
    const w = door ? 1.15 : shop ? Math.min(2.1, cell - 0.4) : 0.95, sill = door ? 0 : shop ? 0.35 : tall ? 0.12 : 0.95, h = door ? 2.35 : shop ? 2.15 : tall ? 2.25 : 1.4;
    const a = xm - w / 2, c = xm + w / 2, s = y0 + sill, t = s + h, D = -0.24;
    b.quad([x0, y0, 0], [a, y0, 0], [a, y1, 0], [x0, y1, 0], x0, y0).quad([c, y0, 0], [x1, y0, 0], [x1, y1, 0], [c, y1, 0], c, y0);
    if (sill) b.quad([a, y0, 0], [c, y0, 0], [c, s, 0], [a, s, 0], a, y0);
    b.quad([a, t, 0], [c, t, 0], [c, y1, 0], [a, y1, 0], a, t);
    b.color(o.wall, 0.86).quad([a, s, 0], [a, s, D], [a, t, D], [a, t, 0], 0, s).quad([c, s, D], [c, s, 0], [c, t, 0], [c, t, D], 0, s).quad([a, t, D], [c, t, D], [c, t, 0], [a, t, 0]).quad([a, s, 0], [c, s, 0], [c, s, D], [a, s, D]);
    const paint = o.paint;
    if (door) {
      b.color(paint).kind(KIND.wood, o.id).quad([a, s, D], [c, s, D], [c, t, D], [a, t, D]);
      d.color(o.trim).kind(KIND.plain).box(w + 0.44, 0.22, 0.14, xm, t, 0.03).box(0.2, h, 0.12, a - 0.1, s, 0.02).box(0.2, h, 0.12, c + 0.1, s, 0.02).box(w + 0.7, 0.14, 0.5, xm, -0.13, 0.22);
      d.color(paint, 0.7).kind(KIND.wood).box(0.36, 0.7, 0.05, xm - 0.26, s + 0.3, D + 0.02).box(0.36, 0.7, 0.05, xm + 0.26, s + 0.3, D + 0.02).box(0.36, 0.8, 0.05, xm - 0.26, s + 1.25, D + 0.02).box(0.36, 0.8, 0.05, xm + 0.26, s + 1.25, D + 0.02);
      d.color('#b08a3c').kind(KIND.metal).box(0.05, 0.16, 0.07, c - 0.14, s + 1.02, D + 0.04);
      if (r.chance(0.7)) pot(d, r, a - 0.5, 0, 0.35, 1.2); if (r.chance(0.4)) pot(d, r, c + 0.5, 0, 0.35, 1);
      continue;
    }
    b.color('#20272c').kind(KIND.glass, r(), shop ? 1 : 0).quad([a, s, D], [c, s, D], [c, t, D], [a, t, D], 0, 0);
    d.color(shop ? paint : '#e6ddcb').kind(KIND.wood).box(w, 0.07, 0.06, xm, s, D + 0.03).box(w, 0.07, 0.06, xm, t - 0.07, D + 0.03).box(0.06, h, 0.06, a + 0.03, s, D + 0.03).box(0.06, h, 0.06, c - 0.03, s, D + 0.03).box(0.05, h, 0.05, xm, s, D + 0.03).box(w, 0.04, 0.045, xm, s + h * 0.62, D + 0.03);
    if (shop) {
      const col = r.pick(CLOTH), y = t + 0.22; // an awning in stripes, and what the shop puts outside
      for (let k = 0; k < 8; k++) { const u0 = a - 0.25 + ((w + 0.5) * k) / 8, u1 = u0 + (w + 0.5) / 8; b.color(k % 2 ? '#efe8da' : col).kind(KIND.plain).quad([u0, y - 0.45, 1.05], [u1, y - 0.45, 1.05], [u1, y, 0.02], [u0, y, 0.02]).quad([u0, y - 0.65, 1.05], [u1, y - 0.65, 1.05], [u1, y - 0.45, 1.05], [u0, y - 0.45, 1.05]).quad([u1, y - 0.46, 1.04], [u0, y - 0.46, 1.04], [u0, y - 0.02, 0.02], [u1, y - 0.02, 0.02]); }
      for (let k = 0; k < 3; k++) { const X = a + 0.35 + k * 0.62; d.color('#8b6239').kind(KIND.wood).box(0.54, 0.32, 0.4, X, 0.1, 0.38); d.color(r.pick(['#d4582a', '#c9a227', '#7da046', '#b5322d', '#e2902e'])).kind(KIND.plain); for (let q = 0; q < 7; q++) d.lathe([[0.001, 0], [0.07, 0.04], [0.07, 0.1], [0.001, 0.14]], 6, X - 0.18 + (q % 4) * 0.12, 0.38 + (q > 3 ? 0.06 : 0), 0.3 + (q > 3 ? 0.14 : 0)); }
      continue;
    }
    d.color(o.trim).kind(KIND.plain).box(w + 0.3, 0.1, 0.2, xm, s - 0.1, 0.06).box(w + 0.36, 0.2, 0.08, xm, t, 0.02);
    if (o.shutters) for (const q of [-1, 1]) { const open = r.chance(0.85); d.push(q < 0 ? a : c, s, 0.02, open ? q * r.range(0.02, 0.35) : 0).color(paint, r.range(0.85, 1.1)).kind(KIND.wood, 0.5, 1).box(w / 2, h, 0.045, open ? (q * w) / 4 : (-q * w) / 4, 0, 0.03, '').pop(); }
    if (tall && f > 0) { // a small balcony with iron bars
      d.color(o.trim).kind(KIND.plain).box(w + 1.1, 0.12, 0.85, xm, y0 - 0.02, 0.42, ''); d.color('#23211f').kind(KIND.metal).box(w + 1.05, 0.04, 0.04, xm, y0 + 1, 0.8, '');
      for (let k = 0; k <= 12; k++) d.box(0.022, 0.92, 0.022, xm - (w + 1) / 2 + ((w + 1) * k) / 12, y0 + 0.1, 0.8); for (const q of [-1, 1]) for (let k = 0; k < 4; k++) d.box(0.022, 0.92, 0.022, xm + q * ((w + 1) / 2), y0 + 0.1, 0.12 + k * 0.2);
      if (r.chance(0.7)) for (let k = 0; k < 3; k++) pot(d, r, xm - 0.6 + k * 0.6, y0 + 0.1, 0.62, 0.7);
    } else if (r.chance(0.35)) { d.color('#a4573a').kind(KIND.plain).box(w * 0.85, 0.17, 0.2, xm, s, 0.12); leaves(d, r, xm, s + 0.24, 0.14, w * 0.42, 0.13, 0.12, 22, true); }
  }
}
export function leaves(b, r, x, y, z, rx, ry, rz, n, flowers = false) {
  const c = r.pick(['#c8324a', '#e07a9a', '#e3b23c', '#d9d2e8']);
  for (let i = 0; i < n; i++) { const a = r.range(0, 6.283), q = Math.acos(r.range(-0.7, 1)), s = r.range(0.032, 0.062); const X = Math.sin(q) * Math.sin(a), Y = Math.cos(q), Z = Math.sin(q) * Math.cos(a);
    if (flowers && r.chance(0.35)) b.color(c).kind(KIND.leaf, 0.2); else b.color(r.pick(['#4d6b34', '#5d7d3e', '#3f5a2e'])).kind(KIND.leaf, 0.2);
    b.push(x + X * rx, y + Y * ry, z + Z * rz, a, r.range(-1, 0.3), r.range(-1, 1)).quad([0, -s, 0], [s * 0.7, 0, 0], [0, s, 0], [-s * 0.7, 0, 0]).pop(); }
}
export function pot(b, r, x, y, z, s = 1) { b.color(r.pick(['#a4573a', '#b4694a', '#8f4a33', '#d8cdb8'])).kind(KIND.plain).lathe([[0.12 * s, 0], [0.18 * s, 0.3 * s], [0.2 * s, 0.32 * s], [0.17 * s, 0.33 * s]], 9, x, y, z); leaves(b, r, x, y + 0.48 * s, z, 0.22 * s, 0.24 * s, 0.22 * s, Math.round(26 * s), r.chance(0.6)); }

export function house(b, d, h) {
  const r = rng(h.seed), stone = r.chance(0.62) || h.church, H = h.floors * FL, o = { wall: r.pick(stone ? STONE : PLASTER), kind: stone ? KIND.stone : KIND.plaster, id: r(), paint: r.pick(PAINT), trim: r.pick(['#d9ccb0', '#c9b896', '#e4dac6']), shutters: r.chance(0.75) };
  for (const x of [b, d]) x.push(h.x, h.y, h.z, h.ry);
  if (h.church) { church(b, d, r, h, o); b.pop(); d.pop(); return; }
  b.color(o.wall, 0.9).kind(KIND.stone, o.id); // the foot that takes up the slope
  b.box(h.w, h.drop, h.d, 0, -h.drop, 0, 'bt');
  const sides = [[0, h.w, h.d / 2, true, 0.88], [Math.PI, h.w, h.d / 2, false, 0.62], [Math.PI / 2, h.d, h.w / 2, false, 0.4], [-Math.PI / 2, h.d, h.w / 2, false, 0.4]];
  for (const [ry, L, off, front, open] of sides) { const q = [Math.sin(ry) * off, 0, Math.cos(ry) * off, ry]; b.push(...q); d.push(...q); facade(b, d, r, L, h.floors, { ...o, front: front && h.front !== 0, shop: h.front === 1 ? 0.55 : 0.15, open }); b.pop(); d.pop(); }
  const W = h.w / 2, D = h.d / 2;
  if (r.chance(0.55)) {
    const e = 0.38, top = H + D * r.range(0.42, 0.55), y = H - e * 0.45, tone = r.pick(['#b0603c', '#a4573a', '#bd7148', '#97503a', '#c08259']);
    b.color(o.wall).kind(o.kind, o.id).quad([W, H, D], [W, H, -D], [W, top, 0], [W, top, 0], 0, H).quad([-W, H, -D], [-W, H, D], [-W, top, 0], [-W, top, 0], 0, H);
    b.color(tone).kind(KIND.tile, o.id).quad([-W - 0.2, y, D + e], [W + 0.2, y, D + e], [W + 0.2, top, 0], [-W - 0.2, top, 0]).quad([W + 0.2, y, -D - e], [-W - 0.2, y, -D - e], [-W - 0.2, top, 0], [W + 0.2, top, 0]);
    b.color('#6b4a33').kind(KIND.wood).quad([W + 0.2, y - 0.05, D + e], [-W - 0.2, y - 0.05, D + e], [-W - 0.2, H - 0.05, D - 0.1], [W + 0.2, H - 0.05, D - 0.1]).box(h.w + 0.4, 0.13, 0.05, 0, y - 0.11, D + e, 'n').box(h.w + 0.4, 0.13, 0.05, 0, y - 0.11, -D - e, 's');
    d.color(tone, 0.9).kind(KIND.plain).tube([[-W - 0.22, top + 0.02, 0], [W + 0.22, top + 0.02, 0]], 0.11, 6);
    if (r.chance(0.8)) { const x = r.range(-W * 0.6, W * 0.6); b.color(o.wall, 0.95).kind(o.kind, o.id).box(0.65, 1.5, 0.55, x, top - 0.8, D * 0.35); b.color(tone).kind(KIND.plain).box(0.8, 0.1, 0.7, x, top + 0.7, D * 0.35, ''); }
  } else {
    b.color('#c9b896', 0.92).kind(KIND.plaster, o.id).quad([-W, H, D], [W, H, D], [W, H, -D], [-W, H, -D]);
    b.color(o.wall).kind(o.kind, o.id).box(h.w, 0.75, 0.22, 0, H, D - 0.11).box(h.w, 0.75, 0.22, 0, H, -D + 0.11).box(0.22, 0.75, h.d, W - 0.11, H, 0).box(0.22, 0.75, h.d, -W + 0.11, H, 0);
    b.color(o.trim).kind(KIND.plain).box(h.w + 0.24, 0.13, 0.34, 0, H - 0.1, D, '');
    if (r.chance(0.45)) { b.color(o.wall).kind(KIND.plaster, o.id).box(2.4, 2.2, 2.6, -W + 1.5, H, -D + 1.6); b.color('#3b2c22').kind(KIND.wood).box(0.85, 1.9, 0.06, -W + 1.5, H, -D + 2.92); }
    if (r.chance(0.5)) { const x = W - 1; b.color('#d8d8d2').kind(KIND.plain).lathe([[0.5, 0], [0.5, 1], [0.35, 1.15], [0.001, 1.2]], 12, x, H + 0.5, -D + 1); d.color('#4b4f52').kind(KIND.metal).box(0.9, 0.5, 0.9, x, H, -D + 1); }
    if (r.chance(0.6)) line(d, r, [-W + 0.4, H + 1.75, D * 0.3], [W - 0.4, H + 1.75, D * 0.45]);
    if (r.chance(0.6)) for (let k = 0; k < 4; k++) pot(d, r, r.range(-W + 0.6, W - 0.6), H, D - 0.5, 1.2);
  }
  if (r.chance(0.35)) { const x = r.sign() * (W - 0.4), n = Math.round(95 * h.floors); for (let k = 0; k < n; k++) { const y = r() ** 1.4 * H * 0.95; leaves(d, r, x + r.range(-0.9, 0.9) * (1 - y / H / 2), y, D + 0.1, 0.22, 0.22, 0.09, 9, r.chance(0.12)); } }
  b.pop(); d.pop();
}
export function line(d, r, A, B) {
  const n = 9, sag = 0.25, at = (t) => [A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t - Math.sin(t * Math.PI) * sag, A[2] + (B[2] - A[2]) * t]; d.color('#d9d2c4').kind(KIND.plain).tube(Array.from({ length: n }, (_, i) => at(i / (n - 1))), 0.012, 3);
  const L = Math.hypot(B[0] - A[0], B[2] - A[2]), ux = (B[0] - A[0]) / L, uz = (B[2] - A[2]) / L;
  for (let s = 0.5; s < L - 1;) { const w = r.range(0.4, 1.1), h = r.range(0.5, 1.1), p = at((s + w / 2) / L), rows = 3; d.color(r.pick(CLOTH)); for (let k = 0; k < rows; k++) { const y0 = p[1] - (h * (k + 1)) / rows, y1 = p[1] - (h * k) / rows, X0 = p[0] - (ux * w) / 2, X1 = p[0] + (ux * w) / 2, Z0 = p[2] - (uz * w) / 2, Z1 = p[2] + (uz * w) / 2;
    const i = d.n; d.kind(KIND.cloth, 0.5).quad([X0, y0, Z0], [X1, y0, Z1], [X1, y1, Z1], [X0, y1, Z0]); for (const q of [0, 1]) d.aux[(i + q) * 4 + 2] = (k + 1) / rows; for (const q of [2, 3]) d.aux[(i + q) * 4 + 2] = k / rows; } s += w + r.range(0.12, 0.5); }
}
function church(b, d, r, h, o) {
  const W = h.w / 2, D = h.d / 2, H = 10; b.color(o.wall).kind(KIND.stone, 0.3).box(h.w, H + h.drop, h.d, 0, -h.drop, 0); b.color('#a4573a').kind(KIND.tile, 0.4).quad([W + 0.4, H, D + 0.3], [W + 0.4, H, -D - 0.3], [0, H + 5, -D - 0.3], [0, H + 5, D + 0.3]).quad([-W - 0.4, H, -D - 0.3], [-W - 0.4, H, D + 0.3], [0, H + 5, D + 0.3], [0, H + 5, -D - 0.3]);
  b.color(o.wall).kind(KIND.stone, 0.3).quad([-W, H, D], [W, H, D], [0, H + 4.9, D], [0, H + 4.9, D], -W, H).quad([W, H, -D], [-W, H, -D], [0, H + 4.9, -D], [0, H + 4.9, -D], -W, H);
  b.color('#e4dac6').kind(KIND.plain).lathe([[1.75, 0], [1.75, 0.18]], 28, 0, 9.2, D + 0.02); // a round window lying on the front
  b.push(0, 9.2, D + 0.02, 0, Math.PI / 2).color('#d9ccb0').kind(KIND.plain).lathe([[1.85, 0], [1.85, 0.2], [1.45, 0.24], [1.4, 0.05]], 28).color('#26303a').kind(KIND.glass, 0.95, 1).lathe([[1.42, 0.06], [0.001, 0.07]], 28).pop();
  b.color('#d9ccb0').kind(KIND.plain).box(4.2, 0.5, 0.5, 0, 5, D + 0.1).box(0.6, 5, 0.5, -1.8, 0, D + 0.1).box(0.6, 5, 0.5, 1.8, 0, D + 0.1); b.color('#5a3b26').kind(KIND.wood).box(3, 5, 0.12, 0, 0, D + 0.05);
  for (const q of [-1, 1]) for (let k = 0; k < 4; k++) { b.color('#26303a').kind(KIND.glass, 0.9, 1).push(q * (W + 0.02), 3.5, -D + 3.2 + k * 4.6, (q * Math.PI) / 2).quad([-0.55, 0, 0], [0.55, 0, 0], [0.55, 4, 0], [-0.55, 4, 0]).pop(); b.color(o.wall, 0.95).kind(KIND.stone, 0.3).box(0.9, 8, 0.9, q * (W + 0.45), 0, -D + 1 + k * 4.6); }
  b.push(-W - 1.4, 0, D - 3); const T = 27, t = 2.6; b.color(o.wall).kind(KIND.stone, 0.6).box(t * 2, T - 7 + h.drop, t * 2, 0, -h.drop, 0); // the tower everyone steers by
  for (const y of [8, 15, T - 7]) b.color('#d9ccb0').kind(KIND.plain).box(t * 2 + 0.5, 0.4, t * 2 + 0.5, 0, y, 0, '');
  for (const [X, Z] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) b.color(o.wall).kind(KIND.stone, 0.6).box(1.3, 4.6, 1.3, X * (t - 0.65), T - 6.6, Z * (t - 0.65)); b.color('#d9ccb0').kind(KIND.plain).box(t * 2 + 0.6, 0.6, t * 2 + 0.6, 0, T - 2, 0, '');
  b.color('#7a5a2c').kind(KIND.metal).lathe([[1, 0], [0.95, 0.2], [0.65, 0.8], [0.5, 1.4], [0.1, 1.6]], 16, 0, T - 5, 0); b.color('#a4573a').kind(KIND.tile, 0.2); for (let k = 0; k < 4; k++) b.push(0, 0, 0, (k * Math.PI) / 2).quad([-t - 0.3, T - 1.4, t + 0.3], [t + 0.3, T - 1.4, t + 0.3], [0, T + 5, 0], [0, T + 5, 0]).pop();
  b.color('#b08a3c').kind(KIND.metal).box(0.12, 2, 0.12, 0, T + 4.8, 0).box(0.9, 0.12, 0.12, 0, T + 6, 0); for (let k = 0; k < 4; k++) b.push(0, 17.6, 0, (k * Math.PI) / 2).push(0, 0, t + 0.02, 0, Math.PI / 2).color('#efe6d2').kind(KIND.lamp, 0.35).lathe([[1.4, 0.05], [0.001, 0.06]], 28).color('#d9ccb0').kind(KIND.plain).lathe([[1.6, 0], [1.6, 0.16], [1.38, 0.16], [1.36, 0.05]], 28).pop().color('#231f1c').box(0.09, 1.05, 0.05, 0, -0.1, t + 0.11).push(0, 0, 0, 0, 0, -1.05).box(0.12, 0.75, 0.05, 0, -0.1, t + 0.11).pop().pop(); b.pop();
}
