import * as THREE from 'three/webgpu';
import { Fn, If, vec2, vec3, vec4, float, uv, positionWorld, positionLocal, normalWorld, normalWorldGeometry, mix, smoothstep, abs, sin, cos, fract, floor, max, min, dot, uniform, texture, time, attribute, instanceIndex, positionGeometry, normalGeometry, cameraPosition, varying, hash, normalize, transformNormalToView, select, normalView, positionViewDirection, luminance, pow } from 'three/tsl';
import { packed, grain, relief, blocks, bend } from '@kit/index.js';
import { KIND } from './house.js';
import { SIZE } from './plan.js';

export const night = uniform(0), wind = uniform(1), sunDir = uniform(new THREE.Vector3(0, 1, 0)), sunTint = uniform(new THREE.Color(1, 1, 1));
const is = (k, v) => k.equal(float(v));

export function townMaterial(field, heightAt, { detail = false, far = 95 } = {}) {
  const m = new THREE.MeshStandardNodeMaterial(), p = packed(), k = p.kind.toVar(), q = uv();
  const lift = positionWorld.y.sub(heightAt(positionWorld.xz)).toVar(); // metres above the street
  const f = field.nodes({ height: lift, power: night });
  const surf = Fn(() => {
    // every read of the sheet happens here, before any branch: a graphics card may not read inside one
    const w = positionWorld, side = w.x.add(w.z).toVar();
    const big = grain(vec2(side, w.y).div(11)).toVar(), mid = grain(q.div(1.9)).toVar(), fine = grain(q.div(0.42)).toVar(), streak = grain(vec2(side.div(1.3), w.y.div(9))).toVar();
    const c = p.color.toVar(), h = float(0).toVar();
    If(is(k, KIND.stone), () => {
      const b = blocks(q, vec2(0.58, 0.29)), joint = smoothstep(0.004, 0.022, b.x.add(mid.r.sub(0.5).mul(0.014)));
      c.mulAssign(mix(0.74, 1.14, b.y).mul(mix(0.82, 1.12, mid.r))); c.assign(mix(c, c.mul(vec3(1.12, 0.94, 0.78)), smoothstep(0.55, 0.85, b.y.mul(7.3).fract()))); c.mulAssign(mix(0.62, 1, joint)); h.assign(joint.mul(0.012).add(mid.g.mul(0.009)).add(b.y.mul(0.006)));
    }).ElseIf(is(k, KIND.plaster), () => {
      c.mulAssign(mix(0.8, 1.12, mid.r).mul(mix(0.95, 1.05, fine.g))); const off = smoothstep(0.7, 0.76, big.a.add(mid.a.sub(0.5).mul(0.3))); // here and there the plaster has come off
      c.assign(mix(c, vec3(0.46, 0.37, 0.26).mul(mix(0.7, 1.2, mid.g)), off)); h.assign(mid.r.mul(0.006).sub(off.mul(0.012)));
    }).ElseIf(is(k, KIND.tile), () => {
      const row = q.y.div(0.34), col = q.x.div(0.21), id = fract(sin(dot(vec2(floor(col), floor(row)), vec2(12.9, 78.2))).mul(43758.5)), wave = abs(fract(col).sub(0.5)).mul(2);
      c.mulAssign(mix(0.66, 1.25, id).mul(mix(0.45, 1, smoothstep(0, 0.2, fract(row)))).mul(mix(1.08, 0.6, wave.mul(wave))).mul(mix(0.75, 1.1, big.r))); h.assign(wave.oneMinus().mul(0.05).add(fract(row).oneMinus().mul(0.02)));
    }).ElseIf(is(k, KIND.wood), () => {
      const slat = fract(q.y.div(0.075)); c.mulAssign(mix(0.72, 1.15, grain(vec2(q.x.mul(2.2), q.y.mul(0.22))).g).mul(mix(1, mix(0.45, 1.08, smoothstep(0, 0.35, slat)), p.b))); h.assign(slat.mul(0.012).mul(p.b));
    }).ElseIf(is(k, KIND.metal), () => { c.mulAssign(mix(0.7, 1.1, mid.g)); }).ElseIf(is(k, KIND.plain), () => { c.mulAssign(mix(0.82, 1.08, mid.r)); });
    // time: rain runs down, the foot of a wall is damp and dusty, walls under eaves are darker
    const wall = smoothstep(0.55, 0.2, abs(normalWorldGeometry.y)).mul(select(k.lessThan(2.5), float(1), float(0)));
    c.mulAssign(mix(1, mix(0.7, 1.03, smoothstep(0.3, 0.62, streak.r)), wall.mul(0.75))); c.mulAssign(mix(1, mix(0.55, 1, smoothstep(0, 1.1, lift.add(mid.r.mul(0.6)))), wall)); c.assign(mix(c, vec3(luminance(c)).mul(vec3(0.95, 1, 0.82)), smoothstep(0.62, 0.85, big.r).mul(wall).mul(0.5)));
    return vec4(c, h);
  })().toVar();
  const glass = is(k, KIND.glass), leaf = is(k, KIND.leaf);
  m.colorNode = select(glass, vec3(0.02, 0.026, 0.03), surf.rgb);
  m.roughnessNode = select(glass, float(0.06), select(is(k, KIND.metal), float(0.42), select(is(k, KIND.wood), float(0.62), float(0.9))));
  m.metalnessNode = select(is(k, KIND.metal), float(0.75), float(0));
  m.normalNode = select(glass, normalize(normalView.add(vec3(grain(positionWorld.xy.add(positionWorld.zz).mul(0.11)).rg.sub(0.5).mul(0.06), 0))), relief(surf.w, float(38)));
  m.aoNode = f.sky;
  // a lit room: curtains at the sides, brighter below the lamp; some rooms stay dark
  const on = smoothstep(0.52, 0.56, p.a.add(p.b.mul(0.25))), room = mix(vec3(1, 0.5, 0.18), vec3(1, 0.68, 0.36), fract(p.a.mul(17))).mul(mix(0.45, 1.25, smoothstep(0, 1.3, uv().y))).mul(mix(0.55, 1, grain(uv().mul(vec2(0.45, 0.06)).add(p.a)).r));
  const lampGlow = vec3(1, 0.62, 0.28);
  m.emissiveNode = f.lamp.mul(surf.rgb).mul(select(glass, float(0.1), float(1))).add(select(glass, room.mul(on).mul(night).mul(1.5), vec3(0))).add(select(is(k, KIND.lamp), mix(surf.rgb.mul(0.1), lampGlow.mul(mix(3.2, 6, p.a.lessThan(0.5).select(0, 1))), night), vec3(0)))
    // cloth and leaves let the sun through from behind
    .add(select(leaf.or(is(k, KIND.cloth)), surf.rgb.mul(sunTint).mul(pow(max(dot(positionViewDirection, transformNormalToView(sunDir).negate()), 0), 2)).mul(0.5), vec3(0)));
  if (detail) {
    m.side = THREE.DoubleSide;
    const sway = p.b.mul(p.b), t = time.mul(1.7).add(positionWorld.x.mul(0.9)).add(positionWorld.z.mul(0.7));
    m.positionNode = positionLocal.add(select(is(attribute('aux', 'vec4').x.mul(16).round(), KIND.cloth), vec3(sin(t).mul(0.13), sin(t.mul(1.7)).mul(0.03), cos(t.mul(0.8)).mul(0.13)).mul(sway).mul(wind), vec3(0)));
    // small things dissolve before they are too small to draw
    const fade = smoothstep(far, far * 0.8, cameraPosition.distance(positionWorld)); m.maskNode = fract(sin(dot(floor(positionWorld.mul(14)), vec3(12.9, 78.2, 37.7))).mul(4375.5)).lessThan(fade);
  }
  return m;
}

