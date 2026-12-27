# Motion: how to make anything move so that it is believed

For every ask in which something moves by itself, is moved, or is thrown: an animal, a hand, a machine, a car, a lamp with a mood, a flag, a drop. No file
here says how your subject moves. They say how to find out, how to build it, and how to prove it. A subject nobody wrote about goes through the same steps.

**Movement is its own stage, with its own bar, before the look.** It is built and judged in plain grey. Fur, material and light come after it is
good, never to hide it. Good stills hide bad movement: a film can be beautiful in every frame and dead.

**Read what this ask needs, not everything**: this page as far as "The order" and the steps; then the worked example nearest to it, which is most of the work; then the one branch. Look the rest up when a check sends you there.

| It has | Start from (`scripts/examples/`) | Branch |
|---|---|---|
| a person, or anything upright on two legs | `person.py` (rig, body and proportions from `kit/person.py`), `two_legs.py` | [travel](travel.md), [anatomy](../character/anatomy.md) |
| four legs, many | `four_legs.py` | [travel](travel.md) |
| wings, fins | `wings.py`; birds in number: `flock.py` | [travel](travel.md) |
| clothes, hair or a cape on whoever moves | `dressed_person.py`; `kit/wear.py` after the movement is done | [clothes](../character/clothes.md) |
| a hand that takes something | `one_hand.py` | [hands](../character/hands.md) |
| a trunk, tentacle, tongue, ears that act | `no_bones.py` | [passive](passive.md), "Muscle without bones" |
| motors, cylinders, wheels | `machine.py` | [machine](machine.md) |
| somebody on something that moves: a scooter, a horse, a boat, a board | `rider.py` | [machine](machine.md), "Somebody on it" |
| two bodies on one rope: a leash, a tow, a kite, a boat at its post, a tug of war | `on_a_rope.py` (each body first, then `move.tether`, then `person.go(tug=...)` for the one who holds) | [passive](passive.md), "Held at both ends" |
| how hard a body works, whether it could do the act at all, where its weight stands: lifting, carrying, squatting, holding | `kit/effort.py` (`effort`, `settle`) | [travel](travel.md), "The weight stands on the feet"; [anatomy](../character/anatomy.md), "How hard" |
| only weight: cloth, ropes, throws, drops | `kit/cloth.py`, `move.chain` | [passive](passive.md) |
| a mass that gives: dough, clay, jelly, a cushion, a ball | `kit/soft.py` | [passive](passive.md), "A mass that gives" |
| something that floats or drifts: a boat, a bottle, a leaf, a duck | `waves.stream`, `waves.afloat` | [passive](passive.md), "On moving water" |
| many together: a flock, a herd, a crowd, fish | one of them first, from its own row; then `kit/group.py` | [travel](travel.md), "Many together" |
| a load to keep level: a tray, a cup, a stack | its carrier first; `kit/carry.py` | [passive](passive.md), "A load that must not tip" |
| fire, smoke, a blast, a hit that throws things | `blast.py` (somebody gathers it, throws it, it hits, they live with it), then `blast_scene.py` for its picture | [passive](passive.md), "Fire, smoke, blasts" |
| a thing without a face that acts, or hops (a lamp, a chair, a tin) | `thing_acts.py` | [travel](travel.md), "Leaps" |
| several acts in one take that still jump where one hands over to the next | its own row first; then `kit/whole.py` | [the whole body at once](whole.md) |
| none of these (a walking house, a creature of water) | the one whose **way of standing** is nearest: on feet, on one foot, hanging, rolling | its branch |

## Why made movement looks made

Poses are keyed one after another, and every key brings the thing to a stop. The viewer sees move, stop, move, stop; one part at a time; back to the same
rest pose; a body that stands still while an arm works. No amount of easing cures it, because the fault is in the way of thinking: a list of poses.
What is real has **wants** that overlap, **weight** that answers late, and **consequences** all through the body. Build those three, and the poses come out by themselves.

## The order: from the inside out

For everything that moves, from the first hour, never as a repair. A stage starts when the gate of the one before it is passed; a fault found later is mended in the stage it belongs to, and the later ones follow by themselves.

