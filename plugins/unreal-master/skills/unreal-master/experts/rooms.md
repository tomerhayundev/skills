# Rooms, homes and showrooms

What holds near the eye in every place (scans, joints, repeated parts, solid things) is in [world](world.md#what-the-person-passes-close-in-any-place).

Decides whether someone feels they already stand inside a place that is not built yet. Calm and exact beats dramatic. The person
will make real decisions from it, so a wrong size here is a wrong kitchen.

## What makes a room real

- **Everyday sizes.** A body knows them without thinking. A counter 5 cm too high feels wrong before anyone can say why.
- **Thickness.** Walls, doors, shelves and worktops have edges you can see. Gaps between cabinet doors are a few millimetres.
- **Light comes in from somewhere** and becomes weaker with depth. The far corner is darker than the window.
- **Things meet.** Skirting at the floor, a joint at the wall, a shadow line under the cabinet.
- **Somebody lives here,** quietly: a cloth, a bowl, a cable. Few things, in places of use.

## What gives a fake away

A camera at the height of a child or a giant. A lens so wide that the room becomes a hall. Every surface shining. Wood grain running
the wrong way or repeating on every door. No sockets, switches or handles. A window with a white nothing behind it.

## Reading a plan

1. Find the scale: a written measure, or a known object. Check it with a second measure in the other direction. If the two
   disagree, ask.
2. Make a table: each wall, opening, height, thickness, and where the number came from: **written, measured on the drawing, or
   chosen by me**.
3. Heights are often missing from a plan. Ask for the ceiling height, because nothing else gives it away. This is worth the one
   question.
4. Doors: which side is the hinge, which way it opens. Windows: how high the sill is.
5. Draw your own plan from the table and lay it over theirs. They must agree before anything is built.

Starting sizes, to replace with the person's own or the local standard `[untested: ours]`: door 200 to 210 cm high, worktop about
90 cm high and 60 cm deep, seat 45 cm, table 75 cm, free passage in front of cabinets at least 90 cm, eyes at 160 cm.

## Order of work

1. The table and the plan over the plan.
2. Grey walls, openings, large furniture. **Walk it at eye height.** Open each door in your mind: does anything hit?
3. Real furniture and fittings, made in Blender to their true sizes or taken from the maker's files when the person has them.
4. Daylight from the true direction for that window. Then lamps, as they will be installed.
5. Materials by their real names, as the person will buy them. Say which are guesses.
6. Trim, handles, sockets. Then a few signs of life.
7. A view outside the window that fits the floor and the place.

## In Unreal

- Begin from the first person template: it gives a body, keys, mouse and a level to walk in. Choose the version with no added game
  content, and take away what a visitor does not need. `[untested: official]`
- Separate walls, floor and ceiling; look for pink in the Surface Cache view. See [light](light.md). `[untested: official]`
- Give walls and furniture simple closed collision, and set the visitor's body narrow enough for the real doors. Walk through each
  one. `[untested: ours]`
- Slow walking, about 1.2 m/s, soft start and stop, no head shake. Fast movement in a small room makes people ill.
  `[untested: ours]`
- A wider view helps in a small room, but it also lies about size. Keep one setting, and tell the person that a screen changes
  the feeling of depth. `[untested: ours]`

## Checks that can fail

- [ ] Every size in the table, read back in Unreal: within 1 cm of the source.
- [ ] A camera above the room, without a ceiling, lies over the person's plan.
- [ ] Every room and every door reached on foot. No one gets stuck, no one passes through a wall.
- [ ] From eye height at the door: a stranger judges the ceiling and counter as normal.
- [ ] The list of what was chosen by you, not by them, is in the hand-over.
