# Travel: walking, running, crawling, flying, swimming, hopping, and a camera in somebody's hand

## The order that works for every one of them

1. **The way first.** A path with its speed over time: it starts gently, slows into bends and uphill, brakes before a stop and settles after it. Look at its top view. Nobody travels at one speed, and nobody turns on the spot unless they stop.
2. **The gaze leads.** Eyes, then head, look 1 to 2 body lengths ahead along the way and turn before the body does (.3 to .6 s ahead); now and then to the ground, to the goal, to a sound.
3. **What pushes.** Feet, wings, fins, tail: they make the way. Their rhythm follows from speed and size, their place from the ground. Then the **body rides on them**: up, down, forward, and it leans into what is coming.
4. **What hangs** follows last.

**Start from a worked one, not from this page.** `scripts/examples/four_legs.py` (gallop, braking skid, walk through a turn, trot) and `scripts/examples/two_legs.py` (walks up, turns, feels for the seat, sits; `0` young to `1` old) are whole: way, gait, feet, trunk, legs, what hangs, picture, checks. Copy the nearer one, put in this creature's bones, sizes and way, and keep the order of the steps. They are a frame for the work, not a look: what it does and how it does it come from the footage of this ask.

**Size sets the clock.** Legs swing like pendulums: a step takes about 1.1 s x sqrt(leg length in m) at an easy walk (a person .5 to .6 s, a cat .3 s, a mouse .1 s, an elephant 1 s). Wingbeats a second in level flight, birds: about 2.9 x kg^.375 / (span^.96 x wing area^.33), span in m, area in m2: a heron 2.6, a gull 3.7, a crow 4.7, a pigeon 7, a sparrow 15 (a law, not a measurement: footage of this bird overrules it); a third more at take-off. Giants are slow because they are far away from the ground: a fall over their own leg length takes longer. Speed and scale must agree or a truck becomes a toy.

## Legs

Careful feet, slow walks, stairs, turning on the spot: `move.steps(c, path, homes, ground, reach, took, lift, groups)`. A rhythm (trot, run, gallop, scuttle): `move.gait(c, path, homes, stride, phase, down)`, whose beat follows from the speed. Both keep feet planted for any number of legs, in bends and on slopes; `move.stand` the height and tilt of the body over them. Then reach per leg: two bones (`act.elbow`) for people, bears, insects; **three** (`act.leg3`) for whoever stands on toes or hooves (dogs, cats, foxes, horses, birds): the first and the last bone stay about parallel while the leg folds, that is what makes a hock look like a hock. On the front legs of a runner the shoulder blade is one bone more: it is held by muscle only and glides, forward with the reaching leg and back with the pushing one (a tenth of the leg each way); without it the front legs come out short. Knees in the direction this creature's knees go.

| Gait | groups (legs numbered from the front: front left 0, front right 1, back left 2, back right 3, and on) | On the ground |
| --- | --- | --- |
| two legs, walk | None | each foot about 60 % of the time, both for a moment |
| two legs, run | None, `took` longer than the stand | a moment with no foot on the ground, body lowest in mid-stand |
| four, walk | None; they follow each other as back left, front left, back right, front right | three feet, sometimes two |
| four, trot | [[0, 3], [1, 2]] | two diagonal |
| six | [[0, 3, 4], [1, 2, 5]] | three, a tripod |
| eight, scorpion or spider | two sets of four that alternate, each set a little spread out | about half |
| very many | None, a wave from back to front | most |

`phase` for `gait`: walk on four [0, .5, .75, .25] with down .65; trot [0, .5, .5, 0], down .5; gallop [.0, .12, .55, .65], down .25; two legs [0, .5], down .6 walking, .35 running (all in `move.GAITS` by name).

