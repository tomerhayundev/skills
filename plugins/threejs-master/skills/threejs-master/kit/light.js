// Light: one sky function that the background, the reflections and the haze all share, a sun that matches it, and a studio made of soft cards.
import * as THREE from 'three/webgpu';
import {
  Fn, uniform, vec3, vec4, float, mix, smoothstep, dot, max, pow, exp, normalize, positionWorld, cameraPosition, positionWorldDirection,
  fog, mx_fractal_noise_float, time, abs, select, uv, color as tslColor,
} from 'three/tsl';
import { SunLight } from 'three/addons/lights/SunLight.js';
import { SunLightNode } from 'three/addons/lights/SunLightNode.js';
import { lerp } from './rand.js';

// zenith, horizon, ground: the dome. glow: round the sun. sun: the lamp. haze: per metre at the ground.
export const SKIES = {
  noon:     { elevation: 58, zenith: '#2f6fc4', horizon: '#a9cbe6', ground: '#8d8a80', glow: '#fff3dc', sun: '#fff4e2', power: 5.2, fill: 0.95, glowSize: 0.12, haze: 0.0006, clouds: 0.35, stars: 0 },
  afternoon:{ elevation: 34, zenith: '#3b73bd', horizon: '#bcd0df', ground: '#8f877a', glow: '#ffe8c4', sun: '#ffe7c4', power: 5.4, fill: 0.95, glowSize: 0.2, haze: 0.001, clouds: 0.4, stars: 0 },
  golden:   { elevation: 21, zenith: '#2f66ba', horizon: '#cfc6bd', ground: '#9a836a', glow: '#ffbd7c', sun: '#ffc489', power: 6.6, fill: 0.9, glowSize: 0.3, haze: 0.00055, clouds: 0.45, stars: 0 },
  dusk:     { elevation: 3,  zenith: '#1f3160', horizon: '#c9778a', ground: '#3a3547', glow: '#ff8a55', sun: '#ff9566', power: 1.4, fill: 0.8, glowSize: 0.7, haze: 0.0026, clouds: 0.5, stars: 0.25 },
  night:    { elevation: 40, zenith: '#070d1f', horizon: '#1b2b4a', ground: '#0a0e18', glow: '#6f8fd0', sun: '#8fb0ff', power: 0.8, fill: 4.2, glowSize: 0.12, haze: 0.0022, clouds: 0.3, stars: 1 },
  overcast: { elevation: 50, zenith: '#a9b4bf', horizon: '#c9ced2', ground: '#80807c', glow: '#ffffff', sun: '#eef2f6', power: 0.8, fill: 1.15, glowSize: 1.2, haze: 0.0016, clouds: 0, stars: 0 },
};

const C = (v) => new THREE.Color(v);

