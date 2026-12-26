# Which film to make

For an ask that wants an idea. A calm look at a product, a walk through a room or a clear explanation is a good film without a trick: do that well instead.

Start from the idea, not from a camera move. A film people finish has one thing that could not happen in front of a normal camera, in one
place, under one light plan. Say it in a sentence; if the sentence only names a product and a mood, it is a slideshow.

| The film | What happens | Suits | Built with |
| --- | --- | --- | --- |
| **Only from here** | A cloud of pieces is a thing from one spot; the camera finds the spot, it closes, the camera walks on round it | furniture, brands, exhibitions, tech | `reveal.whole` (or `shards`), `reveal.align`, `reveal.gather` |
| **The shadow that lies** | Odd scraps throw the shadow of something else; the lamp moves until it is found | toys, books, theatre, food, charities | `reveal.align` with the lamp as the eye |
| **Sound made visible** | Each note throws sand on a plate into a new figure | music, science, audio, wellness | `reveal.figures` |
| **The plan stands up** | A drawing grows walls, a home moves in, a day passes over it, the lamps come on | property, architecture, travel, events | walls that rise through the sheet, a keyed `bm.sun` |
| **The path stays behind** | Every moment of one movement stays standing in the air, then folds back into the thing | sport, shoes, tools, dance | linked copies at chosen moments |
| **One shape, many looks** | It turns without stopping; every beat dresses it and the room again | tech, fashion, cosmetics, colour ranges | `cam.beats`, `cut_list` |
| **Born by hand** | Poured, unmoulded, glazed | ceramics, soap, food, metal | `kit.cast` |
| **The scale lie** | A landscape at dawn, a city at night; one long pull-back and it is the top of a cake, the inside of a phone | food, tech, watches, cosmetics | `ridged` noise or cut blocks at real product size, `fstop` 90-170 on the small shots, one unbroken move |
| **The world in the box** | A book or box opens, a paper country stands up out of it, a day passes, it closes | books, travel, children, gifts | flat card outlines (`curve`, 2D, extruded .3 mm) hinged at the foot, keyed fold angles |
| **One in the crowd** | Hundreds alike; one is different; its neighbours catch it; from high up they are a picture | insurance, hiring, charities, brands | linked copies on a chosen plan, `Object Info` colour as each one's moment, one keyed value that spreads |
| **The open machine** | It is cut open while it works, and closes again | appliances, coffee, engines, medicine | a wedge cut in the shader, section faces that turn with it |
| **The push that grows** | A marble taps a thumb-size domino; each next one is a third bigger; the last is taller than a man and opens a door on the day | education, savings, start-ups, coaching | a small fall simulation of its own, one log of angles read by every shot |
| **The wake** | One stroke of a roller, a cloth, a light crosses a colourless room and everything behind it has its colour | paint, home, cleaning, cosmetics | one node group in front of every material, two keyed values |
| **It makes itself** | One stitch close up, then a thousand; the thing grows row by row and gets a small brother | fashion, textile, gifts, crafts | geometry that carries the moment it appears as an attribute |
| **The wrong heap** | The sand in an hourglass should make a heap; it makes a house, and a light comes on in it | savings, homes, insurance, charities | grains placed by `numpy` each frame, a mesh revealed by the same order |
| **The world in a case** | A suitcase opens in a grey room and the summer is still in it: waves, a boat, light on the lid; one small thing jumps out into our room | travel, airlines, hotels, sun care | waves as numbers on a grid, a sun that shines only into the case, `light_linking` |
| **The mist that is something** | One press of a bottle; the mist gathers into a flower, the flower lets go, a butterfly of drops comes home | scent, cosmetics, tea, spices | `kit.mist`: every drop placed each frame, thin skins under them |
| **What is inside builds what it is for** | A capsule opens, its beads rise and pack into a heart that beats; the two halves come up, shut round it in the air, and the capsule lands with a pulse | medicine, vitamins, food, seeds | a few thousand beads with two homes each |
| **Dust to cup** | Clay dust falls out of the dark and hangs as a cup; solid clay grows up through it, glaze runs down it, tea is poured | ceramics, crafts, building, food | `mist.on_mesh`, `mist.Way`, `shade.gate` twice, a poured surface from numbers |
| **The world too small to see** | A dark canyon is the groove of a record; one rise out of it to the dancers, whose shadow a candle throws on the wall | audio, watches, instruments, textiles | real relief for the first second, a texture after it, one rise that multiplies |

