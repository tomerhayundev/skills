# Motion: cameras, light, loops, liquids and timing in Blender

Anything that acts by itself, is thrown, falls or hangs: [experts/motion](../experts/motion/README.md) first. This file is for what an operator and a lighting crew do, and for Blender's own tools.

## Keys and easing

- `bm.key(ob, frame, location=..., rotation_euler=...)`, then `bm.ease(ob, "BEZIER")` for moves that start and
  stop like an operator, `bm.ease(ob, "LINEAR")` for loops and constant spins. `bm.fcurves(ob)` reaches the
  curves in both the old and the layered (4.4+) action layout.
- Key a few points on a camera path and let Bezier smooth them; keying every frame by hand gives robot motion
  unless it comes from a formula (a solved landing, a physics time curve).
- A loop: the last frame equals the first; render frames `start .. start + n - 1` so the seam frame is not doubled
  (`bm.turntable` sets this). Everything else that moves must also complete whole cycles in those n frames:
  `bm.wave(ob, prop, index, amount, n)` keys a sine sway that does (the camera rising 2 cm, a key light on an empty
  pivot sweeping 25 degrees across the grain). Parent a light to its pivot with `bm.parent(light, pivot)`: setting
  `.parent` by hand moved the light inside the product in a test. Booleans: apply them (`bm.apply_modifiers`)
  before anything moves, or the cutter stays put while the object turns and the holes slide across it.
- Every loop goes through `python ${CLAUDE_SKILL_DIR}/scripts/loop_seam.py <clip or folder>` before it is delivered: it finds a jump, a doubled frame, a change of
  speed and a bounce at the seam, which are easy to miss when you watch the clip once.
- A product-page loop needs an event beyond the turn: an item set into it at the start and lifted out at the end,
  the light crossing the grain, a lid opening and closing. A turn alone scored 6.5/10 with a shop owner's eye.

## Choosing the move

| Move | When | Watch out |
|---|---|---|
| Push-in (dolly 15-25%) | A reveal, a detail, the end of a story | Keep it eased; it must read in the first second |
| Orbit (camera on an empty, `bm.orbit_camera`) | Showing form of a non-round object | Round objects show nothing turning: move the camera so reflections travel, or sweep a light |
| Light sweep | Glossy products, a premium feel | Animate an area light's rotation; the highlight crossing the face is the event |
| Rack focus | Two subjects at different depth | Animate `dof.focus_distance` |
| Through the action | Liquids, mechanisms, builds | Camera at the object's scale, inside the event; arc up and over instead of pulling straight back through geometry |
| Real cuts | A launch or a film of any length, inside one place and light; one take for a calm ask, a walk through a place, or when asked | Several cameras bound to timeline markers; different angle and distance per shot; the product need not be in every frame |
| Foreground reveal | A place, a set, an environment | Slide past a dark element close to the lens (a rock, a pillar, a door frame) to uncover the set: the fast-moving foreground against the slow background is the parallax that sells depth; haze toward the distance (atmosphere layer) sells the scale. Keep the foreground out of focus and off the subject |
| Specimen film | A craft or natural-material object (wood, stone, ceramic, leather, a tool) | An editorial card (the object small on white or paper, a short text block) opens and closes a slow macro travel along the material at shallow focus, over its cut face or end grain. Calm, archival, no music hits; the material is the event. Model the end grain or cut face properly first: rings and radial cracks on wood, the break of stone |

Small moves do not read: a 25-degree orbit over four seconds looks static in a feed. Make the change obvious at
phone size.

## Brief the camera like an operator

Never ask for "a cinematic move": write the shot list as for a camera operator: the path (rails), what it aims
at, the cuts with their times, where it speeds up or holds. Build each move with `bm.camera_path(cam, points,
target, frames, offset=...)`: the camera travels an editable bezier (move one point to change the move, no
re-keying) and aims at a target; a small `offset` beside the subject's centre reads like a person framing, a dead
centre reads robotic. `bm.handheld(cam, 0.2-0.5)` adds a subtle sway when a move feels too smooth; over 1 it
looks shaky.

**Speed ramps** (the commercial signature): the camera slams in, holds a beat, accelerates into the next cut.
Key the path's `offset_factor` with three or four keys (fast-slow-fast) and set Bezier handles, or cut on the
slow part so the cut hides inside the ramp.

