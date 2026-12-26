# Cinematics and camera

Decides where we stand, what we see first and when it changes. It serves a film, and it also serves every game: the follow
camera is most of what a player feels.

## What makes a camera real

- **Someone holds it, or something carries it.** A person, a car, a crane, a drone. Choose one; it has weight and limits.
- **It has a reason to move.** It follows, reveals, or discovers. When the reason ends, it rests.
- **Near things pass the lens.** They sell movement far better than speed.
- **A lens with a size.** People and places look natural between about 28 and 50 mm. Longer lenses press the distance together. A visitor walking inside a room needs a
  wider view; that is a screen, not a film.
- **It is a little late.** The subject moves, then the camera answers.

## What gives a fake away

A path at one constant speed. Flying through leaves. A slow circle around a thing where nothing happens. Everything sharp
from nose to horizon. A cut to almost the same view. Shake added for no reason.

## Order of work

1. What happens in the shot, in one sentence with a verb. No event, no shot.
2. Match the reference, when there is one: camera height, tilt and lens, found by laying one picture over the other.
3. Grey blocks and the true movement, at the true length. Play it at full speed, with the sound off.
4. Look at twelve frames spread over the shot. Each has one clear subject.
5. Cuts: a new shot changes both the angle and the distance, clearly, and keeps the direction of travel.
6. Then light for this camera, focus, and exposure.
7. A rough film of all of it. Only when it holds, the full render.

With nothing said about the format: 1920 x 1080, 24 frames a second, 15 to 30 seconds, with sound; 1080 x 1920 when it is for a
phone. Say it in the brief.

## In Unreal

- Films are built in Sequencer: a Level Sequence holds the objects, their tracks and keys. All of it can be made and read from
  Python. `[untested: official]`
- To film a drive or a walk with true weight, play it once and record it with Take Recorder (a plugin, then a restart). It writes
  the movement into Sequencer, where the camera is made afterwards. `[untested: official]`
- Render through Movie Render Graph, the newer replacement for Movie Render Queue. The queue, jobs, graph settings and the start of a render
  can be scripted. The engine ships example scripts inside its Movie Render Pipeline plugin: read them in the installed
  version before writing your own. `[untested: official]`
- The older Movie Render Queue also works from Python with no window: a camera with keys on its position, a cut track over the whole length, one
  job, start. 168 frames at 1920 x 1080 with 8 samples in time took 1.5 to 4 minutes. Start the render as the last act of the script, and watch for
  the last picture file with short calls. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **Judge the look on a frame of the film, not on a screenshot of the editor.** Thin things (needles, twigs, litter) fall apart into specks in a
  single sample and become themselves with eight. Two critics marked down "confetti" that the film did not have. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **Moving leaves smeared into brush strokes** with the engine's own smoothing. For the film switch that smoothing off and take 32 samples in time (16 still
  left grain in shadows and far crowns). Throw away the first few frames; the light had not settled in them. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **Leaves that shimmer instead of swaying have more than one cause. Part them before touching the wind.** The person saw it at once; our still pictures and
  a critic had passed the film. A camera that stands still, filmed with the wind on and then off, showed three:
  1. *Grain.* With no wind at all a fifth of the picture still jumped at random: soft sun shadows and far crowns, drawn anew in each frame. More rays for the
     shadow did nothing. 32 samples a frame instead of 8 brought it from 20% to 3%.
  2. *A false blur.* The engine's blur pass (`r.MotionBlurQuality`) painted streaks over some branches and not their neighbours, in other places each frame.
     With many samples in time the true blur is already there: set the pass to 0.
  3. *The wind itself,* a fast tremble in each needle. See [effects](effects.md).
  Measure with [flicker.py](../scripts/flicker.py): it tells random change from movement and shows where it sits. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- Test with 6 frames on a short piece of the path at the true speed. Six frames over the whole path are only blur. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- Render a sequence of pictures, then join them with ffmpeg. A crash then costs one frame, not the film. `[untested: ours]`
- Filming real play: make each frame advance the game by exactly 1/30 s and save every frame. Slow computers then still give
  smooth film. `[untested: reported, 5.9 on a Mac]`
- Look for loading messages and warnings drawn into the first frames. `[untested: reported, 5.9 on a Mac]`
- A cropped picture of the editor's window is not the film's frame. Judge a real 16:9 (or 9:16) frame.
  `[untested: reported, 5.9 on a Mac]`
- Motion blur is right in a moving film and wrong in a still taken for checking. `[untested: reported, 5.9 on a Mac]`

## Smaller fields

- **Follow behind a walker:** near shoulder height, 2 to 4 m back, softly late, never through a wall or trunk.
- **Follow behind a vehicle:** further with speed, looking to where the road goes. It takes the slow movement of the body and
  leaves out the small bumps.
- **Reveal:** begin closed and dark, let one edge show the light, then open. Hold afterwards: people need time to look.
- **Drone:** starts and stops slowly, tilts into its movement, cannot pass through branches.
- **Talking people:** eye level, and stay on one side of the line between them.
- **Vertical video:** the subject takes the middle third; depth replaces width.

## Checks that can fail

- [ ] Twelve frames on one sheet: a stranger tells the story from them.
- [ ] Camera height and speed over time, drawn as a line: no corner, no flat constant unless a machine carries it.
- [ ] Nothing passes through the lens.
- [ ] At each cut, both angle and distance changed.
- [ ] The final file watched from start to end, at full size, with sound.
