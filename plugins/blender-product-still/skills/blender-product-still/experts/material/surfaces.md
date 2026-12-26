# Surfaces

What gives a render away is sameness. In blind sets that mixed real product photos with ours, the reasons given were
nearly always these four: a pattern that repeats exactly, edges with no accident, a bare simple prop, glass with no
fault in it. Light was rarely the reason.

## Scan or formula

| Use a scan (`shade.scan`) | Use a formula (`kit.shade`) |
| --- | --- |
| wood, travertine, concrete, old plaster: any figure with accidents, seen at under 2 m | glass, liquid, metal, gloss, soft plastic, ceramic, wax |
| the surface the product stands on, first of all | print, dust, drops, knit and weave that must be countable |
| | anything turned or carved, where the grain must run through the solid (a wooden lid) |

```python
shade.scan("Oak", "white_oak_veneer", .5, turn=90, tint="#a87c50", bump=1.3)   # one even board; turn=90 runs the grain into depth
shade.scan("Travertine", "Travertine009", .42, rough=.12)
shade.scan("Wall", "plastered_wall_04", 1.6, tint="#8f8a7a", fallback=shade.plaster("Wall"))
```

- Assets come from the local library; `scripts/fetch_asset.py search|get` adds CC0 ones. Without the asset, pass
  `fallback`.
- **`size` is the real width of one tile.** Look at the scan once before using it: a name says little. "White rough
  plaster" is a crumbling ruin, lovely behind stone, wrong in a kitchen.
- `each=True` for floorboards and bricks: every piece takes its own part of the scan.
- **Pixels**: `cam.grain(camera, product)` gives the scan's pixels per picture pixel where the product stands. Under 1 the
  table smears: smaller `size`, a 4K scan, or `fine` above 1 (pores along the grain, grit in stone; on by default).
- **A table with a finish.** Raw matte wood reads as a flat picture of wood. For a lacquered or oiled table:
  `bump=2.2, rough=-.16, coat=.12, fine=2.2, worn=2`. The broken sheen won a blind comparison in two scenes of two. It
  needs a light in front or beside to break; keep raw wood for boards and rustic sets.
- `worn=.5-1` on any table in use: crossing scratches, nicks, rubbed gloss. 0 for a new counter.
- `tint` pulls the average to your palette and keeps the figure. `turn` runs the grain along the table.
- A tile must not repeat inside the frame. If it does, make `size` larger or move `offset` per part.

## Accidents, by surface

- **Knit:** rows that drift, yarn that changes tone by the row. A perfect dot grid is the first thing named.
- **Leather:** folds across the strap (`leather(creases="Y")`), a thread that sinks at each end, one grain on all parts.
- **Ceramic:** the handle and the body are one piece: `props.fuse([body, handle])` gives the fillet of real clay. Every channel, step, foot and recess has rolled lips: clay leaves a mould and glaze pools, so where two
  surfaces meet there is a radius of one to three millimetres on both sides, and the light runs over it as a soft band. A channel with cut edges reads as milled plastic. What is poured into it stays below the lip, so that the roll is seen.
- **Any made thing**: ask how it was made, and give each edge the radius that way of making leaves: pressed or cast 1 to 3 mm, moulded plastic .3 to 1, sheet metal its own thickness, sawn wood .3 and sanded 1 to 2, cut stone .5. The inner edges as well as the outer ones: a `bevel` on the outline alone leaves every recess sharp.
- **Print:** one layer, laid with `props.stick`. An extruded letter pressed on a wall has two skins in one place
  and breaks into flakes.
- **Dust:** `props.dust(product, 220, fibres=2)`. On black gloss use half.
- **Wet stone:** real relief, and water as a second flat sheet the stones rise out of (`sets.road`). A shiny
  bump map reads as hammered metal.
- **Roughness** never one number: .03-.1 of drift over a hand's width.

## The maker's hand, on every product

```python
shade.lived_in(objs, wave=1, smudge=1, scuffs=1, edges=1, seam="Y")   # after building or importing, before the camera
```

One pass for anything, a client's CAD or GLB included: walls that are not quite flat, grease in the gloss, a few
hairlines, corners rubbed lighter, a mould line. The set keeps its own materials. .3 for new and luxurious, 1 for a
thing on a shelf, 2 for used. It needs real scale: check `bm.bounds(objs)` first. Look at it 1:1; if you can point at the
effect from a normal distance, halve it.

## Finish

`finish.develop(png)` after the render: soft bloom, fine grain, light corners, and `crisp`: the sharpening a
camera picture gets when it is shrunk to a post. Measured: without it our finest detail was about half of a real
photograph's. Never blur a finished render to "make it real".
It also does what a camera does with light and AgX does not: `white` lifts the light end to about 93% (AgX leaves white
paper at 82%, which reads grey and rendered), and `neutral` takes about half of a colour cast out of the near-grey
surfaces, so one warm tint does not cover everything. Set `neutral=0` for a sunset or a candle, `white=0` for a
picture that is meant to be dim. Grain stays at .0022 with almost no colour: measured on real product photos, ours had
been four times too grainy and eight times too colourful in the grain.
**A room with one low sun**: `finish.develop(f, **finish.ROOM, seed=i)`. No white lift, no neutral pull, no sharpening: they flatten its dark side.
**Clips**: `L = finish.look(best_frame)` once, then `finish.develop(f, look=L, seed=i)` for every frame, or
brightness breathes. Check any still against real photographs with `scripts/photo_stats.py`.

**A scanned model has pixels too.** Open its colour sheet before it goes near the camera. A set of ten stones on one 2K sheet leaves each a few hundred pixels: fine far away, mush as a seat or in the foreground.
There take a model with a sheet of its own. Two more signs: streaks running down steep sides (stretched or badly scanned), and a flat place made by pushing bumps down, which smears its rim:
use a larger stone and search for a spot that is flat already. Then bring its colour to the stones around it, or it reads as pasted in.

**Look at a scan flat before it becomes a table.** Some veneer pictures hold two boards of different tone with a hard
seam between them (`oak_veneer_01` does): it lands under the product as a line. Take an even one, or move it with
`offset=`. Pores follow the grain by themselves, whichever way the picture runs.
