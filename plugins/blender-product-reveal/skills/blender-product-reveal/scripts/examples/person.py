"""Worked example: a person sits, looks up, gets out of the chair and walks off. One rig, one body, one clock: the ORDER is the lesson, not this person.
    python person.py [out folder] [old 0..1] [on]        numpy only: a grey film, a strip and the checks; it draws for 50 s, call it again with 'on' until it says the film is written. Dressing: kit/skinned.py takes V and J as they are; clothes: Blender's own cloth over the moving body, baked.
What decides whether it looks real: 1 the eyes, then the head go first; 2 the feet come back under the knees BEFORE it rises; 3 the trunk swings forward and that swing lifts; 4 the seat lets go only when the weight is over the feet;
5 it stands a moment and settles over ONE foot; 6 the first step comes out of falling that way; 7 the arms are passengers, except while they push."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import grey, move, person

SEC = 8.0
SEAT = .46


def act(old=0., tall=1.72, c=None, **who):
    c = c or move.Clock(SEC)
    p = person.Person(tall=tall, old=old, **who)
    t, k, n = c.t, p.k, len(c.t)
    slow = 1 + .7 * old
    wob = lambda rate, much, seed: much * move.unrest(t, seed, 1, rate).ravel()                 # nobody is ever quite still
    up, took = 1.7 + .5 * old, 1.75 * slow                                               # when the trunk starts, how long until it stands
    go = up + took + .55 + .3 * old                                                      # the first step lands
    # 1 feet: under the knees before the rise, then a walk
    w0, L = .085 * k, (.66 - .28 * old) * k
    beat = .56 + .10 * old
    knee = p.thigh * .97                                                                 # how far the knees are ahead of the hips when seated
    x0, x1 = knee + .10 * k, knee - .12 * k
    falls = {0: [(0, x0 + .03, w0 + .02, 10), (1.15, x1 + .02 + .06 * (old > .4), w0 + .015, 9)], 1: [(0, x0 - .02, -w0 - .03, -12), (1.45, x1 - .04 + .09 * (old > .4), -w0 - .015, -10)]}
    if old > .4:                                                                         # and the feet are set once more
        falls[0].append((2.2, x1 - .015, w0 + .03, 12)); falls[1].append((2.6, x1 - .06, -w0 - .03, -13))
    x, i, s = x1, 0, 1
    while go + i * beat < SEC + 1:
        x += L * (.62 if i == 0 else 1.)
        falls[s].append((go + i * beat, x, (.05 + .02 * old) * k * (1 - 2 * s), 7 * (1 - 2 * s)))
        s, i = 1 - s, i + 1
    G = person.feet(c, falls, p.foot, took=.40 + .06 * old, step=.62 * k, lift=.028 * k)
    want, load = person.over(c, G, to_side=.62)
    # 2 the trunk: rise() gives its swing; walking gives a little turn and dip
    down, lean = person.rise(c, up, took, old)
    rock = old * move.trace(c, {1.1: 0, 1.55: 1, 1.85: .1, up + .3: 0, SEC + 1: 0}, begin=-1, soft=5)    # with age one swing forward is tried before the one that carries
    lean = lean + 15 * rock
    walk = np.clip((t - go + .3) / .7, 0, 1)
    ph = np.pi * (t - go) / beat                                                         # half a turn a step
    stand = p.stand - (.005 + .04 * old) * k + walk * (-.010 + .016 * np.cos(2 * ph + np.pi)) * k
    yaw_h, side = 5 * walk * np.cos(ph), 2.6 * walk * np.sin(ph)
    breath = .5 * np.sin(2 * np.pi * t / 3.7) + wob(.5, .5, 3)
    slump = -14 * down * (1 - np.clip((t - .9) / .8, 0, 1) * .5)                         # seated: the pelvis rolls back, it straightens when it means to go
    sits = move.trace(c, {-.5: -.5, .05: -.35, .35: .1, .75: 1, 1.3: .2, 1.7: .6, up + .3: 0, SEC + 1: 0}, begin=-1, soft=5) * down    # it shifts on the seat before it goes
    Rh = person.turn(yaw_h + 2 * sits, .55 * lean + slump * .8 + 3 * walk + 3 * sits, side + 2.5 * sits + wob(.4, 1.2, 8) * down)
    Rc = person.turn(-1.1 * yaw_h, 1.05 * lean + 10 * down * (1 - np.clip((t - .9) / .7, 0, 1)) + 3 * walk + 10 * old + breath + 5 * sits + wob(.45, 1.5, 9) * down, -.6 * side - 2 * sits)
    # 3 the head: it looks up first, at something ahead to the left, then at the floor before it steps, then where it goes; a held gaze stays put while the trunk swings under it
    look_y = move.trace(c, {-.35: -34, .02: -20, .30: -5, .52: -6, .76: 24, 1.55: 22, 1.95: 4, go - .5: 2, go + .2: 0, SEC + 1: 0}, begin=-1, soft=5)
    look_p = move.trace(c, {-.35: 6, .02: 14, .28: 27, .48: 26, .75: 4, 1.5: 5, up + .45 * took: 22, up + took: 14, go - .45: 24, go + .25: 9, SEC + 1: 7}, begin=-1, soft=5)
    Rd = person.turn(look_y + wob(.8, .6, 5), look_p + .22 * lean + wob(.6, .5, 6), wob(.9, .3, 7))
    # 4 the hands: on the thighs, push while it rises, then hang and swing
    seat = np.array([0, 0, SEAT + .085 * k])
    push = np.clip((t - up - .52 * took) / (.34 * took), 0, 1)
    push = push * push * (3 - 2 * push)

    def pose(P, W=None):
        sh = P + p.trunk * .96 * Rc[:, :, 2]
        W_ = {}
        for q in (0, 1):
            g = 1 - 2 * q
            kn = p.solve(P, Rh, Rc, Rd, G["ankle"], G["ball"], G["way"], {0: P, 1: P})[f"knee{q}"] if W is None else W[f"knee{q}"]
            hip = P + person.ap(Rh, (0, g * p.hip, 0))
            rub = .5 * wob(.55, .16, 21 + q) + .10 * move.trace(c, {0: 0, .5 + .2 * q: -.6, 1.2 + .15 * q: .9, up + .1 * q: -.5, SEC + 1: 0}, begin=-1, soft=4)    # the palms are never quite done with the thighs
            on = hip + (.62 + .07 * q + rub)[:, None] * (kn - hip) + np.array([0, .012 * g, .088]) * k   # palms on the thighs, just behind the knees
            sw = np.radians(20 - 8 * old) * walk * -np.cos(ph - .25) * (-g)
            hang = sh + g * (p.wide + .055 * k) * Rc[:, :, 1] + (p.uarm + p.farm) * .955 * np.stack([np.sin(sw + .10), 0 * t, -np.cos(sw + .10)], 1)
            W_[q] = on + (hang - on) * push[:, None]
        W_ = {q: move.shift(move.spring(W_[q], c.dt, 3.2, .8), c.dt, -.07) for q in W_}
        return p.solve(P, Rh, Rc, Rd, G["ankle"], G["ball"], G["way"], W_, palm={q: -person.ap(Rc, (0, (1 - 2 * q) * 1., 0)) * push[:, None] - person.UP * (1 - push[:, None]) for q in (0, 1)}, curl=.18 + .14 * push)

    P, behind = person.between(c, p, down, seat, want, stand, pose)
    J = pose(P, pose(P))
    return c, p, J, dict(G=G, down=down, behind=behind, up=up, took=took, go=go, want=want, seat=seat)


def check(c, p, J, S):
    """What a person must keep, whoever it is."""
    off = np.argmax(S["down"] < .97)
    heel = np.min([J[f"heel{q}"][:, 0] for q in (0, 1)], 0)
    com = p.centre(J)
    i = np.argmax(S["down"] < .86)
    print("person: the seat lets go at %.2f s, the weight then %.0f mm ahead of the heels %s" % (c.t[off], 1000 * (com[i, 0] - heel[i]), "ok" if com[i, 0] > heel[i] else "LOOK it falls back"))
    print("person: short reach", {q: "%.0f mm" % (1000 * v.max()) for q, v in J["short"].items() if v.max() > .004} or "none")
    st = (c.t > S["go"] - .5) & (c.t < S["go"] - .38)
    print("person: trunk %.0f degrees forward at most; head %.2f m high seated, %.2f standing" % (np.degrees(np.arccos(np.clip(move_dir(J)[:, 2], -1, 1))).max(), J["crown"][0, 2], J["crown"][st, 2].mean()))


def move_dir(J):
    return person._u(J["chest"] - J["pelvis"])


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    old = float(sys.argv[2]) if len(sys.argv) > 2 else 0.
    c, p, J, S = act(old)
    check(c, p, J, S)
    body = {q: J[q] for q in ("chest", "nose", "wrist0", "wrist1", "knee0", "knee1")}
    fps = 24
    fr = {q: c.frames(x) for q, x in body.items()}
    P = person.planted(c, J, S['G'])
    move.audit(fr, fps, middle=('chest',), passive=('wrist0', 'wrist1'), planted=P)
    a = int((S['go'] + .3) * fps)                                                        # only where it walks on
    move.walks(c.frames(J['pelvis'])[a:], np.stack([c.frames(S['G']['on'][q]) for q in (0, 1)], 1)[a:], fps, p.stand, old=old)
    v, f, w, rest = p.skin()
    V = p.dress(person.frames(c, J), v, f, w, rest)
    k = p.k
    sx, sz = .23, SEAT
    rod = lambda a, b, r, tone=.5: grey.limb(grey.tube((0, 0, 0), (0, 0, 1.), r, tone=tone), a, b)
    seat = grey.join(*[rod((a, b, 0), (a, b, SEAT - .03), .016, .45) for a in (-.17, .21) for b in (-.19, .19)], *[rod((a, -.19, SEAT - .024), (a, .19, SEAT - .024), .024) for a in np.linspace(-.17, .21, 9)])
    ahead = move.operator(c.frames(J['chest']), fps, f=.8)                                # somebody films it: the camera goes along, a little late
    at = lambda i: np.array([.25 + .85 * ahead[i, 0], 0, .80 * p.tall / 1.72])
    draw = lambda i: grey.Look(at(i) + (1.5, 3.6, .40), at(i), lens=42, size=(960, 540), ground=0.)([grey.mesh(V[i], f, step=.0055), seat], text=str(i))
    fr = grey.film(draw, len(V), os.path.join(out, "frames"), os.path.join(out, "person.mp4"), fresh="on" not in sys.argv)
    if fr:
        grey.strip(fr, os.path.join(out, "strip.jpg"), every=6, cols=8, width=300)
