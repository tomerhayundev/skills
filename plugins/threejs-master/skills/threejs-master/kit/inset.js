// A second, small picture inside the first: a small moment, a mechanism, a face, while the whole thing stays in view.
//   const near = inset(stage, { rect: (w, h) => [20, 20, 260, 190], fov: 24 });      // left, top, width, height in page pixels; asked again at every size
//   const fin = finish(stage, { after: near.after });                              // it gets the same colours as the rest
//   update: near.camera.position.set(...); near.camera.lookAt(...); near.open = 1;  // 0 shut, 1 open, anything between fades
//   render: () => { near.draw(); fin.render(); }
// Costs one more drawing of the scene, only while it is open. Without the finish (weakest tier) there is none: keep a button that moves the camera.
import * as THREE from 'three/webgpu';
import { abs, float, length, max, min, mix, screenUV, smoothstep, texture, uniform, vec2, vec3 } from 'three/tsl';

export function inset(stage, { rect, fov = 24, round = 12, line = '#ffffff', samples = 4 } = {}) {
  const { renderer, scene } = stage, box = uniform(new THREE.Vector4(0, 0, 1, 1)), page = uniform(new THREE.Vector2(1, 1)), open = uniform(0);
  const target = stage.own(new THREE.RenderTarget(4, 4, { type: THREE.HalfFloatType, samples })), camera = new THREE.PerspectiveCamera(fov, 1.4, 0.05, 200), size = new THREE.Vector2();
  const fit = () => {
    renderer.getSize(size); const [x, y, w, h] = rect(size.x, size.y), k = Math.min(2, renderer.getPixelRatio()), W = Math.max(4, Math.round(w * k)), H = Math.max(4, Math.round(h * k));
    page.value.copy(size); box.value.set(x, y, w, h);
    if (target.width !== W || target.height !== H) { target.setSize(W, H); camera.aspect = w / h; camera.updateProjectionMatrix(); }
  };
  fit();
  return {
    camera, target,
    get open() { return open.value; }, set open(v) { open.value = Math.min(1, Math.max(0, v)); },
    draw() { if (open.value <= 0.001) return; fit(); const was = renderer.getRenderTarget(); renderer.setRenderTarget(target); renderer.render(scene, camera); renderer.setRenderTarget(was); },
    after(lit) {
      const at = screenUV.mul(page).sub(box.xy), half = box.zw.mul(0.5), q = abs(at.sub(half)).sub(half).add(round);
      const d = length(max(q, vec2(0))).add(min(max(q.x, q.y), float(0))).sub(round); // how far outside the rounded frame, in page pixels
      const inside = smoothstep(0.6, -0.6, d), rim = inside.mul(smoothstep(-2.4, -1.2, d)), shade = smoothstep(22, 0, d).mul(0.45);
      const small = texture(target.texture, at.div(box.zw).clamp(0.001, 0.999)).level(0).rgb;
      const c = new THREE.Color(line);
      return mix(lit, mix(mix(lit.mul(shade.oneMinus()), small, inside), vec3(c.r, c.g, c.b), rim), open);
    },
  };
}
