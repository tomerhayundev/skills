# Light

Decides the time of day, the depth, and where the eye goes. More of the believed picture comes from here than from any model.

## What makes light real

- **One source is in charge.** Everything else answers it. Outdoors: the sun, or the sky when the sun is hidden.
- **Low light shows form.** Early, late, or through a window: long shadows describe the ground. High noon flattens it.
- **Shadow has a colour.** Outdoors it is filled by the sky, so it is cooler than the sunlit side.
- **Air is visible with distance.** Near is dark and rich, far is pale and close to the sky's colour. That is depth.
- **The eye adapts.** A dark forest is dark beside its bright clearing, and that is the beauty of leaving it.

## What gives a fake away

Several suns. Shadows that are pure black, or absent. Everything equally bright. Fog that is the same everywhere. Bloom on
every edge. An indoor room lit from nowhere. A picture that pulses as the camera turns.

## Order of work

1. Choose the hour from the story, then the sun's height and direction from the route: ahead for drama, from the side for form.
2. The main source only, on grey objects: outdoors sun and sky, indoors the daylight through the openings, at night the one
   lamp that matters. If the picture is not already good, move the sun, not the settings.
3. Fix the exposure by hand, and measure it.
4. Air: a little haze first, then more in the low places.
5. Lamps, only those with a reason to exist. Switch each off and on; if nothing changes, remove it.
6. Colour grading last, and small.

## In Unreal

- Lumen gives bounce light and reflections that follow changes. Hardware ray tracing is its default. `[untested: official]`
- Build rooms from separate walls, floors and ceilings. A whole furnished room as one object does not light well. Use the
  Surface Cache view: pink areas bounce no light and look black in mirrors. `[untested: official]`
- Plants and other repeated objects join the bounce light only when they are Nanite. `[untested: official]`
- Sunset starting point in the lighting guide that comes with 5.9: sun 300 to 1000 lux, and no more than three look-and-change
  rounds before you rethink. Its fog numbers (0.000002 to 0.00002) are far below what others use, so set fog by eye: raise it
  until the far trees turn pale while the near ones stay dark. `[untested: reported, 5.9]`
- Automatic exposure washed out a 600 lux scene. Manual metering with an exposure compensation near +3.5 gave a middle picture there; +1.5
  was dark.
  These numbers are one scene's, so measure yours. `[untested: reported, 5.9 on a Mac]`
- Manual exposure may also apply a physical camera's settings, which made the finished game far darker than the editor. Check
  that switch and compare both. `[untested: reported, 5.9 on a Mac]`
- Lights made by code can start with no real unit. Set the unit, then the strength, then read both back.
  `[untested: reported, 5.9]`
- Judge light only from the game view, after it has settled: a second or two outdoors, ten after going from sun into a room ([going in](built.md)). The off-screen capture tool shows blown
  whites and black shadows that are not there. `[untested: reported, 5.9 on a Mac]`

## Smaller fields

- **Rooms:** one window or lamp leads. Outside is brighter than inside. Light has to land on something: a floor, a table.
- **Night:** never black. A dim, cool sky, small warm sources, and wet or pale surfaces to catch them.
- **Forest:** the ground is darker than people expect, with a few bright patches. Rays need haze, gaps and a dark background. Under a closed
  roof of needles the shade came out black and blue. Repair it in this order: fewer trees, so there are real gaps; a higher sun; a small warm
  share of sky light let through (`lumen_skylight_leaking`, 0.1 there); a warmer white; softer local contrast. Lifting the exposure alone
  only burned the sun patches. A walk smears the ground near the feet: almost no motion blur (0.06) kept it readable. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **Snow and sand:** they light objects from below.
- **Overcast:** soft, not dull. Contrast moves from light to the colours themselves.

## Checks that can fail

- [ ] All shadows agree with one direction.
- [ ] Share of nearly black and nearly white pixels, beside the reference photograph. Match these, not the average.
- [ ] In grey, without texture, near, middle and far are still three clear steps.
- [ ] Turn around slowly in play: no pulsing, no crawling noise.
- [ ] The finished file and the editor give the same brightness from the same spot.
