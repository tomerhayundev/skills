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

## Liquids, smoke, fire

Rules in [references/motion](../../references/motion.md) and the product files. One law here too: they carry on in the direction they were moving, and thin out while they do.

## Loose stuff: soil, sand, grain, snow, rubble

- It is **one mass that breaks**, not balls that appear. It cracks ahead of the edge, curls or slides up, fills from the back, heaps over the rim, and some falls off again on the way. Many sizes together: a few clods, many crumbs, dust.
- A heap has one steepest slope, dry about 30 to 35 degrees, damp up to 45. New stuff lands on top, runs down the side in sheets and stops; the foot grows outwards.
- What leaves a tipped container slides first as a whole along the bottom, then falls with the container's own speed, thins to a trickle, and the last bits need a shake. Volume taken = volume left behind = volume dumped: print the three.
- Fine dust stays in the air after the rest has landed and drifts with the wind.

## Hand-over

Between driven and passive there is one frame. Before it, the thing is owned by the hand; after it, by gravity. On that frame position, speed and spin are the same on both sides. Afterwards what let go is still moving too: the hand follows through, the branch springs back, the table shakes.
**The other way round, a catch or a pick-up**: solve it from the meeting backwards. Settle where and when the hand or mouth meets the thing, let the thing's own free way end exactly there, and aim the reach at where it will be, not at where it is. The catcher is already moving with it at the touch; then its weight and speed go through the wrist, the arm, the trunk (or the neck), and are used up over a tenth to a third of a second.

## Check

- Plot height against time: a parabola, steeper every frame. A straight line is a slide on a wire.
- Fall time against the table above at true size.
- Nothing ends inside anything, nothing comes to rest on an edge or in the air. The last wobble is there.
- `audit(..., alive=False)` for flips and jumps, for things. Somebody alive who leaps or falls stays `alive=True`; only the way of the body's middle through the air is passive.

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
- **Water that is touched, for the film**: `waves.pool(x, y, fps, frames, bodies, drops)` gives the surface by the law of small waves: balls on the path of whatever touches it (going in, drawing through, coming out), drops from `waves.falling`. `waves.sheet` turns it into a moving skin. Give it the seconds before the film, so a thing already in the water has its rings out. Rings from a drop run at about 20 cm/s; faster ones look like a cartoon.
