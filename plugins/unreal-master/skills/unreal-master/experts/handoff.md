# The hand-off from Blender

Decides whether the thing that arrives is the thing that was made. Most trouble here is silent: no error, only wrong size,
wrong side or a lost shine. So the trip is tested first with a dull object, and every arrival is measured.

## What to send, and how

| What | Format | Why |
|---|---|---|
| Objects, buildings, props, whole still scenes | glTF, one `.glb` file | Carries sizes, materials and pictures in one file `[untested: reported, 5.9]` |
| Bodies with bones, vehicles | FBX | The route others proved for skeletons; glTF skeletons have an open fault report `[untested: reported, 5.8]` |
| A large scene that keeps changing in both programs | USD | Can stay linked. Beta in Unreal `[untested: official]` |
| Terrain | A greyscale height picture | Native terrain edits and performs better than a giant model `[untested: official]` |
| Plants | Library plants, or Unreal's own plant tools | A Blender tree with flat leaf cards is the old way `[untested: official]` |

## Where the object comes from

In this order: the person's own model; a library model with a clear licence; one built in Blender from measured photographs
(blender-master when installed); a generated model, only as a reference to measure or for a small thing far away. Write the source and
licence of each beside the file.

## Test the trip once in every project

1. In Blender make a test piece: a box of exactly 1 x 2 x 3 m, with an arrow on its front, the letter R on its right side, one
   shiny and one dull half, and a glowing dot.
2. Send it. Read its size in Unreal: 100 x 200 x 300, because Unreal counts centimetres.
3. Look: the arrow points along +X, the R is readable and on the right, the shine arrived, the dot glows.
4. Write the settings that worked into the project's notes. Every later export uses these, from one script.

## Before leaving Blender

- [ ] True size, and scale applied. The front faces +X, up is Z.
- [ ] The origin is where the object is held: under the feet, at the hinge, at the wheel's centre.
- [ ] Each moving part is its own object or bone, named for what it is.
- [ ] Shapes made by modifiers are applied, and faces look outward. Blender shows both sides, the engine one: check by script, part by part ([how](built.md)).
- [ ] Blender-only materials are baked to pictures: colour, roughness, metal, relief.
- [ ] Unreal names in Latin letters without spaces.
- [ ] Rooms are split into walls, floor and ceiling.

## On arrival

- glTF from Blender 5.2: scale 1.0 is right; Blender +X stays +X; Blender +Y becomes Unreal -Y. A figure that faces +X needs
  no turning. `[untested: reported, 5.9 on a Mac]`
- Import a scene unmerged and place its parts at the world's zero point: their positions are already inside them.
  `[untested: reported, 5.9 on a Mac]`
- The import tool does not save, and does not replace, unless told to. `[untested: official]`
- FBX skeletons: work in centimetres with the scene's length scale at 0.01, and accept the file only when every bone's own
  scale reads 1, 1, 1. A factor of 100 can hide in the root while the size looks right. Name the armature object `Armature`, or
  Unreal adds one more root bone, and switch off leaf bones in the export. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- Left and right: Blender and Unreal are mirrored systems, and the export corrects it. Never "fix" it a second time by hand.
  Check with the driver's view: is the wheel on the proper side? `[run: 2026-12-26, 5.9.0, RTX 3080]` for the mirroring of Y.
- Still models by FBX: the Y side arrived flipped too, on ground made from a height plan. Nothing looked wrong until the plants floated. Lines
  dropped on a grid gave a mean error of 17 cm; with the flip put into the export script, 0.2 cm. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **What feet and wheels touch is not what the eye sees.** Collision uses a simplified copy of a Nanite model. For ground, set the fallback's
  relative error to 0, then measure again. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- Plain colours sent by FBX arrive on a shared simple material and may look burnt white under a true sun. Set them again from real
  values: old asphalt about 0.15, a tyre 0.03. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- Export each movement as its own named clip. `[untested: reported, 5.9 on a Mac]`
- The import switches Nanite on for still models, and again at each re-import. Right for most; check see-through ones. `[untested: reported, 5.9]`
- Glow, attachment points and material changes are lost on import or re-import: set them again by script.
  `[untested: reported, 5.9]`

## Keep one source

The Blender file, or better the script that builds it, is the original. Change it there and send again. A repair made only in
Unreal disappears at the next export.

## Checks that can fail

- [ ] The test piece passed, in this project, on these versions.
- [ ] Size read back in centimetres for every arrival, against the list in the brief.
- [ ] The same view in both programs, side by side.
- [ ] Number of parts, materials and clips: sent equals arrived.
