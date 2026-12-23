# Build: modelling, look development, light and camera

Build in the layer order of SKILL.md Step 3, camera locked, a quick still after each layer. Values below are
starting points measured on real projects; judge every one by eye against the reference photo.

## Model

- Metres, real size: a mug 0.09-0.10 m, a vase 0.2-0.35 m, a chair seat 0.45 m, a door 2.0-2.1 m, a ceiling 2.6 m.
- Bevel every hard edge (`bm.bevel(ob, width, segments)`): 0.3 mm on thin metal, 0.5 mm on fine facets, 2-3 mm on
  furniture and blocks. Light catching an edge is the cheapest cure for the CG look.
- Smooth curved surfaces (Subdivision + smooth shading); a faceted sphere in a close-up gives it away.
- Turned shapes (vases, bowls, bottles, lamps): a profile spun with a Screw modifier. A file with a seam the real
  object lacks can be rebuilt this way from its cross-section.
- Booleans: EXACT for static cuts; delete vertices instead of boolean-cutting thin transparent shells (glass walls
  vanish).
- Build every part properly even if it will be hidden: an exploded view or a new angle will expose it.
- Group objects in named collections (`bm.collection("STAGE")`): ASSET, STAGE, LIGHTS, CAMERA.
- A product in a real place sits as the real one does: a wall-hung piece with a hairline gap (about 1 mm) behind
  it, so a thin contact shadow shows; never fused into the surface, never floating off it. The surround at its
  real sizes (a door frame 15-25 cm wide, a jamb 15-30 cm deep), never scaled to the product, and never tight
  round it.
- Add the small real parts a place has: a door's rubber seal in its shadow gap, the gap itself, a step in a
  casing, a joint line. Their absence is what makes a set read as a model.

## Base colour and surface

- Colours from the brand or a raw photo of the real object, converted from hex with `bm.srgb("#a8cbd8")`.
  Measure local colour on the photo (a crop of the part), not the whole frame's average.
- Never pure white or pure black albedo: keep sRGB 30-240. White ceramic is about `#E9E6DF`, not `#FFFFFF`.
- The ingredients that make a plain surface real: a fine bump (noise at scale 300-900, strength 0.1-0.35, distance
  0.2-0.3 mm), a slight low-frequency tone variation (a few percent), direction where the process left one (brush
  strokes running up a face: stretch the noise along that axis), and wet/dry or worn/clean boundaries where
  physics puts them.
- Library textures: colour as sRGB, everything else Non-Color; OpenGL normals; scale the mapping to real size.
- **Roughness variation** is what breaks a perfect CG reflection: a smudge or noise texture through a Color Ramp
  (stops close together for contrast) and a Multiply as the amount, into Roughness. Broad and low-contrast plus a
  few fine marks; it should show at grazing angles and never become the subject. Fingerprints and handling marks
  live in roughness, not colour.
- **Repeated objects must differ**: Object Info > Random into a slight hue, value or rotation change, so twenty
  pebbles or cans are not twenty copies.
- Close-ups need real displacement or bump on the geometry; a normal map alone goes flat at grazing angles.
  For a scanned wall (stone, brick, plaster) in raking light: `bm.relief_patch(name, x0, x1, z0, z1, y,
  height_map, size_m, depth=0.015, step=0.004, mat=...)` builds a subdivided grid only where the camera sees it,
  displaced by the scan's own height map, UVs in metres over the scan's tile size; give it the same scan as a UV
  material (`bm.image_material(..., scale=1.0, uv=True)`, same grade). The rest of the wall stays a flat box with
  the scan box-projected at `scale=1/size_m`.
- Scanned textures at their real size (`scale` = 1 / the metres one tile covers; the library page says it), 4k
  for close-ups (2k reads blurry and the source photo starts to show). Grade out stains and tints
  (`grade=(hue, saturation, value)`) rather than accepting a dirty scan, and raise `normal_strength` (1.2-1.6)
  when the scan reads flat. Reject a scan that is more worn than the real material: a rusty plate is not a fresh
  powder coat.
- Repeated parts cut from one texture (boards, panels, tiles): each its own `offset=` and a value a few percent
  apart, or they read as one picture. Dark seams between boards come from a dark core behind the gaps; a bevel
  on each board catches the sun and makes the seams glow.
- Painted and coated metal (frames, railings, fixtures): `bm.powder_coat(name, base)`, a visible orange peel,
  slight tone drift, thin coat; then `bm.smudge(mat, amount=0.08)` for hands and weather in the roughness. A
  smooth single-roughness coat reads as plastic.
- Wear only where it would happen: a couple of real scratches and soft edge wear catch the light; automatic grime
  on every edge looks fake.
