# Acting: movement with a reason

Movement is made on the bare rig, before there is a body to look at (`README.md`, the order). Everything here is for bones first.

The rules below are for living bodies that move as they would. A robot, a puppet, a ghost, a stop-motion figure or a very still person breaks some of them, and that is what tells us who it is: name which ones, and break those fully and the others not at all.

## The rig
- `Rig` holds the bones, `rig.join(new Face(marks, hinge))` hangs the head's own joints on it, `bare(rig)` draws it all: one side warm, one side cold, the middle white, flat plates for hands and feet.
- **Handles, not angles.** Say where the hand is, where the foot stands, what the eyes look at; the rig finds the joints. Hold a foot by its ball: then the heel can rise while it stands.
- **Every joint has an end.** Usual limits: elbow and knee 150 degrees, wrist 80, ankle 60, neck 45, each part of the back 30 to 40. Put them in `reach(..., fold)`, `point(..., most)` and in the check.
- **A forearm turns about itself only so far**: 95 degrees each way, less in comfort. When the check finds a wrung wrist, change where the elbow points and where the palm looks **on the way**, not the end pose: turning the palm upward half way brought one from 104 down to 51.
- A target must be in reach through the whole path, not only at its end. A hand led straight through the shoulder folds the elbow past its end: give the path a bow.

## The act
- **Poses are numbers**: where hips, hands and feet are, where elbows and knees point. `Rig.reach` finds the limbs. They mix with `mixPose`.
- **Intention first.** Eyes, then head, chest, arm. Force starts in the hips and travels outward: every part has its own start and length, tenths of a second apart. All parts on one clock is a poster changing into another poster.
- **The look has a target in the world** (`solveFace(handles, place)`), so eyes stay on it while the body turns under them. Past 35 degrees the head must turn too. Blinks are uneven, and one often falls on a turn of the head.
- **The weight hangs over the feet.** `centre(rig)` finds the middle of the mass. Slow or still, it must lie over the ground between the feet; only a fast move may leave it, and it ends in a caught step. To load a push, sink and shift the hips over the leg that will push.
- **Prepare, act, settle.** Small move back, fast move, overshoot, rest. For a blow about 0.13 s, 0.07 s, 0.5 s. The faster the act, the longer the preparation. That is for an arm: when the whole body crosses, spread it over about a quarter of a second, hips first, then chest, then arms. **A body that crosses in two frames is a teleport**, and a preparation that only holds its pose is a freeze: let it sink on until it goes.
- **The strongest moment is one clear shape that reads as a silhouette.** For a throw, a blow or a reach that is a line from the back foot through hips and shoulder to the hand, arms nearly straight; for grief, fear or sleep a closed curve. No hand in front of the face at the moment that tells the story.
- Paths are arcs. Left and right are never the same. Weight sits over a foot. Never quite still: breath, sway, a weight shift, a foot lifted and set down anew. A foot is lifted, carried, set; it is never pushed.
- Feet follow distance walked, not time, and a foot on the ground does not slide at all. Check from the side with a grid.
- For files: `AnimationMixer`, `crossFadeTo`, one clip a state, speed of the walk matched to speed over ground.

**Drawn time**, for a look borrowed from drawn film: hold the body's pose at 12 a second and let the effects and the camera run at full rate. Not for a figure the visitor steers: there it feels like stutter. A heavy hit may stop the world for 3 to 6 frames.

## Somebody who rides (board, bike, horse, sled, boat)
- **The ride comes first, the body second.** Let speed, turn, slope, grip and bumps be worked out alone, tried with a box, then pose the body from them: lean from the pull of the turn, crouch from speed and bumps, arms late and against it. A pose played by itself on top of a moving thing is a doll on a trolley.
- **Balance is measured along the pull they feel**, not straight down: in a turn that is down plus outwards. Turn the check by that angle, or a good lean fails it.
- Contacts are measured on the thing ridden, not on the ground. A foot that pushes off stands still **on the ground** while the ride moves on.
- When the legs are too short for the wish, the hips come down; when the ankle is at its end, the heel lifts. Neither foot nor board is allowed to float.
- **Shape the clothes in the pose that is seen most.** Trousers and jacket modelled standing and bent into a crouch come out as pipes; modelled in the crouch, with the folds where that pose presses, they hold.

## Bodies that are not people
Look up how the animal drives itself; that is the whole movement.
- **Fish and snakes**: a wave runs from head to tail and grows on the way; the head hardly moves. Faster swimming is a faster wave, not a wider one. They turn by bending into the curve, glide between strokes, and hover with small fins. They notice, turn an eye, then go.
- **Four legs**: walk, trot and gallop are different orders of feet, not different speeds. The back bends. The head balances.
- **Birds**: the down stroke is slow and wide, the up stroke quick and folded. The body rises and sinks against it. Much gliding.
- **Bodies without limbs** are built by a row of rounded sections along a curve: measure width and height at eight places from a side and a top view. Fins, ears and wings are thin sheets with rays, thick at the root, ragged at the rim, with light through them; never flat cards. Scales and feathers follow the flow of the body, change size along it and catch the light in patches, not in a grid.

## Crowds
Near: real bones. Middle: bones baked into a texture, or legs swung in the shader. Far: a few coloured shapes. Give each a purpose and a direction: people walk on pavements, in pairs, stop at stalls. Twenty who mean it beat two hundred who drift.

**Cloth, tails, long hair.** `Chain` for anything that hangs or trails; tips move later than roots. Wind has gusts, and a heavy scarf falls when the wind stops.

**Acts overlap.** The next one begins before the last has ended, and hips to head turn together. One movement, stop, next movement, stop is the commonest fault of movement made in code. Do not make the same move three times alike.

## Giveaways
Sliding feet; both arms alike; elbows bending the wrong way; hands through things; eyes looking at nothing; all blinking together; a body turning like a tin on a plate; dead holds; a free hand that does nothing for seconds.

## Check
1. `audit(frames, fps, { middle, bend, twist, ground, reach })` with a frame from `look(rig, contacts)` each step. It fails on: one part jumping for a frame, everything still, stop and go, hips or back taking no part, a joint past its end, a forearm wrung (`twist`), weight outside the feet (frames from `look(rig, contacts, PERSON)`, other shares for other bodies), a foot that slides or sinks, a limb short of its target, eyes at the end of their range, no blink. Run it after every change; mend the rig or the path, never the limit. Where stillness or stop and go **is** the point (a man sitting in grief, a puppet), tell the check so with `holds: [[from, to]]` in seconds, leave out what cannot apply, and write down which rule you broke and why. What it still says about the rest counts.
2. The strip on bare bones, 12 frames, from the side and nearly from the front. Then two versions, order by coin, judged by somebody else.
3. The same strip dressed, from the scene's camera, at desk and phone width: a pose that moved can leave the picture. A good still can hide a bad movement.
