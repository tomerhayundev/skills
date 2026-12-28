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
- `solids(ob, boxes)` The simple shapes that stop a body in a game: boxes = [((x0, y0, z0), (x1, y1, z1)), ...] in metres, in the scene's own axes, few and convex, a little inside what the eye sees; doorways stay free.
- `export_fbx(objs, path)` An FBX of these objects (still ones, with their `solids`) for a game engine: modifiers applied, true size, no animation.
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
- `mask_pass(objs)` White for the given objects, black for everything else (a matte for inpainting or compositing).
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
- `qa(objs, floor_z=0.0, tol=0.002, round_trip=False, hangs=False)` Checks a delivered or imported model in numbers: on the floor or floating, unapplied or negative scale, open or non-manifold edges, inside-out parts (each loose part by itself), empty material slots, data maps tagged as colour, missing texture files, triangle count.
- `count(objs)` {"faces", "tris", "parts"} of these objects with their modifiers: take it before a clean-up, a join or an export and again after, and ask of the file read back the same (`check_glb.py --parts N`).
- `back_faces(path)` The picture as a browser, a game engine or a printer sees the model: fronts grey, the back of every face glowing red.
- `part_masks(objs, path)` Which pixels of the scene's camera show which object: {name: mask (height, width)}, for `proof.alike` and `proof.materials`.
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
- `roll_ease(t, start=0.35, rise=0.22, end=0.1)` 0-1 to 0-1 as a pushed dolly runs: already rolling at the cut, up to speed early, a long run-out, and still creeping at the last frame.
- `leave(t, at0, at1, aim0, aim1, lag=0.09, **k)` Leaving a detail for the whole place, moved by a person and not by a curve.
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
- `cut_list(shots, lights=None, streak=None, apart=1000)` Several cameras in one set, each shot in its own block of frames, so motion blur and keys never cross a cut.
- `play(rows, act, fps=None)` Lets everything that moves by itself run through a `cut_list`: calls act(frame, second) for every frame that will be drawn, with the film's own running second, and once beyond both ends of every shot, so that blur is right there too.
- `beats(bpm, counts, fps=None)` Shot lengths in seconds from a rhythm: counts in beats ([2, .5, .5, 1, 4]) at `bpm`, rounded to whole frames without drifting from the music.
- `dolly_zoom(t, dist, lens0, lens1, kind='smooth')` The subject keeps its size while the room behind it swells or falls away: {'lens', 'dist'} at t (0-1) for a `cut_list` move.
- `snap(t, over=0.06)` An ease that arrives fast, goes `over` (a share of the travel) too far and settles: playful things, never jewellery.
- `glass(cam, squeeze=1.0, blades=0, turn=0.0, fstop=None)` The character of the lens.
- `focus_plane(cam, point, normal, fstop=None, frame=None)` A tilting lens: focus lies on any plane through `point` (world) with this `normal`, not only straight across the view.
- `film(shots, out, mode='board', lights=None, streak=None, every=2, board=(0.08, 0.36, 0.64, 0.92), lane=0, lanes=1, small=34, samples=(32, 20, 96), ...)` `cut_list` + `render_cuts` in the three passes every film goes through.
- `render_cuts(rows, folder, every=1, lane=0, lanes=1, only=None)` Render a `cut_list` to 0001.png, 0002.png ...
- `sweep_light(light, objs, start, frames, az0=-110, az1=80, el=30, dist=1.8, kind='smooth', cam=None, span=None)` Carry one long softbox round the product: the highlight crosses it while the camera barely moves.
- `wipe(ob, cam, start, frames, axis=None, kind='smooth', travel=2.2)` Something close to the lens (a panel, a leaf, a hand of cloth) slides off and uncovers the shot.
- `grain(cam, objs)` Do the scans have enough pixels where the lens is sharp? For the ground just in front of the product: image pixels per metre against the scan's.
- `coverage(cam, objs, details=((0.4, 0.75), (0.6, 0.3)), start=1, seconds=(1.6, 1.6, 1.3, 3.0), side=1, close=0.27, hand=0.0)` One finished still becomes a four-shot film with hard cuts: a macro of the first detail, a low medium from the other side, a macro of the second detail from above, then the hero framing, held longest.
- `audit(cam, objs, start, frames, step=6)` What a board would show, in numbers: does the product leave the frame, does the lens pass through anything, does it look past the edge of the set (past_set: share of the frame that is bare world; right outdoors only), how much of the frame it spans, how far the picture really moves, how fast (pace, ...

## kit.reveal

- `assemble(objs, start=1, frames=70, spread=0.55, lift=0.25, turn=28.0, order='up', overlap=0.62, last=(), seed=0, centre=None)` An exploded view that closes.
- `slices(ob, n=5, face=None, crumbs=0.1)` Cut a closed solid (a turned bowl, a stone, a loaf, a soap) into n level rings with their own cut face; the original is left alone and hidden by `stack` until the end.
- `stack(rings, ob=None, start=1, frames=52, gap=0.2, spin=320.0)` The rings hang apart, turning against each other, and land one after another; the untouched original takes over on the frame after the last landing.
- `daybreak(sun, start=44, frames=26, night=0.02, sky=0.1, swing=44.0, low=19.0)` The set waits in near dark; then the sun comes up to full while its shadows sweep round to where the still had them.
- `spray(at, out, start, n=220, speed=0.35, slow=8.0, spread=0.65, size=(0.0002, 0.0011), area=0.004, more=0, mat=None, end=None, seed=0)` Water thrown from the point `at` towards `out` at frame `start`: beads on real ballistic paths, stretched along their flight.
- `steam(at, r=0.028, height=0.16, density=1.0, speed=0.1, slow=2.0, lean=(0.0, 0.0), start=None, end=None, seed=0)` Steam off a cup, a kettle's spout, a plate: thin curling threads that rise, widen and dissolve.
- `shards(objs, n=40, seed=0, inner=None, size=None, weld=0.0003, cache=None)` Break a product (any number of closed parts) into about n pieces with flat broken faces: seeds are strewn through its box and every part is cut half way between neighbours.
- `whole(objs)` The product's own parts as the pieces for `align`: legs, rails, slats, a cushion with its piping.
- `align(pieces, eye, near=0.55, far=1.7, seed=0, floor=0.0, order=None)` The trick of the one right angle: every piece slides along its own line of sight to `eye` and is scaled by its distance, so seen from there the product is whole and from anywhere else it is a cloud.
- `gather(pieces, share, frame=None)` Set pieces from `align` (and key them, given a frame): share 0 is the cloud, 1 the solid product.
- `figures(plan, w=0.24, n=30000, z=0.0, seed=0, grain=0.00034, mat=None, rim=0.985, band=0.09, cache=None)` Sand on a square plate that a sound drives: at each note the grains leap and gather along the still lines of the plate (Chladni's figures).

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
- `rig_white_glaze(objs)` White glazed ceramic on a dark set, so it reads as ceramic and never as metal: a soft light on the body that the glaze does not mirror, and one thin hard-edged card that only the glaze sees.
- `streak(card, eye, aim, s=0.0, normal=(0, -1, 0), dist=0.55)` Stand a thin card where the face at `aim` mirrors it into a lens at `eye`; s slides it sideways, so a line of light crosses the glaze (about -.13 to .13, off to off).
- `window(loc, target, w=1.1, h=1.4, strength=40.0, k=5800, bars=(2, 3), bar=0.045, sun=None, curtain=0.0)` A window as a light: a soft sky pane, glazing bars that cut real shadows, and, if `sun` = (elevation, azimuth, strength), direct sun through it, or just a strength: then it is aimed through the opening at the target.
- `gobo_leaves(sun_dir, target, distance=1.2, spread=1.0, count=260, clear=None, clear_r=0.1, seed=3)` Leaf shadows across a set: the quickest way to put a studio product somewhere.
- `sky(kind='golden', azimuth=120, strength=1.0, haze_=2.5)` A physical outdoor sky by time of day.
- `place_photo(aid, turn=0.0, strength=1.0, visible=True, backdrop='#1a1a1a')` Light, reflections and a blurred background from a real place: a 360-degree photo (HDRI) in the local library.
- `practical(loc, k=2400, power=12.0, radius=0.03, near=(), share=0.08)` The light of a lamp that belongs to the scene (bulb, candle, sign).
- `wake(t, on, warm=0.35, k=2700, kind='filament')` A lamp that is switched on at second `on`: (share of its power 0-1, colour in kelvin) at second t (a number or an array).
- `haze(size=8.0, density=0.02, centre=(0, 0, 1), aniso=0.55, colour=(1, 1, 1))` Air that shows the beams.
- `blinds(sun_dir, target, n=16, width=1.6, slat=0.05, pitch=0.045, tilt=35, away=0.9, name='Blinds')` Real slats between a sun and the set: bars of light across the wall, the floor and a matte product (on gloss they hardly show).
- `pair(name='evening')` Two colour temperatures or tints that belong together, as (key, rim or backdrop) in linear RGB: 'evening' 3200/9000 K, 'window' 5600/2400 K, 'neon' magenta/cyan, 'leaf' warm white/green, 'ember' amber/deep red.
- `window_gobo(way, w=0.6, h=0.8, bars=(2, 3), bar=0.03, at=1.3, target=(0, 0, 0.02), shift=(0.0, 0.0))` an opening with glazing bars between the sun and the table: the light comes in as window light, with the bars' soft shadows.
- `photo_room(aid, look, level=0.42, balance=0.9, tint=(1, 1, 1), clean=0.75, seen=1.0)` the photographed room as light, reflections and background, mixed over the world that is there.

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

## kit.corner

- `C(h)` a hex colour as linear r, g, b
- `thing(aid, loc, turn=0, h=None, tilt=None)` a scanned thing standing on its own lowest point at loc.
- `points(o)` an object's vertices in the world, as rows: the real lowest point, where a turned bounding box lies
- `loose(aid, spots, h)` the pieces of a scanned group (fruit, stones), each stood on its own body.
- `paint(name='Old paint', base='#e4ddcf', under='#8d7a63', rough=0.4, worn=0.5)` wood painted by hand more than once: brush lines along it, a skin that is never level, grime where nobody wipes, the wood showing at a few edges
- `limewash(name='Limewash', base='#c9bda8', size=1.5, bump=1.0)` a plastered wall: the scan's relief, broken by clouds of tone wider than the scan's tile so it never repeats
- `pane(name='Window glass')` old float glass: it lets everything through, mirrors at a slant, bends a little, and nobody has cleaned its corners
- `wall_hole(name, x0, x1, z0, z1, hole, depth, mat, step=0.03, r=0.012, wave=0.0026, seed=0)` a plastered wall in the plane y = 0, its room side towards -Y, with a window opening whose edge is rounded by the plasterer's float
- `flat(name, x0, x1, y0, y1, step, mat, wave=0.002, seed=0)` a wall, floor or ceiling as a sheet, a little out of true: lies in x, y
- `window(x0, x1, z0, z1, mat, bars=(0, 2), leaves=2, ajar=0, metal=None)` a wooden casement window filling the opening, its room face at y = 0: outer frame, sashes with rails and glazing bars, panes, a turning handle.
- `mix(a, b, t)` (no note)
- `move(objs, loc, turn=0)` put a group built at the origin somewhere else, by a parent
- `Corner(top, wall='#c9bda8', win=(-0.66, 0.42, 0.15, 1.33), yw=0.46, front=-0.4, left=-1.15, right=2.3, thick=0.27, sky='garden', sun=(38, -28), sunk=4600, sunp=17.0, level=1.0, seen=0.55, fill=0.1, tiles=None, tile=(0.1, 0.1), bond=0.0, ajar=0, frame='#e4ddcf', bars=(0, 2), sill=None, leaves=None, clean=0.45, floor='#5b4632', counter=True, extra=(), side=False, tz=None, door='#59605a', turn=None)` A kitchen worktop under a window (or a table near one). Three calls: swap(on), sunlight(k), base(); and expose(at, objs, mid) that sets the daylight so that the film's exposure stays where the studio put it. win: x0, x1, z0, z1 of the opening. yw: the wall's room face. sun: (elevation, azimuth from 
- `Corner.portal(self, win, y)` (no note)
- `Corner.by_window(self, objs)` things built as if the window wall were straight ahead (its room face at y = 0), carried to where the window is
- `Corner.add(self, objs)` (no note)
- `Corner.base(self)` (no note)
- `Corner.swap(self, on)` (no note)
- `Corner.sunlight(self, k)` (no note)
- `Corner.expose(self, at, aim, lenobjs, mid=0.34, high=1.1, scene=6.0, lights=())` one test exposure at the place's own camera: how much daylight would put the product at mid under the exposure the studio chose
- `crumbs(n, at, spread, mat, seed=0, size=(0.0004, 0.0036), clear=(), z=0.0, clump=0.6)` what falls off food and nobody wiped: many tiny, a few large, thick near the thing and thin away from it.
- `rolling_pin(loc, turn, wood)` beech, 40 cm, one piece, its grain along it
- `folds(w, d, seed=0, n=5, amp=0.011, wide=0.017)` the height field of a cloth that was shaken out and dropped: a few long ridges that start somewhere, bend and die out, and a slow swell under them.
- `towel(loc, turn, w=0.3, d=0.21, seed=3, colour='#cbc2b0', stripe=None, n=6, amp=0.0095, layers=2, threads=900)` a linen towel folded over once and put down in passing: soft ridges, a rolled fold on one side, the under layer showing, a sewn hem, two woven stripes if you like
- `boards(aid, size, tint=None, w=(0.105, 0.15), thick=0.04, seed=2, worn=1.1, rough=0.02, value=1.0, sat=1.0, turn=0, proud=0.0007)` a worktop of real boards: each one its own piece of the scan, a hair higher or lower than the next, edges rubbed round, a dark gap you could lose crumbs in
- `curtain(x0, x1, z0, z1, y=-0.06, n=9, amp=0.026, seed=0, colour='#e9e2d4', thin=0.55)` a thin linen curtain hanging from a rod: folds gathered at the top, wider and lazier at the hem, light coming through it.
- `shelf(x0, x1, z, y, d=0.2, mat=None, thick=0.028)` a thick board on two iron brackets, on the wall whose room face is at y
- `print_frame(loc, turn, w=0.3, h=0.4, lean=7, wood='#a98c66', ink='#4d5a52', seed=0)` a framed print leaning on the wall: a thin oak frame, a cream mount, one quiet painted shape, glass that catches the window.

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
- `_Scatter.add(self, me, loc, rot=(0, 0, 0), s=1.0)` (no note)
- `_Scatter.build(self, col)` (no note)
- `leaf_plan(sp, t, s)` The flat outline, 1 long: t along the midrib, s -1..1 across.
- `dry_leaf(g, sp)` One fallen leaf, 1 long, with its own curl, cup, wave and stalk.
- `Floor()` The near ground as one height map. `z(x, y)` is the top of whatever lies there.
- `Floor.cell(self, x, y)` (no note)
- `Floor.z(self, x, y)` (no note)
- `wood(clear=0.05, log=True, leaves=1300, moss=1.0, palette=None, wet=0.0, haze=0.012, sun_el=24, sun_az=40, trees=150, tone=(0.34, 0.4, 0.42), seed=11)` An autumn woodland floor round the origin, seen along +Y from low down (el 2-20).
- `sun(n, strength=13.0, k=4300, size=0.7, sky=0.8)` The sun the wood was built for, plus the cool light of the sky through the crowns.
- `wind(strength=1.0, speed=0.5, heading=70)` Air through the plants, for clips: gusts travel across the grass and every plant answers a little late.
- `stand(objs, n, sink=0.005, turn=0.0, tilt=('X', -1.8))` Stand a product at the origin on the litter: at the height most of its foot rests on, pressed in `sink`, and a little off plumb: nothing stands dead upright on leaves or grass.
- `boulder(size=(0.26, 0.2, 0.12), seed=0, base='#7d766b', lichen=0.5, moss=0.4, top=True, detail=7)` A weathered block of stone: broken along a few planes, bedded in thin ledges, worn round at the edges, with lichen on top and moss low down.
- `meadow(clear=0.05, height=0.11, density=1.0, dry=0.24, flowers=170, petal='#f3efe4', eye='#d79a12', second='#e8c01c', haze=0.004, sun_el=22, sun_az=40, ...)` Grass round the origin, seen along +Y from low down, trees far behind.

## kit.props

- `mesh(name, verts, faces, mat=None, smooth=True, uv=None)` An object from points and faces, linked to the scene; uv: one (u, v) per point.
- `place(objs, loc=(0, 0, 0), turn=0.0, tilt=None, rest=False)` Move, turn (degrees round Z) and optionally tilt (axis, degrees) a whole product about its own origin.
- `keep(path, build, key='')` Build once, reuse on every later run: `keep("cache/chair.blend", lambda: room.lounge_chair(...), key="oak 3")` returns the same list of objects from the file next time.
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
- `flame_material(ev=None)` A candle's flame as light that only adds: the wick shows through its foot and two flames that touch become one.
- `flame(h=0.024, r=0.0027, tip=(0.0, 0.0), foot=(0.0, 0.0), t=0.0, mat=None, ob=None, seed=0.0)` A calm flame, its root at the object's origin: h tall, r its widest half width (about 1 to 4.5), tip and foot pull its ends aside.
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

## kit.mist

- `drops(stops, through=0.55, gloss=0.1)` Material of a cloud.
- `Cloud(name, n, mat)` n points with a radius and a tone each. `set(co, radius)` moves them all; a radius of 0 hides a drop.
- `Cloud.tone(self, v)` (no note)
- `Cloud.set(self, co, radius)` (no note)
- `on_mesh(obj, n, edges=0.35, jitter=0.0004)` n places on a mesh, in world space, and a tone for each.
- `swirl(P, T, k=80.0)` A cheap curling wind at places P: add it times a small length.
- `Way(n, start, axis=(1, 0, 0), reach=0.085, cone=0.012, first=0.2, over=1.75, sec=(1.0, 1.7), size=(7.5e-05, 0.000165), curl=0.01)` How drops travel from one point to their places: out along the axis in a cone, then drawn in, curling on the way.
- `Way.part(self, T)` (no note)
- `Way.at(self, T, places)` (no note)
- `Way.radius(self, T)` (no note)
- `leave(P, radius, T, start, over=1.9, sec=1.6, wind=(0.05, 0.03, 0.045))` The form lets go, a drop at a time, and drifts off.
- `live(times, fn)` Call fn(T) whenever a frame listed in `times` ({frame: T}) is reached.

## kit.shade

- `Mat(name)` A tiny node language: values and sockets mix freely (m.f('ADD', socket, 0.2)).
- `Mat.n(self, kind, **attrs)` (no note)
- `Mat.set(self, sock, v)` (no note)
- `Mat.f(self, op, a, b=0.0, clamp=False)` (no note)
- `Mat.remap(self, v, lo, hi, a=0.0, b=1.0, smooth=True)` (no note)
- `Mat.mix(self, fac, a, b, blend='MIX')` (no note)
- `Mat.hsv(self, c, h=0.5, sat=1.0, v=1.0)` (no note)
- `Mat.ramp(self, fac, stops)` (no note)
- `Mat.coord(self, scale=(1, 1, 1), which='Object', rot=(0, 0, 0), loc=(0, 0, 0))` (no note)
- `Mat.xyz(self, v)` (no note)
- `Mat.coord_from(self, x)` A coordinate that varies along one value only.
- `Mat.noise(self, vec, scale, detail=5, rough=0.5, warp=0.0)` (no note)
- `Mat.voronoi(self, vec, scale, feature='F1', out='Distance', rand=1.0)` (no note)
- `Mat.random(self)` (no note)
- `Mat.bump(self, h, dist, strength=1.0, normal=None)` (no note)
- `Mat.bsdf(self, col, rough=0.5, normal=None, **k)` Principled; keyword names are the socket names with underscores (Specular_IOR_Level=0.1).
- `Mat.thin(self, surf, col, share, normal=None)` Let light through a thin thing: leaves, petals, paper, lampshades, fruit slices.
- `Mat.done(self, surf, volume=None)` (no note)
- `soft_touch(name, base='#26282b', rough=0.52)` Soft-touch or bead-blasted plastic, matte paint on a device: a fine even tooth, faint handling marks.
- `gloss(name, base='#101114', rough=0.045, peel=0.35, dust=0.0)` Lacquer, piano black, car paint, gloss plastic: clean but not perfect.
- `hairlines(m, way='round')` World direction of fine lines on a surface, for a shader's Tangent.
- `metal(name, base=(0.8, 0.8, 0.81), rough=0.24, brushed=None, spun=False, tooth=0.0)` Metal.
- `glass(name, tint=(1, 1, 1), density=0.0, ior=1.5, rough=0.0, smears=0.02, shadow=None, wave=0.0)` Clear or tinted glass with real walls.
- `liquid(name, tint='#d98a2b', density=60.0, ior=1.36)` Perfume, whisky, tea, juice.
- `depth_colour(at, colour)` Tint and density for `liquid` or `glass` from what is known: this linear colour is what is left of white light after `at` metres.
- `cork(name, base='#b98b58')` Natural cork: pale body, long dark pits, warm flecks, no shine.
- `water_drops(name='Drops')` (no note)
- `marble(name, base='#e9e6e0', vein='#6d6a68', rough=0.16, scale=1.0)` Honed or polished marble: a few long veins that branch, cloudy body, light entering a little.
- `travertine(name, base='#d8c9b2', rough=0.62, scale=1.0)` Filled-and-honed travertine: soft beds of colour across Z, open pits stretched along the beds.
- `stone(name, base='#8b857c', rough=0.78, scale=1.0, speck=0.5)` Sandstone, limestone, river pebbles, slate: mineral specks, soft beds, a dry tooth.
- `painted(name, base='#a92f1c', under='#c99a62', wear=1.0, rough=0.5)` Brushed paint on wood: strokes along the grain, a tone that drifts, corners rubbed down to bare wood.
- `plaster(name, base='#d9cfc1', rough=0.88, trowel=0.6)` Hand-trowelled lime plaster or microcement: broad overlapping strokes, chalky tone drift, a few pin holes.
- `concrete(name, base='#8d8b87', rough=0.82, wet=0.0)` Cast concrete: cloudy tone, air holes, fine sand.
- `asphalt(name, wet=0.0, base='#3a3a3b')` Road surface: 6-10 mm stones in dark binder, worn paler on top.
- `wet_road(name, wet=0.9, base='#3d3c3b')` The surface for sets.road, whose relief is real: stones a little paler than the binder, a water film on top.
- `sand(name, base='#cdb089', grain=2600)` Beach or desert sand for close and middle distance; the ripples belong in the geometry, not here.
- `wood(name, base='#a87b4f', dark=0.42, along='X', rough=0.46, coat=0.0, heart=(0.0, 0.11, -0.06))` Solid wood cut from a real log: growth rings round an axis (`heart`, metres off the board's centre), so the long face shows cathedrals, the end shows arcs, and both agree.
- `weave(name, base='#cfc4b2', threads=900, rough=0.95, slub=0.5, sheen=0.25, rest=None)` Linen, cotton or canvas on UVs in metres (kit.sets.cloth makes them): over-and-under threads, slubs, fuzz.
- `paper(name, base='#efeae0', rough=0.86, through=0.12)` Label stock, a carton, a book page: fibre tooth, a little light through.
- `ink(name, base='#2a2c1c', rough=0.6)` Printed ink, not a decal: a little thinner in places, tiny pinholes, a tone that drifts across a word.
- `leather(name, base='#5b3a26', rough=0.46, grain=1.0, creases=None)` Full-grain leather: pebbled cells of uneven size, darker creases, handled sheen on the high spots.
- `skin(name, tone='#c08a6c', rough=0.46, tint=None, rest='rest', pores=1.0, through=0.12)` Bare human skin from about a metre away and further: three faint hues in patches of different size, light that goes in a little, sheen that differs by region, a net of fine creases.
- `hide(name, base='#746a60', size=0.05, deep=0.006, dust=0.5, dust_tone='#96806a', wet=0.0, rough=0.72, tint=None, rest=None, squash=(0.6, 0.6, 1.8), ...)` Thick bare hide (elephant, rhino, hippo, tortoise, an old hand at a small size): long wrinkles that wander and end (lines, never cells), two finer nets of small plates between them, each broken and uneven, dust that lies on the plates and not in the creases.
- `iris(name='Iris', ring='#0e0704', colour='#3a2414', inner='#5a3a1e', white='#8d7468', pupil=0.36, vein=0.4)` The inside of an eye for kit/eyes.ball (its `polar` as the attribute "eye": 1 at the rim of the iris): deep pupil, a paler ring round it, fibres, a dark outer ring, then the white, which is never white: greyish pink, darker towards the corners.
- `cornea(name='Cornea')` The wet clear outside of an eye, and the line of water on the lid: glass that lets light through to the iris without making a black shadow.
- `ceramic(name, base='#d9d2c4', rough=0.3, speck=0.6, coat=0.25, thrown=0.0, lip=None)` Stoneware: satin glaze, iron specks of several sizes, a wheel's faint rings round Z, glaze thinning.
- `porcelain(name, base='#f1eee8', uneven=1.0)` White gloss glaze that reads as fired ceramic: the coat alone mirrors, over a pale body with a little depth.
- `leaf(name, base='#4d6b3f', rough=0.48, bloom=0.0, through=0.38)` A living leaf on UVs (u across, v along): midrib and side veins drive colour, relief and light through.
- `wax(name, base='#efe6d4', rough=0.42)` Candle, soap, cream: light enters and comes out softened.
- `glow(name, k=2700, strength=20.0, rgb=None)` A lit filament, LED, screen or sign.
- `lived_in(objs, wave=1.0, smudge=1.0, scuffs=1.0, edges=1.0, seam=None)` The last pass on ANY product, built here or imported from the client's file: what a factory, a hand and a shelf leave on it.
- `library(kind, aid)` The manifest of a CC0 asset already in the local library (fetch_asset.py get <id>), or None.
- `scan(name, aid, size=None, turn=0, tint=None, value=1.0, sat=1.0, bump=1.0, rough=0.0, relief=0.0, coat=0.0, offset=(0, 0, 0), each=False, fine=1.0, ...)` A scanned surface from the local library at its real size, box-projected in object metres.
- `gate(mat, below=True, rag=0.01, scale=130.0, detail=3.0, bead=0.0)` Let a material exist only below (or above) a height that moves: raw clay growing up through dust, glaze running down a cup, paint, a dip, frost.

## kit.finish

- `look(path)` What `develop` would set for this picture: {'gain', 'balance'}.
- `develop(path, out=None, strength=1.0, bloom=0.1, soft=0.0, crisp=0.7, grain=0.0022, vignette=0.1, seed=0, white=1.0, neutral=0.45, look=None, halation=0.0, ...)` bloom: share of light above ~70% that spreads (warm, wide).
- `clip(folder, best=None, out=None, **settings)` Develop a whole PNG sequence with ONE look, measured on the best lit frame, so nothing breathes; the grain changes on every frame.

## kit.move

- `Clock(seconds, fps=24, sub=10)` class
- `Clock.frames(x)` (no note)
- `law(measured=(1.0, 0.5), least=0.4)` How long a move of a given size takes.
- `Track(start, law=None, skew=0.42, over=0.0)` A value that is a sum of moves. Moves may overlap: the next takes over while the last is still running, and nothing brakes in between.
- `Track.go(goal, begin=None, arrive=None, hurry=1.0, took=None, arc=0.0, side=(0, 0, 1), skew=None, over=None, ramp=None)` hurry 1.5 = half as fast again.
- `life(c, seed=0, pace=1.0, reach=1.0, busy=(), hush=())` What somebody alive does between the big acts, to be ADDED to them: looks that flick and stay, a seat that changes, breath, and the moments to put a foot or a resting hand down anew.
- `trace(c, notes, begin=0.0, stretch=1.0, soft=20.0)` What was read off real footage, as a movement: notes {second: value or tuple}, as dense as the thing is quick (every .13 s in a fast second, every .5 s in a slow one).
- `rests(c, x, dead, times, least=0.22, life=0.18, skew=0.42, over=0.03)` Looks and rests: a channel that wanders all the time (notes read off footage, unrest, several tracks added up) becomes what a head, a paw at rest or a turret does: it goes quickly, arrives, and stays there until something is worth a new move.
- `settle(notes, near=5.0, keep=0.2, cost=1.6)` Notes read off footage by eye, cleaned: {second: value or tuple} in, the same seconds out.
- `seen(read, eye, aim, size=1.0)` A distance read off a picture, as a distance in the scene.
- `pace(xyz, fps, size=1.0, eye=None, aim=None)` How a point travels, in numbers that can be laid beside real footage.
- `beside(ours, study, far=1.6, say=True)` Ours against the real thing.
- `spring(x, dt, f, z=0.6, start=None)` What a weight does that is pulled towards x: f times a second is how fast it can answer (a number, or one per step of time), z how soon it calms (.2 rings, .6 passes once, 1 never passes).
- `shift(x, dt, late)` (no note)
- `follow(c, x, share=1.0, late=0.0, f=2.0, z=0.7)` A neighbour that is taken along: its share of the change, later, softer.
- `drag(c, x, f=2.5, z=0.25, much=1.0)` What hangs on x and is thrown about by it (an ear, an aerial, a bag, hair): stays behind when x sets off, swings on when x stops.
- `wind(t, mean, to=(1.0, 0, 0), places=((0.0, 0, 0),), gusty=0.5, seed=0, wander=14.0, slowest=9.0, up=0.12)` The wind at every place at every moment, (len(t), places, 3), m/s: one wind for everything in the picture.
- `tether(c, a, b, long, kg=(75.0, 8.0), strong=0.8, arm=4.0, ground=0.0, n=24, g=9.81, loose=0.55, seed=0)` Two bodies on one rope: a dog and its walker, a boat and its post, a kite, a goat, a tug of war, a tow.
- `chain(c, root, lengths, rest, g=9.81, stiff=0.06, air=1.5, solids=(), loose=1.0, bend=0.93)` A tail, a rope, a cable, a plait, a lamp on its cord: links hanging from a point that moves.
- `hang(c, root, cord, down, push=(), swing=(0.0, 0.0), spin=0.0, loses=0.05, small=0.5, twist=6.0, g=9.81)` One stiff thing on a cord, a chain or a rod that is moved by a push, a draught or its own root: a lamp, a sign, a bell, a bucket, a load on a hook, a medal, a swing.
- `unrest(t, seed=0, dims=1, rate=0.5)` Slow wandering that never repeats; about 1 in size.
- `give_way(need, dt, lead=0.18)` How far something steps aside, so that it never passes through what is in its way: need = how much it lacks on each sample (0 = free), found with the thing's own shape.
- `held(n, on=2, quick=(), still=())` Drawn timing laid over a finished movement: which frame's pose is shown at frame i.
- `moments(a, b, every, seed=0, uneven=0.6, least=0.1)` Times between a and b, about 'every' seconds apart but never even: for blinks, glances, chews, sparks, drops.
- `eyes(c, looks=(), shut=(), blinks=None, every=4.0, play=0.06, restless=1.0, quick=1.0, seed=0)` What a living eye does by itself, for whatever has eyes: it jumps, it holds with a slow drift, its pupil is never of one size, it blinks when it looks elsewhere.
- `wave(c, places, begin, start=None, speed=0.5, rise=0.14, hold=0.6, fall=0.9, uneven=0.25, seed=0)` Something that passes over a body: feathers or hair that rise, a shiver, goose bumps, petals that open, lamps that light, leaves in a gust.
- `shake(c, begin, took=0.9, hz=6.0, deg=14.0, seed=0)` Shaking itself: a wet dog, a bird that settles its feathers, a head that refuses, a person who shivers.
- `steps(c, path, homes, ground=lambda x, y: 0 * x, reach=0.3, took=0.25, lift=0.12, groups=None, ahead=0.5, seed=0)` Feet for a body that travels.
- `gait(c, path, homes, stride, phase, down=0.6, lift=0.12, ground=lambda x, y: 0 * x, least=None, uneven=0.06, carried=(), seed=0, trail=0.0, past=0.0, ...)` Legs with a rhythm, for whatever runs, trots, gallops, scuttles: steps() is for careful feet, gait() for quick ones.
- `soles(c, F, load, way, size, stand=25.0, peel=65.0, hang=25.0, reach=3.0, off=0.5, heel=True, late=1.3)` The last short piece of a leg, between the ankle (or wrist) and the ground: a foot, a paw, a hoof with its pastern.
- `stand(c, feet, load, height, f=2.2, z=0.5)` The body that rests on those feet: height above them, pitch and roll in degrees, all answering like a weight on legs.
- `trunk(c, phase, leg, kind='trot', down=0.5, lands=(0.9, 0.35), much=1.0, seed=0, change=0.5)` What the trunk of a four-legged runner does over its legs, from the phase gait() returned.
- `leap(c, start, end, leg, off, high=None, deep=0.4, soft=0.45, ready=1.0, g=9.81)` A jump of anything with legs (or a spring), from what weight allows.
- `falls(xyz, fps, air, unit=1.0, g=9.81, name='flight', say=True, most=0.0)` Does it fly like something with weight? xyz (n,3): the centre of mass (centre()) of whatever jumped, was thrown or fell.
- `ride(c, wheels, base=1.0, track=0.7, f=1.6, z=0.3)` A body on springs over four wheels.
- `on(at, R, p)` Where a point of a machine (a mount, a boat, a tray) is in the world.
- `off(at, R, x)` The other way: a place in the world seen from the machine.
- `operator(xyz, fps, f=1.5, z=0.8, keeps=0.96, hand=0.03, seed=3)` What somebody behind a camera points at while they follow something.
- `balance(c, way, base, high, ahead=None, held=None, soft=0.1, g=9.81)` Two wheels, skates, a board, a runner in a bend: whatever stays up only by keeping its ground point under the weight.
- `carried(c, at, R, seat, tall=0.5, gives=0.5, rights=(0.25, 0.5), slow=0.7, f=1.7, z=0.55, g=9.81)` What a trunk does on something that moves it: a rider, a driver, a passenger, a child on shoulders, somebody standing on a boat or a bus.
- `walker(c, way, ground=lambda x, y: 0 * x, eye=1.62, pace=1.24, begin=1.2, rest=2.0, looks=(), seed=0, much=1.0)` Somebody who walks with a camera (or only the eyes of whoever walks).
- `roll(c, xyz, radius)` How far a wheel has turned (radians) after travelling along xyz: never a guessed spin.
- `heard(ends, fps, eye=None, unit=1.0, least=0.35, full=9.0, files=None)` Every blow you can see, as cues for `encode.py --cues`: the frame, and how loud from how hard.
- `sized(xyz, fps, was, now)` Movement studied on a body of one size, given to another: lengths go with the leg (or the arm, the wing: was, now, in the same unit), time with its square root.
- `climb(c, holds, order, out=(0, -1, 0), size=0.7, hang=0.3, feet=(), rest=0.35, seed=0)` A body that climbs: a wall, a tree, a rope ladder, a table leg.
- `centre(pieces)` The centre of mass.
- `stir(parts, fps, least=None, say=True)` Which parts of the rig never do anything? parts: {name: (n, 3) places or (n, 3, 3) turns}; a face's marks in the head's own frame, a hand's in the hand's.
- `audit(parts, fps, cuts=(), alive=True, middle=(), angles={}, planted={}, weight=None, passive=(), holds=(), slip=None, speeds=None, still=None, say=True, ...)` parts: {name: (frames, 3) positions or (frames, 3, 3) turns}, one row a frame, every part that a viewer can see move.
- `stays(ends, fps, size, most=0.4, near=0.3, long=3.0, rests=(), say=True)` Which hand, foot, tail tip or tool always comes back to one place? ends: {name: (n,3)}, also those that only rest or hold on.
- `elbows(arms, fps, size, body=(), high=68.0, slow=1.5, long=0.4, works=(), say=True)` Which resting arm holds its own elbow up? The hand lies well, `hovers` is content, and the picture still looks wrong: nobody at rest carries the upper arm level with the shoulder, it hangs, or something carries the elbow.
- `hovers(ends, body, fps, size, near=0.18, slow=0.6, long=0.4, works=(), say=True)` Which hand (paw, foot, wing tip, tail) hangs still in the air with nothing under it? A resting limb lies on something; the solver will just as gladly hold it half a head above the knee, and no speed, share or joint check sees that.
- `walks(hips, loads, fps, leg, say=True, slow=0.35, old=0.0)` Is this a walk or a puppet being carried? Two legs or four.
- `tall(feet, loads, hips, reach, dt, still=0.12, rolls=0.09)` How high may the body be so that every standing leg still reaches its foot? feet: (n, legs, 3), loads: (n, legs), hips: (n, legs, 3) where each leg hangs on the body as it is now, reach: length of the leg when it stands (one number or one per leg): for a person about .995 of its bones, for pillars ...
- `apart(p, q, a, b)` Nearest way between two straight pieces p-q and a-b, each (n, 3): (n,).
- `through(limbs, bodies, fps, allow=0.25, say=True)` Does an arm, a leg, a tail or a held thing go through the body, the head or another limb? The commonest fault that no speed shows: on its way from one place to the next a hand takes the short way, straight through the chest.
- `footing(soles, load, ground, fps, size, near=0.12, sinks=0.1, say=True)` Is there something under the part of the foot that carries? The heel can stand on the plank, the step or the rock while the ball, which has to push off next, stands on air: the foot does not slide, so no other check sees it.
- `turns(rots, fps, most=60.0, say=True)` Does a hand, a foot or a head flip? rots: {name: (n, 3, 3) turns in the world, as drawn}.
- `minds(rots, fps, real=None, step=8.0, most=1.6, say=True)` How often does a part change its mind? rots: {name: (n, 3, 3) turns in the world}, forward is +y, up +z in the part's own frame.
- `home(rots, fps, before, after, most=14.0, say=True)` Does the body come home after a big act? rots: {name: (n, 3, 3) turns in the world}; before, after: (from, to) seconds of rest on both sides.
- `big_act(end, body, at, fps, name='act', say=True, windup=1.2)` A throw, a kick, a blow, a jump, a pull: is it made by the whole body, or only by the end of the limb? end: places (frames, 3) of hand, foot, tool or, in a jump, the head; body: places of hips or chest; at: the frame of the release or the hit.
- `score(parts, fps, out, cuts=())` The picture to look at before any render: one row a part, bright where it is quick.

## kit.grey

- `mesh(v, t, step=None, tone=0.75, both=False)` Any mesh as points.
- `ball(r, at=(0, 0, 0), n=1800, tone=0.75)` (no note)
- `tube(a, b, ra, rb=None, n=2200, tone=0.75, caps=True)` A limb, a wheel, a pipe: from a to b, thick ra at a and rb at b, round ends (caps=False: flat, for wheels and tins; caps=None: open at both ends, see hollow).
- `box(size, at=(0, 0, 0), step=None, tone=0.75)` (no note)
- `place(shape, R=None, p=(0, 0, 0), tone=None)` The shape turned by R (3 x 3) and moved to p.
- `join(*shapes)` (no note)
- `hollow(shape, inside=0.35)` Something one can look into (a lamp shade, a bin, a sleeve, a flag): surfaces are drawn from outside only, so this adds the inner side, in its own tone.
- `limb(shape, a, b, side=None)` A shape built along z from 0 to its own length, laid from a to b (and stretched to fit).
- `hose(points, r, r2=None, tone=0.75, n=2600)` A thing that bends anywhere: a trunk, a tail, a neck, a tentacle, a cable, a rope.
- `water(centre, size, t=0.0, hits=(), tone=0.22, step=None, speed=0.35)` Flat water for a preview, with the rings that show where and when it was touched.
- `coated(v, t, roots, ends, colour=None, near=14)` A bald body is not what the viewer will see: fur, feathers, wool, leaves or thick cloth hide its neck, shoulders and hips, and a bald draft of a furred animal looks like a small person.
- `bones(places, links, thick=0.012, far=(), centre=None, floor=0.0)` The bare skeleton of one frame, to judge movement before there is a body: places {joint: (x, y, z)}, links [(joint, joint)], thick in your units.
- `Look(eye, aim, lens=50, size=(540, 675), ground=None, light=(-0.5, -0.6, 0.9), back=0.86, shadows=True)` class
- `Look.axes(s)` (no note)
- `Look.project(p)` (no note)
- `clip(frames, out, fps=24)` (no note)
- `strip(frames, out, every=2, cols=8, width=240, first=0, last=None, crop=None)` Frames side by side with their numbers.
- `film(draw, n, folder, out, fps=24, secs=50, fresh=False)` The whole clip in pieces, for a machine or a tool that gives a command only a minute.
- `limb_seen(look, a, b, eye=None, aim=None)` A limb as the picture shows it, frame by frame: (degrees below level, length in pixels, how far its end goes a frame).
- `at_lens(look, limbs, fps, least=0.5, most=0.12, eye=None, say=True)` Which limb points at the lens, and for how long.
- `framed(look, places, fps, must=(), edge=0.03, eye=None, aim=None, lens=None, say=True)` What the picture loses: who leaves the frame, and when.
- `outline(frames, fps, empty=None, alike=0.94, long=1.2, crop=None, say=True)` Black out the frames: where does the figure keep one and the same outline? frames as they come from Look (small ones will do); empty: the same Look with nothing in it (default: what most frames agree on).
- `turned(poses, out=None, every=30, high=8.0, lens=70, size=(300, 300), wide=150, ground=None)` The body from all round, one row for each pose: {"rest": [shapes], "deepest crouch": [shapes], ...}.
- `apart(parts, covers, out=None, angles=(0, 45, 90, 180), high=8.0, lens=70, size=(300, 300), wide=220)` What the finished picture hides: {name: shape}, covers = names of what lies over something else (hair, clothes, a lid, a housing, a label).
- `ghosts(frames, out, picks)` Several moments in one picture, the darkest wins: shows arcs and spacing at a glance.

## kit.act

- `unit(a)` (no note)
- `rot(ax, deg)` (no note)
- `between(a, b)` (no note)
- `hold(axis, along, o, d)` The rotation that takes the hand's own 'o' (thumb side, the way a held stick points) to 'axis' and its 'd' (wrist to knuckles) as near as it can to 'along'.
- `twist(R, axis)` How far R turns about 'axis' (degrees), the rest left out.
- `ease_to(H, d, forearm, soft=35.0, most=60.0)` The hand (or foot) turned towards the line of the bone above it until the joint is bent no further than it can be: free up to 'soft', then ever stiffer, never past 'most' degrees.
- `untwist(H, above, axis, soft=50.0, most=78.0)` The same for the turn of a bone about its own length (a forearm, a neck, a shin): H is what hangs on it, above its own rotation, axis its direction in the world.
- `turn_about(p, w, centre, axis, deg)` Rodrigues for many points at once, each by its own share w of the angle.
- `swing(S, one, two, q, lead=0.12, roll=0)` An arm (or a leg) on its way from one hold to another by turning its joints: the upper arm first, the forearm after it, the hand last.
- `elbow(S, W, a, b, pole)` Where the elbow (knee) goes; the wrist is pulled in when it is out of reach.
- `drape(S, on, a, b, pole, share=0.75)` A resting arm lies ON something: the forearm on a knee, a table, an arm rest, a window sill; the hand hangs past it.
- `leg3(S, W, a, b, c, pole, lean=0.0)` A leg of three long bones, as cats, dogs, horses and birds have: S its top, W the ground end, a b c the lengths from the top, pole the side the first bend points to.
- `wing(S, phase, a, b, c, out=(1, 0, 0), front=(0, 1, 0), up=(0, 0, 1), amp=100.0, mid=10.0, down=0.55, fold=0.5, shut=0.0, tilt=0.0)` A wing at one moment of its beat: shoulder, elbow, wrist, tip, and for each of the three bones the way its feathers point.
- `muscle(base, out, tip, aim, length, curl=0.5, n=24, tightest=0.11, relax=140)` An arm without bones that has a job: a trunk, a tentacle, a tongue, a tail that grips, a hose that is pulled, a stalk that turns to the light.
- `flap(hinge, lies, opens, width, deg, rows=8, dt=1 / 24, late=0.1, soft=0.25, slant=None, shape=None)` A sheet on a hinge that is moved from its root: an ear, a fin, a gill, a page, a flag on a stick that is waved, an insect's wing, a loose flap of a tent.
- `traced(rim, top, low, rows=13)` The numbers flap() wants, from an outline traced off a side photo: an ear, a fin, a leaf.
- `pchip(x, y)` A smooth curve through points that never overshoots them (Fritsch-Carlson).
- `spline(g, axis, n)` Resample an array along one axis to n even steps through its points (Catmull-Rom).
- `nearest(points, to, reach)` Index of and distance to the nearest of 'to', inf beyond reach.
- `Keys(keys, how='burst')` {seconds: value}. 'burst' eases to a full stop at every key (minimum jerk); 'flow' runs smoothly through them.
- `late(key, seconds)` (no note)
- `breath(t, per_min=32, seed=0.0)` (no note)
- `tremble(t, k=0)` A slow wander about zero, never repeating within a film; add it small to every angle that would otherwise be a constant.
- `speed(path, t, dt=1 / 240)` (no note)
- `Rig(names, heads, tails, parents)` class
- `Rig.join(face, bone='head', at=None)` One body, one rig: the face hangs on its bone and is solved with everything else.
- `Rig.solve(aim={}, turn={}, curl={}, put={}, root=((0, 0, 0), np.eye(3)), face={}, look=None)` aim: point a bone along a world direction.
- `Rig.places(s)` Every joint of the whole creature in the world, body and face together: {name: place}, a bone's far end as 'name*'.
- `Rig.links(s)` The pairs to draw with grey.bones: one figure, the face tied to its bone.
- `Rig.at(bone, p)` A point given in the rest pose, carried by one bone.
- `Rig.skin(v, w)` (no note)
- `Face(marks, hinge)` The rig inside a face: a skull that never bends, and on it everything that has a joint of its own. It is built and moved bare, before there is a skin. marks: {name: (x, y, z)} at rest in the head's own frame, any units, x to its own side "R", y forward, z up. Give only what this face has: a beak has
- `Face.jaw(p, open=0.0, side=0.0, share=1.0)` Points carried by the jaw: it turns about the hinge and, opened wide, its joint also slides forward and down.
- `Face.solve(open=0.0, side=0.0, seal=0.0, reach=0.0, smile=(0, 0), blink=(0, 0), look=(0, 0), brow=((0, 0), (0, 0)), cheek=(0, 0), flare=0.0, ear=(0, 0), ...)` The handles, pairs are (R, L).
- `Face.bend(v, P, wide=0.22, hold=None)` The skin follows the rig: points v at rest (head's frame), P from solve.
- `Cloth(p, links, bends=(), stiff=0.25, g=(0, 0, -9810.0), air=0.6)` Points joined by links; held points follow, free ones fall. For a few hundred points: a peel, an ear, a strap.
- `Cloth.push(v)` Give every point this speed (units a second) from now on; call once, at the moment of letting go.
- `Cloth.step(dt, held=None, at=None, solids=(), sub=24, it=10)` held: indices that are carried to 'at'.
- `capsule(a, b, r)` A solid arm or finger that points may not enter.
- `floor(z)` (no note)
- `bucket(centre, r, bottom, rim, wall=6.0)` An open bin: things inside stay in, things outside stay out.
- `stick_distance(centre, axis, r, bend=None, radius=1000000000.0)` How far points are from a stick (0 on its surface, minus inside).
- `close_fingers(rig, points, weights, fingers, distance, most=(75, 85, 60), press=0.4, step=1.5)` Close each finger, joint by joint from the palm outwards, until its flesh meets the object.
- `settle(cost, x, step=16.0, least=0.5)` The lowest point near x: try each number up and down, keep what helps, halve the step.
- `fit_digit(rig, points, weights, joints, distance, start=None, press=0.4, rest=0.02)` A thumb, a big toe, a claw: a digit that does not simply curl.
- `press(points, normals, distance, soft=2.2, swell=0.35, reach=5.0)` Flesh against something hard: what would be inside is laid on the surface, what is just beside it swells a little.
- `pokes(inner, skin, faces, reach=6.0, slack=0.8)` Points of `inner` (teeth, gums, a bone, a filling) that stand outside the closed-in `skin`: (how many, deepest mm, their indices).
- `blur_velocity(now, soon, dt)` What Blender's "velocity" point attribute wants for geometry rewritten on every frame: units per SECOND, not per frame.

## kit.cloth

- `piece(w, drop, cell=0.04, inside=None)` A flat piece hanging from z=0: x from -w/2 to w/2, down to -drop.
- `Sheet(p, faces, kg=0.15, bend=0.05, crease=0.006, drag=1.15, rough=0.3, seed=0)` kg: weight of a square metre (KG). bend: 0 silk, .05 cotton, .3 canvas, .8 leather. crease: the folds it remembers (0 ironed, .006 worn, .015 crumpled): without them it hangs like a board when the air is still. drag: how the wind takes hold (1.15 across the cloth). rough: eddies as a share of the wi
- `Sheet.step(dt, wind=(0.0, 0, 0), held=(), at=None, solids=(), sub=16, it=6, apart=0.7, air=0.8, g=9.81)` One frame.
- `Sheet.settle(held=(), at=None, solids=(), secs=2.0, fps=24)` Let gravity make its rest shape, in thick air, before anything moves.
- `Sheet.check(s)` (how far its threads are stretched: the worst of a hundred, share; how many threads go through a face of it).

## kit.proof

- `tiles(ref, ours, out=None, across=16, far=None, say=8)` Both pictures from the same camera.
- `materials(ref, ours, masks, most=6.0)` masks: {name: (mask in ref, mask in ours)} or {name: one mask for both}.
- `held(parts, ground=None, gap=0.004, stands=())` parts: {name: (n, 3) points of its surface}.
- `clear(way, things, wide=0.35, low=None, high=None)` way: (n, 3) places of the lens (or of a body's middle), every frame.
- `detail(things, eyes, lens, px, sensor=36.0, most=6.0)` things: {name: (points, size of its smallest piece: an edge of the mesh, a texel, a leaf card)}.
- `alike(picture, masks, tone=2.5, thick=0.05, same=0.4, most=0.34, say=10)` Six or more neighbouring parts of one kind (boards, stones, tiles, slats, leaves of a book) as the lens sees them, some 60 pixels long at least.
- `meter(light, fps=24, follow=0.42, least=0.74, most=1.32, slow=0.8)` light: brightness of the middle of the picture, every frame (linear).

## kit.cast

- `raw_to_glaze(name='Glaze', base='#f1eee8', raw='#e3e0d9', tongues=0.017)` `shade.porcelain` over raw clay with a front between them that runs in long tongues with a thick lip.
- `run(front, height, frame)` Key the glaze front: above the piece's top it is all raw, below its foot (by the tongues' length) all glazed.
- `plaster(name='Mould plaster', base='#e9e6df')` Cast plaster: dead matt, a few pin holes, a faint cloudiness.
- `mould(form, wall=0.021, head=0.018, mouth=0.0125, mat=None)` A plaster block round a closed solid `form`, cut in two at its middle (they part along X), with a pouring mouth on top.
- `part(halves, gap, frame)` Key both halves `gap` metres away from the seam.
- `pour(halves, r=0.0016, height=0.17, mat=None)` Liquid clay for a mould from `mould`: the pool in its mouth and a stream that swells and thins as it falls.
- `level(slip, z, frame, sec)` Key the pool and the stream's foot at height z, `sec` seconds into the pour: the ripples spread and the stream falls.
- `show(objs, on, frame)` Key objects in or out of the render: the mould belongs to three shots, the slip to one.

## kit.eyes

- `ball(r=1.0, na=96, nr=64, bulge=0.09, iris=0.62, dish=0.06)` Two shells of one eye: the wet outside with a cornea that stands out by bulge, and the inside with the iris lying flat behind it (dish: how far back).
- `Lids(wide=50.0, up=26.0, low=17.0, tilt=4.0, peak=-0.1, dip=0.15, thick=0.12, fold=0.07, out=1.9, heavy=0.0, gap=0.012, na=120)` The skin round one eye as a net of rings: from inside the lid over its edge, over the bulge the ball makes, into the fold, out onto the face. wide: half width of the opening; up, low: how far it opens above and below the middle; all in degrees. tilt: outer corner higher (+). peak, dip: where along t
- `Lids.one(self, shut=0.0, pitch=0.0)` (rows * na, 3) for one moment, in radii.
- `Lids.sit(self, v, f, centre, R, r, sink=0.03, normals=None)` Lay the skirt on the head: v, f the head's skin at rest, centre the ball, R (3, 3) the eye's frame there (columns: look, left, up), r its radius.
- `Lids.at(self, shut, pitch=0.0)` (frames, points, 3) in radii of the ball.
- `Lids.water(self, V)` The line of water where the lower lid meets the ball, for frames of `at`: (frames, k, 3) middle line and its thickness in radii.
- `Lids.lashes(self, V, shut=0.0, count=90, long=0.5, low=0.35, curl=0.6, uneven=0.35, seed=0, points=7)` Curves rooted on the edge, for frames of `at` (give it the same shut): (frames, count, points, 3).
- `place(P, centre, R, r)` From radii in the eye's frame to the world: P (..., k, 3), centre (frames, 3) or (3,), R (frames, 3, 3) or (3, 3).

## kit.flesh

- `Flesh()` class
- `Flesh.limb(a, b, ra, rb=None, melt=None, flat=None)` A stretch from a to b, ra thick at the start, rb at the end.
- `Flesh.ball(c, r, turn=None, melt=None)` An egg: r one number or three (along its own x, y, z), turn a rotation (3, 3) that places those axes.
- `Flesh.rope(pts, r, melt=0.0)` One long part through many points (a tail, a trunk, a finger, a neck): r one number or one for each point.
- `Flesh.trunk(spine, wide, up, down, square=2.0, side=(0, 1.0, 0), melt=0.0)` A body through measured sections: a rib cage, a horse's barrel, a fish, a skull from behind to the brow.
- `Flesh.muscle(a, b, r, over=(0, 0, 0), belly=0.45, flat=None, melt=None)` One muscle from where it begins (a) to where it holds (b): a spindle, thickest at `belly` of its length, thin at both ends where it turns to tendon.
- `Flesh.cut(melt=None)` The volume added last is taken away instead: an eye socket, a mouth, the hollow behind a jaw.
- `Flesh.both(first=0, plane=1)` Everything added since number 'first' once more, mirrored through the middle (plane 1: y turns to -y).
- `Flesh.at(p)` How far points are from the skin: below 0 is inside.
- `Flesh.skin(h, even=6)` The skin at a mesh width of h: v (n, 3), f (m, 4), outside facing out.
- `Flesh.slope(p, h)` The way out of the body at points on or near it.
- `around(f, n)` A function that gives for every point the middle of its neighbours.
- `normals(v, f)` The way out at every point, from the faces.
- `weights(v, f, A, B, r, soften=8, sharp=4.0, never=None)` Which bone carries which point: v, f the skin at rest; A, B (bones, 3) the bones at rest; r (bones,) the flesh round each (its radius).
- `frame(A, B, S)` Rotations of bones from their two ends and a side direction: (..., 3) each -> (..., 3, 3), columns along, side, third.
- `pose(v, f, w, rest, now, full=8, stretch=True)` The skin on every frame.
- `jiggle(V, soft, fps, f=4.0, z=0.28, most=None, sub=8)` Loose flesh, ears, jowls, a belly, a load of sacks: V (frames, n, 3) the posed skin, soft (n,) 0 firm to 1 loose.
- `swell(V, f, where, how)` Muscle that works, a chest that breathes, a throat that swallows, a cheek with food in it: pushes the skin out along its own normals.
- `work(V, f, v, rest, now, muscles, load=None, say=True, firm=0.06)` Muscles that live: each keeps its volume, so it is thick when it is short and thin when it is stretched, by itself, from the joints.
- `near(v, c, r)` A soft patch for swell and jiggle: 1 at c, 0 at r away (one number, or three for an egg).
- `lie_on(V, floor=0.0, spread=0.6, soft=0.004, thick=None)` Flesh that carries weight goes flat and wide: every point below the floor is lifted onto it, and what was below goes out to the sides.
- `folds(v, along, apart, deep, on=1.0, uneven=0.5, seed=0)` Folds in the mesh itself, for skin that is wider than what it covers (hide at a knee, a trunk, a neck, a wrist, an old face): how far every point goes out along its normal.
- `sheet(E, thick, fine=4, rim=0.0, swell=0.0, seed=0)` A moving net of points (an ear, a fin, a wing's skin, a leaf, a comb, a jowl) as a body with thickness and a round rim.
- `girth(V, v, w, rest, now, joints, least=0.78, say=True)` Do the joints keep their thickness when they bend or turn? Plain weights let the outside of a folded elbow or knee fall in, and wring a turned wrist like a sweet's paper.
- `check(V, f, v=None, say=True)` Is the skin whole, and does it stay whole? Closed (no open edge), and over all frames: no face turned inside out against its neighbours, no point torn far from them, volume kept (a body does not lose a fifth of itself by sitting down).
- `Coat(v, f, lay, length, count, lean=76.0, rise=0.45, clump=0.0, pull=0.5, wave=0.03, uneven=0.25, points=6, dense=None, seed=1)` Strands rooted in a skin (squares), carried by it. Nothing is turned by bones: the lie of every hair is worked out anew from the skin itself on every frame, so over a bent knee it runs along the bend. c = Coat(v, f, lay, length, 200000) P = c.at(V[t]) (strands, points, 3) v, f: the skin at rest. lay
- `Coat.at(v)` (no note)

## kit.likeness

- `seen(points, eye, aim, up=(0, 0, 1))` Places in the world as they stand in a picture: {name: (x, y down)}, in no unit.
- `fit(photo, ours)` What moves, turns and scales ours onto the photo best: returns a function for more places, and the names used.
- `compare(photo, ours, lengths, whole, most=0.08, say=True)` Every length as a share of `whole`, ours against the photo's, worst first; then every place, how far off after the best fit.
- `over(outline, photo, ours, mask, to_mask, out, size=900)` The photo's edge drawn over your body's shadow.
- `lines(photo, ours, drawn, whole, out=None, most=0.025, picture=None, say=True)` The lines INSIDE the outline: upper and lower lid, mouth, wing of the nose, hairline, edge of a muscle, a seam, a panel gap.
- `shadow(v, f, eye, aim, wide=700, up=(0, 0, 1))` Your mesh as a black shape from one side, for `over`: returns (mask, to_mask).

## kit.person

- `turn(yaw=0.0, lean=0.0, side=0.0)` Frames of a trunk part or a head (n, 3, 3), columns ahead, left, up.
- `ap(R, v)` (no note)
- `two(S, W, a, b, pole)` Two bones from S to W, bent towards the pole.
- `Person(tall=1.72, heads=7.6, shoulders=1.0, hips=1.0, legs=1.0, build=0.0, old=0.0)` class
- `Person.solve(pelvis, Rh, Rc, Rd, ankle, ball, way, wrist, palm=None, curl=0.3, out=0.0, knees=0.0, limp=None)` All joints.
- `Person.bones(J)` name -> (from, to, side)
- `Person.centre(J, load=())` The centre of mass (n, 3).
- `Person.ready(feet=(0.0, 0.0), turned=8.0)` It stands at rest, arms a little away, one moment: what skin() grows on, and a first look at the proportions.
- `Person.flesh(J=None)` The volumes of a body at rest, on ready(): soft, no clothes, no sex, no face to speak of: what a grey draft and a dressed figure stand on.
- `Person.skin(h=None, F=None)` The skin at rest and who carries it: v, f, w and the bones at rest (give all four to dress()).
- `Person.dress(J, v, f, w, rest, fps=24, loose=1.0)` The skin on every frame (n, points, 3).
- `Person.muscles(rest)` The big muscles as `flesh.work` wants them, for the skin of this person at rest (the last of what skin() gives).
- `Person.works(J, V, v, f, rest, fps=24, kg=70.0, held=None, on=None, say=True)` The dressed body V with its muscles at work: thick where they are short, hard where they carry.
- `frames(c, J)` solve() at every step of the clock -> the same dict, one row a frame.
- `feet(c, falls, size, took=0.42, step=0.65, lift=0.03, **sole)` Feet set by hand, where every step has its reason (a turn, a rise, a stumble; a steady walk: move.gait).
- `planted(c, J, G)` What stands on the ground, film frames, ready for move.audit(planted=...).
- `over(c, G, soon=0.12, to_side=0.55, wide=0.42, lead=0.06)` Where the weight wants to be, seen from above (n, 2), from the feet of feet(): ahead it goes evenly between them, to the side over the one that carries, and gets there a little before it is alone.
- `within(c, P, pose, soft=0.16, rounds=3)` The hips come down where a leg would not reach: at a long step, at the push-off.
- `rise(c, begin, took=1.8, old=0.0, away=0.36)` Getting up out of a seat.
- `sit(c, begin, took=1.0, old=0.0)` Sitting down: down (0 stands, 1 sits), lean.
- `between(c, p, down, seat, stand_xy, height, pose, least=0.0, early=0.1, rounds=5)` The hips' way between a seat and standing, so that the weight is where it can be carried: on the seat they stay on the seat, off it the CENTRE OF MASS goes over the feet, not the hips.
- `go(c, p, xy, mood=0.0, look=None, arms=None, held=(), seed=0, uneven=0.03, swing=1.0, ground=None, tug=None)` A person who gets somewhere on two legs, at any pace: stroll, walk, jog, sprint, speeding up, slowing down, round a bend.

## kit.marks

- `ball(r)` The underside of a ball of radius r: heights above its lowest point (np.inf where it is not).
- `sole(length, width, heel=0.25, edge=0.15)` The underside of a shoe or a paw, longer along u: flat, round at its edge, the heel end a little deeper.
- `press(x, y, fps, frames, bodies, rim=0.6, back=(0.0, 1.0), slope=38.0, ground=None, sub=3, seed=0)` x, y: the grid's coordinates (1-D, same step both ways).

## kit.skinned

- `fur(name='Coat', rough=0.32, cross=0.38, coat=0.0, shift=2.0)` A strand material that takes its colour from the strands themselves ("tint").
- `Body(name, v, f, V, fps, mat=None, start=0, tint=None, smooth=1)` class
- `Body.coat(C, root, tip, radius, mat=None, taper=(0.8, 1.0, 1.0, 0.85, 0.6, 0.1))` root, tip (strands, 3) linear colours; radius: thickness of a hair at its middle, metres (a short dog's coat .00003, drawn .00006 when there are too few).
- `Body.go(frame)` (no note)
- `go(frame)` Every body, and the scene, to this frame.
- `follow(ob, places, turns=None, start=0)` A camera, an eye, a prop that goes with a body: places (frames, 3), turns (frames, 3, 3) as straight keys, so its own smear is right.
- `eye(name, L, at, R, r, shut, gaze, fps, skin, iris, clear, start=0, tint=None, lash=None, rest=None, shape=None)` A whole eye in a head that moves.
- `_Curves.when(t)` (no note)
- `aim(eye, at)` Turns for a camera that looks from eye (frames, 3) at at (frames, 3).
- `rigid(v, V, who)` The turn and place, on every frame, of a part that moves as one piece (a skull): read off the points `who` of the skin that only it carries.

## kit.waves

- `pool(x, y, fps, frames, bodies=(), drops=(), depth=0.3, calm=1.0, sub=4, before=1.5, breeze=0.0, seed=0)` Heights of the water, (frames, len(y), len(x)), about 0.
- `sheet(x, y, H, level=0.0)` The pool as a moving skin: v, f, V for `skinned.Body(name, v, f, V, fps, mat)`.
- `falling(lets_go, path, fps, frames, level=0.0, size=0.004, seed=0)` Drops that let go of something moving (a wet chin, a trunk, a hand, an oar).
- `foam(x, y, H, fps, start=2.0, thin=0.8, thick=4.0, flow=(0.0, 0.0), depth=0.3)` How much foam lies on the water, (frames, len(y), len(x)), 0 to 1.
- `spray(hits, fps, frames, level=0.0, much=1.0, seed=0)` Drops thrown up where something strikes the water.
- `flung(places, fps, floor=0.0, holds=6.0, much=1.0, size=0.0012, dry=0.35, seed=0)` Water thrown off by a thing that shakes, spins or stops short: a wet dog, hair, an umbrella, a wheel, a brush, a hand.
- `wet(touched, fps, film=6.0, dark=600.0, before=None)` What water leaves behind.
- `stream(depth=0.03, speed=0.5, half=0.12, fall=0.02, ripple=0.004, stones=(), seed=0)` Water that runs along x: a gutter, a brook, a wake behind a ship.
- `afloat(height, flow, size, seconds, fps, at=(0, 0), heading=0.0, weighs=0.3, wind=(0, 0), stones=(), bank=None, drinks=0.0, sub=8, v0=None)` What a floating thing does: it is lifted, tipped and carried by the water under it, late, by its own weight, and turned when bow and stern lie in water of different speed.
- `thread(seconds, fps, top, floor, r, speed=0.12, thick=1.0, melt=1.2, seed=0, g=9.81)` Honey, syrup, caramel, thick paint, melted chocolate falling in one string: metres, seconds.

## kit.birds

- `Flock(places, goes, seconds, fps, kind='pigeon', away=None, notices=None, round_=None, wheel=8.0, height=(4.0, 8.0), room=None, speed=0.7, busy=0.7, seed=0, sub=6)` Everything of every bird on every frame: P the body's middle, R its axes (ahead, right, up), head, face, W and F the wings (act.wing), feet, air (it flies).
- `Flock.body(i, who=None, ring=12)` One closed skin from bill to rump for each bird, and its tail: vertices, faces, how many vertices a bird has.
- `Flock.wings(i, who=None)` The wings as arched sheets (thick in front, thin behind), or an end-on wing is a wire: vertices (birds, 2, points, 3), faces.
- `Flock.shapes(i, eye, tone=(0.5, 0.36, 0.62), lens=40, wide=960)` The whole flock for grey.Look: tone of body, wings, tail.
- `Flock.check(s)` Complaints, empty = good: two inside each other, all at once, a planted foot that slides, a flight that climbs without beating.

## kit.blaze

- `Gas(low, high, step, rise=9.0, weight=0.4, cools=1.6, fades=0.25, curl=0.35, wind=(0, 0, 0), ground=None, seed=0)` class
- `Gas.feed(at, r, heat=1.0, smoke=0.6, push=(0, 0, 0), burst=0.0, rough=0.5, h=1.0)` Put burning or bursting gas into a ball at `at` with radius r, now.
- `Gas.hold(at, r, v=(0, 0, 0), heat=1.0, smoke=0.2, h=1.0, licks=9.0, spin=2.0)` A fire that belongs to something that moves (a ball between two hands, a torch, a burning arrow): call it every time step instead of feed.
- `Gas.go(h, swell=0.0)` One time step.
- `glow(heat)` Colour (linear light) of hot gas: dark red, orange, yellow, nearly white.
- `picture(gas, axis=1, dark=9.0, bright=26.0, back=0.55, light=(-0.5, 0.75))` A quick look along an axis (1 = from the front): fire that shines, smoke that hides and has a lit side.
- `over(im, look, fields, low, step, night=0.35, dark=22.0, bright=26.0, flash=0.0, less=3, power=1.0)` Fire and smoke in a grey picture, in front of and behind what is there, and its light on everything around.
- `save(gas, path)` For Blender: the two fields as an OpenVDB file (Blender's own Python has the module).
- `throw(at, n, speed, seconds, fps, away=(0, 0, 1), wide=60.0, size=(0.01, 0.06), heavy=2400.0, ground=0.0, bounce=0.3, seed=0, sub=6, v0=(0, 0, 0))` What a hit throws out: pieces that fly, slow in the air by their size (dust stops at once, a brick does not), bounce, roll and lie.
- `shake(t, hits, lens, strong=1.0, sound=340.0, seed=0)` Camera shake (degrees: pan, tilt, roll) for blasts: hits = [(second, place, strength)]; it reaches the lens with the sound, not with the light, is hardest at once and dies in about half a second.

## kit.carry

- `level(c, want, yaw=0.0, weighs=2.0, skill=0.7, react=0.14, seed=0, startled=())` The way of a load on a living hand.
- `on_top(c, P, R, items, grip=0.35, edge=None, uneven=0.12, seed=0)` What things do that stand on something that moves.
- `slosh(c, P, R, radius, deep, rim=0.02, thick=0.0, seed=0)` The surface of a liquid in a cup, a bowl, a tank that is carried.
- `clear(P, R, outline, bodies, say=True)` Does a tray, a box, a wheel go into the one who carries it? outline: (k, 3) points round the thing in its own directions (add the middle of a large face); bodies as for move.through: {name: (from (n, 3), to (n, 3), radius)}.

## kit.effort

- `effort(J, fps, kg=70.0, held=None, on=None, parts=None, strong=None, soft=0.06, floor=0.0, say=True)` J: {joint: (n, 3)} in metres, z up, as `person.Person.solve` gives them.
- `settle(E, fps, most=0.12)` (n, 2): how to move the trunk along the floor so that its weight stands on the feet it has.

## kit.flames

- `write(F, low, step, folder, first=0, every=1)` The gas as OpenVDB files 0000.vdb ...
- `fire(name='Fire', dark=22.0, bright=1.0, soot=0.035, hottest=2500.0, fold=7.0)` Gas that glows by its heat and goes to dark smoke when it cools.
- `bright(mat, keys)` The strength of fire() over the film, {frame: value}.
- `show(folder, mat, name='Gas', start=0, rough=0.0)` The files of `folder` as one volume object that plays with the scene.

## kit.group

- `alarm(places, threat, seconds, near=4.0, sees=9.0, copies=0.35, slow=0.12, bold=0.35, seed=0, dt=1 / 60)` places: (n, 2 or 3) where they are.
- `together(places, goes, seconds, fps, away=None, speed=9.0, gather=1.6, apart=0.5, climb=0.0, same=1.0, turn=140.0, seed=0, sub=3)` Ways for those that go: each leaves on its own line away from the danger, then they fall in with their seven nearest: keep apart, fly the same way, stay together.
- `crowded(P, room, goes=None, fps=24)` Who comes nearer to somebody than `room` allows, and whether they all start at once.

## kit.grow

- `crown(profile, low, high, n=2600, shell=0.55, lean=(0, 0), gaps=5, lobes=0.0, seed=0)` The room a crown wants to fill, as n points.
- `Tree(room, start=(0, 0, 0), trunk=2.0, leader=0.0, twigs=1.5, step=None, near=1.7, see=9.0, up=0.1, wander=0.16, tip=0.0025, foot=None, carry=2.35, droop=0.0, seed=0, most=14000)` class
- `Tree.skin(sides=(4, 14), thin=0.0, flare=1.5, knots=0.1, P=None)` The wood as tubes: v, f (squares); s.uv (along in metres, round in metres) for bark that does not stretch; s.node: which node each point belongs to, so a sway of the nodes carries the skin.
- `Tree.leaves(per=4, thick=None, spread=0.9, up=0.6, seed=0)` Places for leaves, needles in tufts, blossom, fruit: on wood no thicker than `thick` (default three twigs).
- `Tree.sway(seconds, fps, wind=4.0, heading=0.0, gusts=0.5, soft=1.0, seed=0)` The places of all nodes on every frame, (frames, nodes, 3), in a wind of so many metres a second.
- `bolt(start, end, fps, seconds=0.45, rough=0.16, sides=9, strokes=4, seed=0)` Lightning, an electric arc, a crack that runs: a way that finds itself, jump by jump.

## kit.land

- `hills(n, wide, high, cells=3, rough=0.48, fall=(0.0, -0.35), seed=0)` Raw ground before the rain, (n, n), rows along y: soft noise in seven sizes.
- `eroded(h, wide, much=1.0, steep=38.0, rounds=(14, 8, 4), seed=0)` h (n, n) after long rain; n a multiple of 4.
- `sheet(h, wide, centre=(0, 0))` The ground as a mesh: v, f (squares), row after row.

## kit.ledger

- `Table(path)` class
- `Table.want(name, most=None, least=None, near=None, give=0.0, why='')` What a good one measures.
- `Table.off(name, v)` How far outside its limits a value is; 0 = right.
- `Table.planted(name, measure, good, broken)` Proves that a measure can fail: it has to pass the good one and fail one that you broke on purpose.
- `Table.add(version, values, note='', say=True)` Measures of one version, ALL of them each time.

## kit.soft

- `pressing(a, b, r, way=(0, 0, -1), deep=None)` A finger, a palm's heel, a roller, a foot that presses along `way` (straight down unless told otherwise).
- `lump(size=(0.24, 0.16, 0.09), at=(0, 0, 0.045), step=0.014, uneven=0.12, seed=0, power=2.6)` A closed mass to start from, as grid points filling it: size = whole length, width, height; power 2 = an egg, 4 = a loaf, 10 = a block.
- `_Set.inv(s)` (no note)
- `_Set.shape(p)` Stretch and turn of every neighbourhood now.
- `_Set.pull(p, k)` (no note)
- `_Set.together(p, v, k)` Inner friction: every place gives up part of the speed that its neighbourhood does not share (its turning is left alone).
- `_Set.learn(yields, much)` What was stretched too far becomes the new rest shape; its volume stays.
- `Soft(grid, points, step, firm=0.5, keeps=0.0, yields=0.06, g=(0, 0, -9.81), damp=0.4, grip=0.7, dull=None)` class
- `Soft.step_(h, solids, drag)` (no note)
- `Soft.move(seconds, fps, solids=lambda t: (), sub=10, drag=None)` Run it.
- `surface(grid, smooth=6)` The skin of the points: faces (triangles, turned outwards) of the grid's outside.
- `skin(P, faces, rounds=3, much=0.5)` Vertices for the picture: the outside points, smoothed so that the grid does not show, pushed back out by what smoothing took.

## kit.wear

- `cut(v, f, where, ease=0.012)` A garment from a coarse skin: v, f of the body at rest with cells of 2.5 to 3 cm (flesh.skin(h=.027 k)), where: True for every point it covers.
- `straighten(p, f, much=6)` The cut edges (hem, cuffs, collar) run along the cells in steps: each is smoothed along itself.
- `skirt(v, at, drop, flare=0.6, cell=0.03, ease=0.01, wave=0.05, n=None, folds=9, slit=None)` A skirt or the lower half of a dress or coat, as a tube: v: the body's skin at rest, at: height of the waist, drop: length, flare: how much wider each metre down (0 a pencil skirt, .6 a summer dress, 1.5 a dancer's), wave: folds in it at rest.
- `wear(p, f, v, vf, V, G, hold, fps=24, kg='shirt', slack=0.04, bend=0.05, crease=0.008, skin=0.006, far=0.1, wind=(0, 0, 0), sub=12, it=9, inward=0.006, ...)` The garment on every frame (n, points, 3).
- `check(P, G, v_frames, vf, L=None)` How much of a garment goes through the skin (share of points deeper than 4 mm, worst frame), and how much it moves by itself against a painted one (metres, median and the largest hundredth): 0 is paint, a shirt on a walker about .01 and .04.
- `clothe(p, J, items, fps=24, body=None, say=True, cell=0.027, **how)` Clothes for a person.Person in one call, from the inside out: each lies over the one before.

## kit.whole

- `banded(ab, b, **_)` A x = b for a symmetric positive definite A with a narrow band, lower storage (ab[k, j] = A[j+k, j]): Cholesky in blocks as wide as the band, numpy only.
- `unit(a)` (no note)
- `skew(v)` (no note)
- `expm(v)` (no note)
- `left(v)` (no note)
- `Body(names, heads, tails, parents, base, hinge={})` bones: the ones that are steered (others ride along). hinge: {bone: axis in the world of the base pose} one bend plus a twist along the bone; all others turn freely about three axes, 0 = the base pose.
- `Body.pose(q)` q (T, nd) -> R (T, n, 3, 3), P (T, n, 3); keeps the axes and pivots of every freedom for the slopes.
- `Body.at(b, p)` (no note)
- `Body.along(b, d)` (no note)
- `gap(a0, a1, b0, b1)` The least distance of two bones, whole length against whole length, every moment ((T,3) each).
- `crossings(body, q, pairs, fps=48)` Does a limb pass through another? pairs: (bone, bone, metres their flesh needs between the two axes).
- `fits(body, q, bones, a, b)` Before a hand is asked to rest somewhere: does the limb FIT? bones: the limb's bones in order; a, b: where it starts and where it must reach (T,3) or (3,).
- `dtd(T, dt, k, w=None)` (no note)
- `Plan(body, seconds, fps=48)` The wants. Everything is a row with a weight per moment; weights: 1 means 'one centimetre off (or .06 of a direction) hurts as much as a strong effort'.
- `Plan.w(a, b=None, soft=0.04, much=1.0)` a weight over time: full from a to b, soft edges; one moment when b is not given.
- `Plan.place(bone, p, to, w, other=None, pin=None)` pin: None = a spring, it gives way to other wants.
- `Plan.quiet(bone, p, much=0.05, w=1.0, slow=0.04)` The TIME this point spends on the move has a price (much, for each moment; w: a weight over time), hardly how far or how fast it goes.
- `Plan.off(n)` (no note)
- `Plan.firm(s)` (no note)
- `Plan.slip(least=0.35, limit=0.01)` The scoreboard of contacts: every place held for longer than `least` seconds and what it really does there.
- `Plan.pulls(q, a, b, bones, top=8)` Who lurches it? The force every want puts on the joints of `bones` (the trunk, say) between a and b seconds, largest first.
- `Plan.way(bone, d, to, w, other=None)` (no note)
- `Plan.angle(bone, k, to, w)` (no note)
- `Plan.weigh(bone, p, kg)` (no note)
- `Plan.solve(q=None, rounds=14, ja=0.05, jj=0.0022, say=False, keep=None, firmer=4, near=0.0005)` (no note)