- Chipped edges for close-ups of stone, concrete or old wood: `bm.edge_chips(ob, size=0.03, density=14,
  break_mat=<a paler, rougher version of the surface>)` on the sharp mesh, then `bm.bevel`. It knocks faceted
  chunks out of the outer edges, gathered toward the corners, many small and a few large, and leaves the edges on
  the floor alone, so the outline breaks the way shader wear never does. Tested on a 60 cm concrete step: a corner
  knock reads real at 2x; some small chips still look regular, so keep the count low and look at 1:1. Not for a
  clean product, and not at a distance, where chips read as noise.

## Material starting points (Principled BSDF, `bm.material(name, preset, base=...)`)

| Material | Base | Metallic | Roughness | Other |
|---|---|---|---|---|
| Glossy glaze, porcelain | coloured or `#EEEAE3` | 0 | 0.05-0.15 | Coat 0.5-0.6 at 0.03 for a deep glaze |
| Satin glaze | as above | 0 | 0.3 | |
| Matte fired ceramic, bisque | `#E3D6BF`-`#E9E6DF` | 0 | 0.78-0.85 | Specular 0.25-0.3, sheen 0.15, fine bump |
| Unfired clay | `#C9B79C` | 0 | 0.82 | Sheen 0.2 |
| Plaster | `#E9E3D8` | 0 | 0.9-0.92 | Specular 0.2, bump 0.08 |
| Concrete | 0.3-0.5 grey, or a texture | 0 | 0.7-0.95 | Texture preferred |
| Glossy plastic | saturated colour | 0 | 0.15-0.3 | |
| Matte plastic, 3D print | any (`#8C9295` print grey) | 0 | 0.4-0.6 | Print: 0.2 mm layer-line bump |
| Rubber | near black, not black | 0 | 0.6-0.8 | |
| Polished metal, chrome | 0.55-0.92 grey | 1 | 0.02-0.12 | Needs an environment to reflect |
| Brushed aluminium | (0.91, 0.92, 0.92) | 1 | 0.25-0.45 | Anisotropic 0.4-0.8 |
| Gold / copper | (1.0, 0.77, 0.34) / (0.95, 0.64, 0.54) | 1 | 0.15-0.35 | |
| Clear glass | white | 0 | 0-0.05 | Transmission 1, IOR 1.45-1.52, a real wall thickness |
| Water | white | 0 | 0-0.02 | Transmission 1, IOR 1.333, shadows off on thin water |
| Fabric | texture or 0.2-0.6 | 0 | 0.8-1.0 | Sheen 0.3-0.8 |
| Wood (finished) | texture | 0 | 0.35-0.6 | Coat for lacquer |
| Wax, soap, skin | any | 0 | 0.4-0.6 | Subsurface 0.05-0.3 |

Metallic is 0 or 1; coatings go in the coat layer, not in a middle metallic value.

## Light

Area lights sized like real softboxes; power in watts falls with distance squared. Start from
`bm.studio_lights(subject_size, centre)`, which scales size, distance and power together, rather than typing
watts: the watt figures below are for orientation only, and typed watts for a different distance overexpose by
several times. Calibrate by looking at the render, then fine-tune with `exposure`. Area lights light the backdrop
too: link rims to the subject (`bm.light_link(rim, only=[product])`) or they wash the wall out.

| Rig | Recipe |
|---|---|
| Product, light studio (default) | Sweep backdrop light grey; key area 3x the subject, 45 degrees front-left and above (a 25 cm object: about 30 W at 1 m); fill opposite at about a sixth; rim behind and above near the key's power; dim world (0.02) |
| Product, dark studio | Dark sweep; key ~35 W, fill ~2-3 W, rim ~15 W, a wash light on the backdrop for a pool of light; world very dark, slightly coloured |
| Glossy, metal, glass | Add a studio HDRI (hidden from the camera: `bm.world_hdri(path, visible=False)`) or emissive strip cards hidden from camera rays: they draw the long highlights that describe the shape. A black world makes metal render black |
| Warm room | Key ~1.6 m soft from a window side, warm (4300-5200 K); cool weak fill; a strip light for a highlight line; greige world; exposure about -0.5 |
| Outdoors | Physical sky (`bm.world_sky(elevation)`) or an outdoor HDRI; one sun for hard shadows; low elevation (10-25 degrees) for long warm light. A product in daylight: the Daylight section below |
| Night | One warm practical (a lamp, 2700 K), one cool fill from a window (7500 K), fog so the light is seen |

Colour temperature with `bm.kelvin(k)`: 2700 lamp, 4000 neutral, 5600 daylight, 6500 overcast, 7500 shade.

Starting ratios to judge by eye: key to fill 3:1 for a soft commercial look, 8:1 for moody; rim 1.5-2x the key;
world 0.2-0.5 for a moody set, about 1 for high-key on a white sweep.

