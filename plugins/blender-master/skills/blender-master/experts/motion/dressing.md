# From a movement to a body in a place

For stages 4 to 6: the bare rig moves well, now it gets flesh, a cover and light. Worked example, start to end: `examples/four_legs.py` (the movement, writes the joints of every frame), `examples/body_on.py` (one body round them), `examples/dressed.py` (coat, eyes, place, lens). A person in clothes: `examples/dressed_person.py`, walk to render in one file.
The three are separate files on purpose: the movement can be mended without touching the coat, the coat without touching the movement.

**The proof this order works**: the same grey tubes that judges called "a toy" became, with one continuous skin, a short coat and true smear, a dog that is taken for a photograph at first glance. Nothing in the movement was changed. So do not judge a movement's look by its tubes, and do not polish tubes: at the gate of stage 3 go on.

## Flesh (`kit/flesh.py`)

1. **The bones standing still, in the movement's own lengths.** Take each length as the median over the film and build a standing pose from them. Measured apart, the skin stretches on every frame.
2. **Its measures, off a side photo of the real one, before the first ball of flesh.** `scripts/measure.js` lays a grid over a picture in the browser (choose one from far away, level, standing or in a calm step); write down fifteen places: top and back of the rump, back, shoulder, crown, brow, eye, chin, belly twice, root and tip of what sticks out (ear, tail, trunk, beak), soles. `likeness.compare` then says which length is wrong and by how much, `likeness.over` lays the outline over yours. Built from memory a body comes out as "something like it": in our test an elephant's ear was a quarter too small and its belly a fifth too shallow, and everybody who saw it said that the head was too small. No hide, coat or light mends that.
   - A head that looks too small is often a head of the right size with small ears, thin cheeks or a long bare neck. Believe the numbers, then look again.
   - A photo of a furred or feathered animal shows the outside of its coat: measure yours with the coat on (`grey.coated`: 13 mm all round on a small monkey, a third of its arm).
   - The movement needs the same measures (where joints lie, how long a leg is). Take them once, before the rig, and build both from them.
   - Correct what is over 8 % off, worst first, and measure again: three rounds of a minute each. A place marked wrongly on your own body shows as one huge number among good ones.
3. **The trunk and neck from measured sections (`Flesh.trunk`), the large muscles as spindles on the bones (`Flesh.muscle`)**, see [anatomy](../character/anatomy.md); then the small volumes. **Fill what fills this body, not one sausage for each bone.** Look at it from the side, the front and above. A chest deep and narrow; a waist drawn up; a back that is one long beam; a neck that is a wedge and starts at the breast bone; a thigh broad from the side and flat from the front; the bone right under the skin at knee, heel, wrist and brow. The middle first, then one side, then `both()`.
   - A long part with many joints (tail, trunk, finger, neck) is one `rope`, never limbs melted into each other: melting adds flesh at every joint, and it comes out as a string of beads.
   - A chain simulated with four links has four corners. Draw it through a smooth line with more links (`rope()` in the example).
   - Eyes lie in sockets under a roof: `ball(...).cut()`, then the brow. A ball set on the skin is a button.
   - Feet have toes. Seen on the ground in every step, a sock is noticed before a face is.
