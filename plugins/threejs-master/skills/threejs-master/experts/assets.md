# Assets: from Blender, a scan or a shop to the browser

## Ask first
Does the real thing exist as a file? A business's product, a building or a person is shown from the owner's file or photographs, never from a stand-in made in code, unless they know and agree. Check the licence of every file before using it and write it down. Ask before downloading anything.

## A finished person or creature from a file
Worth it when the file is better **in the moment your scene lives on**. Ours, a free drawn head with a skeleton and 54 expressions, looked like the end of all our trouble when it was opened. Fitted with care and judged blind, it was ahead of the face made in code at rest and from the front (5.5 v 5) and behind it in the shout, at an angle and from the side (4 v 5, 4.5 v 5.5, 4.5 v 5). Its mouth was made for talking. A file saves work; it does not promise a better picture.

1. **Licence, twice**: on the maker's own page and inside the file (`node scripts/trim.mjs file.glb` prints it). They must agree. CC0 means every right was given up: use, change and sell, no credit needed. Of one family of models, some were CC0 and their neighbours were not, so read it for this very file. "Free download" is not a licence. Ask before downloading: file, source, size.
2. **Look at it raw before building on it**, large, in this order: from the side with the mouth at its widest, the fist, the far eye at 40 degrees, the calm face last. The calm front is what the maker polished and what sells it. Try each expression alone and at 1.5. If the hardest moment of your scene fails here, take another file or leave the idea.
3. **Read the inside**: bones with names, finger bones, eyes with bones of their own, expressions and their names (some files keep the names where the loader does not look: `Donor.load` does), triangles, pictures.
4. **Take only the part that wins.** Its head, not its hands, if yours are better. `Donor.take` gives a part in the space of your own rig, bones without a turn at rest, so your movement stays as it is. Your rig leads, always.
5. **Fit it to the person asked for**, in numbers: height of the eyes in the head, width at jaw, cheek and temple, chin, nose from the side (`bend`). The expressions bend with it. What it cannot do, add as a move of points (`extra`: a jaw that drops further).
6. **Dress it in your own look**: your light, your line, your hair on its measured skull. Painted lines are soft and thin and **vanish at the distance of the scene**, though they look fine on the sheet: thicken them (`thicker`), draw the lip line (`rims`). A file often has no head under its hair and no neck: turn it round and close the gap.
7. **Judge it blind against what you had**, on the sheet and in the scene, and keep the winner even if it is the old one.
8. **Trim it**: `node scripts/trim.mjs in.glb out.glb --parts ... --bones ... --morphs ... --size 512`. Ours went from 17 MB to half a megabyte.

## If you chose a photographed place or a scanned surface
One way among several. Whether the job wants a photograph at all is decided in `method.md`, "What stands behind the subject"; many jobs want none. Where a realistic place was the answer, this is a cheap way to it: what is far away and what things stand on come from a camera, what the visitor turns is yours.
1. **Pick the panorama by its sun and its middle distance**, not by its beauty. The light must come from where your lamp stands (turn it; mirror it if need be) and there must be something at eye height that tells where we are. The camera of a product sees only 40 degrees of it, near the horizon.
2. **Put it out of focus before shipping**: `python scripts/soften.py place.hdr place.webp --blur 2.6 --width 1024`. A lens turns bright points into discs; an ordinary blur makes fog. The file goes from 1.8 MB to 43 KB, and brightness above white survives.
3. **Look at many directions at once** (a sheet of sixteen turns) and choose. A long lens shows so little that nothing can be made out: run the angle at double speed (`u = turn - angle / PI`, still without a seam) and lift the horizon if the camera looks down.
4. **Grade it to the scene**: one tint over the picture, darker to the sides. It must not be brighter than the subject, except behind something that should glow.
5. **The scanned surface**: true size first (the library gives it in millimetres), grain running away from the eye, brightness lifted if the scan is darker than wanted. Blur it with distance by asking for a higher mip level.
6. **Let the place lie in the surface**: reflect the look at the surface, bent a little by its normal map, and add the soft panorama by the angle, much at a flat look and little from above, for a surface that shines at all. This ties the two together.
7. Several loads at once, the poster in front. Give the build tool whole addresses (`new URL('./assets/wood.webp', import.meta.url)`), or it leaves the files out.
8. A panorama used for reflections may hold a sun thousands of times brighter than white, and it burns close views out. Limit it (`min(value, 20)`) before it feeds the reflections; the lamp does the work of the sun.
9. Write a `SOURCE.md` beside the files: name, maker, licence, page, date.

Finished example: `../examples/tea/world.js`.

## Before export (in Blender)
Apply scale and turn. Metres. Origin where the thing is held or stands. One material where one will do. Names that say what it is: code finds parts by name. Modifiers applied or exported on purpose. Only glTF materials: colour, metal, roughness, normal, emission; anything else is baked to pictures first. Hidden parts deleted.

**Bake what is expensive**: a dense model's shape to a normal map on a light one; shade between parts to occlusion; the light of a fixed room to a light map on a second set of coordinates.

## Make it small
| | Phone | Desk |
|---|---|---|
| hero triangles | 30 to 100 k | 100 to 300 k |
| texture of the hero | 1024 | 2048 |
| other textures | 256 to 512 | 512 to 1024 |
| all files before the first picture | under 1.5 MB | under 3 MB |

A 2048 picture takes about 22 MB on the card, whatever its file size. **KTX2 stays packed on the card (a quarter to an eighth)**; WebP and JPEG do not, they only load faster. Use KTX2 for large sets, WebP for few small pictures. Normal maps suffer most: check them close.

The usual tool is glTF Transform (MIT). Look at its `--help` for the current names, then for example:
```
npx @gltf-transform/cli inspect in.glb
npx @gltf-transform/cli optimize in.glb out.glb --compress meshopt --texture-compress webp
```
It may join parts and drop names. If code needs the parts, turn joining and flattening off and check the names afterwards. Compare before and after side by side, at the distance it is seen from.

## Loading
```js
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';
const ktx2 = new KTX2Loader().detectSupport(renderer); // after await renderer.init()
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).setKTX2Loader(ktx2);
const { scene, animations } = await loader.loadAsync(url);
```
- Since r185 some decoders come from a public address by default. Host them yourself (`setTranscoderPath`, `setDecoderPath`) if the page must work alone or under a strict policy.
- Colour pictures are sRGB; normal, roughness, metal and occlusion are plain data. The loader does it; textures you load by hand need `colorSpace` set.
- Progress is honest or absent. Never a bar that is made up.
- Load the hero first, the rest after the first picture. A failed file leaves the poster and a sentence, not a black box.
- Clone rigged models with `SkeletonUtils.clone`, or all copies share one skeleton.

## It arrived wrong
Black: no environment, or normals inside out. Giant or tiny: units, or scale not applied. Lying down: axis; fix at export. Shiny plastic: roughness missing. Seams: tangents, or the normal map's green channel. Holes: single-sided faces. Exploded: bones scaled. Grey and washed out: colour space or tone mapping twice.

## Scans and splats
Photogrammetry: clean, reduce, bake, relight if the light in it fights yours. Gaussian splats show a real place as it was seen; they cannot be relit, are heavy (tens of MB), and need their own library: check that it works with the renderer in use before promising it.
Objects made by an AI from a picture have soft shapes, light baked into the colour and messy meshes: good for the background, rebuilt or cleaned for a hero, and their licence is read first.
