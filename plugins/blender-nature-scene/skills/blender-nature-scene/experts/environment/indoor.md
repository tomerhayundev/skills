# Sets indoors

Build what the lens sees and build it whole: a surface with a cause, a far edge that closes the frame, something
between, and a few things that belong.

| Set | Pieces | Product goes with |
| --- | --- | --- |
| Stone steps and plaster | `sets.podium("steps", travertine scan)`, plaster floor and wall in one hue, leaf shadows | skincare, scent |
| Living room, furniture | `kit.room` (chair, cushions, rug, side table, picture, curtain) on `sets.boards_floor`, wall 1 m behind, one `light.window` on the side with bars and low sun; plant and curtain cut by the frame; lens 50-60 at 1.2 m height | chairs, lamps, textiles, anything large |
| Kitchen table | `sets.table(oak scan, turn=90)`, `sets.shelf_blur(2.35)`, a cabinet, a scanned bowl with fruit | mugs, food, tools |
| Mediterranean morning | travertine counter .62 deep, rough plaster wall behind it, white jug with branches, low bowl; sun 32 deg from the side, 4400 K, leaves | oil, wine, soap, ceramics |
| Tiled bathroom or kitchen | `sets.tile_wall(y, colour=, tile=, bond=)` 25-30 cm behind, stone or oak counter, sun from the side, one vase cut by the frame | tubes, soap, pumps, coffee |
| Evening sideboard | table .46 deep, wall 60 cm behind, lamp, books, vase | audio, home |
| Loud colour | `bm.backdrop` in one strong hue, fruit in the same family, hard sun | drinks, snacks |
| Dark studio | `bm.backdrop` #26282c, wall glow | audio, tech |
| Black stone | `shade.marble(rough=.06)`, world off: the reflection seats the bottle | glass, scent, jewellery |
| White acrylic | `shade.gloss("#e9e7e4", .07)`, lit field behind | glass, pharmacy |
| Linen | `sets.cloth(over=[table], slack=.12, crumple=.10, stiff=14)` with `shade.weave(threads=1500)` | watches, jewellery, bakery |

- **Scan the surface the product stands on** ([material/surfaces](../material/surfaces.md)). In a blind test that
  change alone took the stone set from 6 to 7, level with a real photo in the same mix.
- **Rooms**: the sun through the window bars is the picture. Lay it across the seat and the rug, let it miss the wall.
  Warm wood, one pale cloth, one green, one strong small colour on the wall. In a clip let a cloud clear: the sun lamp
  rises from 4% to 100% over a second and a half while the camera pushes in 15%.
- **The table fills the bottom of the frame, or its edge sits just above it.** A dead band under a table top was named by
  blind critics twice: `sets.table(..., d=.95, front=.62)` for anything shot from 10-15 degrees up.
- **One palette.** Take the product's colour, then the set in its neighbours, and one small opposite.
- Cloth: put the table in `over` or it falls through; `slack` makes the folds.
- Boards are separate pieces with hairline gaps, a quarter millimetre out of level.
- Plaster relief is under 2 mm. More reads as wood grain or a cave.
- The background is furniture at its real distance (2-2.5 m), blurred by the lens. A blurred photo card gives itself
  away on the first move.
- Props cut by the frame edge: yes. Props lined up beside the hero: no.

## A real room round a product

What moved product films from "clean CG" to "is that a photo". A blurred 360 photo behind a table is not a room: nothing in it
moves against the product, no light bounces between the two, and the light comes from everywhere. Wide shots gave it away every
time. Build the corner the camera sees, with thickness, and let the light in through one hole.

```python
from kit import corner, finish
PL = corner.Corner(corner.boards("raw_wooden_floor_01", 2.0, "#cdb996", turn=90), wall="#cfc7b8",
                   win=(-1.15, .47, .12, 1.36), side=True, sun=(36, -99), bars=(0, 1), tiles="#d9d3c4")
PL.add(corner.towel((-.2, -.1, 0), 80, .25, .16, 5, "#d8d2c4") + corner.thing("wooden_bowl_01", (.3, .2, 0), 20, .07))
PL.expose(at, aim, lens, [product], mid=.36)     # daylight set so the exposure of the studio shots stays
finish.develop(png, **finish.ROOM)               # a room keeps its blacks and its warmth
```

- **Wall with thickness, a cut window, frame, glass, sill, worktop of separate boards.** `side=True` puts the window in the left wall:
  the light rakes across, and the wall behind the product is whole.
- **The garden photo lights only through the window.** One low sun through the same hole. No lamp in front, no fill card: the
  dark side of the room is what makes it a room. Real photos hold 1% of their pixels at a tone of 2 to 18; a set lit by a sky
  photo sat at 40 to 76.
- **Sun direction** (azimuth from straight ahead): about -80 throws the shadow's edge toward the camera, -99 to -122 lays the bars on the back wall.
  Look at a still: the bar must not lie on the food or cut the product in two.
- **Things at three depths, overlapping**, some cut by the frame: near (a towel's corner), with the product, against the wall
  (a frame that leans, a plant on the sill). Each is something this person would have used here.
- **Check every camera for what the dressing does to it.** A frame that is right in the wide shot stood in front of a close shot of
  the wall. Hide it for that shot.
- **Nothing floats.** A scanned group rests on whatever hangs lowest, often one stem, and every fruit in it hangs in the air:
  `corner.loose(id, [(x, y, z, turn), ...], h)` stands each piece on its own body. Enlarge the foot of every prop before sending;
  the owner saw it in a second.
- **Made by hand.** A judge that did not know which were renders named, in this order: spotless ware with one smooth gloss, many of one thing
  in one size at even distances (berries, tiles, crumbs), a napkin like card, a circle that is too round. Give each its accident.
- **Leaf shadows with no plant in sight** read as arranged. One set in a series may have them.
- **The product's colour stays**: meter the product in the room (`PL.expose`), after the room is switched on. Metering while the studio was
  still up gave four rooms a random exposure.
- **Boards run along the table**, and one plank picture must not show its own seams under the product.
- **The surface is the opposite of the product**: cream ware on dark stone or mid oak. Strong veins win over a quiet product.
- **Real sizes from the owner**, and food sits inside its dish (a cake about 1 cm under the rim).
- **On a render machine the scans must be there too.** Name every scan in the job, also those that were there yesterday, and fail when
  one is missing; a silent fall back to formulas looks like the skill got worse.
- **Keep the best version so far** and show both, unlabelled, to a fresh critic. Only a winner replaces it.
- A 360 photo (`light.photo_room`) is still right for reflections in glass and metal, and behind a macro where nothing but colour is seen.