4. **`weights`** blends over the skin, not through the air, so a hand resting near a thigh is not glued to it. **`pose`** gives a folded joint its lost flesh back and lets a longer stretch get thinner. A limb that turns along its own length needs its side given at both ends, or it is wrung out at one ring.
5. **`jiggle`** what is loose: ears, belly, cheeks, a load. Little of it (one to three centimetres on a dog); it is felt, not seen.
6. **`work`** makes every muscle thick when it is short and thin when it is stretched, from the joints alone; **`swell`** does by hand what is no muscle across a joint: a muscle is thick when it is short. Take how much from the joint it bends and from the load the leg carries (4 to 8 % of the limb's thickness); ribs from the breath, a throat from the swallow, a cheek from the food. `near` makes the patch.
7. **`lie_on`** last: what carries weight goes flat and wide on what it stands, sits or leans on. A paw that stays a ball dips into the ground or hovers over it. If more than a third of a sole is under, the movement is wrong, not the flesh.
8. **`check`**: closed skin, volume kept, no long stretch; **`girth`**: every folded or turned joint keeps its thickness. Then look: at rest from four sides, and the film's hardest moments near (most folded, most stretched, the turn). `body_on.py folder near` does both.

A rigid thing (a machine, a lamp, a car) skips all this: each part is a mesh carried by its own frame, and `skinned.follow` gives it keys.

## Cover (`flesh.Coat`, `kit/skinned.py`)

- **The lie of the hair comes from the skin on every frame**, not from the bones: over a bent knee it runs along the bend by itself. You give only the direction at rest (nose to tail along the trunk, down the legs, on the flanks also falling), the length, and how closely it grows.
- One number for how far into the coat a point is; length, lean and colour ride on it. Shortest at nose, eyes and feet.
- Colours hair by hair: two tones that meet over a wide band, pale below, dark towards the nose, each lock its own shade, roots at .4 of the tip. The skin below is dark.
- Bodies without hair: skin with the `rest` places as texture coordinates ([skin](../character/skin.md)); scales and shells ride as small meshes on the same squares.
- **Bare thick hide**: three sizes of folds, each where it belongs. The big ones in the mesh (`flesh.folds`, wider than four cells of the skin: behind the elbow, at knee and wrist, across a trunk, at the throat), the middle and fine ones in the material (`shade.hide`), and dust that lies on the plates and not in the creases. Every one of them uneven: some deep, some gone, some forked. One even net is a football. Long wandering lines across the way the skin bends read as hide; closed cells all alike read as dried mud. Size by the animal: plates of one to two centimetres on an elephant, not five.
- **What is thin and moves (ear, fin, wing's skin, comb, leaf)**: the movement gives a net of points, `flesh.sheet` gives it thickness from root to rim, a round edge, nicks and soft bumps. Draw its outline from the photo too, bend it once along its length, and let light come through where it is thin. The free rim is longer than the root, so an ear is a fan with a rolled edge and waves, never a board (`act.flap(slant=, shape=)`).
- **Eyes** (`kit/eyes.py`, `skinned.eye`): lids that lie on the ball, with the same skin as the head. Cut the socket first, `Lids.sit` on the head at rest, then the head's own turn carries it.
- Meshes that share one skin material need the same attributes (`tint`, `rest`), or they come out black.
- For stills or a test, pose only the frames you will look at (`now` and `pose` with those frames alone).
- Parts that move as one with a bone (eyes, teeth, a collar, a saddle): `skinned.rigid` reads the head's own turn off the finished skin, so the eye sits in its socket on every frame. Move everything with one call, `skinned.go(t)`: a part that is left out (lids, lashes) stays where it was on the first frame.
- What grows out of a body (tusk, horn, claw, beak) leaves it through a sleeve of flesh or skin, thicker round it than beside it. Set on the surface it looks glued.

## Smear: most of what makes a quick thing real

- `skinned.go(frame)` writes places and speeds, so a planted foot is sharp while the leg above it smears. That difference alone says "filmed".
- **The camera pans with it, and has keys** (`skinned.follow`, `skinned.aim`). Moved by script without keys, it smears the runner and holds the ground still: the wrong way round.
- **Who holds the camera, and does everything behind the runner move as it would for them?** A photographed background is infinitely far. A camera that rides along at the runner's speed leaves it standing still while the ground flies by: a treadmill. Stand still and pan with a long lens (13 m, 180 mm), or build bushes and posts near enough to pass.
- The operator is a spring too: a little behind when the runner sets off, a little past when it stops. But they know where it is going, so most of the lag is made up with its own speed (`dressed.py`, `lead`), and the pan is already going when the film begins.
- Shutter: .5 for a calm scene. At a gallop .25 to .3, or nothing is sharp but the paws.

## Place and light, for a test and for the film

- A scanned ground and a photographed place, never a plain floor and an empty sky. A low sun from behind and the side for the edge of the coat, the place's own light for the rest, bright enough that the side towards the lens is read.
- Ground level where it treads, uneven beside it, contact shadows under each foot. In grass, snow, sand or water the ground answers (`passive.md`).
- **Solve outside the film, even where the solver could run inside it.** Blender's own Python has no scipy; `kit.whole` then uses its own numbers, so solving, measuring and grey clips can all go to a render machine as one job and leave the user's PC free. Solve every moment the film asks for outside (each frame, and the moment the shutter closes for the smear), save the poses in one file and let the film only read them, with an error when a moment is missing. It also keeps the approved movement apart from the look: colour work can no longer change it.
- **Small movements are set again when the cover is on.** What a grey body seen from afar needs to be readable is too much on a face with skin seen close: a chew that read well in grey gaped like a shout. Look at six following frames of each small act from near, turn its size down, leave its timing alone.
- **The rock, the seat, the ground must fit the approved pose, not the other way round.** Measure the lowest points of feet, hands and trunk through the whole take, then shape the ground under them (a shallow hollow where a hand reaches lower than the feet stand).
- **What is held smears with the hand.** A smear written per point (velocity on body and hair) does not reach a small object that is only moved to its place: the hand blurs, the thing in it stays sharp and seems to float. Give it the same speed, and look at the fastest frame of every carry.
- 420,000 hairs, 1152 x 648, 48 samples: some 4 s a frame on a 10 GB card. So look at a dressed frame early, and render the whole movement dressed at small size before judging it.

## Order of looking

Grey body near, at rest and in its hardest moments. Then four dressed frames: the most stretched, the most gathered, a calm one, and the head from near with a long lens. Then the whole clip. What a still forgives (popping hair, a sliding eye, a foot that hovers) only the clip shows.