| Stage | What is built | Its gate |
|---|---|---|
| 1. Study | how this one is built and how it moves, with times | a table or a read take, in numbers |
| 2. **Rig** | bones or axles at true size, where they truly turn, each with its easy and utmost range. On top the **handles**: what is steered is the hand's place, the foot's place, the seat, the look, the grip; elbows, knees and shoulders follow: `act.elbow` solves each limb from its handle, then `act.Rig.solve(aim=, turn=, put=)` sets the bones (a simple figure may be solved straight from its handles, as `kit/person.py` and `two_legs.py` do). A chain that stands on one end and acts with the other (a lamp, a crane) is solved the same way, from its foot to its tip | every joint at both ends of its range; every handle pulled to its limit: nothing flips, nothing comes loose |
| 3. **Movement on the bare rig** | the steps below, all on the handles | drawn as bones only (`grey.bones`): it reads, `move.audit` says PASS, the centre of mass (`move.centre`) stays over what carries it or a push explains why not |
| 4. Mass | one continuous body round the bones ([dressing](dressing.md), `kit/flesh.py`, `examples/body_on.py`): it bends, swells, presses flat | the same movement in grey, as thick, as dark and as pale as its cover will make it (`grey.coated`): nothing passes through anything, contacts hold, a stranger says "alive" |
| 5. Cover and followers | skin, fur (`flesh.Coat`, `kit/skinned.py`, `examples/dressed.py`), cloth, face, tail, soil, what hangs | they answer the movement and never lead it |
| 6. Look | surfaces, light, camera, render | [critique](../../references/critique.md) |

In one film the face and the fur came first and the movement last. It took many rounds to mend what stages 2 and 3 would have shown on the first day. On bare bones a stiff back, a glued seat or an elbow that sticks out has nowhere to hide.
**One creature, one rig.** Body, hands, face, tail and ears hang on one skeleton and are solved together (`act.Rig(...).join(act.Face(...))`), so a lean of the hips carries the jaw and the eyes, and the eyes can
hold a place in the world while everything under them moves (`solve(look=)`). A face, a hand or a tail animated by itself and placed on the body afterwards always shows: it does not know what the body did.
**List what has a joint, from end to end, before moving anything**: also jaw, lips, tongue, eyes, lids, brows, ears, toes, a machine's flaps and hoses. `move.stir` prints how much each part moves; a part at 0 is a question to answer, not to skip.

In a machine the rig is its pins, slides and cylinders; for a cloth, a rope or a liquid stage 2 is what holds it and what pulls it.

## The steps

1. **Study this one** ([study](study.md): where to find footage, how to read and track it). Real footage of it, or of its nearest relative in build and size, in the browser. Write down, with times: what it does between the big actions; what moves first and what still moves when the next thing starts; how far the middle of the body goes along; what rests on what.
   - Time one **ordinary** move of each part (25 cm in .33 s): it sets every other duration (`move.law`). The quickest second catches the eye and is not the rule.
   - Find the three or four **big moments**, where the outline becomes another one, and read those frame by frame. Few and large before many and small.
   - Best of all, read a whole take of 5 to 15 s into notes and build from it (`move.trace`). Every stretch of the film stands on a take, the quiet ones too.
   - Track head, hand and shoulder for their real speeds (`scripts/track.js`); step 10 lays ours beside them. No footage to be had: the table "How quick things are" there, and say so in the notes.
2. **Take it apart.** Which parts are there, what does each hang on, about which point does it turn, how far can it go, how far does it go at rest, how heavy is it.
   Mark who is driven (a motor, a muscle), who is carried, who only hangs.
3. **Write the wants, not the poses.** One line a part: what it is after, and when (`Track.go`). Eyes, head, trunk and each limb have their own line and their own times. The next
   want of a part starts **before** the last one has ended. What is asked for (the bite, the throw, the landing) has fixed moments: work backwards from them with `arrive=`.
   Fill the time between with what such a thing does by itself: looks, shifts its weight, settles its grip, corrects its balance. Never "back to the rest pose". **But only as much of it as the real one does in this state: count it first** ([study](study.md)). A calm animal at its meal does almost none of this; filler on every second is the other way to look like a machine, and worse, like an ill one. For anybody alive `move.life(c, seed, pace)` gives a first layer of this
   (looks, seat, breath, moments to put a foot or a hand down anew), to be added to the acts. It is filler: on a bare act it cut the still time from 69 % to between 32 and 45 %, and the act still failed the audit. The small jobs that belong to this work you write yourself.
