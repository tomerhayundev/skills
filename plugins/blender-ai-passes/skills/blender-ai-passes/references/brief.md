# The brief: from a raw ask to a shot

Users type things like "3D video of my lamp for Instagram". Turn it into a brief yourself; never send the
structuring back to them.

## Destination sets the format

| For | Size | Rate, length | Notes |
|---|---|---|---|
| Feed post, still | 1080x1350 (4:5) or 1080x1080 | - | The product fills 60-75% of the frame height alone in a studio, 45-60% in a set |
| Reel, story, short | 1080x1920 (9:16) | 30 fps, 6-15 s | The subject spans 55-75% of the frame's width (`bm.frame(cam, objs, margin=1.3-1.6)`), a little below the middle; keep text and the subject out of the bottom 20% and top 12% (app chrome); nothing of the subject cut by an edge at any frame of a move |
| Shop product page, a loop | 1080x1080 (1:1) or 1080x1350 (4:5), as the shop's gallery crops | 30 fps, 6-10 s, seamless | The product spans 60-75% of the width at every angle of the turn (`bm.frame(cam, objs, margin=1.25-1.4, turning=True)`); a light, unclipped background (`bm.check` says ok); an event beyond the turn (an item set in, the light crossing the grain) |
| Site hero, film, presentation | 1920x1080 (16:9), 3840x2160 for big screens | 24 or 30 fps | A loop for a site: last frame = first frame |
| Ad, banner | the platform's sizes | - | Make the master at the largest, crop the rest from it |
| Print | 300 dpi at print size (A4 = 2480x3508) | - | 16-bit PNG or TIFF |
| An image or video model's input | the model's size and grid (often ~480p-720p, frames 4k+1, 16 or 24 fps; ~5 s per clip for open models, 10-25 s for hosted ones that take a reference clip) | - | See ai-handoff.md |
| Web or AR viewer | GLB, 1K JPEG textures, under ~5 MB (3 MB for phones and AR) | - | See ai-handoff.md, GLB rules; `scripts/check_glb.py` before delivering |
| 3D printing | STL in millimetres, watertight | - | No textures; check manifold and wall thickness |
| Game engine | FBX or GLB, Y-up or as the engine wants | - | Apply transforms, real scale |

## The event comes before the camera

A render of an object that just sits there reads as flat, however good the light. Every shot needs a change the
viewer sees in the first second:

- It **builds**: lines draw and fill into a solid, parts fly in and lock, layers print upward.
- It **opens or cuts**: a lid lifts, a cutaway reveals the inside, an exploded view separates and returns.
- It **acts**: water starts, a lamp switches on, liquid pours, the light sweeps across a glossy face.
- It **turns real**: the render becomes the real photo or footage in the same place, same size (the strongest
  ending when real footage exists).
- It **travels**: the camera moves through the scene at the object's scale, not round it in a void.

Find the event in what the product does or is made of (its material, its process, its use). A shape that only
looks similar, with no link to the product, is a trick, not an idea.

## Write the move in one sentence

"Starts low and close on the spout, rises with the first water, slows as the jet peaks, ends wide on the bowl
with the water still moving." If you cannot write it, the shot is not ready.

## The brief, five lines

1. What the viewer must see (one thing).
2. The event and its cause.
3. The move, one sentence; the cuts if more than one shot.
4. Format and length; the look (light, backdrop, mood) from the brand's own site and colours.
5. What is real footage and what is rendered; which files are the truth.

## Beats for clips

For anything over ~5 s, list beats with times (`0.0-1.2 s: lines draw upward; 1.2-3.0 s: fill rises; ...`),
cut on the music's grid when there is music (at 120 BPM a beat is 15 frames at 30 fps), and let each shot start
where the eye was at the end of the last.

When the user brings a storyboard (a numbered grid of panels, sketched or made with an image model), turn it into
this beat list first: one line per panel with its time, framing and move, the characters in it, and what changes.
Show that list before building; then build the cameras from it, not from the pictures. For an action shot whose
shape is hard to describe, offer to make such a grid from the brief (6-12 panels) as the first step.

## The surround is the user's taste

Materials and objects round the product (a door, a frame, a table, a wall, a handle) are design calls, not
physics: one user rejected a wooden frame, then a wooden door twice ("just not wood"), a lever handle that
reached the product, and a white casing beside a white product. Before building the surround, offer two or three
material directions in one line (or as quick stills) and let the user pick, or ask. Two rules hold whatever is
picked:

- **Contrast**: the product must separate from what is behind it in tone or colour (a white product on a dark or
  mid-tone surface, never white on white).
- **Room round it**: real sizes for the surround, and nothing crowding the product (a frame that looks tight round
  it, a handle that reaches it). Placement where the real thing goes, as the real thing hangs or stands.

## Backdrop choice

Render the same frame on three or four backdrops (a light neutral grey, a warm cream, a dark one, one brand
colour) and let the user pick, or pick the one that separates the product best. Light grey is safe for a shop picture; in a film the mood of the ask chooses.
