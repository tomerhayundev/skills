# The product itself

The client's product comes from the client's file at real size. These builders are for tests, stand-ins and props:
`props.bottle, bag, carton, dropper, tube, perfume, jar, can, pump, candle, speaker, headphones, phone, mug, watch, orange, olive, book, sprig,
rock`. Your own round thing: `props.revolve(name, profile)` (exact, crisp corners), then `props.label(...)`.

What makes any product look made and not modelled:

- **Seams.** A cap does not touch the body: .3-.5 mm of gap. Lids, collars, feet and rings are separate parts.
- **Edges** .3-2 mm, by material: glass and soap wide, sheet metal narrow.
- **Print is an object.** `props.text(...)`: a film of ink with its own gloss that sits proud of the surface.
  `wrap_r` bends it round a cylinder. Small second line under the name; real labels always have one.
- **Glass** has a thick base (9-12 mm), walls of 3-5 mm, and liquid that stops below the shoulder. A dip tube bends
  gently to a back corner and is made of glass close to the liquid's index (1.375), or it draws a crack across the name.
- **Woven and knitted** covers need a stitch you can count at the final size, and a sheen.
- **Metal** has a direction: brushed along, or spun round (`shade.metal(brushed='X')`, `spun=True`). It throws light across its lines: a spun lid or shade shows a ray through its middle that turns as you walk round it, a brushed plate a streak across the brushing. A dark wedge that stays on one side is a fault of the shape, not of the light.
- **Cold**: `props.drops(body, 2600)` gives many small, few large, kept apart, with tracks where some ran. On a printed
  can keep the print's metallic value near .14: at .35 the pale parts mirrored the set and the can read as glass.
- **One body** for cast, thrown and moulded things: `props.fuse([body, handle])`.
- **The name faces the lens.** Give `props.place(turn=)` the same angle as the camera's `az`, then add up to 15 degrees.
- **Fingerprints and dust** at a level you only see when looking for them.
- Check it alone first, on a grey sweep, before it meets a set.

## Per product: what a real one has

A cold viewer names the missing part before the bad light. Check the object against its line before lighting it.

