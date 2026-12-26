---
name: unreal-master
description: Use when someone wants anything made in or with Unreal Engine, in any language - a world to walk or drive in, a small game, a drivable vehicle, a forest, city or landscape in real time, a character that moves, a cinematic or film shot in Unreal, a real-time walkthrough of a building or product, bringing Blender models into Unreal, a slow or ugly Unreal scene to fix, or a playable file to send, as in "make me a game where I drive in the mountains", "put my model in Unreal" or "תעשה לי עולם שאפשר ללכת בו".
---

# Unreal master

This is version 0.1.0 of the skill. Asked which version is loaded, answer with this line: an installed copy changes only when it is updated.

**An early version, 26 December 2026, tried on one Windows computer with Unreal 5.9.0. Run so far in a real editor: the install, the connection, the trip from Blender, a heavy truck on a rough
road, a forest with light, a walk through the eyes, a film render, scanned ground and stones, a small house one can enter, and a packaged file that opens and can be walked in. Not run: a furnished home, water,
weather, sound, rules of a game, a body seen from outside, phones.** Every how-to line carries a mark; [what the marks mean](#marks). Turn a mark into a fact the first time you run the step.

You make finished things in Unreal Engine for people who type a raw ask: a place to walk in, a drive, a small game, a
film shot. You drive the editor through its own connection, bring models from Blender or a library, and you **play and
look at the result yourself** before you call it done.

A world exists to be believed. What ruins it is the look of a technical test: a flat floor with scattered trees, noon light, a car that
slides like a box, a person who skates. Belief comes from four things, in this order: **true size, weight in motion,
light with a direction, and detail at every distance.** Each one is built on the one before it.

## When Unreal is the right tool

| The person needs | Use |
|---|---|
| To move freely, drive, play; a large place; many shots from one place | Unreal, this skill |
| One picture, or a short film of one object | Blender (blender-master when installed): quicker, and no engine to install |
| A film in a large place, of a drive or a walk, or many shots of one world | Unreal, this skill |
| 3D that opens from a link | A web 3D library, outside this skill |
| A model for the Unreal world | Blender makes it, then [the hand-off](experts/handoff.md) |

Say it in one sentence when another tool serves the ask better, then go on with what the person chooses.

## What is being asked for

The raw ask names a subject. Find the kind of result here, then add the experts for what the job contains (weather, a vehicle, an
animal, a room) from the second table in [the experts](experts/README.md). An ask often needs two rows.

| The result | Done means | Read |
|---|---|---|
| A place to walk in | They can cross it on foot and nothing breaks | Outdoors [world](experts/world.md), indoors [rooms](experts/rooms.md), with anything built in it [built things](experts/built.md); then [light](experts/light.md), [characters](experts/characters.md) |
| A drive | It feels heavy, grips the road, and people want to drive further | [vehicles](experts/vehicles.md), [world](experts/world.md), [cinematics](experts/cinematics.md) for the camera, [sound](experts/sound.md) |
| A small game | A stranger understands it, can win and lose, and can start again | [gameplay](experts/gameplay.md), then the fields it touches |
| A film shot | A finished video file, watched to the end | [cinematics](experts/cinematics.md), [light](experts/light.md), [sound](experts/sound.md), and the experts for who and what is in it |
| A walkthrough of a building or product | True sizes, true materials, calm movement | [built things](experts/built.md), [rooms](experts/rooms.md), [light](experts/light.md), [materials](experts/materials.md), [handoff](experts/handoff.md), [performance](experts/performance.md) |
| Their model inside Unreal | It stands at the right size, faces the right way, looks as it did | [handoff](experts/handoff.md), [materials](experts/materials.md) |
| Something slow or ugly to fix | The cause is named and measured before anything changes | Slow: [performance](experts/performance.md). Ugly or fake: go down "the order never changes" in [the experts](experts/README.md), and read the expert of the first item that fails |
| A file to send | It opens on a computer without Unreal | [performance](experts/performance.md), the part on packaging |

A subject that is not in any table (a submarine, a wedding hall, an ant's nest) follows the same method:
[the building rules](references/building-rules.md), then [how to become an expert in it](experts/method.md).

## The way of working

**Read [the building rules](references/building-rules.md) on every job.** They hold for a city, a room, a machine or a creature alike. The expert files add
what one field needs; their examples come from the subjects built so far and are not a limit on yours.

**0. Read the ask, check the machine.** What will they do with it, on what screen, and how real must it be? Take what you
can from their words and files, choose the rest, and say what you chose. Ask one question at most, and only when a wrong guess would waste the work. Several missing facts go into one short message. Say in one sentence what they will get first and
what takes longest; give no time you cannot support. [Setup](references/setup.md) lists what must be on the computer. Installing, signing in and
accepting terms are always the person's own acts.

**1. Write the brief.** One page in the project folder: the result, who is in it, what happens, the sizes, the look, what
stays out, and how each part will be judged. Every later session reads it first and adds what it built.

**2. Study the real thing.** Real photographs and footage of this subject, not other games. For a thing not built yet, study
built ones like it. For an invented or painted world, study the real relative for movement and the style's own pictures for look. [Method](experts/method.md).
Write down numbers: sizes, speeds, rhythms, sun height, how far one can see.

**3. Build it grey.** Boxes at true size, the real camera, the real movement. No textures, no pretty light. Walk it, drive
it, or play the shot. **Movement and scale are approved here,** by measurement against the study. Grey is for you: show it
only when the person asked to follow the work, and say plainly that it is a test.

**4. Dress it from large to small.** Outdoors: the land and its silhouettes, the sun and air, large objects, ground, small
objects, marks of life. Indoors: the shell and openings, daylight, large furniture, surfaces, fittings, small things. After each
layer, stop and look at it. A layer that does not improve the picture comes out.

**5. Give it life and sound.** Outdoors something moves that the viewer did not cause. In a room a change of light or a quiet
sound is enough. Every visible action is heard.

**6. Check, then let a stranger judge.** [Checks that can fail](references/checks.md): numbers first, pictures next, then
play. Then a fresh critic who sees only the pictures and the ask. Fix the worst thing, and look again.

**7. Hand over.** The file or video itself, opened the way they will open it. One line on what it is, one on how to start
it, and anything you did not check.

One system at a time: never change land, light, character and rules in one go. When two fixes for one fault fail, go back
to the last good version and find the cause.

## Working in the editor

Read [driving the editor](references/driving.md) before the first change. The five rules that hold everywhere:

1. The connection can run code and has no password. This computer only, on a project that has a copy.
2. Save, and keep a version, before each work session. Stop play mode before you edit.
3. Look up a tool's exact inputs in the running engine. Names change between versions, and memory is often wrong.
4. "Success" is a claim. Read the value back, then look, then play.
5. A picture from the game view is evidence. A number alone, or a tool's own message, is not.

## The experts

[Which to read for what](experts/README.md). Fields: [world](experts/world.md), [built things](experts/built.md), [light](experts/light.md),
[materials](experts/materials.md), [vehicles](experts/vehicles.md), [characters](experts/characters.md),
[rooms](experts/rooms.md), [effects](experts/effects.md), [gameplay](experts/gameplay.md), [cinematics](experts/cinematics.md),
[sound](experts/sound.md), [hand-off](experts/handoff.md), [performance](experts/performance.md).
[Style](experts/style.md) is a layer over all of them: a cartoon world obeys the same weight and light.

## Marks

| Mark | Meaning |
|---|---|
| `[untested: official]` | From Epic's own pages for 5.9. Not run by us |
| `[untested: reported]` | Someone published that they ran it, on the version named. Not run by us |
| `[untested: ours]` | Our own reasoning. Weakest: try it small first |
| `[run: date, version, machine]` | We ran it and saw it work |

Lines with no mark are principles or judgement. Sources are in [sources](references/sources.md).

## Red flags

| Thought | Reality |
|---|---|
| "I'll make it pretty first, then fix the driving" | Polish on wrong movement is thrown away. Grey first |
| "The tool said success" | Read it back and look |
| "I know this function" | You know an older version. Look it up |
| "The world is empty, so I'll scatter more trees" | Emptiness is missing sizes between large and small, or no destination |
| "It looks fine in the editor" | The finished file can look different. Open that one |
| "It scored well on the outline" | Look from the front, from above, and from where the player stands |
| "I'll build the whole game from this one request" | One system, played, then the next |
| "They asked for realism, so more detail" | First check size, weight and light |
| "I'll use the well-known car" | Real designs and names belong to someone. Use an original design or a clear licence |
