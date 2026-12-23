# Product pictures

For a page that sells or shows a thing the business makes. The pictures carry such a page: a good layout around weak
pictures still reads as cheap. Decide the source of every product picture before laying out the page.

## Which source

| The business has | Use |
| --- | --- |
| Good photographs: sharp, clean light, the whole product | the photographs. They beat every render; nothing here replaces them. |
| Photographs that are weak or do not match each other, and nothing else | the best ones, one crop and one ground for all, and say plainly in the handover which shots to take again |
| Its own 3D or CAD file (.glb, .stl, .step, .blend), or packaging artwork with exact measurements and photographs to check against | rendered pictures, by the rules below, when no good photograph exists or a needed view is missing |
| None of these | what exists and visible placeholders. Never a made-up product, never one shaped from a description. |

A render is a picture of the business's own product, true in shape, colour, label and number of parts. A visitor who
orders must get what the picture shows. The owner sees every rendered picture beside a photograph of the real thing
and says yes before the site is called ready; until then it is listed as "not approved yet" in the handover.

## Making them

Rendering needs Blender and a skill that drives it (such as blender-master, when it is installed). Look for it in your
skills first. When it is missing, say in one line what it would add, and build with the pictures that exist: the site
never waits for it.

Hand it one order for the whole site, not one ask per picture, so that all the pictures look like one day's shoot:

| Line of the order | From |
| --- | --- |
| Product | the business's file or measurements, the label artwork, the photographs to compare with |
| Ground | the token colour of the section it stands on, as a hex value, or a place from the brief's `ownThings` |
| Light | one side for the whole site, soft or hard from the first feeling; by surface: metal and gloss need something to mirror, glass needs edges, matte needs a side light |
| Lens | one for the set (85 to 100 mm for a bottle, a jar or a box), camera at the product's own height |
| Shots | a short list with a job each: the first screen, the plain view for a grid, one close detail that proves the quality, one in use or in its place |
| Shape and space | the exact ratio of each slot at both widths, and where the words go: "4:5, product in the lower 60%, top third calm" |
| Files | PNG at twice the size it is shown; the build makes the WebP. A clip only when something really changes in it |

- **The first picture has a place, when the brief has one.** An outdoor bottle stands on a stone in the low sun, a mug on a
  morning table: the place says in a second what a plain ground needs a paragraph for. Plain grounds are for grids, sizes
  and details. Offer the owner the plain version too.
- **The place goes on down the page.** One outdoor hero over plain grey sections reads as two sites: one more picture in
  the same place further down, from another distance, not the same blur closer.
- **Close-ups prove the material**: coating grain, a thread, a seam, the inside, the base. A close-up with nothing to
  see, or a plain back, is cut.
- **A phone crop is its own shot.** A wide hero cut to a phone loses the product or the calm area. Order both.
- **Blend with the page.** A studio picture on the page's own ground must match it: sample the picture's corner
  against the token, and fade or re-render when a box shows.
- **Words stay in HTML**, never rendered into the picture, except what is printed on the product.

## Before a picture goes on the page

1. Look at it at the size it is shown and at 1:1. Label straight and readable, nothing floating, no burnt white.
2. Beside a photograph of the real product: same shape, same colour, same parts. Any difference is fixed or dropped.
3. The blind check: put the rendered pictures in one folder with three or more real product photographs of the same kind
   of shot, neutral file names, and give a fresh sub-agent the pictures only: "For each: photo or render, how sure, what
   gives it away, a score out of 10." Compare inside the set. Fix the first thing it names, once or twice. With no
   photographs at hand give it the renders alone and trust the faults it names, not the score; with no sub-agent, look
   yourself at 1:1 and write the list. Say in the handover which of these was done.
4. A picture that clearly falls behind the real ones is not used large: use it small, as a plain view, or not at all.

Renders do not finish the job: buyers trust a real object in a real hand. In the handover ask the owner for one phone
photograph of the product in use, and say where it goes.

Compression comes last: the first picture at most 250 KB, others at most 150 KB ([visual system](visual-system.md), section 8).
