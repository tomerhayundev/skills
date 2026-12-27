# Camera: a body that looks

## Framing
- The first frame holds something: a face, an edge, a promise of what can be done.
- Size is a statement, so choose it. A thing people came to look at wants to be large, a quarter of the width and more; small and centred without a reason it looks like a specimen. Small on purpose tells of a wide land, loneliness, a giant beside it, or leaves the page its words: then the emptiness is composed too.
- **The thing that was asked for gets the best frame, not the opening.** List the payoff moments (the sea from the air, the blast, the parts laid out) and frame each one on purpose: large, clear, nothing in front of it. A free camera is started, and led, so that it meets them.
- **A tiny moment inside a larger thing** (a needle on a record, a hand of a watch, a key in a lock): decide whether the rest still matters while it happens. If nothing else is to be seen, or it is a film, move in. If the rest goes on moving or is being used, a camera that rushes in cuts it off and puts buttons over it: then keep the big view and show the small thing in a second picture, `inset(stage, { rect, fov })` in the kit, or give the close view a button. A second picture has to show the moment better than the big one does: level with the contact, nothing in front, the gap before and the touch after told apart in two stills.
- Things beside the subject are shown on purpose or left out. Half hidden behind it and cut by the frame, they are only clutter.
- In a place, depth comes from something near, something in the middle and something far. A single product or a flat picture needs none of it. When the visitor is somebody in the scene (riding, flying, walking), something of theirs (handlebars, hands, wings, a window frame) makes it their view. It takes less than a sixth of the picture and stays at the edges. Check that it is truly inside the frame and that no button covers it.
- Lens: people and products 24 to 35 degrees; streets and rides 55 to 65; speed wider still. Below 20 things flatten, above 75 they bend. No perspective at all (`OrthographicCamera`) is a choice of its own: plans, isometric worlds, diagrams, board and building games.

## Phone and desk are two films
A tall frame needs a wider lens or more distance, the subject higher, the words below. `Orbit.fit` measures against the narrower side. Write separate shots for a tall frame; scaling the desk shot leaves an ant or half a face.

**Make room for words by sliding the camera (`shift`), never by moving the object.** Its light, shadow and reflections would move with it.

## Movement
- As a rule nothing starts or stops dead: springs, not linear moves. A machine, a stop-motion look or a hard comic snap does, on purpose.
- **Whose eye is it?** Somebody's (a rider, a cameraman): it has weight, is late into a turn, leans, and a handheld unrest of 2 to 9 percent of the frame a second is alive; above 12 it is rushed. Nobody's (a product, a diagram, a strategy map): it is perfectly calm, and any unrest is a fault.
- **A hit pushes the camera once, away from the blow, and it swings back.** Random rattling reads as a fault.
- Speed is told by near things rushing past, a wider lens and a smear at the rims (`fin.u.rush`), not by a higher number. Keep the smear small (about 0.025 at top speed): it takes few samples, and more of it turns railings and windows into rows of dots.
- In first person, bob comes from distance travelled, not from time. Keep the horizon calm; big roll makes people ill.

## Cuts and one long move
A cut changes both the angle and the distance, clearly. A cut to nearly the same camera looks broken. In something that is watched like a film, one endless even move is boring: hold, move, hold, and every shot has an event. A turntable, or a background that runs behind words, is meant to be even: there an event would disturb.

## Scroll stories
- The page scrolls natively. The scene reads the position and follows with a soft spring. Never take the wheel away, never lock.
- `Track` holds the shots on a line from 0 to 1, with a still part at each stop, where the words are read. The camera turns round what it looks at instead of cutting through it.
- **Each stop shows exactly what its words say.** If the words speak of the dial, the dial is in the picture and turning.
- Scrolling back plays it back. So parts, camera and light are functions of the position; only idle life uses time.
- A thing that comes apart: long axis along the long side of the frame (lying on a desk, standing on a phone), order as in a real assembly, flat parts turned towards us, names beside the parts in HTML. Fill about four fifths of the frame, and tilt the row away from the corner where the words are.
- Start with 150 to 250 percent of the screen height for a stop and try it by hand: too little is a blur, too much a chore.
- In calm mode the picture jumps to the nearest stop, without travel.

## Someone else holds the camera
In an orbit or a world, there is no side the lens never sees. Limit angles and distance to where the scene holds up, and make those limits soft. A slow drift after a few seconds without a touch shows the shape of a thing on display; at a touch it stops at once. Leave it out where people read, compare, choose or play (`idle: 0`).
