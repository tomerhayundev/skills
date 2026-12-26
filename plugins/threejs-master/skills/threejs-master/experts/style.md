# Style: a layer over the subject, never instead of it

An anime fighter still has a pelvis, weight and a grip. Learn the subject from its own expert first. Style then decides how each of these dials is set. Set all of them, in one direction. **Mixed dials look cheap**: drawn faces under realistic skin, a cartoon tree with a photographed bark.

| Dial | Realistic | Drawn (anime, comic) | Toy or clay | Low, flat |
|---|---|---|---|---|
| Shape | measured | cleaned: long clear curves, big against small | round, thick, no thin parts | few planes, each one meant |
| Surface | wear, pores, dust | flat colour, one or two tones | soft, faint prints | one colour a plane |
| Shading | true falloff | steps with a clean edge, shade is a colour | wide and soft | by facet |
| Line | none | round the form, thinner far away; a dark colour with coloured work, black with ink | none | none |
| Hair, leaves, smoke | many fine things | locks and clumps with a drawn outline | lumps | blocks |
| Eyes | wet, lid shade, one main light | large drawn iris, big highlight | beads | dots |
| Time | every frame | body on 12 a second, effects and camera on every frame | on 12, slightly uneven | every frame, snappy |
| Effects | thin, see-through, lit | solid shapes with a hot core that are eaten away | cotton, paper | simple solids |
| Light | many soft sources | one sun, one shade colour, a rim | one big soft lamp | one sun, much sky |
| Camera | lens, focus, weight | fast swings, wide lens close in, held stops | macro, shallow | long lens or straight down |

The four columns are four common corners, not the list of styles. Pixel, paper cut, wood print, watercolour, blueprint, neon wire, puppet, an old console, a painter's hand: write a column of your own, dial by dial, from three real works. Inside a column too the traditions differ (a gentle children's drawing has neither fast swings nor a rim light).

## How to work in a style
1. Name three real works or traditions of the style and write what they share on each dial. Take the rules, never the design of a known character.
2. Finish **one still frame** in the style before animating anything: body, ground, sky, effect, together.
3. Check the frame small. A style lives from its silhouette and three or four colour groups.

## Drawn style with the kit
`ToonMaterial`, `outline()`, `ink`. The condition is that everything visible shares one `ink`: one shade colour, one edge, one rim side.
- Shade is a **colour**, multiplied over the surface: violet under a warm sun, green under leaves, whatever the place gives. The kit starts with a violet; set `ink.shade` for yours. Grey shade over coloured surfaces looks dirty. In a black and white drawing, shade is black, or dots, or hatching.
- The line is the same body, inside out, pushed out along its normals. If a part turns black, its triangles face the wrong way. If the line tears at sharp corners, smooth the normals there.
- Point lights fall in bands, so a flame visibly steps across the body.
- A drawn face is a drawing on a **well shaped** head: sockets, cheekbones, a small nose and a jaw that opens in the shape, lids, brow and mouth on a canvas. Its shade comes from calm normals and a light of its own. All of it in `character/face.md`; no drawn face without reading that.
- A flat thing that is lit from both sides (grass, a leaf) takes the ground's normal, or half the blades go black.
- Drawings with ink and flat colour want hard clean edges: multisampling on, smoothing over time off, no contact shade.
- Separate parts that must read as separate. Two trouser legs melted into one shape become a skirt.

## Realistic style
Everything in `light.md`, `material.md` and `finish.md`. Its test is the opposite: nothing perfectly sharp, nothing perfectly alike, and as clean or as worn as this very thing is on the day it is seen. A new phone is spotless and still real; its realism is in the edges, the reflections and the light.
