// The stage: renderer, size, loop, calm mode, seeking, waking and sleeping, giving memory back.
// A scene is a function: (stage) => { update(t, dt), render?(), dispose?() }
import * as THREE from 'three/webgpu';
import { TIERS, Governor, guessTier } from './quality.js';
import { Meter } from './meter.js';

const query = () => new URLSearchParams(globalThis.location?.search ?? '');

export async function createStage(host, build, options = {}) {
  const q = query();
  const opts = { fov: 40, near: 0.1, far: 400, step: 1 / 60, label: '', shadows: true, exposure: 1, toneMapping: THREE.AgXToneMapping, governed: true, touch: 'none', ...options };
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');

  const forceWebGL = q.has('webgl');
  const touch = matchMedia('(pointer: coarse)').matches;
  // MSAA belongs to the canvas only when nothing is drawn after the scene; finish.js asks for its own samples.
  const renderer = new THREE.WebGPURenderer({ antialias: true, forceWebGL, powerPreference: 'high-performance' });
  try {
    await renderer.init();
  } catch (error) {
    renderer.dispose();
    host.dataset.stage = 'failed'; // the poster stays: see css in references/fallback.md
    throw error;
  }
  const webgpu = !renderer.backend.isWebGLBackend;

  const name = q.get('tier') ?? opts.tier ?? guessTier({
    webgpu, touch, memory: navigator.deviceMemory ?? 8, cores: navigator.hardwareConcurrency ?? 8,
    pixels: host.clientWidth * host.clientHeight * Math.min(devicePixelRatio, 2) ** 2,
  });
  const tier = { ...TIERS[name] ?? TIERS.mid, ...opts.tiers?.[name] };

  renderer.shadowMap.enabled = opts.shadows;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.toneMapping = opts.toneMapping;
  renderer.toneMappingExposure = opts.exposure;

  const canvas = renderer.domElement; // touch: 'none' for a game that owns the screen, 'pan-y' for a scene inside a page: a finger on it must still scroll the page
  canvas.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;display:block;opacity:0;transition:opacity .5s ease;touch-action:' + opts.touch;
  if (opts.label) { canvas.setAttribute('role', 'img'); canvas.setAttribute('aria-label', opts.label); }
  else canvas.setAttribute('aria-hidden', 'true');
  if (getComputedStyle(host).position === 'static') host.style.position = 'relative';
  host.append(canvas);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(opts.fov, 1, opts.near, opts.far);
  const cleanups = [];

  const stage = {
    THREE, host, canvas, renderer, scene, camera, tier, webgpu, touch, query: q,
    calm: reduced.matches || q.has('calm'),
    time: 0, frame: 0, size: { width: 1, height: 1, aspect: 1 },
    meter: new Meter(renderer),
    onResize: [],
    // listen() is addEventListener that is taken back on dispose
    listen(target, type, fn, o) { target.addEventListener(type, fn, o); cleanups.push(() => target.removeEventListener(type, fn, o)); },
    own(thing) { cleanups.push(() => thing.dispose()); return thing; },
  };

  const governor = new Governor({ ceiling: Math.min(devicePixelRatio, tier.pixelRatio), floor: Math.min(devicePixelRatio, tier.floor) });
  stage.governor = governor;
  if (q.has('ratio')) { governor.ratio = +q.get('ratio'); opts.governed = false; }

  function resize() {
    const width = Math.max(1, host.clientWidth), height = Math.max(1, host.clientHeight);
    Object.assign(stage.size, { width, height, aspect: width / height });
    camera.aspect = width / height;
    renderer.setPixelRatio(governor.ratio);
    renderer.setSize(width, height, false);
    for (const fn of stage.onResize) fn(stage.size);
    camera.updateProjectionMatrix();
    stage.invalidate();
  }

  let seen = true, running = false, dead = false, last = 0, dirty = true, frozen = q.has('t'), exact = frozen;
  stage.invalidate = () => { dirty = true; };

  let act = { update() {} };
  const draw = () => { stage.meter.before(); (act.render ?? (() => renderer.render(scene, camera)))(); stage.meter.after(); };

  // One step of the world. dt never exceeds a twentieth of a second: after a pause the world goes on, it does not jump.
  function advance(dt) {
    stage.time += dt; stage.frame++;
    return act.update(stage.time, dt);
  }
  // A scene whose update() returns false has nothing new to show: one last picture, as fine as `settle(true)` can make it, and then the card sleeps.
  let resting = false;
  function loop(now) {
    if (dead) return;
    const ms = last ? now - last : 16.7; last = now;
    if (frozen) { if (dirty) { dirty = false; draw(); } return; }
    if (stage.calm && !act.interactive) { if (!dirty) return; dirty = false; act.update(stage.time, 0); draw(); return; }
    const still = advance(Math.min(ms / 1000, 0.05)) === false && !dirty; dirty = false;
    if (still) { if (!resting) { resting = true; act.settle?.(true); draw(); } return; }
    if (resting) { resting = false; act.settle?.(false); }
    draw();
    stage.meter.push(ms);
    if (opts.governed) {
      const change = governor.push(ms);
      if (change?.ratio) resize();
      if (change?.starved) act.simplify?.();
    }
  }
  function wake() {
    const want = seen && !document.hidden && !dead;
    if (want === running) return;
    running = want; last = 0;
    renderer.setAnimationLoop(want ? loop : null);
  }

  // Seek: go to second t in equal steps from the start, so frame N is the same picture every time it is asked for.
  stage.seek = (t) => {
    frozen = true;
    if (t < stage.time || !exact) { act.reset?.(); stage.time = 0; stage.frame = 0; exact = true; } // live frames have uneven steps: start again
    const n = Math.round((t - stage.time) / opts.step);
    for (let i = 0; i < n; i++) advance(opts.step);
    if (n <= 0) act.update(stage.time, 0);
    resting = true; act.settle?.(true); draw();
    return stage.time;
  };
  stage.play = () => { frozen = false; exact = false; last = 0; };
  stage.pause = () => { frozen = true; };

  const clock = [performance.now()], mark = () => clock.push(performance.now()); // stage.took: where the time before the first picture went
  act = (await build(stage)) ?? act; mark();
  stage.act = act;

  resize();
  const ro = new ResizeObserver(resize); ro.observe(host);
  const io = new IntersectionObserver((e) => { seen = e[0].isIntersecting; wake(); }, { rootMargin: '80px' }); io.observe(host);
  stage.listen(document, 'visibilitychange', wake);
  stage.listen(reduced, 'change', (e) => { stage.calm = e.matches; stage.invalidate(); });
  renderer.onDeviceLost = () => { host.dataset.stage = 'lost'; stage.dispose(); opts.onLost?.(); };

  // Build every shader while the poster still shows. A thing that starts hidden, empty or out of view is built only when it first appears,
  // and that is a freeze in the middle of the action: so everything is shown once, compiled, drawn once, and hidden again.
  act.update(0, 0);
  const back = expose(scene);
  try { await (act.compile ? act.compile() : renderer.compileAsync(scene, camera)); } catch (e) { console.warn('precompile skipped:', e.message); }
  mark(); draw(); await settled(renderer); back(); mark(); stage.took = { build: Math.round(clock[1] - clock[0]), shaders: Math.round(clock[2] - clock[1]), card: Math.round(clock[3] - clock[2]) };
  if (q.has('t')) stage.seek(+q.get('t') || 0); else draw();
  await settled(renderer);

  let disposed = false;
  stage.dispose = () => {
    if (disposed) return; disposed = true; dead = true;
    renderer.setAnimationLoop(null);
    ro.disconnect(); io.disconnect();
    act.dispose?.();
    for (const fn of cleanups.splice(0).reverse()) fn();
    release(scene);
    renderer.dispose();
    canvas.remove();
  };

  wake();
  requestAnimationFrame(() => { canvas.style.opacity = 1; host.dataset.stage = 'on'; });
  if (q.has('meter')) stage.meter.show(host, () => ({ tier: tier.name, ratio: +governor.ratio.toFixed(2), backend: webgpu ? 'WebGPU' : 'WebGL2' }));
  globalThis.__stage = stage; // for scripts/look.mjs and the tests
  return stage;
}

