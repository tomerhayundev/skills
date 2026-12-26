import * as THREE from 'three/webgpu';
import { uniform, color as tint, vec3, vec2, positionLocal, positionGeometry, normalGeometry, texture, mix, smoothstep, attribute, normalView, sin, float, dot, vec4, modelWorldMatrix, step } from 'three/tsl';
import { earFolds, limb, egg, ball, cut, melt, skin, weigh, ToonMaterial, faceLight, outline, ink, packed, past, hem, ribbon, Builder, handShape, handLines, handInk, GRIPS } from '@kit/index.js';
import { faceShade } from './face.js';
import { visage, hairShape } from './head.js';
import { wearModel } from './model.js';
import { makeBones, CHIN, D, S, E, W, R } from './bones.js';

const v = (a) => new THREE.Vector3(...a);
export const COLORS = { skin: '#f3c39d', top: '#3a3f7a', trousers: '#59668f', belt: '#c8352e', boots: '#2b2540', band: '#c8352e', hair: '#dcdcf2', scarf: '#d63a2c', trim: '#e9dcc4' };
// skin in shade stays warm: grey or violet skin reads as dirt
const WARM = [2.35, 1.75, 0.72];

// what was carved once is kept: a sheet of nine heads carves one body, not nine
const kept = [];
// donor: a finished model (kit: Donor) whose face he wears instead of the one built here
export function makeBody(calm, donor = null) {
  let turnOf = 0; const once = (make) => (kept[turnOf] ??= make(), kept[turnOf++]); const own = makeBones(), rig = own.rig, group = new THREE.Group(); group.add(rig.root); rig.bind(); const seg = (n, a, b) => ({ index: rig.index(n), a, b });
  const bones = { torso: [seg('hips', [0, 0.9, 0], [0, 1, 0]), seg('spine', [0, 1.07, 0], [0, 1.17, 0]), seg('chest', [0, 1.24, 0], [0, 1.38, 0])], arms: [], legs: [] };
  for (const [q, f] of [['L', (a) => a], ['R', R]]) { bones.arms.push(seg(`arm${q}`, f(S), f(E)), seg(`fore${q}`, f(E), f(W))); bones.legs.push(seg(`thigh${q}`, f([0.092, 0.88, 0]), f([0.1, 0.49, 0])), seg(`shin${q}`, f([0.1, 0.49, 0]), f([0.1, 0.1, 0])), seg(`foot${q}`, f([0.1, 0.06, 0]), f([0.105, 0.04, 0.14]))); }
  const parts = [], both = (fn) => [...fn((a) => a), ...fn(R)];
  const wear = (shape, lo, hi, cell, color, on, width = 2) => { const g = once(() => weigh(skin(melt(shape), lo, hi, cell), on)), m = new THREE.SkinnedMesh(g, new ToonMaterial({ color, shade: color === COLORS.skin ? WARM : null })); group.add(m); m.bind(rig.skeleton, new THREE.Matrix4()); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; outline(m, { width }); parts.push(m); return m; };

  // bare parts. An arm is not a tube: shoulder cap, biceps in front, triceps behind, a narrow elbow, the forearm full below it and thin at the wrist
  const along = (t, z = 0, side = 0) => [S[0] + (E[0] - S[0]) * t - D[1] * side, S[1] + (E[1] - S[1]) * t + D[0] * side, -0.01 + z], fore = (t, z = 0, side = 0) => [E[0] + (W[0] - E[0]) * t - D[1] * side, E[1] + (W[1] - E[1]) * t + D[0] * side, -0.01 + 0.01 * t + z];
  wear([limb([0, 1.36, -0.02], [0, 1.53, -0.012], 0.06, 0.05), ...both((f) => [limb(f([0.014, 1.478, -0.034]), f([0.135, 1.4, -0.022]), 0.026, 0.044, 0.035), egg(f([0.062, 1.325, 0.058]), [0.074, 0.056, 0.045], 0.03), limb(f([0.02, 1.405, 0.06]), f([0.13, 1.425, 0.012]), 0.012, 0.013, 0.02), limb(f([0.017, 1.41, 0.056]), f([0.052, 1.545, -0.012]), 0.011, 0.014, 0.018)]), ...both((f) => [limb(f(along(0)), f(along(1)), 0.044, 0.031, 0.016), limb(f(along(0.02, 0, 0.012)), f(along(0.35, 0, 0.004)), 0.07, 0.04, 0.03), limb(f(along(0.36, 0.027)), f(along(0.68, 0.023)), 0.044, 0.035, 0.016), limb(f(along(0.25, -0.028)), f(along(0.6, -0.022)), 0.044, 0.031, 0.016), limb(f(fore(0.02)), f(fore(1)), 0.031, 0.0225, 0.016), limb(f(fore(0.14, 0.006, 0.016)), f(fore(0.42, 0.002, 0.007)), 0.041, 0.027, 0.018), limb(f(fore(0.12, 0.002, -0.014)), f(fore(0.4, 0, -0.007)), 0.038, 0.026, 0.018)])], [-0.56, 0.94, -0.13], [0.56, 1.57, 0.13], 0.0098, COLORS.skin, [...bones.torso, ...bones.arms]).material.colorNode = mix(tint(COLORS.skin), tint(COLORS.skin).mul(vec3(0.58, 0.44, 0.43)), step(1.452, positionGeometry.y.sub(positionGeometry.x.abs().mul(0.35))));
  // the jacket: wide shoulders, a chest, a narrow waist, short sleeves that end well above the elbow so that a bent arm never comes through; pulled cloth folds towards the belt and the armpit
  const jacket = [egg([0, 1.3, 0], [0.18, 0.155, 0.116]), egg([0, 1.12, -0.002], [0.132, 0.17, 0.1], 0.07), egg([0, 0.965, 0], [0.16, 0.095, 0.122], 0.06), ...both((f) => [limb(f([0.075, 1.4, -0.016]), f([0.168, 1.385, -0.01]), 0.058, 0.066, 0.05), limb(f([S[0] - 0.012, S[1] - 0.004, S[2]]), f(along(0.2)), 0.082, 0.083, 0.03), limb(f(S), f(along(0.6)), 0.078, 0.083, 0.03), egg(f([0.076, 1.312, 0.072]), [0.082, 0.062, 0.05], 0.035), cut(past(f(along(0.54)), f([D[0], D[1], 0]), 0.14, 0.01)),
    cut(limb(f([0.15, 1.225, 0.075]), f([0.075, 1.17, 0.108]), 0.011, 0.004, 0.012)), cut(limb(f([0.145, 1.16, 0.055]), f([0.05, 1.075, 0.108]), 0.012, 0.004, 0.012)), cut(limb(f([0.15, 1.17, -0.05]), f([0.04, 1.07, -0.105]), 0.012, 0.004, 0.012)), cut(limb(f([0.135, 1.395, 0.062]), f([0.17, 1.31, 0.075]), 0.009, 0.004, 0.012))]), cut(limb([0, 1.42, -0.018], [0, 1.6, -0.005], 0.056, 0.09, 0.012)), cut(limb([0, 1.2, 0.17], [0, 1.45, 0.06], 0.012, 0.078, 0.012))], cloth = melt(jacket), breast = melt([limb([0, 1.36, -0.02], [0, 1.53, -0.012], 0.06, 0.05), ...both((f) => [egg(f([0.062, 1.325, 0.058]), [0.074, 0.056, 0.045], 0.03), limb(f([0.02, 1.405, 0.06]), f([0.13, 1.425, 0.012]), 0.012, 0.013, 0.02)])]), body0 = (x, y, z) => Math.min(cloth(x, y, z), breast(x, y, z));
  wear(jacket, [-0.35, 0.86, -0.17], [0.35, 1.5, 0.17], 0.0105, COLORS.top, [...bones.torso, bones.arms[0], bones.arms[2]]).material.colorNode = folds(COLORS.top, '#262a5a', 0, [[0.165, 1.335, 0.075, 1.285, 0.011, 1], [0.16, 1.3, 0.085, 1.235, 0.01, 1], [0.14, 1.045, 0.035, 1.1, 0.011, 1], [0.135, 1.09, 0.05, 1.16, 0.01, 1], [0.13, 1.14, 0.075, 1.2, 0.008, 1], [0.17, 1.33, 0.06, 1.3, 0.012, -1], [0.15, 1.27, 0.05, 1.21, 0.011, -1], [0.14, 1.05, 0.03, 1.12, 0.012, -1]]);
  // edges are strips laid on the cloth, not cuts in it: a grid of cells cannot hold a sharp edge, a strip can
  const piece = (make, color, on, width = 1.6) => { const g = once(() => weigh(make(), on)), m = new THREE.SkinnedMesh(g, new ToonMaterial({ color })); group.add(m); m.bind(rig.skeleton, new THREE.Matrix4()); m.castShadow = true; m.frustumCulled = false; outline(m, { width }); parts.push(m); return m; };
  const onCloth = (x, y) => { let z = 0.19, d; for (let i = 0; i < 400 && z > -0.05 && (d = body0(x, y, z)) > 0.0004; i++) z -= Math.max(0.0004, d * 0.8); return d > 0.004 ? last : (last = z); }; let last = 0.06;
  const band = (q, y1, h, w = 0.0165, n = 34) => { const g = new THREE.BufferGeometry(), pos = [], idx = [], a = [q * 0.096, 1.45], b = [-q * 0.034, y1], L = Math.hypot(b[0] - a[0], b[1] - a[1]), nx = -(b[1] - a[1]) / L, ny = (b[0] - a[0]) / L, row = [[-1, -0.006], [-1, h], [-0.4, h], [0.4, h], [1, h], [1, -0.006]]; const spot = (t, s) => [a[0] + (b[0] - a[0]) * t + nx * s * w, a[1] + (b[1] - a[1]) * t + ny * s * w], Z = row.map(([s]) => Array.from({ length: n + 1 }, (_, i) => Math.max(...[[0, -0.7], [0, 0], [0, 0.7], [-0.03, 0], [0.03, 0]].map(([a2, b2]) => onCloth(...spot(i / n + a2, s + b2)))))); for (let r = 0; r < 300; r++) for (const c of Z) for (let i = 1; i < n; i++) c[i] = Math.max(c[i], (c[i - 1] + c[i + 1]) / 2 - 0.00012); /* cloth bridges a step, it does not follow it */ for (let i = 0; i <= n; i++) { const t = i / n, x = a[0] + (b[0] - a[0]) * t, y = a[1] + (b[1] - a[1]) * t; row.forEach(([s, up], k) => pos.push(x + nx * s * w, y + ny * s * w, Z[k][i] + up)); } const c = row.length; for (let i = 0; i < n; i++) for (let k = 0; k < c - 1; k++) { const A = i * c + k, B = A + c; nx > 0 ? idx.push(A, B, A + 1, A + 1, B, B + 1) : idx.push(A, A + 1, B, A + 1, B + 1, B); } g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g; };
  piece(() => band(-1, 1.03, 0.005), COLORS.trim, bones.torso); piece(() => band(1, 1.03, 0.0095), COLORS.trim, bones.torso);
  for (const [k, f] of [[0, (a) => a], [2, R]]) piece(() => hem(f(along(0.515)), f([D[0], D[1], 0]), 0.0835, 0.0865, 0.021), COLORS.trim, [bones.torso[2], bones.arms[k]]);
  // each leg is its own piece: melted together, two trouser legs become a skirt
  for (const [k, f] of [[0, (a) => a], [1, R]]) { const m = k ? -1 : 1, lo = [m > 0 ? -0.03 : -0.24, 0.14, -0.16], hi = [m > 0 ? 0.24 : 0.03, 1.05, 0.16]; wear([egg(f([0.062, 0.945, 0]), [0.098, 0.1, 0.118]), limb(f([0.088, 0.87, 0]), f([0.106, 0.52, 0.008]), 0.092, 0.07, 0.05), limb(f([0.106, 0.52, 0.006]), f([0.106, 0.31, -0.012]), 0.07, 0.088, 0.04), limb(f([0.106, 0.31, -0.012]), f([0.102, 0.225, -0.01]), 0.086, 0.058, 0.03)], lo, hi, 0.0125, COLORS.trousers, [bones.torso[0], bones.legs[k * 3], bones.legs[k * 3 + 1]]).material.colorNode = folds(COLORS.trousers, '#3d4672', m, [
    [0.03, 0.93, 0.15, 0.85, 0.013, 1], [0.028, 0.9, 0.13, 0.76, 0.012, 1], [0.17, 0.55, 0.06, 0.505, 0.013, 1], [0.045, 0.56, 0.15, 0.49, 0.01, 1], [0.18, 0.46, 0.08, 0.4, 0.011, 1], [0.03, 0.31, 0.13, 0.272, 0.011, 1], [0.185, 0.29, 0.08, 0.252, 0.01, 1],
    [0.02, 0.9, 0.15, 0.82, 0.014, -1], [0.17, 0.52, 0.05, 0.5, 0.012, -1], [0.035, 0.48, 0.15, 0.455, 0.01, -1], [0.18, 0.3, 0.06, 0.262, 0.011, -1]]); }
  wear(both((f) => [limb(f([0.1, 0.27, -0.01]), f([0.1, 0.1, -0.012]), 0.058, 0.05), limb(f([0.1, 0.05, -0.035]), f([0.104, 0.05, 0.07]), 0.044, 0.046, 0.035), limb(f([0.104, 0.045, 0.07]), f([0.112, 0.034, 0.15]), 0.046, 0.032, 0.03), cut(egg(f([0.1, -0.5, 0]), [2, 0.505, 2], 0.004)), cut(limb(f([0.1, 0.34, -0.01]), f([0.1, 0.38, -0.01]), 0.09, 0.09, 0.006))]), [-0.19, -0.01, -0.11], [0.19, 0.3, 0.2], 0.01, COLORS.boots, bones.legs);
  for (const [k, f] of [[1, (a) => a], [4, R]]) piece(() => hem(f([0.1, 0.258, -0.01]), [0, 1, 0], 0.058, 0.061, 0.03), COLORS.trim, [bones.legs[k]]);
  wear([egg([0, 1.02, 0], [0.156, 0.04, 0.12]), egg([-0.05, 1.018, 0.115], [0.034, 0.03, 0.025], 0.01)], [-0.18, 0.96, -0.14], [0.18, 1.08, 0.16], 0.0095, COLORS.belt, [bones.torso[0], bones.torso[1]]);
  wear(both((f) => [limb(f([E[0] + 0.12 * D[0], E[1] + 0.12 * D[1], -0.004]), f([W[0] - 0.012, W[1] + 0.014, 0]), 0.054, 0.036), limb(f(fore(0.24, 0.002, 0.006)), f(fore(0.44, 0.002, 0.004)), 0.0555, 0.0425, 0.05), cut(past(f(fore(0.17)), f([-D[0], -D[1], 0]), 0.09, 0.006))]), [-0.55, 0.9, -0.08], [0.55, 1.24, 0.08], 0.009, COLORS.band, [bones.arms[1], bones.arms[3]]);

  // things that only turn with one bone hang on that bone
  const hang = (bone, g, mat, width = 2) => { const m = new THREE.Mesh(g, mat); m.position.copy(rig.rest[bone]).negate(); m.castShadow = true; m.receiveShadow = false; m.frustumCulled = false; rig.bone[bone].add(m); if (width) outline(m, { width }); return m; };
  const worn = donor && wearModel(donor, rig, { WARM, COLORS });
  // the face: a skin with real openings, the kit's Visage, moved by the marks of the rig. What is painted on it is only shade
  const look = visage(rig.face), hm = new ToonMaterial({ color: COLORS.skin, shade: WARM, lamp: 0.2 }), P = positionGeometry, F = positionGeometry, fuv = vec2(F.x.div(0.24).add(0.5), F.y.add(0.016).div(0.24));
  const side = dot(modelWorldMatrix.mul(vec4(1, 0, 0, 0)).xyz.normalize(), ink.light), sh = texture(faceShade(), fuv.clamp(0.004, 0.996)).rgb, ahead = smoothstep(0.0, 0.2, normalGeometry.z), dark = smoothstep(0.45, 0.55, sh.b).mul(ahead), nose = smoothstep(0.45, 0.55, mix(sh.g, sh.r, smoothstep(-0.12, 0.12, side))).mul(ahead);
  hm.litNode = faceLight(normalGeometry); hm.colorNode = tint(COLORS.skin).mul(mix(vec3(1), vec3(0.88, 0.69, 0.64), nose.max(dark)));
  const put = (m) => { m.position.set(...CHIN).sub(rig.rest.head); m.frustumCulled = false; rig.bone.head.add(m); return m; }, head = new THREE.Mesh(look.skin, hm); if (!worn) { put(head); head.castShadow = true; outline(head, { width: 2, by: attribute('fine', 'float'), back: 0.012 }); for (const m of [...look.group.children]) put(m); }
  // ears: a shell with a hollow, leaning back
  const both2 = [1, -1].flatMap((q) => [egg([q * 0.0765, 1.612, -0.034], [0.008, 0.024, 0.0145], 0.006), limb([q * 0.0745, 1.598, -0.027], [q * 0.0745, 1.586, -0.022], 0.007, 0.0055, 0.008), cut(egg([q * 0.0855, 1.614, -0.03], [0.0075, 0.016, 0.009], 0.003))]); hang('head', skin(melt(both2), [-0.095, 1.565, -0.062], [0.095, 1.65, 0.0], 0.0035), new ToonMaterial({ color: COLORS.skin, shade: WARM }), 1.6);
  for (const q of [1, -1]) hang('head', earFolds(melt(both2), q, [1.609, -0.031], 0.046), new ToonMaterial({ color: '#b2604c', rim: 0, lit: float(1), lamp: 0 }), 0);

  const sway = uniform(new THREE.Vector3()), hairM = new ToonMaterial({ color: COLORS.hair, side: THREE.DoubleSide }), hp = packed(), tip = hp.a; hairM.positionNode = positionLocal.add(sway.mul(tip));
  hairM.colorNode = mix(tint(COLORS.hair), tint('#b3aedb'), smoothstep(0.6, 0.64, hp.b).mul(smoothstep(0.05, 0.3, hp.c)).mul(0.9)); { const ring = P.y.sub(1.7).div(0.012).add(sin(P.x.mul(90)).mul(0.25)).add(hp.b.sub(0.5).abs().mul(3)); hairM.colorNode = mix(hairM.colorNode, vec3(1.25), smoothstep(1, 0.85, ring.abs().mul(1.5)).mul(smoothstep(-0.02, 0.03, normalGeometry.z)).mul(smoothstep(0.2, 0.24, sin(P.x.mul(74).add(0.9)))).mul(smoothstep(0.066, 0.06, P.x.abs())).mul(0.8)); }
  const locks = hang('head', hairShape(worn?.skull), hairM, 0), hl = outline(locks, { width: 1.7, by: hp.c.mul(0.75).oneMinus() }); hl.material.positionNode = hl.material.positionNode.add(sway.mul(tip));

  // two hands each side, open and closed; the pose says which one is drawn
  const handLine = new ToonMaterial({ side: THREE.DoubleSide, rim: 0, lit: float(1), lamp: 0.4 }); handLine.colorNode = attribute('color', 'vec3');
  const hands = {}; for (const [q, m] of [['L', 1], ['R', -1]]) { const d = v([D[0] * m, D[1], 0]), n = v([D[1] * m, -D[0], 0]).normalize(), x = v([0, 0, 0]).crossVectors(d, n), put = new THREE.Matrix4().makeBasis(x, d, n).scale(v([1.22, 1.18, 1.22])).setPosition(m * W[0], W[1], W[2]);
    const hm2 = new ToonMaterial({ color: COLORS.skin, shade: WARM, lamp: 0.4 }); hm2.colorNode = handInk(COLORS.skin, '#7c4043');
    hands[q] = [GRIPS.fist, GRIPS.open, GRIPS.claw].map((s) => { const g = handShape(s, -m); g.applyMatrix4(put); const mesh = hang(`hand${q}`, g, hm2, 1.7), l = new THREE.Mesh(handLines(s, -m).applyMatrix4(put), handLine); l.frustumCulled = false; l.name = 'lines'; mesh.add(l); return mesh; }); }

  // the scarf: two turns round the neck, lower in front, with gathered folds
  const wrap = (rx, rz, y, drop, thick, turn) => new Builder(4096).color('#fff').tube(Array.from({ length: 73 }, (_, i) => { const a = 3.1416 + (i / 72) * 6.4; return [Math.sin(a) * rx, y - drop * Math.cos(a + turn) + 0.004 * Math.sin(a * 5), -0.014 + Math.cos(a) * rz]; }), (t) => thick * (1 + 0.13 * Math.sin(t * 44 + turn * 5) + 0.07 * Math.sin(t * 81)), 14).build();
  hang('chest', wrap(0.072, 0.074, 1.484, 0.014, 0.027, 0.3), new ToonMaterial({ color: COLORS.scarf }), 1.8); hang('chest', wrap(0.09, 0.09, 1.452, 0.03, 0.029, -0.25), new ToonMaterial({ color: COLORS.scarf }), 1.8);
  const world = new THREE.Group(), ribbons = [['chest', [0.035, 1.43, -0.105], 24, 0.044, 0.05, COLORS.scarf], ['chest', [-0.03, 1.42, -0.105], 19, 0.044, 0.04, COLORS.scarf], ['hips', [-0.06, 1.01, 0.135], 9, 0.04, 0.024, COLORS.belt], ['hips', [-0.04, 1.01, 0.135], 11, 0.04, 0.024, COLORS.belt]].map(([bone, at, n, step, wide, color], i) => ribbon(world, rig.bone[bone], v(at).sub(rig.rest[bone]), { n, step, wide, color, seed: i }));

  // the skin of the head follows the rig, on every frame
  let turn = 0; const wear2 = () => (worn ? worn.face(rig.handles, turn) : look.update(rig.faceLocal, { ...rig.handles, turn }));
  return { worn, group, world, rig, sway, ribbons, parts,
    pose(p) { own.pose(p); for (const q of ['L', 'R']) hands[q].forEach((m, i) => { m.visible = i === Math.round(p.grip); }); wear2();
    },
    // once the camera stands: the far eye goes with the side it is seen from
    see(camera) { group.updateWorldMatrix(true, true); turn = look.facing(camera, rig.bone.head); wear2(); }, turned(deg) { turn = deg; wear2(); },
    face(p) { own.face(p); wear2(); } };
}

// a wedge of shade from (x0, y0), w wide, running out to a point at (x1, y1); face: 1 front, -1 back. m: 1 or -1 for one side, 0 for both
function folds(base, dark, m, list) {
  const P = positionGeometry, x = m ? P.x.mul(m) : P.x.abs(); let k = float(0);
  for (const [x0, y0, x1, y1, w, face] of list) { const dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy), ax = x.sub(x0), ay = P.y.sub(y0), t = ax.mul(dx / L).add(ay.mul(dy / L)).div(L), d = ax.mul(-dy / L).add(ay.mul(dx / L)).sub(t.mul(t.oneMinus()).mul(L * 0.22)).abs(); k = k.max(smoothstep(0.0012, 0, d.sub(t.oneMinus().mul(w))).mul(step(-0.12, t)).mul(step(t, 1)).mul(smoothstep(0, 0.006, P.z.mul(face)))); }
  return mix(tint(base), tint(dark), k);
}
