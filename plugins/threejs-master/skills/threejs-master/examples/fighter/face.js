import * as THREE from 'three/webgpu';
// The face itself, with its openings and lines, is geometry: see `visage` in head.js. Only the shade on it is drawn.
// planes of shade have corners: straight edges, no curves
const plane = (g, c, d) => { g.fillStyle = c; g.beginPath(); for (let i = 0; i < d.length; i += 2) g.lineTo(d[i], d[i + 1]); g.closePath(); g.fill(); };
// Shade is drawn too, and it turns with the light: red where it falls when the light stands on the character's left, green when on the right, blue always.
export function faceShade(size = 512) {
  const c = document.createElement('canvas'); c.width = c.height = size; const g = c.getContext('2d'), k = size / 240; g.fillStyle = '#000'; g.fillRect(0, 0, size, size); g.globalCompositeOperation = 'lighter'; g.translate(size / 2, size - 16 * k); g.scale(k, -k);
  for (const [q, col] of [[1, '#f00'], [-1, '#0f0']]) { g.save(); g.scale(q, 1);
    // one small wedge from the wing of the nose, on the dark side. The cheek and the jaw belong to the light itself
    plane(g, col, [0, 66, -2, 62, -7, 62.4, -9.4, 65.4, -7, 71, -4.4, 79, 0, 66]); g.restore(); }
  // under the fringe: few and large points, as the locks above them have
  const b = '#00f'; plane(g, b, [-84, 222, -84, 140, -66, 128, -56, 148, -44, 158, -31, 139, -20, 152, -8, 157, 3, 137, 14, 152, 26, 158, 40, 142, 52, 155, 66, 128, 84, 140, 84, 222]);
  plane(g, b, [-8, 33.6, -3, 35, 4, 35, 9, 33.6, 4, 30.6, -4, 30.6, -8, 33.6]);
  const t = new THREE.CanvasTexture(c); t.anisotropy = 8; return t;
}
