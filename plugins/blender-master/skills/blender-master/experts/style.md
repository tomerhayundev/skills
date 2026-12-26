# Style: true to its own world

"Realistic" is one style among many. Anime, a storybook, clay, low poly, a graphic poster: each is judged by one question, **is it the best of its
own kind?** Never by how near it comes to a photo, unless a photo is the style. Settle the style first; it is a separate layer, and everything else in the
experts still holds.

## What never changes with style

Structure under the surface, joints that turn where they should, weight, who looks where, prepare-act-settle, hands that truly hold,
contact, one clear light, a camera with a reason, detail where the viewer looks. A drawn fighter with no weight fails as surely as a real one.

## What the style decides

| Dial | Photo-real | Drawn, anime | Clay or felt | Graphic, low poly |
|---|---|---|---|---|
| Shape | measured on photos | proportions pushed on purpose, clear silhouettes | thick, rounded, tool marks | few planes, exact edges |
| Surface | many scales of accident | flat colour areas, few chosen details | one material for everything, prints and fibres | plain colour, no texture |
| Shading | light does it | two or three tones with a designed border; coloured shadows; a rim | soft real light, small scale | flat or one soft gradient |
| Line | none | outlines of varying width, inner lines where form turns | none | sometimes a contour |
| Hair | strands | big locks with a designed shine | sheets, ropes, wool | solid pieces |
| Eyes | wet ball with depth | large, layered iris, placed highlights that hold their place | beads, painted | dots |
| Time | every frame | drawings held 2 or 3 frames, fast parts on every frame; long holds, sudden bursts, smears | held 2 frames, small jitters | clean curves |
| Effects | simulated | designed shapes: flame, smoke, sparks as flat layers with a hot core; impact frames, speed lines | cotton, foil, paper | simple geometry |
| Camera | lens, depth of field | bold angles, background sliding in layers, strong foreshortening | close, shallow | straight, graphic |

## Work

1. **Name the style with references**: three to five pictures or clips the user means, or the nearest known kind in plain words. A style is copied as a set of rules, never as somebody's character.
2. **Fill in the dials** for this film, one line each, before building. Mixed dials (pores on a flat-shaded face, soft shadows on a drawn one) are what makes style look cheap.
3. **One frame that is finished in the style** before any motion. Compare with the references at the same size.
4. **Motion in the style's own timing**, on the same good poses and arcs as always: see Drawn movement below.
5. **Detail means design**: in a drawn style the quality lies in line, silhouette, colour script and effects, not in more texture.

## Drawn movement (anime, cartoon): build it true, then push it

Study two takes: a **real body doing the nearest act** (a two-handed throw for a blast from the hands, a jump for a flight) for where the weight goes, and a **drawn clip of the kind** for
timing and effects. Build and audit the movement on every frame, as for a real one (`move.audit`, contacts, weight). Only then push it, in this order; every number is a start, not a law:

1. **Fewer, larger, clearer poses.** Each big moment is one pose that reads as a black shape: hands, weapon and what they hold stand clear of the body, seen from the side they act to. A charge held in front of the chest is a lump; held behind the hip or out to the side it is a charge.
2. **The wind-up goes further and longer than life**: 1.3 to 1.6 times the reach, 1 to 2 seconds held near its furthest, creeping on (5 to 10 % more), hair, cloth, breath and dust alive in it.
3. **The blow is shorter than life**: 2 to 4 frames from wind-up to full reach. Between them at most one drawing, and it is a smear: the limb stretched along its arc to 1.5 to 2 times its length, thinner in the middle, for one frame, never two.
4. **Past the mark, then back**: 10 to 20 % too far on the first frame of the hit, settled over 6 to 10 frames, each part a little later than the one that carries it.
5. **The world answers**: the body is thrown the other way by what it throws (the whole body slides or steps back, 3 to 10 % of its height for a big one), the ground breaks or dust leaves the feet, hair and cloth arrive last. A blast with no recoil is a lamp.
6. **The hit gets time**: 1 or 2 impact frames (two or three flat tones, turned round), then 3 to 6 frames where everything stands still but the effect, then it goes on. The hit is in the picture when they come: frame the target, or cut to it.
7. **Timing last**: `move.held(...)` on the poses; `audit` is done before it and not after: a held drawing is allowed to be still.

What is thrown is a thing with a birth, a journey and an end: it gathers (from many small ones, quicker towards the end), grows in jerks, leaves with a flash at the hand, is stretched along its way while it speeds up,
drags a tail that stays behind, lights what it passes, and ends **on** something, with pieces that fly off that and fall.

## In Blender

- Tones: Diffuse or Principled into Shader to RGB (EEVEE) and a stepped ramp; bend the border with normals from a simpler shape so shadows fall in clean areas. In Cycles, a ramp on light direction read from the geometry. View transform Standard, so chosen colours stay as chosen.
- Lines: Line Art or Freestyle, or a slightly swollen, inside-out copy of the mesh in the line colour; vary the width by hand-painted weight.
- Held drawings: `move.held(n, 2, quick=, still=)` on the finished poses (each drawing 2 or 3 frames, the blow on every frame, a hold where the wind-up is furthest); camera and effects stay on every frame. Never use it to hide a movement that is wrong underneath.
- Effects: animated shapes with a hard-edged ramp, a bright core and a real lamp that throws its colour on the character and the ground.

## Check

Beside the references: could it be a frame from the same world? Then the ordinary checks: weight, contact, gaze, silhouette, cuts.
**Status: the drawn, clay and graphic columns are knowledge, not yet proven by our own finished films.** Say so if it matters, and test one frame early.
