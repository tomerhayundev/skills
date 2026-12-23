---
name: blender-ai-passes
description: Use when the 3D work feeds an image or video AI model - a grey-box previs to lock camera and timing, depth, clay, normal or mask passes, a control render or first frame for a restyle model, as in "make a blockout my video model can follow" or "give me a depth pass of this shot".
summary: >-
  Blender passes for image and video models: grey-box previs, depth, clay, normal and mask, with the prompt and a measurement of what came back.
---

# Passes for AI models

Status: full

## Fits when

A model will paint over or follow what Blender makes: the render owns shape, camera and timing; the model adds
material and light. Not when the render itself is the final picture or film (the other modules), and never as a way
to "polish" a product that is for sale: an AI pass changes it.

## Brief

- Which model, and its frame size, rate, frame-count grid and clip length: look them up for the model in use.
- What must stay exact: camera and positions (previs) or the object's shape (render control).
- The user's references: character sheets, location stills, voice, their product's file.

## Read

- [ai-handoff](../../references/ai-handoff.md), all of it above "3D files for other tools": both routes, which
  control to give, passes, first frame, prompt template, measuring.
- [motion](../../references/motion.md) for camera paths and drops.
- Calls: `bm.blockout`, `bm.playblast`, `bm.camera_path`, `bm.cuts`, `bm.depth_range`, `bm.depth_pass`,
  `bm.clay_pass`, `bm.normal_pass`, `bm.mask_pass`, `bm.in_frame`, `scripts/encode.py`.

## Order of work

1. Pick the route: **previs** (primitives at real size, flat named colours; lit EEVEE when the model turns the clip
   itself into the picture) or **render control** (RGB flat shades for cutaways and zones, depth plus a first frame
   for real shape, clay when materials are free).
2. One scene script with a look switch, so blocking and first frame cannot drift.
3. Passes: motion blur and depth of field off, one depth range for the whole clip, the model's size and rate.
4. Write the prompt: who owns what, structure second by second from your own cameras, then style.
5. Try two or three seconds first; then measure the result (silhouette IoU, edge offsets) and redo once or drop it.

## Check

- Frame count and sides on the model's grid; depth polarity tested on one short clip; no JPEG control frames.
- Reference numbers match the upload order.
- AI clips are labelled in `note.json`, and the user approves before anything is published.

## Red flags

| Thought | Reality |
|---|---|
| "The video model will fix the shape" | It will not. Shape is the render's job. |
| "Ninety spheres for the fizz" | Leave liquids, smoke and faces to the prompt. |
| "A depth pass for the cutaway" | A cut face is one depth: the layers vanish. Give flat RGB. |
| "Normalise depth per frame" | Values pump. One range for the clip. |
| "Polish the output of another model" | Test a paid model with the raw render. |
