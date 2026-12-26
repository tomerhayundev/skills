# Clear things: glass, drinks, ice, bottles, gems

A clear thing has almost no look of its own. It shows what is behind it, bent, and what stands around it, mirrored. So the work is three parts surroundings and one part glass.

## Which way
| The thing | Way |
|---|---|
| one clear thing with nothing in it, small in the picture | `MeshPhysicalNodeMaterial`, `transmission`, `thickness`, `ior`. It redraws the solid scene once more, and it never shows another clear thing behind it |
| **clear things inside one another**: a drink with ice, a filled bottle, a gem; or the clear thing is what the person came for | `clear()` from the kit: a ray walks through all of it |
| **a small world in a ball or a tank**: a snow globe, an aquarium, a terrarium. Detailed models, many moving bits, one simple shape of glass round them | ordinary meshes inside, and the glass bends the finished picture. See "A small world inside glass" |
| many small ones, far away | a dark see-through surface with strong reflections at the rim |

On a phone the traced way stays, in fewer pixels (`ratio` of the tier) and fewer `rays`. Swapping the hero for a fake because it is a phone gives a fake hero. Say the frame time was not measured on a phone unless it was.

## `clear()`
```js
const around = (o, d) => /* colour seen from o in direction d: whatever is behind, the lights, what it stands on with its shadow */;
const thing = clear({ box: [[-4, 0, -4], [4, 13, 4]], around, bodies: [
  ice([{ at: [0.9, 10.2, 0.6], half: 1.15, turn: [0.4, 0.3, 0.3] }, ...]),               // first in the list owns the place
  { d: (p) => slice(p), solid: (p, n, d, at) => lit(n, d, colour, { lamp: at.into(-.6, .5, .6), behind: at.into(-.4, .5, -.8) }) }, // a solid thing inside
  { d: (p) => form.cup(p, 1.2, 10, 2.62, 3.12), ior: IOR.water, tint: '#8fd0c0', depth: 5 },
  { d: (p) => form.hollow(outer(p), inner(p)), ior: IOR.glass, skin: sweat({ from: 1, to: 10, r: 3.1, size: 0.4 }) },
] });
stage.scene.add(backdrop(around), thing.mesh);
```
Finished example: `../examples/tea` (a full glass with everything in it). `../examples/bottle` is short code to read, not a finished picture: its thick foot still shows coarse speckle. `mesh` turns, moves and scales like any other.
- **One function for everything around.** The glass bends exactly the background that is drawn behind it. Two versions of a background never agree, and the eye finds it at the rim.
- Let a filling reach a hair (1 percent) into the wall. A gap is a silver skin.
- `tint` is the colour of white light after `depth` units. Say what a whole glassful looks like held to a window, with its width as `depth`; thin places turn pale by themselves.
- **Nothing lights a solid but you.** `lit` gives it a lamp and the light that comes through from behind. Tint what lies in the drink, for its light came through the drink.
- `solid`, `skin` and `within` work in the thing's own space. Send every direction through `at.into(x, y, z)`, or the sun turns with the glass.
- **A solid that reaches through the wall is seen in front of the glass**, like a sticker, for the first in the list owns the place. Work out how far each slice reaches (`r + R * sqrt(1 - (axis . outwards)^2)`) and keep it inside the wall. Two of ours stuck out for four rounds; judges wrote "decal" each time and nobody knew why.
- **Light leaves through the foot a hair below the ground.** In `around` ask for the ground with a little room (`max(o.y, 0)`, `step(-0.5, o.y)`), or black spikes come up inside the drink.
- A fault nobody can explain: switch the bodies and the parts of the surroundings off one by one, four pictures side by side. That found both of the above; guessing had not.
- Everything that touches the clear thing (a straw, a leaf, the slice on the rim) is a body of it. A separate mesh is painted over or cut off at the wall.
- `ior` true to life makes ice in water nearly invisible, as in life. What shows real ice is its cloudy heart, cracks and the part above the surface: `ice()` has them, and a lower `ior` (1.23). `heart` makes it cloudier. Let some cubes stick out, and give those a little white frost by `skin` (`veil` 0.35 to 0.7, uneven): bare clear ice in the air shows only a tangle of dark things behind it.
- For anything else that lies *in* a clear stuff (flakes, smoke, bubbles, a flaw in a gem) give the body `within: (a, b) => vec4(colour, cover)`, asked once for each stretch a ray goes.
- Looking down, what shines through the drink is **what it stands on**, behind it, not the sky. Make that place light, where the line of sight meets it, or lower the camera.
- Eight bodies take 3 to 5 seconds to build on a desk, 12 or more on WebGL2. A poster is a must.
- Things that move inside: feed their place through a `uniform`, and let them lag when the vessel turns.
- Return `false` from `update` when nothing moves and hand over `settle: thing.fine`: one fine picture is drawn and the phone cools down. A thing that is meant to live (bubbles, swaying) never rests: then keep `rays` at 2.