// compileAsync answers when the work is handed over, not when the card has done it. Fade the poster then, and the first seconds stand still.
const settled = async (renderer) => { const b = renderer.backend; if (b.device) await b.device.queue.onSubmittedWorkDone(); else b.gl?.finish(); };

// Lights are left alone: another number of lights is another shader.
function expose(root) {
  const undo = [];
  const lit = (o) => { let has = false; o.traverse((c) => { has ||= c.isLight; }); return has; };
  const seen = new Set(); // one of each kind is enough: the same surface on the same sort of shape is the same shader
  root.traverse((o) => {
    if (!o.material || !o.geometry) return;
    const g = o.geometry, key = `${[o.material].flat().map((m) => m.uuid)} ${Object.keys(g.attributes)} ${o.type} ${!!o.isInstancedMesh} ${o.castShadow} ${o.receiveShadow}`;
    if (seen.has(key)) return; seen.add(key);
    for (let a = o; a; a = a.parent) if (!a.visible && !lit(a)) { a.visible = true; undo.push(() => { a.visible = false; }); }
    if (o.frustumCulled) { o.frustumCulled = false; undo.push(() => { o.frustumCulled = true; }); }
    if (o.isInstancedMesh && o.count === 0) { o.count = 1; undo.push(() => { o.count = 0; }); }
    if (g.isInstancedBufferGeometry && g.instanceCount === 0) { g.instanceCount = 1; undo.push(() => { g.instanceCount = 0; }); }
  });
  return () => undo.forEach((f) => f());
}

// Everything the graphics card holds has to be given back by hand; removing a mesh from the scene frees nothing.
export function release(root) {
  const seen = new Set();
  const free = (x) => { if (x && !seen.has(x) && x.dispose) { seen.add(x); x.dispose(); } };
  root.traverse((o) => {
    free(o.geometry);
    for (const m of [o.material].flat()) {
      if (!m) continue;
      for (const v of Object.values(m)) if (v?.isTexture) free(v);
      free(m);
    }
    if (o.isInstancedMesh || o.isBatchedMesh || o.isSkinnedMesh) free(o.isSkinnedMesh ? o.skeleton : o);
    if (o.isLight) free(o);
  });
  free(root.environment); free(root.background);
  root.clear();
}
