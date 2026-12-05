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

## Clips

- `bm.render_frames(folder)` writes a numbered PNG sequence: a crash halfway loses nothing, and frames can be
  re-rendered one by one. Then `python scripts/encode.py <folder> --fps 30`: H.264, yuv420p, crf 16, faststart,
  plus a contact sheet of the whole clip to look at before calling it done.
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
- Remote render machine (setup.md): pack textures into the `.blend` or send a folder with relative paths only.
- Check every frame number in the log against the expected count; a silent crash leaves a short sequence.
