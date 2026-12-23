---
name: blender-render-file
description: Use when someone already has a finished .blend file and only wants it rendered as it is - to a still, a frame range or a video, with a time estimate first, as in "render this .blend for me" or "how long will this scene take to render".
summary: >-
  Renders a finished .blend as it is: audit first, a timed test frame and an estimate, then the job, never saving over the file.
---

# Render a finished file

Status: full

## Fits when

The scene is done and theirs (or their client's): they want frames out of it. Not when they want it to look
different, be relit, fixed or finished (the module for that job), and not for an STL or GLB, which is a model to
build a picture round (product still).

## Brief

- Which frames: the whole range, a still, a list.
- Video or image sequence, and where it goes.
- Nothing else: their look settings stay theirs.

## Read

- The master's short route "just render my file": it is this job's whole method; skip its build steps.
- [render](../../references/render.md): clips, long jobs, tiles on a small card.
- [setup](../../references/setup.md): finding Blender and the GPU.
- `scripts/render_file.py` and `scripts/encode.py`.

## Order of work

1. `blender -b --factory-startup <file.blend> --python-exit-code 1 --python scripts/render_file.py -- <out> --audit`.
2. Tell the user in two or three lines what is in the file and what you will change (usually GPU and output folder).
3. Again with `--gpu` (add `--still N` or `--frames`): a timed test frame and the estimate. Say the estimate.
4. `--go`. Long jobs run in the background with a log; never through an MCP call.
5. Look at the first, middle and last frames; count the frames against the range; encode with the file's fps.

## Check

- Missing files or no camera stop the job; `--force` only with the user's yes.
- No black or magenta frame (`bm.check`); the sequence has every frame.
- The `.blend` on disk is unchanged.

## Red flags

| Thought | Reality |
|---|---|
| "I'll improve the lighting while I'm here" | It is their look. Say what you see and ask. |
| "The script ran, so it rendered" | A clean exit can still write a magenta or black frame. Open it. |
| "Start the whole animation now" | One frame timed first, and the estimate said. |
| "Save the file with my GPU settings" | Never save over their file. |
