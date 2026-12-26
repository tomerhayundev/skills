// A perfume bottle: heavy glass, amber liquid, a tube, a stopper. Shows kit/clear.js: things inside one another, and one function for all that is around them.
import * as THREE from 'three/webgpu';
import { Fn, vec2, vec3, float, mix, smoothstep, length, dot, normalize, max, min, abs, pow, select, step } from 'three/tsl';
import { createStage, finish, clear, backdrop, form, IOR, damp, grain } from '@kit/index.js';

// 1 unit = 1 cm. A pale stone sill, a bright low window behind the bottle: clear things are lit by what stands behind them.
const around = (o, d) => {
  const h = d.y, wall = mix(vec3(0.62, 0.45, 0.3), vec3(0.34, 0.27, 0.23), smoothstep(-0.1, 0.55, h));
  const pane = (dir, w, t, soft) => { const c = new THREE.Vector3(...dir).normalize(), f = dot(d, vec3(c.x, c.y, c.z)), r = new THREE.Vector3(0, 1, 0).cross(c).normalize(), k = c.clone().cross(r); const q = max(abs(dot(d, vec3(r.x, r.y, r.z)).div(max(f, 1e-3))).sub(w), abs(dot(d, vec3(k.x, k.y, k.z)).div(max(f, 1e-3))).sub(t)); return smoothstep(soft, -soft, q).mul(step(0, f)); };
  let c = wall.add(vec3(1.25, 0.85, 0.5).mul(pow(max(dot(d, normalize(vec3(-0.18, 0.1, -1))), 0), 14)));
  c = c.mul(smoothstep(0.62, 0.8, abs(d.x)).mul(smoothstep(0.15, -0.35, d.z)).mul(0.75).oneMinus()); // dark walls to both sides: they draw the edges of the glass
  c = c.add(vec3(3.2, 3.0, 2.7).mul(pane([-1, 0.35, 0.5], 0.22, 0.6, 0.04))).add(vec3(2.4, 2.4, 2.5).mul(pane([1, 0.25, 0.1], 0.07, 0.7, 0.03))).add(vec3(1.4, 1.3, 1.2).mul(pane([0, 1, 0.2], 0.5, 0.4, 0.2)));
  const t = o.y.negate().div(min(d.y, -1e-3)), p = o.xz.add(d.xz.mul(t)), r = length(p), n = grain(p.mul(0.021)), fine = grain(p.mul(0.16)).g;
  const away = normalize(vec2(0.25, 1)), a = dot(p, away), s = dot(p, vec2(away.y, away.x.negate()));
  let stone = mix(vec3(0.5, 0.43, 0.36), vec3(0.66, 0.59, 0.5), n.r.mul(0.7).add(fine.mul(0.3)));
  stone = stone.mul(smoothstep(0.6, 3.6, max(abs(p.x).sub(1.2), abs(p.y).sub(0.2))).mul(0.45).add(0.55)).mul(smoothstep(4.2, 1.6, abs(s)).mul(smoothstep(-1, 1.5, a)).mul(smoothstep(12, 3, a)).mul(0.42).oneMinus());
  stone = stone.add(vec3(1.1, 0.46, 0.08).mul(smoothstep(2.0, 0.2, abs(s)).mul(smoothstep(1.2, 3.2, a)).mul(smoothstep(9, 3.6, a)).mul(n.a.mul(0.8).add(0.4)).mul(0.7)));
  return select(d.y.lessThan(-1e-3), mix(stone.mul(1.05), c, smoothstep(14, 60, r)), c);
};

createStage(document.querySelector('#view'), (stage) => {
  const outer = (p) => form.block(p.sub(vec3(0, 3.6, 0)), vec3(2.7, 3.6, 1.35), 0.35), room = (p) => form.block(p.sub(vec3(0, 3.95, 0)), vec3(2.2, 2.75, 0.88), 0.3);
  const neck = (p) => form.cup(p, 6.9, 8.5, 0.82, 0.8, 0.08), bore = (p) => form.cup(p, 6.3, 8.7, 0.48, 0.48);
  const bottle = clear({
    box: [[-3, -0.05, -1.7], [3, 11, 1.7]], around, rays: 2,
    bodies: [
      { d: (p) => form.rod(p, vec3(0, 7.6, 0), vec3(0.5, 1.5, 0), 0.13), ior: 1.42, tint: '#e9eef0', depth: 0.6 },                 // the tube
      { d: (p) => form.cup(p, 8.35, 10.7, 1.02, 1.02, 0.16), solid: (p, n, d) => { const l = max(dot(n, normalize(vec3(-0.75, 0.45, 0.5))), 0), e = pow(float(1).sub(abs(dot(n, d))), 3); return vec3(0.03, 0.024, 0.02).add(vec3(1.1, 1, 0.9).mul(pow(l, 22)).mul(0.8)).add(vec3(0.5, 0.42, 0.34).mul(e)); } }, // the stopper
      { d: (p) => max(form.block(p.sub(vec3(0, 3.95, 0)), vec3(2.202, 2.752, 0.882), 0.3), p.y.sub(5.35)), ior: IOR.alcohol, tint: '#f0a02c', depth: 2.6 }, // the perfume, a hair into the wall
      { d: (p) => form.hollow(min(outer(p), neck(p)), min(room(p), bore(p))), ior: IOR.glass, tint: '#eef6f2', depth: 6 },
    ],
  });
  stage.scene.add(backdrop(around), bottle.mesh);
  const fin = finish(stage, { glow: { strength: 0.14, radius: 0.6, threshold: 1.5 }, contact: { radius: 0.01, scale: 0 }, contrast: 1.06, saturate: 1.05, grain: 0.018, vignette: 0.24 });
  let turn = -0.5, spin = 0.9, rise = 0.16, down = null; const host = stage.host ?? document.querySelector('#view');
  stage.listen(host, 'pointerdown', (e) => { down = [e.clientX, e.clientY]; host.setPointerCapture(e.pointerId); });
  stage.listen(host, 'pointermove', (e) => { if (!down) return; const k = 6 / Math.max(360, host.clientWidth); spin = (e.clientX - down[0]) * k * 60; turn += (e.clientX - down[0]) * k; rise = THREE.MathUtils.clamp(rise + (e.clientY - down[1]) * 0.002, 0.05, 0.6); down = [e.clientX, e.clientY]; });
  for (const t of ['pointerup', 'pointercancel']) stage.listen(host, t, () => { down = null; });
  return {
    interactive: true, settle: bottle.fine, render: fin.render, compile: fin.compile, dispose() { fin.dispose(); bottle.dispose(); },
    update(t, dt) {
      if (!down) { turn += spin * dt; spin = damp(spin, 0, 2.4, dt); }
      bottle.mesh.rotation.y = turn; bottle.mesh.updateMatrixWorld();
      const k = Math.tan(THREE.MathUtils.degToRad(12)), far = Math.max(7.6 / k, 4.4 / (k * stage.camera.aspect));
      stage.camera.position.set(0, 5 + Math.sin(rise) * far, Math.cos(rise) * far); stage.camera.lookAt(0, 5, 0);
      return !!down || Math.abs(spin) > 0.002; // false: nothing moves, the card may sleep
    },
  };
}, { fov: 24, near: 1, far: 500, shadows: false, toneMapping: THREE.NeutralToneMapping, tiers: { high: { ao: false, traa: false, samples: 0 }, mid: { ao: false, traa: false, samples: 0 } }, label: 'A glass perfume bottle with amber liquid. Drag to turn it.' });
