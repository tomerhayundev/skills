---
name: threejs-master
description: Use when someone asks for anything three-dimensional that lives in a browser, in any language - a 3D world, town, landscape or room to walk, ride or fly through, a browser game, a 3D character or creature, an anime or cartoon fight, a product that turns or comes apart on scroll, a drink, bottle or dish that looks good enough to taste, a 3D hero or background, particles, fire, water, smoke, shaders, WebGL, WebGPU, TSL, GLSL, physics, loading a GLB, or a three.js or react-three-fiber scene that looks fake, stutters, heats the phone or shows black, as in "make a little town I can cycle through", "make my product spin when you scroll", "my three.js scene is slow" or "תעשה לי משחק תלת-ממד בדפדפן".
---

# three.js master

Real-time 3D in the browser that people believe, enjoy using, and can run on their phone.
**Version 0.1.4, BETA.** Written against three.js 0.188 (r188). Check the installed version first: `references/api-r188.md`.

What beta means here, and what to tell the person when it touches their ask: speed was measured on a desk card only, never on a real phone; a drawn face made in code is good from the front and still weak in profile and with the mouth open, and a fist filling the picture is weak too; realistic people need a model file; the sounds were never judged by ear. In blind tests on three subjects, work made with this skill had the better light and materials and still did not win reliably. So look at the result yourself, harder than usual.

Two enemies. **The computer look**: right shapes, dead light, surfaces that say nothing about what they are, nothing answering. And **the stutter**: a picture that was lovely in a still and stands still when touched. A scene has to beat both.

The person asking is rarely a 3D expert. One raw sentence is a full brief: find the picture they have in their head, choose the rest well, and tell them in plain words what you chose. **What they asked for beats every number and habit in this skill.**

## Where to look

Read `experts/method.md` for every job. Then only the experts the job needs, usually two to four.

| The job has | Read |
|---|---|
| any scene: set-up, loop, sizes, tiers, disposal | `experts/stage.md` |
| a sun, a night, a studio, a mood | `experts/light.md` |
| surfaces, shaders, skin, wet things | `experts/material.md` |
| a sea, waves, a shore, a river, a pond, foam, spray | `experts/water.md` |
| glass, a bottle, a drink, ice, a gem, a globe or tank with a world in it; anything to eat or drink | `experts/clear.md` |
| framing, scroll stories, rides, first person, cuts | `experts/camera.md` |
| people, animals, fish, birds, robots, a face, a hand, clothes, walking, fighting | `experts/character/README.md`, then the parts it names |
| fire, smoke, sparks, magic, explosions, crowds of points | `experts/effects.md` |
| keys, touch, drag, physics, sound, a game | `experts/interaction.md` |
| towns, land, plants, rooms, anything big | `experts/world.md` |
| a GLB, a scan, a Blender file, textures, file size | `experts/assets.md` |
| the picture after drawing: glow, contact shade, grade | `experts/finish.md` |
| a look that is not realism, or a mixed one | `experts/style.md`, always as well as the subject's own expert |

| Always obeyed | |
|---|---|
| speed and loading | `references/performance.md` |
| who cannot see or run it | `references/fallback.md` |
| judging the result | `references/critique.md` |

Only the 3D is made here. A whole site belongs to a site skill, which can mount a scene from here. A film, a still or a finished model belongs to a Blender skill; its GLB comes in through `experts/assets.md`.

## The steps

0. **Say what will be judged.** One line: who uses it, on what, what they should feel or be able to do, and the one thing that must be right. Decide what a person can do in the first three seconds.
1. **Study the real thing.** Look at pictures or film of the subject, not at memory. Write true sizes, how it is built, how it moves, what light does on it, and what always gives a fake away.
   **Then see who solved it before you, and whether it is good enough.** Before writing any technique of your own (glass, hair, water, cloth, a crowd): search, open the two or three best **running**, judge their picture against the real thing, read how it is made, check the licence. Take what beats yours, build only what nobody does well. How: `experts/method.md`, "Who solved it already".
