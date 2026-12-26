# Face: measure, do not guess

The eye forgives a body and never a face. A face judged by eye stayed wrong for ten rounds; it came right once its edges were measured.

## Measure
1. Two to four sharp photos of the subject (one frontal, one three-quarter), for looking only.
2. Mark the same landmarks on each: eye centres and corners, nostrils, wings, base of the nose, mouth corners, lips, chin, brow. Solve one set of 3D points and one camera per photo by least squares. It tells how many millimetres each part is off.
3. Trace the edge of each opening (eye, nostril, mouth) in two photos and triangulate it. Openings are never the shape one expects.
4. Render from the photo's own camera and put both side by side, whole, and again with nose, one eye and mouth enlarged.
5. Shape in a grey preview that takes seconds; render only when the grey is right.

## Form
- **Nose**: pads of flesh with soft valleys, a rim over and behind the nostril, an opening with a soft lip and flesh colour inside, dark only deep down. A round black hole in a smooth surface reads as drilled.
- **Mouth**: lips have a thickness, a wet line where they meet, corners that tuck in. If the film ever opens it, build it open first: [mouth](mouth.md).
- **Wrinkles and folds** follow what the face does most, and cross the direction of the pull.

## The rig comes first
A face has a skeleton too, and it hangs on the head's bone as part of the body's rig ([motion](../motion/README.md), "The order"). Build it bare, move it bare, then put the skin over it. `act.Face` holds the usual parts; give it only what this face has.

| Part | How it moves |
|---|---|
| skull, upper teeth, wings' roots | never, only with the head |
| jaw, lower teeth | turns about the joint in front of the ear; opened wide it also slides forward; swings sideways |
| lips | a ring: the lower one goes with the jaw, the corners half way, the upper one hardly; they also reach forward, spread, press shut |
| tongue | a chain that starts in the floor of the jaw |
| eyes | turn about the ball's middle, both to one place |
| lids | turn about the same middle, never slide; they go with the look |
| brows, cheeks, wings of the nose | slide over bone: inner and outer end of a brow apart from each other |
| ears | a person's stay; many animals turn them, each by itself |

Then couple them: the look goes first, the lids with it, the head after it, the brows lift with a look upwards or something new; a hard bite pulls brows and ears; a chew moves the temple.
Test every handle at both ends on the bare rig: jaw keeps its shape, lips do not cross, lids stay on the ball, the skull never bends, the face stays on the head however the body turns.

## In motion
Jaw, lips, chewing and speech: [mouth](mouth.md). Lids turn round the eyeball, so rotate them about its centre; never slide them. The upper one does nearly all of a blink, and follows the gaze up and down. A blink closes in 2 to 3 frames, opens in 3 to 5.

## Check
A stranger names the subject from the face alone. Neutral face, mouth open, eyes shut and one strong look, each enlarged: no rubber between the lips, no gap between lid and ball, brows that stay when only the lids close.
