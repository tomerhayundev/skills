# Checking your own work

The user should never be the one who finds the fault. You decide what a good result measures BEFORE you build, you measure every version, and you look for what is wrong before you look for what is nice. This holds for any job: a still, a room, a character, a machine, a film.

## Before building: how would I know that it is bad?

1. **Name five to eight ways this job goes wrong**, the ones a viewer would see first. Take them from footage or photos of the real thing, from the brief, from what the user has complained about before, and from the table in [critique](critique.md).
2. **Give each one a check**: a number where there is one, else a picture to look at (from where, how close, what must be seen in it).
3. **Give each number its right value, and say where that came from**: tracked footage, a photo, a drawing, anatomy, the user's words. A limit you made up is marked as a guess and never outweighs an eye.
4. **Break it on purpose.** A check counts only after it failed on something broken: a hand bent too far, a floating leg, a doubled tile. One that passes the broken one says nothing.

`kit/ledger.py` keeps this: `want` (value and source), `planted` (it can fail), `add` (one version, all measures).

| Job | Checks that found real faults |
|---|---|
| Movement | how many times each part changes direction in the time of the film, counted beside the real one in the same state (`move.minds`); speed of head, trunk, hands against the tracked real one; share of time a part stands still; how far a contact slides; true bend of each joint; limb through limb; how far the TRUNK travels, not only the hand |
| Character | proportions against the photo, part by part; face and hands enlarged to fill the picture; mouth open as well as shut |
| Anything with layers (hair on a head, cloth on a body, a lid, a housing, a label) | every part once alone and once with its cover off (`grey.apart`; in the finished scene hide the cover and render): holes, gaps and loose pieces sit there and come out when something moves |
| Product | outline laid over the photo or drawing; clipped share on the product; true size against something known |
| Room, place | what holds each thing up; the same knot, brick or leaf twice; one crop from the lens next to a photo at the same scale |
| Film | how long nothing changes; angle and distance across each cut; speed across each cut; the last frame of each shot |

## Each round

1. Change one thing, or one group with one purpose. Write down what you expect it to do.
2. **Measure ALL of it again**, next to the version before and the best so far. A repair often harms something else: a smoother arm cost a body two thirds of its turn, and only the full table shows it. Worse than before in another line: mend that too, or go back.
   Is the change in the look or in the movement? Keep the movement stored: draw the SAME stored frames with the old and the new look, there every difference is the look. Then compare the movements in grey. With chance in it (cloth, water, hair) run one version
   twice first: the difference between those two is noise, and a difference no larger than that says nothing.
3. **Look**, in this order: the whole at the size it will be seen; the worst part enlarged; another side; every frame of the quickest second. Write down the three worst faults with their place ("5.2 s, left wrist"). If you find none, you have not looked closely enough.
4. **Check the check.** Does the preview show what the film will show? In one test nobody could follow the story because the grey picture left out the thing in the hand.

5. **Put the real one beside it, not only your last version.** Rounds of new against old climb a hill, and it can be the wrong hill: each step a little better, all of them far from life. Before the first round, after every third, and before anything is sent: yours and the real clip, same length, same size, side by side, and the question "what does mine do that the real one never does?"
   Extra things are harder to see than missing ones, because they look like work.

## Views you do not work on

Choose two or three views, a light and an exposure before the first round, write them down, and do not look at them while you repair. Render them only at the gate. What is tuned against one camera gets good for that camera: the side away from it stays as it was, and nobody notices until
the film turns. A fault there means the shape is wrong, not the view.
**Take the look away to judge the shape**: grey for volumes, `bm.normal_pass` for dents and kinks that a gloss or a pattern hides.

## Strangers

- After your own table is clean, not instead of it. **Two** fresh judges who do not see each other, given the two versions in opposite order under random letters, never told which is new. One judge is a coin: single judges twice gave opposite answers on nearly the same pair.
- They have to say where, what and how to repair. A mark alone teaches nothing, and your own mark runs high.
- What both name is the next job. What one names, look at yourself.
- **The judge can only judge what the picture shows.** Before a pair goes out, open the judge's own picture and point at each thing you changed. A jaw that worked all through a pause was scored "frozen" by four judges, because the sheets showed the head forty pixels high. Frame tight on the subject, large enough for the smallest part that should move; when a judge writes "cannot tell at this size", the test is broken, not the work.
- **Two lost pairs in a row: go back to the winner.** Do not go on mending the loser. Take the version that keeps winning, list what the judges praise in it, and carry over only the repairs that were praised by themselves. In one job six improved versions lost one after the other to an old one; the first that was built on the old one drew, the next won.
- **A quick beat needs every frame.** Sheets at 12 pictures a second show a jaw that works three times a second as four odd pictures. Give such a part its own strip at the full rate.
- **Draw what carries the act, even in grey.** Before a movement test is judged, check that the picture shows where it looks (dark irises), an open mouth (dark inside), every small thing that is held or picked, and the place where a thrown or poured thing arrives. Four faults named in every round ("no bite", "dead eyes", "nothing picked", "never lands") were in the drawing, not in the movement. If the same complaint comes back after three real repairs, suspect the picture first.
- **Numbers better, judges not?** Then you measured the wrong thing. Ask what the preferred one does more of, measure that in both, and add it to the table.

## When the user finds what you missed

This is the most valuable moment of the job. Do not just mend it:

1. Write the check that would have caught it.
2. Run it on the version they saw. It has to FAIL there; if it passes, it is the wrong check.
3. Mend, and run it again.
4. Look for the same fault everywhere else in the job, not only where they pointed.
5. Keep the check in the table for the rest of the job, and tell them in one line that it is now checked every time.

## The gate

Nothing goes to the user as finished while a line fails, a measure was skipped, or you yourself see a fault you have not named. Work in progress may be shown when it helps them steer: say that it is not finished and name its worst fault first. Never ask the user to decide what a check or a second look could decide.
