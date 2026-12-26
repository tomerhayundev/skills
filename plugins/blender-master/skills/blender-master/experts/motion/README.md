# Motion: how to make anything move so that it is believed

For every ask in which something moves by itself, is moved, or is thrown: an animal, a hand, a machine, a car, a lamp with a mood, a flag, a drop. No file
here says how your subject moves. They say how to find out, how to build it, and how to prove it. A subject nobody wrote about goes through the same steps.

**Movement is its own stage, with its own bar, before the look.** It is built and judged in plain grey. Fur, material and light come after it is
good, never to hide it. Good stills hide bad movement: a film can be beautiful in every frame and dead.

**Read what this ask needs, not everything**: this page as far as "The order" and the steps; then the worked example nearest to it, which is most of the work; then the one branch. Look the rest up when a check sends you there.

| It has | Start from (`scripts/examples/`) | Branch |
|---|---|---|
| two legs, four, many | `two_legs.py`, `four_legs.py` | [travel](travel.md) |
| wings, fins | `wings.py` | [travel](travel.md) |
| a hand that takes something | `one_hand.py` | [hands](../character/hands.md) |
| a trunk, tentacle, tongue, ears that act | `no_bones.py` | [passive](passive.md), "Muscle without bones" |
| motors, cylinders, wheels | `machine.py` | [machine](machine.md) |
| somebody on something that moves: a scooter, a horse, a boat, a board | `rider.py` | [machine](machine.md), "Somebody on it" |
| only weight: cloth, ropes, throws, drops | `kit/cloth.py`, `move.chain` | [passive](passive.md) |
| a thing without a face that acts, or hops (a lamp, a chair, a tin) | `thing_acts.py` | [travel](travel.md), "Leaps" |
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
| 2. **Rig** | bones or axles at true size, where they truly turn, each with its easy and utmost range. On top the **handles**: what is steered is the hand's place, the foot's place, the seat, the look, the grip; elbows, knees and shoulders follow: `act.elbow` solves each limb from its handle, then `act.Rig.solve(aim=, turn=, put=)` sets the bones. A chain that stands on one end and acts with the other (a lamp, a crane) is solved the same way, from its foot to its tip | every joint at both ends of its range; every handle pulled to its limit: nothing flips, nothing comes loose |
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

