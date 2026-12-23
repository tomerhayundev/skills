---
name: blender-product-still
description: Use when someone wants one finished studio picture of a product made in Blender or 3D, on a plain or designed backdrop - a packshot, catalog or shop picture, hero render, print picture, or a render of their product's STL, STEP or GLB file, as in "render my bottle on a white background".
summary: >-
  Studio product stills in Blender: packshots, catalog and hero renders from the client's own file or a builder, lit by surface and checked against real photos.
---

# Product still

Status: full

## Fits when

One picture, one product (or a small set), a studio look: the backdrop is a sweep, a plinth or a designed surface,
not a place. Not when the product stands in a real-looking place (a table by a window, a door, outdoors: product
scene), when it moves (reveal, turntable and loop, film), or when the deliverable is the 3D file itself.

## Brief

Take from the ask and the brand's own site; ask at most one question.

- The product's file (STL, STEP, GLB, photos)? It is the truth for shape and size. None: a builder or a lathe
  profile stands in, and say so.
- What is it for: shop page, feed, print, ad? That sets size and fill ([brief](../../references/brief.md)).
- What is the surface made of (gloss, clear glass, metal, matte, black)? That picks the rig, not the product's name.
- Backdrop: light grey is the safe default; offer three or four when the brand does not decide it.

## Read

- [experts/product/build](../../experts/product/build.md): seams, edges, print, and the "Per product" line for this
  object (what a real one must have).
- [experts/lighting/studio](../../experts/lighting/studio.md): the rig and meter value by surface.
- [experts/camera/stills](../../experts/camera/stills.md): lens, height, f-stop and fill by subject.
- Only if the shot has them: [material/surfaces](../../experts/material/surfaces.md),
  [props/dressing](../../experts/props/dressing.md).
- Calls (grep [api](../../experts/api.md)): `bm.import_model`, `props.place`, `cam.hero`, `light.rig_gloss` /
  `rig_glass_dark` / `rig_glass_bright` / `rig_metal` / `rig_matte`, `light.meter`, `shade.lived_in`,
  `finish.develop`. Start from the nearest scene in `scripts/examples/scenes.py`.

## Order of work

1. Product at real size; `bm.bounds` first, then `shade.lived_in`, then look at it alone on a grey sweep.
2. Set, then camera (`cam.hero`), then the rig by surface, then `light.meter` on the product. Moving the camera
   after lighting a glossy product means lighting it again.
3. Layer stills as the master's Step 3 says, then a cold critic with real reference photos.
4. Final still, `finish.develop`. Print: 300 dpi at print size, 16-bit ([render](../../references/render.md)).
   A cut-out: `rgba=True` with a shadow catcher.

## Check

- `bm.qa(objs)`; `bm.check` says ok; a white or pale product: `bm.clipped` says 0 burnt pixels on it.
- The name faces the lens and reads at the delivery size and at 1:1.
- The rendered brand colour sampled against its hex.
- Real photos available: `scripts/photo_stats.py` beside them.

## Red flags

| Thought | Reality |
|---|---|
| "A flat bright softbox is enough" | In a reflection it is the first thing called CG. A lamp is a gradient. |
| "Raise exposure to rescue the dark product" | Light the product; then meter. |
| "Add two more props" | A weak prop costs more than an empty space. |
| "Straight on, 90 mm, centred, everything sharp" | Turn the product 10-30 degrees so a second side shows form. |
| "I'll shape the product from the photo with a generator" | The client's file is the truth; a generator never makes their product. |
