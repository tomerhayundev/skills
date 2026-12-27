# Passive things: thrown, falling, swinging, hanging, fluttering, pouring

They want nothing. They are believed when they obey gravity at their **true size**, and when what moved them can be seen.

## Laws worth more than taste

- Fall: `h = 4.9 t²` metres. 20 cm in .20 s, 1 m in .45 s, 3 m in .78 s. At 24 frames a cup falls off a table in 9 frames. Slow motion is real time slowed as a whole, everything in the picture with it.
- A throw is one parabola from the moment it leaves. **It leaves with the hand's own speed and direction**: compute the start speed the target needs, `v = (target - start) / T + g T / 2` upwards, and give the swing that speed at the release (print both; within 15 %). If they differ, change the swing, not the flight.
- Pendulum: one swing to and fro takes `2 sqrt(L)` seconds, L in metres: a 25 cm lamp 1 s, a 1 m rope 2 s, a 4 m swing 4 s. Dies by a constant share each time.
- Bounce: each time the same part of the height comes back (rubber ball .6, wood .3, a full can .1, wet clay 0). Times between bounces shrink the same way. It spins, and the spin changes at each touch.
- Small and light things are stopped by air: a leaf, paper and feathers slide sideways and turn, a crumb and a drop do not. Terminal speed: leaf 1 m/s, paper 1 to 1.5, rain 6 to 9.
- Heavy things do not wobble. What is as big as a house needs seconds to fall over; the first half of a toppling takes most of the time.

## Hanging and soft things

- The end arrives last. A wave runs from where it is held to the free end; its speed is the same all the way, so the tip whips.
- `move.drag` for one stiff thing on a spring (an aerial, an ear, an earring); `act.Cloth` for a small strip in millimetres (a peel, a strap); **`cloth.Sheet`** for anything the wind or a hand takes hold of (washing, a flag, a curtain, a sail, a cape, a cover thrown over a chair): it has a weight for each square metre (`cloth.KG`), feels the wind against its own movement, stays out of itself; Blender's own cloth, baked, for tailored garments on a body.
- Cloth is believed by three things a flat board lacks: **it is hung with slack** (pegs a little closer than the cloth is wide: that is where the folds start), **it remembers creases** (`crease=`), and **its free edge arrives last**. `settle()` first, look at it hanging, then wind. Its flutter comes from the air by itself; a sine laid on top shows at once.
- Judge it by `Sheet.check()` (threads longer than 3 % = rubber; threads through faces = 0) and beside footage in the **same wind**: read the wind off the footage first (how far does the cloth lean?), and give yours the same average. `move.stays` does not fit hung things: in a lull real washing does not move.
- Wind is not a sine and not a hum: `move.wind(t, mean, to, places)` gives one wind for the whole picture, with gusts that travel and arrive later further downwind. **Most of the time it is weaker than its average.** Cloth on a line in a real garden was found hanging nearly still more than half of the time, then thrown up for a second; a film in which it flies from first frame to last looks like a fan. Pick the seed so that a lull comes before the gust the shot is about.
- What the wind can lift is a sum, not a taste: its push `.6 v v` newtons on each square metre against the weight of that square metre (dry shirt cotton 1.3 to 1.6, a sheet 1.5 to 2, the same washing wet nearly double, jeans 4, a leather coat 9). Equal at 45 degrees: a dry sheet leans that far at about 2 m/s, wet at 2.5, jeans at 3. Wet things swing low and heavy and drip; dry ones snap.
- Everything has a rest shape that gravity made. Check that first: hang it still, then move it.

## Fire, smoke, blasts

Pours and drinks: [references/motion](../../references/motion.md) and the product files. 

**What is poured shows how thick it is.** Thin liquid falls freely, breaks into drops and runs away in rings. A thick one (honey, syrup, caramel, paint) comes as one string that thins without breaking, winds itself into coils just above the heap, always the same way round, and each coil stands a moment before it sinks.
`waves.thread(seconds, fps, top, floor, r, thick=)` gives string and heap. Coils are seen only from a low pour (a few centimetres) or in slow motion; from high up they turn faster than the film's frames, and it says so.

**Lightning and arcs** (`grow.bolt`): one crooked way, side ways that lean along with it and end in the air, two to four strokes through the same channel, all over in half a second. What makes it real is what it does to the rest: for those frames everything around is lit by it, with hard shadows away from it, and the thunder comes later by a second for every 340 m.

Gas and bursts obey one law too: they carry on the way they were moving, slow down, and thin out while they do.

