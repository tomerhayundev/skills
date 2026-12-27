# Nature: forest floor, plants, a creature's view

Learned on a six-second forest shot built only from code. The tool is `kit/nature.py`:

```python
from kit import nature
n = nature.wood(clear=.032, sun_el=30, sun_az=128)      # clear = the product's foot radius + 1 cm; sun from the side
o = nature.stand(product, n, turn=-8)                    # rests on the litter, leaves pressed flat under it
nature.sun(n, 9, 4700, sky=1.5)                          # the gap in the trees was left for this sun
c = cam.hero(o, 85, -4, 11, .46, 5.6, at=(.5, .47)); light.meter(c, o, .30, 1.7, scene=2.2)
```

| Wish | Settings |
|---|---|
| golden autumn | defaults, el 8-12, f/4-5.6 |
| after rain, misty | `palette=nature.LATE, wet=.6, haze=.03`, sun 4800 K |
| open and quiet | `log=False, moss=.3, leaves=800` |
| on a stone, in the open | `r, z = nature.boulder((.27, .21, .12), seed)`, sink it 3-4 cm, `props.place(product, (0, 0, z - sink))`, `clear` = half the stone |
| grass and wild flowers | `nature.meadow(...)`, same `stand` and `sun` |

**Light the product with the sun, from the side and a little in front (az 120-130 or -126).** With the sun behind, the leaves glow but the
label faces away from it and any fill card turns it into an evenly lit sticker: cold critics gave those 4-5. Raking
sun shapes the label, throws one shadow and needs no card. At az 90-110 the edge of the shade falls down the middle
of a round label and reads as a ridge in the paper: turn the sun until it falls a quarter in from one side. `stand` presses the foot in and tips it 2 degrees.
Run `shade.lived_in` on the product first. A card, if you must: it reflects as a white box in glass out here: aim it at the label only (`only=[label]`). Building takes about
15 s, the first look another 15; then 20-35 s a picture at full size.

**In a clip call `nature.wind(1)`** after building: gusts cross the grass and flowers. With only the camera moving the
place looks frozen.

**A product needs something hard to stand on.** The same tube scored 4 standing in grass and 6 on stone: give it a
boulder, a log, a slab or a hand-sized clearing.

1. **Decide the eye first.** At 4 cm from the ground a moss cushion is a hill. The viewer's distance decides what must
   be real geometry (anything nearer than about 40 of its own sizes) and what can be a texture.
2. **One height map.** Soil, roots, moss, leaves and props all read the same ground. Things settle by physics or by the
   map, never by eye.
3. **Cover in several sizes**, in this order: soil crumbs, needles and twigs, moss, small plants, leaves, one or two big
   things. Every gap shows the next size down.
4. **Nothing alike**: 6-12 different leaf shapes, each instance with its own curl, colour, age and dirt.
5. **Low sun from behind, through thin things.** Leaves and moss glow; that is the picture. Specular stays low (.2):
   white ferns and grey soil come from too much of it.
6. **Close the far edge** with trunks, ferns and haze. Never a horizon line.
7. **One event with weight**: something falls, bounces, stops, and the neighbours answer (leaves jump, dust).
   Simulate many drops and pick the best one. A nut only stays in a real hollow.
8. Thin tubes (stems): choose the side axis least parallel to the stem, or they come out as beads.

## Cover lies where something left it

One scatter with noise reads as a carpet. Ask of every thing on the ground what brought it there, and place it by that: leaves in hollows, against stones and on the side away from the wind; stones rolled and round by the water, sharp under a cut bank;
two or three lines of drift where high water stood; a worn way that is lower, harder and bare, with crumbs pushed to its edges. Size and material change by zone: wet is about half as light and much smoother than dry.
Large surfaces (a field, a river, a road) vary at tens of metres too: gusts, damp, wear. Blur a far view until only big spots remain; if none remain, that scale is missing.
Trees, roots, stacked wood, cables: `proof.held` finds the twig that hangs on nothing. Density and mesh follow the closest the lens ever comes (`proof.detail`): fine round the way, coarse beyond.

## Shape is what a cause left: trees, roots, hills

A tree drawn by a rule of halves, and hills made of noise, look made: nothing in them had a reason. Grow the shape from its cause, then only choose the cause.

**What branches** (tree, shrub, ivy, root, coral, vessels, a crack, a river seen from above) competes for room. Scatter points where there is room (light, damp, wall), let every tip go to the ones nearest to it, take away what is reached. `kit.grow` does it; you give the outline:
```python
from kit import grow
T = grow.Tree(grow.crown([(0, .5), (.3, 4), (.7, 3.6), (1, .8)], 2, 9, lean=(.9, 0), gaps=8), trunk=2.)   # outline from a photograph: share of the height, radius
v, f = T.skin(); at, along, up = T.leaves(per=15); P = T.sway(4, 24, wind=5)                           # skin(P=P[i]) for frame i
```
- **Outline first.** Kinds are told apart by it from far off: how high the first limb, how wide, where the widest place is, one trunk to the top (`leader`) or many limbs. Lay the grey picture over the photograph before any bark.
- **Thickness is load.** A limb is as thick as all it carries together (`carry`). The same thickness everywhere, or a limb thinner than its twigs, is the first thing that looks wrong.
- **Nothing is even.** A tree in the open leans from the wind and has holes where a limb broke; in a wood it is bare below and all its leaves are on top. The inside of an old crown has no leaves.
- **Leaves are many more than you think**: a crown lets only spots of sky through. Count the share of sky inside the outline on the photograph and match it. Each leaf its own size, bend and colour, and light passes through it. A crown that is hollow or evenly speckled with sky was named first by every cold critic; so was a trunk that stands in the grass like a post (roots that spread, thin short grass under it, its long shadow).
- **Wind goes by thickness**: leaves flutter, twigs shiver, limbs swing slowly, the trunk hardly moves, and a gust crosses the crown from one side to the other.

**What lies under rain** (hills, a slope, a dry bed) is carved: water takes the lowest way, ways meet, and much water cuts deep. So each valley leads to a larger one and nothing ends in a pit. `h, flow, soil = land.eroded(land.hills(256, 900, 160), 900)`: green and trees where `soil` lies, bare stone where it does not, wet and dark along `flow`.
- Something of known size on every hill (trees, a wall, a road), smaller and paler with distance. A bare hill has no size.
- The ground goes on to the skyline: a plain under it, or farther hills behind each other, with tufts and scrub on them: a bare smooth sheet behind a detailed foreground is seen before anything else. The sky of a physical world is black below the horizon, and a camera sees only as far as its `clip_end` (often one kilometre): raise it.
- Look from above once: `flow` drawn as a map must be a net of streams that join. Straight parallel gullies are the grid of your own computation, not water.

`scripts/examples/lone_tree.py` is both together, with no assets. When a scanned tree or a photographed place of the right kind is at hand, close to the lens it is better: grow what must have a given shape, must move, or must be many and all different.
