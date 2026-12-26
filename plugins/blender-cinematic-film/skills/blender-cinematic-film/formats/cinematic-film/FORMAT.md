---
name: blender-cinematic-film
description: Use when someone wants a 3D film made in Blender that tells something over several beats - a story, a commercial with a beginning and an end, a brand or product film with shots and cuts or handheld camera, from a storyboard or a script, as in "make a 15 second film of a morning with our kettle".
summary: >-
  Short 3D films in Blender with a story: one idea, one place, a shot list with a reason for each shot, one light, and a board before the render.
---

# Cinematic film

Status: full

## Fits when

Several beats: something starts, happens and ends. A commercial, a short, a storyboard to build. Not when one thing
is withheld and shown (product reveal), the object is only shown from around (turntable and loop), or the user only
needs blocking for an AI video model (AI model passes).

## One idea, one place, one light

Four good shots with different backgrounds, light and time of day read as clips pasted together, not as a film.
A film has **one idea**, said in a sentence, **one place**, and **one light that changes for a reason**; every shot
belongs to it. Cuts between cameras inside that one place are the normal way to build it; one continuous
take suits a calm ask, with an event in it. Sets that differ for no reason belong in separate clips. **Several places on purpose** (a range or a collection, a journey, a montage, one shape in many looks) is a
different film: then something else holds it together and has to be decided first, such as the beat, the same framing of every product, one
colour, or one movement carried over each cut. Check: cover the product in the contact sheet; do the frames still look like one film?

## Brief

- The idea in one sentence, the place, the light and why it changes.
- Length, format, music or not ([brief](../../references/brief.md)). A storyboard becomes a beat list first, shown
  to the user before building.
- Beats with times; what is new in each.

## Read

- [experts/camera/ideas](../../experts/camera/ideas.md): seven kinds of film with an idea in them, by field. Read it
  before the shot list when the ask wants an idea and has none.
- [experts/camera/asks](../../experts/camera/asks.md): several products in one film, a joke, "like the big brands".
- [experts/camera/edit](../../experts/camera/edit.md): shot lengths by mood, beats, cuts that carry, special lenses, sound.
- [experts/camera/cinematic](../../experts/camera/cinematic.md): shot list, one lens family, layers, shot lists by
  kind of film (each inside one place and light).
- [motion](../../references/motion.md): keys, camera paths, speed ramps, timing, drops and physics.
- The light and set files for the place ([experts/README](../../experts/README.md)).
- Calls: `bm.camera_path`, `bm.cuts(..., movers=)`, `cam.coverage`, `cam.push_in`, `cam.slide`, `cam.skim`,
  `cam.rack`, `cam.film` (board, one still a shot, full), `cam.beats`, `hand=`, `reveal.spray`, `reveal.steam`, `snow.fall`, `nature.wind`, `cam.audit`, `finish.look`,
  `finish.develop`.

## Order of work

1. Idea, shot list (size, what is new, move, length, what the cut lands on).
2. Build the one place and its light so it holds from every angle used; the hero still first.
3. Block the cameras, run `cam.audit` and `bm.in_frame`, then a board: a few frames of every shot in a row.
4. Cold critic on the board with the brief; fix; time one frame and say the estimate; render the PNG sequence.
5. Meter once on the hero; one `finish.look` for the whole film; encode; contact sheet.

## Check

- Cover the product on the contact sheet: the frames still look like one film.
- An event in every shot; neighbours differ by two sizes or 30 degrees; cuts on movement.
- The last frame before each cut and the first after it, side by side; the background does not flip light to dark.
- Motion blur off beside cuts; the film ends about 1.5 s after the last information, still moving.

## Red flags

| Thought | Reality |
|---|---|
| "Each shot gets its best set" | Pasted clips. One place, one light; the sets become separate stills. |
| "A cut every second makes it cinematic" | A reason per shot: a new size, side or light. Shots of 1-1.5 s need a hero of 3 s after them. |
| "A move is enough for this shot" | A move alone is a screensaver. |
| "Meter every shot for its best" | Brightness jumps at each cut: meter once. |
| "Render it all, then watch" | Board first. |
