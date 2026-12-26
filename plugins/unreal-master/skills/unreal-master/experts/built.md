# Built things

Decides whether somebody made this, uses it, and left it out in the weather. For anything people build: a hut, a street, a boat, a stall, a machine
shed, a bridge, a piece of furniture. [World](world.md) decides where it stands; [rooms](rooms.md) decides whether one can live in it.

Everything marked with a run was learned on one small wooden house with a stone foot, in a forest. The rule is in the first words of each point; the house is only
the proof. Ask what plays the same part in your thing.

## What makes a built thing real

- **It is put together in the order it is really built.** Ground, foot, walls, openings, roof, fittings. Each part rests on the one before it. A thing drawn as an
  outline and covered with a picture has no weight, and no joint is where a builder would need one. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **It is made for a body.** A door to walk through, a step to climb, a latch where the hand falls, a seat at knee height. Measure real ones and write the numbers first.
- **The ends and the joints tell the material.** People look where a part stops or meets another. That is where the inside of the material shows: end grain, a broken
  stone, a cut edge of sheet metal, a weld. Give ends their own picture and their own shape. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **Every part had its own life before it was built in.** One tree, one stone, one batch of paint: its own tone and thickness, and the fault its material has: timber bends, sheet metal dents, plaster cracks, steel tube stays straight. A stranger's first complaint
  here was "one material everywhere", twice; a wider tone and a slight bend for each part cured more than a finer picture did. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **Weather works by place, not by chance.** Ask of each spot: does sun reach it, rain, splash from the ground, smoke, hands, feet? The answer gives the colour. Grey where
  sun and rain fall, brown and dry under the edge of the roof, dark and dirty at the foot, dark above a fire, pale where feet pass.
  Paint this into the points of the shape from their position, by a rule, in the script that builds it. A large flat sheet has points only at its corners: cut it finer first, or use a painted mask. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **Someone uses it.** Traces lie where the work is done: chips round the block, a worn way to the door, a broom in the corner. Things in use stand out of the walking line.

## What gives a fake away

Daylight through a wall that should keep out wind. Equal parts, one end picture stamped on all of them. A door without anything to hang on or to open it by. Grown
things (moss, rust, dirt) in even round spots. A clean line where wall meets ground. A room as bright as the field outside.

## Order of work

1. Study three real ones: how it is made, sizes, what fails first and is repaired. Write the numbers down.
2. Read the place before you design: the height of the ground at every corner, the side from which the visitor arrives, the side of the sun. The foot is cut to that ground,
   and the most interesting side faces the visitor. `[run: 2026-12-26, 5.9.0, RTX 3080]`
3. One script builds all parts from real sizes, with variation inside the script. A correction is then a new build.
4. Grey and in the engine first, with the walker beside it. Then the parts' tones, then pictures, then weather, then traces of use.
5. Join it to its place, both ways. **Clear:** plants under it and in the way, trees that would stand in the wall, a fallen thing before the door. **Leave signs:**
   whatever this place leaves. Here: stumps where trees were cut, a worn way to the door, thin growth in its shade, needles on flat parts. In a street: stains, a kerb worn low, dry ground under a roof. `[run: 2026-12-26, 5.9.0, RTX 3080]`
6. Give it a simple hidden shape to stop bodies: a few boxes for walls, floor, steps and heavy furniture. The fine model stops nobody. Then walk it by script: up the steps, in, against
   every wall from both sides, out again. `[run: 2026-12-26, 5.9.0, RTX 3080]` We made the boxes as a second model from the same script, hidden in the engine, with its own faces used for collision (complex as simple).
   Know the walker's width and leave more than that behind every counter and table.
7. Stand inside for ten seconds, see "Going in" below.

## Traps between the modelling program and the engine

- **The engine draws a face from its front only; Blender shows both sides.** Every timber of ours was inside out and looked perfect in Blender. In the engine it looked
  hollow and strangely painted, and we first blamed the picture. Let the script test each part: do its faces look away from its middle? Turn those that do not. That test holds for solid, simple parts; for bent, hollow or corrugated ones trust the red preview, and give thin sheets a real thickness. In the
  preview, give the back of every face a glowing red: any red is a fault. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **A repair tool may delete without a word.** A mesh clean-up removed every log end, because its faces used one point twice. Count parts and faces before and after.
  `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **A picture must never turn a corner inside one face.** Between two points the picture folds back and melts into a stripe. Start a new strip at each edge. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **A picture laid from above smears down a wall.** Growth and dirt that are laid by position need the side view on walls and the top view on flat parts: choose by the way the face looks.
  `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **What is seen at arm's length needs detail at arm's length.** A door is seen from half a metre. Without lines of a few millimetres it looks painted, however large
  the picture. Look once from there before calling a surface finished. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **A deleted level can return from memory.** Copying a level under a name used before brought the old house back, 24 cm beside the new one. Use a new name, clear by label at
  the start of the placing script, and let the script stop when the number of things found is not the number planned. `[run: 2026-12-26, 5.9.0, RTX 3080]`

## Going in

- This part is for a closed space. An open stall or a bridge needs none of it, and in a film with a fixed exposure set it by hand, as in [light](light.md).
- The eye needs time and a rule for the dark. Put a volume with its own exposure in the room: it may open further than outside, but the room stays darker than the view through the door.
- **Judge it only when it has settled.** A picture taken just after coming in from the sun was dark, and we brightened the room for it; whoever stayed ten seconds saw
  white. Set it on the settled view, in two directions, then look at the first seconds. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- The way from bright to dark should take a second or two, not seven. `auto_exposure_speed_down` sets it. `[untested: ours]`

## Many of them: a street, a station, a ship's deck, a market

Make a kit, not finished objects. `[untested: ours]`

1. Measure three real ones: the width between two windows, the height of a floor, the width of road and pavement. Those numbers become the grid.
2. Every part fits the grid, with its origin at the same corner, so a script can place it. Make corners, ends, ground floor and roof edge as their own parts; that is
   where kits usually show.
3. Break the grid with what happened later: a changed window, a blocked door, a pipe, another paint, a repaired patch.
4. Glass needs something behind it: a shallow dark room, a curtain, some lit and most not.
5. Put the kit together once, look at it from the street, then let the plan file repeat it. Many different materials cost more than many copies: share them.
6. Before making it large, measure the speed on one finished block, then multiply.

## Checks that can fail

- [ ] The size read in the engine, in centimetres, is the size planned, and the front looks where it should.
- [ ] No red in the back-face preview, and the number of parts is the number built.
- [ ] The walk by script: in, out, and stopped by every wall. The numbers are written down.
- [ ] Nearly the same material on everything? Look at any six neighbouring parts from three metres. If you cannot tell them apart by tone, thickness and pattern, it fails.
      Shifting one picture along each part is not enough: make at least three source pictures (three trees, three quarries, three batches of paint), then a tone and a wear for
      each part. Do this before the first critic. `[untested: ours]`; one shifted picture failed with two strangers, a wider tone and bend looked better to us.
- [ ] Six pictures: from the visitor's way, near, at arm's length, inside, from behind, where it meets the ground.
- [ ] Settled for ten seconds inside, looking at the wall and at the door: neither white nor black.
- [ ] No daylight through a wall, unless you can say why.
- [ ] A stranger asked "who built this, and what do they do here?" can answer from the picture.