## How the later ones were built

- **Scale lie.** Model at the product's size, never at the landscape's: focus, grain and light then agree in both halves. Stop the lens down hard while small (f/90 to f/170 in
  Blender terms) so it reads as kilometres, and open it as you leave. The pull-back is one take: distance `d0*(d1/d0)**ease`, so each second multiplies it equally. Cutting street, air, street again
  cost half a point; one unbroken rise from the first street gave it back. End on the opening picture seen another way (the phone wakes with the first shot on its screen).
- **Clean cut.** Do not boolean. Mix the outer material with Transparent inside an angle range (two keyed value nodes) and turn two flat section faces with
  the same angles. Colour the section faces one strong colour. Keep the floor of a vessel whole or its water has nothing behind it and goes black.
- **Paper.** Three things make card of a flat colour: a pale core on the cut edge (object-space normal, |z| under .6), fibres you can see at the size it
  is filmed, and a different colour per piece. Dark front, light back, so the layers separate. Leaves in front of the centre fold away from the viewer, those behind toward them, or a page sticks out of the shut book.
- **Crowd.** Place the picture first (a disc in rings, rays), then fill the rest with darts at a minimum distance. A colour that fades from grey to yellow reads as a swap; each one **folding and
  opening** in the new colour, a third of a second, spreading outward, reads as people choosing. Vary size, height, tilt and the coats beneath. Compute the whole crowd in one frame handler; keyframes for 600 objects are slow.
- **Rain.** Streaks belong to the camera: a box of them between lens and street, stretched with the height. Without drops breaking on what they hit it is an overlay.
- **Traffic, windows, crowds of lights** are one pattern in a material with a keyed offset, not objects.
- **Steam** needs a low warm light behind it and a dark wall; one plume, from the thing that is hot.
- **Growing push.** Real dominoes can knock over one about 1.5 times their size; 1.36 reads at once and gets from 4.5 cm to 1.3 m in twelve. Let the camera's distance and height grow with
  the piece that is falling, so each looks like the last until the room gives the scale away. The last one needs its own shot from beside its target: contact, the give, the swing. Cut to a wide with the door already open and
  every critic says it opened by itself.
- **Wake.** Write the mask once as a node group in world space (distance behind a keyed front, plus noise) and insert it between each material and its output. It must begin exactly as wide as the tool, then run. Give the front a wet lip
  (a narrow band with gloss and bump), or it reads as torn paper. Bring the tool's handle in from behind the camera, so somebody is holding it.
- **Knitting.** One stitch is one period of a curve: sideways `u + .185*sin(2t)`, up `.9*cos(t)`, in and out `-cos(2t)`. Sweep it as three plies twisted together. Store row and place along the row as a float
  attribute and hide what is later than a keyed value; keep every row its own object and switch off rows not begun, or transparent layers cost the render. Short fibres (two triangles wide, 2 mm) are what makes it wool. A smaller size has
  fewer stitches of the same yarn, never the big one scaled down.
- **Sand that builds.** Mesh the thing from simple blocks, join them with a voxel remesh and crumble it with a small displacement. Scatter 100,000 grain points on it, give points and vertices one shared order (height plus slow noise), and let each grain arrive from
  a centimetre above in the moment before the surface behind it appears. Grains about a hundredth of the object keep it a small thing on a table.
