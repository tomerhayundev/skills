// The finish: what happens to the picture after the scene is drawn. Each tier gets only what it can pay for; the grade is the same in all of them.
import * as THREE from 'three/webgpu';
import {
  pass, mrt, output, velocity, normalView, packNormalToRGB, unpackRGBToNormal, sample, screenUV, screenCoordinate, builtinAOContext, renderOutput,
  uniform, vec2, vec3, vec4, float, mix, smoothstep, luminance, max, min, Fn, time, fract, dot, sin, Loop, interleavedGradientNoise, saturation,
} from 'three/tsl';
import { ao } from 'three/addons/tsl/display/GTAONode.js';
import { traa } from 'three/addons/tsl/display/TRAANode.js';
import { bloom } from 'three/addons/tsl/display/BloomNode.js';

export function finish(stage, {
  glow = null, contact = { radius: 0.5, scale: 1.4 },
  contrast = 1, saturate = 1, shadows = '#ffffff', lights = '#ffffff', vignette = 0, grain = 0.008, after = null, // neutral on purpose: a look is asked for, never slipped in
} = {}) {
  const { renderer, scene, camera, tier } = stage; if (glow) glow = { strength: 0.2, radius: 0.5, threshold: 1, ...glow };
  const u = {
    contrast: uniform(contrast), saturate: uniform(saturate), shadows: uniform(new THREE.Color(shadows)), lights: uniform(new THREE.Color(lights)),
    vignette: uniform(vignette), grain: uniform(grain), rush: uniform(0), center: uniform(new THREE.Vector2(0.5, 0.5)), flash: uniform(new THREE.Color(0, 0, 0)), fade: uniform(1),
  };
  const view = stage.query.get('pass'); // clay | normal | ao | plain: look at one layer alone
  if (view === 'clay') scene.overrideMaterial = new THREE.MeshStandardNodeMaterial({ color: '#b9b4ab', roughness: 0.9 });
  if (view === 'normal') scene.overrideMaterial = new THREE.MeshNormalNodeMaterial();
  if (!tier.post || view === 'plain' || view === 'normal') return { u, render: () => renderer.render(scene, camera), compile: () => renderer.compileAsync(scene, camera), dispose() {} };

  const pipeline = new THREE.RenderPipeline(renderer);
  const scenePass = pass(scene, camera, { samples: tier.traa ? 0 : tier.samples });
  const parts = [scenePass];
  let picture = scenePass.getTextureNode('output'), aoNode = null;

  if ((tier.ao && contact) || tier.traa) {
    // One light pass first: depth, normals, movement. Contact shade and the smoothing over time both read it.
    const pre = pass(scene, camera, { type: THREE.UnsignedByteType, samples: 0 }); // smoothing over time and multisampling exclude each other
    pre.transparent = false;
    pre.setMRT(mrt({ output: packNormalToRGB(normalView), velocity }));
    const move = pre.getTexture('velocity'); move.type = THREE.HalfFloatType; move.format = THREE.RGFormat;
    const depth = pre.getTextureNode('depth');
    parts.unshift(pre);
    if (tier.ao && contact) { // contact: null for a flat or shadowless look
      const normals = sample((p) => unpackRGBToNormal(pre.getTextureNode().sample(p)));
      aoNode = ao(depth, normals, camera);
      aoNode.resolutionScale = 0.5; aoNode.radius.value = contact.radius; aoNode.scale.value = contact.scale; aoNode.useTemporalFiltering = tier.traa;
      scenePass.contextNode = builtinAOContext(aoNode.getTextureNode().sample(screenUV).r); // only the sky's part of the light gets darker, never the sun's
    }
    if (tier.traa) { const t = traa(scenePass, depth, pre.getTextureNode('velocity'), camera); t.useSubpixelCorrection = false; picture = t.getTextureNode(); parts.push(t); }
  }
  if (view === 'ao' && aoNode) { pipeline.outputNode = vec4(vec3(aoNode.getTextureNode().sample(screenUV).r), 1); pipeline.outputColorTransform = false; return { u, pipeline, render: () => pipeline.render(), dispose: () => pipeline.dispose() }; }

  // Speed: the picture is smeared away from the point we are heading for, nothing at the centre, most at the rim.
  const rushed = Fn(() => {
    const from = screenUV.sub(u.center);
    const amount = u.rush.mul(smoothstep(0.12, 0.75, from.length()));
    const jitter = interleavedGradientNoise(screenCoordinate);
    const sum = vec3(0).toVar();
    Loop(6, ({ i }) => { sum.addAssign(picture.sample(screenUV.sub(from.mul(amount).mul(float(i).add(jitter).div(6)))).rgb); });
    return vec4(sum.div(6), 1);
  });
  const base = stage.tier.rush === false ? picture : rushed();
  const clean = vec4(min(max(base.rgb, vec3(0)), vec3(60)), 1); // one broken pixel must not grow into a glowing block

  let lit = clean.rgb;
  if (tier.bloom && glow) { const b = bloom(clean, glow.strength, glow.radius, glow.threshold); parts.push(b); u.glow = b.strength; lit = lit.add(b.rgb); }
  if (after) lit = after(lit, { picture, u }); // the scene's own step, still in linear light

  const developed = renderOutput(vec4(lit.add(u.flash), 1), renderer.toneMapping, THREE.SRGBColorSpace);
  pipeline.outputColorTransform = false;
  pipeline.outputNode = Fn(() => {
    const c = developed.rgb.toVar();
    const l = luminance(c);
    c.assign(c.mul(mix(u.shadows, u.lights, smoothstep(0.08, 0.8, l))));
    c.assign(saturation(c, u.saturate));
    c.assign(c.sub(0.46).mul(u.contrast).add(0.46));
    const d = screenUV.sub(0.5).mul(vec2(1.05, 1)).length();
    c.mulAssign(smoothstep(0.42, 0.95, d).mul(u.vignette).oneMinus());
    const n = fract(sin(dot(screenCoordinate.xy.add(time.mul(60).floor().mod(64).mul(17.3)), vec2(12.9898, 78.233))).mul(43758.5453)).sub(0.5);
    c.addAssign(n.mul(u.grain).mul(l.oneMinus().mul(0.7).add(0.3))); // also hides steps in dark skies
    return vec4(c.mul(u.fade).clamp(0, 1), 1);
  })();

  return {
    u, pipeline, scenePass, aoNode,
    render: () => pipeline.render(),
    compile: async () => { await scenePass.compileAsync(renderer); },
    dispose() { for (const p of parts) p.dispose?.(); aoNode?.dispose(); pipeline.dispose(); },
  };
}
