"""Turn a rendered PNG sequence into a video and a contact sheet, with ffmpeg only (run with normal Python).

python encode.py <frames folder> [--fps 30] [--out clip.mp4] [--sheet sheet.png] [--every 8] [--loop 1]
python encode.py <layer stills folder> --sheet-only --every 1 --cols 8 --sheet ladder.png

- clip.mp4: H.264 High, yuv420p, BT.709 tagged (colours do not shift after upload), crf 16, +faststart.
- sheet.png: every Nth frame tiled 4 across with its frame number, to look at the whole clip in one picture
  before calling it done.
- --loop N repeats the clip N extra times (for a turntable preview).
Frames numbered 0001.png ... are used as they are; any other names (L1_model.png, L2_colour.png) are taken in
natural order and listed. Exits non-zero with ffmpeg's message if anything fails.
"""
import argparse
import glob
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile


def natural(path):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", os.path.basename(path))]


def ffmpeg():
    exe = shutil.which("ffmpeg")
    if not exe:
        sys.exit("ffmpeg not found: install it (winget install Gyan.FFmpeg / brew install ffmpeg / apt install ffmpeg)")
    return exe


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        sys.exit("ffmpeg failed:\n" + p.stderr[-2000:])


def proof(exe, path, frames):
    """Opens the finished film from end to end before anybody gets it. A file can exist, have the right length in its header and still not play: two runs that wrote the same name, a full disk, a run that was stopped."""
    p = subprocess.run([exe, "-v", "error", "-stats", "-i", path, "-map", "0:v:0", "-f", "null", "-"], capture_output=True, text=True)
    n = [int(q) for q in re.findall(r"frame=\s*(\d+)", p.stderr)]
    bad = re.sub(r"frame=.*", "", p.stderr).strip()
    if p.returncode or bad or not n or abs(n[-1] - frames) > 1:
        os.remove(path)
        sys.exit(f"the film does not play ({n[-1] if n else 0} of {frames} frames, {bad[:300]}): not written")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("frames")
    ap.add_argument("--fps", type=float, default=30)
    ap.add_argument("--out")
    ap.add_argument("--sheet")
    ap.add_argument("--every", type=int, default=0, help="sheet: one frame in N (default: about 12 frames)")
    ap.add_argument("--loop", type=int, default=0)
    ap.add_argument("--crf", type=int, default=16)
    ap.add_argument("--cols", type=int, default=0, help="sheet columns (default 4; the layer ladder reads best in one row)")
    ap.add_argument("--sheet-only", action="store_true", help="only the contact sheet (layer stills, a board)")
    ap.add_argument("--music", help="a music file, cut to the film with a one second fade at the end")
    ap.add_argument("--cues", help='a JSON list of sounds: [{"file": "click.wav", "frame": 74, "gain": 0.8, "lead": 8}, ...]; frame counts from '
                    '1 as in the frames folder, lead starts it that many frames early (a sound before its picture)')
    ap.add_argument("--music-gain", type=float, default=0.8)
    a = ap.parse_args()

    files = sorted(glob.glob(os.path.join(a.frames, "*.png")), key=natural)
    if not files:
        sys.exit(f"no PNG frames in {a.frames}")
    if a.out or not a.sheet_only:                                                        # two sets in one folder (old stills beside a new clip) make a film with strange frames in it
        kinds = {}
        wide = any(re.match(r"\D*0\d+\.png$", os.path.basename(f)) for f in files)          # written with zeros in front: then every name has the same number of digits
        for f in files:
            q = re.match(r"(.*?)(\d+)\.png$", os.path.basename(f))
            if q:
                kinds.setdefault((q.group(1), len(q.group(2)) if wide else 0), []).append(os.path.basename(f))
        if len(kinds) > 1 and max(len(q) for q in kinds.values()) >= 24:
            sys.exit("two sets of frames in one folder: " + "; ".join(f"{q[0]} ... {q[-1]} ({len(q)})" for q in kinds.values()) + ". Give the clip a folder of its own")
        num = sorted(int(re.findall(r"\d+", os.path.basename(f))[-1]) for f in files if re.search(r"\d", os.path.basename(f)))
        gone = [i for i in range(num[0], num[-1]) if i not in set(num)] if len(num) >= 24 and num[-1] - num[0] < 1.5 * len(num) else []
        if gone:
            print(f"LOOK: {len(gone)} frames are missing between {num[0]} and {num[-1]}: {gone[:12]}")
    m = re.match(r"(.*?)(\d+)\.png$", os.path.basename(files[0]))
    seq = m and all(os.path.basename(f) == f"{m.group(1)}{int(m.group(2)) + i:0{len(m.group(2))}d}.png"
                    for i, f in enumerate(files))
    if seq:
        prefix, digits, start = m.group(1), len(m.group(2)), int(m.group(2))
        pattern = os.path.join(a.frames, f"{prefix}%0{digits}d.png")
    else:  # named stills or a frame list (ladder, board, 1/61/121): copies in natural order, real labels kept
        tmp = tempfile.mkdtemp(prefix="encode_")
        for i, f in enumerate(files, 1):
            shutil.copyfile(f, os.path.join(tmp, f"{i:04d}.png"))
        print("order", " | ".join(os.path.basename(f) for f in files))
        pattern, start = os.path.join(tmp, "%04d.png"), 1
        labels = [os.path.splitext(os.path.basename(f))[0] for f in files]
    exe = ffmpeg()

    out = a.out or os.path.join(os.path.abspath(a.frames), "..", os.path.basename(os.path.normpath(a.frames)) + ".mp4")
    if not a.sheet_only:
        cmd = [exe, "-y", "-loglevel", "error", "-framerate", str(a.fps), "-start_number", str(start)]
        if a.loop:
            cmd += ["-stream_loop", str(a.loop)]
        # BT.709 tags on every field (plain -color_* flags tag only some from PNG input), limited range, closed
        # GOP of half a second, High profile: plays the same on phones, social apps and video sites.
        vf = ("scale=trunc(iw/2)*2:trunc(ih/2)*2:out_color_matrix=bt709:out_range=tv,"
              "setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p")
        gop = max(1, round(a.fps / 2))
        cmd += ["-i", pattern]
        sec, first = len(files) * (a.loop + 1) / a.fps, start if seq else 1
        cues = json.load(open(a.cues, encoding="utf-8")) if a.cues else []
        if a.music or cues:
            tracks, chain = [], []
            if a.music:
                cmd += ["-i", a.music]
                chain.append(f"[1:a]atrim=0:{sec:.3f},aresample=48000,aformat=channel_layouts=stereo,volume={a.music_gain},"
                             f"afade=t=out:st={max(0, sec - 1):.3f}:d=1[s0]")
                tracks.append("[s0]")
            here = os.path.dirname(os.path.abspath(a.cues)) if a.cues else ""
            for c in cues:
                i = len(tracks) + 1
                cmd += ["-i", os.path.join(here, c["file"])]
                ms = max(0, round((c["frame"] - first - c.get("lead", 0)) / a.fps * 1000))
                chain.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,volume={c.get('gain', 1)},adelay={ms}:all=1[s{i - 1}]")
                tracks.append(f"[s{i - 1}]")
            chain.append("".join(tracks) + f"amix=inputs={len(tracks)}:normalize=0:duration=longest,loudnorm=I=-16:TP=-1.5:LRA=11,"
                         f"aresample=48000,apad,atrim=0:{sec:.3f}[mix]")
            cmd += ["-filter_complex", ";".join(chain), "-map", "0:v", "-map", "[mix]", "-c:a", "aac", "-b:a", "192k"]
        cmd += ["-c:v", "libx264", "-profile:v", "high", "-crf", str(a.crf), "-vf", vf,
                "-g", str(gop), "-bf", "2", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                "-color_range", "tv", "-movflags", "+faststart", side := f"{os.path.splitext(out)[0]}.{os.getpid()}.part.mp4"]
        run(cmd)
        proof(exe, side, len(files))
        os.replace(side, out)
        print("video", os.path.abspath(out), f"{len(files)} frames at {a.fps} fps = {len(files) / a.fps:.2f} s")

    sheet = a.sheet or os.path.join(os.path.dirname(os.path.abspath(out)), "sheet.png")
    every = a.every or max(1, math.ceil(len(files) / 12))
    if not seq:  # label each tile with its own file name (frame 61, L3_surface), not its place in the list
        picked = labels[::every]
        cols = min(4, len(picked)) if a.cols == 0 else a.cols
        rows = math.ceil(len(picked) / cols)
        inputs, chains = [], []
        for i, (f, lab) in enumerate(zip(files[::every], picked)):
            inputs += ["-i", f]
            txt = lab.lstrip("0") or "0"
            txt = txt.replace(":", "").replace("'", "")
            chains.append(f"[{i}:v]scale=360:-2,drawtext=text='{txt}':x=8:y=8:fontsize=22:fontcolor=yellow:"
                          f"box=1:boxcolor=black@0.5[t{i}]")
        while len(chains) < cols * rows:  # empty tiles fill the last row
            i = len(chains)
            chains.append(f"[0:v]scale=360:-2,drawbox=c=0x222222:t=fill[t{i}]")
        fc = ";".join(chains) + ";" + "".join(f"[t{i}]" for i in range(cols * rows)) +             f"xstack=inputs={cols * rows}:layout=" + "|".join(
                f"{'+'.join(['w0'] * (i % cols)) or '0'}_{'+'.join(['h0'] * (i // cols)) or '0'}" for i in range(cols * rows)) +             ":fill=0x222222"
        if cols * rows == 1:
            fc = chains[0].replace("[t0]", "")
        p = subprocess.run([exe, "-y", "-loglevel", "error", *inputs, "-filter_complex", fc, "-frames:v", "1", sheet],
                           capture_output=True, text=True)
        if not p.returncode:
            print("sheet", os.path.abspath(sheet), f"{len(picked)} tiles")
            return
    tiles = math.ceil(len(files) / every)
    cols = min(4, tiles) if a.cols == 0 else a.cols
    rows = math.ceil(tiles / cols)
    vf = (f"select='not(mod(n\\,{every}))',scale=360:-2,"
          f"drawtext=text='%{{eif\\:n*{every}+{start}\\:d}}':x=8:y=8:fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.5,"
          f"tile={cols}x{rows}:padding=4:color=0x222222")
    p = subprocess.run([exe, "-y", "-loglevel", "error", "-start_number", str(start), "-i", pattern, "-vf", vf,
                        "-frames:v", "1", sheet], capture_output=True, text=True)
    if p.returncode:  # drawtext needs a font; fall back to a sheet without numbers
        vf = f"select='not(mod(n\\,{every}))',scale=360:-2,tile={cols}x{rows}:padding=4:color=0x222222"
        run([exe, "-y", "-loglevel", "error", "-start_number", str(start), "-i", pattern, "-vf", vf, "-frames:v", "1", sheet])
    print("sheet", os.path.abspath(sheet), f"every {every} frames")


if __name__ == "__main__":
    main()
