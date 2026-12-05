# Critique: seeing it before calling it done

## What betrays CG, and the fix

| Symptom | Fix |
|---|---|
| Perfect razor edges | Bevel 0.3-3 mm, smooth by angle |
| Surfaces too clean and even | Fine bump, slight tone variation, wear where hands and water go |
| Object floats | Contact shadow: a soft key not too high, a little ambient occlusion, a floor that receives shadow |
| Flat light | Key-to-fill ratio of 4:1 or more, a rim, a wash on the backdrop |
| Glossy or metal renders black | Give it something to reflect: a studio HDRI or emissive cards |
| Pure white or black materials | sRGB 30-240 |
| Colours washed out | Hex passed as linear: `bm.srgb()` |
| Blown highlights | Lower power or exposure; AgX; check `bm.check()` clipped share |
| Wrong scale feel (toy-like) | Real metres; depth of field matched to the scale; lens 70-105 mm for products |
| Nothing happens | An event (brief.md) |
| Robot camera | Ease in and out; fewer keys; arcs, not straight lines through space |
| A black frame mid-move | The camera passed through geometry: check every hand-off on stills |
| Banding in dark gradients | Grain bump or 16-bit |
| Water like glass, sticks or marbles | motion.md, liquids |
| Part of the subject cut by the frame edge mid-move | Check first, middle and last frames; `bm.frame` with a bigger margin, or a smaller move |
| A colour cast over everything (sepia, green) | Stacked warm sources or a coloured HDRI; one warm source, neutral fill; `bm.check()` `cast` |
| A white or pale body reads as a flat cut-out | A gradient card, a darker side, exposure set on the body |
| Steam or smoke reads as a grey column | Thin wisps in focus, or leave it out |
| Magenta patches | A missing texture: `bm.qa` lists it; relink or pack |
| Mushy, plastic detail | Over-denoised: more samples, lower noise threshold, denoise quality High |
| Product floats or cuts into the floor | `bm.qa` reports the lowest point; snap it to the floor |
| Everything blurred but one plane | Depth of field too shallow for a product: f/4-f/8 |
| Rectangular hot spots on glossy surfaces | Bare area lights: use large gradient cards hidden from the camera |

## The loop

1. **Stills after each build layer**, camera locked, numbered, on one contact sheet.
2. **Board of key frames** before any long render: 35% size, low samples, every cut and every camera hand-off.
3. **A cold critic**: a fresh subagent who did not build it gets the brief, the board and the reference photos
   (if any), and writes per frame: what is seen, how it differs from the brief or the real photo, what betrays
   CG, and a score out of 10. It writes like an inspection, not in adjectives. Fix what it finds, then render.
4. **The final**: look at every delivered still at its delivery size and at 1:1 on thin details (water, edges,
   text); look at the clip's contact sheet and play the clip; check every cut frame.
5. **Numbers beside the eyes**: `bm.check(path)` (mean, black share, clipped share), IoU and edge offsets for a
   matched photo or an AI pass, tone ratios against the reference photo (object to wall, shadow to light).
   "It matches" is written only with the numbers, measured on every edge, never one side.
6. **Honest verdict**: if a shot is only "fine", say so to the user with the one change that would lift it.
   Do not offer an option you would not choose yourself.

## When the user gives notes

Their direction beats the critic's. Write the lesson down beside the scene script the same day (a short line in
the project's notes), so the next scene starts from it.