1. **Study this one.** Real footage of it, or its nearest relative in build and size. Watch it at a quarter of a second, then the key second frame by frame. Write down:
   what it does between the big actions; what moves first and what is still moving when the next thing starts; how far the middle of the body goes along; what rests on what.
   **Time one real move of each part, and choose an ordinary one** (25 cm in .33 s). That one measure sets every other duration (`move.law`). The quickest second of the footage catches the eye and is not the rule: built from it, everything twitches.
   **Best of all, read a whole take.** Choose five to fifteen seconds of the real thing doing this, or something near it. First the overview: `scripts/look.js` (2 KB, one browser call, pictures in colour: the whole film at 1 a second, the act at 4, its quickest half second at 24). Then put its frames on a sheet that can be measured (`scripts/track.js` run in the page, its whole text sent as the code of the browser call, a quarter of a minute; those who wrote their own shorter one lost the tracking and the waiting for adverts: `study.grab`, `study.show`; .13 s apart, a face at least 60 pixels high) and write down for each: where the head looks (left-right, up-down, tilt),
   how high and how far to the side the body is, where the hand or foot is from what it works on, what touches what. Forty rows of rough numbers, read by eye, become the movement with `move.trace`. In one film several rounds of invented
   timing were still called keyed by strangers. A read take brings a rhythm, pauses and changes of posture that were nobody's idea; it still has to pass step 10 like any other. Read what it does, then fit it to your body and your story; keep the uneven times.
   **Find the few big moments first, and read those frame by frame.** Go through the sheet for the pictures in which the outline is another one: the back of the head, a throat, a crouch, a body half as high as before. In fifteen seconds there are three or four, each under a second, and they are what makes a stranger say "alive"; the rest is quiet. A blurred picture between two notes is a question, not a gap: grab that second again at .067 s.
   In one film such a second had been read, .13 s apart, as "looks away, 66 degrees". Read again it was a toss of the head: up, neck stretched, thrown back till only the throat showed, rolled over the shoulder and straight into the next bite, in .66 s. For twenty-eight versions the film had been given more and more small life instead, and judges kept writing "nailed down" and "floats".
   A big gesture that comes back several times exactly alike is that one animal's habit, not the kind's way of moving (this toss came three times in nine seconds): take it once, or find another animal.
   So build **few and large before many and small**, and lay the smoothing only over the quiet stretches: a filter that calms the notes takes exactly these moments away.
   **Every stretch of the film needs a take behind it, also the quiet ones.** Go down the seconds and write beside each what real footage it stands on. The seconds with none are where strangers will find the faults: in one film the asked-for acts were read off footage and the ending was made up (a neat cleaning of the hand);
   half of a judge's worst faults sat in those four seconds. The same animal, filmed on when its food was finished, did something nobody had thought of: turned away, licked its lips twice, bent to look below, came back with a blink. Look at what the real one does just before, between and after the act, and let that be the story.
   **What is read off a picture goes back through a camera.** "Half a head to the right of the mouth" is right in the picture, not along the body's own axis. Put it back with your camera's right, up and towards-the-lens directions, as if your camera were the one in the footage, and choose the depth yourself (`move.seen` does it). In one film the hand was laid along the body's axes with the camera
   standing 19 degrees to the side: every held meal stood a third of a head too far out, and for ten rounds it read as food being presented. Then check it as a picture: measure the same distance in your own frame.
   **Then read a second take, at the moments that differ most from the first.** One take gives one kind of moment, and a film made from it stays in one silhouette. Take from the second what changes the outline: a turn right away, a stretch, the head thrown back.
   **Then let a machine read it too.** The eye reads order, looks and contacts well, and speeds badly: rough numbers .13 s apart shake by themselves, and the shake becomes movement. `scripts/track.js` runs in the browser tab on the playing video, follows an eye, a nostril, a knuckle or a bolt from frame to frame, and gives
   its speed in lengths of the thing itself (checked on a clip with a known path: speeds within 1 %). Take head, hand or tool, and shoulder or hip, two seconds or more of each kind of moment. 
   **Clean the read take against the tracked one, not by feel.** Notes read by eye are a few degrees off each time. Three ways out, and each spoils something: `trace` as read keeps the error as jitter, a low `soft` softens the quick turns with it, `move.settle(notes, near)` makes true holds and can make too many. Try the three on the numbers of `move.pace` beside the real ones before choosing:
   one small monkey's head (real: typical .48, quick .89 heads a second) came out at .44 and 1.41 as read, .37 and .78 smoothed, .21 and 1.41 settled hard, .36 and .97 settled with `soft=4`. The smoothed one and the last were about equally near; the last kept a little more of the snap. A living head hardly ever stands quite still, and its quick turns are rare; a robot's, a bird's or a lizard's does hold and snap.
   **Slow-motion footage lies about time.** Find its factor before using one number of it: a drop, crumb or splash that falls freely has fallen 4.9 x t x t metres after t real seconds; or a rhythm that is known (its beat or stride at normal speed in another clip). No way to find it: use its order and shapes, not its times.
   **Finding the footage is work too, ten minutes of it.** Long unedited takes beat clips: search the kind of thing with "4K no narration", "relax", "ambience", "raw footage", "test run", "field recording"; a tripod or a feeding place gives a camera that stands still. Titles hardly ever name the small act you need, so look inside: the whole video as one sheet (100 frames),
   then the stretch where the subject is alone, large and unhurried at one frame a second, then the act itself at .125 s, cropped. One wild monkey's scratch of 1.4 s was found that way in a film of fifteen minutes, in four looks. Nothing usable of the thing itself: the same act by a relative of the same size.
   Leave out what the animal does only because it is caged, ill or tired. Look at footage in the browser; downloading it needs the user's yes.
   No footage to be had: the table "How quick things are" below and the laws in the branch file, and say so in the notes. It will be weaker.
2. **Take it apart.** Which parts are there, what does each hang on, about which point does it turn, how far can it go, how far does it go at rest, how heavy is it.
   Mark who is driven (a motor, a muscle), who is carried, who only hangs.