**One journey is several gaits.** Give `phase` as the list of what follows what, `[(0, "walk"), (1.2, "gallop"), (3.2, "walk"), (4.9, "trot")]`, and the same list to `move.trunk(kind=...)`: the legs find the new order within a stride or two, as real ones do. The speed decides, not taste: the change comes where the old gait can no longer follow (a dog walks up to about 1.5 m/s, trots to 3 or 4, then gallops; smaller ones change earlier). `stride` as a row over time, longer when faster. Always `leg=`: no foot stands longer than its leg reaches, so a fast runner stands shortly and flies long.
**A foot does not swing like a pendulum bob.** Read three things off a side view: how long it trails behind after the push (`trail`), how high it is pulled up, how far it reaches past its landing place before it comes back to meet the ground (`past`). The stretched outline of a gallop, hind legs straight out behind and front legs far ahead, is only this; without it the run is a scuttle.
**Braking** is an act of its own, in this order: the head comes up or the gaze fixes on the spot; the hind feet swing far in under the belly; the front legs go out ahead nearly straight and the paws skid (`skids=`, a few tenths of a second, quick first, then dying; not the same length left and right); the chest sinks, the rump sinks lower, the weight lies back; then it all runs forward over the feet once more and comes back. The first steps after it are short and uneven. Name the skid to the audit: `slides=`.
**Bones first, from a side photo of this very animal standing**: write down the height of every joint as a share of the shoulder's height, and check that all legs reach the ground nearly stretched, not half folded. For a middle sized dog about: elbow .5 (level with the underside of the chest), front wrist .2, knee .5, hock .27, hips as high as the shoulders. A foot is one more short bone: flat while it carries, hanging back when it lifts, stretched ahead just before it lands. Legs that look like arms are nearly always too long in the bones for the height they stand at.

**Which way is ahead?** Most go nose first. Crabs go sideways: the legs on the leading side pull, those behind push, the body faces across the way, the eyes look where it likes; the quick ones run on the front three pairs and hold the last up. Give `homes` in the body's own axes and let the heading differ from the way.
**The body shows the legs' work.** At speed it sinks and rises once per set of feet, rolls a little to the side that pushes, never like a sine: each push has its own strength. In a **trot** the back is nearly a plank, and that is right; what a stiff trot lacks is the bounce: up and down by 13 % of the leg's length, twice a stride, lowest over the standing pair (one dog, tracked). In a **gallop** the back does half the work: rounded while the hind feet swing in under it, stretched while the front ones reach, once a stride (2.7 a second for a big dog), and the tail swings through some 90 degrees behind it. In a walk it is the hips and shoulders that go up and down in turn. `move.trunk(c, phase, leg, kind)` gives rise, pitch, bend, sway and tail; the head holds itself steadier than the trunk (`follow` with a negative share). What it carries (claws, a load, a rider) lags behind. On a soft ground every foot leaves its mark, a quick one throws some up behind it.
**Setting off is not a ramp**: it gathers (.1 to .2 s, lower, leaning against the way), then the first push is the hardest, feet slip a little. A stop runs past the feet and comes back.

