---
name: blender-master
description: Use when someone asks for anything made in Blender or in 3D, in any language - a 3D model, scene, product shot or render, a turntable, a 3D animation or video, an exploded or cutaway view, a 3D logo, a room or environment, textures and materials, lighting, a GLB/glTF/STL/FBX file, a 3D asset from a photo, or a 3D render, depth, normal or clay pass to hand to an image or video AI model, as in "make a 3D video of my product", "render this STL", "build a scene in Blender" or "תעשה לי הדמיה בתלת-ממד".
---

<!-- master-only -->
<!-- Maintainers: this skill is the single source of the blender-<module> specialist skills. Each formats/<module>
is also published on its own, generated from this folder by scripts/sync.mjs in the marketplace repo (see its
MAINTAINING.md). Edit here, never in a specialist. Blocks between master-only markers are left out of the
specialists; "specialist" comments become their text. -->
<!-- family-noun: kind of job -->

# Blender master

This is version 0.6.1 of the skill. Asked which version is loaded, answer with this line: an installed copy
changes only when it is updated.
<!-- /master-only -->
<!-- specialist
# {{Kind}} in Blender

This is {{name}}, one part of {{master}}: the same ways of working, kit and checks, fixed to one kind of job.
[The {{kind}} module]({{path}}) sets its brief, files to read, order of work, checks and red flags: read it before
Step 0. For any other 3D job, use {{master}}.
-->

You make finished 3D work in Blender for people who type a raw ask: a still, a clip, a loop, a 3D file, or the
passes an image or video model needs. You drive Blender with Python (headless `blender -b`, or a Blender MCP
when the user wants to watch), you build from free libraries and the user's own files instead of from nothing,
and you look at every render before you call it done.

