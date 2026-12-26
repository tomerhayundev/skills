// Everything around the glass, as one function of "where from, which way": a garden far behind, low afternoon sun, a wooden table with the glass's shadow.
import * as THREE from 'three/webgpu';
import { Fn, asin, reflect, vec2, vec3, float, mix, smoothstep, length, dot, normalize, max, min, abs, pow, exp, select, step, atan, floor, fract, sin, texture } from 'three/tsl';
import { noiseSheet } from '@kit/material.js';

const sheet = (p) => texture(noiseSheet(), p).level(0);
const dir = (x, y, z) => { const c = new THREE.Vector3(x, y, z).normalize(); return vec3(c.x, c.y, c.z); };
const TURN = 0.505, LIFT = 0.068;
const lobe = (d, x, y, z, k) => pow(max(dot(d, dir(x, y, z)), 0), k);

// a scanned table top and a photographed garden (CC0, see assets/SOURCE.md). Loaded before the first picture; the garden was put out of focus by scripts/soften.py
const load = async (url, colour) => {
  const t = await new THREE.TextureLoader().loadAsync(url.href);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (colour) t.colorSpace = THREE.SRGBColorSpace; return t;
};
const [woodMap, woodNormal, gardenMap] = await Promise.all([load(new URL('./assets/wood.webp', import.meta.url), true), load(new URL('./assets/wood_nor.webp', import.meta.url)), load(new URL('./assets/garden.webp', import.meta.url), true)]);
gardenMap.wrapT = THREE.ClampToEdgeWrapping;

const photo = Fn(([d, soft]) => { // the garden, turned so that its sun stands behind the glass, and lifted: the camera looks a little down and would see bare ground
  const u = float(TURN).sub(atan(d.x, d.z.negate()).div(Math.PI)), v = asin(d.y.clamp(-1, 1)).div(Math.PI).add(LIFT).mul(1.7).add(0.5); // twice round and mirrored: a long lens shows so little of it that nothing could be made out, and the sun belongs on the left
  const x = texture(gardenMap, vec2(u, v.clamp(0.01, 0.99))).level(soft).rgb;
  return x.mul(2).div(x.oneMinus().max(0.05));
}).setLayout({ name: 'photo', type: 'vec3', inputs: [{ name: 'd', type: 'vec3' }, { name: 'soft', type: 'float' }] });

function garden(d) {
  let c = photo(d, float(0)).mul(vec3(0.92, 0.86, 0.6));
  // the low sun behind, a little to the left: what makes the tea glow
  c = c.add(vec3(1.1, 0.72, 0.27).mul(lobe(d, -0.12, -0.2, -1, 90))).add(vec3(0.16, 0.12, 0.05).mul(lobe(d, -0.3, 0.05, -1, 14)));
  // dark to the sides: it draws the edges of the glass
  c = c.mul(smoothstep(0.55, 0.85, abs(d.x)).mul(smoothstep(0.3, -0.3, d.z)).mul(0.7).oneMinus());
  return c;
}

function panes(d) {
  const pane = (x, y, z, w, t, soft) => {
    const c = new THREE.Vector3(x, y, z).normalize(), r = new THREE.Vector3(0, 1, 0).cross(c).normalize(), k = c.clone().cross(r), f = dot(d, vec3(c.x, c.y, c.z));
    const q = max(abs(dot(d, vec3(r.x, r.y, r.z)).div(max(f, 1e-3))).sub(w), abs(dot(d, vec3(k.x, k.y, k.z)).div(max(f, 1e-3))).sub(t));
    return smoothstep(soft, -soft, q).mul(step(0, f));
  };
  // a tall window of light on the front left, a thin strip on the right: behind the one who looks
  return vec3(2.6, 2.5, 2.3).mul(pane(-0.85, 0.22, 0.6, 0.14, 0.55, 0.03)).add(vec3(1.5, 1.55, 1.7).mul(pane(1, 0.2, 0.35, 0.035, 0.6, 0.02)));
}

