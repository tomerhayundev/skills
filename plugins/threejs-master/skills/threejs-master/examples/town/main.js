import * as THREE from 'three/webgpu';
import { texture, float, vec3, uv, smoothstep, mix, time, positionWorld, Fn } from 'three/tsl';
import { createStage, sky, SKIES, finish, Builder, Scatter, Input, Spring, Shake, damp, clamp, lerp, smooth, rng, packed, noise2, grain } from '@kit/index.js';
import { ground, makePlan, SIZE, SEA } from './plan.js';
import { house, KIND, line, pot } from './house.js';
import { night, sunDir, sunTint, townMaterial, groundMaterial, leafMaterial, seaMaterial } from './surfaces.js';
import { trees, people, glows, flock, cockpit, wings } from './life.js';

export const mount = (host, { label } = {}) => createStage(host, build, { fov: 64, near: 0.05, far: 2600, label, exposure: 1.3 });

async function build(stage) {
  const { scene, camera, tier } = stage, marks = (stage.marks = []), breathe = () => { marks.push(Math.round(performance.now())); return new Promise((r) => setTimeout(r)); }; // let the page answer between heavy steps
  const t0 = performance.now(), plan = makePlan(), { field } = plan; await breathe();
  const main = plan.streets[0];
  for (const l of plan.lamps) field.light(l.x, l.y + 3.4, l.z, '#ff9a45', 11, 1.5);
  field.shade().bake(); await breathe();
  // one map of the land's height, so every material knows how far above the street it is
  const HN = 256, hd = new Float32Array(HN * HN); for (let j = 0; j < HN; j++) for (let i = 0; i < HN; i++) hd[j * HN + i] = ground(((i + 0.5) / HN - 0.5) * SIZE, ((j + 0.5) / HN - 0.5) * SIZE);
  const half = new Uint16Array(hd.length); hd.forEach((v, i) => { half[i] = THREE.DataUtils.toHalfFloat(v); });
  const ht = new THREE.DataTexture(half, HN, HN, THREE.RedFormat, THREE.HalfFloatType); ht.magFilter = ht.minFilter = THREE.LinearFilter; ht.needsUpdate = true; const heightAt = (xz) => texture(ht, xz.div(SIZE).add(0.5)).r;

  const s = sky(stage, { kind: 'golden', shadowFar: 240, look: {} }), fin = finish(stage, { glow: { strength: 0.28, radius: 0.7, threshold: 1.1 }, contact: { radius: 0.7, scale: 1.5 }, contrast: 1.2, saturate: 1.12, shadows: '#f4f6ff', lights: '#fffaf2', vignette: 0.28, grain: 0.018 });

  // land: fine under the town, coarse at the horizon, one mesh
  const G = tier.name === 'low' ? 190 : 280, warp = (u) => 1750 * (0.15 * u + 0.85 * u ** 5), pos = new Float32Array((G + 1) ** 2 * 3), nor = new Float32Array((G + 1) ** 2 * 3), idx = [];
  for (let j = 0, k = 0; j <= G; j++) for (let i = 0; i <= G; i++, k++) { const x = warp((i / G) * 2 - 1), z = warp((j / G) * 2 - 1), e = 0.6 + Math.hypot(x, z) * 0.012, y = ground(x, z), a = ground(x - e, z) - ground(x + e, z), c = ground(x, z - e) - ground(x, z + e), l = Math.hypot(a, 2 * e, c); pos.set([x, y, z], k * 3); nor.set([a / l, (2 * e) / l, c / l], k * 3); if (i < G && j < G) idx.push(k, k + G + 1, k + 1, k + 1, k + G + 1, k + G + 2); }
  const lg = new THREE.BufferGeometry(); lg.setAttribute('position', new THREE.BufferAttribute(pos, 3)); lg.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); lg.setAttribute('uv', new THREE.BufferAttribute(new Float32Array((G + 1) ** 2 * 2), 2)); lg.setIndex(idx);
  const gm = groundMaterial(field, plan), land = new THREE.Mesh(lg, gm); land.receiveShadow = true; land.castShadow = false; scene.add(land); stage.own(gm.own); stage.own(ht); stage.own(field);
  const sea = new THREE.Mesh(new THREE.PlaneGeometry(2400, 5000).rotateX(-Math.PI / 2), seaMaterial()); sea.position.set(-1390, SEA, 0); scene.add(sea); await breathe();

  // houses in squares of 48 m
  const tiles = new Map(), T = 48, tile = (x, z) => { const k = `${Math.floor(x / T)},${Math.floor(z / T)}`; return tiles.get(k) ?? tiles.set(k, { b: new Builder(16384), d: new Builder(16384), x: (Math.floor(x / T) + 0.5) * T, z: (Math.floor(z / T) + 0.5) * T }).get(k); };
  let n = 0; for (const h of plan.houses) { const t = tile(h.x, h.z); house(t.b, t.d, h); if (++n % 40 === 0) await breathe(); }
  const R = rng(55);
  for (const l of plan.lamps) { const t = tile(l.x, l.z); t.b.push(l.x, l.y, l.z, l.ry).color('#1f2322').kind(KIND.metal).lathe([[0.13, 0], [0.12, 0.2], [0.06, 0.32], [0.045, 1.2], [0.035, 3.1]], 8).box(0.05, 0.05, 0.55, 0, 3.1, 0.22, ''); t.b.color('#ffd9a0').kind(KIND.lamp, 0.8).lathe([[0.07, 0], [0.12, 0.3], [0.12, 0.31]], 6, 0, 2.72, 0.46); t.b.color('#1f2322').kind(KIND.metal).lathe([[0.17, 0], [0.09, 0.09], [0.02, 0.16]], 6, 0, 3.02, 0.46).lathe([[0.03, -0.03], [0.08, 0]], 6, 0, 2.72, 0.46).pop(); }
  // washing across the lanes, little flags over the main street
  for (const st of plan.streets) for (let d = 24; d < st.length - 14; d += st.main ? 43 : 19) { const p = st.at(d), w = st.half + 1, t = tile(p.x, p.z), y = ground(p.x, p.z) + 5.4 + R.range(0, 0.9), A = [p.x + p.tz * w, y, p.z - p.tx * w], B = [p.x - p.tz * w, y + R.range(-0.4, 0.4), p.z + p.tx * w]; if (field.solid[field.at(A[0] + p.tz, A[2] - p.tx)] && field.solid[field.at(B[0] - p.tz, B[2] + p.tx)]) line(t.d, R, A, B); }
  square(tile, R);
  const base = townMaterial(field, heightAt), fine = townMaterial(field, heightAt, { detail: true, far: 88 * tier.far }), drawn = [];
  for (const t of tiles.values()) { if (!t.b.empty) { const m = new THREE.Mesh(t.b.build(), base); m.castShadow = m.receiveShadow = true; scene.add(m); } if (!t.d.empty) { const m = new THREE.Mesh(t.d.build(), fine); m.castShadow = tier.name !== 'low'; m.receiveShadow = true; scene.add(m); drawn.push([m, t]); } t.b = t.d = null; }
  await breathe();

  const leaf = leafMaterial(field, heightAt), species = trees(), o = new THREE.Object3D(), woods = [0, 1].map((k) => { const list = plan.trees.filter((t, i) => t.kind === k && (Math.hypot(t.x, t.z) < 180 || i % 100 < tier.density * 100)).map((t) => { o.position.set(t.x, t.y, t.z); o.rotation.y = t.ry; o.scale.set(t.s * (0.9 + (t.ry % 0.3)), t.s, t.s); o.updateMatrix(); return o.matrix.clone(); }); const w = new Scatter(species[k], leaf, list, { reach: [34, 110, 900] }); scene.add(w.group); return w; });
  const crowd = people(plan, ground, Math.round(170 * tier.density) + 50), birds = flock(); scene.add(crowd.mesh, birds.mesh, glows(plan.lamps.map((l) => ({ x: l.x + Math.sin(l.ry) * 0.46, y: l.y + 2.86, z: l.z + Math.cos(l.ry) * 0.46 })), 1.7));

  // the rider
  const ck = cockpit(), own = new THREE.MeshStandardNodeMaterial({ side: THREE.DoubleSide }), p = packed(); own.colorNode = p.color.mul(mix(0.8, 1.1, grain(uv().mul(6)).r)); own.metalnessNode = p.kind.equal(KIND.metal).select(0.9, 0); own.roughnessNode = p.kind.equal(KIND.metal).select(0.25, p.kind.equal(KIND.skin).select(0.5, 0.75));
  const rider = new THREE.Group(), bars = new THREE.Mesh(ck.geo, own), wheel = new THREE.Mesh(ck.wheel, own); wheel.position.set(0, -0.66, -0.29); const steer = new THREE.Group(); steer.add(bars, wheel); rider.add(steer); bars.castShadow = wheel.castShadow = true; scene.add(rider);
  const bird = new THREE.Group(), wing = wings().map((g) => { const m = new THREE.Mesh(g, own); bird.add(m); return m; }); scene.add(bird);
  const head = new THREE.SpotLight('#ffd9a6', 0, 26, 0.62, 1, 1.4); scene.add(head, head.target);

  const input = new Input(stage), shake = new Shake({ move: 0.05, turn: 0.012 });
  const state = { mode: 'bike', auto: true, d: 0, x: 0, z: 0, y: 0, yaw: 0, v: 0, air: 40, pitch: 0, look: 0, nod: 0, roll: new Spring(0, 1.1, 0.9), turn: new Spring(0, 2.2, 0.9), spin: 0, hop: new Spring(0, 5, 0.35), calmHold: 0 };
  const reset = () => { state.d = +(stage.query.get('at') ?? 118); const q = main.at(state.d); Object.assign(state, { x: q.x, z: q.z, yaw: Math.atan2(q.tx, q.tz), v: 4, auto: true, look: 0, nod: 0, spin: 0 }); }; reset();
  // the sun stands ahead and to one side of where the ride begins: light runs down the street towards us and every stone throws a shadow
  const AZ = stage.query.has('az') ? +stage.query.get('az') : THREE.MathUtils.radToDeg(state.yaw) - 15;
  const names = ['afternoon', 'golden', 'dusk', 'night'], dark = { afternoon: 0, golden: 0, dusk: 0.7, night: 1 }, azimuth = { afternoon: AZ - 14, golden: AZ, dusk: AZ + 6, night: AZ - 70 };
  const time0 = { name: null, from: null, k: 1 };
  const setSky = (name, slow = true) => { if (name === time0.name) return; time0.from = slow ? time0.name : null; time0.name = name; time0.k = time0.from ? 0 : 1; if (!time0.from) apply(name, null, 0, true); };
  const apply = (a, b, t, refresh) => { s.set(a, b, t, { azimuth: b ? lerp(azimuth[a], azimuth[b], t) : azimuth[a], refresh }); night.value = b ? lerp(dark[a], dark[b], t) : dark[a]; sunDir.value.copy(s.u.dir.value); sunTint.value.copy(s.sun.color).multiplyScalar(s.sun.intensity * 0.5); head.intensity = Math.max(0, night.value - 0.3) * 40; };
  setSky(names.includes(stage.query.get('sky')) ? stage.query.get('sky') : 'golden', false); if (stage.query.get('mode') === 'bird') { state.mode = 'bird'; state.air = 58; }
  let steps = 0;

  function ride(t, dt, i) {
    if (i.x || i.y) state.auto = false;
    const q = main.at(state.d); let want = i.x * 1.5, go = i.y > 0 ? (i.fast ? 11 : 6.8) : i.y < 0 ? -1.2 : 0;
    if (state.auto) { // follow the street: aim at a point ahead
      let best = 1e9, at = state.d; for (let k = -6; k <= 12; k++) { const w = main.at(state.d + k), dd = Math.hypot(w.x - state.x, w.z - state.z); if (dd < best) { best = dd; at = state.d + k; } } state.d = at; if (state.d > main.length - 26) reset();
      const a = main.at(state.d + 7), to = Math.atan2(a.x - state.x, a.z - state.z); let e = to - state.yaw; e = Math.atan2(Math.sin(e), Math.cos(e)); want = clamp(-e * 2.6, -1.2, 1.2); go = 4.6;
    }
    else if (go > 0) { // nobody rides into a wall on purpose: feel ahead on both sides and lean away from the nearer one
      const free = (a) => { for (let d = 0.8; d < 5; d += 0.6) { const k = field.at(state.x + Math.sin(state.yaw + a) * d, state.z + Math.cos(state.yaw + a) * d); if (k >= 0 && field.solid[k]) return d / 5; } return 1; }, right = free(-0.5), left = free(0.5); want += clamp((right - left) * 2.4, -1.7, 1.7); if (free(0) < 0.45 && Math.abs(right - left) < 0.1) want += 1.6;
    }
    state.v = damp(state.v, go, go > state.v ? 0.9 : 1.3, dt); const turn = state.turn.step(dt, want); state.yaw -= turn * dt * clamp(Math.abs(state.v) / 2.5, 0, 1) * Math.sign(state.v || 1);
    state.x += Math.sin(state.yaw) * state.v * dt; state.z += Math.cos(state.yaw) * state.v * dt; const P = { x: state.x, z: state.z }; if (field.push(P, 0.55)) { const hit = Math.hypot(P.x - state.x, P.z - state.z); if (hit > 0.01 && state.v > 2.5) { shake.hit(0.5); state.v *= 0.35; } } state.x = clamp(P.x, -235, 235); state.z = clamp(P.z, -235, 235);
    const g = ground(state.x, state.z), ahead = ground(state.x + Math.sin(state.yaw), state.z + Math.cos(state.yaw)); state.y = dt ? damp(state.y || g, g, 14, dt) : g; state.spin += (state.v * dt) / 0.335;
    if (state.auto || !input.dragging) { state.calmHold += dt; if (state.calmHold > 1.2) { state.look = damp(state.look, 0, 1.6, dt); state.nod = damp(state.nod, 0, 1.6, dt); } } if (i.dx || i.dy) { state.look = clamp(state.look - i.dx * 0.004, -2, 2); state.nod = clamp(state.nod - i.dy * 0.003, -0.7, 0.9); state.calmHold = 0; }
    const lean = state.roll.step(dt, clamp(turn * state.v * 0.035, -0.3, 0.3)), rough = stage.calm ? 0 : Math.min(1, Math.abs(state.v) / 6), slope = Math.atan2(ahead - g, 1);
    const bump = noise2(state.spin * 2.2, 1) * 0.011 * rough, sway = Math.sin(state.spin * 0.9) * 0.016 * rough;
    rider.visible = true; bird.visible = false; rider.position.set(state.x, state.y + 1.04 + bump, state.z); rider.rotation.set(slope * 0.9, state.yaw + Math.PI, lean + sway, 'YXZ'); steer.rotation.y = -turn * 0.16 - noise2(t * 1.4, 7) * 0.025 * rough; wheel.rotation.x = -state.spin;
    camera.position.set(0, 0.5 + bump * 0.5 + (state.back ?? 0) * 0.35, 0.66 + (state.back ?? 0)).applyEuler(new THREE.Euler(0, state.yaw + Math.PI, lean * 0.7, 'YXZ')).add(new THREE.Vector3(state.x, state.y + 1.04, state.z));
    camera.rotation.set(slope * 0.75 - 0.15 + state.nod + bump * 0.4, state.yaw + Math.PI + state.look - turn * 0.16, lean * 0.55, 'YXZ'); fin.u.rush.value = clamp((state.v - 7) / 30, 0, 0.09);
    head.position.set(state.x, state.y + 0.9, state.z).addScaledVector(_f.set(Math.sin(state.yaw), 0, Math.cos(state.yaw)), 0.5); head.target.position.copy(head.position).addScaledVector(_f, 6).y -= 1.1;
  }
  const _f = new THREE.Vector3();
  function fly(t, dt, i) {
    if (i.x || i.y) state.auto = false; if (state.auto) { const r = Math.hypot(state.x, state.z), to = r > 70 ? Math.atan2(-state.x, -state.z) + 0.4 : state.yaw + 0.12; let e = to - state.yaw; e = Math.atan2(Math.sin(e), Math.cos(e)); i.x = clamp(-e * 1.4, -1, 1); }
    const turn = state.turn.step(dt, i.x * 0.9 + clamp(i.dx * 0.06, -1.5, 1.5)); state.yaw -= turn * dt; const floor = Math.max(ground(state.x, state.z), SEA) + 6, want = state.auto ? clamp((62 - state.air) * 0.03, -0.3, 0.3) : i.y * -0.55; state.pitch = damp(state.pitch, state.auto ? want : -want * -1, 1.6, dt); state.v = damp(state.v, 15 - state.pitch * 14 + (i.fast ? 10 : 0), 0.8, dt);
    state.x = clamp(state.x + Math.sin(state.yaw) * Math.cos(state.pitch) * state.v * dt, -700, 700); state.z = clamp(state.z + Math.cos(state.yaw) * Math.cos(state.pitch) * state.v * dt, -700, 700); state.air += Math.sin(state.pitch) * state.v * dt; if (state.air < floor + 4) state.air = damp(state.air, floor + 4, 3, dt); state.air = Math.min(state.air, 170);
    const lean = state.roll.step(dt, clamp(turn * 0.42, -0.5, 0.5)), beat = smooth(clamp(0.5 + state.pitch * 2 + 0.5 * Math.sin(t * 0.7), 0, 1)), flap = Math.sin(t * 7.5) * 0.38 * beat;
    rider.visible = false; bird.visible = true; camera.position.set(state.x, state.air + (stage.calm ? 0 : -flap * 0.12), state.z); camera.rotation.set(state.pitch - 0.24, state.yaw + Math.PI, lean, 'YXZ'); bird.position.copy(camera.position); bird.quaternion.copy(camera.quaternion); bird.scale.setScalar(0.56); bird.translateY(-0.33); bird.translateZ(-0.58); wing[0].position.x = -0.4; wing[1].position.x = 0.4; wing[0].rotation.z = -flap - 0.1; wing[1].rotation.z = flap + 0.1; fin.u.rush.value = 0.012; head.intensity = 0;
  }
  const t9 = performance.now(); stage.buildMs = Math.round(t9 - t0);
  // a tall phone sees a narrow slice: open the lens, and sit a little further back
  const fit = ({ aspect }) => { camera.fov = aspect < 0.8 ? 78 : aspect < 1.2 ? 70 : 64; state.back = aspect < 0.8 ? 0.2 : 0; }; stage.onResize.push(fit); fit(stage.size);
  const act = {
    state, plan, crowd, interactive: false,
    update(t, dt) {
      const i = input.read(); if (time0.k < 1) { time0.k = Math.min(1, time0.k + dt / 2.6); apply(time0.from, time0.name, smooth(time0.k), time0.k === 1 || ++steps % 20 === 0); }
      (state.mode === 'bike' ? ride : fly)(t, dt, i); shake.apply(camera, dt, stage.calm); crowd.update(stage.calm ? 0 : dt, state.mode === 'bike' ? state : { x: 9e3, z: 9e3 }); birds.update(t); camera.updateMatrixWorld();
      for (const w of woods) w.update(camera.position, tier.far); for (const [m, q] of drawn) m.visible = Math.hypot(q.x - camera.position.x, q.z - camera.position.z) < 88 * tier.far + 34 && camera.position.y - ground(q.x, q.z) < 90;
    },
    reset() { reset(); state.y = 0; }, render: fin.render, compile: fin.compile, dispose: fin.dispose,
    setSky, setMode(m) { state.mode = m; if (m === 'bird') { state.x = 118; state.z = 46; state.yaw = Math.atan2(-1, -0.42); state.air = ground(state.x, state.z) + 44; state.v = 14; state.pitch = 0; } else { const st = plan.streets.reduce((b, q) => { for (let d = 6; d < q.length - 6; d += 4) { const w = q.at(d), e = Math.hypot(w.x - state.x, w.z - state.z); if (e < b.e) return { e, q, d }; } return b; }, { e: 1e9 }); let best = { e: 1e9 }; for (const q of plan.streets) for (let d = 6; d < q.length - 6; d += 3) { const w = q.at(d), e = Math.hypot(w.x - state.x, w.z - state.z); if (e < best.e) best = { e, w, q, d }; } state.x = best.w.x; state.z = best.w.z; state.yaw = Math.atan2(best.w.tx, best.w.tz); state.v = 3; state.y = 0; if (best.q === main) state.d = best.d; } },
    setAuto(v) { state.auto = v; }, simplify() { for (const w of woods) w.reach = [18, 60, 420]; },
  };
  return act;
}

