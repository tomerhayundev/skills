# Stage: renderer, loop, sizes, and giving it all back

## The renderer
`WebGPURenderer` from `three/webgpu`, shaders in TSL from `three/tsl`. It uses WebGPU where there is one and its own WebGL2 backend elsewhere, from the same code. Choose the old `WebGLRenderer` only to keep an existing project alive, and know that its serious effects (contact shade, reflections, smoothing over time) were removed in r188.

`await renderer.init()` before asking anything about the backend, before compute, before precompiling. Test the other path with `?webgl` in every scene: `renderer.backend.isWebGLBackend`.

`createStage(host, build, options)` in the kit does the rest of this page. If you write your own, it has to do all of it.

## The first picture
1. The page shows a poster at once (a picture or a CSS ground in the scene's colours). Words are in HTML and readable before any 3D.
2. The scene is built in steps, with a breath between heavy ones (`await new Promise(requestAnimationFrame)`), so the page stays alive.
3. **Everything that starts hidden, empty or outside the view is shown once, compiled, drawn once, and hidden again.** A shader that is first needed when the ball appears freezes the page at the exact moment of the blow. Lights are left alone: another number of lights is another shader for every material, so keep the number fixed and set intensity to 0.
4. **Wait for the card, not for the promise.** `compileAsync` returns when the work is handed over. On WebGPU also `await device.queue.onSubmittedWorkDone()`. Without it a scene that says "ready" stood still for two seconds.
5. Then fade the poster.

Sound has the same trap: opening the audio device can block for a quarter of a second. Open it under the poster, asleep, and wake it on the first touch.

## The loop
- Time goes in steps of at most 1/20 s. After a pause the world goes on; it does not jump.
- Smoothing never depends on the frame rate: `x += (to - x) * (1 - exp(-k * dt))`, not `x += (to - x) * 0.1`. Test at 30 and 144.
- Stop when the scene is off the screen or the tab is hidden. A still scene draws only when something changed.
- A scene can be asked for second 3.2 and gives the same picture each time: equal steps from the start, seeded chance, effects written as a function of time. This is what makes comparing, testing and recording possible.

## Size and tiers
Follow the element, not the window (`ResizeObserver`). Cap the pixel ratio: 1.5 on phones, 1.75 on a desk. Beyond that nobody sees it and everybody pays.

Start on a tier from what the device tells (`guessTier`), then let `Governor` lower the pixel ratio when frames are late and raise it slowly when they are not. It ignores the first second, never tries a ratio twice that already failed, and says `starved` when pixels are no longer the answer: then drop things (`simplify`), such as a shadow, a layer of plants or half the density.

## Touch
`touch: 'none'` only for a scene that owns the whole screen. **A scene inside a page uses `'pan-y'`**, or a finger that lands on it cannot scroll the page.

## Giving it back
Removing a mesh frees nothing. Geometry, material, every texture, render targets, the environment, the renderer, listeners and observers are each given back by hand (`stage.dispose()`, `release(root)`). In a single-page app or React, mount and leave three times and watch `renderer.info.memory` come back to where it was. React runs effects twice in development: the first run must clean up completely.
A lost device is normal on phones: show the poster again and offer to reload.