export function groundMaterial(field, plan) {
  const t = new THREE.DataTexture(Uint8Array.from(plan.kerb, (d) => Math.max(0, Math.min(255, ((d + 6) / 16) * 255))), plan.kerbCells, plan.kerbCells, THREE.RedFormat);
  t.magFilter = t.minFilter = THREE.LinearFilter; t.needsUpdate = true;
  const m = new THREE.MeshStandardNodeMaterial(), w = positionWorld, f = field.nodes({ height: float(0), power: night });
  const s = Fn(() => {
    const inside = smoothstep(SIZE / 2, SIZE / 2 - 4, max(abs(w.x), abs(w.z))), d = mix(float(10), texture(t, w.xz.div(SIZE).add(0.5)).r.mul(16).sub(6), inside).toVar();
    const big = grain(w.xz.div(57)).toVar(), mid = grain(w.xz.div(7.3)).toVar(), fine = grain(w.xz.div(1.25)).toVar(), cells = grain(w.xz.div(1.75)).b.toVar(), slab = grain(w.xz.div(9.5)).b.toVar();
    const near = smoothstep(70, 25, cameraPosition.distance(w));
    // cobbles: round heads, dark joints, polished where wheels and feet go
    const head = smoothstep(0.92, 0.28, cells), cob = mix(vec3(0.17, 0.14, 0.11), vec3(0.47, 0.4, 0.315), mix(float(0.72), head, near)).mul(mix(0.7, 1.22, mid.r)).mul(mix(0.86, 1.12, fine.g)), track = smoothstep(1.4, 0.2, abs(d.add(1.9)));
    const walk = mix(vec3(0.5, 0.43, 0.33), vec3(0.62, 0.54, 0.42), mid.a).mul(mix(1, mix(0.72, 1.06, smoothstep(1.0, 0.6, slab)), near)).mul(mix(0.88, 1.06, fine.r));
    const grass = mix(vec3(0.12, 0.165, 0.055), vec3(0.3, 0.3, 0.12), smoothstep(0.3, 0.7, mid.r.mul(0.6).add(big.r.mul(0.5)))).mul(mix(0.68, 1.2, fine.r)), soil = vec3(0.4, 0.31, 0.2).mul(mix(0.75, 1.15, fine.g));
    const rock = vec3(0.45, 0.4, 0.33).mul(mix(0.6, 1.1, mid.g)), steep = smoothstep(0.88, 0.76, normalWorldGeometry.y.add(mid.a.sub(0.5).mul(0.12)));
    const wild = mix(mix(grass, soil, smoothstep(0.64, 0.8, big.a.add(mid.g.sub(0.5).mul(0.5)))), rock, steep), sand = smoothstep(-3.2, -5.6, w.y.add(mid.r.sub(0.5).mul(2)));
    const c = mix(mix(wild, soil, smoothstep(3.4, 0.9, d.add(mid.r.mul(1.6))).mul(0.85)), vec3(0.62, 0.52, 0.36).mul(mix(0.85, 1.05, fine.r)), sand).toVar();
    const isWalk = smoothstep(0.9, 0.75, d.add(fine.r.mul(0.2))), isRoad = smoothstep(0.03, -0.03, d), kerb = smoothstep(0.11, 0.05, abs(d.sub(0.02)));
    c.assign(mix(c, walk, isWalk)); c.assign(mix(c, cob.mul(mix(0.92, 1.1, track)), isRoad)); c.assign(mix(c, vec3(0.6, 0.53, 0.42).mul(mix(0.8, 1.05, fine.r)), kerb)); c.mulAssign(mix(1, 0.72, smoothstep(0.35, 0.0, d.negate()).mul(isRoad).mul(0.8)));
    const h = mix(mix(fine.r.mul(0.05), walk.g.mul(0.02), isWalk), head.mul(0.03).mul(mix(1, 0.55, track)), isRoad);
    return vec4(c, h);
  })().toVar();
  const road = texture(t, w.xz.div(SIZE).add(0.5)).r.lessThan(0.375).select(1, 0);
  m.colorNode = s.rgb; m.normalNode = relief(s.w, float(40)); m.aoNode = f.sky;
  m.roughnessNode = mix(float(0.95), mix(float(0.78), float(0.42), smoothstep(0.35, 0.65, grain(w.xz.div(7.3)).a)), road); // worn stone shines when the sun is low
  m.emissiveNode = f.lamp.mul(s.rgb);
  m.own = t; return m;
}