// the square: a fountain, market stalls, benches
function square(tile, R) {
  const { b, d } = tile(0.1, 0.1), y = ground(0, 0);
  b.push(0, y, 0).color('#cbbb99').kind(KIND.plain).lathe([[3.3, -0.4], [3.3, 0.55], [3.42, 0.6], [3.42, 0.72], [3.05, 0.72], [3, 0.35]], 40).lathe([[0.5, 0.2], [0.42, 0.7], [0.3, 1.3], [0.36, 1.7], [1.35, 2.05], [1.42, 2.2], [1.3, 2.2], [0.3, 2.02]], 32).lathe([[0.16, 2], [0.13, 2.7], [0.55, 2.95], [0.6, 3.05], [0.1, 3], [0.09, 3.4], [0.16, 3.55], [0.001, 3.75]], 20); b.color('#4f7f86').kind(KIND.glass, 0, 0).lathe([[3.02, 0.52], [0.001, 0.52]], 32).lathe([[1.32, 2.13], [0.1, 2.13]], 24).pop();
  for (let k = 0; k < 9; k++) { const a = 0.3 + k * 0.698, x = Math.sin(a) * 11, z = Math.cos(a) * 11, t = tile(x, z), col = ['#c9503f', '#5b87a8', '#e0b04a', '#7f9a74'][k % 4]; if (k === 4) continue;
    for (const q of [t.b]) { q.push(x, ground(x, z), z, a + Math.PI); q.color('#7a5636').kind(KIND.wood); for (const [X, Z] of [[-1.3, -0.8], [1.3, -0.8], [-1.3, 0.8], [1.3, 0.8]]) q.box(0.07, Z < 0 ? 2.5 : 2.15, 0.07, X, 0, Z); q.box(2.7, 0.08, 1.2, 0, 0.8, 0.15, '').box(2.7, 0.5, 0.04, 0, 0.32, 0.74, '');
      for (let s = 0; s < 10; s++) { const u = -1.5 + s * 0.3; q.color(s % 2 ? '#efe8da' : col).kind(KIND.plain).quad([u, 2.1, 1.15], [u + 0.3, 2.1, 1.15], [u + 0.3, 2.62, -0.95], [u, 2.62, -0.95]).quad([u, 1.88, 1.15], [u + 0.3, 1.88, 1.15], [u + 0.3, 2.1, 1.15], [u, 2.1, 1.15]).quad([u + 0.3, 2.09, 1.14], [u, 2.09, 1.14], [u, 2.61, -0.94], [u + 0.3, 2.61, -0.94]); } q.pop(); }
    t.d.push(x, ground(x, z), z, a + Math.PI); for (let c = 0; c < 4; c++) { const X = -1.05 + c * 0.7, g = R.pick(['#d4582a', '#c9a227', '#7da046', '#b5322d', '#6b2f52', '#e2902e']); t.d.color('#9a7245').kind(KIND.wood).box(0.6, 0.16, 0.8, X, 0.88, 0.2); t.d.color(g).kind(KIND.plain); for (let f = 0; f < 22; f++) t.d.lathe([[0.001, 0], [0.055, 0.03], [0.055, 0.075], [0.001, 0.105]], 6, X - 0.22 + (f % 5) * 0.11, 1.02 + R() * 0.05, -0.1 + Math.floor(f / 5) * 0.14); } t.d.pop(); }
}
