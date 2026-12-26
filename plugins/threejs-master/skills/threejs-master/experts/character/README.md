# Character: anybody alive, or acting as if

People, animals, creatures, mascots, and any part of them: a hand that holds a product is a character too. Every one is built somehow, drives itself somehow, and shows where its attention is; eyes, joints and weight only if this being has them. Study yours, settle the style (`../style.md`), then tune.

| The ask shows | Read |
|---|---|
| a whole body, clothes | `anatomy.md` |
| a face larger than a thumbnail | `face.md` and `eyes.md` |
| a mouth that opens: speech, effort, a shout, a bite | `mouth.md` |
| hair, fur, a beard, feathers | `hair.md` |
| a hand, a paw, anything that grips | `hands.md` |
| **anything that moves**, animals, crowds: read this one first | `acting.md` |

**Where bodies come from.** A finished rigged GLB is best for realistic people. Built in code works for drawn, toy and simple figures. Code does not give a realistic human face: say so, and ask for a file. **A drawn one from code has a ceiling too.** Ours was painted on a closed head and stood at 4 to 5 of 10. Cut open, with real teeth, real lids and raised lines (`face.md`), blind judges put it at 6 to 6.5 for the face, 6 for the mouth and 5.5 for the hands against 5.5, 4 and 4.5 for the old one; judges who saw it alone stayed at 4 to 6, and the side view is the weakest: 5 to 5.5, an open mouth from the side 4.5. That is above a demo and below studio work. It carries a character seen at half the picture's height or smaller. When a face is the hero and fills the picture, look for a modelled, rigged file, or tell the person the difference before you begin. A file is no promise either: a free one we fitted won at rest and lost in the shout. How to choose, fit and judge one: `../assets.md`, "A finished person or creature from a file". Never a known character's design.

## The order: from the inside out
A stage begins when the one before it has passed. A fault is mended in the stage it belongs to: a hand that looks wrong is often an arm that is too short for its target, and no new fingers will help.

| | Stage | Passed when |
|---|---|---|
| 1 | **Study**: references, how it is built, how it drives itself | you can say what leads each move |
| 2 | **Rig**: bones at true size, **the head included**: jaw, eyes, lids, brows, lips. Each joint with its range, and handles to hold it by: place of hand and foot, direction of the look, open, blink, smile, grip | every joint and every handle was seen at both ends, and the tests of the rig pass |
| 3 | **Movement on the bare rig**: the whole act, body and face, drawn as bones only | `audit()` says PASS, and a stranger finds the strip alive |
| 4 | **Mass**: grey volumes on the bones | the silhouette is that being, in every pose |
| 5 | **Cover and followers**: skin, face, hair, hands, clothes; cloth and hair follow | the gate below |
| 6 | **Look**: light, line, effects, place | the scene as a whole is judged |

- **On bare bones nothing hides.** A stiff back, glued hips, a sliding foot, a wrist bent past its end are plain to see there, and hours of work to find under cloth. We dressed a figure first once: under it 15 faults were waiting, among them frozen holds for a third of the act.
- **The head is part of the rig, not a picture added later.** `Face` with `rig.join(face)`: one figure, one solve. The drawing or the skin then goes where the marks are, so jaw, look and brow move with the act and mix from one mood to the next, instead of being swapped like stickers.
- **What is not handed to the check cannot fail.** Give `audit()` every part: hands, feet, chin, eyes.
- PASS is needed (with the holds you meant declared, `acting.md`), not enough. Ours passed every check, and a blind critic still gave it 4 of 10, the same as the version with 15 faults. Two rounds later new critics chose the new one, but only by 5 to 4: it flows better, and the old throw still had the stronger arms. The check finds what is broken; it does not find what is weak. Compare two versions of a movement side by side, order by coin, and let somebody else choose. Never lose what the older one did better.
- A small job goes through the same stages, only faster. One who sits still still has a look, a breath and a weight.

- **Only a head, a hand or a bust is asked for**: the same stages for what there is. Rig: the head's handles at both ends, each grip at both ends. Movement: the few moves it makes (look, blink, laugh, wave), seen bare. `audit()` needs a body and is left out; `faults()` and the gate stay. The arm of a waving hand still starts at a shoulder and has an elbow: a loose tube from under the picture reads as a puppet.

An explosion never saves a face.

## The gate: no character is shown before this sheet
For every figure that is seen larger than a thumbnail, and for the parts it has and shows: a helmet needs no mouth, a fish no hands. A far figure in a crowd is judged by silhouette and walk. The angles below are for a solid figure; a flat cut-out or a drawing with a fixed view is shown from every side a visitor can really have.

The maker of a face sees what they meant. A visitor sees what is there. One figure of ours went out with a black blot for a nose, because it had only been looked at from across the field. So this is a step, not advice:

0. **The rig first**: the strip of the bare rig from two sides with `audit()` at PASS, and the head's handles at their ends. `../../examples/fighter/rig.html` shows both.
1. **`faults()` is empty** for every row of handles in use, with the neck handed in. **Then the sheet.** On a plain ground, large: the head from the side first, then front, 35 degrees and back, in every expression used; both hands in every grip from four sides; the whole body in every pose from three sides. `sheet()` in the kit makes this page: give it one function for each mood, grip or pose. `../../examples/fighter/head.html` shows it in use.
2. **Measure it** against the table in `face.md`, and beside two or three good works of the same style, same size, same angle.
3. **In the scene too**, enlarged: `look.mjs --at <second> --part x0,y0,x1,y1`. Light, wind and lens of the scene break what was good on the plain ground. At desk and phone width.
4. **A cold critic** gets only the pictures, scores face, eyes, nose and mouth, hair, hands, body and shade **separately**, and says where in which picture. An average hides a bad face.
5. Under 7 on the face or the hands means back to work on that part, before anything else in the scene. Scores from one judge to the next swing by a point or two, so also show the last version and the new one as a blind pair, order by coin: that says surely whether it got better, and what the old one did better. **Take the part with the lowest score and study that part only**: six or more photographs of exactly that angle and state, with shares of the head measured off them, then good drawings of the same to see what an artist changes. Then one large change to that part, not five small ones to five parts. **When two rounds of mending numbers move nothing, change the way it is built.** For us the paint on the skin was the ceiling, not the drawing. **What the critic says about the face outranks every other fault on the list.**
6. Show the person asking a close picture of the face, not only a wide one. If it is still under the bar, say so first.

Your own score does not count here. Ours ran about three points too high.