2. **Choose the budget.** Phone first unless they said otherwise. Which parts are drawn live, which are baked, which are left out (`performance.md`).
3. **Grey pass.** Right sizes, camera, one light, no surfaces. Judge it at desk and phone width. A scene that fails in grey is not saved by materials.
4. **Everything that moves, in all its states, before detail.** Hands closed and open, the door shut and wide, whole and broken. A shape detailed in one pose is built twice.
5. **Light, then surfaces, then life.** Light decides more than any texture. Then whatever tells of its life, as far as the ask has one: wear or newness, small things, wind, people, sound.
6. **Answer every act**, at once and as large as the act and the mood. In a game or a blow several senses at the same moment: movement, light, mark, camera, sound. On a product page or a diagram often one quiet movement. If the ask has nothing to do in it, add nothing.
7. **If anybody is alive in it: rig first, then the gate.** Bones for everything this being moves, the joints of its head included (jaw, eyes, lids, brows, as far as it has them), the whole act on bare bones until the check passes, and only then mass, skin and look. Before a character is shown to anyone it goes through the sheet in `experts/character/README.md`: face, expressions and hands, large, from all sides, measured, then judged by a cold critic part by part. Under 7 on face or hands it goes back to work, or is handed over with that score said first. A figure that is never seen larger than a thumbnail is judged by its silhouette and its walk alone. No other part of the scene makes up for it.
8. **Look, use, measure.** `scripts/look.mjs` opens it, uses it, photographs it and measures it. Look at the pictures yourself, at both widths. Fix the worst thing only, compare with the best earlier version by `scripts/sheet.mjs`, never go back.
9. **Hand it over.** A mount function, a poster, the calm version, the size and frame report, and what you did not check. A real phone is a real phone: say so if none was used.

## The kit

`kit/` is tested code that stands on `WebGPURenderer` and TSL and runs on WebGL2 as well. Copy the folder into the project and import what you need; `kit/README.md` lists it. Use it for what is the same every time (loop, tiers, skies, finish, particles, rigs). Never let it decide the subject or the look: its own numbers are a neutral start, and the mood is yours to set.

The kit is MIT licensed, so it may be changed and shipped in anybody's site; keep `kit/LICENSE` with it.

```js
import { createStage, studio, finish } from './kit/index.js';
const stage = await createStage(document.querySelector('#view'), (stage) => {
  const light = studio(stage, { cards: [/* yours */] }); // or sky(stage, { kind }) outdoors, or lamps of your own: experts/light.md
  const fin = finish(stage);
  // build here, add to stage.scene
  return { update(t, dt) { /* move things */ }, render: fin.render, compile: fin.compile, dispose: fin.dispose };
}, { label: 'What is seen, in one sentence' });
```

Finished scenes to read, not to copy: `examples/town` (a living world to ride and fly), `examples/fighter` (a drawn character with an effect), `examples/grinder` (a product story by scroll), `examples/tea` (a full glass, clear things inside one another).

## Red flags

| Thought | Reality |
|---|---|
| "I will write my own shader for it" | Somebody spent months on it. Twenty minutes of looking first. Our first glass was built blind and lost to a page made without this skill. |
| "It exists, so we use it" | Existing is not good. Open it, turn it, put it beside a photograph and beside yours. Most of what a search finds is worse than what you would make. |
| "I know this API" | The library changes monthly. Names were removed in the last release. Open the installed source. |
| "It runs at 60 here" | On a desk with a big card. Read GPU time, triangles and memory, then ask for a real phone. |
| "It is ready, the promise came back" | The graphics card may still be building shaders for two seconds. Wait for the card, not for the promise. |
| "More light will fix it" | Usually less, from another side. |
| "It is dark because it is cosy" | The room may be dark. The thing they came for may not: measure it (`look.mjs` prints how much is black). |
| "The example had a garden, a table, a window" | That was its own ask. Take how it was made, not what is in it. What stands behind, if anything, is decided afresh: `method.md`. |
| "More detail will fix it" | Detail on a wrong size or a dead light makes it worse. Go back to grey. |
| "I'll build the figure and make it move after" | Then every fault of the movement hides under cloth. Bare rig first, head included; `audit()` at PASS; then dress it. |
| "The character looks good" | From how far? Fill the picture with the face, then with each hand. The maker sees what they meant; a visitor sees a black blot for a nose. |
| "The critic gave it a six" | And why? Without what was better, where, and how to repair it, a score is no use (`references/critique.md`). |
| "I would give it an eight" | Your own score does not count. Ours ran three points too high. Pictures only, to somebody who has not seen it. |
| "The still looks great" | They will hold it in their hand and pull it. Use it before you judge it. |
| "I will add glow" | Glow shows what is bright. It does not make a thing bright, and it hides nothing. |
| "The phone version is the same, smaller" | It is another frame: other lens, other distance, words elsewhere. |
| "The copy says it, so the scene need not show it" | People believe the picture. Every stop shows what its words say. |
| "No errors, so it works" | A figure can stand 200 metres away at the origin without one error. Look. |
| "I added a lot, it must be better" | Put it beside the last best version, blind. Keep the winner. |
