---
name: blender-product-scene
description: Use when someone wants a picture of their product in a real-looking place rather than on a studio backdrop, made in Blender or 3D - on a table or shelf, by a window, hung on a door or wall, on a bathroom counter, outdoors in sun, snow or a night street, as in "show my soap on a kitchen table in morning light".
summary: >-
  A product in a place, built in Blender: table, window, door, bathroom or outdoors, with one light that explains itself, real contact and a surround the user picks.
---

# Product in a place

Status: full

## Fits when

The product is what is sold and the place makes it believable: a lifestyle picture, "in use", "in situ", on a door,
a table, a sill, a beach. Not when the backdrop is a studio (product still), when the room or the furniture itself
is the subject (interior), when nature is the subject with nothing to sell (nature scene), or when the answer is a
clip that reveals, turns or tells (those modules; build the place here first).

## Brief

- The product's real file and size, and where the real thing goes: hung, standing, lying.
- Which place and time of day; take it from the brand's own words when the ask does not say.
- The surround is the user's taste: offer two or three material directions in one line (or as quick stills) before
  building it. The product must separate from what is behind it in tone or colour ([brief](../../references/brief.md)).
- A photo or video of their own place? Rebuild it instead of inventing one
  ([build](../../references/build.md), "Rebuild a real place").

## Read

One light file and one set file, by the place:

| Place | Light | Set |
|---|---|---|
| table, shelf, window, lamp, bathroom, kitchen | [lighting/place](../../experts/lighting/place.md) | [environment/indoor](../../experts/environment/indoor.md) |
| outdoors by day: sand, water, stone, snow | [lighting/outdoor](../../experts/lighting/outdoor.md) | [environment/outdoor](../../experts/environment/outdoor.md) |
| night, street, wet ground | [lighting/night](../../experts/lighting/night.md) | [environment/outdoor](../../experts/environment/outdoor.md) |
| a door, a wall, daylight close-up | [build](../../references/build.md), "Daylight" | build.md, "Model" (real sizes of the surround) |

Also [product/build](../../experts/product/build.md), [material/surfaces](../../experts/material/surfaces.md) for the
surface it stands on, [props/dressing](../../experts/props/dressing.md), [camera/stills](../../experts/camera/stills.md).
Calls: `sets.table`, `sets.podium`, `sets.tile_wall`, `sets.shelf_blur`, `light.window`, `light.gobo_leaves`,
`light.sky`, `light.place_photo`, `bm.sun_reaches`, `bm.leaf_canopy`, `cam.hero`, `light.meter`.

## Order of work

1. Product, then set (build what the lens sees and build it whole), then camera, then the one light, then meter.
2. Scan the surface the product stands on first. Put the product in contact: sit on hard surfaces, a hairline gap
   behind a wall-hung piece.
3. Decide the shadow you want, then place the sun or window: to the side or behind, never from the camera's side.
4. Layer stills, cold critic with real photos of a product in such a place, final, `finish.develop`.

## Check

- The product's own shadow shows where the camera sees it; contact line looked at 1:1.
- A white product: `bm.clipped` 0. `bm.check` cast: one warm source, neutral or cool fill.
- Real sizes round the product; nothing crowding it; no prop as sharp or bright as the product.

## Red flags

| Thought | Reality |
|---|---|
| "Paste the render into the photo" | Light and contact never match. Build the place in 3D, or get the photo. |
| "A warm key, a warm HDRI and a warm wall" | A sepia cast over everything. One warm source. |
| "Wood will look nice round it" | The surround is the user's taste: offer two or three. |
| "f/2.8 makes it look premium" | A product in a place reads as a miniature. f/5.6-8. |
| "Level, centred, straight on" | Reads as a render: 35-50 mm, oblique, about 1 degree of roll, off centre. |
| "An AI pass will add the room" | Only for what is not the product, with the product masked out and laid back. |
