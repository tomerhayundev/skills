# Speed: 16 milliseconds, everything included

## The budget
60 pictures a second leave 16.7 ms; the browser takes some. Aim at **10 ms on the card and 4 ms on the processor, on the weakest device you promise**. A desk card is 5 to 15 times faster than a middling phone: 3 ms here can be 30 there. Phones also slow down when warm: measure after three minutes, not after three seconds.

Starting points, to be corrected by measuring:

| | Phone | Desk |
|---|---|---|
| draws | under 120 | under 500 |
| triangles | under 500 k | under 3 M |
| pixel ratio | 1.5 | 1.75 |
| memory on the card | under 150 MB | under 500 MB |
| lights with shadow | 1 | 1 to 2 |
| script, compressed | under 400 kB for the scene | same |

## Which side is slow
Halve the pixel ratio (`?ratio=0.5`). Much faster: the card is drawing too many pixels (shaders, see-through layers, effects). No change: too many draws or script (look at `cpu`), or too many triangles (look at the far view).

| Slow because of | Do, in this order |
|---|---|
| pixels | lower the ratio; fewer see-through layers; cheaper far shaders; drop contact shade, then glow |
| draws | bake together (`Builder`), instances (`Scatter`), `BatchedMesh`, fewer materials |
| triangles | levels by pixels on the screen; no small parts in the shadow pass |
| script | no new objects in the loop; not every thing every frame; workers for building |
| hitches | shaders built late (see below), garbage, big uploads in one frame |
| memory | texture sizes, KTX2, disposal |

**Count how often the scene is drawn.** Every shadow ring and every mirror draws it once more. In a street with several shadow rings and a wet road, most of the draws can be for pictures nobody looks at directly.
- Small things cast no shadow, thin things only near by. Compare two pictures: in our street nothing could be seen of the difference.
- **A mirror looks at stand-ins**: the same shapes on a layer of their own, one plain material, no lamps, no shadows, with a sun and a sky worked out in one line. Drawn with the real materials, a mirror also doubles the shaders to build. With thinner meshes, 8.5 million triangles became 4.7 and the picture looked the same.
- Take care that the stand-ins get some sky light, or every shaded side mirrors black.

Keep updating a shadow only when something in it moved. Do not `traverse` in the loop. Do not read pixels back from the card in the loop.

## Loading
Measured in order: first words, first picture, first answer to a touch. The page is useful before the 3D is.
1. Poster in the HTML, 20 to 80 kB, the same frame as the scene's first one, so the change is not seen.
2. The scene's script is loaded after the words, and only when its place comes near the screen. three.js alone is about 330 kB compressed with the kit.
3. **Every material with a node graph of its own is a shader of its own**, and building them is most of the wait: a room with one graph for each thing took 45 s to its first picture, and 7 to 9 s after one shared light function, one loop over the lamps and still things baked into few meshes. Share the graph, and let colour and roughness come from the material, a vertex colour or a table.
4. Shaders are built under the poster, hidden things too, and the card is waited for (`stage.md`).
5. Big things come in later, in the order they will be needed.

A number for "ready" that ignores a frozen page is a lie. `look.mjs` waits until the poster is gone and then prints the longest pause in the next second and a half; it should stay under 50 ms.

## Measuring
```
node scripts/look.mjs http://localhost:5173/ --out shots --sizes desktop,phone --do "wait 1; shot start; key KeyW 2000; shot riding; drag 0.5,0.5 0.8,0.5 600; shot turned"
```
It prints time per frame, card, processor, draws, triangles, memory, sideways scroll and every error. `?meter` shows the numbers in the page. In headless Chrome the frame time is not bound to a screen; read `gpu` and `cpu`, not the rate.
- Phone width on a desk tells about framing and touch, **never about phone speed**. Say so in the report. Ask the owner to open it on their own phone with `?meter`, or use remote debugging.
- A development server reloads open pages when any page's file changes. Do not edit while a measurement runs, or the picture shows another moment than you think.
- Nothing else heavy may run on the machine while you measure, and measure one page at a time.
