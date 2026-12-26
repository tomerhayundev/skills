# Effects: energy with a cause

## Every burst has four parts
This is for what happens once: a hit, a blast, a spell, a splash. What goes on (rain, mist, a candle, fireflies, dust in a beam) has another order: where it comes from, how it is carried, how it ends, and a slow breathing so that it never repeats. It needs no flash and no event.
**Cause** (the hand draws back, air is sucked in), **birth** (sudden; for fire and force a flash of 2 to 4 frames, almost white), **body** (the shape that is remembered), **what stays** (smoke, a scorch mark, falling pieces, bent grass). Most weak effects have only the body.

## One moment, answered by everything
For a heavy hit, in the same frame: the flash, the light on everything round it, the thing breaking away from the point of the hit, a ring along the ground, the ground's mark, one push of the camera, a stop of 0.05 to 0.15 s, the sound (0 to 1 frame later). Write it as one function. Effects added one by one never land together.

Then uneven ends: sparks 0.3 to 0.8 s, fire 0.5 to 1, smoke 1 to 2.5, pieces come to rest, grass swings back.

## Reading
- Three sizes: one large shape, some medium, many small. Only small ones look like dust.
- What glows is brightest and whitest at the core, coloured at the edge, dark at the end; fire dies to dark red, then smoke. An invented force may have its own order (a black core, a pale rim), as long as it keeps to it.
- Smoke takes the light of the place. Black smoke in a sunset looks cut out.
- **Leave the target readable.** If the flash hides the hand and the wall for more than 4 frames, make it smaller, shorter or thinner.
- In a drawing with flat colour, effects are solid shapes with a crisp edge that are eaten from inside; soft sprites that fade belong to another picture.
- Fire and smoke roll along the ground. A round puff cut off flat by the floor shows the trick: keep its centre above the ground by most of its radius (`new Fx(scene, { floor: 0 })`).
- A light held in a hand either stays smaller than the hand, and shows its strength by what it does to its surroundings, or it is meant to be huge, and then the silhouette of the whole body has to tell what is happening. In between, the hand is simply gone.
- A blast of round puffs is a heap of balls. Give it a silhouette: long tongues thrown outwards first (`stretch`), one family of colours, and the smoke born before the fire so that it stands behind it.
- A pull inwards before a push outwards doubles the push.

## How to make them
- **Written once, computed in the shader** (`Fx`): each particle has birth, speed, drag and life; where it is now is a formula. It costs the processor nothing, runs on WebGL2 and can be drawn at any second again. First choice for sparks, smoke, flames, rings and dust, up to some thousands.
- **Counted on the card** (`instancedArray` with `Fn(...)().compute(n)`): when particles must remember, avoid things or follow a field; 50 thousand to a million on a desk with WebGPU, far fewer elsewhere. Always give a smaller version.
- **Breaking things**: build the thing broken and show it whole. The pieces are bones of one mesh, so one draw. Speed falls with distance from the hit. Add real physics only when pieces have to pile up.
- **Trails**: ribbons through past positions, or a mesh stretched backwards along its speed with noise.
- **Fluids**: a true solver in 3D is not for a page. A 2D solver on a card for ink and smoke, or a formula, or a baked sequence.
- See-through layers cost once for every layer. One close cloud of smoke can cost more than the town. Fewer, larger, better drawn.

## Limits of safety
No more than three flashes a second. In calm mode no flash, no shake and no smear: keep the event, take out the violence.
