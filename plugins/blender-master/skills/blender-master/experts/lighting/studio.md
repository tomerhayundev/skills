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

## White glaze: ceramic, not metal

A white glazed piece on a dark set turns into brushed metal the moment the reflection does the lighting. What the eye reads:

| Reads as metal | Reads as ceramic |
| --- | --- |
| grey or dark body, one wide soft gleam | white lit body, one narrow line of light with hard edges |
| the gleam runs off both ends | the end of the line is seen on the piece |

- `light.rig_white_glaze(objs)` splits the two jobs: a softbox that lights the body and is not mirrored, and a thin card
  that only the glaze mirrors. Move the card with `light.streak(card, eye, aim, s)`; s from -.13 to .13 carries the line across.
- `shade.porcelain`: only the coat mirrors, over a pale body. A round form squeezes the line: widen the card 4-6 times.
- **Meter with the streak dimmed to 0**, mid .62, high .95. Metered with it on, its clipping drags the body to grey.
- Cool the fill (7600 K) and keep the rims neutral, or the shaded sides go brown.
- Ask a cold viewer "what is it made of?" before the long render.

## Glass and liquid, the traps

- Liquid overlaps the glass wall by .15 mm. A gap shows as a silver skin.
- Split the liquid's normals at the surface (`bm.smooth(liquid, 35)`). Smooth normals turn its upper half black; this
  looks like a lighting problem and is not.
- To light a liquid through, a small card stands BEHIND the bottle, off camera (`glow`). Front light never does it.
  Coloured glass: `softbox("Through", ..., .10, .20, 3, only=[glass, liquid])`, meter on the label, and raise it by
  thirds: past a point AgX turns green to white. It must fade at its edges (`edge=1`) and light one side only.
- 14 transmission bounces. Fewer gives black patches where walls overlap.
- Print sits on the outside: dark ink for bright field, foil or pale ink for dark field.

## Two colours

`a, b = light.pair("evening")`, then `softbox(..., k=a)` for the key and `softbox(..., k=b)` for the rim: `k` takes a colour as well as
kelvin. Tested on a matte jar: `evening` (warm key, cool rim) keeps a cream product cream; `neon` turns it pink, so it is for a mood shot,
never for the picture a buyer matches the colour with.

## Bars of sun

`light.blinds(direction, target, n=9, slat=.055, pitch=.19, tilt=8, away=3)` in front of `bm.sun(30, 236)`: soft bars over a matte product and a
wall. Few wide bars look like a window; many thin ones look like stripes. A side wall in the sun's way gets `visible_shadow = False`.
