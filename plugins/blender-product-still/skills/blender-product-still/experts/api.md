# The kit, every call

Written from the code by its docstrings: name, settings with their defaults, one line. Sizes in metres, angles in
degrees. Open the source only when a line here is not enough.

## bm

- `reset(unit_scale=1.0, fps=30, size=(1920, 1080))` An empty scene in metres: every object and datablock removed, frame rate and size set.
- `collection(name, parent=None)` A collection by name (made once), linked under the scene or a parent collection.
- `link(ob, col=None)` (no note)
- `parent(child, par)` Parent `child` to `par` and keep it exactly where it is.
- `bounds(objs)` World-space (min, max, centre, size) of the given objects' bounding boxes.
- `gpu(prefer=('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'))` Turn on the best GPU for Cycles.
- `cycles(samples=128, noise=0.01, denoise=True, bounces=None, motion_blur=False)` Cycles with adaptive sampling and the denoiser.
- `eevee(samples=64, raytracing=True)` EEVEE (Next in 4.2+): seconds a frame, good for previews, stylised looks and long clips.
- `colour(view='AgX', look='Base Contrast', exposure=0.0, gamma=1.0)` Colour management.
- `output(path=None, fmt='PNG', rgba=False, depth='8')` (no note)
- `render_still(path, frame=None, rgba=False)` Render one frame to a PNG and return its path.
- `render_frames(folder, start=None, end=None, step=1, rgba=False)` Render a PNG sequence (folder/0001.png ...).
- `node(nt, kind)` The first node of a type in a tree ('BSDF_PRINCIPLED', 'BACKGROUND', 'OUTPUT_MATERIAL', 'OUTPUT_WORLD').
- `srgb(c)` A colour as people give it (a hex '#7d8f78' or 0-255 / 0-1 sRGB triple) to the linear RGB Blender's API wants.
- `material(name, preset='clay', base=None, **over)` A Principled BSDF material from a preset, with any value overridden (base='#hex' or linear (r,g,b), rough=, metal=, ...).
- `assign(ob, mat)` (no note)
- `image_material(name, color=None, rough=None, normal=None, metal=None, disp=None, scale=1.0, uv=False, grade=None, metal_value=None, offset=(0.0, 0.0, 0.0), ...)` A PBR material from texture files (a CC0 texture set: colour, roughness, normal (OpenGL), metal, height).
- `apply_modifiers(ob)` Freeze an object's modifiers (bevel, booleans, lathe, smooth) into its mesh, so cut faces exist as real faces for UVs, baking and export.
- `uv_box(ob, size=1.0)` Box UVs at real size: 1 metre of surface = `size` UV units, each face projected along its main axis.
- `bake(ob, folder, size=1024, samples=16, margin=8)` Bake whatever the object's materials do (procedural nodes, a graded or box-projected texture, several materials) into three image files on one fresh UV map: base colour (sRGB), roughness and normal (Non-Color, OpenGL like glTF), then give the object one image material that every tool can read.
- `export_glb(objs, path, tex='JPEG', quality=88, max_tex=None, draco=False)` Write a GLB of these objects only, modifiers applied, Y-up.
- `bevel(ob, width=0.002, segments=3, angle=30)` Real edges catch light.
- `smooth(ob, angle=30)` (no note)
- `lathe(name, profile, steps=128, thickness=0.0, subdiv=1, mat=None)` A turned object (mug, cup, bowl, vase, bottle, lamp base) from its half profile: a list of (radius, height) points in metres from the bottom centre outwards and up, spun round Z.
- `tube(name, points, radius=0.006, mat=None, resolution=12)` A smooth tube along points (a mug handle, a cable, a pipe): a bezier curve with a round bevel.
- `reflection_card(name, location, target=(0, 0, 0), size=(0.3, 1.0), strength=8.0, k=6000)` An emissive card that glossy surfaces reflect as a clean long highlight, invisible to the camera and casting no shadow: the studio trick that describes the shape of glass, metal and glaze (Cycles).
- `shadow_catcher(size=4.0)` A floor that shows only shadows (and reflections) on a transparent render, for compositing over a photo or a colour later (Cycles; render with rgba=True).
- `import_model(path, height=None, name=None, col=None, width=None)` Import GLB/GLTF/FBX/OBJ/STL/PLY/USD, join nothing, and return (root, meshes): an empty that holds the whole import (move, turn and scale the model through it) and its mesh objects (for bounds, materials, qa).
- `backdrop(width=6.0, depth=6.0, height=4.0, radius=1.0, mat=None)` An infinite studio sweep (cyclorama): floor curving up into a wall, no horizon line.
- `kelvin(k)` RGB of a colour temperature (1000-12000 K), for lights: 2700 a lamp, 4000 neutral, 5600 daylight, 7500 shade.
- `look_at(ob, target)` (no note)
- `area_light(name, location, target=(0, 0, 0), size=1.0, power=200, k=5600, shape='RECTANGLE', size_y=None, spread=180)` A soft box.
- `point_light(name, location, power=50, k=2700, radius=0.05)` (no note)
- `studio_lights(subject_size=0.3, centre=(0, 0, 0.15), key=1.0, warm=False)` Product three-point: a big soft key 45 degrees front-left and above, a fill on the other side at about a quarter of the key, a rim behind to separate the shape from the backdrop.
- `world_colour(rgb=(0.05, 0.05, 0.05), strength=1.0)` (no note)
- `world_hdri(path, strength=1.0, rotation_deg=0.0, visible=True, backdrop='#1a1a1a')` Light the scene with an HDRI (.hdr/.exr).
- `world_sky(sun_elevation_deg=35, sun_rotation_deg=0, strength=1.0)` A physical daylight sky (outdoors without an HDRI).
- `camera(location=(0, -1, 0.3), target=(0, 0, 0.1), lens=85, sensor=36, fstop=None, focus=None, name='Camera')` A camera aimed at a point.
- `focus_front(cam, ob, depth=0.0)` Focus on the object's surface nearest the camera (plus `depth` metres into it), not its origin: an origin at the base centre puts the front of a product out of focus at f/4.
- `frame(cam, objs, margin=1.3, direction=None, target=None, turning=False)` Move the camera along its view (or along `direction`) until the objects' outline fits the frame: the subject spans 1/margin of the frame's tighter side (margin 1.3: about 77%; 1.5 leaves room for text or a move).
- `fcurves(ob)` Every F-curve of an object's action, in the old flat layout and the layered actions of 4.4+.
- `ease(ob, interpolation='BEZIER', easing='AUTO', handle='AUTO_CLAMPED')` Set every key: LINEAR for loops and turntables (constant speed, no stop), BEZIER with ease in/out for moves that start and stop like a real camera operator.
- `key(ob, frame, **values)` key(ob, 1, location=(0,0,0), rotation_euler=(0,0,0), scale=(1,1,1))
- `turntable(ob, frames=120, turns=1.0, start=1, axis=2)` Spin an object (or an empty parent) `turns` times at constant speed; the last frame matches the first for a seamless loop (frame_end = start + frames - 1).
- `wave(ob, prop, index, amount, frames, start=1, cycles=1, phase=0.0)` A loop-safe sway: adds amount * sin() to one channel (prop "location" / "rotation_euler", index 0-2) over `frames`, keyed every frame, `cycles` whole waves per loop, so the last frame flows into the first.
- `orbit_camera(cam, target=(0, 0, 0), radius=1.0, height=0.3, frames=120, degrees=360, start=1)` A camera orbit around a point, as an empty parent turning: the camera keeps its lens and aim.
- `clay_pass()` Plain grey clay under the scene's own lights: shapes and light only, the cleanest control for a video or picture model that must keep form and camera but invent the materials.
- `depth_pass(near, far, inverse=True)` Depth as grey, near = white, far = black, over ONE fixed range (metres from the camera) for the whole clip so values never pump between frames.
- `normal_pass()` Camera-space normals as colour (the usual normal-map control: x red, y green, z blue, mapped 0-1).
- `depth_range(cam, objs, pad=0.05)` near/far (metres) that cover the objects from this camera, for depth_pass.
- `essentials_group(name, kind='compositing')` Append a node group that ships with Blender (5.2+ Essentials): compositing 'Film Grain', 'Vignette', 'Sensor Noise', 'Split Toning', 'Tune Image'; geometry 'Scatter on Surface', 'Randomize Transforms'.
- `post(grain=0.0, vignette=0.0)` The last few percent, in the compositor: film grain 0.04-0.08 (visible only at full size; 0.15+ reads as noise and washes the picture out) and a vignette 0.4-0.6 (draws the eye to the centre).
- `blockout(assignments)` Flat, distinct colours for a grey-box previs: {object: "red", ...}.
- `playblast(folder, start=None, end=None, percent=50, engine='WORKBENCH')` A fast reference clip of the blocking (seconds per shot, not minutes): Workbench flat colours with a little cavity and shadow, or EEVEE.
- `camera_path(cam, points, target, frames, start=1, ease_ends=True, offset=(0, 0, 0), set_range=False)` Put the camera on an editable path (a bezier through `points`) that it travels over `frames`, always aimed at `target` (an object or a point).
- `cuts(shots, end=None, movers=())` Hard cuts between cameras: shots = [(camera, first_frame), ...] in order.
- `in_frame(objs, frames=None, margin=0.0)` Which objects leave the camera's frame, and on which frames (any part of their box outside the picture; `margin` is a share of the frame kept clear).
- `drop(ob, start, height, slow=1.0, bounces=2, restitution=0.35)` A ballistic fall onto the object's current spot from `height` metres above, starting at frame `start`, timed by real gravity: at real speed a 20 cm drop lasts only about 6 frames at 30 fps, so slow=0.25 gives a 4x slow motion rendered at its true time step (never interpolate afterwards).
- `wrap_label(ob, image_path, z0, height, body=None, turns=1.0, rotation_deg=0.0, label_rough=0.3)` Print a label image round a can, bottle or jar (an object turned round Z): the image wraps `turns` times round the body, from height z0 for `height` metres (object space); above and below it the body material shows (default brushed aluminium).
- `handheld(cam, amount=0.3, speed=1.0)` Subtle handheld sway: noise on the camera's rotation (degrees-scale `amount`, 0.2-0.5 reads as a person, over 1 looks shaky).
- `light_link(light, only=None, exclude=None)` Light only some objects (`only`) or everything but some (`exclude`): a rim that must not hit the backdrop, a strong key that washes out a glossy floor.
- `qa(objs, floor_z=0.0, tol=0.002, round_trip=False)` Checks a delivered or imported model in numbers: on the floor or floating, unapplied or negative scale, open or non-manifold edges, inside-out parts, empty material slots, data maps tagged as colour, missing texture files, triangle count.
- `check(path, data=False)` Numbers to read beside your own look at the picture: mean brightness, share of near-black and clipped pixels.
- `save_blend(path, pack=False)` Save the scene.
- `render_audit(animation=None)` Read an opened .blend the way a render artist would before pressing Render: engine and device, samples and noise, denoiser, colour view, size, frame range and rate, output, camera, missing files, hidden-but-rendering surprises.
- `is_animated()` True when anything in the scene moves over time: keyed objects, cameras, lights, materials, the world, shape keys, or a timeline camera switch.
- `time_frame(frame=None, folder=None)` Render one frame at the file's own settings and return (seconds, path), so the whole job can be estimated (seconds x frames) and told to the user before it starts.
- `edge_chips(ob, size=0.02, density=14, angle=50, depth=0.6, seed=0, break_mat=None, skip_floor=True)` Knock real chips out of an object's sharp outer edges, so its outline breaks the way worn stone, concrete or old wood does (wear painted in the shader never touches the silhouette).
- `sun_direction(lamp)` The way a sun lamp's light travels, from its rotation (not matrix_world, which is stale until the depsgraph updates, so a ray cast right after turning the lamp would aim at the old sun).
- `sun(elevation_deg=30, azimuth_deg=210, strength=15.0, angle_deg=0.53, k=5000, name='Sun')` A real sun: a sun lamp `elevation_deg` above the horizon, from compass `azimuth_deg` (0 = from +Y, 90 = from +X), `strength` W/m2 with the sun's own size `angle_deg` (0.53: a crisp edge that softens with distance, as a real one does).
- `sun_reaches(lamp, points, ignore=())` Whether the sun reaches each point (a ray cast from it toward the sun).
- `leaf_canopy(sun_dir, target, distance=1.5, spread=1.2, count=800, seed=7, clear=None, clear_r=0.0, leaf=(0.035, 0.07), name='Leaf canopy')` A tree out of shot whose dappled shadow falls over `target`: hundreds of real leaf shapes in 3D (pointed ovals `leaf` metres long, in 14 clumps with gaps between, each tilted at its own angle), a loose layer `spread` metres across, square to the sun, `distance` metres up the sun's ray from `target`.
- `relief_patch(name, x0, x1, z0, z1, y, height_map, size_m, depth=0.015, step=0.004, mat=None)` Real relief where the camera sees it: a grid in a wall's plane (XZ, its face toward -Y, at `y`) every `step` metres, pushed out up to `depth` metres by a scan's height map, with UVs in the wall's own metres over the scan's tile size `size_m`.
- `smudge(mat, amount=0.1, scale=3.0)` Hands and weather on a painted or coated surface: its roughness drifts by +-`amount` over patches 1/`scale` metres wide.
- `powder_coat(name, base='#2a2c2f', rough=0.52, peel=0.9, tone=0.06)` Powder-coated metal (door frames, railings, fixtures): paint, not bare metal.
- `screen_box(cam, objs, size=None)` The objects' box in the picture, in pixels (x0, y0, x1, y1), y from the top; for bm.clipped and crops.
- `clipped(path, box=None, mask=None, level=250)` Burnt pixels on the product: those whose every channel is at least `level` (of 255), inside `box` (pixels, from bm.screen_box) or where `mask` (a bm.mask_pass picture, white = product) is white.
- `tile(col, row, n=2, overlap=0.06)` Render only tile (col, row) of an n x n grid, cropped (border render), each overlapping its neighbours by `overlap` of the frame; col 0 is left, row 0 is top.
- `stitch(paths, out, width, height, n=2, overlap=0.06)` Join the tiles bm.tile() rendered into one width x height picture, blending each overlap linearly so no seam shows (the denoiser differs a little at each tile's edge).

## kit.cam

- `ease(t, kind='smooth')` 0-1 to 0-1.
- `place_at(c, dist, az, el)` A point `dist` from c.
- `hero(objs, lens=85, az=-25, el=8, fill=0.62, fstop=8, at=(0.5, 0.48), roll=0.0, focus=None, name='Camera', floor=0.004)` The still that sells: the subject spans `fill` of the frame's tighter side with its middle at `at` (0-1, from the bottom left), focus on its nearest face.
- `at(cam, u, v, dist)` The world point `dist` metres in front of the lens that lands at picture (u, v), 0-1 from the bottom left: for placing a background lamp, a tree, a second product by where it should be seen.
- `focus_on(cam, objs, spot=None, frame=None)` Focus on a point (Vector), a spot of the product's box on screen ((u, v)), or its nearest face (None).
- `blur_mm(cam, dist)` The blur disc on the sensor (mm) of something `dist` metres away.
- `drive(cam, start, frames, path, aim, focus=None, lens=None, roll=None, hand=0.0, seed=0)` Key the camera on every frame.
- `push_in(cam, objs, start, frames, amount=0.3, to=None, kind='smooth', hand=0.0)` Closer by `amount` of the distance, ending on `to` (a point; the centre by default).
- `arc(cam, objs, start, frames, degrees=35, rise=0.0, closer=0.0, kind='smooth', hand=0.0)` Part of an orbit: 25-45 degrees shows form and lets reflections travel; a full turn is a turntable.
- `slide(cam, objs, start, frames, amount=0.5, kind='drift', hand=0.0)` A lateral dolly with the lens square on: the foreground runs past, the background crawls.
- `crane(cam, objs, start, frames, el0=62, el1=6, kind='settle', closer=0.12)` From above down to the product's own level: the plan first, then the presence.
- `skim(cam, objs, start, frames, p0, p1, dist=0.35, normal=None, kind='drift', fstop=5.6, lens=100)` A macro run along the surface from point p0 to p1 (use light.pick to choose them), `dist` subject sizes off it, slightly leaning into the direction of travel; focus rides on the surface.
- `rack(cam, start, frames, near, far, at=0.45, take=0.8)` Pull focus from one point to another without moving: `take` seconds, starting at share `at` of the shot.
- `pull_out(cam, objs, start, frames, detail, close=0.22, kind='settle')` Opens on a detail so close that nobody can name it, then backs away to the hero framing the camera has now.
- `rise_over(cam, objs, start, frames, drop=0.9, kind='settle')` Starts below the edge of the table (or behind a foreground), rises until the product stands there.
- `snap_ramp(cam, objs, start, frames, degrees=110, closer=0.45)` The advert's signature: whips round, hangs on the product, leaves.
- `reveal_light(lights, start, frames, order=None, gap=0.18, rise=0.5, kind='smooth', final=1.0, head=0.12)` The product comes out of the dark: lights fade up one after another.
- `dim(lights, frames, level)` Key any lamp or light card over time: level(f) gives 0-1 of the brightness it has now.
- `sweep_light(light, objs, start, frames, az0=-110, az1=80, el=30, dist=1.8, kind='smooth', cam=None, span=None)` Carry one long softbox round the product: the highlight crosses it while the camera barely moves.
- `wipe(ob, cam, start, frames, axis=None, kind='smooth', travel=2.2)` Something close to the lens (a panel, a leaf, a hand of cloth) slides off and uncovers the shot.
- `grain(cam, objs)` Do the scans have enough pixels where the lens is sharp? For the ground just in front of the product: image pixels per metre against the scan's.
- `coverage(cam, objs, details=((0.4, 0.75), (0.6, 0.3)), start=1, seconds=(1.6, 1.6, 1.3, 3.0), side=1, close=0.27, hand=0.0)` One finished still becomes a four-shot film with hard cuts: a macro of the first detail, a low medium from the other side, a macro of the second detail from above, then the hero framing, held longest.
- `audit(cam, objs, start, frames, step=6)` What a board would show, in numbers: does the product leave the frame, does the lens pass through anything, does it look past the edge of the set (past_set: share of the frame that is bare world; right outdoors only), how much of the frame it spans, how far the picture really moves.
- `cut_list(shots, lights=None, streak=None, apart=1000)` Several cameras in one set, each shot in its own block of frames, so motion blur and keys never cross a cut. shots: [{'sec': 1.5, 'lens': 100, 'fstop': 22, 'move': f}]; f(t), t 0-1, returns {'at': (az, el, dist), 'aim': (x, y, z)} and, when wanted, 'roll' (degrees), 'light': {name: level} (names of `lights`; one left out is off), 'streak': s (slides the card `streak`, see `light.streak`), 'focus' (metres), 'set': g, where g(frame) keys anything else.
- `render_cuts(rows, folder, every=1, lane=0, lanes=1, only=None)` Render a `cut_list` to 0001.png, 0002.png ... in film order.

## kit.reveal

- `assemble(objs, start=1, frames=70, spread=0.55, lift=0.25, turn=28.0, order='up', overlap=0.62, last=(), seed=0, centre=None)` An exploded view that closes.
- `slices(ob, n=5, face=None, crumbs=0.1)` Cut a closed solid (a turned bowl, a stone, a loaf, a soap) into n level rings with their own cut face; the original is left alone and hidden by `stack` until the end.
- `stack(rings, ob=None, start=1, frames=52, gap=0.2, spin=320.0)` The rings hang apart, turning against each other, and land one after another; the untouched original takes over on the frame after the last landing.
- `daybreak(sun, start=44, frames=26, night=0.02, sky=0.1, swing=44.0, low=19.0)` The set waits in near dark; then the sun comes up to full while its shadows sweep round to where the still had them.
- `spray(at, out, start, n=220, speed=0.35, slow=8.0, spread=0.65, size=(0.0002, 0.0011), area=0.004, more=0, mat=None, end=None, seed=0)` Water thrown from the point `at` towards `out` at frame `start`: beads on real ballistic paths, stretched along their flight.
- `steam(at, r=0.028, height=0.16, density=1.0, speed=0.1, slow=2.0, lean=(0.0, 0.0), start=None, end=None, seed=0)` Steam off a cup, a kettle's spout, a plate: thin curling threads that rise, widen and dissolve.

## kit.cast

- `raw_to_glaze(name='Glaze', base='#f1eee8', raw='#e3e0d9', tongues=0.017)` `shade.porcelain` over raw clay with a front between them that runs in long tongues with a thick lip.
- `run(front, height, frame)` Key the glaze front: above the piece's top it is all raw, below its foot (by the tongues' length) all glazed.
- `plaster(name='Mould plaster', base='#e9e6df')` Cast plaster: dead matt, a few pin holes, a faint cloudiness.
- `mould(form, wall=0.021, head=0.018, mouth=0.0125, mat=None)` A plaster block round a closed solid `form`, cut in two at its middle (they part along X), with a pouring mouth on top. wall: plaster round it; head: height above it; mouth: the opening's radius.
- `part(halves, gap, frame)` Key both halves `gap` metres away from the seam.
- `pour(halves, r=0.0016, height=0.17, mat=None)` Liquid clay for a mould from `mould`: the pool in its mouth and a stream that swells and thins as it falls.
- `level(slip, z, frame, sec)` Key the pool and the stream's foot at height z, `sec` seconds into the pour: the ripples spread and the stream falls.
- `show(objs, on, frame)` Key objects in or out of the render: the mould belongs to three shots, the slip to one.

