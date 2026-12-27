---
name: blender-web-3d
description: Use when the deliverable is a 3D file rather than a picture - a GLB or glTF for a website viewer or AR, an STL for 3D printing, FBX, OBJ or USD for a game or other software, or cleaning up a scanned, downloaded or AI-generated 3D model, as in "turn my model into a GLB under 3 MB".
summary: >-
  3D files from Blender: GLB and glTF for web and AR, STL for print, FBX for games, and clean-up of rough models, each checked in an empty scene before delivery.
---

# Web and print 3D files

Status: full

## Fits when

Someone else will open the file: a viewer, a phone in AR, a slicer, a game engine. Not when they want a picture or
clip of the model ("render my STL" is a product still), or depth and mask passes for an AI model (AI model passes).

## Brief

- Target (web, AR, print, game, pipeline): it sets format, size budget, units and up axis.
- Source file and the real size of the thing; which dimensions are measured and which guessed.
- Print: material and minimum wall thickness.

## Read

- [ai-handoff](../../references/ai-handoff.md), "3D files for other tools": the rules per target and the GLB chain.
- [assets](../../references/assets.md), "Making a generated or downloaded model render-ready".
- Calls: `bm.import_model(path, height=)`, `bm.apply_modifiers`, `bm.bake`, `bm.uv_box`, `bm.image_material`,
  `bm.export_glb`, `bm.export_fbx`, `bm.solids`, `bm.count`, `bm.back_faces`, `bm.qa`, `scripts/check_glb.py`.

## Order of work

1. In the user's open Blender, save a copy first; never change their file.
2. Import, delete floaters, real size, origin at the base centre, merge by distance, fill holes, normals outward.
3. Web and AR: one material per part with image textures on UVs (bake procedural or graded ones), 1024 px JPEG,
   under about 5 MB (3 MB for phones and AR); export a still copy at rest.
4. Print: watertight and manifold, millimetres (`global_scale=1000` from metres), wall thickness checked.
5. Game engine: [ai-handoff](../../references/ai-handoff.md), "Into a game engine": a test piece first, fronts outward part by part, simple solids to stop bodies, parts counted before and after.
6. Check the exported file, not the scene: `check_glb.py -- <file.glb or .fbx> --height <m> --parts <n>`, and look at its four views.

## Check

- Size in MB and metres, triangles, textures, origin; `bm.qa` problems fixed.
- Print: no open or non-manifold edges; the size in millimetres said back to the user.
- Licences of anything from a library go in `note.json`; royalty-free add-on assets are not handed over as files.

## Red flags

| Thought | Reality |
|---|---|
| "It looks right in Blender" | Box projection and node grades do not export. Check the file. |
| "Default export settings" | PNG roughness and normal tripled one file: `tex="JPEG"`. |
| "Units are probably fine" | CAD exports are often millimetres and Y-up. Measure. |
| "It opened in the engine, so it is right" | A hundred times too large, mirrored, or hollow gives no error. Read the size there, look from behind, count the parts. |
| "Draco makes it smaller, always" | On for heavy viewer meshes, off for files going to another tool. |
