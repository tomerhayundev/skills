# Cinematic: more than one shot

One idea said in a sentence, one place, one light that changes for a reason. Cut between cameras inside
that place (`cam.cut_list`); one take is for a calm ask. What reads as cinema is decisions, not effects: a reason for each shot, light from one side, depth in layers, and a
camera that weighs something.

1. **Shot list first**, one line each: size (wide, medium, close, macro), what is new in it, move, length, what the cut
   lands on. Wide to say where, close to say what, and never two neighbours of the same size and angle.
2. **One lens family.** 35 for the place, 85 for the product, 100 for macro. One stop for the whole film.
3. **The camera has a body.** `hand=1` in any move gives slow sway from a person holding still; 0 is a motion rig.
   Never mix the two inside one scene.
4. **Layers**: something near and soft, the subject, something far and soft. Moving sideways then makes depth by itself.
5. **An event in every shot**: a light comes on, a drop runs, a leaf falls, steam turns. A move alone is a screensaver.
6. **Same light across cuts.** The key stays on the same side of the world when the camera moves round.
7. **Board before render**: six frames of every shot in a row, small. Fix there.
8. Grade last and lightly: `finish.clip(folder)` gives every frame one look, measured on the hero.

A creature's or object's point of view: `lens=18-24`, eye 2-6 cm over the ground, `hand=1.5`, and the ground built
first ([nature](../environment/nature.md)).

## From one still to a film

`shots = cam.coverage(c, objs, details=((.5, .8), (.6, .35)))` cuts four shots from a finished hero still: macro, low
medium from the other side, macro from above, hero. Name two details a buyer would touch or read (the hinge, the
stitch, the cap), not two random spots. Then put one event in (`parts.light_up`, `reveal.spray`, `reveal.steam`, `snow.fall`, `nature.wind`).

| Length | Shots | How the time goes |
| --- | --- | --- |
| 5-6 s | 2-3 | one detail, one hero; the hero gets half |
| 7-8 s | 4 | 1.6 / 1.6 / 1.3 / 3.0, what `coverage` does |
| 15 s | 5-7 | place, details, the product in use, hero with the last 3-4 s nearly still for the name |

### Shot lists by kind of film

| Film | Shots, in order | Event | Light |
| --- | --- | --- | --- |
| Launch, tech | `pull_out` from an unreadable detail; `reveal_light`; `sweep_light` over the body; hero `push_in(.10)` | the lamps come on | near black, two rims; the last shot brightest |
| Hot drink, food | macro of the surface; slide past the rim, a prop near the lens; hero, camera almost still | `reveal.steam` | from behind and the side, dark wall |
| Cold drink | `skim` over the drops; rack from the glass to the label; hero | a drop runs, `reveal.spray` | sun behind the glass, a card behind the liquid |
| Craft, wood, leather | `skim` along the stitch or grain; low medium, `hand=.6`; hero | light moves over the surface | one low window |
| Moves by itself (toy, tool, wheels) | locked camera, it enters the frame; low three-quarter `push_in`; from above; hero, it brakes to rest | `parts.roll`, `parts.buzz` | low sun, long shadows on the floor |
| Outdoors | wide with the product small; low through the grass; hero | `nature.wind`, `snow.fall` | sun 15-25 degrees, side or behind |
| Fashion, energy | `snap_ramp`; two half-second details; hero | the speed itself | hard, one source, deep black |

- **Cut on movement.** Both sides of a cut travel the same way on screen; a cut from still to still feels like slides.
- **Change size by at least two steps or the angle by 30 degrees**, or the cut looks like a mistake.
- **End wide enough to see all of it, and hold it longest.** After details the eye wants the whole object.
- **Look at the last frame before each cut and the first after it**, side by side. The background must not flip from
  light to dark, and the set must still be there from the new side: `audit` every shot (`past_set`).
- New angles see new things: a light card in a mirror or a glossy lid, a prop now in front of the product. Set
  `side=-1` to come from the other side, and take the card out or hide it (`light.unmirror`). In the macros `audit`
  always reports `cut`; that is what a macro is.
- The product may start each shot in a new place, but tell the cut: `bm.cuts(shots, end, movers=[car])`. Otherwise
  motion blur draws it twice on the first frame of the shot. Look at that frame.
- Meter once, on the hero. One exposure and one `finish.look` for the whole film.