## kit.camp

- `enamel(name, base='#3c4a3a', under='#a89c84', rough=0.38, worn=1.0)` Paint on metal: orange peel, gloss that drifts, chips and rubbed edges that show the steel.
- `lantern(colour='#3c4a3a', metal='#8d877c', trim='#b08a4e', grip='#8a5a32', power=7.0, k=2300, on=True)` A small rechargeable camping lantern, 23 cm to the top of its handle, on z = 0: painted body and cap, glass globe, a cage of six bent wires and two hoops, warm filaments that really light the place, a knurled dimmer, a port flap.
- `solid(objs)` Only the meshes and curves of a list: what a camera frames, a meter reads and bm.qa checks.
- `rest(ground, r, x=0.0, y=0.0)` The height at which a foot of radius r comes to rest on an uneven thing (a boulder, a log) at (x, y): most of its edge touches, the high grains bite in a millimetre.
- `moonlit(n, strength=1.3, sky=0.16, fade=0.55, wash=1.0)` Night over a kit.nature place: a low blue moon from behind, a sky that is nearly off, moonlight falling far back so the dark is blue and deep instead of a black card, and leaves that lose their colour (gold leaves read as day).
- `fire(cam, u=0.13, dist=6.0, embers=9, seed=0, power=9.0)` A campfire far behind the product: a few flames of different size and heat and sparks above them, only light, for the lens to melt into discs of different brightness.
- `tent(cam, u=0.82, dist=5.2, w=1.05, h=0.78, deep=1.3, turn=24, colour='#e0701c', level=1.0, seed=0)` A ridge tent lit from inside, for the soft distance: cloth that sags between its poles, brighter near the lamp in it, dark seams, a door half open, guy lines, light spilled on the ground at its foot.
- `spill(at, r=0.36, power=0.6, k=2100, seed=0)` The product's own light on the ground round it: hidden lamps for the bounce that the edge of a stone or a table cuts off.
- `cards(at, moon=1.0)` Three small helpers a night portrait of a lamp needs: a cool fill from the front left, a thin moon rim from behind on the right, a faint warm card low in front so that dials and print can be read.

