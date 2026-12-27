# Hand-off to AI models, and 3D files for other tools

The rule under everything here: **the render owns shape, camera and timing; the model adds material and light.**
A model never keeps shape on its own: measure that it did.

## Route 1: grey-box previs (cheap, for camera, timing and positions)

Text-only video models drift: the camera wanders, people swap seats between cuts, subjects change size. A grey-box
blocking fixes structure for almost no render time:

1. Primitives at real size: a cylinder for a can, cubes for ice, spheres for fruit, boxes for people, a room.
   Each actor or product a distinct flat colour (`cmap = bm.blockout({can: "blue", lemon: "yellow"})`, returned
   as one line per colour). Leave liquids, fizz, bubbles, spray, smoke and faces out of the blockout: describe them
   in the prompt at their times. Ninety pink spheres for fizz read as balls, not bubbles.
   Size the set for the action and keep it bare: a chase needs room to run (a first set built from a location
   picture came out too small for one and was scaled up by half), and bushes, clutter and texture come from the
   model. Model only what the camera passes and the actors touch: floor, walls, doors, the props they use.
2. Cameras on paths per the shot list (motion.md), one camera per shot, cut with
   `bm.cuts([(cam1, 1), (cam2, 73), ...], end=240)`; speed ramps, subtle handheld if needed; drops and bounces with
   `bm.drop(ob, start, height, slow=0.25)`. Keep the 180-degree rule across cuts. Run `bm.in_frame(objs)`: nothing
   that matters may touch the frame edge mid-move.
   Frame rate and length follow the video model, not the reel: 24 fps (or the model's 16), frame counts on its grid
   (4k+1 for most open models), and shots no longer than the model takes. Look the length up for the model in use:
   open models make about 5 s, reference-driven hosted models now take 10-25 s with a reference clip. Set the
   generation length to the reference's exact length; a longer ad goes as separate shots joined in the edit. Draft
   at the model's low resolution first (cheaper, same motion) and render the final only when the motion is right.
3. The blocking clip, then `encode.py`. Which kind depends on how the model uses it (tested A/B, one hallway walk,
   same prompt and seed, on a video-to-video restyle model):
   - **A model that takes separate look references** (character sheets, location stills) and reads the clip for
     motion: `bm.playblast(folder)`, Workbench flat colours in seconds, each colour named in the prompt.
   - **A restyle model that turns the clip itself into the picture**: it keeps the clip's tones, so render the
     blocking lit, with colours near the final ones (beige walls, a dark coat, warm light):
     `bm.playblast(folder, engine="EEVEE")` with the scene's own lights. In the test the lit version came back as a
     believable warm corridor with light pools on the walls; the flat version's grey floor came back as dark
     cracked tiles and its far door as a lit window. A saturated code colour leaks: the red head of the actor came
     back as a glowing red ball in both. Neither turned a box into a person: put people in from a character sheet,
     or as a rough figure, not a box.
4. The prompt has two halves: **structure** (the blocking clip: "follow this clip's camera, cuts and timing
   exactly"; a second-by-second description written from the blocking, since you built every camera) and
   **style** ("the blue cylinder is a <product> can, the yellow spheres are lemons", the look, the light). Change
   only the style half to pitch two or three looks over one approved edit.
5. Client notes are re-cuts in Blender, not re-prompts: change the blocking and run again.

**Look references when no final look is built in Blender:** the model needs to know what each colour becomes, or
it invents faces and rooms.
- A **location still** per place: render the empty set from the shot's camera (actors hidden) and have an
  image-edit model turn it into a live-action still: "turn this low-poly 3D scene into a realistic film still of
  <place>; keep the layout exactly: same camera angle, wall and floor lines, the doors and props in the same places
  and sizes; no people, no text". Tested: doors and a box stayed within 1-2% of the frame of the blockout; the look
  drifted further than asked ("worn" came back derelict, with rubble), so name the condition you want ("lived-in,
  clean"). Put it beside the blockout frame (hstack, build.md) and redo it if anything moved.
- A **character sheet** per person or creature (front, side, face on one neutral sheet), from the user's photos or
  made with an image model, the same one for every shot.
- A **voice clip** per speaking character when the model takes audio references, for the same voice in every
  shot.

**The first-frame still must be frame 1 of the blocking**: same camera, lens, positions and sizes, or the model
fights the mismatch. Build both from one scene script with a look switch (`--look block` assigns the blockout
colours, `--look final` the real materials and lights), render the still from shot 1's camera at frame 1, and
put them side by side (the hstack command in build.md) to check before handing over. Two separate scripts drift.

**Prompt template** (the second half changes, the first never does). Every reference gets one line saying what
it owns: the images own the look, the clip owns camera, layout, route and timing. Before generating, check each
number against the order the files were uploaded in: a swapped pair (the wife given the hallway's number) wastes a
paid run.
```
REFERENCES
Video 1 = the motion reference: camera angles, framing, the continuous camera path, layout, who walks where, timing.
Image 1 = <character>'s identity: face, hair, build, clothes.     (one line per character sheet)
Image 2 = <location>'s look: surfaces, light, details. Keep its layout and the walking route from Video 1.
Image 3 = the FIRST FRAME (when the model takes one).   Audio 1 = <character>'s voice.
Use Video 1's camera, cuts and timing exactly. <aspect>, <fps>, <length = the reference's length>, <n> hard cuts,
no dissolves, no whip pans, no shake.
STRUCTURE
0.0-3.0 s  SHOT 1: <framing, lens feel, move>. 0.8 s: <event>. 1.0-1.6 s: <event>.
CUT at 3.0 s
3.0-5.5 s  SHOT 2: ...
STYLE
The blue cylinder is <product, material, label kept exactly as in the first frame>. The yellow shapes are ...
Look: <set, light, mood>. Not: <extra text, logos, hands, people, a second product, a light background>.
```

## Route 2: render control (exact shape)

### Which control to give a video-to-video model

| What carries the meaning | Give it | Why |
|---|---|---|
| Flat painted regions: a cutaway, layers, zones, a liquid inside a section | The RGB render, each part its own flat shade | A cut face is one depth: in a depth pass the layers vanish and the model invents what is inside |
| Real 3D shape, and you want new photographic materials | Depth pass + a photographic first frame | The RGB render as control makes the model copy its CG colours ("looks like the same video") |
| Shape and light only, materials free | Clay render (`bm.clay_pass()`) | Note: some models read a flat grey as "fill this in"; test before relying on it |

Run both candidates on two or three seconds first, pick by eye, then do the whole clip. A defect that survives a
new seed is in the control, not the prompt: change the control (pull the depth range in, change the angle) rather
than rewording.

## Passes (`bm.py`, no compositor, Cycles or EEVEE)

```python
near, far = bm.depth_range(cam, objs)          # from everything visible that matters, floor included
with bm.depth_pass(near, far):                  # near white, far black, inverse depth like depth models
    bm.render_frames("depth")                   # ONE range for the whole clip: never per frame
with bm.normal_pass(): bm.render_still("normal.png")
with bm.mask_pass([product]): bm.render_still("mask.png")   # white product, black rest
with bm.clay_pass(): bm.render_frames("clay")
```

- Depth: pull `far` in to send a big background shape to black when the model starts inventing things from it
  (a wall that exists only as depth turns into an object). Make water opaque and hide sheets that cover detail
  (a pool surface hides the pebbles) in the depth version. A surface seen end-on (an arc becomes a capped column)
  gets misread: change the angle.
- Every pass: motion blur off, depth of field off (the context managers do this), 8-16 samples, the model's size.
- Encode passes with `encode.py` at the clip's own rate; the model's output is retimed back to it afterwards.

## First frame

A photographic still of the clip's own first frame, made by an image-edit model from the render (one per shot).
Its mistakes spread through the whole clip: check it closely before using it.

## Prompts

- Video restyle: "Restyle only the material and light: <part A> <material>; <part B> <material>; <backdrop>,
  <light>. Keep the exact camera, shapes, cuts and timing." Nothing about shape or motion. Name round things
  round, or they come out square. Add a short "no" list for things that appeared (text, extra objects, a tint).
- Picture from a render (an image-edit model, the render as its only input): "Turn this 3D render into a real
  photograph. Keep the object exactly as it is: same shape, size, position in the frame and camera angle. Do not
  move, resize or redesign anything. Change only materials and surroundings: <material per part>; <room, light
  direction>; gentle natural shadows, slight sensor noise." A render placed beside photos as a "structure
  reference" gets ignored; edit the render itself.
- **Never over a product that is for sale.** An image-edit or img2img pass changed a product's details (how many
  grooves, its width) even when told to keep it exactly. When the product must be exact, AI touches only what is
  not the product (the surround, a sky), with the product masked out (`bm.mask_pass`) and laid back from the
  render; better still, make the render photoreal and skip the pass.

## Measure what came back

- Cut out the object in the result (background removal) and compare with the render's mask: silhouette IoU and
  each edge's offset in pixels. Fail over ~15 px or under IoU 0.95; redraw once with a new seed, then drop it.
- Look at it closely too: the measure covers the object only. Models add things (a table becomes a table with a
  tray of water) and draw faint lines on facets. Keep surfaces in the prompt plain.
- Colour casts in dark areas: fix in post (desaturate below a luma threshold) rather than rerunning.
- Frame and size grids: Wan-family models want 4n+1 frames (49, 81) and sides divisible by 16; LTX-family 8k+1
  frames (97, 121) and sides divisible by 32, 24 fps. Render the control at exactly the generation size and rate,
  and test depth polarity on one short clip before a batch.
- Depth conditioning strength, where the tool exposes one: start near 0.6 (0.3-0.5 light guidance, 0.9+ hurts
  coherence). Never feed JPEG frames as control: their edges halo.
- First and last frame: when the model takes both, a clean render as the first frame and the approved end still as
  the last pins the product at both ends; drift shows late, so check the final frames zoomed in. Keep logos facing
  the camera, not corner-pinned on a fast pan.
- Limits of current video models: fast moves smear, an empty floor under a moving camera looks stuck, clips are
  short (about 5 s for open models on a 4k+1 grid at ~480-720p and 16-24 fps; 10-25 s for hosted models that take
  a reference clip: look it up). Keep cameras smooth, no added
  shake or blur in the control.
- Test a paid model with the raw render. Feeding it another model's output only polishes that output.
- Every AI-made clip is labelled as such in `note.json`, and the user approves it before it is published.

## Rendered object into a real photo

Pasting a render into a photo (or asking a model to merge two photos) fails a close look: the light does not
respond and the contact is wrong. Build the whole frame in 3D, or get the real photo. The in-place transition
(render turns into the real photo, same object, same size, same place, a sweep of light as the wipe) is the
strong way to combine them.

## Generated 3D (text or image to 3D)

Offer it only after the library and procedural routes, never for the user's product. Open models differ in
licence and hardware: some are MIT or Apache-2.0 and need about 24 GB of GPU memory; one widely used family
excludes the EU, the UK and South Korea from its licence. Read the licence before suggesting one. They invent the
back side and logos, and fail on thin, transparent and mirror parts. Generate two or three candidates, keep the
best, clean it (assets.md), and project real label art onto a clean mesh instead of trusting generated lettering.

AI-made panoramas may serve as a camera-visible backdrop; light and reflections still come from a real HDRI.

## Training sets and multi-view

Fixed light and distance, 24-72 views on a ring or sphere (elevations 0, 15, 30 degrees), a neutral or
transparent background, 1024 px or more, the same exposure for every view, camera positions saved beside the
images. Two or three lighting variations make the set robust.

## 3D files for other tools

| Target | Format | Rules |
|---|---|---|
| Web viewer, AR | GLB | Apply rotation and scale; origin at the base centre; real metres; one Principled BSDF with image textures on UVs only; 1024 px JPEG textures (2048 only for close inspection), under ~5 MB (3 MB for phones and AR); Draco compresses geometry only: on for meshes over ~50k triangles served to a viewer, off for files going to another tool or model |
| Game engine | GLB; FBX where the engine wants it (bodies with bones) | See "Into a game engine" below |
| Pipeline, film | USD | `bpy.ops.wm.usd_export(...)` with preview surfaces |
| 3D printing | STL | Watertight, manifold, millimetres (`global_scale=1000` from metres), minimum wall thickness for the material; check undercuts and draft if it will be cast |
| Other software | OBJ (+ .mtl and textures) | Only when nothing better is accepted |

**Getting a product into a GLB** (a tested chain: a 22 cm walnut block came out at 0.18 MB):
```python
web = product.copy(); web.data = product.data.copy(); web.animation_data_clear()   # a still copy, at rest
bm.bake(web, "textures", size=1024)      # any material (procedural, graded, box-projected, several) -> 3 images on fresh UVs
web.data.transform(Matrix.Translation(web.location)); web.location = (0, 0, 0)    # origin at the base centre
bm.export_glb([web], "product.glb", tex="JPEG", max_tex=1024)
```
A material that is already plain image textures can skip the bake: `bm.uv_box(ob)` (real-size box UVs) and
`bm.image_material(..., uv=True)`; box projection on object coordinates renders in Blender but does not export.
The exporter's own default writes PNG for roughness and normal and tripled one file to 9 MB: keep `tex="JPEG"`.

**Into a game engine.** Most trouble on this trip is silent: no error, only a wrong size, a wrong side, a hollow part. So send a dull test piece once, and measure every arrival.
1. **Test piece, once per project:** a box of 1 x 2 x 3 m, an arrow on its front, the letter R on its right side, one shiny and one dull half. Read its size inside the engine (Unreal counts centimetres: 100 x 200 x 300),
   see where the arrow points and whether the R reads. Write the settings that worked into the project's notes; every later export uses them.
2. **Sides.** Blender and some engines are mirrored systems (Blender +Y is Unreal -Y). The export corrects the model; it does not correct numbers you carry over yourself (positions, a height picture, a path): turn those once, in one place.
3. **Fronts only.** An engine draws a face from its front; Blender shows both sides. `bm.qa` tests each loose part, `bm.back_faces(path)` paints every visible back red. A thin sheet gets a real thickness.
4. **Count.** `bm.count(objs)` before a clean-up, a join and the export, the same number after (`check_glb.py --parts N`). `Mesh.validate()` takes away every face that names one point twice (a triangle written as a quad), prints nothing
   and only returns True: write such faces as triangles, and treat True as an error.
5. **Pictures.** Bake first, as above. Between two points a picture is stretched, so it may not turn a corner inside one face: start a new strip at each edge.
6. **What stops a body is its own model:** a few boxes for walls, floor, steps and heavy things, `bm.solids(ob, boxes)`, with doorways wider than the walker. The names it gives (`UCX_<model>_00`) are read by Unreal's FBX import; Godot reads the
   ending `-convcolonly`; elsewhere assign them by hand. Then walk it: in, out, against every wall.
7. **Keep one source:** the script or the .blend. A repair made only in the engine is gone at the next export.
Run for Unreal 5.9 with still models by FBX; for other engines these are the makers' documents, not our tests. Triangles: ask for the budget of the platform.

Validate every export: `blender -b --factory-startup --python scripts/check_glb.py -- product.glb --height 0.07`
reads it into an empty scene and prints size in MB and metres, triangles, textures, where the origin sits and
`bm.qa` (with `round_trip=True`: an imported GLB splits vertices at UV seams, so open edges there are expected),
and writes four views on one sheet: look at it before delivering.
