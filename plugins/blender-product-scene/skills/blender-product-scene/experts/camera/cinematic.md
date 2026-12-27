# Cinematic: more than one shot

One idea said in a sentence, one place, one light that changes for a reason (a range, a journey or a montage
changes place on purpose: see the format). Cut between cameras inside that place (`cam.cut_list`), or make one take when the ask is calm, walks through a place, or says so. What reads as cinema is decisions, not effects: a reason for each shot, light from one side, depth in layers, and a
camera that weighs something.

1. **Shot list first**, one line each: size (wide, medium, close, macro), what is new in it, move, length, what the cut
   lands on. Wide to say where, close to say what, and never two neighbours of the same size and angle.
2. **One lens family.** 35 for the place, 85 for the product, 100 for macro. One stop for the whole film.
3. **The camera has a body.** `hand=1` in any move gives slow sway from a person holding still; 0 is a motion rig.
   Never mix the two inside one scene.
4. **Layers**: something near and soft, the subject, something far and soft. Moving sideways then makes depth by itself.
5. **An event in every shot**: a light comes on, a drop runs, a leaf falls, steam turns. A move alone is a screensaver.
6. **Same light across cuts.** The key stays on the same side of the world when the camera moves round.
7. **Board before render**: six frames of every shot in a row, small. Fix there.
8. Grade last and lightly: `finish.clip(folder)` gives every frame one look, measured on the hero.

A creature's or object's point of view: `lens=18-24`, eye 2-6 cm over the ground, `hand=1.5`, and the ground built
first ([nature](../environment/nature.md)).

## The ask decides the film

No opening, structure, backdrop, cut speed or ending in this file is a default. Take them from the ask, in this order: what the user
said or showed (a reference, a storyboard, a feeling), then what the film is for and who watches it, then what the thing does. Say in the
brief which opening and which ending you chose and why; if the reason would fit any product, choose again. Two asks for different things
should not come out as the same film with another object in it.

| If the ask is about | It may open on | It may move like |
| --- | --- | --- |
| calm, craft, a quiet object | a detail, a clean studio, a room in low light | few shots, slow or locked, long last shot |
| energy, sport, youth, a sale | the action already running | cuts on the beat, half-second details, one hold |
| mystery, a teaser | near black, an unreadable detail | light that finds the form, one reveal |
| joy, children, colour | the thing whole, on a strong bright colour, already doing something | snappy cuts, bounces that settle, nothing hidden |
| a before and an after | the before, plain enough that the after is a gift (a white screen, a grey room) | one change in the middle, then the after held |
| how it works, how it is made | the part that matters, or the raw material | locked, clear, one step per shot |
| a place, a trip, a home | the place itself, before any object | wide, layers in front, time of day passing |
| a story, a joke, an idea | the riddle | whatever the idea needs ([ideas](ideas.md)) |

The sections below solve named problems. Use one only when the film has that problem.

## From one still to a film

`shots = cam.coverage(c, objs, details=((.5, .8), (.6, .35)))` cuts four shots from a finished hero still: macro, low
medium from the other side, macro from above, hero. Name two details a buyer would touch or read (the hinge, the
stitch, the cap), not two random spots. Then put one event in (`parts.light_up`, `reveal.spray`, `reveal.steam`, `snow.fall`, `nature.wind`).

| Length | Shots | How the time goes |
| --- | --- | --- |
| 5-6 s | 2-3 | one detail, one hero; the hero gets half |
| 7-8 s | 4 | 1.6 / 1.6 / 1.3 / 3.0, what `coverage` does |
| 15 s | 5-7 | place, details, the product in use, often a hero nearly still for the last 3-4 s when a name goes there |

### Shot lists by kind of film

Worked examples, one per kind, not the only way to film it. Look at the light column last: dark is one choice, and a feed full of dark films
is a reason to go bright.