- **Glossy and glass: shape the reflections, not the light.** Bare area lights make hard rectangles in a glossy
  surface. Use large emission planes hidden from the camera (`bm.reflection_card`; a gradient across the card
  gives a softer falloff), one behind and two at the sides, and darker flags between them to draw clean edges.
- **Light linking** (`bm.light_link(light, only=[...]` or `exclude=[...]`): a strong key that washes out the
  reflection on a glossy floor, or a rim that must not hit the backdrop, lights only what you choose (Cycles and
  EEVEE; shadow linking can slow renders).
- **Gobo:** a spot light with a black-and-white image in its emission colour throws a window or leaf pattern;
  a bigger light radius softens the pattern's edge.
- **When manual lights should rule**, keep the world dark and add a dark floor that blocks light from below. Do not
  fix dark creases with AO: Cycles already bounces light.
- **Glass and caustics fireflies:** clamp indirect only (about 10), Filter Glossy about 1, more bounces only for
  transmission (12), and the Light Path trick (Glass BSDF for camera rays, Transparent for shadow rays) so glass
  does not cast a black shadow.
- **One warm source, not three.** A warm key plus a brown studio HDRI plus a warm backdrop stack into a sepia cast
  over everything; `bm.check()` reports `cast`. Keep the fill and rim neutral or cool unless the brief asks for
  warmth.
- **White and pale glossy bodies need form.** Under one soft key a cream glaze turns into a flat white shape. Give
  it a gradient: a large card that falls off across the body, a darker backdrop on the shadow side, a rim, and
  exposure set on the body, not on the background. A slightly darker or coloured glaze reads better than near
  white.
### Daylight: a product in a real place

What made a sunlit close-up pass as a photo, after several renders were rejected as a student's work:

- **Direction first.** A sun from the camera's side flattens everything and hides every shadow behind its object.
  Rake it from the side or from above at a grazing angle, so the product throws a visible offset shadow onto the
  surface it hangs or stands on, where the camera sees it. Decide it from the shadow you want, then place the sun.
- **Strength.** Real sun is 3-4 stops over the shade: `bm.sun(elevation_deg, azimuth_deg, strength=15,
  angle_deg=0.53)` with an outdoor HDRI at about 0.2 for fill and reflections (`bm.world_hdri(path,
  strength=0.2)`). A weak sun gives grey, painted-on shadows; the 0.53 degree angle gives an edge crisp at the
  contact and soft further off. Then set exposure for real blacks (Finish).
- **Check it reaches.** When a sunny scene comes out unlit, `bm.sun_reaches(sun, [points on the product and on
  its shadow side])` names what blocks each ray (a wall, the head over a door, the canopy); then isolate: no
  HDRI, no canopy, the sun alone, until it lights what it should. A sun's direction comes from
  `bm.sun_direction(lamp)` (its rotation), not `matrix_world`, which is stale until the depsgraph updates.
- **Nishita/physical sky carries its own sun.** `bm.world_sky` lights the scene with a sun disc built into the
  sky; switching to an HDRI plus a sun lamp removes that key light, so the look's key has to be rebuilt in the
  lamp, not assumed.
- **Shadow from the world.** A tree's dappled shadow is what places a product outdoors. A procedural gobo plane
  (voronoi through a transparent plane) reads as blobs; `bm.leaf_canopy(sun_dir, target, distance=1.5,
  spread=1.2, count=800, clear=<product centre>, clear_r=0.1-0.15)` places hundreds of real leaf shapes in
  clumps with gaps, tilted, out of shot and seen only by shadow rays: crisp near, soft far. Keep a clearing
  along the sun's ray to the product, so only a few leaf edges touch it: leaves all over the product hide it.
- **No bounce card on a white product** in sun: it burns the white face (rejected twice). Fill comes from the sky.

- **Steam and smoke** are hard to make convincing quickly: a soft grey column reads as smoke. Leave them out
  unless the brief needs them; if needed, thin curling low-density wisps kept in focus, checked at 1:1 on a still
  before the clip, or real footage or an AI pass instead.

## Camera

- Product: 70-105 mm lens on a 36 mm sensor, 10-25 degrees above. Room: 24-35 mm. A phone-photo match: about
  27 mm on a vertical 36 mm sensor. Under 20 mm only when the distortion is the idea.
- A product in a real place (on a wall, a door, a shelf, outdoors): 35-50 mm, oblique, the way a person with a
  camera stands; a handheld feel of about 1 degree of roll (`cam.matrix_world @ Matrix.Rotation(radians(-1),
  4, "Z")`), the product off centre (a lens shift keeps verticals straight), f/5.6-8. Level, centred and straight
  on reads as a render.
