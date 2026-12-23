# Reveals

A reveal withholds one thing and then gives it. Say in one line what is withheld: the scale, the shape, the name, the
place. Pick the move that withholds exactly that.

| Withheld | Move | Call |
| --- | --- | --- |
| What it is | opens on a detail nobody can name, backs away | `pull_out(detail=pick(...)[0], close=.22)` |
| Its shape | darkness, a rim, then the key | `reveal_light(order=[top, rim, key, fill], gap=.15, rise=.4)` |
| Its presence | rises from behind the table edge | `rise_over(drop=.9)` |
| The whole shot | something close slides away | `wipe(panel)` |
| What is inside | the lid opens while the lens rises and eases back | `parts.swing(lid, 7, 37, -112)`, `parts.light_up(led, 20)`, `pull_out(...)` |
| How it is made | parts wait in the air, then close in order | `reveal.assemble(objs, 4, 74, last=cushions)` |
| That it is one piece | rings land on each other, day breaks | `reveal.slices(ob, 5)`, `reveal.stack(...)`, `reveal.daybreak(sun, done - 8)` |
| Its energy | whips in, hangs, leaves | `snap_ramp(degrees=70, closer=.30)`, motion blur on |

- **Meter first, reveal after**: `light.meter` at full light, then `reveal_light(lights, start, frames, order=, gap=, rise=,
  head=)`, which dims from there. On a dark product raise `head` to .2 or the opening second is black.
- The first frame already holds something: a gleam, an edge. `reveal_light` starts with its first light partly up;
  a black opening frame is a scroll past.
- The answer comes by 60% of the shot. Then hold it 1.5-2 s, still drifting.
- Pair light with a breath: `reveal_light` plus `push_in(amount=.12, kind="drift")`. Order for glass: both rims, the
  card behind the liquid, top, key, then the wall. With seven lights use `gap=.09, rise=.34`.
- `rise_over` only hides something when the lens starts below a table edge or a prop: el 0-6 and a near edge in frame.
  From 20 degrees up it is a plain tilt.
- `snap_ramp` over 60 degrees looks past most backdrops: read `past_set` first.
- `settle` for pull_out and rise_over: fast away, soft landing.
- **A ten-second launch**: skim or pull_out (2.5 s), reveal_light (3 s), arc (2.5 s), hold with the name (2 s).
  Cut on movement, and change the framing by at least a third at every cut.
- **Assembly** (`kit.reveal`): finish the still, then animate towards it; the last frame is that still. `assemble` suits
  things that really come apart: furniture, a device, a box set. `spread=.34, lift=.10` keeps a chair's cloud in frame;
  soft parts go in `last`. A solid one-piece object gets `slices` + `stack`, and the original takes over at the last
  landing. Tell the client the cut faces are invented: rings on a carved bowl can suggest it was glued up.
- **Steam**: `reveal.steam(at, r, height)`, `at` the middle of the hot surface. A dark wall and a light from behind or
  beside it make it visible; on a pale wall there is none. Works in stills: change `seed` for another moment.
- **Daybreak** needs rims while it is dark: `softbox(..., only=objs)`, then `cam.dim(rims, frames, level)` down to about
  .1 as the sun arrives. Keep the push going after the last landing, or the final second is a still.
- Render the clip, then `finish.clip(folder)`: one look for all frames, measured on the last.
- The set must hold for the whole move: `audit` reports `past_set`.
- **A tested eight-second cut**: pull_out on the shoulder of the bottle, 42 of its 60 frames, so it never shows the
  whole thing; hard cut to black and `reveal_light` with the push (80 frames); cut to the same product in daylight, a
  16 degree arc that settles (80 frames). Dark to bright is the turn of the story.
  Same product, same set, and that one change of light is the story: with a new backdrop or time of day at each cut
  it reads as pasted clips. Under about 12 s, try one continuous take before cutting.
