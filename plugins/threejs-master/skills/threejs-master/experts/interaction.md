# Interaction: it answers at once

## The first three seconds
Something is already alive, and one thing can be done without reading. If people do nothing, a scene made to be played or explored shows itself (rides on, throws the first ball), and stops leading at the first touch; a tool, or a picture behind words, waits quietly. One line of help, for the device in the hand: keys on a desk, drag on a phone. It goes when it has been used.

## Input
`Input` turns keys, mouse, fingers and game pads into wishes: x, y, act, drag, pinch. The scene never asks which device it was.
- Answer within the same frame, even if the act takes longer. The body leans at once, the car follows.
- Forgive: a jump pressed 0.1 s early still counts, and 0.1 s after the edge too.
- **One finger does one thing.** If it steers, it does not also turn the head.
- Help quietly where the fun is in the ride or the story: lean away from walls, catch on edges, aim a little for them. Where the skill itself is the fun, or it is a simulator, do not steer for people.
- Keys let go in another window never report back: clear them on `blur`. A finger can be taken away by the system: handle `pointercancel`.
- A strip of buttons lets touches through between the buttons (`pointer-events`).
- Touch targets 44 px or more, away from the thumbs' path and from the notch. Controls never lie over what people came to see: look at the open panel in a picture, at both widths. Many switches fold into one button that opens them; no row may be cut off at the edge of a phone. The thing itself, clicked in the scene, is the best switch. A panel that does open stands on the side where reading starts (left in English, right in Hebrew and Arabic), unless the subject is there.

## Picking
A ray against simple stand-in shapes, never against the full mesh. Show what can be touched before it is touched: a cursor, a lift, a line round it. Everything that can be clicked in 3D also exists as a real button or list in HTML.

## Held in the hand: shake, tip, throw
For a thing whose point is to be handled. Learned mostly on snow globes; where the thing holds no loose bits, leave those lines out.
- Grab the thing itself: it follows the hand on a stiff spring, leans the way it is pulled, and swings back. Dragging beside it turns it. Tap, a button and a key do the same shake, and a phone may be shaken (`devicemotion`; an iPhone asks for leave, and only from inside a tap).
- **The picture right after must look unlike the picture at rest, at a glance.** Two judges looked at two globes and called all four shakes weak: "barely changed". Put both stills side by side (`look.mjs --do "shot rest; drag ...; shot shaken"`). If you must search for the difference, multiply it: more bits, larger ones near the eye, clouds and streaks, the view half hidden, then slow clearing.
- **Rest has to be calm** for that, or there is nothing to break. Nearly all of it lies still, a few bits drift.
- Bits in water follow the water almost at once and sink slowly, each at its own speed. Turn them round with the swirl exactly; following it with a lag flings all of them to the wall. Take eddies from a flow without sources (a curl), or they gather in sheets. Sizes far apart, or it is noise, unless they really are all alike (beads, confetti). Thrown up, each goes its own way, or all meet in one column under the top. Look at the true shape of the bit up close: our snow was called "confetti" when it was flat chips and "polystyrene" when it was round balls, and passed as small irregular grains, soft at the edge, fainter with distance.

## Physics
Ask first if it needs any. A ball that flies, a spring, a fall and a rest are formulas and cost nothing. Take a library when many things push each other, pile up or are thrown by hand. **Rapier** (Apache-2.0, WebAssembly) is the default:
```js
import RAPIER from '@dimforge/rapier3d-compat'; await RAPIER.init();
const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 }); world.timestep = 1 / 60;
const body = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(0, 3, 0));
world.createCollider(RAPIER.ColliderDesc.cuboid(0.5, 0.5, 0.5), body);
```
- Fixed steps of 1/60 with what is left over carried on; draw between the last two states. Never `step()` once a frame: at 144 Hz the world runs faster.
- Simple shapes for bodies (box, ball, capsule, convex). True sizes in metres. Very small, very fast or very unequal weights shake.
- Load it only in the scene that uses it, after the first picture.
- Walking in a town needs no physics: the kit's `Field.push` slides a body out of walls on a map.
- Give it all back: `world.free()`.

## Sound
Only after a touch, with a visible mute button that remembers. Small sounds can be made on the spot (`Sound.air`, `Sound.thump`). A sound sits 0 to 1 frame after its picture. Vary pitch a little each time. A place that should be believed needs its quiet ground (wind, room, hum) more than loud events.
The kit's `Sound` makes single short sounds. For anything that loops or changes speed (an engine, music, a motor winding down) make your own source in `sound.ctx`. `Input` leaves the space key to a button that has the focus, as a page must: a scene that uses space takes the focus off its buttons after a click.

## Games
For a small game on a page: one rule that can be said in a breath, and each thing learned is used again at once, a little further on. If one can lose, it is short and the way back is instant; many games need no losing at all (building, caring, exploring). Play it ten times before adding anything: if the plain action is not pleasant with grey boxes, more content will not help.
