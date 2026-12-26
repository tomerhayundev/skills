# Moves that show a product

A good still first (`cam.hero`), then one move. One idea per shot.

| Move | Says | Call | Length |
| --- | --- | --- | --- |
| Push in | look at this | `push_in(amount=.30)` | 3-4 s |
| Arc | it has form | `arc(degrees=38, rise=.25)` | 3-4 s |
| Slide | it lives here | `slide(amount=.9)`, something close to the lens | 3-5 s |
| Crane | the plan, then the presence | `crane(el0=66, el1=7)` | 3-4 s |
| Skim | how it is made | `skim(p0, p1)` with points from `light.pick` | 2-3 s |
| Rack focus | and also this | `rack(near, far)` | .8 s inside a held shot |
| Travelling light | the line of its body | `sweep_light(strip, cam=c)`, camera nearly still | 2-3 s |

**Switch it on.** A device's best event is its own work, seen close and slow. First shot: the lamps come on one by one
(`parts.light_up`), then the motor (`parts.buzz`, motion blur on). Cut to a macro of the working end and let something
meet it: a drop lands and flies off (`reveal.spray(at, out, f, slow=8)`), `reveal.steam`, a page of light. Backlight the water.

- **Read `cam.audit(...)` before every render.** `cut`: leaves the frame. `through`: the lens passes through something. `pace`: percent of the frame a second; 0 is a locked shot, 2-9 is a hand-held move, over 12 is rushed.
  `past_set`: you can see where the set ends (a 38 degree arc needs a far wider sweep than the still did).
  `turned` and `moved`: under 12 degrees and .06 of the frame nothing happens; make it bigger.
- A round, plain product shows nothing in an arc. Move the light, or choose the slide.
- A travelling light only reads when it is the main light: turn the others down to a tenth first. Pass `cam=`: the
  sweep then centres on the angle that mirrors into the lens. Without it a flat face flashes once and goes dark.
- Glossy floor in a wide or moving frame: `light.unmirror([floor])`, or the lamps show as white panels at the edges.
- Skim: aim at what must be sharp (the dial, not the crystal over it) and close to f/13-16. At that distance f/5.6 is
  a hair thick.
- Easing: `smooth` between two rests, `settle` for arrivals, `drift` when the shot is cut at both ends. Never linear.
- Shutter .5 (`render.motion_blur_shutter`) on moving shots. On a turntable go to .2-.3 or none: the label and the
  material must stay readable while they turn.

Opening on a detail and backing away, a light that arrives, a lid that opens: those are reveals, see
[reveal](reveal.md) before keying anything by hand. Outdoors also call `nature.wind(1)`: with only the camera moving,
grass looks frozen.
