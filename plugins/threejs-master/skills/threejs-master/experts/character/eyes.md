# Eyes: where the viewer looks first

## What makes them alive
- **One main light in them**, high and to one side, the same side in both. A second small one at most.
- Eyes are part of the rig: a ball, two lids round it, a look. Give them a place in the world (`solveFace(handles, place)`) and they hold it while head and body move.
- Both meet on one point. Aimed at infinity they look dead; at the wrong depth they squint.
- They **jump** in 2 to 3 frames, then hold a third of a second to two seconds. They glide only when following something that moves. They lead a turn of the head by 2 to 4 frames.
- Blink every 2 to 6 seconds, unevenly, 0.1 to 0.15 s, faster shut than open. Never all characters together.

## Realistic
A ball with the iris and pupil inside and a clear bulging cornea over it. Lids have thickness and turn about the ball's centre, never slide. The white is not white: greyer to the corners, shaded by the upper lid. A wet line along the lower lid.

## Drawn
This is the large drawn iris of Japanese-style drawing, and what we built. Dots, beads, plain white ovals with a pupil or a single line follow their own works; what stays for all of them is one clear direction of the look, lids that carry the mood, and a far eye that survives the turn of the head.
- **The eye lies behind the lids**, in a shallow bowl, half a centimetre deep in the middle and almost flat at the corners. Then in profile a lens shape is left. A painted eye on the skin slides off the edge of the face. The bowl never stands out past the skin, or a white patch grows at the temple.
- **The far eye, from 25 degrees on, needs help.** True to the shape, the bridge of the nose covers its inner half and what is left is the wall of the lid: a dark sliver. A draughtsman gives it whole, only narrower: lid line, full iris, highlight. So for that eye alone, as the head turns, the bowl rises almost to the skin (handle `turn` in degrees; `visage.facing(camera, head)` measures it each frame). Drawing the eye in towards the nose without raising it made it worse, the nose then hid more.
- **It ends before the edge of the head.** Past the place where the skull turns out of sight only slivers are left: white, wall of the lid, skin, lower line, outline, five stripes where one line belongs. Measure how far the skull still faces the camera at that turn and close the eye there (`visage.clear(degrees)`, on by itself with `turn`; `eye.cheat` is the most it may take). The wing of the lash gets shorter and thinner with it, so it does not clot with outline and hair, but an angry lid keeps its weight. Leave the iris its width: narrowed along with the eye it lost its look in the clenched face.
- **Enlarge the fault before mending it.** At sheet size this was "a squeezed eye" and two rounds of squeezing it differently changed nothing. At three times the size it was two dark lines beside each other, and one had no business there.
- From about 55 degrees on a drawn far eye is another shape altogether: a small wedge behind the bridge of the nose. The kit does not do that yet.
- The lids are the edges of the cut, with a thickness. The lash is its own raised strip with its lower edge on the lid, and runs out past the corner.
- **The upper lid carries the look**: heavy, thickest above the iris or at the outer corner, running out past the eye in a point. The lower one is a short thin line near the outer corner.
- The iris is a tall oval **cut by the upper lid**. A whole circle in white stares. Dark ring, dark above, light below, dark pupil, a big highlight that overlaps the pupil's edge.
- The upper lid throws a band of shade over white and iris.
- The brow is a tapered shape, thick at the nose, one bend. It carries the mood more than the eye does. Keep it clear of the hair, or let it be drawn over it on purpose. In anger its inner end comes down on the lid and flattens it there; the lid never closes evenly.
- Size: between a quarter and a third of the face's width each for an adult hero, larger for a child or a soft style.

## Check
One eye enlarged to fill the picture. In the light of the scene too: lamps and flames wash an iris out, so the parts of the eye take their own light only. Then the pair, small: where do they look, and what do they want?
