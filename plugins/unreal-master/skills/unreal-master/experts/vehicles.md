# Vehicles

Decides how much it weighs. A viewer forgives a simple shape and never forgives a car that floats.

## What makes a vehicle real

- **Weight moves before the vehicle does.** Speeding up lifts the nose, braking drops it, a turn leans the body outward. The body
  follows the wheels late, passes its rest point a little, and settles.
- **Wheels and body are two things.** Wheels follow every stone; the body smooths them. On calm ground a heavy truck's body
  moves a few centimetres, one to two times a second.
- **Tyres touch.** They flatten slightly, grip, slip, throw what lies under them, and leave a trace.
- **Turning is a curve.** The rear follows a tighter line than the front. The driver starts turning before the bend.
- **Speed is seen in near things.** A low camera and close plants feel faster than a high number.

## What gives a fake away

A body fixed to its wheels. Four wheels that move together. Sliding sideways like a box. Instant full speed. A turn around the
middle. Wheels sunk in or floating over the ground. Bouncing like a ball. Clean paint on a dirty road.

## Order of work

1. **Fit first.** Wheel size, wheelbase, width, how far the wheels travel up and down and turn, seats, doors, ground clearance.
   Measure real ones of that class. The body is designed around these.
2. **Rolling frame.** Wheels, suspension and a box. Drive that, grey, on bumps, a slope and a bend.
3. **Match the movement** to footage: lean, dive, rhythm, stopping distance.
4. **Body**, in large shapes. Judge it from the front, the three-quarter view and above before the side.
5. Moving parts, then small parts, then wear from this road.
6. Camera, sound, dust, tracks, lamps.

## In Unreal

- The parts of a Chaos vehicle: a model with a skeleton, one physics body setup, an animation Blueprint with the Wheel
  Controller node, a wheel Blueprint for each kind of wheel, an engine torque curve, and a pawn based on WheeledVehiclePawn.
  Switch on the Chaos Vehicles plugin and restart. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- Start from the engine's vehicle template, off-road variant, and swap the model last. A working car beats an empty page.
  `[run: 2026-12-26, 5.9.0, RTX 3080]`
- Skeleton: one root, plus one bone at the exact centre of each wheel. The front faces +X, up is Z. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- Wheel radius in the wheel Blueprint equals the model's radius in centimetres. Wrong radius: floating or sinking.
  `[untested: official]`
- Physics bodies: Epic's page shows a box on the root and ball shapes on the wheels that do not push. `[untested: official]`
  Others kept only the box, because extra bodies fought the suspension. `[untested: reported, 5.8]` Start with Epic's way; if the
  car trembles or jumps, try the box alone. The box alone worked on the first try: no trembling, all wheels touching. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **The template's springs belong to a car of 1.5 tonnes.** Under 7 tonnes the body lay on its stops, and shook five times harder
  than with its own springs. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- Springs come from the rhythm you want, `f` swings a second (a heavy truck 1.3 to 1.5, a car near 1 to 1.5):
  - wheel sinks under its load: `sag = 24.8 / f²` centimetres. Set Suspension Max Drop to it.
  - Spring Rate = `0.2 x load on that wheel in kg x f²`. Work out front and rear apart, from where the weight sits;
    [springs.py](../scripts/springs.py) does the sum.
  - Asked for 1.4, measured 1.35 to 1.41 on 7 tonnes and 1.36 on 1.75 tonnes; it stood within 2.5 cm of the modelled height.
    `[run: 2026-12-26, 5.9.0, RTX 3080]` The factor holds for the default eight solver steps. Always confirm with a drop.
- Damping does not grow with weight: the same number is strong on a light car and weak on a truck. Drop the vehicle from half a metre
  and raise the number until it swings back once and settles; about 1.4 for 7 tonnes. Far too much makes it sink slowly like
  in honey and rest too high. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- Spring Preload changed nothing that we could use. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- Fix the physics step (Project Settings, Physics, Substepping, 1/120 s). Without it the same car swung differently at
  another frame rate. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- When speed reaches zero, change from brake to handbrake. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- Raising the centre of mass increased lean clearly; roll bars hardly did. If changing it does nothing, the car in the level
  may hold old values: place it again. `[untested: reported, 5.8]`
- A wheel feels the ground with a single thin ray by default, and falls through gaps between planks. Give bridges one closed
  collision shape. `[untested: reported, 5.8]` The 5.9 off-road template already uses a wide wheel shape instead. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- Trailer that will not follow: its physics is off. Trailer that drags: the brake is on when no key is pressed.
  `[untested: reported, 5.8]`

## Smaller fields

- **Design:** an original one. Real makers own their shapes and badges. Take the class, the proportions and the reasons.
- **Curved bodies:** build from smooth surfaces along the lines the eye follows. Scripts that patch curves together, and
  automatic clean-up of generated models, did not reach production quality. `[untested: reported, 5.8]`
- **Generated 3D car:** a reference to measure from. Its wheels are usually fused and its panels wavy.
- **Two wheels:** the rider's lean is the steering. **Tracks:** speed difference turns it; the ground suffers. **Boats:** they
  answer late and lean with the wave. **Under water:** no wheels, no sudden stop. It glides on, turns slowly, sinks and rises by
  degrees, and its nose leads. Build it as a simple moving body with strong slowing, not as a Chaos car `[untested: ours]`. **Aircraft:** they bank before they turn.

## Checks that can fail

- [ ] At rest: every tyre touches, and the body does not tremble for ten seconds.
- [ ] Drive a rough road made from numbers (a known roughness), not one bump: it shows rhythm, tremble and lost contact at once.
- [ ] Record the body's height while driving. Its size and rhythm lie within the range measured from footage.
- [ ] Every wheel at full up, full down and full turn both ways: touches nothing.
- [ ] From full speed it stops in a believable distance, nose down, then settles.
- [ ] A lap by a person who did not build it: no roll-over, no stuck place, and they can say whether it feels heavy.
- [ ] Front, three-quarter and top pictures, shown to a critic who has not seen the side.
