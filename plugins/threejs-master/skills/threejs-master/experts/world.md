# World: places with reasons

## Plan before building
A place has a reason to be where it is. Land first, then water, then paths where feet would go, then what stands along them. One function `ground(x, z)` gives the height, and **everything asks it**: houses, people, plants, the camera. Two sources of height give floating trees.

Where people walk or ride through, they need a goal they can see, a change of space on the way (narrow then wide, dark then light, low then high) and something to find at the side. How that looks is the place's own: a bend and a square in an old town, a long axis in a new one, a ridge in the hills, a hatch in a station. A world seen from above, or built by the player, needs clear borders and regions instead.

## True size
Metres, from real places of that very kind: doors of 2.1 and floors of 3 nearly everywhere, a lane of 3 to 5 in an old town, a street of 15 to 30 in a new one. Where people belong in it, put a figure in the first grey pass. A map seen from above has its own scale: what must be told apart at phone width. Towns made by feeling come out a third too large, and then feel empty.

## Built from rules, varied by reasons
Write the rules its real builders follow, from pictures of that land and time, or of the machine or animal that built it (in our old town: ground floor taller, windows above each other, a step at the door), then the reasons for exceptions (older, richer, repaired, a shop). Where people live there are five layers of life: the building, what is fixed to it, what is put out, what grows, who passes. Fill each from **that** place, not from this list. A new, empty, ruined or lifeless place says so by which layers are missing.

`Builder` bakes hundreds of small shapes into one mesh with colour, true-size coordinates and a kind for the shader. A street is one draw, not nine hundred. Avoid making small objects in its inner loops and remember parsed colours; that halved the build time of a town.

## Large
- **Tiles.** Cut the world into squares that load, sleep and are dropped by distance. Build in small jobs of a few milliseconds a frame.
- **Three distances.** Near: full shape. Middle: shape without small parts. Far: a silhouette with colour, in haze. `Scatter` does this for many copies, with a band so nothing flickers on the line. `LOD.transition` with `lodDither()` crossfades single things (r188). Fade small things by dithering with distance, never pop.
- Decide by **pixels on the screen**, not by metres: detail smaller than two pixels is cost and glitter.
- Meshlets (`MeshletDrawingPipeline`, WebGPU only, an add-on, young) are for very dense scans, not for a street.
- Far land and sky are one: both end in the colour of the air.
- `Field`: the world from above as a grid gives sky shade, lamp light, collisions and the map from one pass.

## A way without an end
A road, a river, a corridor to travel for as long as one likes: build one length of it, cut it into tiles, and let each tile hop one length ahead once it lies behind the eye. When the traveller has gone one length, move everything back by exactly that length, or numbers grow and the picture trembles.
- What moves back with them: the camera **and its memory** (where it lagged, last positions), particles that keep their birthplace, animals, anything that smooths over time.
- What must not notice: every pattern read from a world position (stains, noise) and every haze that depends on height. Read them from the tile's own coordinates.
- Check it: two pictures, one step before the hop and one after. They must look like neighbours. Ours showed the plaster stains jumping and the air growing thicker, and nobody would have found it by riding.

## The place answers who passes
Where somebody moves through a place, one shared value says **where they are and how fast**, with a second one that lags behind. Everything that would notice reads it: birds go up from near to far, each a little late; leaves and washing swing after them; water leaves the wheels by speed, turn and how wet it is just there; heads follow. Choose what would notice in this place. In a quiet or lifeless one it may be dust, or nothing.

## Land
On land like ours: large shapes by few octaves, then erosion marks (ridges, gullies, flats where water settles), then small detail in the shader. Steep is rock, flat is earth and grass, low is wet. Mix by height and slope with a ragged edge. Shores have a wet band (`water.md`). The ready `TerrainGenerator`, `TreeGenerator`, `ForestGenerator` and `CityGenerator` add-ons are good starts, not finished places.

## Plants
Grow where they would: in groups, by water, away from feet, bigger in the open. Trees need a trunk that divides, crowns with holes, and normals that point out of the crown. Grass is blades near, tufts in the middle, colour far, and its colour is the ground's. Wind is a wave that travels over the field, not each blade shaking by itself.

## Rooms
Say where the light comes from: a window, lamps, a skylight, a screen. Thickness of walls, the line where wall meets floor, the small fixed things that kind of room has, at their true heights. Who uses it, and what did they leave out? A showroom or a laboratory leaves nothing out, and that tells as much. Corners are darker. Reflections by one probe at eye height.

## Moving things
With a purpose, and rather few done well: ask who has a reason to pass here. Loops of unlike length, so the whole never repeats.
