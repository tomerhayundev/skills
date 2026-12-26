// Sparks, smoke, flame, rings, flashes. Nothing is stepped: each particle is written once when it is born and the vertex shader works out where it is now.
// So it costs the processor nothing, runs on WebGL2, and any second can be drawn again exactly.
import * as THREE from 'three/webgpu';
import { attribute, uniform, positionGeometry, uv, vec2, vec3, vec4, float, cameraViewMatrix, cameraProjectionMatrix, cameraWorldMatrix, Fn, If, exp, max, mix, smoothstep, sin, cos, atan, abs, normalize, select, varying, pow, Discard, fract, length } from 'three/tsl';
import { grain } from './material.js';

export const SHAPE = { glow: 0, puff: 1, spark: 2, ring: 3, star: 4 };
const STRIDE = 24, tint = new THREE.Color();

export class Fx {
  constructor(scene, { max: most = 1600, floor = -1e6 } = {}) {
    this.max = most; this.next = 0; this.now = uniform(0);
    // one interleaved buffer: WebGPU allows only eight vertex buffers, and separate attributes would eat them all
    this.data = new THREE.InstancedInterleavedBuffer(new Float32Array(most * STRIDE), STRIDE); this.data.setUsage(THREE.DynamicDrawUsage); for (let i = 0; i < most; i++) this.data.array[i * STRIDE + 3] = -1e6;
    const g = new THREE.InstancedBufferGeometry(), q = new THREE.PlaneGeometry(2, 2); g.setIndex(q.index); g.setAttribute('position', q.attributes.position); g.setAttribute('uv', q.attributes.uv); g.setAttribute('normal', q.attributes.normal);
    for (let k = 0; k < 6; k++) g.setAttribute(`f${k}`, new THREE.InterleavedBufferAttribute(this.data, 4, k * 4)); g.instanceCount = most; this.geometry = g;
    const f = [0, 1, 2, 3, 4, 5].map((k) => attribute(`f${k}`, 'vec4')), t = this.now.sub(f[0].w), age = t.div(f[1].w), alive = age.greaterThanEqual(0).and(age.lessThan(1)), P = positionGeometry;
    const drag = f[2].z, seed = f[3].x, shape = f[3].y, flat = f[3].z, stretch = f[3].w;
    const run = select(drag.greaterThan(0.01), exp(drag.negate().mul(t)).oneMinus().div(max(drag, 0.01)), t), speed = f[1].xyz.mul(select(drag.greaterThan(0.01), exp(drag.negate().mul(t)), float(1))).add(vec3(0, f[2].w.mul(t), 0));
    const free = f[0].xyz.add(f[1].xyz.mul(run)).add(vec3(0, f[2].w.mul(0.5).mul(t).mul(t), 0)), grow = age.clamp(0, 1).oneMinus().pow(2.2).oneMinus(), size = mix(f[2].x, f[2].y, grow), centre = vec3(free.x, select(shape.equal(SHAPE.puff), max(free.y, size.mul(0.8).add(floor)), free.y), free.z); // floor: smoke and fire roll along the ground instead of being cut off by it
    const m = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, fog: false, side: THREE.DoubleSide }); m.blending = THREE.CustomBlending; m.blendSrc = THREE.OneFactor; m.blendDst = THREE.OneMinusSrcAlphaFactor; m.blendSrcAlpha = THREE.OneFactor; m.blendDstAlpha = THREE.OneMinusSrcAlphaFactor;
    const above = varying(float(1)); // light and rings thin out just above the ground, so no straight cut shows where they meet it
    m.vertexNode = Fn(() => {
      const c = cameraViewMatrix.mul(vec4(centre, 1)).toVar(), v = cameraViewMatrix.mul(vec4(speed, 0)).xy, up = select(stretch.greaterThan(0).and(length(v).greaterThan(0.001)), normalize(v.add(vec2(0, 1e-5))), vec2(sin(seed.mul(6.28).add(t.mul(seed.sub(0.5)).mul(1.6))), cos(seed.mul(6.28).add(t.mul(seed.sub(0.5)).mul(1.6))))), long = select(stretch.greaterThan(0), stretch.mul(length(speed)).add(1), float(1));
      const board = c.add(vec4(vec2(up.y, up.x.negate()).mul(P.x).add(up.mul(P.y).mul(long)).mul(size), 0, 0)), ground = cameraViewMatrix.mul(vec4(centre.add(vec3(P.x, 0, P.y).mul(size)), 1));
      if (floor > -1e5) above.assign(select(flat.greaterThan(0.5).or(shape.equal(SHAPE.puff)), float(1), smoothstep(0, size.mul(0.22), cameraWorldMatrix.mul(board).y.sub(floor))));
      return select(alive, cameraProjectionMatrix.mul(select(flat.greaterThan(0.5), ground, board)), vec4(0, 0, -10, 1));
    })();
    const A = varying(age), S = varying(shape), R = varying(seed), C0 = varying(f[4]), C1 = varying(f[5]), look = Fn(() => {
      const p = uv().sub(0.5).mul(2), d = length(p), n = grain(uv().mul(0.5).add(vec2(R, R.mul(7.3)))).toVar(), out = float(0).toVar(), c = mix(C0.rgb, C1.rgb, smoothstep(0.1, 0.75, A)).toVar(), gl = mix(C0.w, C1.w, smoothstep(0.2, 0.7, A));
      If(S.lessThan(0.5), () => { out.assign(pow(max(d.oneMinus(), 0), 2.2).mul(A.oneMinus())); })
        .ElseIf(S.lessThan(1.5), () => { // drawn smoke and flame: a lumpy edge, a light and a dark side, and it is eaten from inside
          const body = d.add(n.r.sub(0.5).mul(0.85)), hole = n.a.mul(0.75).add(d.mul(0.25)).add(p.y.mul(-0.12)); out.assign(smoothstep(0.86, 0.8, body).mul(smoothstep(0.02, 0.06, hole.sub(smoothstep(0.35, 1, A).mul(1.02).sub(0.02)))));
          const lit = smoothstep(0.02, 0.07, p.y.mul(0.5).add(n.r.sub(0.5).mul(0.7)).sub(0.05)); c.mulAssign(mix(mix(vec3(0.6), vec3(0.72, 0.34, 0.26), smoothstep(0, 0.1, C0.w)), vec3(1.16), lit)); // the dark side of fire is redder, that of smoke only darker
          c.assign(mix(c, C0.rgb.mul(1.5), smoothstep(0.42, 0.36, body.add(A.mul(0.9)))));
        }).ElseIf(S.lessThan(2.5), () => { out.assign(smoothstep(1, 0.2, abs(p.x).div(max(p.y.abs().oneMinus(), 0.001))).mul(smoothstep(1, 0.6, A))); })
        .ElseIf(S.lessThan(3.5), () => { const w = A.oneMinus().pow(1.6).mul(0.1).add(0.003); out.assign(smoothstep(w, w.mul(0.6), abs(d.sub(0.82).add(n.r.sub(0.5).mul(0.05))))); })
        .Else(() => { const a = atan(p.y, p.x), ray = pow(abs(cos(a.mul(3).add(R.mul(6)))), 9).mul(0.75).add(pow(abs(cos(a.mul(5).add(R.mul(17)))), 14).mul(0.4)).add(0.2); out.assign(smoothstep(0, 0.03, ray.mul(A.oneMinus().pow(0.5)).sub(d))); });
      return vec4(c.mul(out), out.mul(gl.oneMinus())).mul(above); })().toVar();
    m.colorNode = look.rgb; m.opacityNode = look.a; m.alphaTest = 0;
    this.mesh = new THREE.Mesh(g, m); this.mesh.frustumCulled = false; this.mesh.renderOrder = 10; scene.add(this.mesh);
  }
  // glow: 0 covers what is behind it (smoke), 1 only adds light (flame, spark)
  emit({ at, vel = [0, 0, 0], life = 0.6, size = [0.1, 0.3], drag = 0, gravity = 0, shape = 'glow', flat = 0, stretch = 0, from = '#fff', to = from, glow = [1, 1], power = 1, power2 = power, seed = 0.5, delay = 0 }) {
    const i = this.next * STRIDE, a = this.data.array; this.next = (this.next + 1) % this.max; const x = at.isVector3 ? [at.x, at.y, at.z] : at, v = vel.isVector3 ? [vel.x, vel.y, vel.z] : vel;
    a.set([x[0], x[1], x[2], this.now.value + delay, v[0], v[1], v[2], life, size[0], size[1], drag, gravity, seed, SHAPE[shape], flat, stretch], i); tint.set(from); a.set([tint.r * power, tint.g * power, tint.b * power, glow[0]], i + 16); tint.set(to); a.set([tint.r * power2, tint.g * power2, tint.b * power2, glow[1]], i + 20); this.data.needsUpdate = true;
  }
  clear() { for (let i = 0; i < this.max; i++) this.data.array[i * STRIDE + 3] = -1e6; this.data.needsUpdate = true; this.next = 0; }
  update(t) { this.now.value = t; }
}