## kit.light

- `size_of(objs)` (no note)
- `softbox(name, loc, target, w, h, strength=10.0, k=5600, edge=0.35, hot=0.0, grad=None, camera=False, shadow=False, only=None)` An emitting card that glossy things reflect as a real softbox.
- `unmirror(ground, lights=None)` Take the lamps out of a glossy floor.
- `flag(name, loc, target, w, h)` A black card: draws the dark edge that separates glass or chrome from its background.
- `pick(cam, u, v, objs=None)` The surface under a spot of the frame (u, v from 0 to 1, left to right and bottom to top): (point, normal, object), or None.
- `aim_reflection(cam, point, normal, dist)` Where a card must stand so the lens sees it mirrored at this point.
- `highlight(cam, objs, u, v, w, h, dist, strength=12.0, name='Highlight', **kw)` Put a softbox's reflection at a chosen spot of the product: u, v are inside the PRODUCT's own box on screen (0.3, 0.6 = left of the middle, a little high).
- `screen_box(cam, objs)` The objects' box in the frame, 0-1, y upwards.
- `meter(cam=None, objs=None, mid=0.18, high=None, scene=1.5, keep=0.0, width=192, spp=24, apply=True)` A light meter: renders a thumbnail in linear light and sets the scene exposure.
- `ratio(cam, objs, lights)` Each light's own level on the product, in stops under the strongest: the honest key-to-fill ratio.
- `rig_gloss(cam, objs, k=5600, side=-1, contrast=1.0, rim=1.0)` Lacquer, gloss plastic, painted metal, screens.
- `rig_glass_dark(cam, objs, k=5600, strength=14.0, glow=0.0)` Dark-field glass and liquid: a dark set, light only from the two sides and behind, so every edge draws itself in light.
- `rig_glass_bright(cam, objs, k=5600, strength=6.0)` Bright-field glass: a lit background just wider than the frame, black flags outside it that draw dark, crisp edges, a weak front strip so labels read.
- `rig_metal(cam, objs, k=5600, strength=8.0, warm=0)` Polished and brushed metal: metal shows only its room, so build one: a wide overhead tent with a falloff, a side card, and a black flag for the dark line that says 'metal'.
- `rig_matte(cam, objs, k=5200, side=-1, hard=0.4, fill=0.12)` Matte plastic, ceramic, paper, fabric, food: there is no reflection to shape, so shape the shadow.
- `window(loc, target, w=1.1, h=1.4, strength=40.0, k=5800, bars=(2, 3), bar=0.045, sun=None, curtain=0.0)` A window as a light: a soft sky pane, glazing bars that cut real shadows, and, if `sun` = (elevation, azimuth, strength), direct sun through it, or just a strength: then it is aimed through the opening at the target.
- `gobo_leaves(sun_dir, target, distance=1.2, spread=1.0, count=260, clear=None, clear_r=0.1, seed=3)` Leaf shadows across a set: the quickest way to put a studio product somewhere.
- `sky(kind='golden', azimuth=120, strength=1.0, haze_=2.5)` A physical outdoor sky by time of day.
- `place_photo(aid, turn=0.0, strength=1.0, visible=True, backdrop='#1a1a1a')` Light, reflections and a blurred background from a real place: a 360-degree photo (HDRI) in the local library.
- `practical(loc, k=2400, power=12.0, radius=0.03, shade_col=None)` A lamp that belongs to the scene (bulb, candle, sign).
- `haze(size=8.0, density=0.02, centre=(0, 0, 1), aniso=0.55, colour=(1, 1, 1))` Air that shows the beams.
- `rig_white_glaze(objs)` White glazed ceramic on a dark set, so it reads as ceramic and never as metal: a soft light on the body that the glaze does not mirror, and one thin hard-edged card that only the glaze sees.
- `streak(card, eye, aim, s=0.0, normal=(0, -1, 0), dist=0.55)` Stand a thin card where the face at `aim` mirrors it into a lens at `eye`; s slides it sideways, so a line of light crosses the glaze (about -.13 to .13, off to off).

