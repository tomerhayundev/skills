# Hands and contact

How a hand opens, closes, holds and lets go, for people and for anything that grips. A paw, a claw, a beak or a robot gripper has other joints,
but the same questions: which parts bend, in what order, what touches, what gives way. The numbers are for a human hand; look up or measure
those of your own subject and replace them.

**Start from the worked one**: `scripts/examples/one_hand.py`, somebody who takes a cup, drinks and puts it back, with every finger. Put in your thing, your hand, your use; keep the order.

## How it is divided

- **Finger**: three joints. Knuckle about 90 degrees, middle about 100 to 110, end about 70 to 80. The end joint follows the middle one, at roughly two thirds of its angle, unless something presses on the fingertip.
- **Only the knuckle spreads** sideways, and only while it is straight. Bent fingers come together and point to the heel of the thumb.
- **Thumb**: most of its freedom is at the root, by the wrist. It swings across the palm and turns to face the fingers; its two outer joints only bend.
- **Palm**: not a board. The little-finger side folds forward when the hand closes, so the knuckles make an arc, not a line.
- **Wrist and forearm**: the palm turns by twisting the forearm, so spread the twist along it. The wrist tips back a little when the fist closes, and drops a little when the hand opens.
- **At rest** a hand is half closed, each finger a little more bent than the one before it, from the index to the little finger. A flat open hand is an effort.

## Taking hold, in order

1. **On the way** the hand opens as the arm travels, turned already the way the thing needs. It is widest at about two thirds of the way, a little wider than the thing, more so if hurried or not looking.
2. **Arrival**: the arm slows while the fingers begin to close; the two overlap.
3. **First touch** is one pad, often thumb or index. The others follow within about a tenth of a second, not together.
4. **Each finger closes from the root outwards**: the knuckle brings it in, the middle joint wraps, the end lays the pad down. A joint stops when its own part touches; the next goes on. So every finger ends at its own angles.
5. **Squeeze**: 2 or 3 frames later the grip firms up. The pads flatten, the skin beside them swells, light and colour change at the edge, a soft thing gives.
6. **Only then it lifts.** The weight arrives in the wrist first, and it dips a little.

Holding is not frozen: the grip tightens just before the thing moves, and eases when it rests.

## Letting go

The fingers open from the tips and the thumb gives way, over 2 to 4 frames. The thing leaves on the frame the last pad loses it, with the speed
and spin of the hand. The hand goes on along its path, stays open for a moment, and then sinks to its half-closed rest. When something is put down, it stands first and is released afterwards.

## While it is held, the thing leads

- **The thing has the movement, the hand hangs on it.** Lay the way of the cup, the tool, the food; the wrist is worked out from it with the grip that was solved once. Then nothing slides, by construction. Before and after, the hand has a way of its own that ends and begins exactly on that grip.
- **The thing turns, so that the wrist need not break.** Ask at each end where the forearm comes from and turn the thing with it (a cup comes from behind at the table and from the side at the mouth: some 60 degrees about its own axis). A wrist past 60 degrees while it only carries means that this turn, or a higher elbow, is missing.
- **The elbow leaves first.** It lifts a tenth of a second before the hand and brings it up; an elbow that is only the result of the solver trails and looks dragged.
- **Both sides meet**: head and trunk come towards the food, the page, the phone; the look is on the thing before the hand sets out, leaves it as soon as it is held, and is back on the table before it is put down.
- **The way to it is clear.** The open side of the hand comes first, low, from behind and from outside; from above it has to go through the thing. Measure on every frame how deep the deepest finger is in it, and let the whole hand step aside by that much, out of its back (`move.give_way`). The eye forgives a stiff finger sooner than one that comes out of the cup.
- **The thumb is never a pole**: open for a grip it is still bent at both joints, at rest it lies along the first finger, and it has a ball of flesh at its root.
- It is never put back on the same spot, in the same tempo, by the same way.

## Which grip

| Need | Grip | What touches |
|---|---|---|
| Force, a handle, a thick stick | Fist | Palm, all fingers, thumb over or along |
| Precision, small things | Pinch | Pads of thumb and one or two fingers, the rest loosely curled |
| Flat things, a card, a plate edge | Side | Thumb pad against the side of the index |
| Round things, a ball, a fruit | Cup | Five pads spread, palm nearly clear |
| A bag, a rail | Hook | Fingers only, thumb idle |

One thing changes grip during an act (picked up by pinch, eaten from the fist): show the change or cut on it.

## What sells the touch

- **The skin gives, the hard thing does not**: 0.5 to 2 mm of flattening on a pad, a low swelling round it. With two soft things both give.
- **A thin dark line** where they meet, and a soft shadow beside it. A bright gap is a floating hand; no shadow at all is a hand that passes through.
- **Colour**: a pressed pad turns paler, its edge a little redder. Tendons and knuckles show with effort.
- **Hair and cloth** at the edge of the touch are bent aside, not cut through.
- **The thing reacts**: it tips, turns, bends or sinks a little at the first touch.

## Build it

1. Put the thing where the act needs it, then the hand around it, then let the arm reach (`act.hold`, `act.elbow`).
2. `act.close_fingers` closes each finger joint by joint until it meets the thing; `act.fit_digit` lays the thumb. Any shape: give them a function that says how far a point is from the surface.
3. `act.press` flattens the flesh that would enter the thing and swells it at the edge.
4. Drive opening and closing from open to that grip, with a small delay from finger to finger.

## Check

- Gap of every finger and the thumb on every frame of the hold: 0 to 1 mm inside, never a gap by accident.
- No finger enters the thing or its neighbour. No two fingers have the same three angles.
- The thing does not slide in the hand (its place, seen from the palm, is constant) unless it is meant to.
- One render at 1:1 of the touch, from the camera: contact line, flattened pads, shadow.
- The three frames round the first touch and round the release, large, one beside the other.