- Frame with `bm.frame(cam, objs, margin)`: it fits the outline to both edges, so tall frames fill too. For a
  move, check the first, middle and last frames: a handle or a lid often leaves the frame mid-move. For a
  turntable of anything not round, `turning=True` frames the circle its corners sweep, so it fits at every angle.
- Depth of field on the surface nearest the camera, not the origin (`focus=obj` does this; for a moving camera
  call `bm.focus_front(cam, obj)` on key frames and key `focus_distance`): f/4-5.6 for products on a sweep,
  f/5.6-8 for a product in a place, f/8-11 for a product that must be sharp end to end, f/16-22 on macro (at small
  scale the blur gets huge). f/2.8 close-ups blur surfaces at the same distance unevenly and read as a miniature
  with fake depth of field: rejected on a close product still.
- Frame at the destination's aspect from the start (`bm.frame(cam, objs, margin)`).
- Matching a real photo: solve the camera from the photo (silhouette IoU search over elevation, rotation,
  distance and shift; or a few measured points such as a rim ellipse), then report edge offsets in pixels for
  the whole outline: top, bottom and both sides at several rows. One side matching within a few pixels can hide
  an object that sits 10 cm too far back. Silhouette overlap alone cannot fix height: anchor size with a second
  view. Save the solved camera in the project.

## Rebuild a real place or set-up from the user's photo or video

When the user brings footage of a real room, shop, street or product set-up, rebuild it instead of inventing one:

1. Frames: `ffmpeg -i clip.mov -vf "select='isnan(prev_selected_t)+gte(t-prev_selected_t\,1)'" -fps_mode vfr f_%04d.png`
   (one a second), plus every frame where the camera turns. Read them all before modelling.
2. Scope in one line, as for a person: geometry of the clear objects near the camera at real scale; no foliage,
   no textures; a depth limit ("nothing beyond the front wall matters"). Known sizes anchor the scale: a door 2.0 m,
   a bench seat 0.45 m, a step 0.17 m, a kerb 0.15 m.
3. Camera: for a still, solve it from the photo (above). For a moving shot, match the camera on key frames (or
   Blender's motion tracker and camera solve), the lens from the phone (~26 mm equivalent on the main camera).
4. Judge by same-frame splits, real on the left and render on the right: render the matching moments as frames
   numbered like the real ones, then
   `ffmpeg -i real/f_%04d.png -i render/f_%04d.png -filter_complex "[0]scale=-2:720[a];[1]scale=-2:720[b];[a][b]hstack" split_%04d.png`
   (both scaled to one height; hstack refuses pictures that differ by a pixel). Fix the biggest mismatch first.
5. Say what it is: a matched blockout, good for previs or as the base of a dressed scene, with the errors named
   (which parts are measured against the footage and which are guessed). It is not a survey.

## Finish

- View: AgX with Base Contrast (Medium High Contrast for drama) for photographic work; Khronos PBR Neutral when
  brand colours must come out as given; Standard only for data passes and flat graphics.
- A dark gradient backdrop bands in 8-bit: add a tiny grain bump (0.04) or render 16-bit.
- Grain, glow and contrast in post are the last 5%, never a fix for flat light. Useful on products:
  `bm.post(grain=0.06, vignette=0.5)` adds Blender's own Film Grain and Vignette groups (5.2+); grain over about
  0.15 reads as noise and washes the picture out, under 0.08 it shows only at full size, as it should. A small bloom
  on hot highlights if they need it.
  Overrated and quickest to look fake: chromatic aberration and lens distortion.
- Over-blurred depth of field reads fake: keep a product at f/4-f/8 unless the brief is a close macro.
- **White products: zero burnt pixels on them.** Count them, do not eyeball: `bm.clipped(path,
  box=bm.screen_box(cam, product_objs))` counts pixels with every channel at 250 or more on the product and must
  say 0. Burnt white was rejected twice on one job. Fix with exposure and by removing reflector or bounce cards
  that hit it, not in post. For a sunny scene AgX "Medium High Contrast" with exposure lowered until the
  product is clean (one daylight still: -0.85) gives real blacks and near-white sunlit patches.

### Colour view, measured (5.2, flat patches, sRGB out)

| Input | Standard | Khronos PBR Neutral | AgX | ACES 2.0 |
|---|---|---|---|---|
| white 240 | 240 | 232 | 191 | 173 |
| grey 128 | 128 | 116 | 128 | 98 |
| brand red (230,57,70) | same | (225,28,50) | (204,76,75) | (182,38,50) |

Standard is the identity (flat graphics, exact brand colours on unlit shapes, data passes). PBR Neutral stays
closest under real light but pushes saturated colours further. AgX darkens whites and desaturates reds: raise
exposure about +0.5 to +0.8 when the background must read white, and check the paper-white pixel (245+ for "pure
white"). Whatever the view, sample the rendered brand colour and compare it to the hex before handing over.