## kit.sets

- `grid(name, x0, x1, y0, y1, step, height, mat, uv=True)` A height field from a numpy function height(X, Y) -> Z, UVs in metres.
- `fbm(X, Y, octaves=5, seed=0, gain=0.5)` Smooth fractal noise on arrays, 0-1, one feature per unit.
- `table(mat, wall=None, w=1.6, d=0.75, thick=0.032, front=0.3, wall_gap=0.0, boards=0)` A table top at z = 0 with a real front edge, and a wall behind it.
- `cloth(w=0.6, d=0.5, loc=(0, 0, 0.1), over=(), mat=None, n=110, frames=70, crumple=0.06, seed=0, turn=12, stiff=3.0, slack=0.16)` A real cloth drop: a sheet falls crumpled over the table and whatever stands in `over`, then is frozen as a mesh with UVs in metres (shade.weave needs them).
- `podium(kind='steps', mat=None, s=0.12)` Plinths for a hero.
- `slate(w=0.3, d=0.21, t=0.018, mat=None, seed=4, layers=7)` A split slab: crisp ledges round the broken edge, a cleft top with thin steps, flat in the middle for the hero.
- `tile_wall(y=0.45, x=(-0.7, 0.7), z=(0.0, 0.75), tile=(0.15, 0.075), grout=0.003, colour='#e4ded0', bond=0.5, seed=0, hand=1.0)` A kitchen splashback: glazed tiles set by hand, each a hair out of plane, so every one catches the window differently.
- `shelf_blur(y, z=0.0, width=1.8, seed=0, palette=('#8a6a4a', '#5d6b5a', '#b9a88c', '#3f4a55', '#a4563a', '#d8cfbf'))` What stands far behind a kitchen or living-room table, meant to be out of focus: shelves with jars, books, bowls and a plant.
- `boards_floor(w=5.0, d=5.0, bw=0.14, mat=None, seed=0, y0=-1.0)` Floorboards laid in staggered lengths, each its own piece of wood, hairline gaps, sub-millimetre steps.
- `ripple_sand(x0=-0.9, x1=0.9, y0=-0.5, y1=2.2, step=0.004, amp=0.006, wave=0.075, dent=(), mat=None, seed=0)` Wind-rippled sand: crests that fork and wander, steep on the lee side, a dent and a pushed-up rim round anything that stands in it (dent = [(x, y, r)]).
- `dunes(y=3.0, depth=60.0, width=90.0, mat=None, seed=0, amp=2.6)` The far ground of a desert: long dunes with one sharp crest each, fading by themselves in the sky's light.
- `shallow_water(x0=-1.2, x1=1.2, y0=-0.6, y1=2.6, step=0.006, level=0.0, rings=(), amp=0.0012, seed=0, tint=(0.75, 0.9, 0.9))` Still water a hand deep: a real surface with small wind chop and circles round what stands in it (rings = [(x, y, strength)]).
- `stones(X, Y, cell, seed=0, fill=0.8, tilt=0.35)` Worley cells as embedded stones: 0-1 height with flat tops, crisp shoulders, each its own level and tilt.
- `road(x0=-0.55, x1=0.55, y0=-0.75, y1=0.75, step=0.0011, puddles=0.5, seed=0, relief=0.0032, wet=0.9, clear=None)` A close piece of road in real relief: stones of three sizes in binder, long dips, and true puddles, a flat sheet of water that the road rises out of (so its edge follows every stone).
- `street_night(wet=0.9, seed=0, depth=26.0, near=-2.0, clear=(0, 0, 0.17), signs=('#ff5a36', '#ffb347', '#49b6ff', '#ff3d77', '#7dffcf'))` A wet road at night, seen from close to the ground: puddled asphalt, a kerb, and a street that is only light (shop fronts, lamps, tail lights) far enough back to melt into discs.

