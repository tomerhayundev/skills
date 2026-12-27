"""Fire and smoke of kit/blaze.py in the finished picture (Blender, Cycles). The gas is worked out before, outside, and looked at in grey first (blaze.over); here it only gets its light.
    flames.write(F, low, step, folder)                    F (frames, 2, nx, ny, nz) as kept by the worked example (gas.npy): one .vdb a frame, some seconds for all
    ob = flames.show(folder, flames.fire())               a volume that changes with the frames, and lights what stands round it
Cost: a volume is the slowest thing in a scene. Look at one frame at 25 % first; smoke needs 96 samples and more, `rough` steps while testing."""
import glob
import os
from types import SimpleNamespace

import bpy
import numpy as np

from . import blaze
from .shade import Mat


def write(F, low, step, folder, first=0, every=1):
    """The gas as OpenVDB files 0000.vdb ... in `folder`. F[:, 0] is heat, F[:, 1] density, as in blaze.Gas. first, every: number of the first file, and which frames."""
    os.makedirs(folder, exist_ok=True)
    out = []
    for i in range(0, len(F), every):
        p = os.path.join(folder, f"{first + i:04d}.vdb")
        blaze.save(SimpleNamespace(F=np.clip(np.nan_to_num(np.asarray(F[i], np.float32)), 0, None), step=step, low=np.asarray(low, float)), p)
        out.append(p)
    return out


def fire(name="Fire", dark=22., bright=1., soot=.035, hottest=2500., fold=7.):
    """Gas that glows by its heat and goes to dark smoke when it cools. dark: how thick smoke is for each unit of density and metre (22 an oil fire or a blast, 8 wood smoke, 3 steam), soot: its colour (.035 black, .3 grey, .8 steam).
    hottest: kelvin where heat is 1; below about 1500 the picture turns pure red, which no camera shows of a flame, so the cool end stays at .62 of it (wood 2300, blasts 2500 to 2900). fold: how many folds to a metre (7 for a ball of 1 to 2 m, 60 for a candle, 1.5 for a house). bright: set it so that the core just burns out at the scene's exposure, never the whole ball."""
    m = Mat(name)
    a, h = m.n("Attribute"), m.n("Attribute")
    a.attribute_name, h.attribute_name = "density", "heat"
    at = m.n("TexCoord").outputs["Object"]
    fine, veins = m.noise(at, fold, 6), m.noise(at, fold * .45, 5)                       # the grid is coarse: folds smaller than its cells come from here
    d = a.outputs["Fac"]
    d = m.f("MULTIPLY", d, m.remap(m.f("ADD", fine, m.f("MULTIPLY", d, .55)), .42, .72, 0., 1.25))      # thin places are eaten into, the thick core is not
    much = m.n("Value")
    much.name, much.outputs[0].default_value = "Bright", bright
    v = m.n("VolumePrincipled")
    v.inputs["Color"].default_value = (soot, soot * .95, soot * .9, 1)
    v.inputs["Anisotropy"].default_value = .25
    m.set(v.inputs["Density"], m.f("MULTIPLY", d, dark))
    hot = m.remap(m.f("SUBTRACT", h.outputs["Fac"], m.f("MULTIPLY", veins, .34)), .04, .84, 0., 1., smooth=False)                        # below a fifth it is smoke
    glow = m.f("MULTIPLY", m.f("POWER", hot, 3.2), m.f("MULTIPLY", much.outputs[0], 6.))                           # soot is what shines: light goes with density, so a thick ball shows its lit skin and folds, and thin hot air is not a white cloud
    m.set(v.inputs["Emission Strength"], m.f("MULTIPLY", glow, m.f("MULTIPLY", m.f("ADD", d, .002), dark)))
    b = m.n("Blackbody")
    m.set(b.inputs[0], m.f("ADD", hottest * .62, m.f("MULTIPLY", hot, hottest * .38)))
    m.L.new(b.outputs[0], v.inputs["Emission Color"])
    m.L.new(v.outputs[0], m.out.inputs["Volume"])
    return m.m


def bright(mat, keys):
    """The strength of fire() over the film, {frame: value}. A flame held in the hand has to light a face (2 to 4), a ball of two metres with the same soot would burn out the whole picture (.3 to .6)."""
    v = mat.node_tree.nodes["Bright"].outputs[0]
    for k, x in sorted(keys.items()):
        v.default_value = x
        v.keyframe_insert("default_value", frame=k)
    return mat


def show(folder, mat, name="Gas", start=0, rough=0.):
    """The files of `folder` as one volume object that plays with the scene. start: scene frame of the first file. rough: size of a step through it in metres (0 = by the grid; twice the grid's cell while testing)."""
    f = sorted(glob.glob(os.path.join(folder, "*.vdb")))
    v = bpy.data.volumes.new(name)
    v.filepath = f[0]
    if len(f) > 1:
        v.is_sequence, v.frame_duration, v.frame_start = True, len(f), start
        v.frame_offset, v.sequence_mode = int(os.path.basename(f[0])[:4]) - 1, "CLIP"
    v.render.space, v.render.step_size = "WORLD", rough
    v.materials.append(mat)
    o = bpy.data.objects.new(name, v)
    bpy.context.scene.collection.objects.link(o)
    return o