## Light has to go through it
- **Something bright must lie behind a coloured clear thing**, seen through it: a window, a glowing card, a white ground, a fire, a bar shelf. Then the liquid glows; before plain dark it is brown mud. For our iced tea this one choice decided a blind test. How large and where is yours: a low soft patch to one side in a place, the whole ground in a white studio, a thin strip in a dark one.
- The liquid stands out by being unlike its surroundings in colour or brightness. Ours was a cold drink, so cooler and darker around it helped; when all was the same warm yellow, judges wrote "haze". A whisky by the fire is warm in warm: then brightness and clear edges must part them. Hold the glow of the finish low for the same reason.
- Its edges need the opposite: on a bright ground, dark cards left and right outside the frame draw thin dark contours; on a dark ground, two tall bright strips do.
- One or two large reflections on the front, with a clean edge, of something that belongs to the place (a window, a soft box, a sign). Many small lights make it plastic.
- It throws a shadow with light in the middle, in its own colour, away from the lamp. Shadow without the light in it is a stone's shadow. Dark contact line under the foot.
- A thick foot, if it has one, is clear, sparkles, and picks up a little of the colour above it. An even olive or grey slab there says "mistake", and flat planes make one: swell the inner floor upwards in the middle and hollow the underside, as real glasses are.

## A small world inside glass
Models with shadows and thousands of flakes do not fit into a traced shape. Two ways that were built and ran fast, on a desk card:
- draw the inside to a picture, then draw the ball with a shader that reads that picture closer to its middle (water magnifies, less at the rim), plus the bent room and the mirrored room. Simple, one pass, and depth blur comes with it;
- or move each corner of each mesh to where the eye sees it through the ball (Snell, solved in `vertexNode`). Exact, also from the side; but the shadow pass does not see `vertexNode`, and flakes at the very rim stretch into needles unless they shrink there.

What decided a blind test between the two was not the bending but the light. For any world inside glass:
- **What is in there is the reason the thing exists.** It must be readable, and lit like a stage. True to life, a ball of water shows the room upside down, so a dark ground fills its top: "a dark bubble that swallows the upper half". Glass that is only clear is too clear.
- **And it must still be glass.** Give the inside an air of its own, a colour a little lighter than the room, chosen from the scene in it; filled too deep, two critics wrote "a picture inside a ball" and "no water". Both hold at once when that air is thin, the middle shows the room the right way up and a little larger, and only the band at the rim shows the true, turned-over room. Magnify little, or the lamps smear into one flat colour. Work the strength out from the distance of the eye, or a phone and a desk differ.
- **Glass is only seen against something.** Whatever stands behind (a lamp, a window, a line of the table, one bright card in a studio), something of it has to pass through the glass. Before an empty dark the clearest glass looks filled in.
- A mirrored window or streak follows the curve, fades at its edges and stays faint. Flat and sharp, every judge called it a sticker.
- What it rests in or stands on touches it with a contact shade, and hides nothing of the inside. Light thrown on the ground begins at its foot; a bright patch away from it is read as a mistake.
- The small true things of that very object carry the belief (in ours the flat air bubble that slides to the highest point, a turned foot, an engraved plate; in an aquarium the water line, the edge of the panes, the pump). The owner of this skill picked them out at once. Keep them when the light is mended.
- The ground inside has height: something near, a way in, something far. A thin flat strip looks like a model put on a lid.

