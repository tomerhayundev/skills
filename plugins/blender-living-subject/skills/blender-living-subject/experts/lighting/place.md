# Light in a place: table, kitchen, shelf, living room

One light has to explain itself: a window, a lamp, a door. Everything else is the room answering.
For a shot that shows the place itself, build the room (`kit.corner`, [indoor](../environment/indoor.md)); the lamps below are for close sets.

- **Window** `light.window(loc, target, w, h, strength, k)`: pane, glazing bars and the wall round it. Stand it to the
  side and a little behind the product (camera's 9 to 10 o'clock), 1-1.5 m away, sill at product height. From behind
  the camera it is flat.
- **Sun size**: `.55` is a clear sky, crisp edges. Indoors, through glass and curtains, `1.2-1.6` reads truer: blind
  critics called the crisp shadow of an object outside the frame a cut-out.
- **One sun only.** The wall round `light.window` blocks a separate `bm.sun`: pass `sun=(elevation, azimuth, strength)` to
  the window, or make the sky a `softbox` and keep `bm.sun`. A set wall between sun and product does the same; check
  with `bm.sun_reaches`. `bm.sun` counts azimuth as a compass (0 = +Y, 90 = +X), `light.sky` from +X toward +Y.
- **Fill is the room**, not a lamp: `bm.world_colour((.55, .62, .74), .25)`. Cool fill against a neutral window reads
  as morning. Raise it until the shadow side still has detail, and stop there.
- **Sun and leaf shadow** on a wall makes a place out of a bare set: `bm.sun(38, 262, 9)` plus
  `light.gobo_leaves(direction, target, clear=<product>)`. `clear` keeps the leaf off the label.
- **What the gloss sees:** `light.place_photo(id, turn, .3, visible=False)` puts a real place in the reflections of an
  indoor set whose window is the key.
- **Dark coated body** (kettle, speaker, flask): one narrow bright strip card on its shadow side, with a crisp edge, draws
  the roundness and lifts it off the wall. Broad soft light alone leaves a grey cone. `lived_in(smudge=.45)` at most: more
  reads as dirt. Small rivets and screws in darker, rougher steel, or the sun burns them to white dots.
- **Drink**: the card behind the glass is no wider than the glass and no taller than the liquid. A taller one blows the
  empty part white.
- **A lamp in the picture** needs both the thing (shade, bulb) and `light.practical` at the same spot, 2400-2700 K,
  against dusk outside (world (.05, .075, .13), a 9000 K card where the window would be). Two colours of light, one
  warm and near, one cool and wide, is the whole evening look.
- Meter: white product .34, cream .24-.30, dark .12. Leave the lamp itself over the top (`scene=2.5`).

| Asked for | Sun or window | Fill | Extra |
| --- | --- | --- | --- |
| Fresh, skincare, spa | sun 38 deg, 4700 K, leaves | sky blue .55 | pale stone and plaster in one hue |
| Morning, breakfast | side window 5600 K | cool .25 | f/3.5, a shelf far behind |
| Evening, cosy | practical 2600 K | dusk .05 | warm wood, books |
| Summer, drinks | hard sun 41 deg, 5000 K | sky .5 | one loud colour for floor and wall, an edge strip on the can |

**The back sliver.** A narrow softbox (about .10 x .45 m, 11-13 W, a little warmer than the window) behind and to one
side of the product, just out of frame, aimed at its foot or at the steam: wood pores glint, a rim line separates the
product from a dark wall, steam lights up. Stop down to f/9-10 so the glints are sharp where the product stands. Over
about 20 W the table washes out and steam turns to smoke.