- **Hot gas is fed, not animated.** Say where it burns, how hot, how fast it is thrown; `blaze.Gas` rolls it, lifts it, cools it. A flame shape that is scaled and moved reads as a sticker. A flying fire is brightest at its front, its tail stays behind in the air **where it was made** and rises there. A fire that somebody holds or carries is another thing: its fuel goes with it, so what the move leaves behind dies in a tenth of a second (`gas.hold`); without that a copy of the ball hangs in the air where it was.
- **A burst has four parts, each slower than the last**: light, 1 or 2 frames, whiter than the picture can hold; the ball, most of its size within a tenth of a second and hardly growing after a third; the roll, half a second to two, orange, then dark from the outside in; the smoke, many seconds, lifted by what is still warm in it. An even growth is a balloon.
- **It hits everything round it, in the order of distance**: light at once on every face turned to it; dust jumps off the ground in a ring; cloth, hair and leaves are pushed away and come back; the lens shakes when the sound arrives, not with the flash (`blaze.shake`); then the pieces rain down, long after.
- The one who throws it feels it: gathers, is lit by it from below, is pushed back when it leaves, shields the eyes from the hit.
- Pieces: many small, few large, the small ones fast and soon stopped by the air, the large slow and far less stopped. They bounce, roll and lie, and lie there for the rest of the film (`blaze.throw`, `rest`).
- `blaze.over()` lays the gas into the grey picture, behind and in front of what is there, and lets it light body and ground: judge the act and the fire together, never each alone. `blaze.picture()` shows the gas in a second; In the finished picture: `flames.write()` and `flames.show(folder, flames.fire())` (`kit/flames.py`, Blender). What shines in a flame is its **soot**: tie the light to the density, not only to the heat, or the ball becomes a white cloud without folds; let fine noise eat the thin places and lay cooler veins in the hot ones; the cool end is orange, never pure red. It lights the ground and whoever stands near by itself. A flame in a hand and a ball of two metres need different strength (`flames.bright(mat, {frame: value})`, 3.5 against .5): one has to light a face, the other must keep its folds. Dusk, not night: the ground, the smoke and the far edge of the body need something else to be seen by (`examples/blast_scene.py`). Cells of a twentieth of the ball's width are enough for the movement; halve them for the last render. A drawn style takes the same movement and cuts it into three flat tones by heat ([style](../style.md)).
- Check: it rises when it is hot, spreads under a ceiling and along a floor, never stands; the flash lights the scene in the very frame; something is left behind (scorch, dust, pieces, a gap where it was).

## Loose stuff: soil, sand, grain, snow, rubble

- It is **one mass that breaks**, not balls that appear. It cracks ahead of the edge, curls or slides up, fills from the back, heaps over the rim, and some falls off again on the way. Many sizes together: a few clods, many crumbs, dust.
- A heap has one steepest slope, dry about 30 to 35 degrees, damp up to 45. New stuff lands on top, runs down the side in sheets and stops; the foot grows outwards.
- What leaves a tipped container slides first as a whole along the bottom, then falls with the container's own speed, thins to a trickle, and the last bits need a shake. Volume taken = volume left behind = volume dumped: print the three.
- Fine dust stays in the air after the rest has landed and drifts with the wind.

## A load that must not tip

A tray, a full cup, a cake, a ladder on a shoulder, boxes on a cart. The load is quiet and **the body works round it**: that is the whole act.

- Knees, hips and elbow take the steps out; the load goes on in a nearly straight line while the chest bobs. A load that bobs with the chest is glued on.
- A skilled hand leans the tray **into** the turn or the start, a moment late; a child holds it flat and spills. The hand is never quite done: a degree or less of hunting, all the time. Eyes go to the load whenever something changes, and stay away from it when all is well.
- What stands on it answers to grip and shape. On something wet it **slides**; on something that grips, what is taller than wide **rocks and tips**; it knocks its neighbour; beyond the rim it falls with the speed it had. All of them leaning alike is a block.
- Liquid is always late and swings by its size: a glass three or four times a second, a bucket under two, a bath once in a second or two. It goes over the far rim at a start and over the near one at a stop.
- When it goes wrong the first third of a second only **happens** to the one who carries; then everything goes to save it at once: knees down, second hand in, chest over it. Afterwards nobody holds the squat: up again within a second, slower than down, and a look round at who saw it.
- `carry.level()`, `carry.on_top()`, `carry.slosh()` do the three; `carry.clear()` finds a tray that goes into the belly.

## A mass that gives

Dough, clay, jelly, a cushion, a sponge, a snowball, a belly, a rubber ball. It is one thing with two numbers: **how much does it resist** and **how much of the new shape does it keep**.