export function leafMaterial(field, heightAt) {
  const m = new THREE.MeshStandardNodeMaterial({ side: THREE.DoubleSide, roughness: 0.75 }), p = packed(), leaf = is(p.kind, KIND.leaf);
  const rnd = hash(instanceIndex.add(7)), t = time.mul(1.3).add(rnd.mul(40)), f = field.nodes({ height: positionWorld.y.sub(heightAt(positionWorld.xz)), power: night });
  m.positionNode = positionLocal.add(vec3(sin(t.add(positionGeometry.y)), sin(t.mul(2.3).add(positionGeometry.x.mul(3))).mul(0.4), cos(t.mul(0.83))).mul(p.b).mul(0.09).mul(wind));
  const c = p.color.mul(mix(vec3(0.55, 0.64, 0.5), vec3(0.92, 0.92, 0.72), rnd)); m.colorNode = c.mul(select(leaf, mix(0.42, 1.1, p.a), float(1)));
  m.aoNode = select(leaf, mix(float(0.35), float(1), p.a), float(0.8)).mul(f.sky);
  const through = pow(max(dot(positionViewDirection, transformNormalToView(sunDir).negate()), 0), 3); m.emissiveNode = select(leaf, c.mul(vec3(1.3, 1.25, 0.5)).mul(sunTint).mul(through).mul(p.a).mul(0.85), vec3(0)).add(f.lamp.mul(c));
  return m;
}