## kit.snow

- `material(name='Snow', glint=1.0)` Snow: white that light travels through (blue goes furthest, so hollows turn blue), a grain of crystals, and here and there a crystal face that throws the sun back.
- `field(clear=0.045, at=(0, 0), drift=1.0, seed=0, mat=None, reach=60.0, rim=0.01)` The snow, 1 mm fine at the product and coarse far away.
- `crumbs(n=40, r0=0.05, r1=0.22, size=(0.001, 0.0062), at=(0, 0), seed=0, keep=None)` Broken crust lying about, most of it close to the product and most of it small.
- `dusting(target, n=900, size=(0.0002, 0.0009), seed=0, level=0.55)` Snow that settled on the product: grains on every face of `target` (one mesh) that looks up more than `level`, thicker where it is flat.
- `firs(n=24, near=9.0, far=34.0, width=16.0, height=(3.0, 7.5), seed=0, load=0.55)` A line of firs behind the field, snow on their boughs (load 0-1).
- `fall(start, end, n=420, box=(0.9, 2.6, 0.75), at=(0, 0.45), speed=0.3, size=(0.0007, 0.002), wind=(0.1, 0.0), cam=None, seed=0)` Falling snow for a clip: ragged flakes drifting down through a box (wide, deep, high) round `at`, each with its own sway and turn.

## kit.room

- `beam(name, p0, p1, w0, d0, w1=None, d1=None, r=0.012, mat=None, side=(1, 0, 0))` One wooden member from p0 to p1: rounded rectangle section, tapering from w0 x d0 to w1 x d1, softened ends.
- `cushion(name='Cushion', w=0.6, d=0.6, t=0.15, mat=None, pipe=None, sag=0.02, puff=0.27, square=0.03, seed=0, n=120)` A filled cushion lying flat, its middle at the origin: two faces on a piped seam, creases running in from the seam, a sat-in hollow (sag).
- `rug(w=1.9, d=1.35, at=(0, 0), mat=None, fringe=0.05, seed=0, turn=0.0)` A flat-woven wool rug: edges that wander a few millimetres, a slight lift here and there, a tasselled fringe on the two short ends (fringe = its length, 0 for none).
- `curtain(x0, x1, y, height=2.6, mat=None, folds=5.3, depth=0.045, seed=0)` A hanging linen curtain from x0 to x1 in front of the wall at y, pleated, loose towards the hem.
- `picture(x, z, y, w=0.42, h=0.54, image=None, wood=None, mount='#e8e2d4', colours=('#a8603f', '#6d715c'))` A framed picture on the wall at y, its middle at (x, z), hanging a hair out of level.
- `side_table(at=(0.7, 0.22), r=0.23, h=0.5, wood='#82583a')` A round top on three splayed legs.
- `lounge_chair(wood='#82583a', cloth='#d3c3a6', seed=4, on_rug=True)` An open-armed lounge chair with loose cushions, 0.77 wide, facing -Y: posts, rails, slats, plugged arms.

## kit.textile

- `strands(name, pts, radius, mat)` Many short yarns as one hair object from pts, an array (count, points each, 3); radius: metres, tapering to the tip.
- `stitches(path, normals, mat, pitch=0.0034, r=0.00036, name='Stitches')` Saddle stitching along a path on a surface: separate slanted threads that dive at both ends, evenly spaced by length.
- `towel(colour='#e6dfd2', w=0.34, d=0.27, layer=0.0115, pile=0.0036, density=95, border=True, brand='', seed=0)` A terry towel folded in half twice, its round fold to the front (-Y): one sheet that wraps the inner fold, yarn loops standing on it, a flat woven border across the top, a sewn name tag at the side.
- `towels(colours=('#e6dfd2', '#b9ad97', '#7f8a78'), brand='NAME', seed=0, **k)` A stack of folded towels, bottom first, each set down a little off the last.
- `knit(colour='#d9cdb8', w=0.3, d=0.25, layer=0.012, gauge=0.0066, yarn=0.0015, rib=0, brand='', heather=0.35, fuzz=90, seed=0)` A folded piece of knitwear: every stitch is a loop of yarn passing through the one below it, with stray fibres on top.
- `knits(colours=('#d9cdb8', '#5b6652'), brand='NAME', seed=0, **k)` A stack of folded knitwear, bottom first.

## kit.bake

- `cookie(r=0.043, h=0.015, chunks=14, salt=26, seed=0, base='#c79a60', crust='#85532b', dough=None, choc=None)` One chocolate-chunk cookie: a crust that split as it spread, a browner rim, chunks sunk in the dough with the dough risen round them, flakes of salt.
- `cookies(n=5, seed=0, r=0.043, h=0.015, lean=True, crumbs=70, **k)` A stack of n cookies, each its own, the last one leaning against the stack; crumbs on the table.

## kit.shoe

- `runner(knit='#d8d2c4', accent='#c8572e', sole='#d9d3c5', rubber='#2b2b2b', lace='#e9e4d8', brand='NAME', gauge=0.0024, seed=0)` A runner with a knitted upper: every stitch a pair of twisted yarn legs, denser and in the accent colour at heel and toe line; foam midsole with a moulded groove, rubber outsole, flat woven laces tied in a bow.

## kit.kitchen

