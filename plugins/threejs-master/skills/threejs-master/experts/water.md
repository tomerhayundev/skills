# Water: a sea, a shore, a river, a pond, rain on a lake

Water in a glass is `clear.md`. A wet street is in `material.md`. This is water that lies on land and moves.

## First: what must this water do?
Choose the body by the hardest thing it has to do in the picture, never by what looks most advanced.

| It has to | Build | Cost |
|---|---|---|
| lie there, a little wind on it | a flat sheet; only the normals move | almost nothing |
| roll as open sea, a boat on it | a sum of waves by formula, the same formula for the boat | small |
| run up a beach, go round rocks, answer a hand or a hull, flood, drain | **a sheet on a grid** that knows the ground: `Shallows` in `kit/water.js` | a few ms on a desk card; runs on WebGL2 |
| curl over, pour, fill something, splash as the subject itself | particles with a grid, up to millions, WebGPU only | most of a strong card. Say so before you begin |

A sheet has one height at each place. It cannot curl over or fall through air, so do not promise a surfer's tube with it: what falls becomes foam and drops. If the wave seen from close, from the side, is the whole picture, the sheet will disappoint.

Mix them by distance: the costly water where the eye is, the formula outside, and **the same formula drives the edge of the costly part**. Then no line shows where they meet. If one does, look for two values that differ there: depth, ground colour, height of the small waves.

## Movement comes first
Grey water, no foam, at true speed. Check it against facts:
- A wave in shallow water travels at the root of 9.8 times the depth: 3 m a second in one metre. It slows on the way in, stands up, and bends round to face the beach.
- No crest is equally high all along, or straight. One wave train gives stripes: take two or three, with other directions and times, and let each swell and fade along its own crest.
- Still water round a rock must stay still. If it creeps, the ground is handled wrongly, and later you will take that for life. Water must not appear or vanish. The kit has tests for both; run them after any change.
- Let it run ten to fifteen seconds before anybody sees it. A sea does not begin.

## Foam is a story, not a texture
Most fake water fails here: white where nothing happened, or the same white everywhere.
1. **Born** only where air is beaten in: water runs into water, or a face grows too steep, **and** it is fast. Both together. Also where thin water races over something hard, and in the front edge of a run-up.
2. **Goes under and comes back.** A hard blow carries air down. There it is milky and pale, not white. It rises over a few seconds, so foam goes on welling up behind a wave that has passed.
3. **Carried** by the water, turned by its eddies. Keep a pattern that moves with the flow and start it afresh every few seconds, two copies faded into each other, or it is pulled into threads.
4. **Torn, not faded.** Thick foam lasts, thin foam goes fast. So holes open and grow, and a sheet ends as lace. A single fade for all of it looks like a picture being switched off.
5. **Seldom all white.** A thin film shows the water's colour. Only heaps are white, and even they have holes and lumps that light catches. A smooth white mass reads as snow or cream: every judge of ours said so.

## Colour
- Water has little colour of its own. Red is taken first with every metre, then green. What you see is ground, less that, plus a little scattered back. So a shore goes from sand through turquoise to blue by itself, and one flat blue is always wrong.
- See the ground **through** the water in the same shader, bent at the surface. The sand under the edge and the damp sand beside it are one value. Two values draw a hard line round the whole sea.
- Straight down you see in; at a flat angle you see the sky. That alone makes much of the depth.
- Small waves only tilt the light. Two or three sheets of them, each turned another way, or lines and a grid show. Far away they shrink under a pixel: turn them into roughness, or the distance glitters.
- Nets of light on the ground belong to clear water up to a few metres, faint and uneven.
- A thin crest with the sun behind it lights up green.

## Where it meets things
- What water has touched is dark and shiny, up to an uneven line, and the line sinks slowly after the wave. Dry rock standing in the sea is the first thing a judge names.
- Water that goes over a ledge is white and broken, never a clear lump.
- A film thinner than a finger on a rock is wet rock. Do not draw it as a surface.
- Drops leave from the blow: up where a wall stops the water, forward where nothing does. Few large, many small, stretched along their way, gone when they land. Even specks are glitter; soft round puffs are cotton.
- The land carries half of the belief. Smooth rounded stones pull good water down. Give rock breaks, ledges and a band of weed at the tide line, or take a scan (`assets.md`).

## With the kit
```js
import { heights, Shallows, waterSheet, sprayOf } from './kit/index.js';
const map = heights({ size: 64, cells: 256, land: (x, z) => height, solids: [rock1, rock2] });   // metres; land falls away under level 0
const water = new Shallows(stage, { map, waves: [{ height: 1, period: 6, toward: Math.PI / 2 }, { height: 0.5, period: 4.6, toward: 1.3, phase: 2 }] });
const look = { bottom: (p, y, solid) => sandColour(p) };          // a node: the same colour the beach has when it is wet
scene.add(waterSheet(water, look), waterSheet(water, { ...look, far: 900 }), sprayOf(water));
water.run(14);                                                    // before the first picture
// in update(t, dt): if (dt) water.update(dt);      in reset(): water.reset(); water.run(14);      in dispose(): water.dispose()
water.poke(x, z, { radius: 0.8, lift: -0.4 });                    // a stone, a finger, a hull
```
`water.wet(positionWorld, normalWorld)` is 0 to 1 for the wet band on things. No `waves` and closed land is a pond. For a phone take 192 to 256 cells: the cost goes with the square of it. Its numbers were set by eye on one bay in the sun: colours, foam and heights are yours to set for a grey lake, a night sea or a drawn one.

A drawn or stylised sea keeps the same birth, carrying and tearing. Only the last step changes: flat colours, a crisp edge to the foam, two or three steps of depth.

## Look at it like this
- Three or four moments a second apart from one place, side by side. Does foam appear for a reason, travel, and tear?
- One layer at a time: movement alone in grey, then where foam is born, then colour, then drops. A fault seen in the full picture is usually found in one of them.
- From the side at a wave's height, from above, close to one rock, and at the edge on the sand. The view from above forgives everything.
- Threads down a falling face: the pattern is laid on the map from above. Shift it by height, **against** the way the water goes. The wrong sign looks combed and is easily taken for style.
- Straight white bars, squares or walls: that is the grid. Bend the place you read from a little, and widen the falling front.
- Ask somebody who has not seen it, with a photograph or the best live one beside it, and ask why.
