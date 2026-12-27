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

This is version 0.7.1 of the skill. Asked which version is loaded, answer with this line: an installed copy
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
send a render you yourself see as weak, and never list its weaknesses instead of fixing them. Everything in the
picture is made in Blender: products, places, animals and people. No image or video model draws, animates or polishes any of it, unless the user asks
for one (Step 7).

**Another look than a photo** (anime, cartoon, clay, paper, low poly, a game's or a studio's style): read [style](experts/style.md) first. Style is a layer over the same work:
how a thing is built, how it moves, its weight, light with a direction and an event in every shot stay; where a rule here speaks of photos (scans, wear, lens, grain), the style's own rules take its place, and
the critic compares with the best of that style, not with a photo.

<!-- master-only -->
## Kinds of job

Read the one module the ask names, before Step 0; an ask that spans two reads both, the finished piece's first. A
job with no row here (a 3D logo, a material study) follows the steps below as they stand.

| The ask is | Module |
|---|---|
| One studio picture of a product | [product still](formats/product-still/FORMAT.md) |
| A product in a place: table, window, door, outdoors | [product in a place](formats/product-scene/FORMAT.md) |
| A launch, teaser, promo or reveal clip of one product | [product reveal](formats/product-reveal/FORMAT.md) |
| A turntable, loop, showcase, exploded or cutaway view | [turntable and loop](formats/turntable-loop/FORMAT.md) |
| A film with a story, several beats | [cinematic film](formats/cinematic-film/FORMAT.md) |
| A room or furniture | [interior](formats/interior/FORMAT.md) |
| Nature: forest, meadow, landscape, weather | [nature scene](formats/nature-scene/FORMAT.md) |
| Something people built, standing somewhere: a shed, a stall, a boat, a bridge, a house front | [nature scene](formats/nature-scene/FORMAT.md) for the place (a street: [outdoor](experts/environment/outdoor.md)), [product build](experts/product/build.md) for how its parts meet |
| A 3D file: GLB, glTF, STL, FBX, asset clean-up | [web and print 3D](formats/web-3d/FORMAT.md) |
| An animal, a person, a creature or a mascot that acts, whole or as a close-up of its face or its hands at work; a thing that acts as if alive (a lamp, a chair, a car with a mood); a drawn hero, with [style](experts/style.md); somebody who rides, drives or steers something | [living subject](formats/living-subject/FORMAT.md) |
| Movement is the subject and nobody acts: washing in the wind, a mill, a vehicle with nobody seen on it, a pour, falling things | [cinematic film](formats/cinematic-film/FORMAT.md) for the cut, [movement](experts/motion/README.md) for the thing |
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
4. Ask at most one question, once (the files, or the direction when the ask is only a feeling; put the other in the brief as your assumption), and only when the answer changes the work: usually "Do you have the real
   files or photos of it?" with "use what there is" recommended. Never make the plan wait on material nobody
   offered.

## Step 1: the brief and the event

Write the brief before any geometry ([brief](references/brief.md)): the one thing the viewer must see, the
**event** (what changes: it builds, opens, pours, lights up, turns into the real photo; a static object in a slow
orbit is not an event), the move in one sentence (where it starts, what it follows, where it slows, the last
frame), the length, the look (light, backdrop, mood from the brand), and what is real footage and what is rendered. For a
clip longer than a few seconds, list the beats with times. The structure, opening, backdrop and pace come from this ask and never from the
last film made or from an example in these files. **What the user asked for in so many words beats every number, table and
recipe in this skill** (a late reveal, one take, a white room, equal cuts); keep the rule only where breaking it would make the picture fail,
and say so. Show the brief in five lines and go on.

**Then write down how you would know that it is bad**, before you build: five to eight ways this job goes wrong, a check for each, its right value
and where that value comes from ([self-check](references/self-check.md), `kit/ledger.py`). Measure every version with all of them, next to the
version before and the best so far. A fault the user finds becomes a new check that fails on the version they saw.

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
4. A prop no library has: build it at real size, or choose another prop that says the same.

