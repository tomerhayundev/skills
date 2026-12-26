# Setup: Blender, the GPU, and which route to drive it

## Find Blender

| System | Usual place | Install if missing |
|---|---|---|
| Windows | `C:\Program Files\Blender Foundation\Blender <ver>\blender.exe` (several versions side by side: take the newest LTS) | `winget install BlenderFoundation.Blender.LTS` |
| macOS | `/Applications/Blender.app/Contents/MacOS/Blender` | `brew install --cask blender` |
| Linux | `blender` on PATH, or `/opt/blender*/blender`, or a snap | `sudo snap install blender --classic` |

Check: `blender -b --factory-startup --python-expr "import bpy;print(bpy.app.version_string)"`.
Baseline 5.2 LTS (supported to mid 2028); 4.2 LTS and 4.5 LTS still work with `bm.py`. Stable 5.3 (Nov 2026)
adds Vulkan by default, Gaussian splats and a reworked compositor: if a script misbehaves there, retry on the LTS.

## The proof render (do it once per machine)

```
blender -b --factory-startup --python scripts/examples/product_still.py -- <out> 32
```
It prints `BM_REPORT` with the device it used (`OPTIX`, `CUDA`, `HIP`, `METAL`, `ONEAPI` or `CPU`), seconds per
render and a check of each picture. A `HIPEW initialization failed` warning on an NVIDIA machine is harmless.
If the device is `CPU` on a machine with a GPU, say so: renders will be 10-100x slower. Note the card's memory:
on 4 GB the denoiser fails on big stills and on a second render in one session, so render one still per process
and big ones as tiles (render.md, "Big stills on a small card").

`--factory-startup` matters: the user's own preferences and add-ons are not loaded, so every run is the same.
It also means GPU preferences are not loaded: `bm.gpu()` sets them in every script. Add `--python-exit-code 1`
so a Python error makes the process fail instead of exiting 0 with nothing rendered.

## Three routes, pick per task

| Route | Use it for | Notes |
|---|---|---|
| Headless script (`blender -b --factory-startup --python scene.py -- args`) | Everything repeatable and everything slow: scenes, renders, passes, exports | The script is the scene. It saves a `.blend` beside its renders so any later step can reopen it. Run anything over ~2 min in the background. |
| A Blender MCP (official add-on, Blender 5.1+; or a community one) | Working in the user's open Blender while they watch; inspecting their file; quick viewport screenshots | Calls time out after ~30-40 s while Blender keeps working, so never render or bake through it. Save first: it runs code with no undo safety. Inspect the scene before changing anything; respect their names and structure. |
| The GUI by hand | Never for you; only as an instruction when the user wants to do a step themselves | |

Never require an MCP: if its tools are missing, work headless. When the user wants the official one and it does not
answer: the add-on installed in Blender (its page says a drag-and-drop install has to be done twice), Preferences >
System > Network > Allow Online Access on, the add-on's bridge server started, then ask it for the scene's object
list as the test. Tell the user what the add-on's page warns: it runs code inside their Blender, so save first and
install it only from the official source.

What agents driving Blender do well: assembling scenes from primitives and library assets, lights, cameras,
simple materials, batch work, reading the scene and fixing script errors in a loop. What they do badly: organic
shapes (faces, trees, characters), generated geometry-node networks (brittle across versions: prefer modifiers
and Python parameters), and anything that needs visual judgement unless they render and look. Long sessions drift
(a scene silently changed, a magenta frame reported as done): save a `.blend` at each milestone, and restart from
a short state summary when things start going wrong.

## Extensions (add-ons) headless

```
blender -b --factory-startup --online-mode --command extension install --enable <id>
```
Without `--online-mode` it refuses ("online access required"). Set `BLENDER_USER_RESOURCES` to a project folder
to keep installs out of the user's own Blender. Read the extension's licence, minimum version and permissions
from `https://extensions.blender.org/api/v1/extensions/` before installing, and install only with the user's yes.
Most work here needs no add-on at all.

## Script shape (copy this)

