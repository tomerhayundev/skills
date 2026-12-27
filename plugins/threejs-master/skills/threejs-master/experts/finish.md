# Finish: the last ten percent, and never the first

The picture has to be good with all of this off. Look at it plain (`?pass=plain`) before adding anything. `finish(stage)` alone therefore adds no look: no glow, no dark corners, no push of contrast or colour, only contact shade, smoothing and the faint grain that hides steps. Everything else you ask for by name, because this scene wants it.

## In the kit
`finish(stage, options)` gives each tier what it can pay for, with the same grade in all.
- **high**: a light first pass (depth, normals, movement), contact shade at half size, smoothing over time, glow, grade.
- **mid**: multisampling, glow, grade. **low**: straight to the screen.

Multisampling and smoothing over time exclude each other; the first pass must have no samples, or WebGPU refuses it. Smoothing over time takes the camera's view offset for itself, so do not use `setViewOffset` for layout.

## Each effect has a job and a limit
| Effect | Job | Too much |
|---|---|---|
| contact shade | things touch and corners close; only the sky's share gets darker, never the sun's | grey halos round everything |
| glow | what is truly brighter than white spreads a little | milk over the picture; hands and faces lost |
| tone mapping | brings bright light into the screen's range: AgX soft and filmic, Neutral keeps the colours of products and drawings | applied twice: grey |
| grade | pulls all parts into the one mood you chose: cooler shade and warmer light, washed out, rich, near black and white | a filter over the picture; the same orange and blue as everybody |
| dark corners | hold the eye in the middle of a moody picture | a tunnel; dirt on a white page |
| grain | hides steps in dark skies | dirt |
| rim smear | speed | illness |
| blur of the far | a small thing seen close | a toy town |
| reflections on the screen | wet ground, polished floor, desk only | noise and missing edges |

- Smoothing over time knows how objects and cameras moved, **not how a shader moved the points**. Small sway is fine. If large shapes swim, flap or stretch in a shader, look for ghosts in motion and use multisampling for that scene (`tiers: { high: { traa: false, samples: 4 } }`).
- Glow threshold at 1 or above, on linear light, so that white walls stay walls.
- Clamp the picture before glow: one broken pixel grows into a block of light.
- Where your surfaces draw their own light in the shader, contact shade does next to nothing and costs loading time: `contact: null`, and paint the dark corners in with the light.
- Raise contact shade by its `scale`, not by an occlusion strength above 1.
- For a hero product on a phone, turn everything off but the grade and spend the pixels on sharpness.
- An impact frame (two flat colours for 3 to 5 frames) belongs to drawn styles, goes in through `after`, and is off in calm mode.

## Check
Turn each effect off alone. If nobody could say what changed, leave it off. Then look at faces, white surfaces, black surfaces and thin lines in motion.
