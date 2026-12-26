# World and landscape

Decides where we are and why anyone would take another step.

## What makes a place real

- **It has a cause.** Water ran down and cut this valley. People walked here, so there is a path. Plants grow where light and
  water allow. Before placing anything, write three sentences of history.
- **Every size is present.** Mountain, hill, tree, bush, fern, stone, leaf. A world feels empty when a size is missing, most
  often the ones between knee and ankle.
- **Things gather.** Young trees stand near old ones, stones below cliffs, leaves in hollows. Nature is clumps and gaps.
- **Edges are mixed.** Forest becomes meadow through bushes and tall grass. A clean line looks built.
- **There is always a next thing.** From any point the eye finds a destination, and the way there is partly hidden.
- **Dark, then open.** A closed place makes the open one large. Plan the reveal and where the visitor stands for it.

## What gives a fake away

Trees all of one age. Objects standing on the ground instead of in it. A texture that repeats in rows. Grass that ends in a
circle around the camera. A road with no wear and no edge. A horizon that is only sky. Everything equally detailed.

## Order of work

1. Decide the sizes from how the visitor moves. A real walk covers about 80 to 100 m a minute, a brisk walk in a game (2.3 m/s) about 140; driving at 50 km/h covers 830 m.
   Build what will be seen, and only a silhouette beyond.
2. Large shapes in grey. Stand at eye height at five points along the route and take a picture from each.
3. The route, the destination, what hides and what shows it.
4. Ground: at least three surfaces. In nature they mix by slope, height and wear; in a built place each has an owner and an edge (road, kerb,
   pavement, doorstep), and wear, water and repairs cross those edges.
5. Large things (trees, rocks, fronts, monuments) by hand where the visitor looks, by rule elsewhere.
6. Middle things, then small, then litter: bushes and leaves, or benches, bins and scraps.
7. Traces: tracks, a broken branch, a fence, a puddle in the rut.
8. The far distance: ridges in haze, one behind the other.

## What the person passes close, in any place

Learned in a forest, by looking and by blind critics. The left column is what was run there. The other two are the same principle carried
over, not yet run: `[untested: ours]`

| In the forest it was | In a street or a city | In a room |
|---|---|---|
| Ground, stones and dead wood drawn by code looked fake near the eye | Paving, kerbs, walls, doors, bins | Floor, table top, cloth, handles |
| Scans pasted on top until they were sunk, turned and tinted | Kerb, pole and wall need a dirty joint with the pavement | Furniture presses into a rug, stands off the wall |
| Moss and path met in a clean line until patches broke it | Asphalt and pavement: dust, weeds, patched repairs | Wall and floor: skirting, wear at the door |
| One bad part inside a mesh repeated thirty thousand times | One window, one air unit, one parked car seen in every street | One book, one tile, one chair turned the same way |
| Bare strips where the plan had planted nothing | Empty roofs, back yards and street ends | Empty shelves and corners |

- **What code draws has a ceiling near the eye.** Critic after critic named the same faults first: moss, bark, stumps, stones and sticks that
  we had shaped and painted by code. The last two praised the needles, which came with the engine's own plants. Tuning moved the place from about 4 to about 6 of 10
  and then stopped. So for everything the person passes within five metres, look for scanned models and ground first (the person's yes for
  the source and size), and keep code for the plan, the land and the far things. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **Scans moved the picture where more code had stopped.** The same forest, cameras and light, with scanned stones, stumps, dead wood and ground: one blind
  critic took the scans in two places of two (barely, clearly), and after repairs another in three of three (barely, clearly, barely). The scores stayed low (4 to 5.5 of 10), because
  what was still made by code gave it away: round moss mats, straight twigs, the seam of path and ground. Replacing those won again in two of two (barely, clearly; 5 to 5.5). So change everything near the eye, not only the big things. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **A free library before a home-made prop.** Poly Haven gives scanned ground, bark, stones, stumps and roots under CC0 (any use, no credit needed), with no
  account, and it groups things that belong together by place. Its public list tells the size of every file beforehand, so the person can be
  told source, licence and total before anything is fetched. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **Bringing a scan set in.** One file often holds a row of separate things. Split it in Blender, put each origin at the bottom centre, look at every
  piece in one sheet, and check the size in centimetres again inside Unreal: our first export was a hundred times too large, and only the
  printed sizes showed it. One parent material with colour, normal, packed map and tint, and an instance for each set. Read which way the
  normal map is made (its name says gl or dx) and flip green for gl. A set may lack the packed map: build it from what it has. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **A scan dropped in raw looks pasted.** Put it on the ground by a trace, turned to the slope. Long things take two or three traces along
  their length and turn only around that length: ours first stood up like pegs. Sink stones, let moss grow on what faces up, bring
  the colours toward the place's own, and vary size. A shape with a strong outline (a forked branch) shows its repeat first: use fewer. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **Small scans become ground when they are gathered.** One scanned moss plant is a few flat cards. Several hundred, planted in Blender into
  patches with a ragged outline, thinner and lower at the rim, make an edge that no painted mask gave. Set the patches where two kinds of ground meet, not
  evenly. A scan on clean black without transparency: make the mask from the brightness and spread the colour past the edge. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **When something looks fake everywhere, find the one mesh that makes it.** Thin black rods crossed every picture. We thinned the twigs twice and
  nothing changed: the rods were a few sticks inside the needle carpet, repeated thirty thousand times. List what each repeated mesh holds, remove
  the fault there, and look again. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **A bare strip is often a hole in the planting, not a bad ground.** The pale line on the path and the smooth ridge at its end were places the plan
  had skipped. Compare the edges of the planting with what the camera can see. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **Solid where a person would be stopped.** Scans come in without collision. Large ones can use their own shape for it; litter gets none. Then walk
  into one of each kind, in the running game. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **Work in a copy of the level, and check the name of the open level before each change.** Ours was copied but not saved, the
  load failed, and the next script changed the old level. Save the copy, load it, compare the name, then write. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- Scanned rocks, plants and ground: Epic's library on Fab. The person signs in and accepts its licence. The 5.9 preview did
  not save imported items by itself: save everything after adding. `[untested: reported]`