- `smooth_path(pts, n=120)` A Catmull-Rom curve through points, evenly spaced.
- `sweep(name, path, size, mat, sides=40, square=1.0, close=True)` A bar along a path in the XZ plane.
- `kettle(colour='#1f2123', brand='NAME', grip='#6e4526', metal=(0.7, 0.69, 0.67), base=True, bare=False, ink='#d9d4c8')` A swan-neck pouring kettle, 0.9 l: coated steel body (bare=True: brushed steel), rolled foot and rim, thin tapering spout welded low on the body with a cut lip, strap handle with a wooden grip, lid with a wooden knob and a steam hole, a flat electric base with a dial and a cord.

## kit.bag

- `satchel(colour='#8a4b25', edge='#3a1d10', thread='#d9c39a', brass=(0.83, 0.62, 0.32), brand='NAME', w=0.25, h=0.178, d=0.082, seed=0)` A structured top-handle bag: soft boxy body, a flap that rolls over the top, saddle-stitched and edge-painted, a rolled handle on brass loops, a turn lock, a blind-stamped name.

## kit.nature

- `fbm(x, y, octaves=4)` (no note)
- `leaf_plan(sp, t, s)` The flat outline, 1 long: t along the midrib, s -1..1 across.
- `dry_leaf(g, sp)` One fallen leaf, 1 long, with its own curl, cup, wave and stalk.
- `wood(clear=0.05, log=True, leaves=1300, moss=1.0, palette=None, wet=0.0, haze=0.012, sun_el=24, sun_az=40, trees=150, tone=(0.34, 0.4, 0.42), seed=11)` An autumn woodland floor round the origin, seen along +Y from low down (el 2-20).
- `sun(n, strength=13.0, k=4300, size=0.7, sky=0.8)` The sun the wood was built for, plus the cool light of the sky through the crowns.
- `wind(strength=1.0, speed=0.5, heading=70)` Air through the plants, for clips: gusts travel across the grass and every plant answers a little late.
- `stand(objs, n, sink=0.005, turn=0.0, tilt=('X', -1.8))` Stand a product at the origin on the litter: at the height most of its foot rests on, pressed in `sink`, and a little off plumb: nothing stands dead upright on leaves or grass.
- `boulder(size=(0.26, 0.2, 0.12), seed=0, base='#7d766b', lichen=0.5, moss=0.4, top=True, detail=7)` A weathered block of stone: broken along a few planes, bedded in thin ledges, worn round at the edges, with lichen on top and moss low down.
- `meadow(clear=0.05, height=0.11, density=1.0, dry=0.24, flowers=170, petal='#f3efe4', eye='#d79a12', second='#e8c01c', haze=0.004, sun_el=22, sun_az=40, ...)` Grass round the origin, seen along +Y from low down, trees far behind.

## kit.props

- `mesh(name, verts, faces, mat=None, smooth=True, uv=None)` An object from points and faces, linked to the scene; uv: one (u, v) per point.
- `place(objs, loc=(0, 0, 0), turn=0.0, tilt=None, rest=False)` Move, turn (degrees round Z) and optionally tilt (axis, degrees) a whole product about its own origin.
- `model(aid, height, loc=(0, 0, 0), turn=0.0)` A CC0 model from the local library as dressing, at its real height in metres.
- `outline(w, d, r, n=10, power=None)` A rounded rectangle (or a superellipse with `power`) as points, anticlockwise.
- `loft(rings, cap=True, flip=False)` Vertices and faces through equal-length rings of 3D points.
- `slab(w, d, h, r=0.004, edge=0.0015, z=0.0, n=10, seg=6, power=None)` Rings of a rounded box with a soft edge top and bottom: the honest shape of a cap, a block, a phone, a book.
- `block(name, w, d, h, r=0.002, edge=0.0015, mat=None, z=0.0, power=None)` A box with rounded corners (r, seen from above) and softened edges: width X, depth Y, height Z, standing on z, centred on x/y.
- `lathe(name, profile, mat=None, steps=160, subdiv=2)` Turn a profile [(r, z), ...] smoothly round Z.
- `revolve(name, profile, mat=None, steps=160, sharp=50)` Turn a profile exactly as given; corners over `sharp` degrees stay crisp.
- `rounded(pts, k=6)` The same profile with a smooth curve through its points: for shoulders and domes, where few points show facets.
- `label(r, z0, z1, arc=0.108, image=None, lines=(), paper='#eadbb6', ink='#2a2c1c', cx=0.0, hand=1.0)` A paper label glued on a round body: a real sheet with an edge, fibres and a little cockle, that ends before the back.
- `bottle(tint='#2c6b2a', density=250, oil='#a9ad18', oil_density=40, label_image=None, brand='NAME', lines=None, r=0.0322, h=0.28)` A wine or oil bottle: thick moulded glass, liquid to the neck, cork, paper label.
- `olive(s=1.0, seed=0, base=None)` One olive lying on its side, its foot at the origin: uneven, dimpled, freckled, with a stem scar and a dull bloom.
- `beans(n=14, area=(-0.08, 0.08, -0.08, -0.03), seed=0, base='#4a2a18', avoid=())` Roasted coffee beans, loose and in twos: domed back, flat face with its crooked crease, every one different.
- `bag(film='#2b2622', brand='NAME', lines=None, image=None, ink='#e9dcc4', label=None, valve=True, foil=False, lumps=0.35, w=0.125, h=0.205, d=0.068, ...)` A filled bag (coffee, tea, snacks, pet food): simulated film, crimped seal, a valve.
- `text(body, size, mat, loc=(0, 0, 0), rot=(90, 0, 0), font=None, wrap_r=None, spacing=1.0, extrude=0.0, align='CENTER')` Print on a product.
- `stick(prints, body, lift=5e-05, along=None)` Lay print on the real surface of its product: a gap of a tenth of a millimetre already throws a double image.
- `dust(target, n=260, area=None, seed=0, size=(6e-05, 0.00028), fibres=6, colour='#cfc8bc')` The specks and two or three lint fibres that every real surface has.
- `perfume(tint='#d9963f', cap='black', brand='NAME', line='eau de parfum', level=0.8, w=0.064, d=0.034, h=0.078, ink='#f3eadb')` A heavy glass flacon: 5 mm walls, 11 mm base, liquid with a meniscus, dip tube, crimped collar, cap.
- `jar(body='#e8dfd1', lid='wood', brand='NAME', line='barrier cream  50 ml', r=0.033, h=0.04, glossy=False)` A cream jar: a heavy body, a parting gap, a lid with a soft edge.
- `can(base='#c8452f', brand='NAME', line='sparkling citrus  330 ml', r=0.0265, h=0.146, second='#f3e7cf')` A slim drinks can: necked shoulders, a double seam, a recessed lid with a tab, printed aluminium.
- `speaker(body='#1d1f22', accent=(0.9, 0.62, 0.36), w=0.115, d=0.115, h=0.165)` A home speaker: a knitted sleeve on a soft-cornered body, an anodised top ring, a glass touch plate, a foot.
- `fuse(obs, voxel=0.0006, smooth=12)` Melt parts into one skin with a soft fillet where they meet: handles, spouts, cast and moulded shapes.
- `mug(glaze='#cfc6b4', r=0.041, h=0.088, drink='coffee', clay='#8d6b4d', thrown=0.55)` A hand-thrown mug: glaze stops short of the raw foot, a pulled handle, coffee with a skin and a meniscus.
- `watch(case=(0.8, 0.8, 0.8), dial='#16263a', strap='#6b4329', r=0.02, brand='NAME', ink='#d9dde2')` A dress watch lying on its strap's curve: brushed case, polished bezel, applied markers, domed crystal.
- `rock(name, size=(0.05, 0.04, 0.03), seed=0, mat=None, rough=0.35, facet=0.0, sub=5)` A stone: 0 facet = a river pebble; 0.6-1 = a broken block.
- `sprig(name='Eucalyptus', length=0.24, leaves=15, leaf=(0.03, 0.026), base='#5d7566', bloom=0.65, bend=0.5, seed=1, stem='#7b5a45', tip=0.45, pointed=0.15)` A cut branch: a bending stem, paired leaves that shrink toward the tip, each cupped and turned its own way.
- `orange(r=0.038, cut=False, seed=0, base='#e07a1a')` Citrus: real pores, a green-brown calyx.
- `book(w=0.15, d=0.21, h=0.022, cover='#7d3b2b', seed=0)` A clothbound book lying flat: boards overhang the page block, a rounded spine, uneven pages.
- `drops(ob, n=2600, r=(0.00022, 0.0021), seed=0, mat=None, runs=6, zmax=None, clear=None, patchy=0.6)` Condensation on a product (patchy 0-1: how much it gathers in fields, with nearly bare glass between): beads of many sizes that keep apart, flattened by the wall, sagging a little, and a few that ran and left a clean track.
- `scatter(makers, n, area, avoid=(), seed=0, z=0.0, size=(0.6, 1.4), clump=0.0)` Debris on a flat floor: `makers` are finished objects used as sources (linked copies), `area` (x0, x1, y0, y1), `avoid` [(x, y, r)] keeps the hero clear.
- `pump(body='#dfe5df', head='#1c1d1e', brand='NAME', line='hand wash  300 ml', r=0.034, h=0.135)` A pump bottle: matte body, a ribbed collar, a pump head with a bent spout and a visible stem.
- `carton(colour='#e9e2d6', brand='NAME', lines=None, image=None, ink='#2c2a26', w=0.046, d=0.046, h=0.118, side=None, seed=0)` A folding carton: board half a millimetre thick, pressed creases, walls that bow a hair, a lid tucked in with its slit and pale cut edge showing.
- `dropper(tint='#8a4a16', density=170, brand='NAME', lines=None, label_paper='#efe9dd', serum='#d9a24a', cap='#141414', r=0.0165, h=0.066, frosted=0.0)` A dropper bottle: tinted glass with a thick foot, liquid, a glass pipette inside, ribbed collar, rubber bulb.
- `tube(body='#d7cdbd', cap='#f1ede4', brand='NAME', line='hand cream  75 ml', ink='#2f2b26', r=0.0185, h=0.135, squeeze=0.35, seed=0)` A squeeze tube standing on its cap: round at the shoulder, flat at the crimp, soft dents where a thumb pressed.
- `candle(vessel='#7c8a80', brand='NAME', r=0.04, h=0.088, lit=True, wax='#f3dfcd')` A candle in a glazed vessel: a melted pool round a burnt wick, and, lit, a flame with its own light.
- `phone(body=(0.33, 0.34, 0.36), w=0.0716, h=0.1476, d=0.0078, screen=None, glow=2.0, clock='9:41', date='Tuesday 14 May')` A slab phone standing upright, screen to the camera (-Y): metal band with antenna breaks, glass both sides, camera island behind.
- `pucker(ob, folds=46, depth=0.0005, seed=0, band=None)` Sewn leather or cloth pulled by its thread: small folds that run away from the seam round a lathe-made part.
- `headphones(cloth='#c9c4ba', metal_col=(0.72, 0.7, 0.67), pad='#3a3835')` Over-ear headphones standing on their cups: padded band, metal arms, cushions with a seam.

