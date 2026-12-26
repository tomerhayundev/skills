# Performance and packaging

Decides whether it runs on their computer, and whether they can open it at all.

## The budget

Agree on the machine and the smoothness in the brief. Everything drawn must fit in one frame's time.

| Feels like | Frames a second | Time for each frame |
|---|---|---|
| Smooth game or drive | 60 | 16.7 ms |
| Acceptable slow walk | 30 | 33.3 ms |
| Film rendered to a file | does not matter | as long as it takes |

A film may use everything. A world for walking may not. Decide which it is before dressing it.

## How to make something faster

1. **Measure first,** on a quiet computer, from three fixed places in the level. Other programs using the graphics card make the
   number worthless.
2. **Find which side is late:** in the console `stat unit` shows the whole frame, the game's own thinking, the drawing thread and the
   graphics card. The largest one is the limit. Then `stat gpu` or `stat scenerendering` to see which part. `[untested: official]`
3. **Switch parts off one at a time** in one run: shadows, plants, fog, reflections, characters. The one that gives time back is
   the one to work on.
4. Change one thing. Measure from the same three places.
5. Look at the picture again. Faster and uglier is a decision for the person, not a success.

Usual suspects: many lights with shadows, layered see-through things, plants with flat cut-out leaves, wind over the whole
forest, fog with many lights, pictures far larger than the screen needs.

| Which side is late | Try first |
|---|---|
| Graphics card | Fewer lights that cast shadows, shorter shadow distance, less fog detail, a smaller drawing size with enlarging |
| Drawing thread | Fewer separate objects: join or repeat them, and hide what is far or behind |
| Game's own thinking | Fewer things that check something every frame, fewer characters awake far away |

`[untested: ours]` for this table.

## In Unreal

- 5.9 can show the agent graphics and processor cost and point to the object that causes it (performance toolsets, and a
  connection for Unreal Insights). Experimental. `[untested: official]`
- For a run without the editor, start the game with `-ExecCmds="csvprofile frames=400"`. A table of each frame's
  cost appears under `Saved/Profiling/CSV`. `[run: 2026-12-26, 5.9.0, RTX 3080]`, in the Development build.
- The finished game may draw at a smaller size than the window and enlarge the result. Check the real drawing size before
  comparing pictures or speed. `[untested: reported, 5.9 on a Mac]`
- Work inside the editor is always slower than the finished file. Final numbers come from the file. `[untested: ours]`
- One measured case, to judge others by: 60,000 placed things, 7,800 of them conifers with real needles, one sun with soft bounced light, 1920 x 1080 on
  an RTX 3080. 20 ms a frame in the middle, 29 ms at worst; the game's own thinking took 2.5 ms and the card all the rest. Fine for a slow
  walk, not for a drive. With scanned ground, stones and wind in every
  tree: 28 ms in the middle, 31 at worst; the scans cost nothing that could be measured. Another kind of place (glass, many
  materials, a long view) costs otherwise: measure your own finished corner. `[run: 2026-12-26, 5.9.0, RTX 3080]`

## The finished file

1. Package **early**, at the grey stage, and again after each large step. Problems found on the last day are the expensive ones.
2. **Can this computer package it?** Without Visual Studio it can only when the game uses exactly the engine's default set of code
   plugins. One extra code plugin (vehicles, for example), or a default one switched off or marked editor only, and the packager asks for a
   compiler and stops with "Platform Win64 is not a valid platform". Try it in the first hour, on an empty level. `[run: 2026-12-26, 5.9.0, RTX 3080]`
   - Needs a plugin with code: the person installs Visual Studio's C++ parts, or the result is a film instead of a file.
   - Needs only a plugin's models and materials: put a plugin of the same name in the project with the content and no code. The paths
     stay the same, so nothing has to be reconnected. `[run: 2026-12-26, 5.9.0, RTX 3080]`
   - After a failed try, delete the project's `Intermediate/Source`, or it counts as a code project from then on. `[untested: ours]`
3. Only things the level refers to are packed. Anything found by name in code must be listed in the packaging settings.
   `[untested: reported, 5.9]`
4. **Send the Shipping build, never the Development one.** The Development copy listened on a network port on every address and carried the
   agent's connection plugin; the Shipping copy opened no port and was a quarter smaller (683 MB against 895). Use Development only to
   measure, and look at the open ports of the copy you send. `[run: 2026-12-26, 5.9.0, RTX 3080]`
5. Read the package log for materials that fell back to the default. The program can say it finished well and still hold them. `[untested: reported, 5.9 on a Mac]`
6. The first package of a forest took 4 minutes, the next ones 1.5. There is no reason to leave it for the last day. `[run: 2026-12-26, 5.9.0, RTX 3080]`
7. Open it as they will: copy the zipped file to another folder, unpack it, double-click. Play from start to end.
8. Tell them its size, what computer it needs, and that Windows may warn about a file from an unknown maker.

## Checks that can fail

- [ ] Frame time from the three places, written down with the date and the computer.
- [ ] The worst place is inside the budget, not only the average.
- [ ] Ten minutes of play: memory does not keep growing.
- [ ] The packaged picture beside the editor's picture, same spot: equal.
- [ ] It started on a computer, or at least a folder, that never saw the project.
