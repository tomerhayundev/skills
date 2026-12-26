# Materials

Decides what a thing is made of and what has happened to it.

## What makes a surface real

- **Roughness tells the story.** Colour says what it is; the pattern of shiny and dull says where hands, rain and shoes went.
- **Wear has a reason.** Edges that are touched, corners that hit, the side that faces the weather, dirt where water stops.
- **Three sizes of variation.** Across the whole object, across a hand's width, and up close.
- **Nothing is pure.** Real black is dark grey, real white is off-white, and few things outside metal are mirrors.
- **Scale is fixed by the world.** Bark, brick and gravel have sizes. Check them against the 1.8 m figure.

## What gives a fake away

One even shine. Scratches in all directions. A visible repeat. Dirt sprayed evenly. Metal that is grey paint. Plastic leaves.
Sharp texture on one object beside a blurred one.

## Order of work

1. Name each material in words: "painted steel, five years outside, washed rarely".
2. Start from a scan when one exists (a texture put into an engine material must be of the kind it expects: ours was made for virtual
   textures, and an ordinary picture turned every trunk flat blue. Compare with the original texture's settings. `[run: 2026-12-26, 5.9.0, RTX 3080]`). Build your own only for what is special to this object.
3. Set size, then colour, then roughness, then relief.
4. Look at it under the scene's own light, from the visitor's distance, moving. Shine only shows in movement.
5. Join it to its place: dust from this ground, wet from this puddle.

## In Unreal

- Make a few parent materials and many variations of them. A change then reaches everything. `[untested: ours]`
- Imported glTF materials may lose their glow. Give glowing parts a project material. `[untested: reported, 5.9]`
- Match imported parts to materials by the slot's name, never by its place in the list. `[untested: reported, 5.9]`
- In a finished game, imported glTF materials turned grey: the parent lacked the "used with Nanite" flag. Copy the parent into
  the project, set the flag, point the variations to the copy, then read the package log. `[untested: reported, 5.9 on a Mac]`
- Something has the wrong colour in the scene? Take one picture of the base colour alone (the capture tool has that mode). If the paint is right
  there, the fault is light, shine or relief, and changing the paint is a waste. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- Some of the engine's materials pass everything through one bundled input (Use Material Attributes). Anything connected to the ordinary inputs is then
  ignored without a word. Add the new part with a Set Material Attributes step before the end. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- A material copy keeps its pictures in its parent. Changing the parent to add something threw the pictures away and the forest turned grey: copy the
  parent too, and change the root only. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- Read the tint of any borrowed material before blaming the light. Bark and needles that came with the engine were tinted blue; a copy
  with a warm tint changed the whole picture. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- Re-importing a model can reset textures, attachment points and Nanite settings. Keep a script that sets them again.
  `[untested: reported, 5.9]`

## Smaller fields

- **Wet:** darker colour, less roughness, softer relief, and water lying level in the hollows. The edge of the wet area is a
  gradient, not a line.
- **Paint and metal:** paint has a thin clear shine over colour. Bare metal gets its colour from what it reflects, so give it
  something to reflect.
- **Leaves:** light passes through. Seen against the sun they glow yellow-green; without this a forest looks like plastic.
- **Skin:** soft light under the surface, and shine that differs between nose, cheek and hand.
- **Cloth:** a soft edge glow at low angles, folds from weight, seams.
- **Glass:** visible by what it reflects and bends. Thickness at the edge.
- **Snow, sand, mud:** they keep marks. Untouched ground beside a moving person looks wrong.

## Checks that can fail

- [ ] Without colour, in grey, each material is still told apart by its shine.
- [ ] No repeat seen from the visitor's usual view, nor from 3 m above.
- [ ] Neighbouring objects are equally sharp up close.
- [ ] A close picture beside a real photograph, in the same light: the first difference named is not the material.
- [ ] The package log has no "Default Material will be used".
