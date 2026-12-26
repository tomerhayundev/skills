// Iced tea with lemon, ice and mint, to turn with a finger. 1 unit = 1 cm. All of the glass and what is in it is traced by kit/clear.js;
// the table and the garden behind are one function, so the glass bends exactly what is seen.
import * as THREE from 'three/webgpu';
import { createStage, finish, clear, backdrop, damp, Sound } from '@kit/index.js';
import { around } from './world.js';
import { makeBodies } from './glass.js';

const host = document.querySelector('#view'), hint = document.querySelector('#hint'), mute = document.querySelector('#mute');

createStage(host, (stage) => {
  const { bodies, live } = makeBodies();
  const drink = clear({ box: [[-7, -0.05, -7], [7, 19, 7]], around, bodies, rays: stage.tier.name === 'low' ? 1 : 2, bounces: 14, steps: 72, eps: 0.004 });
  stage.scene.add(backdrop(around, 300), drink.mesh);
  const fin = finish(stage, { glow: { strength: 0.06, radius: 0.4, threshold: 2.2 }, contact: { radius: 0.01, scale: 0 }, vignette: 0.26, saturate: 1.04, contrast: 1.12, grain: 0.012 });

  const sound = new Sound(); let muted = false;
  try { muted = localStorage.getItem('tea-mute') === '1'; } catch {}
  const label = () => { mute.textContent = muted ? 'צליל: כבוי' : 'צליל: פועל'; mute.setAttribute('aria-pressed', String(muted)); };
  label();
  stage.listen(mute, 'click', () => { muted = !muted; sound.wake(); sound.mute(muted); try { localStorage.setItem('tea-mute', muted ? '1' : '0'); } catch {} label(); });
  sound.mute(muted);
  // ice against glass: two or three short high rings, each a little different
  let lastClink = 0;
  const clink = (strength) => {
    const now = performance.now(); if (muted || now - lastClink < 130) return; lastClink = now;
    const base = 2300 + Math.random() * 1400;
    for (const [k, l] of [[1, 0.22], [1.53, 0.12], [2.31, 0.06]]) sound.thump({ from: base * k, to: base * k * 0.99, time: 0.09 + Math.random() * 0.07, level: l * strength });
  };

  let turn = 0, spin = stage.calm ? 0 : 0.5, lift = 10, down = null, ice = 0, iceV = 0, moved = false;
  const touched = () => { if (moved) return; moved = true; hint.style.opacity = 0; };
  stage.listen(host, 'pointerdown', (e) => { down = [e.clientX, e.clientY, e.timeStamp]; spin = 0; host.setPointerCapture(e.pointerId); sound.wake(); });
  stage.listen(host, 'pointermove', (e) => {
    if (!down) return; const k = 5.5 / Math.max(360, host.clientWidth), dx = (e.clientX - down[0]) * k, dt = Math.max(8, e.timeStamp - down[2]) / 1000;
    turn += dx; spin = THREE.MathUtils.clamp(dx / dt, -5, 5); lift = THREE.MathUtils.clamp(lift + (e.clientY - down[1]) * 0.09, 5, 38); down = [e.clientX, e.clientY, e.timeStamp]; touched();
  });
  for (const type of ['pointerup', 'pointercancel']) stage.listen(host, type, (e) => { if (down && e.timeStamp - down[2] > 80) spin = 0; down = null; });
  stage.listen(host, 'keydown', (e) => {
    const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key], u = { ArrowUp: 1, ArrowDown: -1 }[e.key]; if (!d && !u) return;
    e.preventDefault(); sound.wake(); touched(); if (d) spin += d * 1.4; if (u) lift = THREE.MathUtils.clamp(lift + u * 3, 5, 38);
  });

  let shownLift = lift;
  return {
    interactive: true, settle: drink.fine, render: fin.render, compile: fin.compile, dispose() { fin.dispose(); drink.dispose(); sound.dispose(); },
    update(t, dt) {
      if (!down) { turn += spin * dt; spin = damp(spin, 0, stage.calm ? 8 : 2.2, dt); }
      // the ice floats: it does not go round with the glass at once, it follows, goes past a little and knocks
      const before = iceV; if (dt > 0) { iceV += ((turn - ice) * 14 - iceV * 3.2) * dt; ice += iceV * dt; }
      const lag = THREE.MathUtils.clamp(turn - ice, -0.55, 0.55); if (turn - ice !== lag) ice = turn - lag;
      if (Math.abs(iceV - before) > 0.09 || (Math.abs(lag) > 0.2 && Math.random() < dt * 5)) clink(Math.min(1, 0.35 + Math.abs(lag)));
      live.ice.value = lag; // how far the ice is behind, seen from the glass
      drink.mesh.rotation.y = turn; drink.mesh.updateMatrixWorld();
      shownLift = damp(shownLift, lift, 9, dt || 1);
      const a = stage.size.aspect, k = Math.tan(THREE.MathUtils.degToRad(stage.camera.fov / 2)), far = Math.max(10.8 / k, 6 / (k * a));
      const e = THREE.MathUtils.degToRad(shownLift), y = a < 0.8 ? 8.8 : 9.3;
      stage.camera.position.set(0, y + Math.sin(e) * far, Math.cos(e) * far); stage.camera.lookAt(0, y, 0);
      const busy = !!down || Math.abs(spin) > 0.004 || Math.abs(iceV) > 0.004 || Math.abs(lag) > 0.004 || Math.abs(shownLift - lift) > 0.02;
      if (!busy) spin = 0;
      return busy; // false: nothing moves, one fine picture, then the card sleeps
    },
  };
}, { fov: 24, near: 2, far: 800, shadows: false, toneMapping: THREE.NeutralToneMapping, tiers: { high: { ao: false, traa: false, samples: 0 }, mid: { ao: false, traa: false, samples: 0 } }, label: 'כוס זכוכית עם תה קר, קוביות קרח, פלחי לימון, עלי נענע וקשית, על שולחן עץ בגינה. גררו כדי לסובב.' })
  .catch((e) => { console.error(e); hint.textContent = 'הדפדפן הזה לא מצליח להציג תלת־ממד'; });