| | resists | keeps | what the eye checks |
|---|---|---|---|
| rubber | much | nothing | jumps back, round again before it leaves the ground |
| jelly, pudding | little | nothing | goes flat for an instant, then the shake runs through it and dies slowly |
| cushion, sponge, flesh | some | little | sinks under the weight, comes back **slower than it went in** |
| dough | little | most | lands dead, creeps a little afterwards, a print fills in halfway |
| clay, wet snow | much | all | lands dead, keeps every print sharp, cracks at the edge when it is stretched |

- **Its volume stays.** What goes in under the hand comes up beside it. A mass that is only squeezed flat, or a hand that sinks in with no bulge around it, reads as two pictures over each other.
- **It is pushed, not posed.** Build the tool or the hand first, on the rig, with its own force and timing; the mass answers it. Work leaves a history: the third push meets another shape than the first.
- The hand is slowed by it: it enters fast, presses through slowly with the body's weight behind it, and comes off a little late because the mass clings. The arm stays long in a push from the body; a push from the elbow alone looks weak.
- `soft.lump()` gives a mass, `soft.Soft(..., firm=, keeps=)` moves it, `soft.pressing()` is a hand or a tool that goes in, `soft.surface()` and `soft.skin()` give the mesh; `worked` says where it was worked most (creases, cracks, flour rubbed in). Points 1.5 cm apart are right for a loaf: about 20 s of computing for 3 s of film. Fine print (finger grooves, wrinkles) goes on top as relief from `hits`.
- Check: `volume` between .9 and 1.1 all the way (a drop to .75 under a hard press shows as a mass that vanishes: press less deep, or finer points); it rests on the ground and stops; what was pressed is still pressed at the end if it keeps, gone if it does not.

## On moving water

- **Water leads, the thing follows late.** Draw the surface and move the thing from the same two functions (`waves.stream()` gives `height` and `flow`; the sea or a lake is your own pair). A boat keyed on its own over a water picture slides, however pretty both are.
- It is lifted, tipped and turned because its two ends lie in different water. The middle of a stream runs fast and the edge nearly stands: a thing that drifts to the side is swung round by it. Nobody has to key the turn.
- Size is read from how fast it bobs: a cork about three times a second, a rowing boat once a second, a barge every two or three seconds. A toy that rocks slowly reads as a ship, a ship that rocks fast as a toy.
- The light thing goes where the wind goes, the deep one where the water goes. What is soaked lies lower, answers later and loses its corners (`drinks=`).
- Running water has its own picture: it piles up before a stone, parts, and stands in fixed waves behind it while the water runs through them. Its small waves travel downstream **slower** than the foam and the leaves on it.
- What belongs to it: rings and a small bow wave where it is slower or faster than the water (`waves.pool` with the hull as `bodies`), a dark wet line above the waterline, foam and bits that move with the same `flow`. Rain breaks on the water, on the boat and on the kerb: drops that land nowhere are an overlay.
- Check: `under` never above 1 unless it sinks; `hits` where you see a touch and nowhere else; the thing is never faster than the fastest water without wind.

## What a force leaves behind

**A force changes what it touches, and the change stays.** Ask it of every contact in the film: what is different there afterwards? Sand keeps the foot, dough the finger, grass lies flat and rises again slowly, wet cloth is dark up to a line, dust is gone where a hand slid,
a rail is polished where it was held, water that runs over earth cuts itself a bed and carries the earth along in its colour. A world that looks the same after somebody walked through it is a backdrop.
- `kit/marks.py` `press(x, y, fps, frames, bodies)`: heights of a ground that is pressed, stands up at the rim, slumps to its steepest slope and stays (`back=` for cushions and grass). `touched` says where, for what else changed: darker, smoother, wet, bare.
- Say in the movement how deep it goes, and let the foot slow down as it sinks. The same number goes into the ground, the sole and the height of the hips.
- The change is there on the very frame of the contact, not a frame earlier, and what was thrown up falls after it.
- One thing changed by another looks like both: the shoe has the soil on it, the stream has the mud's colour, the hand has flour on it.

## Hand-over

Between driven and passive there is one frame. Before it, the thing is owned by the hand; after it, by gravity. On that frame position, speed and spin are the same on both sides. Afterwards what let go is still moving too: the hand follows through, the branch springs back, the table shakes.
**The other way round, a catch or a pick-up**: solve it from the meeting backwards. Settle where and when the hand or mouth meets the thing, let the thing's own free way end exactly there, and aim the reach at where it will be, not at where it is. The catcher is already moving with it at the touch; then its weight and speed go through the wrist, the arm, the trunk (or the neck), and are used up over a tenth to a third of a second.

