---
name: blender-living-subject
description: Use when someone wants a living being that acts, made in Blender - an animal, a person, a creature or a mascot that walks, eats, plays, holds or throws something - as in "make a realistic video of a monkey eating a banana and throwing the peel in the bin" or "animate our mascot waving".
summary: >-
  Animals, people, creatures and mascots that act, built, furred, rigged, animated and rendered in Blender, with the action and the props the same from shot to shot.
---

# A living subject that acts

Status: early. The way of working and its checks are tested; the finished films behind it are still few, so look harder at every stage.

## Fits when

The film stands or falls on somebody alive: how they move, look, chew, hold. Not when a creature only gives the point of view (nature
scene), or a product is the subject and a hand passes by.

## Everything is made in Blender

Body, skin, fur, rig, performance, props, place, light and render. The user's own model, or a rigged one with a licence that allows it, is the
best start; without one, build the body. Eyes, face, hands and weight are what viewers judge first: spend the time there, and choose
the frames so that each shot shows what is built well enough to be seen that close. If a part is not good enough yet, change the angle or build it
better; do not hand it over with an apology.

## Brief

- Who, exactly: species, age, build, colour, a mark that tells them from others; "a monkey" is a choice to make (a capuchin, a macaque, a
  young chimpanzee), and it must be able to do what is asked.
- The action as a chain of small steps, each with its cause: holds the banana, peels, bites, chews, looks at the peel, looks at the bin, throws, it lands.
- The last beat: a look, a shrug, the lid that swings. In a funny ask that is the joke ([asks](../../experts/camera/asks.md)).
- The place, and every prop seen **before** it is needed: the bin stands in the first wide shot.

## Read

- [character](../../experts/character/README.md): body, face, eyes, skin, hair, hands, acting, each in its own short file. This is where the likeness and the life come from. If it walks, runs, flies, swims or leaps in the film: [travel](../../experts/motion/travel.md) before the first bone.
- [cinematic](../../experts/camera/cinematic.md) for shots and cuts; the light and set files for the place.
- [motion](../../references/motion.md) for drops and throws: `bm.drop`, or a rigid body for the thing that flies.

## A thing that acts (a lamp, a chair, a car with a mood)

- It has no face, so everything is told by where it points, how high it stands, and when. Give it one part that looks (a shade, a drawer, the lights) and let that part go first.
- It keeps its build: it can only do what its joints, hinges and springs allow, and weighs what it weighs. That is the charm. Bending a rigid arm is cheap.
- Study the thing itself (how it squeaks, sinks, swings back when pushed) **and** an animal of the same temper and size (a sparrow, a puppy) for the order and the pauses.
- One clear want and something to want it from: what it looks at stays in the picture, or has just left it. Cause for every change: nothing swings round to sulk by itself.
- Read [machine](../../experts/motion/machine.md) for the build, [acting](../../experts/character/acting.md) for the mind, [travel](../../experts/motion/travel.md) for hops. Steps 5 to 7 below fall away; steps 1 to 4 and 8 stay.

## Order of work

1. **References first**: photos from the front, the side and the hands, and real footage of it doing the same thing, or living at all, timed. Write down proportions
   (head to body, arm to leg, eye spacing) and what it does **between** the big actions.
2. **The rig**: bones, joints and handles at true size; the movement is built on it bare ([motion](../../experts/motion/README.md), "The order"). Then a rough body, one skin over all, good enough to read in grey. Its whole range of movement ([character](../../experts/character/README.md)).
3. **The performance, in grey, until it is alive** ([motion](../../experts/motion/README.md), then [acting](../../experts/character/acting.md)). Props are there from the start, as plain shapes at true size.
   Nothing below starts before `move.audit` passes and a stranger calls it alive.
4. **Contact**: fingers close on the prop, the prop changes owner on the exact frame, what it touches gives way.
5. **The body for real**: flesh, face, hands and feet as their own work, corrective shapes where a shoulder, a hip or a cheek folds. Check the clay from four sides beside the photos. Run the performance again.
6. **Eyes**: a wet cornea over a deep iris, a lid with thickness, a tear line, a catch light from the film's key.
7. **Skin and fur**: light passes through ears and nose; fur as hair curves with direction, clumps and flyaways, short on the face, long on the
   shoulders, denser at the outline. Light from the side or behind, or it is a grey mass. Hair moves with the body: a check at speed, not in a still.
8. **Shots**: 2 to 5 seconds, close for the small acts, wide for the big ones. The performance goes on across the cuts as if nobody had cut it.

## Check

- Side by side with real footage of that animal: proportions, the way it sits, the speed.
- The banana only gets shorter. The peel that leaves the hand is the peel that lands.
- Every frame at a cut: fingers through the prop, fur through the bench, eyes that look at nothing.
- A stranger names the species from one still.

## Red flags

| Thought | Reality |
|---|---|
| "Spheres and a fur texture will pass from far" | They do not. Bones, flesh, one skin, real hair curves. |
| "It moves all the time, so it is alive" | Uneven: bursts, looks, small jobs, a held breath. But no part ever freezes, and nothing waits for its turn. |
| "The fur hides the body" | Fur follows the body. A wrong shoulder is a wrong monkey. |
