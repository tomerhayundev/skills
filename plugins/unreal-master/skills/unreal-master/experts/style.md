# Style: a layer, not a field

Style changes how things are drawn. It never excuses how they move or stand. Settle it in the brief, in the person's own
words and pictures, and apply it to everything: one realistic tree in a painted world breaks both.

With no style named, make it look like a real place, seen by a good camera.

## The dials

| Dial | One end | The other end |
|---|---|---|
| Shape | Measured | Simplified, exaggerated |
| Surface | Scanned, worn | Flat colour, brush marks |
| Light | One sun, true falloff | Banded, coloured shadows |
| Colour | What the camera saw | A chosen palette of few |
| Detail | At every size | Only where the eye should go |
| Motion | Measured | Stronger poses, held longer |
| Camera | A person with a lens | A stage, a map, a toy |

Write each dial as a position and a reason. "Simplified shapes, true light, few colours, because it is for children and
plays on a phone."

## What never changes

- Weight: heavy things start and stop slowly in every style.
- Contact: feet and wheels meet the ground.
- One main light, and shadows that agree with it.
- The eye knows where to go within a second.
- Text on screen is readable.

## In Unreal

In this order; stop as soon as the corner looks right.

1. **Shapes and colours of the models.** Simplified forms and a small palette, made in Blender. This is most of a painted look.
   `[untested: ours]`
2. **Materials.** Flat or brushed colour pictures, little shine, colour that changes gently with height. `[untested: ours]`
3. **Light and air.** One coloured sun, a sky with a colour of its own, haze as a painted backdrop. `[untested: ours]`
4. **The Post Process Volume's own settings** for colour, contrast and glow. Epic asks to use these before anything custom.
   `[untested: official]`
5. **A post process material**, which changes the whole finished picture: outlines, bands of light, paper. Few, because each one
   costs time in every frame. `[untested: official]`

Library scans do not belong in a painted world unless their surfaces are repainted. Compare with the style's pictures, not with
photographs.

## Finding a style from an example

Look at five pictures of it. Note what is **missing** from them: that is most of a style. Then set the dials and test them on
one small corner, with one large thing, one small thing, some ground and some sky. Approve the corner before the world.

Copy the principles of a style, not a living artist's characters, places or marks.
