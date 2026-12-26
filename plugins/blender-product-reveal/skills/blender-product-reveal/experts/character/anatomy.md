# Anatomy: a body that could stand up

## Find out
Head to body, arm to leg, hand to face, width of the shoulders and hips, where the joints really are, how it sits, stands and leans, where fat, muscle and bone lie close under the skin. Measure on photos (`scripts/measure.js`, a grid over any picture in the browser) and keep the places as numbers; proportions guessed from memory come out as a person in a suit, or an animal like it.

## Build
1. **Bones first**, at real size, joints where they truly turn (the hip is deep inside, the shoulder rides on the ribs, the neck starts between the shoulder blades).
2. **Flesh round the bones** (`kit/flesh.py`, the way of working in [dressing](../motion/dressing.md)): smooth unions of limbs and eggs on a distance grid, or a sculpt. One continuous skin, finer cells where the lens comes close (face and hands about 0.3 to 0.7 mm on a small body, trunk 1.5).
3. **Weights by distance to the bones**; add a corrective shape where a joint folds or swells (shoulder raised, elbow bent, hip in a squat).
4. **Pose before judging.** The way it sits is half of the likeness. Hands and feet lie on the ground by measure.

## What makes it real
Asymmetry, weight that presses flat where it sits, a belly that moves, skin that folds on the inside of a joint and stretches on the outside, bone that shows at elbow, wrist, knee, brow.

## Check
Grey, four sides, beside the photos. `likeness.compare`: every length against the photo's, within 8 %. Black silhouette (`likeness.over`): is it that being? Every joint at its two extremes: no collapse, no candy-wrapper twist. A seam between two meshes shows later as a line in the hair: look for open edges now.