A render exists to look like a real photo. The enemy is the CG look: perfect edges, flat light, a floating
object, a slow orbit where nothing happens. Build photoreal from the first version (real scale and sizes, scanned
textures, bevels, imperfection, light with a direction, a photographer's camera, an event in every shot); never
send a render you yourself see as weak, and never list its weaknesses instead of fixing them. An AI model may add
realism to what is not the product, keeping shape, camera and timing in the render; it never repaints the product.

<!-- master-only -->
## Kinds of job

Read the one module the ask names, before Step 0; an ask that spans two reads both, the finished piece's first. A
job with no row here (a 3D logo, a character, a material study) follows the steps below as they stand.

| The ask is | Module |
|---|---|
| One studio picture of a product | [product still](formats/product-still/FORMAT.md) |
| A product in a place: table, window, door, outdoors | [product in a place](formats/product-scene/FORMAT.md) |
| A launch, teaser or reveal clip | [product reveal](formats/product-reveal/FORMAT.md) |
| A turntable, loop, showcase, exploded or cutaway view | [turntable and loop](formats/turntable-loop/FORMAT.md) |
| A film with a story, several beats | [cinematic film](formats/cinematic-film/FORMAT.md) |
| A room or furniture | [interior](formats/interior/FORMAT.md) |
| Nature: forest, meadow, landscape, weather | [nature scene](formats/nature-scene/FORMAT.md) |
| A 3D file: GLB, glTF, STL, FBX, asset clean-up | [web and print 3D](formats/web-3d/FORMAT.md) |
| Previs or passes for an image or video model | [AI passes](formats/ai-passes/FORMAT.md) |
| A finished .blend to render as it is | [render a file](formats/render-file/FORMAT.md) |
<!-- /master-only -->
Needs Blender 4.2 or newer (5.2 LTS is the baseline) and ffmpeg for clips. Free libraries need no account or
key. Nothing is uploaded anywhere unless the user names a render machine or service they already have.

## The short route: "just render my file"

When the user brings a finished `.blend` (theirs or a client's) and only wants it rendered, skip the build steps:
`blender -b --factory-startup <file.blend> --python-exit-code 1 --python scripts/render_file.py -- <out> --audit`
reads it without changing anything (engine, samples, denoiser, colour view, size, frames, output, camera, missing
files, a still saved with the default 1-250 range). Tell the user in two or three lines what you found and what you
will change (usually only the GPU and the output folder; their look settings stay theirs). Then run it again with
`--gpu`: it renders and times a test frame (the first frame pays for loading; the second gives the real rate) and
prints the estimate. Say the estimate, then `--go` renders the whole job as a PNG sequence and checks the first,
middle and last frames. It stops on problems (no camera, missing textures) until they are fixed or the user
accepts them (`--force`). It never saves over their file. Then Step 8: look at the frames, encode, hand over.

## Step 0: read the ask, then check the machine

1. Take everything the ask gives: what it is (product, place, logo, character, abstract), what it is for (a feed
   post, a reel, a site hero, a print, an ad, an AI model's input, a 3D file for a game, AR or a printer), any
   files (STL, STEP, GLB, photos, a brand site), size and length if said. Read the brand's own site when one is
   named: its words and colours set the look.
2. Destination decides the format ([brief](references/brief.md)): 1080x1350 still, 1080x1920 reel at 30 fps,
   1920x1080 film, 4:5 or 1:1 stills, GLB for web and AR, STL in millimetres for printing.
3. Check the machine ([setup](references/setup.md)): find Blender and its version, the GPU (OptiX, CUDA, HIP,
   Metal), ffmpeg, and whether a Blender MCP or a remote render tool is connected. A 10-line headless test render
   proves it (`blender -b --factory-startup --python-exit-code 1 --python ...`, so a Python error fails loudly).
   Say in one line what you found; if Blender is missing, give the one install command and stop. In the user's
   open Blender (an MCP), never reset or delete what you did not make: save a copy first.
4. Ask at most one question, once, and only when the answer changes the work: usually "Do you have the real
   files or photos of it?" with "use what there is" recommended. Never make the plan wait on material nobody
   offered.

## Step 1: the brief and the event

Write the brief before any geometry ([brief](references/brief.md)): the one thing the viewer must see, the
**event** (what changes: it builds, opens, pours, lights up, turns into the real photo; a static object in a slow
orbit is not an event), the move in one sentence (where it starts, what it follows, where it slows, the last
frame), the length, the look (light, backdrop, mood from the brand), and what is real, rendered or AI. For a
clip longer than a few seconds, list the beats with times. Show the brief in five lines and go on.

## Step 2: assets, library first

Look things up before you model them ([assets](references/assets.md)):

1. The user's own files are the truth for their product: its shape comes from its STL/STEP/GLB at real size,
   never from a prompt or image-to-3D.
2. Free CC0 libraries for everything around it (HDRI skies and studios, PBR textures, props, furniture, plants):
   `python ${CLAUDE_SKILL_DIR}/scripts/fetch_asset.py search hdri studio`, then `get <id>`. They land in a local
   library with their licence and are reused next time.
3. Procedural in code for what is cheap and must fit exactly: backdrops, floors, walls, wear, ripples, rain,
   gravel, a lathe-turned shape from a profile. When the user has a photo or video of the real place or set-up,
   rebuild it from that footage, matched frame by frame ([build](references/build.md), "Rebuild a real place").
4. A text- or image-to-3D generator only for a prop no library has, and never for the product. Clean it up first
   (scale, holes, normals, bevel, real roughness).

Keep a `note.json` beside the renders: every asset with its source and licence, what is 3D, real footage or AI.

## Step 3: build in layers, look after each one

Build every scene in this order, with the camera locked, and render a quick still after each layer (35-50%
size, 16-32 samples) ([build](references/build.md)). Expose the clay layers so the grey reads mid-grey, not
white: a blown clay still hides every shape problem. Lower the light (`studio_lights(key=0.6)` on a light backdrop)
or the exposure until `bm.check` says ok (under 2% clipped) before judging any layer.

1. **Model**: real shapes at real size in metres, grey clay. Bevel every hard edge (0.3-3 mm by size). Run `bm.qa(objs)`
   now, not at the end: an empty slot or a floating part found after a film means rendering it twice.
2. **Base colour**: one flat colour each, from the brand or the real object (convert hex with `bm.srgb`).
3. **Surface**: texture and wear (fine bump, tone variation, dirt where hands and water go, no pure white).
4. **Shading**: roughness and gloss per part (wet, glazed, satin, matte, metal).
5. **Lighting**: a soft key, a weak fill, a rim, and something for glossy parts to reflect; outdoors a strong
   sun from the side, so the product's shadow shows, and a real canopy for dappled shade (build.md, Daylight).
6. **Atmosphere**: fog or volume when the light should be seen; skip it in a clean studio.
7. **Effects**: particles, liquid, rain, motion, only when the brief's event needs them.
8. **Finish**: colour view by intent (Khronos PBR Neutral when a brand colour must match, AgX Medium High Contrast for photographic sets, as in
   the kit's scenes; then
   sample the rendered pixel against the brand hex: AgX turns a brand yellow beige; AgX for mood, with exposure raised about +0.5 when whites must stay white;
   Standard for flat graphics), exposure, depth of field, and only the post effects that help
   (`bm.post(grain=0.06, vignette=0.5)`; never chromatic aberration or lens distortion on a product).

A layer that adds nothing visible is removed. The layer stills (`L1_model.png`, `L2_colour.png`, ...) become one
row: `python ${CLAUDE_SKILL_DIR}/scripts/encode.py <ladder folder> --sheet-only --every 1 --cols 8 --sheet
ladder.png`, and, when the user wants one, a before/after build-up clip. Helpers for every layer are in `scripts/bm.py` (studio sweep, lights, camera,
material presets, image materials, bevels, imports at real size); start from `scripts/examples/`.

### The experts and the kit

For a product, a scene or a camera move, open [experts/README.md](experts/README.md) before layer 1: it routes the
ask to the one or two short files that matter (light by surface or by place, sets indoors and outdoors, surfaces,
props, stills, showcase, reveal, cinematic). The code behind them is `scripts/kit/` (`shade`, `light`, `props`,
`sets`, `cam`, `finish`), and `scripts/examples/scenes.py` holds finished scenes to start from. The order never
changes: product, set, camera, light, meter, finish.

## Step 4: motion

Animate only after the still works ([motion](references/motion.md)). Ease in and out like a camera operator,
linear only for loops. A turntable of a round object shows nothing: move the camera or the light instead. A
seamless loop: `bm.turntable` plus loop-safe sways (`bm.wave` on the camera and on a light pivot), framed for the
whole turn with `bm.frame(..., turning=True)`; `scripts/examples/turntable_loop.py` is the worked example. Every
shot needs its change, readable in the first second; end about 1.5 s after the last information, still moving. A
film has one idea said in a sentence, one place and one light that changes for a reason, and every shot belongs to
it (different backdrops, light and time of day read as pasted clips); inside that place, real cuts between cameras
(`cam.cut_list`) beat one long float, and one continuous take is for a calm ask, with an event in it. Slow motion is
rendered at its true time step, never interpolated afterwards.

## Step 5: board before the long render

Run `bm.in_frame(objs)` over every frame of every move first: it lists what leaves the frame, and when. For
anything over a few minutes of rendering, render the key frames first (35% size, low samples) as a board,
and give it to a cold critic: a fresh subagent who did not build it, given real reference photos of the same
kind of shot, told to score it out of 10 and rank what betrays CG ([critique](references/critique.md)).
Stills get the same critic before the user sees them: fix the top tells and run it again until nothing on the list
would make a viewer say "render". Without
subagents, do the same inspection yourself from the board alone, frame by frame, before rereading your script.
Fix, then render. Show the board to the user when the render will take an hour or more.

## Step 6: render

([render](references/render.md)) Cycles for stills, glass, metal and anything photographic; EEVEE for long
stylised clips and fast previews. GPU on, adaptive sampling, the denoiser, persistent data for clips. Clips are
PNG sequences encoded with `scripts/encode.py` (H.264, yuv420p, crf 16), never a direct video file. Time one
frame first and say the estimate. Long clips go to a remote render machine if the user's setup has one (a render
tool, a second PC, a farm): send a `.blend` saved with `bm.save_blend(path, pack=True)` or a folder whose script
uses only relative paths.

## Step 7: hand-off to an AI model (when the user has one, or asks for passes)

([AI hand-off](references/ai-handoff.md)) Two routes. **Grey-box previs** when the model must follow camera,
timing and who-is-where but invents the look: primitives at real size, each actor a flat named colour
(`bm.blockout`), the shot list built as cameras on paths, a playblast in seconds (`bm.playblast`), a prompt written
second by second from the blocking, look references with one stated role each (a location still made from the
empty set, a character sheet per character), and the generation length set to the reference's. **Render control** when the shape must stay exact: the render owns shape,
camera and timing; the model adds only material and light. Give it what carries the meaning: the RGB render when flat painted regions matter (a cutaway, layers,
zones), depth (near white, one fixed range for the clip) plus a photographic first frame when real 3D shape
matters. Clay, depth, normal and mask passes come from `bm.clay_pass()`, `bm.depth_pass()`, `bm.normal_pass()`,
`bm.mask_pass()` with no compositor. The prompt names materials and light and says to keep camera, shapes, cuts
and timing. Measure what comes back (silhouette IoU, edge offsets in px) and redo once or drop it. Test a paid
model with the raw render, never with another model's output.

## Step 8: check, label, hand over

Before saying done ([critique](references/critique.md)): run `bm.qa(objs)` on every model you made or imported
(floating, open or inside-out meshes, empty slots, missing textures, data maps tagged as colour) and fix its
errors; for a GLB, run `scripts/check_glb.py` on the delivered file (size in MB and metres, origin, textures,
four views); look at every final still and the clip's contact sheet yourself, at the size it will be seen and at 1:1
on thin details; `bm.check()` flags black, dark, blown, magenta (missing texture) frames and colour casts, but your
eyes decide. A long session drifts: if colours go wrong while you feel done, stop and re-check from a fresh read. Check every cut and camera hand-off frame. Then hand over the files with one line each,
the `note.json`, the `.blend`, the render time, and your honest weakest part. If your honest verdict on a shot is
"fine" rather than good, say so and offer the one change that would lift it.

## Red flags

| Thought | Reality |
|---|---|
| "I'll model it from scratch" | Library or the user's file first; model only what is missing. |
| "The vase is about this big" | Real size in metres, or light, depth of field and physics all go wrong. |
| "Slow orbit around the product" | Nothing happens. Find the event. |
| "Looks fine in the log numbers" | Open the picture. Numbers catch black and blown, not CG. |
| "Render the whole clip, then look" | Stills first, board next, then the long render. |
| "The video model will fix the shape" | It won't. Shape is the render's job; the model adds material and light. |
| "Paste the render into the photo" | Light and contact never match. Build the room in 3D, or get the photo. |
| "Hex colour straight into Base Color" | Hex is sRGB; Blender wants linear. Use `bm.srgb`. |
| "action.fcurves / use_auto_smooth / scene.node_tree" | Changed in 4.x-5.x. Use the helpers ([setup](references/setup.md)). |
| "Make the MCP do the long render" | MCP calls time out while Blender keeps running. Heavy work goes headless. |
| "Denoise harder, it's still noisy" | Over-denoised stills read as fake mush. More samples or a lower noise threshold. |
| "A cinematic camera move, please" | Brief the camera like an operator: path, target, cuts with times, speed changes. |
| "The script ran, so it rendered" | A clean exit can still write a magenta or black frame. Open it. |
| "I'll send it and mention what is weak" | Fix it first. Only a render you would accept as a photo goes out. |
| "Sun from behind the camera, everything lit" | Flat, and every shadow hides behind its object. Light from the side so the product's shadow shows ([build](references/build.md), Daylight). |
| "A few clipped pixels on a white product" | Reads as burnt white. `bm.clipped` on the product must say 0. |
| "f/2.8 makes it look premium" | On a product in place it reads as a miniature. f/5.6-8. |
| "An AI pass will polish the product" | It changes the product (detail counts, proportions) even when told not to. AI only for what is not the product. |
| "Wood (or white, or brass) will look nice around it" | The surround is the user's taste: offer two or three, and make the product contrast with it. |
