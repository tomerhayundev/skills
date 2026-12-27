# Study: how to read a real one before building it

Step 1 of [motion](README.md). Open it when you are about to look for footage, read it, or measure it. What comes out: a table or a read take with times, the few big moments, one timed ordinary move for `move.law`, and the numbers for `move.beside`.
Proportions are studied the same way and never from memory: `scripts/measure.js` lays a grid over a photo ([anatomy](../character/anatomy.md)).

Real footage of it, or its nearest relative in build and size. Watch it at a quarter of a second, then the key second frame by frame. Write down:
what it does between the big actions; what moves first and what is still moving when the next thing starts; how far the middle of the body goes along; what rests on what.

**First ask of every clip: is it in the same state as yours?** Kind, age, alone or with somebody, calm or excited, free or on a lead, fed by hand or feeding itself. Rhythm belongs to the state, not to the kind. One film took the rhythm of a meal from a pet that was being teased with its food; the client saw an animal with a disorder, "every second another way", and was right.
Look at three clips of different individuals in the state you are filming before choosing one, and prefer the plainest: one take, still camera, same act, about as long as your film. The clip that is the most fun to watch is the wrong one.

**Count how often it changes its mind, before any speed.** On a sheet of 4 pictures a second, write down each time the head takes a new direction, the trunk a new lean, and WHY (food, mouth, a sound, the next act). Speeds can all be right and the film still wrong: a head that turns at the real speed, but forty times.
Measured on one calm feeding monkey, 12 s: head about 7 new poses, nearly all up and down between the food and straight ahead; trunk none; the seat did not move; only the hands and the jaw worked. The film that had been judged against itself for seventy rounds had 42 and 28. `move.minds` counts it in yours; put the real count beside it.
Every turn in your film needs its because. No because: take it out, and let the part be still. What moves then is the breath, the jaw, the eyes.

**Time one real move of each part, and choose an ordinary one** (25 cm in .33 s). That one measure sets every other duration (`move.law`). The quickest second of the footage catches the eye and is not the rule: built from it, everything twitches.

**Best of all, read a whole take.** Choose five to fifteen seconds of the real thing doing this, or something near it. First the overview: `scripts/look.js` (2 KB, one browser call, a fresh load of the page before each sheet, pictures in colour: the whole film at 1 a second, the act at 4, its quickest half second at 24). Then put its frames on a sheet that can be measured (`scripts/track.js` run in the page, its whole text sent as the code of the browser call, a quarter of a minute; those who wrote their own shorter one lost the tracking and the waiting for adverts: `study.grab`, `study.show`; .13 s apart, a face at least 60 pixels high) and write down for each: where the head looks (left-right, up-down, tilt),
how high and how far to the side the body is, where the hand or foot is from what it works on, what touches what. Forty rows of rough numbers, read by eye, become the movement with `move.trace`. In one film several rounds of invented
timing were still called keyed by strangers. A read take brings a rhythm, pauses and changes of posture that were nobody's idea; it still has to pass step 10 like any other. Read what it does, then fit it to your body and your story; keep the uneven times.

**Find the few big moments first, and read those frame by frame.** Go through the sheet for the pictures in which the outline is another one: the back of the head, a throat, a crouch, a body half as high as before. In fifteen seconds there are three or four, each under a second, and they are what makes a stranger say "alive"; the rest is quiet. A blurred picture between two notes is a question, not a gap: grab that second again at .067 s.
In one film such a second had been read, .13 s apart, as "looks away, 66 degrees". Read again it was a toss of the head: up, neck stretched, thrown back till only the throat showed, rolled over the shoulder and straight into the next bite, in .66 s. For twenty-eight versions the film had been given more and more small life instead, and judges kept writing "nailed down" and "floats".
A big gesture that comes back several times exactly alike is that one animal's habit, not the kind's way of moving (this toss came three times in nine seconds): take it once, or find another animal.
Big moments are few by nature: one, perhaps two in ten seconds, and only if the state of your film has them.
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

## Numbers measured on people, free to use

When the act is a common one, somebody has measured it, and the average of a hundred people is a better judge than one clip. Search "public dataset", the act, "kinematics", and read the licence on the record itself. Known good: walking, whole body, 138 grown people, 21 to 86 years, one easy speed each (CC0, a table of 38 MB; Van Criekinge and others, Scientific Data 2023: the averages in travel.md come from it);
running legs at 2.5, 3.5 and 4.5 m/s, 28 runners (small text tables); running, whole body, fifty runners at several speeds and slopes (CC BY 4.0, 560 MB). For what lies under the skin there are open skeletons with every muscle as its own named mesh (14 MB, CC BY-SA 4.0: name the makers, and a changed model that is passed on keeps that licence).
**Compare whole curves, not one number.** A walker can pass on steps a minute, bounce and stride and still walk crouched: only the knee's curve laid over people's shows it. Where tuning the numbers you have runs into the ends of their ranges, the structure is wrong, not the numbers: ask what decides what (does the leg carry the hips, or do the hips drag the leg?) and build that.
They are for comparing and for learning the order and the ranges, not for playing back. Fetching any of them needs the person's yes, with name, place and size.