- Arguments after `--`: `argv = sys.argv[sys.argv.index("--") + 1:]`; first the output folder.
- Knobs as environment variables or extra args: samples, size percent, frame list (`all`, `1,40,90`, `30-60`).
- Build in a `build_scene()` function; render in another; `bm.save_blend()` before rendering.
- Absolute paths on a local run; only paths relative to the scene folder in anything sent to another machine.
- Print one machine-readable line at the end (`BM_REPORT {...}`) so the agent can read the result.

## Where to render

- **This machine's GPU** for stills and short clips: Cycles at 1080 px renders a product still in seconds on a
  recent GPU (measured: 4 s at 128 samples on an RTX 3080).
- **A remote render machine**, when the user's setup has one (a render tool exposed to you, another PC, a farm):
  long clips, so the user's computer stays free. Each job pays a start-up (about 10 s measured) before the first
  frame; it pays off on clips, not single stills. Send either a `.blend` saved with `bm.save_blend(p, pack=True)`
  (textures inside; a `.blend` renders as saved and its own scripts may not run there) or a zip of the scene
  folder whose script takes the frames folder as its first argument and uses relative paths only. Same Blender
  version on both sides, or the picture may differ. Time one frame on each machine before choosing: on one
  water-heavy scene the second card was much faster than expected.

## API changes that break older scripts

`bm.py` handles all of these; when writing raw `bpy`, remember:

| Changed | Old | Now |
|---|---|---|
| Keyframe curves (4.4+, 5.x) | `action.fcurves` | layered actions: `action.layers[].strips[].channelbags[].fcurves` (`bm.fcurves(ob)`) |
| EEVEE engine id (5.0) | `BLENDER_EEVEE_NEXT` | `BLENDER_EEVEE` (try both) |
| Compositor (5.0) | `scene.use_nodes = True; scene.node_tree` | `scene.compositing_node_group = bpy.data.node_groups.new("Comp", "CompositorNodeTree")` (the passes in `bm.py` avoid the compositor entirely) |
| Direct video output (5.x) | `file_format = "FFMPEG"` | set `image_settings.media_type = "VIDEO"` first (or render PNGs and use `encode.py`) |
| Auto smooth (4.1) | `mesh.use_auto_smooth` | `bpy.ops.object.shade_auto_smooth(angle=...)` (`bm.smooth`) |
| Principled BSDF inputs (4.0) | `Subsurface`, `Specular`, `Transmission`, `Clearcoat`, `Sheen`, `Emission` | `Subsurface Weight`, `Specular IOR Level`, `Transmission Weight`, `Coat Weight`, `Sheen Weight`, `Emission Color` |
| Sky texture (5.0) | `NISHITA` | `MULTIPLE_SCATTERING` / `SINGLE_SCATTERING` |
| Filmic (4.0) | default view | AgX is default; Filmic is legacy |
| Geometry-nodes modifier inputs (5.2) | `mod["Socket_2"]` | `mod.properties.inputs.Socket_2.value` |
| Boolean solver (5.x) | `FAST` | `FLOAT` |
| Compositor output (5.x) | Composite node | the group's Group Output; file outputs via `file_output_items` |
| Default node names | `nodes.get("Principled BSDF")` | translated in other UI languages: find by type (`bm.node(nt, "BSDF_PRINCIPLED")`) |
| Operator overrides (3.2+) | `bpy.ops.x(override_dict)` | `with bpy.context.temp_override(active_object=ob, selected_objects=[ob]):` |

Other traps: `bpy.ops.object.transform_apply(scale=True)` also applies location and rotation (they default to
on): pass `location=False, rotation=False`, or the origin jumps to the world centre; setting `.parent` moves the
child unless the parent inverse is set (`bm.parent`); an object made with `bpy.data.objects.new` is invisible until linked to a collection; read
`matrix_world` or `dimensions` only after `bpy.context.view_layer.update()`; operators change selection and the
active object, so set both before each one; in a millimetre scene the camera's default `clip_end` (100) cuts
everything, and in a macro scene lower `clip_start`; `bpy.data.libraries.write` on a fresh scene has crashed 5.2:
save with `wm.save_as_mainfile`; a rigid-body bake with a big concave mesh collider can stall for half an hour:
place objects procedurally (a ray down onto the surface) instead; SolidWorks `.SLDPRT` cannot be read: ask for
STEP or STL. When unsure of a name, look it up (`search_api_docs` on the official MCP, or a 5-line test in
`blender -b`) instead of guessing.
