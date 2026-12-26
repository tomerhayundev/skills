# Light at night

Night is not dark: it is small bright things and black between them.

## A street

1. World almost off: (.0035, .0055, .011), a touch blue.
2. The background is lamps, not buildings: `sets.street_night()` places shop fronts, signs and tail lights 5-26 m away;
   f/2.8 melts them into discs. Vary size, height and colour; most are warm white, one in four is a colour.
3. The ground is wet. Wet ground doubles every lamp and is what sells the picture. It needs puddles with sharp edges
   between rougher asphalt; one even gloss reads as plastic.
4. The product is lit by two motivated cards from behind: a warm one (2300 K) on one side, a cold one (9000-11000 K) on
   the other, both off camera, about 45-60 strong at one product length and a half. Then a soft shop-window fill from
   the front, a tenth of that.
5. Meter with a cap: `light.meter(c, objs, .05, .9, scene=1.2)`. Without `scene` a black product drags the exposure
   up and the street burns white. That was our first result.
6. Air, if beams should show: `light.haze(density=.02)`; more samples.

## Outdoors, away from the city (`kit.camp`)

1. **Moonlight is a colour, not a Kelvin number.** A 10000 K sun still reads as a grey day. `camp.moonlit(n)` sets the
   lamp to deep blue, turns the sky nearly off, sends blue light far back so the dark has depth, and takes half
   the colour out of the leaves: gold leaves say daytime.
2. **Two colours only**: blue everywhere, orange where people are. The orange behind is one place on each side, never in the
   middle: `camp.fire(c, .13, 6)` and `camp.tent(c, .88, 5.6)` go by picture position (`cam.at` does it for anything).
3. **The background stays darker than the product.** Our first tent was the brightest thing in the frame. Lower `level`
   until the eye lands on the product first.
4. f/3.2 at 70 mm for a 23 cm product: discs and a tent you can still name.

## A product that is a lamp

- What you see and what lights are two things: the filament is a dim emitter (strength 3, or it burns to a white
  blob), and a hidden point lamp in the same place does the work (`visible_camera` and `visible_transmission` off).
- Keep that hidden lamp small (1-2 mm) and clear of every solid part. Ours sat inside the stem and lit almost nothing; just
  above it, the cage threw its bars on the stone, which is the proof that the light is real.
- Glass round a small lamp blocks its light in Cycles: `globe.visible_shadow = False`.
- Let it light its own place: stand it on something with relief (`camp.rest(stone, r)` finds the height) and help the
  ground beyond the edge with `camp.spill`.
- Its body faces away from its own light: `camp.cards` adds a cool fill, a moon rim and a low card for dials and print.
- Meter low and cap the frame: `light.meter(c, camp.solid(o), .075, 3.0, scene=.45)`.