Keep a `note.json` beside the renders: every asset with its source and licence, what is 3D and what is real footage.

## Step 3: build in layers, look after each one

Build every scene in this order, with the camera locked, and render a quick still after each layer (35-50%
size, 16-32 samples) ([build](references/build.md)). Expose the clay layers so the grey reads mid-grey, not
white: a blown clay still hides every shape problem. Lower the light (`studio_lights(key=0.6)` on a light backdrop)
or the exposure until `bm.check` says ok (under 2% clipped) before judging any layer.

1. **Model**: real shapes at real size in metres, grey clay. **Nothing that exists is built from memory**: open a photo of the real one
   (side on, whole), measure its lengths with `scripts/measure.js` in the browser, build to them, and lay your own silhouette against them
   (`kit.likeness`); what looks "a bit off" to a stranger is a length that is 10% wrong. Rims, lips and corners get the radius their making gives them. Bevel every hard edge (0.3-3 mm by size). Run `bm.qa(objs)`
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

Open [experts/README.md](experts/README.md) before layer 1, for every ask: it routes to the few short files that matter, by
field (character, material, product, lighting, environment, props, camera). When the ask holds something no file covers,
work by [the method](experts/method.md). The code behind them is `scripts/kit/` (`shade`, `light`, `props`,
`sets`, `cam`, `finish`), and `scripts/examples/scenes.py` holds finished scenes to start from. The order never
changes: product, set, camera, light, meter, finish.

## Step 4: motion

**Something acts** (walks, grips, throws, drives, folds, falls, hangs, behaves): it is built from the inside out: **a rig first** (joints at true size, with handles
to steer it), the whole movement on the bare rig, then the mass over it, then skin and followers, and only then Step 3's surfaces. Each stage has a gate; none is skipped or done afterwards. Read [experts/motion](experts/motion/README.md) and the branch
it sends you to, whatever the subject; nothing there is a recipe for one animal or one machine. In short: study the real one and time it; write what each part
**wants** and when, overlapping, never a list of poses; let weight answer and the rest of the body pay for it; hold the contacts; hang the passive
things on it (`kit.move`); look at it in grey from two sides (`kit.grey`); `move.audit` must say PASS and a stranger must say "alive" before anything is dressed.
Never show the user movement you yourself would call artificial, and never ask them whether it is good enough.

**Only the camera or the light moves**: after the still works ([motion](references/motion.md)). Ease in and out like a camera operator,
linear only for loops. A turntable of a round object shows nothing: move the camera or the light instead. A
seamless loop: `bm.turntable` plus loop-safe sways (`bm.wave` on the camera and on a light pivot), framed for the
whole turn with `bm.frame(..., turning=True)`; `scripts/examples/turntable_loop.py` is the worked example.

**Every film**: each shot needs its change, readable in the first second; end about 1.5 s after the last information, still moving (a joke ends right on its turn). A
film has one idea said in a sentence, one place and one light that changes for a reason, and every shot belongs to
it (backdrops, light and time of day that differ for no reason read as pasted clips; a range, a journey or a montage
changes place on purpose and is held together by its beat, framing or colour); inside that place, real cuts between cameras
(`cam.cut_list`) beat one long float, and one continuous take suits a calm ask, a walk through a place, or a user who asks for it, with events along it. **Cut while the action still runs**: a pour is left before it ends, a thing already acts when its shot opens; waiting for the end stops the film. `scripts/dead_ends.py` on the draft shows every shot that waits. Slow motion is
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
uses only relative paths; `scripts/job.py` packs such a folder, gives it one command line, and checks the frames that come back.

## Step 7: a video or image model, only when the user says so

