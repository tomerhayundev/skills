# The kit
Plain modules, no build step of their own. Needs `three` 0.188 or a version you have checked. Copy the folder, import from `index.js`. Tested by `tests/` in a real browser, on WebGPU and WebGL2.

**Licence: MIT** (`LICENSE` in this folder): copy it into your project, change it, ship it, also commercially; keep the notice with the source. The rest of the skill is CC BY-ND 4.0.

| Module | Gives |
|---|---|
| `stage.js` | `createStage(host, build, options)`: renderer, sizes, tiers, loop, calm, seek, first picture without a freeze, `dispose`; `release(root)` |
| `quality.js` | `TIERS`, `guessTier`, `Governor` |
| `light.js` | `SKIES`, `sky(stage, { kind, azimuth, world, radius })`, `studio(stage, { cards, key, room, floor })` |
| `finish.js` | `finish(stage, { glow, contact, contrast, saturate, shadows, lights, vignette, grain, after })`, live values in `.u`. Without options it adds no look of its own |
| `camera.js` | `Spring`, `Shake`, `Orbit`, `Track` (shots on a line), `shift` (room for words) |
| `material.js` | `grain`, `relief`, `blocks`, `bend` |
| `inset.js` | `inset(stage, { rect, fov })`: a second small picture of the scene inside the first, for a tiny moment while the whole stays in view. Pass `.after` to `finish`, call `.draw()` before it, fade with `.open` |
| `clear.js` | `clear({ bodies, around, box })`: clear things inside one another (glass, drink, ice, gem) with solid things in them, traced and bent at every border; `form` (ball, block, cup, disc, rod, hollow), `IOR`, `ice` (cubes with a clear shell, cloudy heart, bubbles, a crack), `lit` (light for solids inside), `sweat` (cold wet glass), `backdrop(around)` paints the surroundings from the same function the glass sees; `fine(on)` for `settle` |
| `geo.js` | `Builder`: box, lathe, `turned` (round with small bevels), tube, all in one mesh; `packed()` reads it in a shader |
| `sdf.js` | bodies from smooth shapes: `ball egg limb` (round), `slab` (with planes), `cut`, `past` (a flat end), `melt`, `skin`, `weigh` |
| `rig.js` | `Rig` (turn, reach, point, join, solveFace), `mixPose`, `Chain` for cloth and tails |
| `facerig.js` | `Face(marks, hinge)`: the rig of a head. `solve(handles)` gives every mark; `jaw`, `to` |
| `bare.js` | `bare(rig)`: the rig drawn as bones, face included; `look(rig, contacts, PERSON)`: one frame for the check; `centre(rig)`: the middle of the mass; `audit(frames, fps, limits)`: PASS or what to mend, and when |
| `head.js` | `Skull`: a head from measured curves, `point normal clear shape`, `profile` says what the side view lacks (`nose` is a table of its own, without it there is none); `Hair`: `cap`, `lock` (stands), `lay` (combed flat), `build`; `earFolds`: the rim and ridge inside an ear; `curve` |
| `visage.js` | `Visage(skull, face, { mouth, eye, nose, ... })`: a face with a real mouth and real eye openings, driven by the marks of `Face`. `lines` are extra lines that move with the skin (age, scars); thickness, `wing`, `teeth`, `depth`, `folds` belong to the character. Put `.skin` in a mesh, add `.group` to the head, call `.update(marks, handles)` on every frame, and `.faults(rows, [neck])` before showing it. `.aside(handles)` measures an open mouth from the side; `turn` (from `.facing(camera, head)`) keeps the far eye whole |
| `graft.js` | parts of a finished rigged file on your own rig: `Donor.load(url)`, `.list()`, `.take({ root, part, to, bend, morphs, extra, keep })`, `graft(part, bone, at)`; `outlines` (its head as tables for `Skull`, so coded hair sits on it), `rims` (open edges, for a lip line), `thicker` (painted lashes and brows that hold at a distance), `fingers` (its finger bones in plain degrees) |
| `hand.js` | `handShape(GRIPS.fist, side)`: a human hand from joint angles, `{ ...GRIPS.fist, thick, long }` for another person's; `handLines(grip, side)` its creases, knuckles and nails; `handInk` the lines between the fingers |
| `cloth.js` | `hem` (the edge of a sleeve, a boot), `ribbon` (scarf ends, belts, flags) |
| `sheet.js` | `sheet(host, { rows, yaw })`: one part, large, from every side in every state; the page for the character gate. Each thing with its middle at its origin; `tall` is the height of a row with hair and hat |
| `toon.js` | `ToonMaterial({ color, shade, lit, lamp })`, `outline(mesh, { width, color, back })` (`back` in metres: folds shallower than that get no line, 0.012 for a head), `ink`, `faceLight` for drawn faces |
| `fx.js` | `Fx.emit`: glow, puff, spark, ring, star; any second can be drawn again; `floor` keeps puffs from being cut by the ground |
| `water.js` | `heights` (land and rocks as a map from above), `Shallows` (water on a grid that breaks, runs up, drains, carries foam; `update run reset poke wet`), `waterSheet` (its look; `far` for the open sea outside), `sprayOf` (drops), `rippleSheet`. Cannot curl over or fall. How and when: `experts/water.md` |
| `scatter.js` | `Scatter`: many copies in squares with levels |
| `field.js` | `Field`: the world from above: sky shade, lamp light, collisions, map |
| `input.js` | `Input`: keys, mouse, touch, pads as wishes. A finger steers (`x`, `y`) unless you say `{ stick: false }`: needed with `Orbit`, or a phone cannot turn the scene while the mouse can |
| `sound.js` | `Sound.air`, `Sound.thump`, mute |
| `meter.js` | the numbers |
| `rand.js` | `rng(seed)`, noise, `damp`, `smooth`, `remap` |

**No number in here is a taste to keep.** Defaults are neutral where that is possible. Where something has to be chosen for you (the violet of `ink.shade`, the hour of `sky`, the slow drift of `Orbit`, the slim young head in `Visage` and `Skull`, the angle of the key in `studio`) it is only a start: set it for your subject.

What `build(stage)` returns: `update(t, dt)`, and if wanted `render`, `compile`, `reset` (needed when state is kept between frames), `settle(on)` (when `update` returns `false` nothing has changed: `settle(true)` is called, one last fine picture is drawn and the card sleeps until `update` returns something else), `simplify`, `dispose`, `interactive` (true: in calm mode the loop goes on and the scene calms itself; otherwise calm mode draws only when something changed).

`new Input(stage).on.tap = ({ x, y }) => ...` gives a tap in -1 to 1, ready for a ray. It is a tap only if it was short and did not travel, so a scroll that begins on the scene never counts as one.

In the address, for looking and testing: `?t=3.2` (that second, still), `?tier=low`, `?webgl`, `?calm`, `?meter`, `?ratio=0.5`, `?pass=clay|normal|ao|plain`.

Options worth knowing: `touch: 'pan-y'` inside a scrolling page, `tiers: { high: { traa: false, samples: 4 } }` to change a tier, `toneMapping`, `exposure`, `label`.

Tests: serve a page that imports `tests/page.js` with `@kit` pointing here, then `node tests/run.mjs <its address>`.
