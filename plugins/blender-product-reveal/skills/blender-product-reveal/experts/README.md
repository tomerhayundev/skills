# The experts

Experts are grouped by field; a field with branches has its own chooser. One shot needs three or four files, never all.
**Something no file covers? [The method](method.md)** is how any new subject is taken on; the files are shortcuts through it, not a fence.

| Field | It answers | Branches |
| --- | --- | --- |
| [style](style.md) | which world it belongs to: photo, anime, clay, graphic | read it first whenever the ask is not a photo |
| [motion](motion/README.md) | how does it move, and is that believed | machine, travel, passive; living things act in character |
| [character](character/README.md) | who is it, how is it built, how does it live and move | anatomy, face, mouth, eyes, skin, hair, hands, acting |
| material | what is it made of, and why does it look so | [surfaces](material/surfaces.md) for all, [ceramic](material/ceramic.md) |
| product | what a real one has | [build](product/build.md) |
| lighting | what the lens sees reflected and shaded | studio, place, outdoor, night, lamp |
| environment | where it stands | indoor, outdoor, nature |
| props | what lies about | dressing |
| camera | what is told, from where, for how long | stills, showcase, reveal, cinematic, ideas, asks, edit |

By what the shot has:

| The shot has | Read |
| --- | --- |
| any product | [product/build](product/build.md) (parts, print, liquid, drops) and the one lighting file for its surface |
| metal, glass or gloss that looks fake because it mirrors nothing | `light.place_photo`, in [lighting/outdoor](lighting/outdoor.md) |
| anything that moves by itself, is thrown, falls or hangs | [motion](motion/README.md) first |
| anything alive, or a hand | [character](character/README.md) |
| anything made of clay, glazed or raw | [material/ceramic](material/ceramic.md) |
| white glazed ceramic that must not look like metal | [lighting/studio](lighting/studio.md), "White glaze" |
| glass, liquid, gloss, metal, matte, a screen, in a studio | [lighting/studio](lighting/studio.md) |
| a product in a place: table, shelf, window, lamp | [lighting/place](lighting/place.md) + [environment/indoor](environment/indoor.md) |
| a wide shot of a product in a real room: window, worktop, wall | [environment/indoor](environment/indoor.md), "A real room round a product" (`kit.corner`) |
| furniture, a room | [environment/indoor](environment/indoor.md) + [lighting/place](lighting/place.md) |
| a lamp, a lantern, a candle holder that is itself for sale | [lighting/lamp](lighting/lamp.md) |
| outdoors by day: sun, sky, sand, water, stone, snow | [lighting/outdoor](lighting/outdoor.md) + [environment/outdoor](environment/outdoor.md) |
| night, street, neon, wet ground | [lighting/night](lighting/night.md) + [environment/outdoor](environment/outdoor.md) |
| a forest floor, a meadow, plants, a creature's view | [environment/nature](environment/nature.md) |
| any surface seen close: wood, stone, cloth, leather, a table | [material/surfaces](material/surfaces.md) |
| anything besides the product | [props/dressing](props/dressing.md) |
| a still | [camera/stills](camera/stills.md) |
| a clip that shows the product | [camera/showcase](camera/showcase.md) |
| a launch, a teaser, "reveal it" | [camera/reveal](camera/reveal.md) |
| a film: several shots, story, handheld | [camera/cinematic](camera/cinematic.md) |
| a film with no idea yet, or the idea is only "show the product" | [camera/ideas](camera/ideas.md) first |
| several products in one film, a walk through a room, a joke, "like the big brands" | [camera/asks](camera/asks.md) |
| shot lengths, music, cuts, special lenses, the grade of a film | [camera/edit](camera/edit.md) |

The tools are the `kit` package beside `bm.py`: `kit.light`, `kit.cam`, `kit.sets`, `kit.props`, `kit.shade`, `kit.finish`,
`kit.move` (how anything moves: wants, weight, followers, steps, chains, and the audit), `kit.grey` (see it in grey in seconds), `kit.proof` (checks that can fail: against a reference tile by tile and material by material, what hangs on nothing, what is in the way, what is too coarse), `kit.act` (bodies that act: timing, reach, grips on any shape, pressed flesh, soft hanging things), `kit.parts` (moulded shells, wells, hinged lids, pads and buttons on any side, bristles, a running motor, sawn wooden shapes, wheels that roll), `kit.room` (furniture, cushions, rug, curtain, picture), `kit.corner` (a room corner that is there: wall, window, sill, worktop, towels, crumbs, one sun through the window), `kit.textile` (towels, knitwear, real yarn), `kit.bake` (cookies), `kit.camp` (a lantern, moonlight, campfire, lit tent), `kit.reveal` (assemble, slices, daybreak, water spray, steam), `kit.cast` (plaster mould, slip pour, raw clay to glaze), `kit.shoe` (a knitted runner), `kit.kitchen` (kettle, tapered sweeps), `kit.bag` (leather satchel), `kit.snow` (a winter field), `kit.nature` (woodland floor, meadow, boulder), `kit.goods` (ring, lipstick, iced drink, steel bottle, chocolate, soap, sunglasses). Every call with its settings:
[api](api.md) (long: grep it for a word, never read it whole) before writing a helper of your own.
`scripts/examples/scenes.py` holds 51 finished scenes that use them: borrow how a thing is built from the nearest one, not its look.
`scripts/examples/four_legs.py` and `two_legs.py` are the same for movement: a whole body that travels, turns, brakes and sits, in grey, with its checks. Anything on legs starts from the nearer one, anything taken in a hand from `one_hand.py`, anything with motors and cylinders from `machine.py`, anything that flies from `wings.py`, anybody who rides or drives from `rider.py`, a trunk or tentacle from `no_bones.py`, a thing without a face that acts or hops from `thing_acts.py`. From a finished movement to a body with a coat in a real place: `body_on.py`, then `dressed.py` ([dressing](motion/dressing.md)).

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