| Film | Shots, in order | Event | Light |
| --- | --- | --- | --- |
| Launch, tech | `pull_out` from an unreadable detail; `reveal_light`; `sweep_light` over the body; hero `push_in(.10)` | the lamps come on | near black, two rims, the last shot brightest; or one flat strong colour and a hard shadow |
| Hot drink, food | macro of the surface; slide past the rim, a prop near the lens; hero, camera almost still | `reveal.steam` | from behind and the side, dark wall |
| Cold drink | `skim` over the drops; rack from the glass to the label; hero | a drop runs, `reveal.spray` | sun behind the glass, a card behind the liquid |
| Craft, wood, leather | `skim` along the stitch or grain; low medium, `hand=.6`; hero | light moves over the surface | one low window |
| Moves by itself (toy, tool, wheels) | locked camera, it enters the frame; low three-quarter `push_in`; from above; hero, it brakes to rest | `parts.roll`, `parts.buzz` | low sun, long shadows on the floor |
| Outdoors | wide with the product small; low through the grass; hero | `nature.wind`, `snow.fall` | sun 15-25 degrees, side or behind |
| Fashion, energy | `snap_ramp`; two half-second details; hero | the speed itself | hard, one source: deep black, a saturated colour, or full sun on concrete |

- **Cut on movement.** Both sides of a cut travel the same way on screen; a cut from still to still feels like slides.
- **Leave before it is over.** Cut away while the thing still happens: while it still pours, falls, turns, closes. A shot that waits for the last drop and then for the stillness after it makes the film stop, at every cut anew. The same at the other end: come in when it is already going. So write beside every shot when its action begins and ends, and put both cuts inside; if a shot needs more time to be read, slow the action down or begin it earlier, do not add rest at the end. Only the film's last picture may come to rest, and an ending that is the point (it clicks shut, it lands) may be seen, for a few frames, no more. `python scripts/dead_ends.py draft.mp4` measures it on the draft: where the action runs in every shot, and which shot still stands there after it. Run it before the long render.
- **The pace goes on over the cut.** What the eye rides on is how fast the picture changes, whatever changes it: the thing, the light, the camera. A quick sweep that is cut to a nearly still shot is a jolt even when both
  shots are good, and trimming the tail does not mend it. Begin the first shot in the middle of its movement and run it slower, at the second one's pace, or let one movement (a light, a turn, a fall) run on through both.
  Slow into fast is a start and can be wanted; fast into slow needs a reason (a blow, a stop, silence). `scripts/dead_ends.py` measures both sides of every cut.
- **Change the angle and the distance together**: 35 degrees and 1.5 times the size, or 60 degrees. A cut to a near-same camera looks
  chopped, not chosen; one long move with no cut and no event is dull. Measure every cut before rendering.
- **When a film goes from a studio to a real place** (one structure among many, not the usual one): change the set while only the product fills the frame.
- **After a run of details, end wide enough to see all of it, and hold it.** A film that showed the whole thing all along can end on the event, the joke or a detail.
- **Look at the last frame before each cut and the first after it**, side by side. The background must not flip from
  light to dark, and the set must still be there from the new side: `audit` every shot (`past_set`).
- New angles see new things: a light card in a mirror or a glossy lid, a prop now in front of the product. Set
  `side=-1` to come from the other side, and take the card out or hide it (`light.unmirror`). In the macros `audit`
  always reports `cut`; that is what a macro is.
- The product may start each shot in a new place, but tell the cut: `bm.cuts(shots, end, movers=[car])`. Otherwise
  motion blur draws it twice on the first frame of the shot. Look at that frame.
- Meter once, on the hero. One exposure and one `finish.look` for the whole film.

## Leaving the product for its place, without the computed look

For a film that has both a close look at a product and the place it lives in. A film that stays in one place, or never shows one, skips this.

A pull-out reads as computer-made when distance, orbit, height and aim all ride one symmetric ease that starts and stops dead,
and when the distance grows in equal metres (it rushes out of the close-up, then crawls). A person pushing a dolly does none of
that. Use `cam.leave(t, at0, at1, aim0, aim1)`: already rolling at the cut, distance in equal shares of itself, the orbit a
little behind the pull, the tilt later still, a long run-out that is still creeping on the last frame. With it `hand=0.35` on
the shot, an orbit under 20 degrees, and for a pull-out of a few seconds an end distance no more than about 1.6 times the start (3.4 times in three seconds was rejected).
Judge a move only at its real frame rate: `mode="motion"`. A draft of every second frame plays at half rate and adds a judder of its own.

