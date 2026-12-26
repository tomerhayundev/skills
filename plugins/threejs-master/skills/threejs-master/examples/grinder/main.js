import * as THREE from 'three/webgpu';
import { Fn, vec3, float, mix, smoothstep, screenUV, uniform, positionWorld, length } from 'three/tsl';
import { createStage, finish, studio, Track, Spring, shift, clamp, smooth, lerp, rng } from '@kit/index.js';
import { makeParts, makeBeans, makeGrounds } from './parts.js';

// where on the page each picture is reached; the copy in index.html has the same five stops
export const STOPS = [0, 0.27, 0.53, 0.77, 1];
export const mount = (host, o = {}) => createStage(host, build, { fov: 26, near: 0.1, far: 60, exposure: 1.12, touch: 'pan-y', tiers: { high: { traa: false, samples: 4, ao: false } }, ...o });

function build(stage) {
  const { scene, camera } = stage, look = uniform(new THREE.Vector2(0.5, 0.5)), wide = uniform(1), grow = uniform(1);
  scene.backgroundNode = Fn(() => { const d = length(screenUV.sub(look).mul(vec3(wide, 1, 0).xy)); return mix(vec3(0.62, 0.66, 0.585), vec3(0.235, 0.275, 0.235), smoothstep(0.05, 0.95, d)); })();
  const room = studio(stage, { room: '#7b8278', floor: '#3b403a', radius: 2.6, env: 0.85, key: { at: [-48, 46], power: 2.6, color: '#fff0dc' }, cards: [{ at: [-68, 18, 6], size: [3.2, 9], power: 15, color: '#fff6ea', edge: 0.6, grad: 'x' }, { at: [62, 12, 6], size: [1.1, 9], power: 13, color: '#eaf3ff', edge: 0.5 }, { at: [8, 74, 6], size: [6, 3], power: 3.4, edge: 0.8 }, { at: [18, 4, 6.5], size: [2.6, 8], power: 0.012, color: '#0b0d0b', edge: 0.6 }, { at: [172, 25, 6], size: [6, 5], power: 3.2, edge: 0.8 }] });
  const { root, parts } = makeParts(), rig = new THREE.Group(); rig.add(root); scene.add(rig);
  const floorM = new THREE.ShadowNodeMaterial({ opacity: 0.4, color: '#1d241b' }), floor = new THREE.Mesh(new THREE.PlaneGeometry(14, 14).rotateX(-Math.PI / 2), floorM); floor.receiveShadow = true; scene.add(floor);
  const touch = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, color: '#141a13' }); touch.opacityNode = smoothstep(0.42, 0.17, length(positionWorld.xz)).pow(1.7).mul(0.62).mul(grow); const pool = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 1.2).rotateX(-Math.PI / 2), touch); pool.position.y = 0.002; scene.add(pool);
  const N = 46, M = Math.round(420 * stage.tier.density), beans = makeBeans(N), dust = makeGrounds(M), R = rng(4), seed = Array.from({ length: Math.max(N, M) }, () => ({ a: R.range(0, 6.283), t: R(), s: R.range(0.85, 1.12), x: R.range(-1, 1), y: R.range(-1, 1), z: R.range(-1, 1), r: R() })); root.add(beans, dust);
  const fin = finish(stage, { glow: { strength: 0.12, radius: 0.5, threshold: 1.6 }, contrast: 1.06, saturate: 1.06, vignette: 0.12, grain: 0.012 });

  // five stops for a wide desk, five for a phone: the same story, framed again and not merely shrunk
  const S = (at, eye, aim, fov) => ({ at: STOPS[at], eye, look: aim, fov });
  const desk = new Track([S(0, [2.6, 2.15, 5.0], [0.12, 0.86, 0], 24), S(1, [0.4, 1.45, 6.7], [0, 1.1, 0], 26), S(2, [0.75, 1.35, 1.95], [0, 0.86, 0], 24), S(3, [-0.95, -0.16, 1.75], [0, 0.56, 0], 24), S(4, [-2.7, 2.5, 5.2], [0.1, 0.86, 0], 24)], { hold: 0.3 });
  const phone = new Track([S(0, [2.6, 2.1, 6.6], [0.12, 0.88, 0], 26), S(1, [1.2, 1.6, 14.6], [0, 1.12, 0], 28), S(2, [0.75, 1.4, 2.9], [0, 0.86, 0], 26), S(3, [-1.2, -0.2, 2.9], [0, 0.6, 0], 26), S(4, [-2.7, 2.4, 6.8], [0.1, 0.88, 0], 26)], { hold: 0.3 });
  const roomFor = [[0.19, 0], [0.0, 0.1], [0.2, 0], [0.2, 0], [0.19, 0]], roomPhone = [0.13, 0.1, 0.15, 0.13, 0.13];
  const flow = new Spring(0, 1.7, 1), drag = new Spring(0, 1.1, 0.75), q = new THREE.Quaternion(), m4 = new THREE.Matrix4(), v = new THREE.Vector3(), sc = new THREE.Vector3(), e = new THREE.Euler(); let want = 0, spin = 0, held = null;
  const measure = () => { const d = document.documentElement; want = clamp(d.scrollTop / Math.max(1, d.scrollHeight - innerHeight)); if (stage.calm) want = STOPS.reduce((a, b) => (Math.abs(b - want) < Math.abs(a - want) ? b : a)); stage.invalidate(); };
  stage.listen(window, 'scroll', measure, { passive: true }); stage.onResize.push(measure); measure(); flow.x = want; if (stage.query.has('p')) { want = +stage.query.get('p'); flow.x = want; }
  // a sideways pull turns it; let go and it swings back. Up and down still scrolls the page.
  stage.listen(stage.canvas, 'pointerdown', (ev) => { held = { x: ev.clientX, from: drag.to }; stage.canvas.setPointerCapture(ev.pointerId); }); stage.listen(stage.canvas, 'pointermove', (ev) => { if (held) drag.to = held.from + (ev.clientX - held.x) * 0.009; }); for (const n of ['pointerup', 'pointercancel']) stage.listen(stage.canvas, n, () => { held = null; drag.to = 0; });
  const labels = [...document.querySelectorAll('[data-part]')].map((el) => ({ el, part: parts[el.dataset.part], y: +el.dataset.y }));
  const bump = (p, a, b, c, d) => smooth(clamp((p - a) / (b - a))) * (1 - smooth(clamp((p - c) / (d - c))));
  const names = Object.keys(parts);

  const near = (a, to) => { const d = (to - a) % 6.2832; return d > 3.1416 ? d - 6.2832 : d < -3.1416 ? d + 6.2832 : d; }; // the shortest way round to a set angle

  return {
    flow, parts,
    update(t, dt) {
      const p = stage.calm ? (flow.x = want) : dt ? flow.step(dt, want) : flow.x, tall = stage.size.aspect < 0.9, turnBy = drag.step(dt);
      const apart = bump(p, 0.05, 0.22, 0.32, 0.43), mill = bump(p, 0.36, 0.47, 0.6, 0.68), lay = tall ? 0.12 : 1.82, tune = bump(p, 0.63, 0.73, 0.83, 0.93);
      names.forEach((n, i) => { const { group, lift } = parts[n], late = Math.abs(lift) < 0.01 ? 0 : (1 - Math.abs(lift) / 2) * 0.35, k = smooth(clamp((apart - late) / (1 - 0.35))); group.position.y = lift * k; });
      // to show the cutting, everything above the ring slides up out of the frame and the cup drops away
      for (const n of ['body', 'axle', 'lid', 'crank', 'knob', 'nut']) parts[n].group.position.y += 1.25 * mill; parts.axle.group.position.y -= 1.25 * mill; parts.cup.group.position.y -= 1.5 * Math.max(mill, tune); parts.dial.group.position.y -= 0.0; parts.cone.group.position.y += 0.1 * mill; parts.ring.group.position.y -= 0.035 * mill;
      if (!stage.calm) spin += dt * (0.55 * (1 - apart) * (p > 0.9 || p < 0.03 ? 1 : 0.2) + 2.1 * mill); const turn = spin + p * 5; for (const n of ['crank', 'knob', 'nut', 'axle', 'cone']) parts[n].group.rotation.y = -turn - 0.6 + near(-turn - 0.6, n === 'cone' ? 0 : Math.PI) * apart; parts.dial.group.rotation.y = tune ? -(p - 0.77) * 26 : 0; { const close = 0.028 * Math.sin((p - 0.77) * 26) * tune; for (const n of ['dial', 'cone']) parts[n].group.position.y += close; } // the dial winds the cone nearer to the ring and away again
      rig.rotation.set(0, turnBy + 0.5 * apart, 0); root.rotation.z = -lay * apart; root.position.set(0, 0.98, 0).applyAxisAngle(v.set(0, 0, 1), -lay * apart).multiplyScalar(-1); root.position.y += 0.98 + 0.12 * apart; const air = 1 - Math.max(apart, mill, tune); floor.visible = air > 0.02; floorM.opacity = 0.4 * air; grow.value = air;

      beans.visible = dust.visible = mill > 0.01; if (beans.visible) {
        for (let i = 0; i < N; i++) { const s = seed[i], u = (t * 0.27 + s.t) % 1, drop = 1.55 - u * 0.86, near = smooth(clamp((1.02 - drop) / 0.2)), a = s.a - near * u * 3.2, rad = lerp(0.05 + 0.12 * s.r, 0.128, near); v.set(Math.sin(a) * rad, drop + (1 - mill) * 0.9, Math.cos(a) * rad); e.set(s.x * 3 + t * s.x * 4 * (1 - near * 0.6), s.y * 3 + t * s.y * 3, s.z * 3 + t * s.z * 4 * (1 - near * 0.6)); beans.setMatrixAt(i, m4.compose(v, q.setFromEuler(e), sc.setScalar(s.s * (1 - smooth(clamp((u - 0.9) / 0.1)))))); } beans.instanceMatrix.needsUpdate = true;
        for (let i = 0; i < M; i++) { const s = seed[i], u = (t * 0.62 + s.t) % 1, rad = 0.15 + 0.012 * s.x + 0.05 * u * s.y; v.set(Math.sin(s.a) * rad, 0.6 - 0.05 * u - 0.55 * u * u, Math.cos(s.a) * rad); dust.setMatrixAt(i, m4.compose(v, q.setFromEuler(e.set(s.x * 9, s.y * 9, t * 5 * s.z)), sc.setScalar(s.s * (0.5 + 0.9 * s.r) * mill * (1 - smooth(clamp((u - 0.55) / 0.45)))))); } dust.instanceMatrix.needsUpdate = true; }

      const shot = (tall ? phone : desk).sample(p); camera.position.copy(shot.eye); camera.fov = shot.fov; camera.up.set(0, 1, 0); camera.lookAt(shot.look); camera.updateProjectionMatrix(); const k = shot.index, ox = tall ? 0 : lerp(roomFor[k][0], roomFor[k + 1][0], shot.t), oy = tall ? lerp(roomPhone[k], roomPhone[k + 1], shot.t) : lerp(roomFor[k][1], roomFor[k + 1][1], shot.t); shift(camera, shot.eye.distanceTo(shot.look), ox, oy); camera.updateMatrixWorld(); look.value.set(0.5 + ox, 0.5 - oy); wide.value = Math.max(0.75, stage.size.aspect * 0.72);
      root.updateWorldMatrix(true, true); const show = clamp((apart - 0.86) / 0.14); for (const { el, part, y } of labels) { el.style.opacity = show; if (show > 0) { v.set(0, y, 0).applyMatrix4(part.group.matrixWorld).project(camera); el.style.transform = `translate(${((v.x + 1) / 2) * stage.size.width}px, ${((1 - v.y) / 2) * stage.size.height}px)`; } }
    },
    render: fin.render, compile: fin.compile, dispose: fin.dispose,
  };
}