| Product | Must be there | Betrays it |
| --- | --- | --- |
| Bottle, oil or wine | thick base, moulded lip ring, liquid ending in the neck, cork with pits, paper label with an edge | glass too clear for its colour; label printed all the way round |
| Candle | wax 5-10 mm under the rim, a wet pool, a bent black wick, the flame's foot ON the wick tip, warm light on the inner wall | flat wax disc; flame that floats; camera too low to see the pool (el about 24) |
| Can | lid with a tab, necked shoulder, seam, print with a metal glint | clean ring for a lid; the same colour from edge to edge |
| Watch | strap holes and the tongue through one, keeper, edge paint, hands above the dial with shadows | strap as a flat cut-out |
| Headphones | seam ring, puckered cushions, yoke pivots, resting on a contact point (`place(rest=True)`) | cushions as smooth tori |
| Pump bottle | neck collar, nozzle hole, tube, a fill line | head and body as one shape |
| Folding carton | board thickness at the lid, a slit on three sides, walls that bow a hair, small print on the side | a cube with a picture on it |
| Dropper | thick foot, liquid under the shoulder, a pipette seen through the glass, ribbed collar, matte rubber | an empty or solid-coloured bottle |
| Squeeze tube | round at the cap, flat at the ribbed crimp, soft thumb dents | a cone; perfectly smooth walls |
| Bag or pouch | film that a simulation inflated, side folds, crimped seal, a valve for coffee, print that bends with the wrinkles | a smooth pillow; print floating flat; wrinkles only in the bump |
| Ring, jewellery | `goods.ring(metal, stone)`; `goods.brilliant(R)` alone; f/16, a warm and a cool card, plain stone under it | a round blob for a diamond (it needs flat facets); dust and grit at this size; the whole ring sharp and the ground too |
| Lipstick, balm, stick | `goods.lipstick(shade)` | one gloss for wax, lacquer and metal; exposure by the pale backdrop, so the colour washes out: meter on the product at .10 |
| Drink with ice | `goods.tumbler(drink, ice=5)`; a card behind the glass, `only=` the drink | a dark drink with nothing behind it; amber that turns pink (the tint needs green) |
| Steel drinking bottle | `goods.flask(colour, brand, logo=)`: bare steel at the neck, ribbed cap, loop on bosses; `goods.mark(outlines, r, z, ink)` bends any flat logo round a cylinder | the coat running up to the cap; a pale lit colour (meter the body at .11) |
| Chocolate, moulded food | `goods.chocolate(snap=2)`: a rough paler break, crumbs, opened foil (foil = hundreds of small flat facets, never a few big folds); meter at .035, one window from behind | a straight break; a shine like plastic; evenly bright |
| Pouches | `props.bag(kind="pouch", w=.134, h=.205, d=.074)`: welded sides, oval foot, zip, tear notches; `image=` takes the client's front art | a pillow with straight sides; a deep fold through the name: try another `seed` |
| Wooden toys, stands, brackets, board shapes | `parts.sawn` for every block with a side profile, `props.revolve` for wheels and pegs, `parts.roll` to drive it; grain along the length, end grain on the ends, burnt or stamped name | identical wheels: turn each one, a hair of tilt and an uneven gap at the axle |
| Brushes, small powered devices | body: `props.loft` of rings or `kitchen.sweep` with a changing radius; grip, key and lamps: `parts.pad(body, ..., out=(0, -1, 0))`; bristles: `parts.tufts` | bristles as solid rods or cones; buttons painted on; a charger with no cord; a spare part floating (`props.place(..., rest=True)`) |
| Powder, blush, compact | `goods.compact(powder, case, open=100)`; a lid near 100 degrees shows the powder in its mirror | a mirror full of empty sky; a cake with no brush mark; nothing on the rim |
| Leather goods | `bag.satchel(colour, brand)`; `textile.stitches(path, normals, mat)` sews any edge; `shade.leather` opens its grain towards the belly | stitches drawn as a dashed line; raw panel edges without paint; one even pebble pattern |
| Kettles, small appliances | `kitchen.kettle(colour, brand)`; `kitchen.smooth_path` + `kitchen.sweep` for any spout, strap or handle whose width changes | one tube of constant width; no weld, rivets or cord; a base with nothing on it |
| Shoes | `shoe.runner(knit, accent, brand)`: stitches laid on a foot-shaped surface, foam sole, tied laces. A client's own shoe comes from their file | an upper with a knit picture on it; a round toe; one flat white sole |
| Cookies, baked goods | `bake.cookies(n)`; other bakes: copy its order: height field, crust splits, chunks with the dough risen round them, browning from the shape | smooth lumps (clay); splits everywhere like a dry lake; one flat brown |
| Towels, terry | `textile.towels(colours, brand)` | a bump map for the loops; ruled folds; no woven border |
| Knitwear, throws | `textile.knits(colours, brand, gauge=)` | one smooth tube per stitch (twist plies); no stray fibres; hard folds |
| Furniture | `room.lounge_chair`, or your own from `room.beam` (one member per call, grain along each) and `room.cushion` | one block for a frame; grain across a leg; cushions without a sag, a seam and creases |
| Glasses | `goods.sunglasses(frame, tint=, square=)`: hard sun from the side, so lens and frame throw their shape on the table; one window card for the lens | a lens that mirrors nothing; a frame of one flat colour |
| Lying cap, open lid, any hollow part | give it a real inside (wall, liner, set back from the mouth) and turn the mouth to the lens | a solid plug; its mirror image crossing the brand name (move the part, look at the letters 1:1) |
| Soap | `goods.soap(colour, specks=)`, stacked with other seeds and turns, one with `band` | sharp edges, square stack, one even colour |
| Earbuds, any case that opens | `parts.earbuds(brand)`; for others the same steps: `parts.shell` + `dome`, `parts.cut` the wells with a slightly swollen copy of what sits in them, `inlay` vents, `hinge` + `swing` the lid, `light_up` the light | wells that do not fit the part; a lid with no thickness; print floating off the liner |
| Phone or tablet | flat glass (flat normals), a lit lock screen, a dark lens in the cutout, buttons that stand out, port, speaker holes and screws in the bottom edge, antenna breaks, a window reflected across the glass; lying on a used table beats standing in a void | curved reflections on the glass; an evenly glowing picture with a frame |
| Mug | handle that melts into the wall (`fuse`), foot ring without glaze, liquid that climbs the wall | handle stuck on; dead flat drink |

**Soft packs**: `props.bag(film, brand, lines=, image=, label=, foil=)`. The first run simulates (under a minute) and
caches; a new `seed` or `pressure` (6 soft, 12 tight) is a new bag. Turn its front toward the window: raking light on
the folds is what sells it. Exposure on dark or saturated film: about .10. Beans beside it: `props.beans(n, area)`.

Tools: `fuse(parts)` melts parts into one skin, `pucker(ob)` gathers cloth at a seam, `ceramic(thrown=.7)` gives
throwing rings, `props.model(id, height)` brings a scanned prop at real height, `label(image=)` and `stick(prints,
body)` lay print. A print that vanishes is inside the paper: start it outside the sheet.
