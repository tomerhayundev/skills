# Effects: wind, water, dust, weather

Decides what the world does when nobody touches it, and how it answers when somebody does.

**Studied only in outline:** Unreal's water and its particle system, Niagara. Before the first job in this field read their detail
pages for the installed version (links in [sources](../references/sources.md)), and write what holds here.

## What makes an effect real

- **It has a source, a path and an end.** Dust leaves the tyre, hangs, drifts with the wind, thins out.
- **One wind for all.** Trees, grass, smoke, cloth and ripples answer the same direction at the same moment.
- **Wind comes in waves.** It crosses the field; you can see it arrive. Trunk slowly, branch faster, leaf fastest.
- **It belongs to its light.** Dust and mist glow against the sun and vanish with the sun behind you.
- **Amount fits cause.** A slow truck on damp ground lifts almost nothing. Dry sand at speed hides the car behind.

## What gives a fake away

All plants swaying together. Dust on wet ground. Smoke that is a row of pictures turning. Rain that leaves everything dry.
Water with no edge, no depth and the same wave everywhere. An effect in every shot because it was easy to add.

## Order of work

1. Decide the weather and the ground's wetness in the brief. They choose the effects for you.
2. Wind first: direction, strength, gusts. Everything reads from it.
3. Water: level, depth, edge, then movement, then reflection.
4. Contact effects: foot, tyre, hand, each tied to the moment of touch.
5. Air: mist, dust in a ray, insects. Few, and near the light.
6. Take each one out once. Keep only what is missed.

## In Unreal

- Tree and plant wind for Nanite Foliage comes from the Dynamic Wind plugin. It needs a plant with bones and a data file that
  sorts them into trunk, branch and leaf groups. One global direction. Experimental. `[untested: official]`
- In 5.9 that plugin can also push plants with local forces, such as a blast or a passing body. `[untested: official]`
- The older way, moving points inside the material, is quick to add when all plants share one parent material: a slow sway that grows with height, a
  branch that swings as one piece with its tip a little late, a very small slow leaf movement, and one gust that travels over all of it. Measured on a forest of
  60,000 things it took the game from 20 to 28 ms a frame, and far branches smeared a little (the cause is two points down). So: good for a film; for play, only
  on what stands near, or the plugin above. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **Sway, not tremble.** Our first wind shook the needles twice a second, and points 25 cm apart went different ways: it read as flicker. What read as
  leaves: the trunk about once in 5 seconds, a branch once in 2 to 3, the leaf at most once a second and under half a centimetre; the timing taken from the tree and the
  side the branch grows on, so that everything on one branch moves together. Followed points became almost twice as smooth. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **Leaves that sparkle in the game while the film is calm: a false movement signal.** The game smooths each picture with the ones before, and asks every leaf how far
  it moved. For our plants, moved inside the material, that answer was wrong, so the smoothing was thrown away. The proof: with game time frozen (`slomo 0.0001`) the leaves
  still jumped. `r.Velocity.EnableVertexDeformation=0` and `r.MotionBlurQuality=0` under `[SystemSettings]` in DefaultEngine.ini: jumping points fell from 41% to 15%, the
  crowns came out twice as sharp, at no cost in speed. The price: quick leaves trail a little and the sway looks smaller, so it suits a breeze, not a storm. Changing the wind alone had done nothing here. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **Prove that the wind blows.** Film a still camera and measure how far the canopy moves against the ground. Our first wind was connected, reported success, and moved
  nothing: canopy and ground scored the same. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- Rivers, lakes and seas: switch on the Water plugin. It draws them along curves, shapes them together with the terrain, and
  brings waves, floating, foot ripples and boat wakes, with example levels inside its own content folder. `[untested: official]`
- Dust, smoke, sparks, spray and rain: Niagara. One system holds several emitters; each says how a particle is born, changes and
  is drawn. Begin from a shipped example and change it. `[untested: official]`
- Rain is five parts, in this order of worth: wet surfaces, water lying in hollows, rings on that water, a greyer distance, falling
  lines near the camera. The first two belong to [materials](materials.md). `[untested: ours]`
- Mud under a wheel: a dark wet track, a small splash tied to wheel speed, and dirt that grows on the body. Ground that really
  changes shape is a job of its own; say so before promising it. `[untested: ours]`
- Local forces, plant bones and particles are heavy: measure before and after each. `[untested: ours]`

## Smaller fields

- **Still water** mirrors the far bank, and shows its bed near your feet. **A stream** is fast in the narrow, slow in the wide,
  white only where it hits. **A waterfall** breaks into threads, falls at the true rate for its height, and raises mist.
- **Rain:** dark ground, rings in puddles, drips from edges, a softer distance. The falling lines matter least.
- **Snow:** drifts by the wind, gathers on the sheltered side, quiet sound.
- **Fire:** the light it throws is more important than the flame.
- **Fog:** lies low and moves slowly past fixed things.

## Checks that can fail

- [ ] Stop the camera for ten seconds: something moves, and nothing repeats visibly.
- [ ] Everything in the picture agrees on the wind's direction.
- [ ] A height divided by the fall time of its water or leaf matches real footage.
- [ ] Every contact effect starts on the frame of contact.
- [ ] Frame time with and without the effect is written down.
