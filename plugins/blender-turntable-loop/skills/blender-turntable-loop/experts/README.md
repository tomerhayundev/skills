# The experts

One shot needs three or four of these, never all. Read the chooser, then only the files it names.

| The shot has | Read |
| --- | --- |
| any product | [product/build](product/build.md) (parts, print, liquid, drops) and the one lighting file for its surface |
| metal, glass or gloss that looks fake because it mirrors nothing | `light.place_photo`, in [lighting/outdoor](lighting/outdoor.md) |
| white glazed ceramic that must not look like metal | [lighting/studio](lighting/studio.md), "White glaze" |
| glass, liquid, gloss, metal, matte, a screen, in a studio | [lighting/studio](lighting/studio.md) |
| a product in a place: table, shelf, window, lamp | [lighting/place](lighting/place.md) + [environment/indoor](environment/indoor.md) |
| furniture, a room | [environment/indoor](environment/indoor.md) + [lighting/place](lighting/place.md) |
| outdoors by day: sun, sky, sand, water, stone, snow | [lighting/outdoor](lighting/outdoor.md) + [environment/outdoor](environment/outdoor.md) |
| night, street, neon, wet ground | [lighting/night](lighting/night.md) + [environment/outdoor](environment/outdoor.md) |
| a forest floor, a meadow, plants, a creature's view | [environment/nature](environment/nature.md) |
| any surface seen close: wood, stone, cloth, leather, a table | [material/surfaces](material/surfaces.md) |
| anything besides the product | [props/dressing](props/dressing.md) |
| a still | [camera/stills](camera/stills.md) |
| a clip that shows the product | [camera/showcase](camera/showcase.md) |
| a launch, a teaser, "reveal it" | [camera/reveal](camera/reveal.md) |
| a film: several shots, story, handheld | [camera/cinematic](camera/cinematic.md) |

The tools are the `kit` package beside `bm.py`: `kit.light`, `kit.cam`, `kit.sets`, `kit.props`, `kit.shade`, `kit.finish`,
`kit.parts` (moulded shells, wells, hinged lids, pads and buttons on any side, bristles, a running motor, sawn wooden shapes, wheels that roll), `kit.room` (furniture, cushions, rug, curtain, picture), `kit.textile` (towels, knitwear, real yarn), `kit.bake` (cookies), `kit.camp` (a lantern, moonlight, campfire, lit tent), `kit.reveal` (assemble, slices, daybreak, water spray, steam), `kit.cast` (plaster mould, slip pour, raw clay to glaze), `kit.shoe` (a knitted runner), `kit.kitchen` (kettle, tapered sweeps), `kit.bag` (leather satchel), `kit.snow` (a winter field), `kit.nature` (woodland floor, meadow, boulder), `kit.goods` (ring, lipstick, iced drink, steel bottle, chocolate, soap, sunglasses). Every call with its settings:
[api](api.md) (long: grep it for a word, never read it whole) before writing a helper of your own.
`scripts/examples/scenes.py` holds 51 finished scenes that use them; start from the nearest one.

```python
import sys; sys.path.insert(0, "<skill>/scripts")
import bm
from kit import shade, light, props, sets, cam, finish
bm.reset(size=(1080, 1350)); bm.gpu(); bm.cycles(256, 0.01, bounces=14); bm.colour("AgX", "Medium High Contrast")
objs = props.place(props.jar(), turn=10)          # or the client's own model: bm.import_model(...)
...set...
c = cam.hero(objs, lens=85, az=-10, el=9, fill=.46)  # 1 camera first: light is placed by what the lens sees
light.rig_gloss(c, objs)                             # 2 light
light.meter(c, objs, .30)                            # 3 exposure, measured on the product
bm.render_still(path); finish.develop(path)          # 4 the lens, the sensor, a true white
```

**The order never changes: product, set, camera, light, meter.** Moving the camera after lighting a glossy product
means lighting it again.