- **Heel, flat, toe**: the foot is a bone of its own. It turns as it lands and peels off as it leaves, the heel first, from about the middle of the stand on; let it leave too late and the whole body has to dip for the leg behind. `move.soles` gives ankle, ball and angle: heel first for people, `heel=False` for paws, which land on the ball and stay up on it.
- **Between the feet, not from foot to foot**: ahead, the hips go almost evenly (a tenth or two faster and slower within a step); only to the side do they go over the foot that carries, a little before it carries. Hips on a spring towards the standing foot lurch ahead with every step.
- **The leg that stands is long.** Height of the hips = what the standing leg allows, nearly stretched: `move.tall(feet, loads, hips, reach, dt)` gives it for any number of legs (people .995 of the bones, pillars .985, legs that always stay bent less); knees that stay bent are the commonest sign of a puppet hung too low. Let the last foot roll off after the body instead of holding the body back.
- **Arms** swing from the shoulder against the leg of their side, a beat late, elbow a little bent and more so in front, small when slow; hands never stop together at the end of the swing.
- **Body**: highest when a leg stands straight under it, lowest when both share the weight (people 3 to 5 cm); it sways over the foot that carries (2 to 4 cm); hips and shoulders turn against each other; it lands softly, never with a corner in the curve.
- **Start and stop**: it falls forward first, then the foot catches it. A stop takes one or two shorter steps, the body goes past its feet and comes back, then a change of weight.
- **Turning to a place** (a seat, a door, somebody): the last two steps of the way are already shorter, the trailing foot is brought up before anything turns, then two to four small steps on the spot; head first, then chest, then hips, and the feet only when the hips ask for them. Feet further apart than half a leg in a turn read as a lunge.
- **Sitting down** (one older man on a bench, read frame by frame): look or feel for the seat; the trunk goes forward some 40 degrees **while** the seat goes back and down, so that the weight stays over the feet; hands slide down the thighs or one reaches back and bears weight; the last hand's breadth is a drop; only then the trunk comes up (about .4 s), and a small shift finds the comfortable place. .8 s in all, up to twice that when old. Getting up is its own act: feet drawn in, trunk forward, push, not the film run backwards.
- **Old, tired, hurt, loaded** are numbers, not a style laid over it: shorter steps (.5 of the leg instead of .7), slower beat, both feet down longer (a third of the time instead of a fifth), feet lifted and rolled less, trunk forward, arms quieter, more and smaller steps in a turn, a hand that looks for support, a wait before anything hard.
- **Heavy ones on pillars** (elephants, giants, a walking house): legs almost straight, two bones, feet lifted low and set down flat, never two off the ground on one side for long; `gait(..., leg=)` slows the beat by itself. No flight, no bounce: quick is a longer and quicker walk. The weight goes over first, then the free foot leaves; when it stops, the body runs on over its feet and comes back; head and trunk nod with every step, late.
- Uneven: every step differs a little in length and time. Two feet that land with the same sound, ten times, are a machine.

**Who is chased leads.** Lay the way of the ball, the prey, the bus first, let the runner aim where it will be, and keep both in the picture (`grey.framed(must=...)`), or the chase is only a run.

## Leaps, hops, dives

