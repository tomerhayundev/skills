// The sheet: one thing, large, on a plain ground, from every side and in every state. No face and no hand is shown to anybody before it was looked at here.
import * as THREE from 'three/webgpu';
import { createStage } from './stage.js';
import { finish } from './finish.js';
import { ink } from './toon.js';

// rows: one function a row, (column) => an object standing round its own origin; a mood, a grip or a pose each. yaw: degrees, one a column. gap: metres from one to the next.
// ?yaw=0,35,90,180&pitch=10&zoom=1.2&sun=-5 in the address win over what is written here.
export async function sheet(host, { rows, yaw = [0, 35, 90, 180], gap = 0.38, tall = gap * 1.1, pitch = 0, zoom = 1, sun = 5, ground = '#a59cc9', shade = '#8878b6', lit = '#fff0e0' }) {
  const q = new URLSearchParams(location.search), num = (k, d) => (q.has(k) ? +q.get(k) : d), Y = q.has('yaw') ? q.get('yaw').split(',').map(Number) : yaw, z = num('zoom', zoom), tip = num('pitch', pitch) * Math.PI / 180;
  return createStage(host, (stage) => {
    const { scene, camera } = stage; scene.background = new THREE.Color(ground); const fin = finish(stage, { glow: { strength: 0, radius: 0, threshold: 5 }, vignette: 0, grain: 0 });
    const light = new THREE.DirectionalLight(lit, 0.95); light.position.set(num('sun', sun), 7, 6); scene.add(light); ink.light.value.copy(light.position).normalize(); ink.shade.value.set(shade);
    rows.forEach((make, r) => Y.forEach((y, c) => { const turn = new THREE.Group(), tilt = new THREE.Group(); turn.add(make(c)); turn.rotation.y = y * Math.PI / 180; tilt.add(turn); tilt.rotation.x = tip; tilt.position.set((c - (Y.length - 1) / 2) * gap, ((rows.length - 1) / 2 - r) * tall, 0); scene.add(tilt); }));
    return { update() { const d = Math.max(rows.length * tall, Y.length * gap / stage.size.aspect) / 2 / Math.tan(5 * Math.PI / 180) / z; Object.assign(camera, { fov: 10, near: d * 0.2, far: d * 4 }); camera.position.set(0, 0, d); camera.lookAt(0, 0, 0); camera.updateProjectionMatrix(); }, render: fin.render, compile: fin.compile, dispose: fin.dispose };
  }, { tiers: { high: { ao: false, traa: false, samples: 4 } }, toneMapping: THREE.NeutralToneMapping, exposure: 1, calm: true, label: 'Sheet: every side and every state' });
}
