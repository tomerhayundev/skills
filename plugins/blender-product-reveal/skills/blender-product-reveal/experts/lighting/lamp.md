# When the lamp is the product

It is the thing for sale and the light of the picture at once. Show it as an object (its form, its material, unlit or barely lit) and as a light
(what it does to a room). A film has time for both; the moment between them is the event.

- **Two exposures.** Meter the body of the lamp with the room's own light, then bring the bulb up to where the shade glows and still has its
  texture. The bulb you see and the light it gives are two things: a dim emitter for the eye, `light.practical` (hidden from the camera) at the same spot
  for the room. What sits a hand's breadth from the bulb (the inside of the shade, the holder) burns white long before the table has light:
  `light.practical(..., near=[shade_in, holder])` gives those parts a weak light of their own. The inside of the shade may be the brightest thing in the picture; it may not be a flat white hole.
- **Switching on takes time.** A filament goes from dark red (about 1800 K) to 2700 K in a third of a second, an LED on a dimmer in as long as you like.
  `light.wake(t, on)` gives strength and colour
  for both. The room answers in the same frame: floor, table, wall, the cord.
- **Drama is what it does not light.** Start dark enough that only a rim tells its outline (a cool strip from behind, 6500-9000 K, a tenth of the lamp's
  power), and let the pool of warm light stop before the walls. Keep one thing in the pool worth lighting.
- **Air.** A thin haze shows the cone under a closed shade. Little: the far wall stays readable (`light.haze(density=.01)` to .03 at room size). None in a
  bright, friendly film.
- **It hangs.** The cord runs up out of the frame or to a real ceiling rose, straight under its weight, with its texture. A light push starts a swing:
  period about 2 s for a metre of cord (`2*pi*sqrt(length/9.8)`), dying slowly; the shadows swing with it, which is a film's worth of event for
  nothing. Small: 3 to 6 degrees. `move.hang(clock, root, cord, down, swing=(x, y))` is the whole movement: place, turn, cord.
- **Material by lamplight.** Opal glass: light travels through it, brightest near the bulb. Fabric: the weave shows from inside, a seam, the
  ribs. Metal: dark outside, bright inside, a sharp edge of light on the table. Paper: fibres and glue lines. Woven cane: its shadow on the wall is the picture.
- **Glossy surfaces under it** mirror the bulb as a dot: soften the table, or make the reflection the shot.

| Shot | What it gives |
| --- | --- |
| Dark, close: a rim along the shade, the cord | what is it |
| Macro of the material as the filament wakes | warmth, touch |
| From below, looking into the glow, slightly off centre | the light itself |
| The table under it: the pool grows over wood, a hand's reach of things | what it does |
| Wide, the lamp small in a dark room, its pool the only warm place | why you want it |

These are shots to choose from, in any order. A cheerful ask turns it round: a bright room, the lamp in colour, daylight, and the switch at dusk.
Numbers here are starting points; meter and look.