4. **Let the weight answer.** Each part gets the speed it can have, from the study. Heavy ones leave late and swing past; light ones are quick and stop dead.
5. **Let the rest pay for it.** An arm that reaches takes the shoulder, the chest and the hips along, each a smaller share and a little later (`follow`). A turn of the head turns the trunk.
   A push goes into the ground through the feet. Two things that meet both move: the head comes to the food, the hand to the ball. Nothing works alone.
6. **Hold the contacts.** What stands does not slide, what is held does not swim, what rests has something under it. Solve the limb between the body and the contact, last (`act.elbow`, `steps`).
   **Write the contact plan before the movement**: one row for every hand, foot, tail, wheel and tool, one column a second, and in each cell what it touches there (the ground, the knee, the food, the rail) or "on its way to". An empty cell is a limb floating in the air. The place belongs to the thing that carries it, so it is worked out each frame from the knee or the stone,
   never typed in as a point: the palm on the stone stays while the body leans over it, the hand on the shin goes where the shin goes. In one film the resting hand had been a typed point, corrected for days with small moves; given four real contacts (own shin, own knee, the face, the stone) it stopped looking like a prop in one evening.
7. **Hang the passive things on it**: ears, hair, straps, aerials, tails, liquid. They stay behind at the start and swing on at the end (`drag`, `act.Cloth`). Never keyed.
   Ask of each whether it has **muscle**. A strap hangs; a tail, a trunk, a tentacle or an ear also carries a shape of its own that wanders slowly from root to tip, and only on top of that does it swing (`move.chain` with `rest` as a function). Without it a tail is a rope, with too much stiffness a rod.
8. **No act twice.** What happens again (a bite, a step, a wave, a stroke) comes in uneven runs: another way in, size, tempo, pause; between them small jobs near the work (a new grip, a nibble, a look), not a trip home and back.
   Every limb gets something to do: the one that only holds on takes hold again, helps, wipes. **Force shows where it meets resistance**: what is torn, pushed, caught or lifted makes both sides give and spring back.
9. **Keep it unquiet**: a slow wander on every part that would be a constant (`unrest`), events at uneven times (`moments`). For a machine: motor hum, play in the joints, the road.
10. **Prove it**, in this order, and mend before anything is dressed ([proof](proof.md): what each check means, how to read a FAIL):
   - `move.audit` with every part from end to end, places as well as turns, joints with their ranges, feet as drawn. FAIL is shown to nobody. What is wanted goes into `holds=`, `grips=`, `hits=`, `props=`, a measured stillness into `still=`; the measured subject overrules every limit here.
   - `move.stays`, `move.hovers`, `move.elbows`: does a hand, foot or tail stay in one place or hang over nothing, does a resting arm carry its own elbow? `move.through`, `move.turns`: does anything pass through anything, or flip for one frame?
   - A throw, blow, jump: `move.big_act`; in the air `move.falls`; a walk `move.walks`.
   - `move.beside(ours, study)`: too much, or in the wrong part? The audit only finds too little. Quiet it with less of everything and `move.rests`, never with another act.
   - `grey.framed`, `grey.outline`, then `grey.strip` and `grey.clip` from the film's camera and one other side: look at every joint, every contact, every part of the rig in the picture.
   - The study beside it at the same step. Then a stranger with only the strips: "alive, or keyed? What gives it away, on which frame?"
11. **Five seconds before sixty.** One action that passes, then the rest, then the look ([style](../style.md), light, material).

## Which branch

| What moves | Read |
| --- | --- |
| somebody alive, or acting as if: person, animal, creature, mascot, a lamp with a mood | [character/acting](../character/acting.md), and [travel](travel.md) when it goes somewhere |
| a hand that grips, holds, lets go | [character/hands](../character/hands.md) |
| anything that walks, runs, crawls, climbs, flies, swims, hops, on any number of legs or wings | [travel](travel.md) |
| motors, hinges, pistons, robot arms, vehicles, doors, lids, mechanisms | [machine](machine.md) |
| what is thrown, falls, bounces, swings, hangs, flutters, pours, burns | [passive](passive.md) |
| the camera | [camera](../camera/cinematic.md); a camera in somebody's hand is a body that walks: [travel](travel.md) |
| a drawn or stylised world (anime, cartoon) | the same steps and the same audit, then pushed: seven steps with numbers in [style, Drawn movement](../style.md); the held drawings come last, after the audit |

