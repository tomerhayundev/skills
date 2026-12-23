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
