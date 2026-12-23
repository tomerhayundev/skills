# Assets: library first, model last

## The order

1. **The user's files** (STL, STEP, GLB, OBJ, FBX, a `.blend`). For their product these are the only truth.
   Import with `bm.import_model(path, height=<real metres>)`: it centres the model, puts it on the floor and sets
   its real height. Check units and up axis: CAD exports are often millimetres and Y-up (rotate +90 degrees on X).
   STL repeats vertices: merge by distance when topology matters. Label which dimensions are measured and which
   are guessed.
2. **Free CC0 libraries** for everything around the product, through `scripts/fetch_asset.py`:

   | Need | Command | Notes |
   |---|---|---|
   | Studio or outdoor light | `search hdri studio`, `search hdri sunset` | Studio HDRIs give glossy objects something to reflect |
   | A surface (concrete, wood, marble, fabric, plaster, metal) | `search texture marble` | Maps: colour, roughness, OpenGL normal, height. Wire with `bm.image_material(...)` |
   | A prop, furniture, plant, food, container | `search model chair` | Poly Haven models list their real size in mm: use it. Everyday turned objects (mugs, cups, bottles, bowls) are mostly missing: when the search says "nothing fits", lathe one from its profile |
   | Then | `get <id> --res 2k` (1k for previews, 4k for any surface in a close-up: 2k reads blurry there and the source photo shows) | Files and `manifest.json` land in the library and are reused |

   Both sources are CC0 (any use, commercial included, no credit needed) and need no account. Set no key, send no
   personal data; the script identifies itself with a plain user agent as the libraries ask.
   The free libraries are strong on HDRIs, surfaces, furniture and nature, weak on everyday products (a dozen
   dishes, about ten vases, no people): plan to build cups, bottles and packs procedurally and say so up front.
   Pick a scan by its condition, not its name: one as new as the real material (a rusty, flaking plate is not a
   fresh powder coat; a stained stone is graded clean or skipped). Note each scan's real tile size and use it.
   Texture names do not promise colour: a "walnut" set came out pale tan. Compare the first render with what
   the material really looks like and correct it in the material, not the file:
   `bm.image_material(..., grade=(0.5, 1.1, 0.6))` (hue, saturation, value; 0.5 hue = unchanged). Bake before a
   GLB (ai-handoff.md): a grade is a node, which other tools cannot read. Without a library texture,
   `bm.material(name, "walnut_oiled")` or `"wood_light"` gives procedural grain that reads as wood in a turn; it is
   a stand-in, weaker than a real scanned texture at close range.
   A can, bottle or jar: `bm.lathe` from its profile, or a ready `props.bottle(...)` and
   `props.label(image=...)`, a real paper sheet, from the kit; on a can `bm.wrap_label(ob, label.png, z0, height)` prints the
   label round it without UVs (draw the label image at the body's circumference to height ratio). Invented label
   copy is a placeholder: say so, and swap in the user's real artwork when they have it.
3. **Blender's own Essentials** library (5.2+ adds online base meshes, materials and HDRIs when internet access
   is allowed in Preferences) for base meshes and node groups.
4. **Libraries that need the user's account** (a large model marketplace with Creative Commons downloads, an
   add-on library with royalty-free assets): only when the user already has the account and token, read from
   their vault or environment, never asked for in chat. Take only CC0 or CC BY (keep the credit in `note.json`);
   never non-commercial or no-derivatives assets for commercial work; royalty-free add-on assets may be rendered
   but not handed over as files.
5. **Procedural in code** for what must fit exactly or is cheap: backdrops and sweeps, floors, walls, tiles,
   wear, rain, ripples, gravel (instance a dozen deformed rock prototypes on a jittered packed grid in two
   layers; random scatter looks like a smooth slab), a turned object from its profile (Screw modifier, 96-256
   steps).
6. **Text- or image-to-3D generators** (local open models or hosted services the user has): only for a prop no
   library has, never for the product. Check the model's licence (some exclude regions or cap commercial use).
   Single-picture generators invent the back: render only the angles the picture supports, and say so.

## Making a generated or downloaded model render-ready

1. Import, delete floaters and stray planes, join if fragmented.
2. Real size from `dimensions` or the user; origin at the base centre; standing on z = 0.
3. Merge by distance, fill small holes, recalculate normals outward, smooth by angle.
4. Too heavy (over ~500k triangles for a prop): Decimate or remesh. Hard-surface: add a 0.5-2 mm bevel.
5. Materials: generators often bake light into the colour and leave roughness flat. Set real roughness per part,
   add a coat for glaze or lacquer, keep alpha opaque.
6. Light it with the studio rig and render four angles as a contact sheet before using it.

## note.json (beside every delivery)

```json
{"assets": [{"id": "polyhaven:ceramic_vase_02", "licence": "CC0 1.0", "page": "..."}],
 "made_in_3d": ["plinth", "backdrop", "camera move"], "real_footage": [], "ai": ["restyle pass, model X, seed 7"],
 "renders": [{"path": "hero.png", "seconds": 4.1}], "weakest_part": "the water at frame 80 still reads as glass"}
```
