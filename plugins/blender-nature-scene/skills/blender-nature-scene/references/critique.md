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
| "One material everywhere"; the same knot, crack or end twice | `proof.alike` on six neighbours; three source pictures, then tone, thickness and wear per part |
| Colours washed out | Hex passed as linear: `bm.srgb()` |
| Blown highlights | Lower power or exposure; AgX; check `bm.check()` clipped share |
| Wrong scale feel (toy-like) | Real metres; depth of field matched to the scale; lens 70-105 mm for products |
| Nothing happens | An event (brief.md) |
| Things move, stop, move, stop; one part at a time; a body that stands while its arm works | [motion](../experts/motion/README.md): built from wants in grey, `move.audit` PASS, before the look |
| Like acts repeated: same way, same angle, same pause | Another size, way and tempo each time, in runs, with something small between |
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
| Flat daylight, no shadows anywhere | The sun is on the camera's side: rake it from the side (build.md, Daylight); `bm.sun_reaches` when nothing seems lit |
| Grey, "painted-on" shadows | Sun too weak against the sky: about 15 W/m2 sun to 0.2 HDRI, angle 0.53 degrees |
| Leaf or window shadow reads as blobs | A procedural gobo plane: use `bm.leaf_canopy` (real leaf shapes in 3D) |
| A stone or brick wall looks printed | A normal map on a flat face: `bm.relief_patch` where the camera sees it; a 4k scan at its real size |
| The texture's photo shows (blur, stains, a repeat) | 2k in a close-up, a dirty scan: 4k, real size, a grade; a different offset per board or panel |
| Painted metal reads as plastic | No orange peel, one roughness: `bm.powder_coat` + `bm.smudge` |
| Seams between boards or panels glow | A bevel catching sun: a dark core behind the gaps |
| Product fused into the wall, or floating off it | A hairline (about 1 mm) gap and a contact shadow |
| Miniature look, surfaces at one distance blurred unevenly | f/2.8 close-up: f/5.6-8 |
| Too perfect a camera | Level, centred, 90 mm straight on: 35-50 mm, oblique, about 1 degree of roll, product off centre |
| White product burnt flat | Clipped pixels on it: `bm.clipped(path, box)` must say 0 (not counting glints on chrome or a lit lamp: box the white faces only); remove bounce cards that hit it; lower exposure |

## The loop

1. **Stills after each build layer**, camera locked, numbered, on one contact sheet.
2. **Board of key frames** before any long render: 35% size, low samples, every cut and every camera hand-off. For a film also a small draft clip, and `scripts/dead_ends.py` on it: no shot waits after its action is over.
3. **A cold critic**: a fresh subagent who did not build it gets the brief, the board and real reference photos
   of the same kind of shot (the user's, or found: a real product photographed in a real place; with none at hand,
   say so to the critic and trust the ranked tells more than the score), and writes per
   frame: what is seen, how it differs from the brief or the real photos, a score out of 10 for "would pass as a
   photo", and the CG tells ranked from worst. It writes like an inspection, not in adjectives. Fix the top of the
   list and run a fresh critic again; a still goes to the user only when the list holds nothing a viewer would
   call "render". On one daylight product still the loop went 5, 5, 6 out of 10, then the user approved it: each
   round removed the worst tell (flat sun, blob shadows, a flat wall, a miniature focus), not the easy ones.
   **Mix real photos into the critic's set, unnamed.** Scores alone mislead: in blind mixes, retouched real product
   photos got 6.5 to 8.5, never 10. The bar is therefore the real photos' mean in the same set, and the useful
   answer is "photo or render, how sure", with the reason. Show the critic pictures only, never which are yours.
   One critic moves by about a point between sets, so compare inside a set, never across two.
   **Movement: also judge in pairs.** Give the new and the last version the same sheets, name them A and B by the toss of a coin, keep the key outside the folder the judge gets, and allow "equal". Ask part by part
   (the act itself, body and feet, looks, the big move, after it, variety) with frame numbers as evidence. A single score hardly moves while a film is weak: four clearly different versions of one clip all got 3.5. The pair says whether
   the last change helped; the list says what is next. If a mend is not noticed, it is usually too small to see at the size of the film: make it larger, not finer. Then the score against the real thing says how far there is to go.
4. **The final**: look at every delivered still at its delivery size and at 1:1 on thin details (water, edges,
   text); look at the clip's contact sheet and play the clip; check every cut frame.
5. **Numbers beside the eyes**: with a reference from the same camera `proof.tiles` (the worst patch first) and `proof.materials`; built from many pieces `proof.held` and `proof.alike`; a camera that travels `proof.clear` and `proof.detail`; anything that moves `move.audit`. `bm.check(path)` (mean, black share, clipped share), IoU and edge offsets for a
   matched photo or an AI pass, tone ratios against the reference photo (object to wall, shadow to light).
   "It matches" is written only with the numbers, measured on every edge, never one side.
6. **Honest verdict**: a shot you see as weak is not shown with its weaknesses listed: fix it first. If a shot
   is only "fine" after the loop, say so with the one change that would lift it. Do not offer an option you would
   not choose yourself.

## When the user gives notes

Their direction beats the critic's. Write the lesson down beside the scene script the same day (a short line in
the project's notes), so the next scene starts from it.

## Measure it against real photographs

A critic says what looks wrong; numbers say what is off in every picture at once. When the user has real photos (their
shop, their last shoot) or you hold any set of real product photos, run

    python scripts/photo_stats.py <folder or files of real photos> --ours <your stills>

(needs numpy and opencv, any Python). Look at the medians: noise, colour noise, lightness of the brightest 1%, spread
of hue, detail at each size. A row that is off by more than a third is a fault of the finish or the light, not of one scene.
Without real photos compare with these medians from eleven real studio and daylight product photos: noise 0.12,
colour noise 0.05, brightest 1% at 95 of 100, middle tone 63-92, finest detail (d.5) 2.2, next (d1) 3.2. Dark moods
have a lower middle, never grey whites.
