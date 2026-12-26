import * as THREE from 'three/webgpu';
import { uniform, vec3, float, mix, smoothstep, normalLocal, positionLocal, positionGeometry, normalView, positionViewDirection, dot, luminance, step } from 'three/tsl';
import { createStage, finish, Input, Shake, Spring, Fx, Sound, grain, damp, clamp, lerp, smooth, rng, ink, Donor } from '@kit/index.js';
import { makeBody } from './body.js';
import { POSES } from './poses.js';
import { move, begin } from './move.js';
import { makeWorld } from './world.js';

const drawn = { ao: false, traa: false, samples: 4 }; // a drawing wants hard clean edges: multisampling, no smoothing over time
export const mount = (host, o = {}) => createStage(host, build, { fov: 34, near: 0.1, far: 900, exposure: 1, toneMapping: THREE.NeutralToneMapping, tiers: { high: drawn }, ...o });

const V = (...a) => new THREE.Vector3(...a);
async function build(stage) {
  const donor = null; // or a head taken from a finished file with `Donor.load(...)`: experts/assets.md
  const { scene, camera } = stage, impact = uniform(0), fin = finish(stage, { glow: { strength: 0.17, radius: 0.4, threshold: 1.15 }, contrast: 1.05, saturate: 1.04, vignette: 0.2, grain: 0, after: (c) => mix(c, mix(vec3(0.03, 0.0, 0.07), vec3(5), step(0.2, luminance(c))), impact) });
  const sun = new THREE.DirectionalLight('#ffb27a', 0.95); sun.position.set(14, 9, -5.5); sun.castShadow = true; sun.shadow.mapSize.setScalar(stage.tier.shadow); Object.assign(sun.shadow.camera, { left: -9, right: 15, top: 10, bottom: -10, near: 1, far: 50 }); sun.shadow.normalBias = 0.02; sun.shadow.bias = -0.0004; sun.target.position.set(5, 0, 0); scene.add(sun, sun.target); ink.light.value.copy(sun.position).sub(sun.target.position).normalize();
  ink.shade.value.set('#8f7fc0').multiplyScalar(0.95); ink.rim.value.set('#ff9a5c').multiplyScalar(0.55); const rimWorld = V(14, 7, -9).normalize();
  const flame = new THREE.PointLight('#ff8a3a', 0, 14, 1.6); scene.add(flame);
  const world = makeWorld(stage), body = makeBody(false, donor); scene.add(body.group, body.world); const fx = new Fx(scene, { max: stage.tier.name === 'low' ? 700 : 1500, floor: 0 }), sound = stage.own(new Sound()), shake = new Shake({ move: 0.22, turn: 0.035 });

  // the ball: a white heart, a skin of flame that streams away from where it is going
  const heat = uniform(0), dir = uniform(V(1, 0, 0)), flow = uniform(0), bm = new THREE.MeshBasicNodeMaterial({ transparent: true, fog: false }), gn = grain(positionGeometry.xy.mul(0.33).add(positionGeometry.z.mul(0.21)).add(flow)), tail = dot(positionGeometry, dir).negate().max(0);
  bm.positionNode = positionLocal.add(normalLocal.mul(gn.r.sub(0.45).mul(0.55))).sub(dir.mul(tail.mul(tail)).mul(heat).mul(gn.a.add(0.4)).mul(1.5)); const rim = dot(normalView, positionViewDirection).add(gn.r.sub(0.5).mul(0.7)); bm.colorNode = mix(vec3(1.5, 0.16, 0.02), mix(vec3(2.6, 0.95, 0.12), vec3(4.5, 3.9, 2.6), smoothstep(0.7, 0.74, rim)), smoothstep(0.36, 0.4, rim)); bm.opacityNode = smoothstep(0.02, 0.06, rim); const ball = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 24), bm); ball.visible = false; ball.renderOrder = 5; scene.add(ball);

  const input = new Input(stage, { stick: false }), S = {}; let R, held = false, hum = null;
  const reset = () => { R = rng(5); Object.assign(S, { w: 0, mode: 'idle', t: 0, charge: 0, slow: 0, target: 0, yaw: Math.PI / 2, pose: { ...POSES.guard }, step: -1, from: null, life: 1, put: null, wait: null, ball: V(), vel: V(), size: 0, shot: 'front', shotT: 0, wake: 0, auto: 1.1, spark: 0, power: 1, impact: 0, count: 0 }); held = false; fx.clear(); fx.update(0); world.clear(); ball.visible = false; flame.intensity = 0; body.ribbons.forEach((r) => { r.chain.fresh = true; }); eye.fresh = true; };
  const eye = { p: V(), l: V(), v: V(), fov: 34, fresh: true };
  const go = (mode) => { begin(S, mode); S.step = -1; };
  const press = () => { sound.wake(); S.auto = Infinity; if (S.mode === 'idle' || S.mode === 'recover') { held = true; start(); } }, letGo = () => { held = false; };
  const start = () => { const up = world.pillars.map((p, i) => i).filter((i) => world.pillars[i].state === 'whole'); if (!up.length) return; if (S.count) S.target = up.includes((S.target + 1) % 5) ? (S.target + 1) % 5 : R.pick(up); S.charge = 0; go('gather'); shot('close'); hum = sound.air({ from: 120, to: 900, time: 2.6, level: 0.16, q: 3, attack: 0.5 }); };
  const shot = (n) => { S.shot = n; S.shotT = 0; };
  input.on.act = press; stage.listen(window, 'keyup', (e) => { if (e.code === 'Space') letGo(); }); stage.listen(stage.canvas, 'pointerdown', press); stage.listen(window, 'pointerup', letGo); stage.listen(window, 'pointercancel', letGo);

  const palm = V(), T = V(), D = V(), tmp = V(), hot = ['#fff2b8', '#ffc04a', '#ff7a22'];
  function fire(at, n, spread, size, life, vel = [0, 0, 0]) { for (let i = 0; i < n; i++) fx.emit({ at: [at.x + R.gauss() * spread, at.y + R.gauss() * spread, at.z + R.gauss() * spread], vel: [vel[0] + R.gauss() * 0.5, vel[1] + R.gauss() * 0.5 + 0.6, vel[2] + R.gauss() * 0.5], life: life * R.range(0.7, 1.3), size: [size * R.range(0.7, 1.2), size * 0.35], drag: 2, shape: 'puff', from: R.pick(hot), to: '#c42a12', power: 1.7, power2: 1, glow: [0.35, 0.1], seed: R() }); }

  function boom(at, d, k) { // one moment, answered by everything at once
    const p = world.pillars[S.target]; p.break(at, d, 0.8 + k * 0.5); world.mark(at.x - 0.2, at.z, 2 + k * 1.5); world.blast(at.x, at.z, 0.7 + k * 0.5, S.w); shake.hit(0.75 + k * 0.25, d); S.slow = 0.09 + k * 0.05; S.impact = 0.075; S.flash = 1;
    fx.emit({ at, life: 0.2, size: [1.5 + k, 4.2 + 2 * k], shape: 'star', from: '#fffbe0', to: '#ffd070', power: 3.4, glow: [0.6, 0.6], seed: R() }); fx.emit({ at, life: 0.6, size: [3, 6.5 + 2 * k], from: '#ff8a30', to: '#ff3a10', power: 1.5 }); for (const [flat, s] of [[1, 7], [0, 4.4]]) fx.emit({ at: [at.x, flat ? 0.12 : at.y, at.z], life: 0.5 + flat * 0.12, size: [0.5, s + 2.5 * k], shape: 'ring', flat, from: '#fff0c8', to: '#ff8a40', power: 1.8, glow: [0.8, 0.8], seed: R() });
    for (let i = 0; i < 15; i++) { const a = R.range(0, 6.283), s = R.range(1.6, 5.4); fx.emit({ at: [at.x + Math.cos(a) * 0.4, R.range(0.2, 2), at.z + Math.sin(a) * 0.4], vel: [Math.cos(a) * s, R.range(0.8, 3), Math.sin(a) * s], life: R.range(0.9, 1.9), size: [0.3, R.range(0.6, 1.35)], drag: 2.2, gravity: 0.9, shape: 'puff', from: '#f0c4a8', to: '#b48aa6', glow: [0, 0], seed: R(), delay: R.range(0.12, 0.3) }); }
    for (let i = 0; i < 16; i++) { const a = R.range(0, 6.283), u = R.range(0, 1), q = Math.sqrt(1 - u * u), s = R.range(9, 15) * (1 + 0.3 * k); fx.emit({ at, vel: [Math.cos(a) * q * s, u * s + 1, Math.sin(a) * q * s], life: R.range(0.3, 0.6), size: [0.3, R.range(0.45, 0.8)], drag: 5, shape: 'puff', stretch: 0.22, from: R.pick(['#ffe9a0', '#ffb038']), to: '#ff5a1a', power: 2, power2: 1.2, glow: [0.3, 0.1], seed: R() }); }
    for (let i = 0; i < 40; i++) { const a = R.range(0, 6.283), u = R.range(-0.25, 1), q = Math.sqrt(1 - u * u), s = R.range(3, 9) * (1 + 0.4 * k); fx.emit({ at, vel: [Math.cos(a) * q * s, u * s + 1, Math.sin(a) * q * s], life: R.range(0.45, 0.95), size: [0.35, R.range(0.8, 1.6) * (1 + 0.3 * k)], drag: 4.2, gravity: 1.2, shape: 'puff', from: R.pick(hot), to: R.pick(['#ff6a1e', '#e0451a', '#c4301c']), power: 2, power2: 1, glow: [0.25, 0], seed: R() }); }
    for (let i = 0; i < 60; i++) { const a = R.range(0, 6.283), u = R.range(-0.1, 1), q = Math.sqrt(1 - u * u), s = R.range(6, 21); fx.emit({ at, vel: [Math.cos(a) * q * s, u * s * 0.8, Math.sin(a) * q * s], life: R.range(0.3, 0.85), size: [R.range(0.02, 0.045), 0.012], drag: 1.6, gravity: -11, shape: 'spark', stretch: 0.9, from: '#fff0b0', to: '#ff5a1a', power: 4, seed: R() }); }
    sound.air({ from: 2600, to: 90, time: 1.3, level: 0.8, q: 0.4, type: 'lowpass', attack: 0.004 }); sound.thump({ from: 120, to: 26, time: 1.0, level: 1 }); setTimeout(() => sound.air({ from: 700, to: 200, time: 0.9, level: 0.18, q: 1.4 }), 260);
  }

  const act = { S, body, interactive: true,
    update(t, real) {
      if (S.slow > 0) { S.slow -= real; } const dt = S.slow > 0 ? real * 0.04 : real; S.w += dt; S.t += dt; S.shotT += real; world.now.value = S.w; fx.update(S.w); const i = input.read(); if (S.w > S.auto && S.mode === 'idle') { start(); S.auto = S.w + 7; }
      const goal = world.pillars[S.target]; T.set(goal.x, 1.45, goal.z); const want = Math.atan2(goal.x, goal.z); S.yaw = damp(S.yaw, want, 5, dt); body.group.rotation.y = S.yaw; D.subVectors(T, V(0, 1.25, 0)).normalize();

      // --- the act: gather, coil, let go, settle. Rest is drawn on held frames, the blow on every frame.
      const was = S.mode, { pose, rate } = move(S, dt, { calm: stage.calm, held, auto: S.auto < Infinity }, { throw() { hum?.stop(); shot('throw'); eye.fresh = true; }, launch() { if (S.size > 0 && !S.vel.lengthSq()) launch(); }, rest() { shot('front'); S.count++; } });
      const st = Math.floor(S.w * rate); if (st !== S.step || dt === 0 || was !== S.mode) { S.step = st; body.pose(pose); } else body.face(pose); body.group.updateMatrixWorld(true);

      // the ball grows between the hands, then flies
      const L = body.rig.bone.handL.getWorldPosition(tmp).clone(), r2 = body.rig.bone.handR.getWorldPosition(palm); palm.lerp(L, 0.5); flow.value = S.w * 1.7;
      if (S.mode === 'gather' || S.mode === 'coil' || (S.mode === 'thrust' && !S.vel.lengthSq() && S.size > 0)) {
        if (S.mode === 'gather') { S.size = 0.03 + 0.075 * smooth(S.charge) + 0.006 * Math.sin(S.w * 47); } palm.add(S.mode === 'thrust' ? tmp.copy(D).multiplyScalar(0.14) : tmp.set(0, 0.02, 0)); S.ball.copy(palm); ball.visible = true; heat.value = 0.15; dir.value.set(0, -1, 0);
        S.spark += S.mode === 'thrust' ? 0 : dt * (30 + 60 * S.charge); while (S.spark > 1) { S.spark--; const a = R.range(0, 6.283), u = R.range(-0.8, 1), q = Math.sqrt(1 - u * u), rr = R.range(0.6, 1.5), life = R.range(0.22, 0.4), o = [Math.cos(a) * q * rr, u * rr, Math.sin(a) * q * rr]; fx.emit({ at: [S.ball.x + o[0], S.ball.y + o[1], S.ball.z + o[2]], vel: o.map((v) => -v / life), life, size: [0.016, 0.008], shape: 'spark', stretch: 0.6, from: '#ff9a3c', to: '#fff0c0', power: 2.6, seed: R() }); if (R.chance(0.3)) fire(S.ball, 1, S.size * 0.35, S.size * 0.7, 0.2, [0, -0.9, 0]); if (S.charge > 0.35 && R.chance(0.12)) { const b = R.range(0, 6.283), e = R.range(0.5, 1.8); fx.emit({ at: [Math.cos(b) * e, 0.05, Math.sin(b) * e], vel: [0, R.range(0.6, 1.8), 0], life: 0.9, size: [0.03, 0.02], shape: 'spark', from: '#ffd08a', to: '#ff6a2a', power: 2, seed: R() }); } }
      }
      if (S.vel.lengthSq()) { S.ball.addScaledVector(S.vel, dt); dir.value.copy(D); heat.value = 1; S.spark += dt * 130; while (S.spark > 1) { S.spark--; const b = tmp.copy(S.ball).addScaledVector(S.vel, -R() * dt); if (b.distanceTo(S.origin) < 0.24) continue; fire(b, 1, S.size * 0.35, S.size * 1.5, 0.42, [S.vel.x * 0.1, 0, S.vel.z * 0.1]); if (R.chance(0.35)) fx.emit({ at: b, vel: [R.gauss(), R.gauss() + 1, R.gauss()], life: 0.6, size: [0.02, 0.01], gravity: -5, shape: 'spark', stretch: 0.4, from: '#ffe0a0', to: '#ff6020', power: 3, seed: R() }); if (R.chance(0.2)) fx.emit({ at: b, vel: [0, 0.5, 0], life: 0.9, size: [0.12, 0.4], shape: 'puff', from: '#a06a68', to: '#6a4a68', glow: [0, 0], seed: R(), delay: 0.12 }); }
        if (tmp.subVectors(T, S.ball).dot(D) < 0.75) { const at = S.ball.clone(); S.vel.set(0, 0, 0); S.size = 0; ball.visible = false; boom(at, D, S.power); shot('hit'); } }
      ball.position.copy(S.ball); ball.scale.setScalar(Math.max(0.001, S.size)); S.flash = damp(S.flash ?? 0, 0, 5, dt); if (ball.visible) { flame.position.copy(S.ball); flame.intensity = (S.vel.lengthSq() ? 5 : 0.9 + 3 * S.charge) * (1 + 0.12 * Math.sin(S.w * 53)); } else { flame.position.y = Math.max(flame.position.y, 1.8); flame.intensity = 60 * S.flash * S.flash; }
      S.impact -= real; impact.value = S.impact > 0 && !stage.calm ? 1 : 0; world.pull.value = damp(world.pull.value, S.mode === 'gather' ? 0.35 + 0.65 * S.charge : 0, 6, dt); world.pillars.forEach((p) => p.update(dt)); if (S.mode === 'gather') shake.trauma = Math.max(shake.trauma, 0.22 * S.charge);

      const gust = S.mode === 'gather' ? 5 + 14 * S.charge : 0, wind = V(-13 - 4 * Math.sin(S.w * 0.9), 1.2 + gust, 2.5 * Math.sin(S.w * 1.7)); if (S.mode === 'thrust' && S.t < 0.35) wind.x -= 38; if (stage.calm) wind.set(-9, 0, 0); const drift = V(wind.x - gust * 0.5, 1.2 + gust * 0.3, wind.z); body.ribbons.forEach((r) => r.update(Math.min(dt, 0.05), drift, S.w));
      const h = tmp.copy(wind).multiplyScalar(0.0021).applyAxisAngle(V(0, 1, 0), -S.yaw); h.y += Math.sin(S.w * 6) * 0.006 + gust * 0.0016; body.sway.value.copy(h);
      frame(real); shake.apply(camera, real, stage.calm); camera.updateMatrixWorld(); body.see(camera); ink.rimSide.value.copy(rimWorld).transformDirection(camera.matrixWorldInverse.copy(camera.matrixWorld).invert());
    },
    reset, press, letGo, render: fin.render, compile: fin.compile, dispose: fin.dispose, mute: (v) => sound.mute(v), simplify() {},
  };
  function launch() { S.origin = S.ball.clone(); fx.clear(); S.vel.copy(D).multiplyScalar(24); S.size *= 1.9; S.ball.addScaledVector(D, 0.2); ball.visible = true; S.after = true; shake.hit(0.3, tmp.copy(D).negate()); S.slow = 0.3; fx.emit({ at: S.ball, life: 0.14, size: [0.3, 0.9 + 0.4 * S.power], shape: 'star', from: '#ffe9a8', to: '#ff9a40', power: 1.7, glow: [0.25, 0.25], seed: R() }); for (const s of [2.2, 1.3]) fx.emit({ at: S.ball, vel: [D.x * s, 0, D.z * s], life: 0.35, size: [0.2, s * (0.55 + 0.3 * S.power)], shape: 'ring', from: '#fff0c8', to: '#ff8a40', power: 1.4, glow: [0.2, 0.2], seed: R() }); for (let i = 0; i < 12; i++) { const a = R.range(0, 6.283); fx.emit({ at: [Math.cos(a) * 0.4 - 0.2, 0.1, Math.sin(a) * 0.4], vel: [Math.cos(a) * 2.6 - 1.4, 0.7, Math.sin(a) * 2.6], life: 0.8, size: [0.15, 0.5], drag: 3, shape: 'puff', from: '#a8785a', to: '#7a5a58', glow: [0, 0], seed: R() }); } world.blast(0.3, 0, 0.5, S.w); sound.air({ from: 300, to: 3200, time: 0.5, level: 0.5, q: 0.8 }); sound.thump({ from: 220, to: 60, time: 0.22, level: 0.6 }); }
  // four ways to look at it; each is another distance and another side, and none stands quite still
  function frame(dt) {
    const tall = stage.size.aspect < 0.8, wide = clamp(1.5 / stage.size.aspect, 1, tall ? 1.75 : 1.5), k = S.shotT; let p, l, f, sp = 5; const a = Math.atan2(D.z, D.x), turn = (v) => v.applyAxisAngle(V(0, 1, 0), -a);
    if (S.shot === 'front') { p = V(2.75 + 0.12 * Math.sin(S.w * 0.31), 1.1, 2.3); l = V(tall ? 0.05 : 0.42, tall ? 0.9 : 0.83, 0); f = 34; sp = 2.6; } else if (S.shot === 'close') { p = V(1.62, 0.98, 1.42).multiplyScalar(1 - 0.1 * smooth(k / 1.6)); l = V(tall ? -0.17 : 0.08, tall ? 1.18 : 1.2, 0.06); f = tall ? 36 : 34; sp = 7; }
    else if (S.shot === 'throw') { p = V(2.05, 1.0, 2.2); l = V(tall ? 0.62 : 0.66, 1.14, 0); f = 36; sp = 9; if (S.after && S.slow <= 0) { S.after = false; shot('chase'); eye.fresh = true; } }
    else if (S.shot === 'chase') { p = V(-2.5, 1.75, 1.9); l = V(5.5, 1.35, -0.1); f = tall ? 52 : 44; sp = 13; } else { p = V(-1.2 + 0.7 * smooth(k / 1.4), 2.05, 2.7); l = V(7.5, 1.7, -0.2); f = tall ? 54 : 42; sp = 4; if (S.mode === 'idle' && k > 2.2) shot('front'); }
    turn(p); turn(l); p.sub(l).multiplyScalar(S.shot === 'front' || S.shot === 'close' || S.shot === 'throw' ? wide : 1).add(l); p.y = Math.max(p.y, 0.35); if (eye.fresh) { eye.p.copy(p); eye.l.copy(l); eye.fov = f; eye.fresh = false; } const q = 1 - Math.exp(-sp * dt); eye.p.lerp(p, q); eye.l.lerp(l, q); eye.fov += (f - eye.fov) * q; camera.position.copy(eye.p); camera.fov = eye.fov; camera.updateProjectionMatrix(); camera.lookAt(eye.l); fin.u.rush && (fin.u.rush.value = S.shot === 'chase' && !stage.calm ? 0.1 * Math.exp(-k * 5) : S.shot === 'close' ? 0.012 * S.charge : 0);
  }
  reset(); return act;
}