## Cold and wet
Only for something colder than the air round it. A hot tea, a wine at room temperature, a perfume, an empty vase have none of it; a hot drink has steam and a clear glass. `sweat()` does this. Mist and drops only where the cold filling is, none above its level. True sizes lie far apart: thousands too fine to see one by one, hundreds of beads, a few dozen heavy ones that hang, some that ran and wiped a track with small beads left in it. They lie at random and keep off each other. **On a grid, or all alike, they read as soda bubbles or glitter.** The mist is a band under the level, not a veil over all: spread evenly it turned our red tea to grey milk. Go lightly (our tea has `mist` 0.09, `amount` 0.72), but not to nothing: two judges missed the cold band when it was that thin. `light` is a direction in the world. Each drop is a lens: the world upside down, dark above, bright below, one glint. A wet ring and a few flat drops on the table.

## Things to eat and drink
Mostly the person should want it. Ask what makes **this** food wanted, for it is not the same: a fruit or a cold drink by glow, wetness and crisp edges; bread by crust and crumb; chocolate by a melting edge and soft shine; a soup by steam; a steak by its browned side; ice cream by frost and the first drop. Work on that one thing first. (Spoiled, magic or toy food is a style or a story: then the opposite may be right.)
- Colours stay on the clean, rich side of true for that food. A dirty grey in the shade spoils any of it; green spoils meat and bread, not mint.
- **Show it as it is served**, unless they asked for it bare or the page needs it alone: think what the hand would add there, in that country and at that hour, and put in as few as tell it, made as well as the main one. Say that you added them.
- Cut fruit is translucent: light through the flesh, segments of unlike width with round shoulders at the peel, long juice sacs that point at the middle, pale walls, thickness with a rind you can see, wet shine on part of it. Check the hue against a photograph: warm light made our lemon an orange, and two judges named it first. A flat even disc facing the camera is a sticker: tilt it, let it dip half under, and cut a real slit where it sits on a rim.
- Nothing lies twice in the same way: another place and tilt for each, some touching, one breaking the surface. What grew or was made by hand differs in size as well; what came out of a mould does not.
- Choose the angle by where its best side is: low, at its own height, for layers and a tall glass; a little above, as one sits in front of it, for a cup or a filled plate; straight down for a laid table or a pizza. A long lens (fov 20 to 28) for one thing seen close.

## When you write your own tracer
- Many calls of a big function make the shader too large to build (45 seconds and more). Wrap it with `setLayout`, call it in one place inside a loop, take the count of a loop from a `uniform`. The same for colour: three slices of fruit are **one** layout function that takes the seed, and several leaves first choose the nearest leaf and are coloured once. That alone took our full glass from 23 seconds to 12 on WebGL2, with the same picture.
- Ask who owns the place, not how near the border is. A ray skimming a wall slips through a distance test, and the wall gets stripes.
- "Nothing hit" as a very large number may still pass the next test. Check that the hit exists.
- Contact shade and smoothing over time do nothing for a traced picture: `tiers: { high: { ao: false, traa: false, samples: 0 } }`.
- `?pass=clay` cannot show it. For the grey pass give every body `solid: () => vec3(.7)`, one after the other.

## Judge it
Hold it beside a photograph of the same thing. Is the filling glowing or muddy? Does the background bend and turn over inside? Can you count the things in it? Is the foot clear? Then turn it all the way round and look from the highest place allowed: there the filling's surface shows, and mistakes with it.