Calling this skill means Blender, start to finish. Only a user who asks in so many words to bring in a video or image model, or who wants depth,
clay, normal or mask passes or a grey-box previs for one, gets the AI passes job (`blender-ai-passes`). Do not suggest it yourself.

## Step 8: check, label, hand over

Before saying done: the table from Step 1 has no failing line and nothing left unmeasured, and you have named the worst faults yourself
([self-check](references/self-check.md), "The gate"; [critique](references/critique.md)). Run `bm.qa(objs)` on every model you made or imported
(floating, open or inside-out meshes, empty slots, missing textures, data maps tagged as colour) and fix its
errors; for a GLB, run `scripts/check_glb.py` on the delivered file (size in MB and metres, origin, textures, number of parts, backs of faces,
four views); look at every final still and the clip's contact sheet yourself, at the size it will be seen and at 1:1
on thin details; `bm.check()` flags black, dark, blown, magenta (missing texture) frames and colour casts, but your
eyes decide. A long session drifts: if colours go wrong while you feel done, stop and re-check from a fresh read. Check every cut and camera hand-off frame. Then hand over the files with one line each,
the `note.json`, the `.blend`, the render time, and your honest weakest part. If your honest verdict on a shot is
"fine" rather than good, say so and offer the one change that would lift it.

## Red flags

| Thought | Reality |
|---|---|
| "The model looks real, now make it move" | A thing that acts is built for its movement first, in grey. Dressed first, it is built twice. |
| "I keyed the poses and eased them" | It moves, stops, moves, stops. Overlapping wants and weight, then `move.audit` ([motion](experts/motion/README.md)). |
| "I'll model it from scratch" | Library or the user's file first; model only what is missing. |
| "The vase is about this big" | Real size in metres, or light, depth of field and physics all go wrong. |
| "Slow orbit around the product" | Nothing happens. Find the event. |
| "Looks fine in the log numbers" | Open the picture. Numbers catch black and blown, not CG. |
| "Render the whole clip, then look" | Stills first, board next, then the long render. |
| "Too hard for Blender, a video model will do it" | This skill is Blender. Build it, or choose the frame that shows what is built. |
| "Paste the render into the photo" | Light and contact never match. Build the room in 3D, or get the photo. |
| "Hex colour straight into Base Color" | Hex is sRGB; Blender wants linear. Use `bm.srgb`. |
| "action.fcurves / use_auto_smooth / scene.node_tree" | Changed in 4.x-5.x. Use the helpers ([setup](references/setup.md)). |
| "Make the MCP do the long render" | MCP calls time out while Blender keeps running. Heavy work goes headless. |
| "Denoise harder, it's still noisy" | Over-denoised stills read as fake mush. More samples or a lower noise threshold. |
| "A cinematic camera move, please" | Brief the camera like an operator: path, target, cuts with times, speed changes. |
| "The script ran, so it rendered" | A clean exit can still write a magenta or black frame. Open it. |
| "The film is written, I send it" | Play the very file you send, from end to end. A right length and size say nothing: `scripts/encode.py` decodes it and counts its frames; do the same for a film any other tool wrote. Never two runs on one name. |
| "I'll send it and mention what is weak" | Fix it first. Only a render you would accept as a photo goes out. |
| "Sun from behind the camera, everything lit" | Flat, and every shadow hides behind its object. Light from the side so the product's shadow shows ([build](references/build.md), Daylight). |
| "A few clipped pixels on a white product" | Reads as burnt white. `bm.clipped` on the product must say 0. |
| "f/2.8 makes it look premium" | On a product in place it reads as a miniature. f/5.6-8. |
| "An AI pass will polish it" | It changes it. The render itself has to be good enough. |
| "Wood (or white, or brass) will look nice around it" | The surround is the user's taste: offer two or three, and make the product contrast with it. |
| "The user will tell me if something is off" | You measure and look first. What they had to point out becomes a check that would have caught it ([self-check](references/self-check.md)). |
