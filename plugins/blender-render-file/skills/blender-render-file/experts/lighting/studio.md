# Light in the studio, by surface

Ask what the surface does with light, not what the product is. A perfume, a jug and a lens are one job: clear glass.

| Surface | What the lens really sees | Rig | Meter `mid` |
| --- | --- | --- | --- |
| Gloss: lacquer, screens, glazed, painted | the lamp's shape, mirrored | `rig_gloss` | .16 |
| Clear glass and liquid, dark mood | its edges, drawn by light from the sides and behind | `rig_glass_dark(glow=.9)` | .12 |
| Clear glass and liquid, clean and fresh | its edges, drawn dark against a lit field | `rig_glass_bright` | .42 |
| Metal: polished, brushed, chrome | the whole room | `rig_metal` | .16 |
| Matte: ceramic, paper, cloth, food, soft plastic | its own shadow side | `rig_matte` | .24-.34 |
| Black on black | only its rims | two narrow strips behind, a wall glow, a fill at 1/20 | .05 |

## Rules that made the difference in tests

- **A lamp is a gradient.** `light.softbox(edge=.5)`. A flat bright rectangle in a reflection is the first thing a
  critic calls CG. For lacquer and chrome use `grad="x"`: full on one side, nothing on the other.
- **Place by reflection.** `light.highlight(cam, objs, u, v, w, h, dist)` puts a softbox exactly where the spot
  (u, v) of the product mirrors it. Use it whenever "a nice line of light here" is the wish.
- **Rims must not spill.** A strong strip behind a product also burns the floor. Pass `only=objs`.
- **Black needs a pale wall behind one side.** Black product, black set: separate it with a dim card on the wall.
- **Meter, then judge.** `light.meter(cam, objs, mid)` reads the product through a thumbnail. `high` protects a white
  product, `scene` protects the surroundings. Never raise exposure to rescue a dark product in front of lamps: light
  the product.
- **A watch glass or a screen hides its content** when a lamp stands in its mirror direction. Coated glass: IOR 1.22 in
  the shader, and one broad dim card, not a bright one.

## Glass and liquid, the traps

- Liquid overlaps the glass wall by .15 mm. A gap shows as a silver skin.
- Split the liquid's normals at the surface (`bm.smooth(liquid, 35)`). Smooth normals turn its upper half black; this
  looks like a lighting problem and is not.
- To light a liquid through, a small card stands BEHIND the bottle, off camera (`glow`). Front light never does it.
  Coloured glass: `softbox("Through", ..., .10, .20, 3, only=[glass, liquid])`, meter on the label, and raise it by
  thirds: past a point AgX turns green to white. It must fade at its edges (`edge=1`) and light one side only.
- 14 transmission bounces. Fewer gives black patches where walls overlap.
- Print sits on the outside: dark ink for bright field, foil or pale ink for dark field.
