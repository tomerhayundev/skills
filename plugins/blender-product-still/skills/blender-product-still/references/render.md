# Render: engine, quality, output, time

## Engine

| Engine | Use it for | Settings |
|---|---|---|
| Cycles (`bm.cycles(samples)`) | Product stills, glass, metal, water, anything that must pass as a photo | 64-128 samples + denoiser for most stills; 256-1024 for glass, caustics, dim interiors; adaptive threshold 0.01; persistent data on for clips |
| EEVEE (`bm.eevee(samples)`) | Long stylised clips, motion graphics, quick previews, a review of shape and timing | 64 TAA samples, raytracing on for reflections and refraction; transparency needs `surface_render_method = "DITHERED"` |
| Workbench | Shape review only, silhouette matching | Flat, seconds per frame |

`bm.gpu()` before rendering, every time: headless Blender starts on the CPU.

Bounces for product work: max 6-8, glossy 3-4, transmission 6-12 (water and glass need 12), transparent 16.
Clamp indirect light at 5-10 when a low-quality HDRI throws fireflies.

**Denoising:** OpenImageDenoise with albedo and normal guiding, quality High for finals. For clips, check three or
four consecutive frames playing, not one still: flicker comes from noisy raw frames, so lower the noise threshold
(0.01 default; 0.005 for glass) or raise samples, and keep the seed animated (`bm.cycles()` turns it on). Save a multilayer EXR with the
Denoising Data pass when the denoise may need redoing. Over-denoised stills look like mush: fix noise with samples.
Ignore common low-end tips: a noise threshold of 0.5, big tiles, frame interpolation to halve render time (it
smears product edges and reflections).

**Denoiser on fine detail, measured** (knurled brushed metal with 4 mm raised lettering, a 360 px crop against a
4096-sample reference, RTX 3080): 128 samples + denoiser 0.5 s, 38.7 dB, detail kept (0.97 of the reference's edge
energy, lettering crisp); 256 + denoiser 0.8 s, 40.6 dB; 812 samples with the denoiser off and threshold 0.03 (a
setting posted widely) 0.9 s, 34.9 dB and visibly grainy; 1024 off at 0.01 2.0 s, 40.6 dB. So the default stays:
128-256 with the denoiser. When one detail does look smeared, render that crop both ways before changing the whole
job (border render: `render.use_border`).

## Measured speed (one reference machine)

| Job | Time |
|---|---|
| Product still 1080x1350, Cycles 128 samples, RTX 3080, OptiX | about 4 s |
| Same still on a remote 16 GB card, including job start-up | about 12 s (2 s of sampling) |
| 120-frame clip at 50% size, 64 samples, persistent data off | 2 min 14 s |
| Same clip, persistent data on | 47 s |

Always time one frame at final settings first, multiply, and say the estimate before a long render.

## Stills

- `bm.render_still(path)`; 8-bit PNG for delivery, 16-bit PNG or TIFF for print and post, `rgba=True` (film
  transparent) for cut-outs over another background; a shadow catcher floor (`ob.is_shadow_catcher = True`,
  Cycles) keeps the contact shadow on a transparent render.
- Colour view per build.md Finish; data passes switch to Standard by themselves.
- A white or pale product: `bm.clipped(path, box=bm.screen_box(cam, objs))` after every still; it must say 0
  burnt pixels on the product (build.md, Finish).

### Big stills on a small card (tiles)

A 4 GB card's OpenImageDenoise fails at 4096 ("illegal memory access"), and also on a second render in the same
Blender session. Render the still as overlapping tiles instead, one Blender process per tile, then join them:

1. In the scene script, before rendering: `bm.tile(col, row, n=2, overlap=0.06)` (from an env variable such as
   `TILE=0,1`). It sets a cropped border render; col 0 is left, row 0 is top.
2. Run Blender once per tile (`n x n` processes, never a loop inside one session).
3. `bm.stitch([[top-left, top-right], [bottom-left, bottom-right]], out, width, height, n=2, overlap=0.06)` in
   any `blender -b --python` run: places each tile and blends the overlaps linearly, so the denoiser's edge
   differences do not show. Measured on a 512 px test: mean difference from the whole-frame render 0.3/255.
4. Skip passes nobody needs (shadow, AOVs, denoising data): each one costs memory on a small card.

Look at the stitched picture at 1:1 along the seams before handing it over.

## Clips

- `bm.render_frames(folder)` writes a numbered PNG sequence: a crash halfway loses nothing, and frames can be
  re-rendered one by one. Then `python scripts/encode.py <folder> --fps 30`: H.264, yuv420p, crf 16, faststart,
  plus a contact sheet of the whole clip to look at before calling it done.
- **One Blender at a time, unless the card has room.** Two at once pay only while both fit in its memory
  (`nvidia-smi`): on a 10 GB card that other programs shared, two were about five times slower than one. Time both.
- **Watch a long render for silence.** Blender can hang with the card busy and no error: one full render stood still for
  over two hours. Render with something that keeps finished frames (`cam.render_cuts` does), look at the newest
  file's time, and when no frame lands for about 3 minutes (or 10 times the usual), stop that process and start it again.
- Frame lists for checking: render frames `1, 40, 90, 135` at 35-50% first; the full run only after the board.
- Direct video out of Blender only for a throwaway preview (5.x: `media_type = "VIDEO"` before
  `file_format = "FFMPEG"`).
- Colour tags: `encode.py` tags BT.709 on all four fields with limited range (an untagged or full-range file shifts
  colour after upload); Blender's own H.264 output is already tagged. Video-site spec for SDR: H.264 High,
  yuv420p, closed GOP of half the frame rate, two B-frames, faststart; about 8 Mbps at 1080p 24-30 fps, 12 at
  60 fps, 35-45 at 4K. A CRF 16-18 master is fine: the platform re-encodes.
- Alpha deliverables: a PNG sequence with alpha, or ProRes 4444 (`-c:v prores_ks -profile:v 4444 -pix_fmt
  yuva444p10le`).
- Text, music and the edit usually happen outside Blender (a video tool or a code-based video renderer); render
  clean plates without text.

## Long jobs

- Run them in the background with a log file and a time limit; never through an MCP call.
- Remote render machine (setup.md): `scripts/job.py` packs the scene with what it needs, gives every scene the same command line
  (`stills 12,60,110 50 96`, `full 1-96`, `build`), writes errors back as a picture, and checks what returns (`job.py unpack`: missing, black
  and broken frames). A tool that keeps scans in its own store wants their names in the job; `shade.scan` then finds them there.
- Before a scene goes to another machine, unpack the very package you will send and run its own command here for one frame, small
  (10 to 20% size, a few samples). The picture must lie in the output folder that command names. A scene that writes beside its own
  data ends without an error, and the machine finds no frames: hours in the queue for nothing.
- When you may build here but not render: run `build` here, send stills with the word `bracket` (each one also a stop up and a stop down), and set
  the exposure from what comes back. A guess at light levels is then one trip, not three.
- Two machines, one film: develop every frame with the same fixed look (`finish.look` on one lit frame, or
  `{"gain": 1, "balance": (1, 1, 1)}` for a dark film). A look measured per frame makes the brightness jump where the machines meet.
- Check every frame number in the log against the expected count; a silent crash leaves a short sequence.
- Look at one frame from the middle of every shot, not only the count. In a script that sets the scene before each frame,
  write each level from its stored base (`x = base * k`), never `x *= k`: that compounds, and one film burnt to white over
  75 frames while its test stills, one frame each, looked right.