- **A field through a door** is grass tufts and a tree scattered by named attributes, a sky brighter for the light than for the camera (`Is Camera Ray` into its strength), and boards sawn at the threshold. It stayed the weakest thing in its film: prefer to end on something you can build well.
- **Lumps in a stream.** A tube of coffee or syrup is stiff until a displacement texture falls through it (object coordinates on an empty that drops). It needs a mesh; the modifier does not exist on a curve.
- **Day into evening on one table.** Sun to 3%, window to 20%, rim to 40%, then the lamp of the story. Say every light's level for both times in two dicts and mix them.
- **Mist, powder, dust.** 300,000 to 400,000 points moved by `numpy` in a frame handler cost a few seconds a frame. Drops alone read as sugar: put a skin under them, the same surface as a mesh at 60% opacity, half of its light passing
  through, and the form has depth. Spread the drop sizes (most tiny, a few large), make them small at the nozzle, and put a third of them on edges and veins. Light from behind on a dark wall. Colour runs dark in the heart to pale at the rim.
- **Beads with two homes.** Throw them into the container and push them apart until none overlap; do the same on the surface they will build, or the form has holes. Order them once, nearest the opening first, tip of the form first. When it is full, put a dark core inside it.
- **Never run it backwards.** A film that builds something and then plays the build in reverse to get home reads as out of ideas to every critic. Send the container to the form instead: a new action, the same ending.
- **A moving edge.** `shade.gate` lets a material exist below or above a height: clay up through dust, glaze down over clay. For a liquid give it `bead=.0007`, a round lip that catches the light; without it the edge is a cut-out mask.
- **Something born from something.** A form that dissolves into another by mixing both is a muddy double exposure. Make the new one in order: its body first, then the wings outward from the body, each drop with its own moment.
- **Wings, petals, leaves** made of drops need a curved sheet of film under them (light half through), veins finer than the edge, and a body with legs that stand on what they land on.
- **Pouring.** A level that rises along the inner wall's own profile, rings from the point of impact that fade in 14 mm, a tremble, 0.9 mm of climb at the wall, a stream 3 mm wide that thins as it falls and ends in the air. Colour in the stream needs a density for 3 mm, ten times the one for a glassful. An even stream reads as a rod: thick at the top, a third of that at the bottom, a small flare where it lands. This is a stand-in for a real fluid simulation, and close up critics still see it.
- **Tinted thin shells.** Look at what is inside: a tint strong enough to show the shell can turn red beads green. Weaken it until the contents keep their colour.
- **An empty pastel set** gets a window: bars between sun and set, unseen by the camera, their soft shadow across table and wall. One prop's worth of life for no prop.
- **Table glare.** A light behind a glass or a cloud also burns the table white. Take the table out of its `receiver_collection` and light the table alone, weaker.
- **A little sea.** Waves are a phase that slows and shortens toward the shore. Foam is an attribute, strongest where the crest is steep and where the thin sheet runs up and slides back; wet sand is the farthest it reached. A toy needs a waterline and a wake or it is pasted on. From above, flat
  light and a camera at 38 degrees made it a printed mat to the critics; come down to 25-27 degrees, let the foam stand 1.5 mm off the water, raise a dune at the back: a sun 30 degrees high, sand ripples, footprints and a sandcastle made it a place.
- **Light that belongs to one thing.** A sun that shines into a case, a glow only the bottle sees, a lamp that must not throw one wedge of shadow: `light_linking.receiver_collection` for what it lights, `blocker_collection` for what may shade it. A straight bright line on a wall nobody can explain is light passing beside a flag:
  find it by taking lights out of the picture one at a time.
- **Coloured glass is lit by what stands behind it.** Perfume goes black where it sees a dark table. A warm card right behind the bottle, as tall as the liquid, unseen by the camera, lighting only the bottle. A name printed on glass is read twice: hide the print from glossy, transmission and shadow rays.
- **Sand from a stream.** Grains leave from the point where the stream lands and arc to their places; grains that drop from above each place look like fog.
- **One skin of liquid, not five tubes.** Coffee running down a column is one uneven sheet with rivulets and a noisy lower edge.
- **A practical flame** is hidden from the meter, or the whole picture goes black.
- **A flame is light, not a thing.** It only adds: the wick and the room show through its foot. Narrow (1 to 4.5),
  widest a third of the way up, cream core, thin amber skin, a tip that dies out. An opaque drop with an orange ramp
  reads as plastic. `props.flame` does it, built after the exposure is set. A match and its wick share one tip, or
  they stand side by side like horns. Start the flame above the charred head, so the head stays black. Embers are
  weak and orange: a strong red one goes pink in the film view.
