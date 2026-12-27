# Editing: rhythm, cuts, sound, grade

## Rhythm

`secs = cam.beats(116, [2, .5, .5, .5, .5, 1, 1, 4])` gives shot lengths that sit on the music; put them in `cut_list`. Without music, pick a
tempo anyway: 90 calm, 116 lively, 128 hard.

| Film | Mood | Shot lengths, seconds |
| --- | --- | --- |
| 6 s | punchy | .5 .5 .5 .75 1.0, hero 2.0 |
| 10 s | launch | 1.5 1.0 1.0 .5 2.0, hero 4.0 |
| 12 s | one long event | 1.4 1.6, the event 4.4, 1.4, hero 2.6 |
| 15 s | calm | 2.5 2.5 2.5 3.0, hero 4.5 |
| 15 s | energetic | 2.0, 1.5 1.5 1.0 1.0 .75 .75, a burst of four .5, hero 4.5 |

Starting numbers, not laws. Avoid three equal lengths in a row, except in a deliberate burst or a range where every product gets the same share. A shot under .4 s carries one shape and nothing to read.

## Cuts that carry

- **On movement**: cut when the action is a third to a half done, start the next shot two frames earlier in it.
- **On position**: the object keeps its place, size and turn; only its colour or material changes. Let it turn on through the cut.
- **On shape**: a round thing for a round thing, centres within 3% of the frame, heights within 8%.
- **Through the dark**: something passes the lens for two frames, or every lamp dips for four; the next shot starts behind it.
- **Speed**: give a shot `ramp`: a function that bends t. `lambda t: t + .115*sin(2*pi*t)` holds its breath in the middle. Bend the
  whole shot (camera, object, light), never one of them.

## Lens as punctuation, once a film

- `cam.dolly_zoom(t, dist, 35, 100)`: the subject stays, the room swells. It needs things at 3 to 10 times the distance.
- `cam.snap(t)`: arrives, goes a little too far, settles. Toys, food, fashion; never jewellery.
- `cam.glass(c, squeeze=2, blades=8)`: oval blur of a wide-screen lens, when small lamps stand far behind.
- `cam.focus_plane(c, point, normal)`: focus lies on the table top, front to back, at an open stop; or cuts a street into a miniature. Stills only for now: it was proven
  on the processor (`scene.cycles.device = 'CPU'`); on a graphics card its first frame did not finish in minutes.

## Sound

`encode.py frames --music bed.wav --cues cues.json`: cues are `[{"file", "frame", "gain", "lead"}]`. The hit goes on the cut frame; a
material's own sound (a click, a pour) starts 8 frames before its picture (`lead`). The mix is levelled to -16 LUFS. Use sound the client owns or a
licensed library, and write it in `note.json`.
**What is seen to touch is heard, on that frame, as loud as it was hard.** `move.heard({"foot": soles, "cup": base}, fps, eye=camera)` reads the blows out of the movement itself and gives the cues; after a change in the movement ask it again,
never move a sound by hand. Equal blows get different takes, far ones come later. A place has its own bed under it (air, leaves, a room), or every sound stands in a hole.

## Grade

`finish.clip(folder)` once for the whole film. Then at most one step per act, changed only at a cut: `ev`, `cool`, `warm` of .02-.05.
`halation=.1` puts the red rim of film round lamps against dark; 0 on white grounds.

## When the act and its target do not fit in one large frame

A throw and the bin, a kick and the goal: a frame wide enough for both makes the actor small, and the force is lost. Before going wide try, in this order: stand on the target's side, so that it is near and low in the picture and the actor faces the lens behind it; start tight on the actor and let the camera go with the thing, a tenth of a second late, keeping part of the actor in the picture; cut at the release. Actor at half the height of the frame or more at the moment of force.
