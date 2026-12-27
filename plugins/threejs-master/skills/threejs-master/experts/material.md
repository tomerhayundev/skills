# Material: what a surface tells about itself

A surface answers four questions: what is it made of, how was it made, who has used it, what is on it now. Texture alone answers the first. Belief comes from the other three. "Nobody yet" and "nothing" are answers too: a new product is shown new, and dirt or scratches on it are an insult to the seller. Wear belongs to things with a past.

## Order
For surfaces that should read as real stuff. A drawn, ink, paper or diagram look, or a brand's exact white, takes its own exact colours and its crisp edges.

Roughness before colour. Two things of the same colour are told apart by how they shine. Vary roughness inside one surface, strongly where it was used (hands polish, dust dulls, rain darkens and smooths), barely where it is new. Then edges, then colour, then relief.

- **No knife-sharp edges.** A bevel of 0.5 to 2 percent of the part catches a line of light and says "real". `Builder.turned()` gives it to everything round.
- Base colours stay between about 0.03 and 0.8. Pure black and pure white exist in no real surface.
- Metal is 1 or 0, never between, except where paint or dirt covers it.
- Patterns are in metres on the object. A brick is a brick on every wall.
- Repeats show at a distance. Break them with a second, slow pattern of another size.

## Branches
- **Metal**: fine lines along the way it was machined, very faint relief (0.0001 of a unit), a little in the roughness. If it looks scratched or like bark, the lines are too coarse or too deep; small parts get none. It lives from the cards round it.
- **Fine grooves, one way round or along (a record, brushed or turned metal, silk, hair, a brush stroke)**: they do not mirror a lamp, they stretch it across the grooves. On a disc each lamp becomes two opposite fans of light that **stand still while the disc turns under them**. Work with the direction of the groove `T`: strength `exp(-k * dot(T, H)^2)`, a wide soft one and a thin bright one. The turning is told by the label, dust and a slight wobble. For a realistic look keep the contrast from groove to groove low and the colours nearly grey: strong rings read as a shooting target, strong colours as a rainbow. Hold it beside a photograph. Light that you add this way in a shader gets no shadows by itself: draw the shadow of what hangs over it too, for it is what says "touching".
- **Wood**: rings from an axis outside the piece, wobbling slowly along the grain, dark pores that follow it. End grain where it is cut. Then what was done to it: raw is dull, oiled is satin, lacquered lies under a clear sharp shine, painted hides the grain, weathered is grey and raised.
- **Ceramic and glaze**: a lit body under a narrow sharp shine. White on white needs a dark card for its edge. Glaze is thin on edges and thick in hollows.
- **Glass, drinks, ice, gems**: a subject of their own, `clear.md`. Short: panes and small far pieces are a dark see-through surface with strong reflections at the rim; a clear thing people came to see is traced.
- **Skin**: a map of zones, not a colour, and the zones are this person's. In light skin red where blood is near (ears, nose, knuckles) and a blue-grey jaw only where a beard is shaved; in dark skin the zones differ more in depth and in shine than in redness, palms and lips are lighter, and the highlights carry the shape. Look at pictures of the person or people meant. Light that goes through: a warm band where light turns to shade, stronger in light skin.
- **Things that glow (a neon tube, a bulb, a screen)** have a body too. Build the lamp switched off first: glass, holders, dark ends, a wire, strokes that end where real glass ends. Then light it: a pale hot core, colour towards the edge, a small halo. A line that only glows reads as lettering. Switched off it stays there as dull glass, and a screen goes dark.
- **Cloth**: a soft bright rim (`sheen`), folds that start where it is held.
- **Leaves**: light through them when the sun is behind; normals pointing out of the crown, not from each leaf.
- **Wet**: darker, more saturated, much smoother, with puddles in the low places. A height mask decides where.
- **Ground just after rain** has three states from one map: dry, damp (dark, half smooth) and standing water, with a soft shallow edge between them where the ground shows through the water. One `reflector` lies on the whole surface, also when that is a slope: tilt its target. Puddles read it sharp with a small ripple; damp ground reads it blurred and pulled out long, towards and away from the eye. Three faults of ours, each called "peeling paint" or "a hole" by a judge:
  - The roughness of the ground still bent the mirror image under the water, and tore it into blotches. Standing water covers the ground: only its own ripple bends the image, by a few pixels, more along the view than across. You must be able to tell what is mirrored.
  - Sun and leaf shadows were drawn on the water as on earth. Clear water hardly shows them: colour nearly black, and a small constant floor of light so that it never goes black.
  - The edge was a ragged fringe. Water lies level: a smooth outline, with the wide soft zone in the damp ground around it.
- **Panes and car paint in a street** need something with an edge to mirror. A soft sky alone turns glass into grey card. If no real reflection is affordable, work one out in the shader: ground, a row of roofs of unequal height, bright sky above, bent a little across the pane, darker towards one side.
- **Water**: colour by depth, foam that is born at contact, carried, torn and gone, a wet band on what it touches. Ripples smaller than a pixel become roughness.
- **Under water**: red fades first with distance, then everything goes to the water's own colour; by day and near the surface light comes from above only, with moving nets of it on the ground and on backs, and seen from below the surface is a mirror with one bright round window overhead. Deep down there is none of that: only what glows by itself or is carried along. Fine specks drifting make it a volume.
- **Thin film, pearl, oil**: `iridescence` with thickness that changes over the surface. A little.

## Shaders in TSL
- Nodes are written once for WebGPU and WebGL2. Look for the function in `three/tsl` before writing it.
- **Read textures and derivatives outside branches.** Inside `If` they fail on WebGPU. Read the sheet once, then branch.
- One small noise sheet made at start (`grain`, 512 px, four channels) replaces most texture files and is far cheaper than calling noise functions for every pixel.
- `relief(height, far)` turns any height into light and fades out before it shimmers.
- **`positionNode` runs after instancing.** Built from `positionGeometry`, every copy lands on the origin. Built from `positionLocal`, it moves in the space of the group. To bend each copy in its own space use `bend(material, node)`.
- WebGPU allows eight vertex buffers. Pack many per-copy values into one interleaved buffer.
- A pattern finer than two pixels becomes glitter. Fade it by distance.
- **A line thinner than a pixel breaks into dashes** (wires, cracks, rigging). Never let it get thinner than a pixel: widen it with distance in `positionNode`, or by `fwidth` inside a surface, and make it fainter by the same share.
- Never set a colour in a shader from a raw hex string by hand: go through `color('#...')`, or it arrives in the wrong colour space and everything turns pale or black.
