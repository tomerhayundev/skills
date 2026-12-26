# Ceramic: raw, fired, glazed

For anything made of clay: tableware, vases, tiles, sanitary ware, handmade pieces, figurines. Form and size come from the user's piece or files; this is about making it read as fired clay.

## Find out about this piece
How was it made (thrown, slip cast, pressed, built by hand)? Each leaves its own marks: finger rings, a mould seam rubbed down, flat even walls, an uneven rim. Which body (white, stoneware with iron specks, red)? Which glaze (gloss, satin, matt, none), and where does it stop? The user's photos and drawings win over all of this; when a detail repeats round the piece, count it and check its symmetry on a straight view.

## What the eye reads as ceramic
- A **pale, lit body under a thin clear coat**: two layers. One soft wide gleam over a grey body reads as brushed metal.
- **Glaze is a liquid that stopped**: thin and warmer on edges and rims, thicker and deeper in colour in hollows, a rounded lip where it ends, bare clay on the foot ring.
- **Edges are soft** (radius 0.5 to 2 mm), walls have a thickness that shows at the rim.
- Slow unevenness in the gloss, small specks, a rim that wavers by a fraction of a millimetre. Handmade asks for more, factory ware for less.
- **Joined parts are one piece**: a handle melts into the wall (`props.fuse`).

## Build
| State | Look | Call |
|---|---|---|
| Wet clay, slip | dark, shiny, smooth, runs | `kit.cast` |
| Raw dry clay | matt, dusty, no gloss at all | `cast.raw_to_glaze` before |
| Fired, unglazed | matt, fine tooth, a little warm | roughness .78 to .85 |
| Satin or stoneware glaze | specks, soft gleam | `shade.ceramic` (`thrown`, `lip`) |
| White gloss | body white, coat mirrors | `shade.porcelain` with `light.rig_white_glaze` |

White is about `#E9E6DF`, never `#FFFFFF`. Light it by [studio](../lighting/studio.md), "White glaze"; in a room by [place](../lighting/place.md).

## In motion
Clay is poured, set, unmoulded, dried, glazed, fired: the change from matt to gloss is an event by itself ([reveal](../camera/reveal.md)). It never bends or squashes once dry. When set down on a hard surface it touches with its foot ring, one side first, and rings.

## Check
Ask a cold viewer what it is made of. "Metal": the reflection does the lighting. "Plastic": edges too sharp or too even, no thin glaze on the rim, one flat gloss. Look at the rim, the foot and a hollow at 1:1.