One act in five parts, and each has its length from weight, not from taste: **load** (it sinks and leans out, the arms or tail go back; careful ones look first and shift their feet), **push** (short and even, .06 to .3 s; the feet are still down, the body stretches along the way it will go, the toes leave last), **flight** (a fall: nothing speeds it up,
nothing holds it at the top; legs are drawn in, then reach for the ground), **landing** (the feet touch before the body has stopped; legs, back and head give one after another, the more the higher it came), **getting up again** (once, slower, no bounce; a step or a paw put right after it).
`move.leap(c, start, end, leg, off, high)` gives the hips' place, how far the legs are folded, the direction of travel and the seconds of each part; `move.falls(centre, fps, air)` proves any flight, also of a thrown or dropped thing. What makes a leap look like rubber: the landing swings up and down more than once; the body stretches in the air instead of in the push; the flight is eased.
**A thing without hips hops the same way** (a lamp, a chair, a tin; worked through in `scripts/examples/thing_acts.py`): what flies on the curve is its centre of mass. Take `move.leap` for that point, `leg` = its height when it stands. On the ground the foot stays and the body has to bring the centre to that height by itself: fold and stretch its joints until `move.centre` of the drawn body lies on the curve (halving the step finds it in ten tries a frame). In the air it is turned round: choose the pose, and the foot hangs where the centre minus the pose puts it.
A heavy foot costs height: it comes up last, jerked off by arms that are already flying. Then `move.falls(centre, fps, air, most=6)` with the centre of the body **as drawn**: it also reads the push, and fails a jump that was only a curve laid under a body that never stretched.
**What a faceless thing acts with**: something that looks (a lamp's shade, a car's front, a jug's spout), something that is a back (arms, a lid, a neck), and its distance from what it wants. Up is awake, back is wary, forward and low is curious, sunk is sad; the looking part gets there first, tilted a little when it wonders.
Give it something to be after, with a way of its own, before any of its own moves, and let it be late by a tenth or two. It keeps its real joints and its real weight: no part bends that cannot, and what is heavy is lifted by what is thrown up.
A row of hops loads out of the last landing: `off` of the next is the `low` of the last plus one push. Somebody startled hardly loads at all (`ready=.6`); a heavy or old one loads long and lands on more than its feet.

## Wings, fins, waves

- **Start from the worked one**: `scripts/examples/wings.py`, a bird that sits, leaves, flies, glides, brakes, lands and puts its wings away. The pace along the way comes first, and most of the rest follows from it:
  - how the body stands: slow is upright, fast is flat, the brake most upright of all;
  - how often it beats: much to rise and to brake, less at travelling speed, not at all in a glide. **No beat, no height**: between beats it sinks (print it), and a bend leans by atan(speed x turning / 9.81);
  - it comes in **below** its landing place and rises onto it: the last speed is spent on height. The feet reach forward for the last .15 s, the body swings past them, the tail goes down, up, down;
  - the head goes with the way and not with the beat: take the beat's rise out of it, let the neck make up the rest;
  - after the touch the wings stay up over the back and are closed **from above**, slowly, one a moment after the other, and sink to the side last (a gull, slowed footage: four times as long as the opening); the body and the legs answer the folding with small shifts.
- **Flying**: `act.wing(shoulder, phase, a, b, c, out=...)` gives shoulder, elbow, wrist and tip for any moment of the beat, open or folded away. A wing is an arm with three joints: on the downstroke it is stretched, goes forward as well as down, takes the larger part of the beat (.55) and its tip hangs back
  and bends up; on the way up the wrist rises first, the wing closes to about half and the hand droops. The body rises with the downstroke and sinks on the upstroke; the head stays level, the neck takes it up. Speed up the phase, do not restart it; beats come in groups, with glides between.
  **Take-off, in this order**: looks where it will go; crouches (.15 to .3 s) while the wings open and go up; the legs push, and do most of the work; the first downstroke falls together with the push, so the feet leave during it, not after two beats on the spot; body steep (40 to 60 degrees), strokes
  wide (130 to 150 degrees) and leaning forward (`tilt=`), then both ease to level and 60 to 90 within four to six beats; long legs dangle first and trail straight after a second, short ones are drawn in. **Landing** backwards: body up, wings wide against the air, legs forward, two or three small quick beats, knees give, wings held a moment, then folded.
  Bank before the turn. Big birds run or drop into the first metres. Insects: a blur of the whole stroke, not single wing pictures. Feathers in a preview: lay them from the bones backwards and fan them from the wrist; a flat board for a wing makes every flight look wrong, however good its timing.
- **Swimming**: a wave runs from head to tail and grows; the head hardly moves. Speed = the wave's speed, less some slip. Bursts and glides.
- **Snakes, worms, tentacles**: the body follows the head's own way; a bend travels along, base to tip, it does not appear everywhere at once.

## The camera in somebody's hand

It is a walker: speed from the ground and the bends (1.1 to 1.4 m/s), steps from the distance gone, the lowest point at the footfall (2 cm), a sway to the side at half the rhythm, a small knock when the heel lands that dies in a tenth of a second, breath when standing, looks that begin before the turn, one last change of weight after the stop. Noise on a smooth path is not a walk. `move.walker(c, way, ground, looks=...)` gives all of it, and the seconds of the footfalls for the sound. Clear the way first: `proof.clear(eye, things, wide=.35)`; turn or move the thing that is in the way, not the way.
One long take from sun into shade: `proof.meter` for the exposure, which follows partly and late, like an operator's hand.

## Check

- `audit(planted=...)`: sliding feet are the first thing anybody sees. `weight=` when it stands or walks slowly.
- `move.walks(hips, loads, fps, leg)` on the steady part: goes ahead evenly, rises and sinks, weight passes over both feet, steps fit the leg.
- **Every frame of two steps from the side**, close, not only a strip of the whole film: bent standing knees, a dip, a late heel are seen there and nowhere else.
- Way gone in one stride = stride length on the ground, printed.
- Ghosts of eight frames of one stride: feet draw flat bottoms and arcs, the head draws a soft wave.
- The rhythm against footage of the same size of creature.