export function sky(stage, { kind = 'afternoon', azimuth = 40, world = true, radius = 12, hazeFall = 0.03, shadowFar = 260, env = 1, look = {} } = {}) {
  const { scene, renderer, tier } = stage;
  const u = {
    zenith: uniform(C(0)), horizon: uniform(C(0)), ground: uniform(C(0)), glow: uniform(C(0)),
    dir: uniform(new THREE.Vector3(0, 1, 0)), size: uniform(0.2), haze: uniform(0.001), clouds: uniform(0), stars: uniform(0), fall: uniform(hazeFall), disc: uniform(1), plain: uniform(0),
  };

  // The colour of the air in a direction. Everything far away ends in this, so there is never a seam at the horizon.
  const air = Fn(([dir]) => {
    const h = dir.y;
    const up = pow(max(h, 0).oneMinus(), 3.2);
    const dome = mix(u.zenith, u.horizon, up);
    const base = mix(dome, u.ground, smoothstep(0.0, -0.25, h));
    const toSun = max(dot(dir, u.dir), 0);
    const wide = pow(toSun, mix(float(48), float(3.5), u.size.clamp(0, 1)));
    return base.add(u.glow.mul(wide.mul(0.55)).mul(smoothstep(-0.3, 0.05, h)));
  });

  const dome = Fn(() => {
    const dir = positionWorldDirection.normalize().toVar();
    const c = air(dir).toVar();
    const toSun = max(dot(dir, u.dir), 0);
    // clouds: flat layer, seen thinner towards the horizon, lit from the sun's side
    const p = dir.xz.div(max(dir.y, 0.04).add(0.12)).mul(1.1);
    const n = mx_fractal_noise_float(vec3(p, time.mul(0.004)), 4, 2.1, 0.52);
    const cover = smoothstep(u.clouds.oneMinus().mul(0.7).sub(0.12), u.clouds.oneMinus().mul(0.7).add(0.5), n.add(0.18)).mul(smoothstep(0.02, 0.22, dir.y));
    const lit = mix(u.horizon.mul(1.05), u.glow.mul(1.25).add(u.horizon.mul(0.4)), pow(toSun, 3).mul(0.7).add(0.15));
    c.assign(mix(c, lit, cover.mul(0.72)));
    // stars: cells on the dome, a few of them bright
    const s = dir.mul(210); const cell = s.floor();
    const rnd = dot(cell, vec3(12.9898, 78.233, 37.719)).sin().mul(43758.5453).fract();
    const star = smoothstep(0.42, 0.05, s.fract().sub(0.5).length()).mul(smoothstep(0.9965, 1.0, rnd)).mul(smoothstep(0.02, 0.35, dir.y));
    c.addAssign(vec3(0.85, 0.9, 1).mul(star).mul(u.stars).mul(cover.oneMinus()).mul(1.6));
    c.addAssign(u.glow.mul(smoothstep(0.99965, 0.9999, toSun).mul(14)).mul(cover.mul(0.8).oneMinus()).mul(u.disc));
    // a camera balances its white: seen as light, the sky is only half as blue as seen as a picture
    c.assign(mix(c, vec3(dot(c, vec3(0.2126, 0.7152, 0.0722))).mul(vec3(1.03, 1, 0.97)), u.plain));
    return vec4(c, 1);
  });

  const material = new THREE.MeshBasicNodeMaterial({ side: THREE.BackSide, depthWrite: false, depthTest: false, fog: false });
  material.colorNode = dome();
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 16), material);
  mesh.frustumCulled = false; mesh.renderOrder = -1000; mesh.name = 'sky';
  mesh.onBeforeRender = (r, s, cam) => { mesh.position.setFromMatrixPosition(cam.matrixWorld); mesh.scale.setScalar(cam.far * 0.5); mesh.updateMatrixWorld(); };
  scene.add(mesh);

  // Haze: thick at the ground, thin above, integrated along the ray; bright towards the sun.
  scene.fogNode = fog(
    air(positionWorldDirection.mul(vec3(1, 0.35, 1)).normalize()),
    Fn(() => {
      const ray = positionWorld.sub(cameraPosition);
      const dy = ray.y.mul(u.fall);
      const thick = select(abs(dy).lessThan(0.001), float(1), exp(dy.negate()).oneMinus().div(dy));
      const amount = u.haze.mul(ray.length()).mul(exp(cameraPosition.y.mul(u.fall).negate())).mul(thick);
      return exp(amount.negate()).oneMinus().clamp(0, 1);
    })(),
  );

  let sun;
  if (world) {
    SunLight.registerNode(SunLightNode);
    sun = new SunLight(0xffffff, 1);
    sun.shadow.camera.far = shadowFar * tier.far;
    sun.shadow.normalBias = 0.06;
  } else {
    sun = new THREE.DirectionalLight(0xffffff, 1);
    const c = sun.shadow.camera;
    c.left = c.bottom = -radius; c.right = c.top = radius; c.near = 0.1; c.far = radius * 6;
    sun.shadow.normalBias = 0.02;
    scene.add(sun.target);
  }
  sun.castShadow = true;
  sun.shadow.mapSize.setScalar(tier.shadow);
  scene.add(sun);

  const pmrem = new THREE.PMREMGenerator(renderer);
  const envScene = new THREE.Scene();
  let target = null;

  const api = {
    u, sun, mesh, air, kind, state: null, azimuth,
    // Set a named sky, a mixture of two, or your own numbers. refresh: rebuild what surfaces reflect (costs a few ms, not every frame).
    set(a, b = null, t = 0, { azimuth: az = api.azimuth, refresh = true } = {}) {
      const A = { ...(typeof a === 'string' ? SKIES[a] : a), ...look }, B = b ? { ...(typeof b === 'string' ? SKIES[b] : b), ...look } : A;
      const n = (k) => lerp(A[k], B[k], t), c = (k, into) => into.copy(C(A[k])).lerp(C(B[k]), t);
      api.azimuth = az;
      for (const k of ['zenith', 'horizon', 'ground', 'glow']) c(k, u[k].value);
      u.size.value = n('glowSize'); u.haze.value = n('haze'); u.clouds.value = n('clouds'); u.stars.value = n('stars');
      const el = THREE.MathUtils.degToRad(n('elevation')), a2 = THREE.MathUtils.degToRad(az);
      u.dir.value.set(Math.cos(el) * Math.sin(a2), Math.sin(el), Math.cos(el) * Math.cos(a2));
      c('sun', sun.color); sun.intensity = n('power');
      if (world) sun.position.copy(u.dir.value);
      else sun.position.copy(sun.target.position).addScaledVector(u.dir.value, radius * 3);
      scene.environmentIntensity = n('fill') * env;
      if (refresh) api.refresh();
      stage.invalidate();
    },
    refresh() {
      // the disc is the lamp's job; left in the reflections it would light everything twice
      u.disc.value = 0; u.plain.value = 0.55;
      const parent = mesh.parent; envScene.add(mesh); mesh.scale.setScalar(1); mesh.position.set(0, 0, 0); mesh.updateMatrixWorld();
      const old = target; target = pmrem.fromScene(envScene, 0, 0.1, 100);
      scene.environment = target.texture; parent.add(mesh); u.disc.value = 1; u.plain.value = 0; old?.dispose();
    },
    // Follow a subject with the small shadow box, moving in whole texels so edges do not crawl.
    follow(point) {
      if (world) return;
      const texel = (radius * 2) / sun.shadow.mapSize.x;
      sun.target.position.set(Math.round(point.x / texel) * texel, Math.round(point.y / texel) * texel, Math.round(point.z / texel) * texel);
      sun.position.copy(sun.target.position).addScaledVector(u.dir.value, radius * 3);
    },
    dispose() { target?.dispose(); pmrem.dispose(); mesh.geometry.dispose(); material.dispose(); },
  };
  stage.own(api);
  api.set(kind);
  return api;
}

