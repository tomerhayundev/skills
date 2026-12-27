# Sets outdoors

| Set | Call | What sells it |
| --- | --- | --- |
| Desert, beach | `sets.ripple_sand(dent=[(x, y, r)])`, `sets.dunes()`, two broken rocks | the sand pushed up round the product |
| Water | `sets.shallow_water(rings=[(x, y, strength)])` over a pebble bed, wet rocks | rings start at what stands in it; the product's reflection. In a film the water moves: `kit.waves` |
| Rain | streaks that belong to the camera: a box of them between lens and scene, stretched with the height | drops that break on what they hit, rings in every puddle, edges that drip, wet dark ground; without them it is an overlay |
| Snow | `z = snow.field(clear=.045)`, product at `z - .008` and leaning 2 degrees, `snow.crumbs`, `snow.dusting(part)`, `snow.firs` | sun 14-18 degrees high from the side and behind, blue in the hollows, crust pushed up at the foot, a few grains on the cap; a warm-coloured product |
| Night street | `sets.street_night(wet=.9)` | `sets.road` near the lens (stones in real relief, water as a sheet), points of light and never panels |
| Your own ground | `sets.grid(name, x0, x1, y0, y1, step, height, mat)` with `sets.fbm` | one height function that everything stands on |

- Snow in a clip: `snow.fall(1, N, n=900, cam=c)`, slower than life, motion blur on, and a slow push in.
- **Everything rests on the same height function.** Get the height under the product and sink it 2-4 mm.
- Three distances: near ground at 4-8 mm steps, middle with rocks or ripples, far edge that closes and fades.
- Wet: porous things darken to a third and shine; metal, glass and plastic only shine.
- Debris in drifts, not evenly: `props.scatter(clump=.6, avoid=[(0, 0, r)])`.