- **Lights out before it closes.** Whatever glows must fade before its object folds away, or it pops.

## Rules the test films taught

- **Withhold, find, touch.** Open on the riddle close up, let the camera or the light find the answer in one long shot (a third of the film), touch the
  answer in a macro, then stand back.
- **The trick needs one true eye.** `align` pushes every piece along the line from that eye and scales it with the distance, so from there
  nothing has moved. The camera must pass exactly through the eye; there the pieces are closed to their real places in one frame and
  nobody sees it. With the lamp as the eye keep the scraps between .35 and .6 of the way to the wall and the source under a centimetre.
- **Whole parts, not splinters.** A chair broken into shards read as a wreck to every blind critic; its own legs, rails, slats and cushions (`reveal.whole`) read as
  craft. Set them out in order (`align(order=...)`: seat, legs, arms, back) so the first frame already explains itself. `shards` is for stone, ceramic, ice, chocolate: things that really break.
- **Colour carries a plain set.** Grey walls killed three first boards. Take the complement of the product for the room: green behind orange wood, deep teal
  behind an orange shoe, blueprint blue under white walls.
- **Choose the frame for the event**: two things side by side (scraps and their shadow, a stride) want 16:9; one thing standing wants 4:5.
- **Moments never touch.** Six copies with air between them beat ten that overlap: two that cut into each other read as a glitch. Every copy wears the real
  material: plain grey copies read as stickers to three critics out of four (hair and knit cost nothing as linked copies of the same curves).
- **A note first destroys.** Without the shake at the start of each note the sand only drifts from line to line and clots.
- **One day is an arc and a dimmer**: sun up to 50 degrees and down again, warm under 15, the sky down to half, lamps one after another
  from the moment the sun touches the edge. Keep a third of the sky, or dusk is a black frame.
- **Show the cause.** Sand that moves by itself, a shadow with no lamp in sight: strangers call it a graphic. A violin bow on the edge of the plate, the
  hanging lamp in frame from the side, foam that gives under a landing: one visible cause makes the trick real.
- **The payoff is one more thing.** The house is finished; then its window lights and sand rises from the chimney. The hat is finished; then there are two. That last addition is what people retell. A beach stayed inside its suitcase and the end was weak four times (glitter, drips, a pool); a ball the size of a cherry that jumps out, bounces and rolls to the lens, with a trail of sand behind it, ended the film.
- **Begin with the thing already moving** and what it is about to meet in frame within a second. An empty start was the first cut asked for in three films.
- **Every shot brings something new.** A second wide of the same thing is the first shot critics cut. Swap it for a macro, a side view or the next event.
- **End on more than you began with**: all the colours together, the lamps lit, the figure complete. Ending on the opening frame reads as unfinished, except in a loop, where it is the point.
- **Things that are off must still look like things.** A lamp globe before dusk is a black or tan disc, a render bug to everyone. Give it a shade, a stand, a little glow.
- **Inside a model room, stay below the top of the walls** and lay a floor; one strip of studio over the wall and the room is a set.
- **When two rounds of polish do not move the score, rebuild the shot or drop it.** A slice on a plate was fixed four times and stayed the worst frame; without it the film was better.
- **A film whose idea scores under 5 is not worth polishing.** Change the idea.
- **Calibrate critics.** Put a film the owner already approved, unlabelled, in the same pack. Ours scored 4 and 5.5: the scale is harsh, use it for what is wrong, not as a pass mark.
- **The board lies about change.** Four frames of a shot in which things turn one by one look like a cut. Give such a shot eight.
