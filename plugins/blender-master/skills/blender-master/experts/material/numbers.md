# Materials in numbers

Starting values with a source (the published material guides of two open renderers). They catch a mistake; they do not make a surface real: that is done by sameness broken up, see [surfaces](surfaces.md). A value outside its row is a question, not a fault.

**Colour**: the numbers here are sRGB, 0 to 1. Sockets take linear: send them through `bm.srgb`. Nothing in the world is black or white: a non-metal lies between .12 and .94, most between .2 and .9. A metal lies above .67 and has no colour of its own besides its reflection. Metallic is 0 or 1; between them only where dirt or rust lies over metal.

| Non-metal | Colour | | Metal | Colour |
|---|---|---|---|---|
| coal | .19 .19 .19 | | silver | .97 .96 .91 |
| rubber | .21 .21 .21 | | aluminium | .91 .92 .92 |
| mud | .33 .24 .19 | | platinum | .83 .81 .78 |
| wood (one kind) | .53 .36 .24 | | iron | .77 .78 .78 |
| green plants | .48 .51 .31 | | titanium | .76 .73 .69 |
| brick | .58 .49 .46 | | gold | 1.0 .85 .57 |
| sand | .69 .66 .52 | | brass | .98 .90 .59 |
| concrete, clean | .75 .75 .73 | | copper | .97 .74 .62 |

Sources differ on the coloured metals by up to a tenth: hold gold, brass and copper against a photograph in the same light.

**IOR** (how strongly it mirrors, and how it bends light): water 1.33, eye 1.38, skin 1.4, most things 1.5, plastic and glass 1.5 to 1.58, hair 1.55, cloth 1.5 to 1.6, teeth 1.63, gems 1.6 to 2.3. Between 1.45 and 1.52 a glass cannot be told apart by eye; do not spend time there.

**Coloured glass, drinks, oil**: say how deep it is where you know its colour. Absorption for each channel = -ln(colour) / depth in metres. Then a thin rim is pale and the full bottle dark by itself; one flat tint for both is the mark of a fake. `shade.depth_colour(depth, colour)` does the sum for `shade.liquid`.
**Thick sweet things** (honey, syrup, caramel, jam) are this and little else: IOR near 1.49, a very smooth skin with one long hard highlight, colour that runs from pale at the thread to dark in the pool, a few small bubbles, light caught bright on the far side of the pool. Milky ones (caramel with cream, chocolate, yoghurt) let light in a little and give it back: scatter, no clear view through.
Whatever they lie on answers: they bulge at the edge (a rounded front, never a wedge), hang over a rim and wait before they fall, sink into what is porous and leave it darker and duller round the pool. Amber honey at 1 cm about .80 .38 .04, caramel .55 .17 .02: read off by eye, so hold them against a photograph.

**Hair, linear colour**: black .0008, dark brown .053 .033 .018, brown .145 .074 .051, dark red .358 .087 .070, light blond .500 .392 .251, platinum .829 .641 .419. Two highlights: a pale one nearer the root and a coloured one nearer the tip. These were tuned in another renderer: check on a lock in your own light.

**Daylight**: noon sun about 105,000 lux and the sky 25,000; ten in the morning 100,000 and 20,000; half past five 81,000 and 9,000; full moon 1. A household bulb gives 800 lumen. So a lamp next to a sunlit window is nearly off, and at night it is everything. Colour of light: sunrise and sunset 2000 to 3000 K, noon 5000 to 5400, overcast 6000 to 7500, open shade 7000 to 8000.
