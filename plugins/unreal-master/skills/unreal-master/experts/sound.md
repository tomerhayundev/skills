# Sound

Decides whether it would be believed with closed eyes. A plain world with true sound beats a beautiful silent one.

**Not studied yet:** Unreal's own pages on MetaSounds and on mixing.

## What makes sound real

- **The place is heard first.** Air, far water, a bird, a road. It never stops, and it changes when you enter somewhere.
- **Everything seen to touch is heard to touch,** on the frame it touches, with the sound of both materials.
- **No sound repeats exactly.** Several recordings of each step, with small changes of height and strength.
- **Distance takes the high tones first,** then the loudness. Forests are soft, rooms answer back.
- **Silence is a tool.** The moment before the view opens is quiet.

## Order of work

1. Write what is heard in each place and at each event. Mark which three matter.
2. The bed of the place, as two or three layers with different lengths.
3. Contacts: steps by surface, tyres by surface, cloth, doors.
4. Machines: the engine follows its load, not only its speed. Climbing is louder than rolling at the same speed.
5. Music last, and only when the scene is weaker without it. It stays under the place.
6. Balance everything in the finished file.

## In Unreal

- Bring sounds in with the editor's own sound import tool; wav, flac, ogg and mp3 are accepted. `[untested: reported, 5.9]`
- Tie steps to the distance covered, not to time. They then stay with the feet at any speed. `[untested: reported, 5.9 on a Mac]`
- Load the short sounds when the level starts, or each one's first play comes late. `[untested: reported, 5.9 on a Mac]`
- The editor is silent when another window is in front. Silence in a check may be only that. `[untested: reported, 5.9 on a Mac]`
- Record the game's own output to a file and measure it. `[untested: reported, 5.9 on a Mac]`

Use sounds you may use: recorded for the project, or with a licence kept beside the file.

## Checks that can fail

- [ ] With the picture off, a stranger names the place and what happens.
- [ ] Ten contacts checked against the picture: within about two frames.
- [ ] Loudness measured; no clipped peaks.
- [ ] Two minutes of the bed with no loop noticed.
- [ ] Say whether anyone listened by ear. A measurement is not listening.
