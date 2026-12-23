---
name: blender-turntable-loop
description: Use when someone wants a clip that shows a product itself, made in Blender - a turntable or 360 spin, a seamless loop for a shop page or site, a showcase move round it, an exploded view or a cutaway, as in "spin my speaker in a loop" or "show the inside of this pump".
summary: >-
  Showcase clips in Blender: turntables and seamless loops with an event beyond the turn, exploded views and cutaways, framed for the whole move.
---

# Turntable, loop and showcase

Status: full

## Fits when

The clip shows the object: its form from around, how it opens, what is inside. Not when it withholds and then
reveals (product reveal), tells a story over beats (cinematic film), or the customer spins it themselves in a web
viewer (web and print 3D files).

## Brief

- Loop or one-way? A shop gallery: 1:1 or 4:5, 6-10 s, seamless ([brief](../../references/brief.md)).
- Which event beyond the turn: an item set in and lifted out, the light crossing the grain, a lid opening, parts
  separating and closing.
- Exploded or cutaway: are the insides known (their CAD)? Anything invented is said to the client.

## Read

- [motion](../../references/motion.md): loops, choosing the move, light sweep.
- [experts/camera/showcase](../../experts/camera/showcase.md), then the light file for the surface
  ([experts/README](../../experts/README.md)) and [product/build](../../experts/product/build.md).
- `scripts/examples/turntable_loop.py`, the worked loop.
- Calls: `bm.turntable`, `bm.wave`, `bm.parent`, `bm.frame(..., turning=True)`, `cam.arc`, `cam.slide`,
  `cam.sweep_light`, `reveal.assemble`, `parts.swing`, `parts.cut`, `bm.apply_modifiers`, `bm.in_frame`.

## Order of work

1. Model every part properly, also the hidden ones: an exploded view or a new angle exposes them. Apply booleans
   before anything moves.
2. Finish the still, frame for the whole turn, then animate: linear for the turn, whole cycles for every sway, so
   frame n+1 equals frame 1.
3. Round, plain object: move the light or slide the camera instead of turning it.
4. Exploded or cutaway: locked or slow camera, the parts carry the motion; cut faces in flat shades of their own.
5. Render a few frames round the turn as a board, then the sequence, `scripts/encode.py`, `--loop 1` to watch the seam.

## Check

- The seam: last frame into first, played. Turning items blurred: shutter .2-.3 or none, the label stays readable.
- Nothing leaves the frame at any angle (`bm.in_frame`); holes and cut faces do not slide as it turns.
- A light, unclipped background (`bm.check` says ok).

## Red flags

| Thought | Reality |
|---|---|
| "A slow spin is the event" | A turn alone reads flat: add one thing that happens. |
| "Orbit this round jar" | Nothing changes: move the light so reflections travel. |
| "Framed on frame 1, so it fits" | A handle or a lid leaves the frame mid-turn: `turning=True`. |
| "Ease the turn in and out" | A loop is linear, or it hiccups at the seam. |
| "The inside is never seen closely" | It is in an exploded view. Build it. |
