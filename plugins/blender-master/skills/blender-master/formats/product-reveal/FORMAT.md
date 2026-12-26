---
name: blender-product-reveal
description: Use when someone wants a short 3D clip that holds something back and then shows it, made in Blender - a product launch, teaser or "coming soon" clip, a reveal from darkness, from a close detail or by assembling its parts, as in "make a teaser that reveals our new lamp".
summary: >-
  Launch, teaser and reveal clips in Blender: one withheld thing, one idea in one place and light, the move that gives it, then a hold.
---

# Product reveal

Status: full

## Fits when

"Launch", "teaser", "reveal it", "unveil": the clip withholds one thing (what it is, its shape, how it is made) and
then gives it. A happy or informative launch need not withhold anything: then show it whole from the first second and film what it does. Not when the product is simply shown from around or looped (turntable and loop), or when the piece
tells a story over several beats (cinematic film).

## One idea, one place, one light

Four good shots with different backgrounds, light and time of day read as clips pasted together, not as a film.
A reveal has **one idea**, said in a sentence, **one place**, and **one light that changes for a reason**; every shot
belongs to it. **Cuts inside that one place are a strong way to build a launch**: several cameras round the same
set, each with its own light event. One continuous take is for a calm ask, and then the light must do something: a
camera that only backs away is weak. Sets that differ for no reason belong in separate clips. **Several places on purpose** (a range or a collection, a journey, a montage, one shape in many looks) is a
different film: then something else holds it together and has to be decided first, such as the beat, the same framing of every product, one
colour, or one movement carried over each cut. Check: cover the product in the contact sheet; do the frames still look like one film?

## Brief

- What is withheld, in one line, and the idea in one sentence.
- Where it runs and how long ([brief](../../references/brief.md)); a feed needs something in the first frame.
- The one place and the one light change.
- The product's file; the name or end line is added in the edit, on a clean end frame.

## Read

- [experts/camera/reveal](../../experts/camera/reveal.md): which move withholds what, with its call. Its cuts and
  multi-shot examples hold only inside this one place and light.
- The light and set file for the place ([experts/README](../../experts/README.md)) and
  [product/build](../../experts/product/build.md).
- [motion](../../references/motion.md): easing, timing, slow motion.
- Calls: `cam.cut_list`, `light.streak`, `kit.cast` (a ceramic piece born from its mould), `cam.pull_out`, `cam.reveal_light`, `cam.rise_over`, `cam.wipe`, `cam.push_in`, `cam.sweep_light`,
  `reveal.assemble`, `reveal.slices` + `reveal.stack`, `reveal.daybreak`, `parts.swing`, `parts.light_up`,
  `cam.audit`, `finish.clip`.

## Order of work

1. Finish the hero still first: it proves the product, the light and the set, and is often the last frame.
2. Write the idea, then the beats with times; the answer comes by 60% of the shot and is held 1.5-2 s, drifting, or at the very end when the user asks for that.
3. Meter at full light, then dim from there with the reveal.
4. `cam.audit` and `bm.in_frame`, then a board of key frames and the cold critic, then the long render.
5. `finish.clip` (one look for all frames), encode, contact sheet.

## Check

- Cover the product on the contact sheet: the frames still look like one film.
- The first frame already holds something (a gleam, an edge); no black opening.
- A stranger names the material right ("ceramic", not "metal" or "plastic").
- `past_set`: the set holds for the whole move. Every cut, if any, looked at from both sides.
- Invented cut faces (slices) are told to the client.

## Red flags

| Thought | Reality |
|---|---|
| "A new backdrop for each shot keeps it lively" | It reads as pasted clips. One place, one light. |
| "Cut to a sunset for the ending" | The light changes only for a reason the viewer can follow. |
| "One camera pulls back, that is the reveal" | Weak. Cut between cameras in the one set, detail passes side to side. |
| "One long orbit, so it is continuous" | A take still needs its event and its change. |
| "Open on black and build" | A black first frame is a scroll past. |