## kit.parts

- `shell(name, w, d, rings, mat=None, r=0.0, power=2.9, n=20)` A moulded body: the outline w x d (a superellipse, or corners of radius r with power=None), repeated at each (height, inset).
- `dome(z0, z1, r, up=True, steps=14)` Rings for a wall that rounds over: straight from z0, then a radius r into z1 (up) or out of z0 (up=False).
- `cut(ob, cutter, op='DIFFERENCE', keep=False)` Cut one solid with another.
- `ball(name, loc, r, turn=0.0, mat=None, sub=5)` An ellipsoid with radii r = (x, y, z), turned `turn` degrees round Z.
- `bar(name, a, b, ra, rb=None, mat=None, steps=48)` A round-ended bar from a to b, tapering from ra to rb: stems, pens, handles, legs.
- `inlay(body, name, at, rx, ry, turn=0.0, mat=None, lift=0.00012, n=40, m=8)` A thin oval (a vent, a sensor, a badge) draped on the top of `body` round the point `at`, `lift` proud of it.
- `pad(body, name, at, rx, ry, out=(0, -1, 0), up=(0, 0, 1), mat=None, lift=0.0006, edge=0.0005, power=2.5, n=96, m=24)` A soft-edged pad on any side of `body`: a rubber grip, a button, a lamp, a badge.
- `tufts(name, roots, direction, length, mat, per=46, r=0.00075, thick=8.5e-05, splay=0.1, dome=0.0, seed=0)` Bristles in tufts, one per point in `roots`, as hair: a toothbrush (length .010), a make-up brush (one root, per=4000, r=.006, thick=.00004, splay=.5), a broom.
- `buzz(ob, f0, f1, amp=0.0008, axis=(1, 0, 0), period=0.87, soft=3.0)` A running motor: `ob` (an object, or an empty holding the moving part) shakes along `axis` between two frames, keyed inside each frame so the shutter smears it.
- `hinge(objs, at, name='Hinge')` Hang parts on a pivot at `at`: turn the returned empty to open them.
- `sawn(name, outline, width, mat, edge=0.003, holes=(), inside=None, k=10)` A side profile sawn out of a board: outline = [(x, z, corner radius), ...] counter-clockwise, `width` along Y, centred on y = 0; holes = [(x, z, radius)] drilled right through; every edge sanded round by `edge`.
- `roll(objs, wheels, r, path, start, frames, name='Rolling', boards=0.0, jolt=0.0006)` Drive a wheeled thing along +X: path(t) gives its x for t from 0 to 1, and the wheels (axle along Y, origin on the axle) turn by exactly the distance covered, so they never slide.
- `swing(piv, f0, f1, deg, axis='X', settle=2.6)` Open a lid from f0 to f1: slow start, fast middle, a small bounce against its stop.
- `light_up(mat, f, strength=4.0)` An indicator that blinks on (any Principled material; the lamp itself can be a `pad`) at frame f and stays.
- `earbuds(brand='NAME', body='#dedad2', bud='#e4e0d8', open=112.0, w=0.074, d=0.056, font=None)` Stem earbuds in their charging case, lid open by `open` degrees.

## kit.goods

