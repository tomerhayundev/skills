"""Two bodies on one rope, in grey: somebody walks, something light at the other end runs off, the rope goes tight, both change on the same frame.
    python on_a_rope.py <folder>          numpy and Pillow only; the ball stands for the light body (a dog, a goat, a kite): give it a body of its own from four_legs.py or wings.py
Order: both ways alone -> move.tether -> the light one goes where it is held -> the holder's hand and trunk get the pull."""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import grey, move, person  # noqa: E402

out = sys.argv[1] if len(sys.argv) > 1 else "on_a_rope"
os.makedirs(out, exist_ok=True)
FPS = 24
c = move.Clock(4.5, FPS)
t = c.t
one = np.ones(len(t))

# 1. each as if there were no rope
speed = move.spring(np.interp(t, [0, 1.9, 2.3, 3.0, 4.5], [1., 1., 1.15, .35, 0.])[:, None], c.dt, 1.6, 1.)[:, 0]
x = np.cumsum(speed) * c.dt
hand = np.c_[x + .24, -.25 * one, .86 + .010 * np.sin(2 * np.pi * 1.9 * t)]
runs = move.spring(np.interp(t, [0, 1.5, 1.62, 2.4, 4.5], [1., 1., 3.4, 3.0, .2])[:, None], c.dt, 3., .9)[:, 0]
light_ = np.c_[.95 + np.cumsum(runs) * c.dt, .10 * one, .34 * one]

# 2. the rope joins them
T = move.tether(c, hand, light_, 1.45, kg=(72, 9), strong=.7)
print(f"tight from {t[np.argmax(T.tight)]:.2f} s, the pull at most {np.linalg.norm(T.pull, axis=1).max():.2f} of the holder's weight")

# 3. the holder answers
P = person.Person(tall=1.72)
J, G = person.go(c, P, np.c_[x, 0 * x], arms={1: T.a}, tug={1: T.pull}, seed=1)
JF = person.frames(c, J)
v, f, w, rest = P.skin(h=.0155)
V = P.dress(JF, v, f, w, rest, FPS)
R, B = c.frames(T.rope + (J["knuckle1"] - T.rope[:, 0])[:, None] * np.linspace(1, 0, T.rope.shape[1])[None, :, None]), c.frames(T.b)
move.audit({k: JF[k] for k in ("chest", "nose", "wrist0", "wrist1", "knee0", "knee1")}, FPS, middle=("chest",), passive=("wrist0",), planted=person.planted(c, J, G))

at = c.frames(move.spring((x + .7)[:, None], c.dt, .8, 1.))[:, 0]
frames = []
for i in range(len(V)):
    look = grey.Look((at[i], -4.8, 1.05), (at[i], 0, .85), lens=42, size=(960, 540), ground=0.)
    im = look([grey.mesh(V[i], f, .006, .66), grey.hose(R[i], .007, .007, .15), grey.ball(.09, B[i])])
    frames.append(im.convert("RGB") if isinstance(im, Image.Image) else Image.fromarray(im))
grey.clip(frames, os.path.join(out, "on_a_rope.mp4"), FPS)
grey.strip(frames, os.path.join(out, "strip.jpg"), every=6, cols=6, width=320)
