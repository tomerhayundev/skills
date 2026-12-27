# Light: decide who leads

Mostly one light leads and the rest answer it, for then shape and place are clear at once. Some pictures want something else: even light for a flat, graphic or shadowless look, many lamps for a fair, a stage or a neon street. Then that is the plan, and it is carried through everywhere.

## Order
1. Decide the hour, or the studio. That sets sun, sky, haze and shade together. Changing one alone is what makes scenes look assembled.
2. Place the leading light by looking at a grey scene. **From the side or from behind it shows shape**, with long shadows and bright edges. From the camera's side it flattens: a fault when it happened by itself, right when it was meant (a flat drawing, a beauty light close to the lens, a torch or headlamp the visitor carries).
3. Lit like a real place, the shade is not black and not grey: it has the colour of the sky or of the wall opposite. In ink, in space or in total darkness it may be black. A flat diagram has none.
4. Then exposure. Then small lamps.
5. **Then measure the thing they came for.** (A thing that is its own light in total darkness is the exception: there a mostly black frame is right, the glow carries the shape, and nothing else is lifted.) `look.mjs --do "shot subject x0,y0,x1,y1"` prints how much of that part is black. In our good scenes it was 0 to 7 percent, the night town included. A dark evening scene with 48 percent lost a blind test to a plainer, brighter one, though its room was the prettier: "the product sinks into the dark". Above about 20 percent, light the subject by itself (its own lamp, a rim, a lighter ground behind it) and leave the room as dark as the mood wants. A thing that is black by nature, a silhouette or a fright in the dark is another matter: there the outline has to be readable, not the surface.

Coloured light needs an order. The calm and natural way is two temperatures, warm against cold, with a third colour as a small accent. A bright, playful or neon picture may have many: then give each its own area and let one be the strongest, for equal colours over the same place mix to mud.

## Day and night
`sky(stage, { kind })` gives noon, afternoon, golden, dusk, night, overcast, or any mixture, from one function that feeds the background, the reflections and the haze, so there is no seam on the horizon.
- **The sky as seen and the sky as light are two things.** A camera balances its white; a scene lit by the full blue of the sky turns blue. Light with about half its colour, and take the sun's disc out of it, or the sun shines twice.
- In narrow streets and rooms, aim a low sun **along** the street or through the window, not across: across, the whole street lies in shade.
- Walls hand light on. Where there is little sky, keep a floor of about 0.3 of it, or lanes and corners go dead.
- Night is a dark that still has colour, not a blue day. Ask what gives light there: a moon over open land, windows and signs in a town, a fire, stars alone, nothing but what the visitor carries. Lamps that are on by day look like a mistake. Look at the darkest third of the picture: shapes must still be readable there, so lift the sky's share, not the lamps. A torch beam has a soft oval edge.
- Haze is depth wherever there is air: none in space, little on a high mountain or a clear cold day, much by the sea or in smoke. Thickest at the ground, brighter towards the sun. Judge it from the highest place a visitor can reach: what is gentle in a street turns a whole view from above into milk. A low sun warms its own side of the sky; the rest stays blue. If the far and the near have the same contrast, the world looks like a model.

## Studio
`studio(stage, { cards, key })`. Glossy and metal things show their surroundings, so build surroundings: large soft cards that exist only for the reflections.
- **A gradient across the card** makes metal look expensive. An evenly white card makes it look like plastic.
- A tall narrow card on one side, a wide one on the other. A dark card in front gives a light object its edge.
- Near-black metal on a bright ground needs a lighter base tone than the real one (around `#6a6e70`), or it is a hole.
- Order: product, ground, camera, light, then exposure.

## Shadows
- A thing that is meant to stand on something floats without a shadow where it touches. Add contact shade, or a soft dark pool under a single product. A shadowless diagram, a map sign, or a thing hanging in water or space gets none: then switch off the finish's own as well (`finish(stage, { contact: null })`).
- Fit the shadow's box to what is seen and move it in whole texels (`follow`), or edges crawl. Small scene: `world: false, radius`. Large world: the sun with two cascades (`world: true`).
- Far things need no shadow of their own; the haze carries them.
- One shadow-casting light is the budget on phones. A lamp light on a street is not a light at all: it is a map (`Field.light`). Many coloured lamps in a room: the lamps themselves are glowing shapes, two or three real lights without shadows carry the strongest colours, and the pools on walls and floor are painted into the surfaces by distance to each lamp. Put the lamps in a table (`uniformArray`: place, half width and height, direction, colour) and let one short loop in one shared function walk it: diffuse by distance to the nearest point of the lamp, plus its mirror image on glossy things. **Switching a lamp off must visibly darken its wall**: both judges of a room full of signs looked for exactly that, and it decided the test. Keep the glow falling off within a metre or two, or the wall looks lit from inside. (The library also has an add-on for many real lamps, `addons/lighting/ClusteredLighting.js`. We have not tried it.)

## Baked
What does not move can be lit in Blender with real bounce and brought as a second set of coordinates with a light map, or in the kit's `Field`, one map from above that answers sky shade, lamp light, collisions and the mini-map. Bake when the light is fixed and the place is walked through. Do not bake when the hour changes.

## Signs of wrong light
Flat faces: the light comes from the camera. Everything milky: fill too strong or haze too near. Black undersides: no sky or no bounce. Coloured mud: several colours of equal strength in one place. Glowing whites on paper and walls: exposure, not glow. Dark mood, dark subject: only the room may be dark.