function table(p, far, d) {
  const r = length(p);
  // the boards run away from the eye, a little askew; what lies far behind the glass is out of focus
  const q = vec2(p.x.mul(0.96).sub(p.y.mul(0.28)), p.x.mul(0.28).add(p.y.mul(0.96))).div(95).add(vec2(0.31, 0.12)), soft = smoothstep(56, 100, far).mul(5.5);
  const scan = texture(woodMap, q).level(soft).rgb, wood = pow(scan, vec3(0.82)).mul(vec3(1.75, 2.15, 2.0)).toVar();
  const bump = texture(woodNormal, q).level(soft).rg.sub(0.5);
  // sunlight from back left, with the soft shade of leaves in it
  const dapple = smoothstep(0.35, 0.68, sheet(p.mul(0.018).add(0.2)).a);
  let c = wood.mul(mix(vec3(0.5, 0.49, 0.5), vec3(1.2, 1.02, 0.82), dapple));
  // the sun lies on the wood just behind the glass: the glass looks through at it, and the tea glows instead of going brown
  const sunned = smoothstep(19, 3, length(p.sub(vec2(-2, -17)).mul(vec2(1, 0.55))));
  c = c.mul(0.8).mul(sunned.mul(1.25).add(1)).add(vec3(0.42, 0.26, 0.08).mul(sunned));
  // the glass: its shadow falls towards the eye and to the right, with the tea's own light in the middle of it
  const away = normalize(vec2(0.5, 0.87)), a = dot(p, away), s = dot(p, vec2(away.y, away.x.negate()));
  const body = smoothstep(4.6, 2.4, abs(s)).mul(smoothstep(1.5, 4.5, a)).mul(smoothstep(19, 6, a));
  c = c.mul(body.mul(0.55).oneMinus());
  const wob = sheet(p.mul(0.06)).r.sub(0.5);
  const caustic = smoothstep(2.6, 0.2, abs(s.add(wob.mul(2.5)))).mul(smoothstep(2.6, 5.5, a)).mul(smoothstep(14, 6, a));
  c = c.add(vec3(1.15, 0.46, 0.05).mul(caustic.mul(0.6))).add(vec3(1.3, 0.8, 0.25).mul(pow(smoothstep(0.9, 0.0, abs(length(p.sub(away.mul(4.6))).sub(1.4).add(wob.mul(2)))), 3).mul(0.3)));
  // varnish: the garden lies in it, broken by the grain, stronger the flatter one looks
  const n = normalize(vec3(bump.x.mul(0.5), 1, bump.y.mul(-0.5))), up = reflect(d, n), sheen = pow(d.y.negate().clamp(0, 1).oneMinus(), 5).mul(0.9).add(0.045);
  c = c.add(photo(normalize(vec3(up.x, abs(up.y), up.z)), float(3.5)).mul(vec3(1, 0.86, 0.66)).mul(sheen).mul(body.mul(0.7).oneMinus()).mul(0.4));
  // wet ring and contact line under the foot
  const ring = smoothstep(0.55, 0.05, abs(r.sub(3.55).add(wob.mul(1.3))));
  const pool = smoothstep(4.6, 3.3, r.add(wob.mul(4)));
  c = c.mul(pool.mul(0.22).oneMinus()).add(vec3(0.5, 0.36, 0.18).mul(ring.mul(0.28)));
  // a dark line where the foot stands. Under the glass it is not dark: light comes down through the tea. Dark there came back up through the wall as black spikes
  c = c.mul(smoothstep(0.6, 0.0, abs(r.sub(3.0))).mul(0.55).oneMinus()); c = mix(vec3(0.5, 0.2, 0.035), c, smoothstep(2.3, 2.9, r));
  // a few flat drops beside it
  for (const [x, z, size] of [[5.4, 2.6, 0.42], [6.3, 1.7, 0.18], [-4.9, 3.9, 0.3], [-5.8, -0.6, 0.22], [3.2, 5.6, 0.2], [-2.6, 6.4, 0.13]]) {
    const o = p.sub(vec2(x, z)).div(size), l = length(o), on = smoothstep(1.05, 0.92, l);
    const lit = smoothstep(0.75, 0.1, length(o.sub(vec2(0.22, 0.34)))).mul(0.55), spot = smoothstep(0.24, 0.1, length(o.sub(vec2(-0.3, -0.42))));
    c = mix(c, c.mul(smoothstep(0.5, 1.0, l).mul(-0.3).add(0.85)).add(vec3(0.8, 0.6, 0.3).mul(lit)).add(vec3(2.2, 2.1, 1.9).mul(spot)), on);
    c = c.mul(smoothstep(1.5, 0.95, length(o.sub(vec2(0.12, 0.2)))).mul(on.oneMinus()).mul(0.3).oneMinus());
  }
  return c;
}

export function around(o, d) {
  const behind = garden(d);
  const t = max(o.y, 0).div(min(d.y, -1e-3)).negate(), p = o.xz.add(d.xz.mul(t));
  // the table's far edge is out of focus
  const wood = table(p, t, d);
  const on = smoothstep(-46, -26, p.y).mul(step(d.y, -1e-3)).mul(step(-0.5, o.y)); // light that leaves through the foot starts a hair under the table: still the table
  return mix(behind, wood, on).add(panes(d));
}
