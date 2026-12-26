# three.js r188 (0.188.0, 21 December 2026), checked in its source
Look at `node_modules/three/package.json` first. If it is another version, read the migration guide between the two and trust the installed source over this page. Update old projects in steps of about ten releases.

| Since | Now |
|---|---|
| r188 | The old `EffectComposer` chain lost GTAO, SAO, SSAO, SSR, TAA; also gone: Refractor, Water2, the old skin shader, ProgressiveLightMap. Living versions are nodes in `three/addons/tsl/display/` (GTAO, SSR, SSGI, TRAA, bloom, depth of field, god rays, motion blur, sharpen) |
| r188 | `LOD.transition` and `lodDither()` in `material.maskNode` crossfade levels |
| r186 | `SunLight` with two cascades; register it: `SunLight.registerNode(SunLightNode)`. For large worlds, not for one object |
| r185 | Some decoders load from a public address by default |
| r18x | `RenderPipeline` is the name for the effect pipeline: `pass()`, `mrt()`, `.outputNode`, `.render()` |
| r18x | `THREE.Timer` replaces `Clock`. `PCFSoftShadowMap` is gone here; `PCFShadowMap` is soft |
| r18x | Hemisphere and ambient light also reflect: an extra fill beside an environment is stronger than it was |
| r18x | `LightProbe` alone lights nothing: use `scene.environment` or a light probe grid |

- `import * as THREE from 'three/webgpu'`, nodes from `'three/tsl'`. Mixing with plain `'three'` loads the library twice; in a bundler set `resolve.dedupe: ['three']`.
- `await renderer.init()`, then `renderer.backend.isWebGLBackend`; `forceWebGL: true` for testing.
- `renderer.setAnimationLoop(fn)`; `renderer.compute(node)`; `await renderer.getArrayBufferAsync(attribute)`.
- `instancedArray(n, 'vec3')`, `Fn(() => { ... })().compute(n)`, `.toAttribute()` for drawing.
- `renderOutput(color, toneMapping, colorSpace)` when you grade after tone mapping; then `pipeline.outputColorTransform = false`.
- Contact shade only on the sky's part: `scenePass.contextNode = builtinAOContext(...)`.
- A first pass for smoothing over time has `samples: 0`.
- Iridescence thickness: `iridescenceThicknessMinimum`, `iridescenceThicknessMaximum`.
- Own light model: extend `THREE.LightingModel` (`direct`, `indirect`), return it from `material.setupLightingModel()`. `lightColor` already holds shadow and distance.
- Announced for r189: `onProgress` of the compile methods moves into an options object.
- React Three Fiber: the same rules; give it the WebGPU renderer through `gl`, keep state out of the frame loop, move things by reference, let one owner dispose.
