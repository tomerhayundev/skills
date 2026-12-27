---
name: blender-interior
description: Use when someone wants a room or a piece of furniture itself rendered in Blender or 3D - a living room, bedroom or kitchen picture, a chair, table or shelf design, a furniture render, or their own room rebuilt from a photo, as in "show how this sofa corner could look".
summary: >-
  Rooms and furniture in Blender: a room corner or a piece of furniture at real size, sun through a window, scanned surfaces, or your own room rebuilt from a photo.
---

# Interior and furniture

Status: full

## Fits when

The room or the furniture is what the picture is about. Not when a small product stands in a room and the product is
what is sold (product in a place). These sets are built for what the lens sees: not a floor plan, an architectural
drawing or a whole building (a hut, a stall or a house front seen from outside: [outdoor](../../experts/environment/outdoor.md)). A walk through one or two rooms can be built when everything on the path is; say what a larger one would take.

## Brief

- Which room or piece, real sizes (a chair seat 0.45 m, a door 2.0-2.1 m, a ceiling 2.6 m), and the style.
- Their photo or video of the room? Rebuild it, matched frame by frame
  ([build](../../references/build.md), "Rebuild a real place"), and say which parts are measured and which guessed.
- Materials and colours: offer two or three directions; one palette with one small opposite.

## Read

- [experts/environment/indoor](../../experts/environment/indoor.md): the sets, and "Rooms".
- [experts/lighting/place](../../experts/lighting/place.md): window, sun, fill, evening lamp.
- [experts/material/surfaces](../../experts/material/surfaces.md): scans, fabric, wood.
- [props/dressing](../../experts/props/dressing.md); furniture line in [product/build](../../experts/product/build.md).
- [experts/camera/asks](../../experts/camera/asks.md), "A walk through a room", when the camera moves through it.
- Calls: `room.lounge_chair`, `room.beam`, `room.cushion`, `room.rug`, `room.curtain`, `room.picture`,
  `room.side_table`, `sets.boards_floor`, `sets.table`, `light.window`, `light.practical`, `bm.relief_patch`,
  `scripts/fetch_asset.py search model chair`. The `living_room` scene in `scripts/examples/scenes.py`.

## Order of work

1. Library furniture and plants first (their listed real size), builders next, model only what is missing.
2. Camera square to a wall at about 1.2 m, lens 24-35 for a room (50-60 for a furniture corner), upright lines
   upright. Then the window and sun: the sun across the seat and rug, not the wall.
3. Layer stills; cold critic with real photos of rooms; final, `finish.develop`.

## Check

- Real sizes (`bm.bounds`); furniture rests on the floor (`bm.qa`).
- Plaster relief stays under 2 mm; boards have gaps; no texture repeats in frame; scan pixels are enough
  (`cam.grain`).
- Something cut by the frame edge; nothing lined up in a row.

## Red flags

| Thought | Reality |
|---|---|
| "An 18 mm lens fits the whole room" | Distortion reads as CG; 24-35, square to a wall. |
| "Fill the room with lamps" | One window explains the light; the room answers. |
| "A blurred photo behind will do" | It gives itself away on the first move. Build the far things at real distance. |
| "Perfect cushions and folded-flat cloth" | Sags, seams and creases. |