## In Unreal: land and plants

- Terrain comes from a heightmap whose side follows `components x quads + 1`; 631 and 4033 are valid. Keep to 1024 components
  or fewer. `[untested: official]`
- Terrain edit layers can be made, named, moved, hidden and weighted from Python through the Landscape Editor Subsystem, new
  in 5.9. `[untested: official]`
- Scatter by rule with the Procedural Content Generation tools (PCG). Ask the running engine for its PCG toolset and read the
  graph back after building it. `[untested: official]`
- Ask for "a procedural city" and you may get boxes placed by hand. Check that a graph exists, change its seed, and see the
  place change. `[untested: reported]`
- Real plants: switch on Nanite Foliage in the project's rendering settings and restart. Use leaves made of real geometry,
  not flat cards with holes, and set Shape Preservation to Voxelize so crowns keep their volume far away. Experimental.
  `[untested: official]`
- **Trees come with the engine.** The Procedural Vegetation Editor plugin (off by default) holds sample recipes: a conifer of
  about 23 m, a broadleaf tree, a shrub and a ground plant, with bark and leaves. No download, no account. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **Grow different ones instead of repeating one.** Through its editor subsystem: copy a recipe, change the random seed in each Grower
  node, execute, export as a still model with Nanite foliage. A ground plant took seconds, a shrub 15 s, a broadleaf tree 25 s, a conifer
  2 to 3 minutes. The editor answers nothing meanwhile, so grow first and build after. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- They arrive clean, and one glance shows it. What closed most of the gap: thickness varied apart from height, a slight lean, a separate piece
  of roots at each foot, dead twigs on the lower trunk, and a warmer copy of their bark and leaf colours, which lean to blue. The
  still models do not move in wind. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **Plan outside, place inside.** Write every plant and stone to one file (what, where, turn, size, lean) with a script that knows the ground's
  height, then let one editor script place them as instances. 44,000 things went in within seconds, so the whole place can be rebuilt after
  every look instead of being repaired by hand. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- Setting Shape Preservation on mats of thousands of tiny pieces made one import take minutes. Do it once, not in the
  script you run after each look. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- Export into the project's own folder. The recipe's own target is inside the engine and is refused. `[untested: official]`
- Its files broke between 5.7 and 5.8, so export finished plants and keep the graph as a source only. `[untested: official]`

## Smaller fields

- **Roads and trails:** width from what uses it, a crown or ruts, loose stones at the edges, plants leaning in. A road sinks
  into the land; it is never laid on top.
- **Buildings and anything else that is built:** [built things](built.md) holds the whole of it, also the kit of parts for a street or a station. For the land: read the ground's
  height at every corner first, cut the foot to it, clear the plants in the wall and the way, and leave the signs (stumps, a worn way, thin growth in the shade). `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **Cities:** start from the cause: water, a road, a wall, then what was built when. That gives the bends in the streets and the mix of ages. Plan in
  layers, each in the same outside file as the plants: streets, blocks, plots, building shells, ground floors, street things, traces. Repeat parts (a
  window, a balcony, a cornice), never whole fronts. The ground floor and the pavement take most of the work, since they are what one passes close; upper
  floors need outline and depth, distant blocks only a silhouette. Life at street level carries it: signs, bins, wires, parked things. Finish one
  street corner to the end and judge it before making the rest of the city. `[untested: ours]`
- **Water in the land:** it lies at the lowest point, is level, darkens its banks and has its own plants.

## Checks that can fail

- [ ] From each of the five points: a near, a middle and a far thing, and a destination.
- [ ] A 1.8 m figure stands beside each kind of object and looks right.
- [ ] Twenty random placed things: none floats, none is sunk past its base. Measure it: drop a line at a grid of points and compare the ground found with
      the ground planned.
- [ ] From above, no rows and no equal spacing that the place's own history does not explain.
- [ ] At the end of every line of sight (between trunks, down a street, through a window) there is more of the place. Bare lit ground beyond the last
      thing shows as a bright wall: carry the place further, and darken what is out there.
- [ ] The route can be crossed end to end, and no one falls out of the world.
- [ ] Beside a photograph of such a place (or the style's own pictures), a stranger names no missing size.
