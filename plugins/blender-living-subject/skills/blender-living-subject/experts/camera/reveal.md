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
| Where it comes from | poured, unmoulded, glazed | `cast.mould`, `cast.pour`, `cast.part`, `cast.run` |
| How it is made | parts wait in the air, then close in order | `reveal.assemble(objs, 4, 74, last=cushions)` |
| That it is one piece | rings land on each other, day breaks | `reveal.slices(ob, 5)`, `reveal.stack(...)`, `reveal.daybreak(sun, done - 8)` |
| Its energy | whips in, hangs, leaves | `snap_ramp(degrees=70, closer=.30)`, motion blur on |

- **Meter first, reveal after**: `light.meter` at full light, then `reveal_light(lights, start, frames, order=, gap=, rise=,
  head=)`, which dims from there. On a dark product raise `head` to .2 or the opening second is black.
- The first frame already holds something: a gleam, an edge. `reveal_light` starts with its first light partly up;
  a black opening frame is a scroll past.
- The answer usually comes by 60% of the shot, then holds 1.5-2 s, still drifting. When the ask is "not until the end", keep it for the last
  1.5-3 s and give every shot before it a new clue, so the wait is a question and not a delay.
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
  16 degree arc that settles (80 frames). Dark to bright is the turn of this story.
  Same product, same set, and that one change of light is the story: with a new backdrop or time of day at each cut
  it reads as pasted clips.

## Jewellery-style studio reveal

One tested way to make a launch feel expensive (others: [asks](asks.md), "Like the big brands"): one dark set, one light plan, **several cameras and real cuts**. One camera that only
backs away was rejected by an owner as flat; seven cameras round the same piece were not. `cam.cut_list(shots, lights,
streak)` gives every shot its own frames, camera and light levels, `cam.render_cuts` renders them.

| Shot | Seconds | What it gives |
| --- | --- | --- |
| Macro over the best detail, side to side, as the light arrives | 1.5 | the first frame a viewer stays for |
| Over the top edge and down | 1.0 | the form |
| Low from the table, 32 mm, looking up | 1.2 | presence |
| Near dark, one glint runs over the detail | 1.0 | contrast, a breath |
| Silhouette, then the light comes up over 15-20 frames | 1.5 | the shape; in 3 frames it reads as an error |
| Macro the other way | 1.0 | touch |
| Hero: swings in, lands, one last line of light | 3-3.5 | a third of the film, still moving at the end |

- Neighbours differ in size, side and brightness. Every shot has its own light event: a line crosses, a lamp comes up.
- Dark ground for a pale piece, and no rim light grazing the foot: a bright sliver there makes it float.
- A lying, rolled camera on a plain face reads as a strip of trim. Keep it for a piece with detail all along.
- Slow it for a calm brand: six shots of 2-3 s, bold crops.

## Born from its material

For cast ceramics, `scripts/examples/cast_reveal.py` is the worked film (about 15 s, six shots, `kit.cast`): a closed white
block and a line of light over its seam; liquid clay climbs to the rim; the halves part and light finds the piece; raw
clay, side to side; glaze runs down and matt turns to gloss; the finished piece, calm.

- **Ask how the piece is really made first.** Poured in a mould is not carved, thrown or printed. No factory for a workshop.
- In the opening shot the mould stays dark and only the piece takes the light, or both go flat white together.
- Hold what it is until the third shot, and do not open on the pour when the brand's earlier films did.
- Raw clay has no gloss at all, glaze has a smooth coat: the change is the event. Bump in the coat crumples the reflection.
