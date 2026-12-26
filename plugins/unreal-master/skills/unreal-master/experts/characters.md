# Characters and animation

Decides whether someone is in there. People read other bodies all day, so this is the hardest field to fake.

## What makes a body real

- **Feet hold the ground.** While a foot is down it does not move. This one fault ruins everything above it.
- **The hips carry the weight.** They shift over the standing leg, rise and fall, and lead every change of direction.
- **Parts arrive at different times.** Hips, chest, shoulder, hand. Head often leads, because it looks first.
- **What is worn has its own weight.** A pack, a coat and a tool follow late.
- **Stopping is an action.** Two shorter steps, a settle, a breath. Standing is never frozen.
- **They notice.** A look toward a sound, a hand to a branch. One small reaction buys more belief than a better face.

## What gives a fake away

Skating feet. Arms like pendulums. Everyone in step. A straight line across rough ground. Hands that pass through things. A
stare. Turning on the spot like a statue on a plate. A stop from one frame to the next.

## Order of work

1. Who, how old, how tired, carrying what, going where. It changes the walk.
2. Take recorded movement from a licensed library before animating by hand. A person in a recording already has weight.
3. Fit the speed over the ground to the recording. An unhurried walk takes about one second for two steps.
4. Grey body, real ground, real camera. Fix the feet first.
5. Joins between movements: start, stop, turn, slope, step up.
6. Then the look: clothes, hair, face, and only as near as the camera comes.
7. Life: breathing, glances, a shift of weight.

## In Unreal

- Start walkers from the Game Animation Sample. It holds recorded movement and the system that chooses the right piece, and is
  meant to be moved into other projects. The person adds it from Fab with their account. `[untested: official]`
- That sample's figure walks at 1.65 m/s, runs at 3.75 and sprints at 5.85, and cannot climb a plain 4 m block. Measure again
  in your project before setting any distance. `[untested: reported, 5.9 preview]`
- **A walk seen through the eyes needs no download.** The First Person template lies inside the engine's folder. Its `Content`, plus the shared
  `Characters`, `Input` and `LevelPrototyping` packs beside it, can be copied into any project. It moves at 6 m/s, a sprint; about 2.3 m/s with slower
  starting and stopping feels like a brisk walk. Indoors use about 1.2. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- Grown trees do not stop a body. Put an unseen cylinder at each trunk, as instances from the same plan file. Then walk into one by script:
  the body stopped at the bark, and its feet stayed within 5 cm of the ground. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- To give movement to another body, use automatic retargeting. It warns when it does not recognise a skeleton: read the
  warning, then look at hands and feet. `[untested: official]`
- To measure skating: in play, record the lowest foot's position each frame while it is down. It should stay within a
  centimetre or two. `[untested: ours]`
- Blends between movements of 0.06 to 0.3 s worked for others. Longer looks lazy, shorter snaps. `[untested: reported, 5.9]`
- Python works in the editor only, so behaviour in the finished game must live in Blueprints or C++. `[untested: official]`

## Smaller fields

- **Hands at work** (repairing, cooking, writing, a machine's arm): fix the points where the hand holds the thing and let the arm follow them, with
  Unreal's inverse kinematics or in the Blender animation. The eyes arrive before the hand. The thing moves only while it is held. Judge the contact
  enlarged, frame by frame. `[untested: ours]`
- **Animals:** study the species' own order of footfalls, which changes with speed. Ears and tail talk. Prey looks up often.
- **Faces:** eyes first. They move in jumps, then rest. A quiet face beats a busy one.
- **Crowds:** vary height, speed, timing and purpose. People avoid each other early, not at the last step.
- **Creatures:** borrow weight and gait from the nearest real animal of that size.
- **First person:** hands, breath and footstep sound carry the body the player cannot see.

Never make a likeness of a real person without their clear consent.

## Checks that can fail

- [ ] Foot slide measured on flat ground, a slope and a turn.
- [ ] A silhouette film of the walk: a stranger can tell age, mood and load.
- [ ] Start, stop and turn ten times from random moments: no snap.
- [ ] Look from the front, side and behind. Clothes and pack do not cut into the body.
- [ ] Standing for ten seconds is alive and does not loop visibly.