3. **Write the wants, not the poses.** One line a part: what it is after, and when (`Track.go`). Eyes, head, trunk and each limb have their own line and their own times. The next
   want of a part starts **before** the last one has ended. What is asked for (the bite, the throw, the landing) has fixed moments: work backwards from them with `arrive=`.
   Fill the time between with what such a thing does by itself: looks, shifts its weight, settles its grip, corrects its balance. Never "back to the rest pose". For anybody alive `move.life(c, seed, pace)` gives a first layer of this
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
10. **Prove it**, in this order, and mend before anything is dressed:
   - `move.audit(...)` with every part, every joint's easy and utmost range, every foot **as it is drawn** (after the reach was solved: a leg that is too short pulls its foot along). A stillness that is wanted goes into `holds=`: whoever listens or lies in wait really stands still (a listening fox, tracked: 60 % of the time; a stalking heron 93 %), and only breath, ears or eyes go on.
     When the study shows a subject that is mostly still, hand its measured share in: `still=.9` for that stretch, audited by itself. **The measured animal overrules every limit written in this skill**; without a measurement the limits hold, and the notes say so: small moves put in only to get under a limit are invented movement, and for an animal that stands and waits they are wrong. Frozen without a breath fails all the same.
     **A part you did not hand in cannot fail**: list the skeleton from end to end, feet, knees, tail and held things too, and look at which are missing. In one film the audit passed three times while the feet were glued, because nobody had given it the feet.
     Hand in **places as well as turns**: a seat that tilts but never travels passes on its angles and still looks nailed down. Middle, seat and feet go in with their positions. It ends in PASS or FAIL. **FAIL is not shown to anybody**, with one way out: a check that cannot fit this subject (its limits come from other sizes, other builds). Then the notes say which line, why it cannot fit, and what was looked at in its place, frame numbers included. "It is only the audit" is not a reason; a number from footage of the real one is.
     Its limits are shares of the quickest moment in what it is given. A film with a calm part and a violent one is audited part by part (cut the arrays at the change, each at least two seconds), then once as a whole for joints, jumps and feet.
     A throw, a kick, a blow, a jump: `move.big_act(hand, hips, release, fps)` asks whether it goes away first, whether the body leads, comes along, and goes on afterwards. 'hips' is the heaviest part that moves (a lamp's lower arm). It leads only if it has a movement of its own that starts earlier: a body that is worked out backwards from the tip always moves on the same frame.
     What truly strikes, lands, lets go or is caught may change its speed in one frame: name those frames in `hits=` (frame numbers of the film, also when you give the audit only a part of it with `first=`), a hand that holds on in `grips=`.
   - `move.stays(ends, fps, size, rests=)`: every hand, foot, tail tip and tool: which share of the film is it in one and the same place? The one that only leans or holds on is the one nobody looks at while building, and the first a viewer sees. In one film a resting hand spent 57 % of the time within
     a third of a head of one spot. It shifted by a finger now and then, so the audit passed, a judge's remark about it was put aside as small, and the owner of the film saw it at a glance. `size` is the length of the part that moves, not of the whole animal: a trunk is asked with the trunk's length. Either it has a reason to stay (it stands, it carries, it drinks: name it in `rests=`) or it gets work: it scratches, holds the other side, props somewhere else, hangs.
   - `move.hovers(ends, body, fps, size, works=)`: which hand or foot hangs still with nothing under it? A solver holds it above the knee as gladly as on it.
   - `move.through(limbs, bodies, fps)`: forearms, hands, tail and held things as sticks with a thickness, against trunk, head, thighs and each other. A hand that goes from one place to the next takes the short way, straight through the chest; in one film it lasted a single frame, four rounds of checks passed it, and a stranger with the every-sixth-frame sheet saw it at once.
     The same check found an arm that lay **in** its own knee instead of on it. Mend the way (`arc=`, `side=`, a body that turns aside), not the last frame.
   - `move.turns(rots, fps)`: does a hand, a foot or a head turn over for one frame? It reads as one broken picture in the film, and places alone do not show it.
   - `move.beside(ours, study)`: each part's speed next to the tracked one (`move.pace` for ours, through the film's camera). **The audit asks whether there is enough movement. Only this asks whether there is too much, or in the wrong part.** In one film four versions were each made "livelier"; the head ended at twice
     the real speed with a shake of 3 to 6 a second, while the shoulders and the free hand hardly worked. Judges kept calling it keyed, and no number in the audit said why.
   - **Quiet is measured too.** What cures a body that does too much is not another act but less of all: keep each channel's slow way and shrink what swings about it (a moving mean over a second and a half, then the rest times .3 to .5 for the head, .4 to .6 for the trunk),
     and leave the few big acts whole. But small is not enough: a head that glides a little all the time still reads as keyed. Real heads, eyes, idle hands and birds go quickly, arrive and **stay**: `move.rests` turns a wandering channel into looks and rests
     (its typical speed falls, its quick moments stay quick; compare 'typical' and 'top' with the footage: far apart in the real one, close together in a glide). Every "a little more life" that was added on a judge's word has to pass `beside` again.
   - `move.score(...)`: one row a part. Blocks with black between them are poses in a row. Woven rows are a body.
   - `grey.clip` and `grey.strip`: every frame of the fast second, every third of the rest, from the film's camera and from one other side. Look at each joint, then at each contact.
     Check that the preview shows what the film will show: the held thing in its right amount on every frame, nothing hidden by an old line in the preview script. Go down the list of the rig's parts and find each one in the picture: in one film the tongue had licked the lips in the numbers for twenty rounds, never came out of the mouth, and nobody could tell because the grey picture did not draw it. A judge who sees a wrong picture judges the wrong film.
   - `grey.outline(frames, fps)`: how long does the blacked-out figure stay one and the same shape? A large body with one small part at work: `crop=` the picture to that part, or the body hides it. `audit` counts joints, a viewer sees the outline: a film passed with three quarters of its parts at work at once and still had one silhouette for two and a half seconds.
   - `grey.framed(look, places, fps, must=)`: is everything that acts, and everything that is looked at, in the picture? A look after something that has left the frame is a look at nothing. What is thrown, and **what it hits**, belongs in `must=` too: a hit off screen is a flash without a cause.
   - The study beside it at the same step. Then a stranger, who gets only the strips: "alive, or keyed? What gives it away, on which frame?"
   - **Try one dial in one sheet.** When a pose or a way does not come out, do not mend, draw, mend, draw: build the figure once, set one dial to four values, draw the same six frames for each, one row a value, and print the few numbers beside it (where the tip lands, how far the hand turned since the last frame). Four elbows side by side
     showed in half a minute what five single tries had not. The row that reads at a glance is the hold; numbers then clean the way to it.
   - **When a mend changes nothing, something later overrides it.** A limit, an old hold, a clamp written for another moment. Switch the later steps off one by one and print the same number; the hand that flipped 127 degrees was turned by a forearm limit counted from the shoulder down, right for a hanging arm and wrong for a raised one.
   - **Look from where the movement changes the outline.** A turn about the line of sight's own plane shows, a roll towards the lens hardly does: in one test a head shook by 17 degrees and, seen from the side, only the ears and the forelock seemed to move. Black out the frames: if the act cannot be read from the
     silhouettes, turn the camera or the body by 30 to 60 degrees before making the act bigger.