// A studio: soft cards round the subject that exist only for the reflections, a key with a shadow, a plain ground of light.
// card: { at: [azimuth, elevation, distance], size: [w, h], power, color, edge: 0 hard .. 1 all gradient, grad: 'x' | 'y' }
export function studio(stage, { room = '#2a2c30', floor = '#17181a', cards = [], key = { at: [-35, 48], power: 2.4, color: '#ffffff' }, radius = 3, env = 1 } = {}) {
  const { scene, renderer, tier } = stage;
  const box = new THREE.Scene();
  const shell = new THREE.MeshBasicNodeMaterial({ side: THREE.BackSide });
  shell.colorNode = mix(tslColor(floor), tslColor(room), smoothstep(-0.25, 0.3, positionWorldDirection.y));
  box.add(new THREE.Mesh(new THREE.SphereGeometry(30, 24, 12), shell));
  const place = (az, el, d) => {
    const a = THREE.MathUtils.degToRad(az), e = THREE.MathUtils.degToRad(el);
    return new THREE.Vector3(d * Math.cos(e) * Math.sin(a), d * Math.sin(e), d * Math.cos(e) * Math.cos(a));
  };
  const made = cards.map(({ at: [az, el, d = 6], size: [w, h], power = 6, color = '#ffffff', edge = 0.5, grad }) => {
    const m = new THREE.MeshBasicNodeMaterial({ side: THREE.DoubleSide, transparent: true, depthWrite: false });
    const e = Math.max(edge, 0.02) * 0.5;
    const p = uv();
    const soft = smoothstep(0, e, p.x).mul(smoothstep(0, e, p.x.oneMinus())).mul(smoothstep(0, e, p.y)).mul(smoothstep(0, e, p.y.oneMinus()));
    const ramp = grad === 'x' ? p.x : grad === 'y' ? p.y : float(1);
    const strength = uniform(power);
    m.colorNode = tslColor(color).mul(strength).mul(ramp); m.opacityNode = soft;
    const q = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m);
    q.position.copy(place(az, el, d)); q.lookAt(0, 0, 0); box.add(q);
    return { mesh: q, strength };
  });
  const pmrem = new THREE.PMREMGenerator(renderer);
  let target = null;
  const lamp = new THREE.DirectionalLight(key.color, key.power);
  lamp.position.copy(place(key.at[0], key.at[1], radius * 3));
  lamp.castShadow = true; lamp.shadow.mapSize.setScalar(tier.shadow); lamp.shadow.radius = 6; lamp.shadow.normalBias = 0.01;
  Object.assign(lamp.shadow.camera, { left: -radius, right: radius, top: radius, bottom: -radius, near: 0.1, far: radius * 6 });
  scene.add(lamp, lamp.target);
  const api = {
    cards: made, key: lamp, box,
    refresh() { const old = target; target = pmrem.fromScene(box, 0, 0.1, 100); scene.environment = target.texture; scene.environmentIntensity = env; old?.dispose(); },
    dispose() { target?.dispose(); pmrem.dispose(); box.traverse((o) => { o.geometry?.dispose(); o.material?.dispose(); }); },
  };
  api.refresh();
  stage.own(api);
  return api;
}