**One far camera, straight away.** In a calm film this did better than any easing: cut from the close shot directly to one camera at its final distance,
from another side, moving gently when it is cut in (`cam.leave(..., **cam.PASS)`). A near camera in between read
as a jump that never settles. When the ask is one unbroken take, use `cam.leave` instead. In a calm film give each camera about 2.2 seconds
or more, about 3 for the last; cuts of 0.5 to 1.5 seconds were too fast there, and are right in a film that is fast on purpose.

**When a film goes from a studio (white, black or coloured) to a real place, without a jump.** The step in colour and shadow must not land on the cut. Let the light
change inside a close shot where the product fills the frame and no background shows: render that shot twice with the same camera and
frames, once in studio light and once in the place's light, and turn one into the other in 0.7 to 1.1 seconds with
`scripts/light_turn.py` (it blends in linear light and travels across the picture like a cloud leaving the sun). Then cut to the far
camera, already in that light. Tie the change to an event when there is one (a wick catching). Match the white of the close shot to
the shot before it, and check that no light of the place leaks into the studio pass.

**In a realistic film with no hands, a thing that acts is already acting.** (Parts that fly in on purpose, an assembly, a stylised or playful film, or a hand in the picture are another matter.) A bottle that pours, drips or sprinkles is in place on the first frame of its shot and does not
move; only the liquid does, one drop has already landed, and the cut takes the bottle away. Objects that fly in and out of the frame
with nobody holding them look fake. If the hand is not shown, neither is the arrival. The same goes for what starts a thing: a flame does not catch by itself, so a burning match
is already waiting beside the wick at the cut, the wick takes from it, and the cut to the far camera takes the match away. A pour is cut
while it still pours: its cut-off end looks like a cylinder. Clear liquids need help to be seen on white: hold the bottle nearly upright
so its rim does not hide the drop, a low camera, a third of real speed, and only a hint of colour.

**Looking straight down, nothing may turn by accident.** (A slow turn from above on purpose is fine: make it big and one way.) Close to vertical, a few millimetres of handheld sway swing the whole picture round its
middle, right and left: viewers see it at once and call it strange. The kit moves camera and aim together above 60 degrees; in your own
moves keep the azimuth the same from start to end, and let the shot only rise or sink.

## The numbers of a camera held by people

Measured on nine camera-made product films (111 shots, 16:9), most of them calm. Targets for a film that should feel filmed by a person;
a fast, stylised, animated or impossible-camera film has its own numbers, and a user's reference beats this table:

| What | Real films | Do this |
|---|---|---|
| Locked shots | 37% of the shots and of the time; calm tableware 6 of 8 | Lock one shot in three (`e = .5` in its move). The event or the light carries it. A growth, a rise or a timelapse is always locked. |
| Speed of a move | median 4.5% of the frame width a second, middle half 2.5 to 8.3 | Half the size change plus the aim's shift, per second: 2 to 9. Over 12 is a rush. At most x1.25 in size inside one shot. |
| Start and stop | 86% of the moving shots are already moving at the cut in and still moving at the cut out | `drift` for every shot cut at both ends. `smooth` and `settle` only for a last shot that must come to rest. |
| Shot length | mean 2.3 s, median 1.7 s; the last real shot is the longest or close to it | 8 to 15 s: first about 2.5 to 3 s, middle 2.2 to 2.5, last 2.8 to 4. |
| A person standing with a camera | 0.13 to 0.35 degrees of sway, nearly all below 0.5 Hz | `hand=1` is about 0.12 degrees, `.35` cannot be seen (a tripod with a little life). A held look starts at 1.3. |

**One thing goes from here to there** (a throw, a pour, a pass): when the event is where it lands, frame the start and the goal together from the first frame of the shot and leave the camera still. A pan along with it pulls the eye off the act; in the case that taught this the viewer rejected it. Follow it only when the way itself is the show (a long flight, a chase), or when the user asks.

**Leave a detail by cutting, not by travelling.** A big change of size belongs to the cut; inside a shot the camera hardly moves.
At table scale the travel is tiny: about 7 mm for a macro shot of 2.5 s and 45 mm for a dish of 24 cm.
`cut_list` carries the move on past both ends of a shot, so the first and the last frame have their full motion blur. It numbers the shots 1000,
2000, ...: whatever moves by itself is keyed through `cam.play(rows, act)`, where `act(frame, second)` sets it at the film's running second.