A film usually needs two: a van in the rain is a machine, its aerial and wipers and drops are passive.

## The tools

**Worked examples to copy from**, whole and passing their own checks: `scripts/examples/four_legs.py`, `scripts/examples/two_legs.py` (see [travel](travel.md)), `scripts/examples/one_hand.py` (see [hands](../character/hands.md)), `scripts/examples/machine.py` (see [machines](machine.md)), `scripts/examples/wings.py` (see [travel](travel.md)). Seen again and again: twenty lines on the kit, in an example's order, came out better than ninety lines of somebody's own planner. When a kit call exists for a step, use it, also when writing it yourself looks quicker.

`kit.move` (numbers only; besides the general ones it holds the eyes `eyes`, a coat that rises `wave`, a shake `shake`, a runner's trunk `trunk`, a jump and its proof `leap` and `falls`) and `kit.grey` (pictures without a renderer, half a second to two a frame, no graphics card). Both open with a worked example; read it, it is short.

```python
import sys, numpy as np; sys.path.insert(0, "<skill>/scripts"); from kit import move, grey
c = move.Clock(6, 24); t = c.t
arm = move.Track((0, .2, .1), move.law((.25, .33)), over=.04)          # one real move, timed: 25 cm in .33 s
a = arm.go((.1, .1, .5), begin=.6, arc=.15); arm.go((.3, .2, .3), begin=a - .12); arm.go((.12, .1, .42), begin=2.1, hurry=.7)
hand = arm(t) + .002 * move.unrest(t, 1, 3); chest = move.follow(c, hand, share=.2, late=.08, f=2.2); hips = move.follow(c, chest, share=.4, late=.07, f=1.6)
move.audit({"hand": c.frames(hand), "chest": c.frames(chest), "hips": c.frames(hips)}, 24, middle=["chest", "hips"])
```

Values from these go to Blender as one key a frame (`LINEAR`), or straight into the mesh for a skinned body. Do not key a few and let Blender ease between them: that is the fault above.

## Red flags

| Thought | Reality |
|---|---|
| "First it looks, then it reaches, then it bites" | That is a list. It looks, and is already reaching, and the head is on its way. |
| "I will ease the keys more softly" | Softer stops are still stops. Overlap the wants. |
| "The arm is moving, the body can stand" | The body is what moves the arm. |
| "It returns to its pose, ready for the next act" | Nothing alive has a home pose. It ends where the act left it. |
| "The audit complains about a limit I set too tight" | Look at the frame first. Bent wrists were called "natural" once, for four seconds. |
| "It looks dead, I will add small movements" | Measure first which part is too still and which is already too busy. Life is rest that breathes nearly all the time, work in the hands and trunk, and rare quick turns; not a slow glide. |
| "The main act is studied, the rest I can fill in" | The filled-in seconds are the ones that look keyed. Find what the real one does there. |
| "That hand is only resting" | For how much of the film? Lay every tenth frame side by side and look at that hand alone. |
| "It is copied from a real one, so it must be better" | Put it in the blind pair all the same. A real act built in the wrong place lost to the plainer version it replaced. Keep the old one until the new one wins. |
| "The judge says the hand goes through the head" | A judge of stills sees one side. Measure the gap first (`act.poke`, `move.hovers`): one such "broken" had 28 mm of air. Then mend what made it look so: the side it is seen from, not the joint. |
| "One version more, with a little more life in it" | If three versions in a row win by "a shade", you are polishing the wrong layer. Lay the blacked-out outlines beside the real one's and look for the big thing that is missing. |
| "The judge's last points are small" | Each is looked at in the frames before it is put aside. What a stranger saw, the user will see. |
| "In grey it looks like a small person" | It is bald. Fur, feathers and cloth hide neck, shoulders and hips, and carry the pattern the eye knows it by. Draw it with `grey.coated` before anybody judges the body or the movement, and before you rebuild a body that measures right. |
| "I checked some frames" | A leg that turns the wrong way for one frame is on none of them. The audit reads all. |
| "Now the render, then we will see" | Movement that is wrong in grey is wrong and expensive in colour. |
