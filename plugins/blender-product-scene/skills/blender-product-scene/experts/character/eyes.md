# Eyes: where the viewer looks first

## Build
- A ball with an iris and a dark pupil **inside**, and over them a clear, bulging, wet cornea whose normals face outwards. The pupil seen in a photo lies about a third of the ball's radius behind the front of the cornea: a ball placed on the marked point sits too deep.
- Iris: a dark outer ring, fibres, a different tone near the pupil. The white is never white: greyer to the corners, faint veins, shaded by the upper lid. In many animals hardly any of it shows.
- Lids with thickness, resting on the ball; a wet line along the lower one; pink wet flesh in the inner corner; a fold above; lashes few and uneven.

- **In code**: `eyes.Lids(wide, up, low, tilt, peak, dip, thick, fold)` from a photo of the open eye, in degrees seen from the middle of the ball. `sit` lays its skirt on the head, `skinned.eye` makes ball, iris, cornea, water line and lashes and moves them with `move.eyes`. The eye of a big animal is small in its head and its lids are thick: read the size off the photo, never enlarge it to make it friendly.
- Shut, the upper lid comes down to the lower one and does nearly all of the way; upper lashes turn down with it. The upper lid also follows the gaze up and down by half.

## What makes it alive
- **One main light in it**, high and to a side, from the film's real key, and many small broken shapes rather than one white card.
- **The light must follow the look.** Cards that were placed for one still leave the eye black as soon as the head turns or the gaze drops, and a black eye reads as a hole. For every frame take the direction between the gaze and the lens (leaning to the gaze), mirror the lens in it, and set one small card there that only reflections see (`visible_diffuse = False`). Check it at the lowest look, at the furthest turn and in the half-closed eye.
- Both eyes meet on the same point. Aimed at infinity they look dead; aimed at the wrong depth they squint.
- Eyes jump, they do not glide (2 to 3 frames), then hold for a third of a second to two seconds, with tiny corrections. They follow smoothly only something that moves.
- **The pupil is never of one size.** It closes a little at every new thing it looks at (within .1 to .3 s), opens again over .3 to .8 s, and wanders in between; wider in the dark and with interest. By 3 to 6 % in people, by 20 % in a parrot.
- **An eye is never still, not for one frame**: between jumps the gaze drifts by a fraction of a degree. Nor does it jump like a clock: .3 s, then 2 s, then two close together.
- **Looks change under the lid.** Half of the wide looks carry a blink, and when the eye opens it already looks elsewhere. That also hides whatever must change unseen, such as the join of a loop.
- **A blink belongs to the whole surroundings**: the ring of skin flattens, folds nearby are drawn along, further out it fades; brow or down moves a hair's breadth. Lids that shut in a rigid face are a doll's. Some blinks come double, .3 to .5 s apart. After a long closing the eye opens half, closes once more, then opens.
- `move.eyes(c, looks, shut=, play=, quick=)` gives gaze, pupil, lid and the pull on the skin for every moment; it adds the small looks and blinks nobody writes down.

## Check
Enlarge one eye to fill the picture. Hole in a mask: the ball is too deep or the lids too thick. Glass marble: no lid shadow, no wet line. Then the pair: where exactly do they look?