**A 10-15 s product ad, one classic structure** (for a glossy product with no story of its own; do not use it for the next ask as well): 0-1.5 s a first
gleam, colour or shadow; 1.5-3.5 s macro on one material, shallow focus; 3.5-6.5 s the hero with a slow push and a light sweep,
held 1-2 s; 6.5-8.5 s one feature beat or rack focus; 8.5-10 s a clean end frame held 2 s, rendered without text
so the type is added in the edit. Shot vocabulary clients expect: hero, detail close-up, exploded or technical
view, in-use or lifestyle, 360 turntable. One master scene makes all of them.

## Recipe: light sweep on a glossy product

The cheapest premium event: a long strip light travels round the product so the highlight runs across it and a
pool of light crosses a polished floor.

```python
piv = bpy.data.objects.new("SweepPivot", None); bpy.context.scene.collection.objects.link(piv)
piv.location = (0, 0, h * 0.5)                                # h: product height
strip = bm.area_light("Strip", (0, -0.6, h * 0.5), (0, 0, h * 0.5), size=0.06, size_y=h * 3, power=60, k=6000)
strip.parent = piv; strip.location = (0, -0.6, 0)             # radius 0.6 m for a 10-30 cm product
bm.key(piv, 1, rotation_euler=(0, 0, math.radians(-100)))
bm.key(piv, 150, rotation_euler=(0, 0, math.radians(90)))
bm.ease(piv, "BEZIER")
strip.data.energy = 0;  strip.data.keyframe_insert("energy", frame=1)
strip.data.energy = 60; strip.data.keyframe_insert("energy", frame=20)   # fades up from darkness
```
A dark backdrop and a dim key keep the strip's highlight the brightest thing in frame; pair it with a slow
push-in so the camera finishes where the light lands.

## Timing

- 30 fps for vertical video, 24 for film. Cut on the music's grid.
- End about 1.5 s after the last information, on motion. A 2-3 s hold at the end is a dead tail.
- Slow motion: give every moving system its own clock (`tau(frame)`, 1.0 real time, 0.06-0.15 slow) and render
  at that true time step. Never interpolate frames afterwards: water and fine motion smear.
- Motion blur: Cycles shutter 0.45-0.5; turn it off on the frames beside a cut and on every frame sent to an AI
  model as control or first frame. Drops that loop: key them at each wrap too, or blur smears one back to its start.
- A mesh rebuilt every frame (a voxel remesh over a pour, a fluid cache) gets `ob.cycles.use_deform_motion = False`:
  when two neighbouring frames happen to have the same number of points, the blur joins unrelated points and that one
  frame comes out hatched. Find such frames by comparing each with the mean of its two neighbours.

## Drops, bounces, slow motion

`bm.drop(ob, start, height, slow=0.25, bounces=2, restitution=0.35)` keys a real-gravity fall onto the object's
spot: at real speed a 20 cm drop lasts about 6 frames at 30 fps, too fast to read, so product ads use 4x slow
motion (slow=0.25), rendered at that true time step. It returns the frame where the object comes to rest.

## Liquids, particles, physics

- Hand-built water (a ballistic tube with varying radius, displacement driven by a moving empty, drops breaking
  off near the end) reads better and renders faster than a fluid simulation for short product shots, but it is the
  hardest thing to make look real: falling liquid needs a rounded front and a varying radius (a cut cylinder
  reads as a stick), a rising head is a low flattened swell (a dome reads as a marble), wet stones are glossy but
  not chrome (roughness 0.12-0.2), thin water casts no shadow (turn shadow visibility off), and splashes need many
  drops, size and slow motion. Inspect water at 1:1, never on a downscaled sheet.
- Rings and ripples: a geometry-nodes position offset driven by one time value.
- Rigid bodies: bake to keyframes (`bpy.ops.rigidbody.bake_to_keyframes`) so every render process sees the same
  motion; use simple colliders (a big concave mesh collider can stall the bake).
- Cloth and fluids: bake to a cache folder with an absolute path before rendering; the 5.2 node-based cloth and
  hair are still experimental.
- A rendered state may change only what truly changes (water arriving darkens the wet stone; it does not recolour
  the dry ones).

## The build-up clip (a bonus deliverable)

The numbered layer stills from SKILL.md Step 3 make a short "from blockout to final" clip: each layer for 1-2 s
on the same locked frame, a thin progress bar, a split frame of first and last at the end. It is a format that
travels well on social feeds; offer it when the user is making content.