## Check

- Plot height against time: a parabola, steeper every frame. A straight line is a slide on a wire.
- Fall time against the table above at true size.
- Nothing ends inside anything, nothing comes to rest on an edge or in the air. The last wobble is there.
- `audit(..., alive=False)` for flips and jumps, for things. Somebody alive who leaps or falls stays `alive=True`; only the way of the body's middle through the air is passive.

## Held at both ends

A leash, a tow rope, a kite's line, a boat at its post. The rope is not the subject; **what it does to the two who hold it** is. Slack, it hangs, drags on the ground and nobody knows about the other. Then it goes tight, and in that one moment both change: the light one is thrown back, the arm of the heavy one gives, the shoulder goes with it, then the trunk, and a moment later the whole body leans the other way and holds.

- Plan both paths as if there were no rope, then `move.tether(c, hand, collar, long, kg, strong)`: it gives where both really are, the rope and the pull. Put the lighter body where it says, set its feet again on that path, and give the pull to the holder: `person.go(..., arms={side: T.a}, tug={side: T.pull})`.
- Bending the paths by hand until they fit the rope is how it goes wrong: the arm flies forward while the rope still sags, and nothing reads as a pull.
- Check: no frame where the rope is slack and somebody is pulled; none where it is longer than it is. The trunk goes with the pull first and against it after.
- The end in the hand needs a loop round the fist and a tail of rope below it; the other end a ring.

## Muscle without bones: trunks, tentacles, tongues, tails that grip; ears, fins and flaps

Not passive, but it bends like what is. **What only hangs and bends is `move.chain`; one stiff thing on a cord (a lamp, a sign, a bucket, a load on a hook) is `move.hang`; what has a job is `act.muscle`.** Start from `scripts/examples/no_bones.py` (an elephant drinks).

- **Four things are steered, each by its own `Track`**: where it leaves the body, where its end is, which way the end points, how long it is. **To lift, the end curls first, then it travels, the root comes last. To reach down or out, the root opens first and the end uncurls last.** One clock for all makes a bent pipe.
- It **shortens and thickens** by a quarter and more: give the length as (shortest, longest) and draw it with thickness x sqrt(rest length / length). With one fixed length a near target makes it wriggle.
- It goes **round**, out and up, never through itself or through a tusk, a leg, a chin (`grey.hose` draws it; print the nearest gap).
- The end is a **finger and a nose**: it is never quite still, it feels about before it settles (a few cm, uneven), and drops fall from it afterwards.
- **The body works too**: the head goes down before the trunk and tips up to pour, the weight goes forward and back with it, half a second ahead.
- Two ways to rest: it hangs with a small S and swings with the steps, or it leans on something.
- **A flap** (ear, fin, gill, page, tent door): moved from its root, `act.flap`; the rim answers .1 s late and swings wider. Two ears never go on the same frame, and never evenly: small shifts most of the time, a few great ones where the story has a pause.
- **Water in grey**: `grey.water` with rings where and when something goes in, comes out or drips. A tip that enters a grey disc without a ring reads as standing on it.
- **Foam and drops are born, not painted.** `waves.foam(x, y, H, fps)` lays foam where the water is squeezed together and quick; thin veils go in a second, dense rafts stay and tear into holes. Use it as a mask: a little foam only lightens the water, only piled foam is
  white and rough. `waves.spray(hits, fps, frames)` throws drops by size and speed of the blow, each with its own drag, so the splash opens as a fan; its landings go back into `pool`. The same order for dust, crumbs, sparks, snow: what is the cause, how much of it, how long does it live.
- **Where water was, it stays seen.** `waves.wet(touched, fps)`: a shine that runs off in seconds, and a dark, soaked colour that stays through the film, up to the highest reach. Glaze, metal and plastic take only the shine and beads.
- **A small preview must show as much as the large one**: when you halve the drops, hairs, flakes or bubbles to go faster, make each larger, so that the covered share stays the same; else you judge a picture nobody will get.
- **Water that is touched, for the film**: `waves.pool(x, y, fps, frames, bodies, drops)` gives the surface by the law of small waves: balls on the path of whatever touches it (going in, drawing through, coming out), drops from `waves.falling`. `waves.sheet` turns it into a moving skin. Give it the seconds before the film, so a thing already in the water has its rings out. Rings from a drop run at about 20 cm/s; faster ones look like a cartoon.
