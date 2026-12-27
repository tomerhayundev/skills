---
name: blender-nature-scene
description: Use when someone wants nature itself built in Blender or 3D, with no product to sell - a forest floor, meadow, plants, rocks, sand, water, snow or weather, or a small creature's view, as in "make a misty autumn forest scene" or "falling snow over a field".
summary: >-
  Nature in Blender at ground level: forest floor, meadow, rocks, sand, water, snow and wind, with low side sun and layered cover.
---

# Nature scene

Status: full

## Fits when

The place in nature is the subject. Not when a product stands in it to be sold (product in a place). These builders
work close to the ground and in front of it (leaves to boulders, dunes and a line of firs behind). Trees, roots and ivy are grown with `kit.grow`, hills and
valleys out to the horizon worn by water with `kit.land` ([nature](../../experts/environment/nature.md), `scripts/examples/lone_tree.py`).
Skies full of clouds, and breakers that curl over on rocks, are outside what is ready here: say so. An animal that acts: living subject.

## Brief

- Season, weather and time of day, in one line.
- The viewer's eye: how high above the ground (it decides what must be real geometry).
- Still or clip; one event for a clip (something falls, wind crosses the grass, snow falls).

## Read

- [experts/environment/nature](../../experts/environment/nature.md): the order of cover and the wishes table.
- [experts/environment/outdoor](../../experts/environment/outdoor.md): sand, water, snow, a night street.
- [experts/lighting/outdoor](../../experts/lighting/outdoor.md), or
  [lighting/night](../../experts/lighting/night.md) for moonlight.
- Calls: `nature.wood`, `nature.meadow`, `nature.boulder`, `nature.sun`, `nature.wind`, `camp.moonlit`,
  `snow.field`, `snow.fall`, `snow.firs`, `sets.ripple_sand`, `sets.dunes`, `sets.shallow_water`, `light.sky`,
  `light.haze`, `bm.sun_reaches`. Scenes `meadow_rock`, `water_rock`, `desert`, `beach_overcast` in
  `scripts/examples/scenes.py`.

## Order of work

1. Eye height first. One height map that soil, roots, moss, leaves and props all read.
2. Cover in several sizes: soil crumbs, needles and twigs, moss, small plants, leaves, one or two big things.
3. Close the far edge with trunks, ferns, firs or haze. Low sun from behind or the side, through thin things.
4. Layer stills, cold critic with real nature photos, final; a clip calls `nature.wind(1)` and renders a board first.

## Check

- No horizon line, no two leaves alike, everything rests on the ground.
- Specular stays low (white ferns and grey soil come from too much of it).
- At 1:1: stems are stems, not beads; water has sharp puddle edges.

## Red flags

| Thought | Reality |
|---|---|
| "Scatter one leaf two thousand times" | 6-12 shapes, each instance its own curl, colour and age. |
| "Bare ground between the plants is fine" | Every gap shows the next size down. |
| "Sun from behind the camera shows it all" | Flat, no shadows, no glow. |
| "The camera moves, so it is alive" | Without wind the grass looks frozen. |