- `diamond(name='Diamond', fire=0.45)` Glass that splits light: red, green and blue bend a little differently.
- `brilliant(R=0.0032, mat=None, name='Stone')` A round brilliant cut with its real facets (table 53%, crown 15%, pavilion 43%), girdle at z = 0.
- `ring(metal=GOLD, stone=0.0032, size=0.0086, width=0.0021, prongs=6, gem=None)` A ring standing on its band, the stone on top.
- `lipstick(shade_='#a3262e', case='#17171a', metal=GOLD, brand='NAME', up=0.021, r=0.0095, cap=True)` An open lipstick, its slanted bullet wound up by `up`, and the cap standing beside it.
- `tumbler(drink='water', r=0.0375, h=0.098, level=0.8, ice=5, cold=True, straw=False, seed=0)` A heavy-based glass with a drink, ice that floats and breaks the surface, and dew on the outside when cold.
- `mark(polys, r, z, ink, turn=0.0, lift=6e-05)` A flat logo bent round a cylinder of radius r: polys is a list of outlines [(x, y), ...] in metres round (0, 0), seen from the front.
- `flask(colour='#b4491c', brand='NAME', line='', r=0.0366, h=0.232, cap='#1d1e1f', loop=True, logo=None, ink='#e9e2d3', font=None)` A powder-coated steel drinking bottle: bare steel at the neck, a ribbed screw cap, a carry loop on two bosses.
- `chocolate(colour='#3b1c10', brand='NAME', cols=3, rows=6, cell=(0.025, 0.021), thick=0.0088, snap=2, seed=2, crumbs=60, foil=True)` A moulded bar lying flat, `snap` rows broken off its near end and pulled away, crumbs in the gap, on its opened foil.
- `soap(colour='#d9cdb4', brand='NAME', line='', w=0.082, d=0.054, h=0.027, specks='#5b5a34', band=True, seed=0, paper='#efe9dd', ink='#33302a')` A handmade bar: poured, cut by wire, cured, so its faces are nearly flat and never square.
- `acetate(name, kind='tortoise')` Frame plastic cut from a block: tortoise, or any hex colour.
- `sunglasses(frame='tortoise', tint=(0.1, 0.085, 0.06), w=0.05, h=0.043, bridge=0.02, square=0.5, rim=0.0048, brand='', fade=0.55, spread=5.0)` Open sunglasses standing on their lower rim and the tips of the temples, lenses towards -Y.
- `compact(powder='#d9a184', case='#1c1a1b', metal=GOLD, brand='NAME', r=0.034, open=108.0, used=0.8, seed=0)` A pressed-powder compact, open: lacquered case with a metal line, a mirror in the lid, a metal pan, powder pressed with rays and already touched by a brush (used 0-1), a little fallout on the rim.
- `powder_brush(hair='#3a2118', handle='#1c1a1b', metal=GOLD, r=0.0068, seed=0)` A make-up brush lying down, hair towards +X, resting on its belly and the end of its handle: 9000 domed hairs, a crimped ferrule, a lacquered handle.

## kit.shade

- `soft_touch(name, base='#26282b', rough=0.52)` Soft-touch or bead-blasted plastic, matte paint on a device: a fine even tooth, faint handling marks.
- `gloss(name, base='#101114', rough=0.045, peel=0.35, dust=0.0)` Lacquer, piano black, car paint, gloss plastic: clean but not perfect.
- `metal(name, base=(0.8, 0.8, 0.81), rough=0.24, brushed=None, spun=False, tooth=0.0)` Metal.
- `glass(name, tint=(1, 1, 1), density=0.0, ior=1.5, rough=0.0, smears=0.02, shadow=None, wave=0.0)` Clear or tinted glass with real walls.
- `liquid(name, tint='#d98a2b', density=60.0, ior=1.36)` Perfume, whisky, tea, juice.
- `cork(name, base='#b98b58')` Natural cork: pale body, long dark pits, warm flecks, no shine.
- `water_drops(name='Drops')` (no note)
- `marble(name, base='#e9e6e0', vein='#6d6a68', rough=0.16, scale=1.0)` Honed or polished marble: a few long veins that branch, cloudy body, light entering a little.
- `travertine(name, base='#d8c9b2', rough=0.62, scale=1.0)` Filled-and-honed travertine: soft beds of colour across Z, open pits stretched along the beds.
- `stone(name, base='#8b857c', rough=0.78, scale=1.0, speck=0.5)` Sandstone, limestone, river pebbles, slate: mineral specks, soft beds, a dry tooth.
- `plaster(name, base='#d9cfc1', rough=0.88, trowel=0.6)` Hand-trowelled lime plaster or microcement: broad overlapping strokes, chalky tone drift, a few pin holes.
- `concrete(name, base='#8d8b87', rough=0.82, wet=0.0)` Cast concrete: cloudy tone, air holes, fine sand.
- `asphalt(name, wet=0.0, base='#3a3a3b')` Road surface: 6-10 mm stones in dark binder, worn paler on top.
- `wet_road(name, wet=0.9, base='#3d3c3b')` The surface for sets.road, whose relief is real: stones a little paler than the binder, a water film on top.
- `sand(name, base='#cdb089', grain=2600)` Beach or desert sand for close and middle distance; the ripples belong in the geometry, not here.
- `wood(name, base='#a87b4f', dark=0.42, along='X', rough=0.46, coat=0.0, heart=(0.0, 0.11, -0.06))` Solid wood cut from a real log: growth rings round an axis (`heart`, metres off the board's centre), so the long face shows cathedrals, the end shows arcs, and both agree.
- `weave(name, base='#cfc4b2', threads=900, rough=0.95, slub=0.5, sheen=0.25)` Linen, cotton or canvas on UVs in metres (kit.sets.cloth makes them): over-and-under threads, slubs, fuzz.
- `paper(name, base='#efeae0', rough=0.86, through=0.12)` Label stock, a carton, a book page: fibre tooth, a little light through.
- `ink(name, base='#2a2c1c', rough=0.6)` Printed ink, not a decal: a little thinner in places, tiny pinholes, a tone that drifts across a word.
- `leather(name, base='#5b3a26', rough=0.46, grain=1.0, creases=None)` Full-grain leather: pebbled cells of uneven size, darker creases, handled sheen on the high spots.
- `ceramic(name, base='#d9d2c4', rough=0.3, speck=0.6, coat=0.25, thrown=0.0, lip=None)` Stoneware: satin glaze, iron specks of several sizes, a wheel's faint rings round Z, glaze thinning.
- `leaf(name, base='#4d6b3f', rough=0.48, bloom=0.0, through=0.38)` A living leaf on UVs (u across, v along): midrib and side veins drive colour, relief and light through.
- `wax(name, base='#efe6d4', rough=0.42)` Candle, soap, cream: light enters and comes out softened.
- `glow(name, k=2700, strength=20.0, rgb=None)` A lit filament, LED, screen or sign.
- `lived_in(objs, wave=1.0, smudge=1.0, scuffs=1.0, edges=1.0, seam=None)` The last pass on ANY product, built here or imported from the client's file: what a factory, a hand and a shelf leave on it.
- `library(kind, aid)` The manifest of a CC0 asset already in the local library (fetch_asset.py get <id>), or None.
- `scan(name, aid, size=None, turn=0, tint=None, value=1.0, sat=1.0, bump=1.0, rough=0.0, relief=0.0, coat=0.0, offset=(0, 0, 0), each=False, fine=1.0, ...)` A scanned surface from the local library at its real size, box-projected in object metres.
- `porcelain(name, base='#f1eee8', uneven=1.0)` White gloss glaze that reads as fired ceramic: the coat alone mirrors, over a pale body with a little depth. uneven: the slow waviness of a hand-dipped piece.

## kit.finish

- `look(path)` What `develop` would set for this picture: {'gain', 'balance'}.
- `develop(path, out=None, strength=1.0, bloom=0.1, soft=0.0, crisp=0.7, grain=0.0022, vignette=0.1, seed=0, white=1.0, neutral=0.45, look=None)` bloom: share of light above ~70% that spreads (warm, wide).
- `clip(folder, best=None, out=None, **settings)` Develop a whole PNG sequence with ONE look, measured on the best lit frame, so nothing breathes; the grain changes on every frame.
