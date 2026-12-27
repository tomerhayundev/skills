# Machines: what is driven by motors, hinges, springs and wheels

A machine is believed when every movement has a **drive**, a **path** the joint allows, a **load**, and **play**. It is not alive, but it is never perfect either.

**Start from the worked one**: `scripts/examples/machine.py`, a digger that bites, curls, lifts and swings, dumps and comes back, with its cylinders, its linkage, its load and the frame that answers. Put in your machine; keep the order.

## Understand it first

- **Name every joint**: hinge, slide, ball, wheel; the axis it turns about, where that axis sits in the metal, its stops. A part may move only along what its joint allows. Give each moving part its origin on its axis, and test it alone from stop to stop: nothing passes through anything.
- **Find the drive**: a motor turns at a limited speed and takes time to reach it; a hydraulic cylinder is slow, strong and steady, and moves several joints one after another or together because one operator has two hands; a spring lets go at once and rings; a belt slips and catches; a hand on a handle is a [hand](../character/hands.md).
- **Drive it by its levers.** What the driver or the computer commands (reach, height, tilt, swing) are the tracks; the joints are solved from them, the cylinders and the small linkage last of all. Then the working end goes where the work is, and every rod is right by itself.
- **Close the loops.** A piston, a rod, a scissor lift, a landing gear: move the driving part, then solve the others from their lengths (`act.elbow` for two bars; a longer linkage is two bars, then the next two from the pin just found). Never key both ends. Print each cylinder's length from stop to stop: one that hardly changes while its part turns is hung on the wrong pin.

## How it moves

- **Trapezoid, not ease**: a motor speeds up, runs steady, slows down. `Track.go(..., ramp=.3)`: .2 to .5 s to gather speed, steady, the same to stop (short moves become all ramp). Slow-in and slow-out over the whole way looks like a toy.
- **Joints overlap** as soon as one operator or one computer drives them. A crane that lifts, then stops, then turns is a tutorial.
- **The load answers**: the arm sags when it takes the weight, the frame leans on its tracks, the bucket swings, the chain goes tight before the load leaves the ground. `follow` for the frame (share .02 to .08, f 1 to 3), `drag` for what hangs.
- **Stops are felt**: a hard stop rings two or three times and dies (`spring` with z .15 to .3, f 4 to 12, a millimetre or a degree). Servos arrive, correct once, and hold.
- **Running is a state**: idle shake, belts, a fan, a hose that trembles, a lamp that flickers with the load. The whole machine at 10 to 30 Hz with less than a millimetre, sampled so that it does not freeze at the film's frame rate (use `unrest` with `rate=` 4 to 6 at 24 frames; quicker than that it turns round on every frame and reads as a fault).

- **It works against something.** While a tool is in the ground, in the wood or on the press, nothing may swing it sideways, and it is slower than in the air. Write that as a check of your own: contact on these frames, turn at rest on the same frames. The audit does not know what the machine is for.
- **The stuff it moves is half of the picture**: see loads in [passive](passive.md).

## Wheels, tracks, vehicles

- Wheel turn = way / radius (`move.roll`). Front wheels steer first, then the car turns. The back wheels cut the corner.
- The path first (a curve with speed: slow into the bend, faster out), then each wheel on the ground it really stands on, then the body on its springs (`move.ride`, cars f 1.2 to 1.8, z .25 to .4; vans and trucks lower and softer). It dives when braking, squats when starting. A body on four wheels leans **outwards** in bends: give `ride` the acceleration as well as the bumps.
- Front and rear axles meet the same bump at different times: wheelbase / speed.

## Two wheels, skates, a board: what must keep its balance

- **The weight has the movement, the wheels go under it** (`move.balance`): give the path of the weight, with its speed; leaning **inwards** (the tangent is speed squared / (9.81 x radius)), the tyres leaving the line to the other side just before the bend, the rear wheel cutting it, all come out of that one line. Keyed by hand, one of them is always missing, and it looks like a toy on a string.
- A dodge is two bends, so it leans twice, there and back, within one to two seconds. The object it dodges must be near the tyre (a hand's breadth), seen by the viewer before the dodge, and seen by the rider: head first.
- Slow, it wobbles and steers more and more; at the stop something else must hold it: `held`, from the moment the foot has the load.
- Braking: the front goes down (2 to 5 cm on a fork), the stop lets it up again, a little past, and the whole machine rolls back a finger. That one nod is the stop.

## Somebody on it

Worked example: `scripts/examples/rider.py`. The same for a horse, a boat, a bus, a swing, shoulders.

- **Two frames of reference.** Hands, feet and seat belong to the machine (`move.on` with a place in its frame). Head and eyes belong to the world. The trunk is between them, and that is where a rider lives. Everything fixed to the machine is a doll.
- **The trunk is moved by what it feels** (`move.carried`): thrown the way it was going, late, then righted. In line with the machine in a steady bend, late in a flick, forward when braking, back at the stop. In a car: outwards, then upright.
- **The head**: a third of the machine's lean, looks a second ahead of the way, at the hole before the dodge, to the place of the stop and down at the foot before it lands.
- **Elbows and knees take the difference.** Solve arms from shoulder to grip after the trunk has moved; straight arms push the body about like a plate.
- **Weight changes place at the stop**: the foot leaves early (about .7 s before), hovers low while it still rolls, lands as it stops; then the hips slide to that side, the knee gives and straightens, the machine leans on that leg. No load, no stop.
- **Check it in the machine's frame** (`move.off`): `stays` with hands and feet in `rests`, `stir`; `hovers` with the grips and the board among the surfaces. In the world everything travels and every rider passes.

## Machines that behave

A robot that thinks, looks and decides is a [character](../character/acting.md) with a machine's joints: eyes or sensors first, attention, hesitation, weight in the legs. Take the wants from there and the limits from here.

## Check

- `move.beside` with the working end tracked in footage: speed, and how long the pauses are.
- The film's camera sees the working end at the key moment. A bite below the ground or a dump behind the boom did not happen for the viewer: move the camera or the work.
- A cylinder never gets longer than about 1.75 times its shortest, a linkage keeps its bars to a millimetre, and there is no swing while the tool is in the ground: three prints, as in the example.
- `move.audit(..., alive=False)` for a machine that only runs its programme: jumps, flips, joint stops, sliding contacts. It may stand still; it may not teleport. One that notices, doubts or decides is judged as a being (`alive=True`, with `holds=` for the stops it makes on purpose).
- Every hinge pin stays in its hole on all frames: distance between the two halves of each joint, printed, under .1 mm at scale.
- Rods and hoses keep their length.
- Speed of the working end beside the real machine's data sheet or footage.