export function seaMaterial() {
  const m = new THREE.MeshStandardNodeMaterial({ roughness: 0.12 }), w = positionWorld, d = cameraPosition.distance(w);
  const a = grain(w.xz.div(23).add(time.mul(0.011))).r, b = grain(w.xz.div(9).sub(vec2(time.mul(0.021), time.mul(0.013)))).a, c = grain(w.xz.div(140).add(time.mul(0.003))).r;
  m.colorNode = mix(vec3(0.008, 0.075, 0.12), vec3(0.02, 0.17, 0.21), c); const slope = vec3(a.sub(0.5), 0, b.sub(0.5)).mul(mix(0.5, 0.16, smoothstep(50, 900, d)));
  m.normalNode = transformNormalToView(normalize(vec3(0, 1, 0).add(slope))); m.roughnessNode = mix(float(0.1), float(0.3), smoothstep(100, 1200, d)); return m;
}

// walkers: legs and arms swing by the distance walked, so feet stay where they land
export function walkerMaterial(walked) {
  const m = new THREE.MeshStandardNodeMaterial({ roughness: 0.85 }), a = attribute('aux', 'vec4'), part = a.x.mul(16).round(), P = positionGeometry, ph = walked.mul(4.3);
  const swing = select(part.equal(1), sin(ph), select(part.equal(2), sin(ph).negate(), select(part.equal(3), sin(ph).negate().mul(0.7), select(part.equal(4), sin(ph).mul(0.7), float(0))))).mul(0.5), py = a.y.mul(2);
  const knee = select(part.lessThan(2.5).and(part.greaterThan(0.5)), smoothstep(0.5, 0.25, P.y).mul(max(cos(ph.add(select(part.equal(1), float(3.1416), float(0)))), 0)).mul(0.75), float(0));
  const y = P.y.sub(py), ang = swing.negate().add(knee), q = vec3(P.x, py.add(y.mul(cos(ang)).sub(P.z.mul(sin(ang)))), y.mul(sin(ang)).add(P.z.mul(cos(ang)))); bend(m, select(part.greaterThan(0.5).and(part.lessThan(4.5)), q, P).add(vec3(0, abs(sin(ph)).mul(0.035).sub(0.02), 0)).mul(select(part.lessThan(4.5), float(1), select(hash(instanceIndex.mul(3).add(part.toInt())).greaterThan(0.55), float(1), float(0))))); // a coat, a hat, a bag: what someone does not carry shrinks to nothing
  const r = (n) => hash(instanceIndex.add(n)), tint = a.z.mul(4).round(), shirt = mix(mix(vec3(0.62, 0.55, 0.45), vec3(0.16, 0.26, 0.36), step1(r(3), 0.5)), mix(vec3(0.5, 0.13, 0.09), vec3(0.75, 0.72, 0.66), step1(r(5), 0.4)), step1(r(11), 0.5)), trousers = mix(vec3(0.07, 0.08, 0.12), vec3(0.32, 0.25, 0.17), r(17)), skin = mix(vec3(0.72, 0.46, 0.33), vec3(0.3, 0.17, 0.1), r(23)), hair = mix(vec3(0.025, 0.018, 0.014), vec3(0.2, 0.12, 0.06), r(29).pow(2));
  m.colorNode = select(tint.equal(0), skin, select(tint.equal(1), shirt, select(tint.equal(2), trousers, select(tint.equal(3), hair, vec3(0.05, 0.035, 0.03))))); return m;
}
const step1 = (x, e) => x.greaterThan(e).select(1, 0);