11. **Five seconds before sixty.** One action that passes, then the rest, then the look ([style](../style.md), light, material).

## How quick things are

Rules of thumb from general knowledge for **one quick move**, for a first guess; they were not measured for this skill. What you time in footage of your own subject wins over every line here.

| | |
|---|---|
| Head of a small monkey while it eats (tracked, one animal, 7 s) | half of the time slower than half its own height a second, nine tenths of it under one height a second, almost never at rest; its shoulder half as quick; its hand twice as quick. Quick turns: one in eight seconds |
| Eye jump | .03 to .08 s, then it rests .2 to .6 s |
| Blink | closes in .07 s, open again after .2 to .3 s |
| Head to something new | person 60 degrees in .4 to .6 s, small monkey or bird 90 in .1 to .2 s, horse or cow 1 s |
| Startle | .03 to .1 s after the sound, all at once, eyes and neck first; the freeze after it .3 to 3 s, in which breath, eyes, one small part go on |
| Decides to act after seeing | person .2 to .3 s, small animals .05 to .1 s |
| Chewing | person 1.2 to 1.6 a second, small monkey 2.5, rabbit 4, cow 1 |
| Breath at rest | person every 4 s, cat 2.5 s, mouse .4 s, horse 5 s; three to six times quicker after a run |
| Full strides at the quickest trot | about 4.5 / kg^.14 a second: mouse 7, cat 3.6, dog 2.8, horse 1.9 |
| Reach and take | 30 cm: person .5 to .7 s, small monkey .3 s |

A beat over a third of the frame rate (8 a second at 24) flickers or seems to run backwards: render more frames and use motion blur, or slow it a little.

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
