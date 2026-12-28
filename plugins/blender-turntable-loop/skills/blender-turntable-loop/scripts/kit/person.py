"""A person, or anything that stands upright on two legs: joints first, then one skin over them. numpy only.
    from kit import person;  p = person.Person(tall=1.72, heads=7.6)
    J = p.solve(pelvis, Rh, Rc, Rd, ankle, ball, way, wrist)        every joint, on every moment of the clock, from what moves: pelvis, trunk, head, feet, hands
    v, f, w, rest = p.skin();  V = p.dress(c.frames of J, v, f, w, rest)     the body in grey, or for kit/skinned.py
Proportions are numbers, not a mesh: a child is heads=5.5, a cartoon hero heads=8.5 with wide shoulders, a mascot heads=3. The lengths of a grown body are shares of its height as measured on many people
(thigh .245, shank .246, trunk .288, upper arm .186, forearm .146, hand .108, foot .152); real ones differ by some per cent. For a likeness measure the photo.
x ahead, y to the person's left, z up, metres. Side 0 = left, 1 = right."""
import numpy as np

from . import flesh, move

UP = np.array([0, 0, 1.])
MASS = dict(trunk=.497, head=.081, uarm=.028, farm=.016, hand=.006, thigh=.100, shank=.0465, foot=.0145)      # shares of the weight, arms and legs each


def _u(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


def turn(yaw=0., lean=0., side=0.):
    """Frames of a trunk part or a head (n, 3, 3), columns ahead, left, up. Degrees: yaw to the left +, lean forward +, side to the left +."""
    y, l, s = np.broadcast_arrays(*[np.atleast_1d(np.radians(np.asarray(q, float))) for q in (yaw, lean, side)])
    cy, sy, cl, sl, cs, ss, o, i = np.cos(y), np.sin(y), np.cos(l), np.sin(l), np.cos(-s), np.sin(-s), 0 * y, 0 * y + 1
    Z = np.stack([cy, -sy, o, sy, cy, o, o, o, i], -1).reshape(-1, 3, 3)
    Y = np.stack([cl, o, sl, o, i, o, -sl, o, cl], -1).reshape(-1, 3, 3)
    X = np.stack([i, o, o, o, cs, -ss, o, ss, cs], -1).reshape(-1, 3, 3)
    return Z @ Y @ X


def ap(R, v):
    return np.einsum("nij,...j->ni" if np.ndim(v) == 1 else "nij,nj->ni", R, np.asarray(v, float))


def two(S, W, a, b, pole):
    """Two bones from S to W, bent towards the pole. Returns the joint between, the end (pulled in when it is out of reach), how far it fell short."""
    d = W - S
    n = np.linalg.norm(d, axis=1)
    m = np.clip(n, abs(a - b) * 1.05, (a + b) * .9985)
    u = d / np.maximum(n, 1e-9)[:, None]
    x = (a * a - b * b + m * m) / (2 * m)
    h = np.sqrt(np.maximum(a * a - x * x, 0))
    q = _u(pole - (pole * u).sum(1, keepdims=True) * u)
    return S + u * x[:, None] + q * h[:, None], S + u * m[:, None], np.maximum(n - m, 0)


class Person:
    def __init__(s, tall=1.72, heads=7.6, shoulders=1., hips=1., legs=1., build=0., old=0.):
        """heads: how many of its own heads it is tall (grown 7.5, eight years 6.3, two years 5, a comic hero 8.5, a mascot 3). shoulders, hips: widths, 1 = usual. legs: 1.05 = longer legs, the trunk gives them up.
        build: -1 thin, 0, 1 heavy. old 0..1: the upper back is rounder, the head further forward, belly lower, flesh thinner on arms and legs."""
        s.tall, s.build, s.old = tall, build, old
        s.head = tall / heads
        H = s.H = (tall - s.head) / (1 - 1 / 7.5)                                       # the body's own height scale: the head is measured by itself
        s.k = H / 1.72
        s.thigh, s.shank, s.ankle = .245 * H * legs, .246 * H * legs, .039 * H
        s.trunk = .288 * H - (legs - 1) * .491 * H
        s.uarm, s.farm, s.palm, s.finger = .186 * H, .146 * H, .055 * H, .050 * H
        s.wide, s.hip = .108 * H * shoulders, .052 * H * hips                            # half widths between the joints
        s.foot, s.heel, s.toe = .098 * H, .036 * H, .042 * H                             # ankle to ball, ankle to heel (back), ball to tip
        s.neck = .052 * H + .05 * s.head
        s.stand = s.thigh + s.shank + s.ankle                                           # the hip joint's height with straight legs

    def solve(s, pelvis, Rh, Rc, Rd, ankle, ball, way, wrist, palm=None, curl=.3, out=0., knees=0., limp=None):
        """All joints. pelvis (n, 3): the middle between the hip joints. Rh, Rc, Rd: frames of hips, chest, head (turn()): the spine bends between hips and chest by itself, spread over its length, and the neck between chest and head.
        ankle, ball: {side: (n, 3)} (move.soles gives both), way: {side: heading in radians}. wrist: {side: (n, 3)} wanted; the shoulder girdle goes along with it: forward, up and across, as a real one does.
        palm: {side: (n, 3)} where the palm looks (default: to the body). curl 0..1, a number or {side: ...}: fingers flat to a fist. out: elbows further out (+) or in; knees: further out.
        limp: {side: (seconds a step, hertz)}: the hand hangs on after the forearm like a leaf spring (8 a runner, 4 a stroller), never more than some 35 degrees.
        Returns a dict of joints (n, 3) and of the sides (n, 3) that flesh needs; 'short': {part: how far the reach fell short}."""
        n = len(pelvis)
        J, S, T = dict(pelvis=pelvis), {}, s.trunk
        get = lambda q, k, d=0.: (q.get(k, d) if isinstance(q, dict) else q)
        zh, zc, zd = Rh[:, :, 2], Rc[:, :, 2], Rd[:, :, 2]
        stoop = .16 * s.old
        a = _u(zh + .10 * Rh[:, :, 0])                                                   # the small of the back is hollow, the upper back round
        b = _u(.55 * zh + .45 * zc - .06 * Rh[:, :, 0])
        e = _u(zc + (.10 + stoop) * Rc[:, :, 0])
        J["waist"] = pelvis + .30 * T * a
        J["ribs"] = J["waist"] + .34 * T * b
        J["chest"] = J["ribs"] + .42 * T * e                                            # where the neck begins
        m = _u(.5 * zc + .5 * zd + (.22 + .35 * s.old) * Rc[:, :, 0])
        J["head"] = J["chest"] + s.neck * m                                             # where the skull turns on the neck
        J["crown"] = J["head"] + .80 * s.head * zd
        J["nose"] = J["head"] + .30 * s.head * zd + .50 * s.head * Rd[:, :, 0]
        S["spine0"], S["spine1"], S["spine2"] = Rh[:, :, 1], _u(Rh[:, :, 1] + Rc[:, :, 1]), Rc[:, :, 1]
        S["neck"], S["head"] = _u(Rc[:, :, 1] + Rd[:, :, 1]), Rd[:, :, 1]
        J["short"] = {}
        for k in (0, 1):
            g = 1 - 2 * k
            sh0 = J["chest"] + ap(Rc, (-.012 * s.k, g * s.wide, -.045 * s.k))
            W = np.asarray(wrist[k], float)
            q = np.einsum("nji,nj->ni", Rc, W - sh0) / (s.uarm + s.farm)                 # the hand as the chest sees it
            f = np.clip(q[:, 0], -.6, 1.2)
            up = np.clip(q[:, 2] + .25, 0, 1.2)
            cross = np.clip(-g * q[:, 1], 0, 1)
            sh = sh0 + ap(Rc, np.stack([(.050 * f + .02 * cross) * s.k, -g * (.030 * np.abs(f) + .035 * cross + .02 * up) * s.k, (.058 * up + .012 * np.clip(f, 0, 1)) * s.k], 1))
            wide_ = (.42 + get(out, k) + .35 * up)
            pole = ap(Rc, np.stack([-.85 + .25 * up, g * wide_ * np.ones(n), -.55 + 0 * up], 1))
            el, wr, lost = two(sh, W, s.uarm, s.farm, pole)
            u1, u2 = _u(el - sh), _u(wr - el)
            hinge = _u(np.cross(u1, _u(pole)))                                          # the elbow's axis: to the left on both arms
            d = u2
            if limp is not None and k in limp:                                          # a hand set stiff on its forearm is the first thing that looks like a doll's
                d = _u(np.stack([move.spring(u2[:, j], limp[k][0], limp[k][1], .75) for j in range(3)], 1))
                far = np.degrees(np.arccos(np.clip((d * u2).sum(1), -1, 1)))
                d = _u(u2 + (d - u2) * np.minimum(1, 35 / np.maximum(far, 1e-6))[:, None])
            pm = -g * hinge if palm is None or palm.get(k) is None else np.asarray(palm[k], float)
            pm = _u(pm - (pm * d).sum(1, keepdims=True) * d)
            cu = np.radians(12 + 75 * np.broadcast_to(np.asarray(get(curl, k, .3), float), (n,)))[:, None]
            J[f"clav{k}"], J[f"sh{k}"], J[f"elbow{k}"], J[f"wrist{k}"] = J["chest"] - .03 * s.k * zc, sh, el, wr
            J[f"knuckle{k}"] = wr + s.palm * _u(d + .10 * pm)
            J[f"tip{k}"] = J[f"knuckle{k}"] + s.finger * (np.cos(cu) * d + np.sin(cu) * pm)
            S[f"clav{k}"], S[f"uarm{k}"], S[f"farm{k}"] = Rc[:, :, 0], hinge, _u(hinge * .5 - .5 * g * pm)
            S[f"hand{k}"] = S[f"finger{k}"] = np.cross(pm, d)
            J["short"][f"hand{k}"] = lost
            hp = pelvis + ap(Rh, (0, g * s.hip, 0))
            h = np.broadcast_to(np.asarray(way[k], float), (n,))
            ah = np.stack([np.cos(h), np.sin(h), 0 * h], 1)
            le = np.stack([-np.sin(h), np.cos(h), 0 * h], 1)
            u_ = _u(np.asarray(ankle[k], float) - hp)                                   # the knee is a hinge across the body: ahead under a hanging leg, BELOW when the heel is tucked up behind. A fixed "forward" flips over there
            pole = np.cross(u_, _u(le + .55 * Rh[:, :, 1])) + g * (.06 + get(knees, k)) * Rh[:, :, 1]
            kn, an, lost = two(hp, np.asarray(ankle[k], float), s.thigh, s.shank, pole)
            J[f"hip{k}"], J[f"knee{k}"], J[f"ankle{k}"] = hp, kn, an
            miss = an - ankle[k]
            bl = np.asarray(ball[k], float) + miss
            J[f"ball{k}"] = bl
            t_ = _u(bl - an)                                                            # the sole: down the foot, and its heel behind the ankle
            down = _u(np.cross(t_, le))
            down = down * np.sign((down * -UP).sum(1, keepdims=True) + 1e-9)
            flat = _u(ah * (t_ * ah).sum(1, keepdims=True) + UP * (t_[:, 2:] + .30))     # the foot's sole line, the ankle stands above it
            J[f"heel{k}"] = an - s.heel * flat + .55 * s.ankle * down
            J[f"toe{k}"] = bl + s.toe * _u(ah + .0 * UP)
            S[f"thigh{k}"], S[f"shank{k}"], S[f"foot{k}"], S[f"toes{k}"] = _u(Rh[:, :, 1] + le), le, le, le
            J["short"][f"foot{k}"] = lost
        J["side"] = S
        return J

    def bones(s, J):
        """name -> (from, to, side)"""
        S = J["side"]
        B = dict(spine0=("pelvis", "waist"), spine1=("waist", "ribs"), spine2=("ribs", "chest"), neck=("chest", "head"), head=("head", "crown"))
        for k in (0, 1):
            B.update({f"clav{k}": (f"clav{k}", f"sh{k}"), f"uarm{k}": (f"sh{k}", f"elbow{k}"), f"farm{k}": (f"elbow{k}", f"wrist{k}"), f"hand{k}": (f"wrist{k}", f"knuckle{k}"), f"finger{k}": (f"knuckle{k}", f"tip{k}"),
                      f"thigh{k}": (f"hip{k}", f"knee{k}"), f"shank{k}": (f"knee{k}", f"ankle{k}"), f"foot{k}": (f"heel{k}", f"ball{k}"), f"toes{k}": (f"ball{k}", f"toe{k}")})
        return {q: (J[a], J[b], S[q]) for q, (a, b) in B.items()}

    def centre(s, J, load=()):
        """The centre of mass (n, 3). load: [(place (n, 3), share of the body's weight)] for what it carries."""
        P = [(J["pelvis"], J["chest"], MASS["trunk"]), (J["head"], J["crown"], MASS["head"])]
        for k in (0, 1):
            P += [(J[f"sh{k}"], J[f"elbow{k}"], MASS["uarm"]), (J[f"elbow{k}"], J[f"wrist{k}"], MASS["farm"]), (J[f"wrist{k}"], J[f"tip{k}"], MASS["hand"]), (J[f"hip{k}"], J[f"knee{k}"], MASS["thigh"]),
                  (J[f"knee{k}"], J[f"ankle{k}"], MASS["shank"]), (J[f"heel{k}"], J[f"toe{k}"], MASS["foot"])]
        return move.centre(P + [(p, p, m) for p, m in load])

    def ready(s, feet=(.0, .0), turned=8.):
        """It stands at rest, arms a little away, one moment: what skin() grows on, and a first look at the proportions."""
        a = np.radians(turned)
        an, bl = {}, {}
        for k in (0, 1):
            g = 1 - 2 * k
            an[k] = np.array([[0., g * s.hip * 1.15, s.ankle]])
            bl[k] = an[k] + [[s.foot * np.cos(a), g * s.foot * np.sin(a), -.62 * s.ankle]]
        P = np.array([[0, 0, s.stand - .006 * s.k]])
        R = turn(0.)
        low = P[0, 2] + s.trunk - .30 * s.k
        wr = {k: np.array([[.05 * s.k, (1 - 2 * k) * (s.wide + .24 * s.k), low - .20 * s.k]]) for k in (0, 1)}
        return s.solve(P, R, R, R, an, bl, {0: np.array([a]), 1: np.array([-a])}, wr, curl=.15)

    def flesh(s, J=None):
        """The volumes of a body at rest, on ready(): soft, no clothes, no sex, no face to speak of: what a grey draft and a dressed figure stand on. Change or add volumes before skin() for a likeness."""
        J = J or s.ready()
        j = {q: x[0] for q, x in J.items() if q not in ("side", "short")}
        k, fat, thin = s.k, 1 + .22 * s.build, 1 - .12 * s.old + .10 * s.build
        F, Y, X = flesh.Flesh(), np.array([0, 1., 0]), np.array([1., 0, 0])
        w, h = s.wide / (.108 * 1.72 * k), s.hip / (.052 * 1.72 * k)
        E = lambda c, r, m=.03, T=None: F.ball(c, np.asarray(r) * k, T, melt=m * k)
        P, Wa, Ri, C, He = (j[q] for q in ("pelvis", "waist", "ribs", "chest", "head"))
        at = lambda c, *d: c + k * np.array(d)
        E(at(P, -.012, 0, .035), (.104 * fat, .150 * h, .100))
        E(at(Wa, .006, 0, .0), (.096 * fat, .140 * (.5 + .5 * h) * fat, .125), .07)
        E(at(P, .030 + .02 * s.old, 0, .085), (.085 * fat ** 2, .118 * fat, .100), .05)
        E(at(Ri, .004, 0, .035), (.108, .145 * (.45 + .55 * w), .160), .07)
        E(at(C, -.006, 0, -.085), (.092, .150 * w, .085), .05)
        E(at(C, -.050 - .015 * s.old, 0, -.110), (.060, .120 * w, .110), .05)
        n = len(F.q)
        E(at(C, .055, .068 * w, -.135), (.045 * fat, .072 * w, .052), .05)                 # breast muscle
        E(at(P, -.068, .068 * h, -.040), (.070 * fat, .080 * h, .085), .045)               # seat
        F.both(n)
        F.limb(at(C, -.012, 0, -.02), He + (0, 0, .02 * k), .056 * k, .053 * k, melt=.035 * k)
        q = s.head / .226
        G = lambda c, r, m=.02, T=None: F.ball(He + q * np.array(c), np.asarray(r) * q, T, melt=m * q)
        G((.010, 0, .098), (.096, .074, .084))
        G((.040, 0, .050), (.052, .056, .066), .03)
        G((.062, 0, .004), (.030, .034, .024), .03)                                        # chin
        F.limb(He + q * np.array([.090, 0, .078]), He + q * np.array([.108, 0, .042]), .008 * q, .013 * q, melt=.014 * q)
        n = len(F.q)
        G((.076, .032, .078), (.016, .017, .013), .012)
        F.cut()
        G((.072, .034, .096), (.018, .024, .009), .012)                                    # the brow over it
        G((-.004, .076, .064), (.016, .007, .030), .006)                                   # ear
        F.both(n)
        n = len(F.q)
        a, b = j["clav0"], j["sh0"]
        F.limb(at(a, -.02, .03, .015), at(b, -.01, -.022, -.004), .052 * k, .036 * k, melt=.06 * k)
        E(at(b, .0, -.004, -.022), (.047 * thin, .040 * thin, .058), .05)
        el, wr, kn, tp = j["elbow0"], j["wrist0"], j["knuckle0"], j["tip0"]
        F.limb(b, el, .043 * k * thin, .035 * k * thin, melt=.04 * k)
        F.limb(b + .35 * (el - b) + (.012 * k, 0, 0), b + .75 * (el - b) + (.010 * k, 0, 0), .034 * k * thin, .030 * k * thin, melt=.03 * k)
        F.limb(el, el + .32 * (wr - el), .035 * k * thin, .0375 * k * thin, melt=.03 * k).limb(el + .3 * (wr - el), wr, .0375 * k * thin, .0245 * k, melt=.03 * k)
        side = _u(J["side"]["hand0"][0])                                                   # over the knuckles
        pm = _u(np.cross(_u(kn - wr), side))
        F.limb(wr, kn, .024 * k, .030 * k, melt=.014 * k, flat=(pm, .50)).limb(wr + .6 * (kn - wr) - .020 * k * side, kn - .022 * k * side, .017 * k, .015 * k, melt=.012 * k).limb(wr + .6 * (kn - wr) + .018 * k * side, kn + .022 * k * side, .017 * k, .015 * k, melt=.012 * k)
        for i, (o, l) in enumerate(((-.029, .88), (-.010, 1.), (.010, .95), (.028, .76))):
            F.limb(kn + o * k * side * (1 if side[0] < 0 else -1), kn + (tp - kn) * l + o * 1.05 * k * side * (1 if side[0] < 0 else -1), .0098 * k, .0080 * k, melt=.0025 * k)
        fore = side * (1 if side[0] > 0 else -1)                                           # the thumb goes ahead
        F.rope([wr + .15 * (kn - wr) + .012 * k * fore, wr + .62 * (kn - wr) + .040 * k * fore, wr + 1.02 * (kn - wr) + .050 * k * fore], np.array([.016, .0125, .0095]) * k, melt=.010 * k)
        hp, ke, an, bl, he, to = (j[q_] for q_ in ("hip0", "knee0", "ankle0", "ball0", "heel0", "toe0"))
        F.limb(hp + (0, .008 * k, -.02 * k), ke, .083 * k * thin * fat ** .5, .050 * k, melt=.05 * k)
        F.limb(hp + .25 * (ke - hp) + (.018 * k, 0, 0), hp + .8 * (ke - hp) + (.012 * k, 0, 0), .060 * k * thin, .046 * k * thin, melt=.04 * k)
        E(at(ke, .014, 0, .0), (.036, .038, .046), .045)
        F.limb(ke, an, .046 * k * thin, .031 * k, melt=.025 * k)
        F.limb(ke + .12 * (an - ke) - (.016 * k, 0, 0), ke + .50 * (an - ke) - (.014 * k, 0, 0), .043 * k * thin, .034 * k * thin, melt=.035 * k)
        d = _u((bl - an) * (1, 1, 0))
        F.ball(he + .024 * k * d + (0, 0, .014 * k), np.array([.034, .030, .032]) * k, melt=.02 * k)
        F.limb(an + (0, 0, -.006 * k), bl + (0, 0, .012 * k), .036 * k, .030 * k, melt=.03 * k)
        F.limb(he + .03 * k * d + (0, 0, .008 * k), bl + (0, 0, .004 * k), .028 * k, .036 * k, melt=.02 * k, flat=(UP, .72))
        F.limb(bl + (0, 0, .002 * k), to - .008 * k * d, .037 * k, .028 * k, melt=.015 * k, flat=(UP, .55))
        F.both(n)
        return F

    def skin(s, h=None, F=None):
        """The skin at rest and who carries it: v, f, w and the bones at rest (give all four to dress()). h: mesh width (default 9 mm on a grown one; hands and face near the lens want a skin of their own)."""
        J = s.ready()
        F = F or s.flesh(J)
        v, f = F.skin(h or .0088 * s.k)
        B = s.bones(J)
        names = list(B)
        A, E, S = (np.stack([B[q][i][0] for q in names]) for i in range(3))
        r = dict(spine0=.13, spine1=.12, spine2=.13, neck=.055, head=.085 * s.head / .226 / s.k, clav=.055, uarm=.046, farm=.034, hand=.026, finger=.018, thigh=.078, shank=.044, foot=.034, toes=.028)
        w = flesh.weights(v, f, A, E, np.array([r[q] if q in r else r[q[:-1]] for q in names]) * s.k, soften=7)
        return v, f, w, (names, A, E, S)

    def dress(s, J, v, f, w, rest, fps=24, loose=1.):
        """The skin on every frame (n, points, 3). J: solve()'s joints taken at frames (person.frames(c, J)). loose: how much belly and seat follow late."""
        names, A, E, S = rest
        B = s.bones(J)
        V = flesh.pose(v, f, w, (A, E, S), tuple(np.stack([B[q][i] for q in names], 1) for i in range(3)))
        if loose:
            belly = np.clip(1 - np.linalg.norm((v - (E[names.index("spine0")] + s.k * np.array([.09, 0, -.03]))) / (np.array([.12, .15, .13]) * s.k), axis=1), 0, 1)
            V = flesh.jiggle(V, loose * (.7 + .3 * s.build) * belly, fps, f=3.6, z=.4, most=.012 * s.k)
        return V


    def muscles(s, rest):
        """The big muscles as `flesh.work` wants them, for the skin of this person at rest (the last of what skin() gives). Where each begins, is thickest and holds was measured on an open skeleton with every muscle; a longer or wider body carries them along."""
        names, A, E, S = rest
        M = {}
        for k in (0, 1):
            g = 1 - 2 * k

            def on(bone, u, front, out):
                """A place by its bone: how far down it, how far to the front and to the outside, all in shares of its length."""
                i = names.index(bone)
                L = np.linalg.norm(E[i] - A[i])
                return i, A[i] + u * (E[i] - A[i]) + L * np.array([front, g * out, 0])
            for q, (b0, u0, f0, o0), (b1, u1, f1, o1), r in MUSCLES:
                b0, b1 = (b if b == "spine0" else f"{b}{k}" for b in (b0, b1))
                i, x = on(b0, u0, f0, o0)
                j, y = on(b1, u1, f1, o1)
                M[f"{q}{k}"] = (i, x, j, y, r * s.k)
        return M

    def works(s, J, V, v, f, rest, fps=24, kg=70., held=None, on=None, say=True):
        """The dressed body V with its muscles at work: thick where they are short, hard where they carry. J: the same frames as dress() had. held: {side: kilos} in the hands. The same act with an empty hand and with ten kilos is not the same picture. Returns V and what `effort` found."""
        from .effort import effort
        names, A, E, S = rest
        B = s.bones(J)
        X = effort(J, fps, kg=kg, held=held, on=on, say=say)
        U, load = X["use"], {}
        for k in (0, 1):
            pos, neg = (lambda q: np.clip(U[f"{q}{k}"], 0, 1)), (lambda q: np.clip(-U[f"{q}{k}"], 0, 1))
            load.update({f"biceps{k}": neg("elbow"), f"triceps{k}": pos("elbow"), f"shoulder{k}": neg("shoulder"), f"thigh_front{k}": pos("knee"), f"thigh_back{k}": np.maximum(neg("knee"), .7 * pos("hip")), f"calf{k}": pos("ankle"), f"seat{k}": pos("hip")})
        V = flesh.work(V, f, v, (A, E, S), tuple(np.stack([B[q][i] for q in names], 1) for i in range(3)), s.muscles(rest), {q: x ** .6 * (.5 if q[:5] in ("thigh", "seat0", "seat1") else 1.) for q, x in load.items()}, say=False, firm=.34 - .12 * max(s.build, 0) - .10 * s.old)
        return V, X


# name, where it begins, where it holds (bone, share of its length, front, outside), half its width on a body of 1.72 m
MUSCLES = (("biceps", ("uarm", .10, .07, .0), ("farm", .13, .05, .0), .036), ("triceps", ("uarm", .10, -.11, .02), ("farm", .01, -.07, .0), .038), ("shoulder", ("clav", .85, .0, .10), ("uarm", .42, .0, .08), .040),
           ("thigh_front", ("thigh", .06, .10, .05), ("shank", .09, .08, .0), .060), ("thigh_back", ("thigh", .10, -.09, .0), ("shank", .12, -.06, .0), .048), ("calf", ("thigh", .97, -.05, .0), ("foot", .02, .0, .0), .050), ("seat", ("spine0", .35, -.45, .35), ("thigh", .30, -.09, .04), .075))


def frames(c, J):
    """solve() at every step of the clock -> the same dict, one row a frame."""
    return {k: ({q: c.frames(x) for q, x in v.items()} if isinstance(v, dict) else c.frames(v)) for k, v in J.items()}


def feet(c, falls, size, took=.42, step=.65, lift=.03, **sole):
    """Feet set by hand, where every step has its reason (a turn, a rise, a stumble; a steady walk: move.gait). falls: {side: [(lands at second, x, y, heading in degrees), ...]}, the first row is where it stands at the start.
    took: a full step's time in the air; short ones are quicker. size: Person.foot. Returns dict: F (the ball's place on the ground), on (it carries), way (radians), ankle, ball, each {side: ...}."""
    t, n = c.t, len(c.t)
    R = dict(F={}, on={}, way={}, ankle={}, ball={})
    for k in (0, 1):
        L = falls[k]
        F, on, hd = np.tile([L[0][1], L[0][2], 0.], (n, 1)).astype(float), np.ones(n), np.full(n, float(L[0][3]))
        for (_, x0, y0, h0), (at, x1, y1, h1) in zip(L, L[1:]):
            far = np.hypot(x1 - x0, y1 - y0)
            go = took * np.clip((far + .004 * abs(h1 - h0)) / step, .6, 1.05)
            w = np.clip((t - (at - go)) / go, 0, 1)
            m = w ** 1.12
            m = m * m * (3 - 2 * m)
            now = (w > 0)[:, None]
            F = np.where(now, np.stack([x0 + (x1 - x0) * m, y0 + (y1 - y0) * m, (.35 * lift + .65 * lift * min(far / step, 1)) * np.sin(np.pi * w) ** 1.5], 1), F)
            on, hd = np.where((w > 0) & (w < 1), 0., on), np.where(w > 0, h0 + (h1 - h0) * m, hd)
        R["F"][k], R["on"][k], R["way"][k] = F, on, np.radians(hd)
        q = dict(stand=13.9, peel=47, hang=4, reach=-3, off=.45)                          # 13.9: the line from ball to ankle in Person.ready(), the whole sole on the ground
        q.update(sole)
        an, bl, a = move.soles(c, F, on, R["way"][k], size, **q)
        up = size * (.151 + .367 * np.sin(np.radians(np.maximum(q["stand"] - a, 0))))    # the ball's joint lies above the ground; while only the heel stands, the ankle rides over it
        go = .219 * size * np.sin(np.radians(np.maximum(q["stand"] - a, 0)))[:, None] * np.stack([np.cos(R["way"][k]), np.sin(R["way"][k]), 0 * t], 1)
        R["ankle"][k], R["ball"][k] = an + up[:, None] * UP - go, bl + up[:, None] * UP - go
    return R


def planted(c, J, G):
    """What stands on the ground, film frames, ready for move.audit(planted=...). Give the audit THIS, not the ankle: a foot rolls, so the ankle travels while nothing slides; only the part that lies on the ground must stay (the heel first, then the ball)."""
    R = {}
    for k in (0, 1):
        for part in ("heel", "ball"):
            x = J[f"{part}{k}"]
            low = x[:, 2] - np.percentile(x[G["on"][k] > .5, 2], 5)
            on = (G["on"][k] > .5) & (low < .004)
            R[f"{part}{k}"] = (c.frames(x), c.frames(on.astype(float)) > .99)
    return R


def over(c, G, soon=.12, to_side=.55, wide=.42, lead=.06):
    """Where the weight wants to be, seen from above (n, 2), from the feet of feet(): ahead it goes evenly between them, to the side over the one that carries, and gets there a little before it is alone."""
    even = lambda x, sec: np.stack([np.convolve(np.pad(x[:, j], int(sec / c.dt), "reflect", reflect_type="odd"), np.hanning(2 * int(sec / c.dt) + 3)[1:-1] / np.hanning(2 * int(sec / c.dt) + 3).sum(), "valid") for j in range(x.shape[1])], 1)
    M = np.stack([.62 * G["F"][k][:, :2] + .38 * G["ankle"][k][:, :2] for k in (0, 1)], 1)
    w = np.stack([G["on"][k] for k in (0, 1)], 1) + .02
    m = np.hanning(int(.17 / c.dt) | 1)
    w = np.stack([np.convolve(np.pad(w[:, k], len(m) // 2, "edge"), m / m.sum(), "valid") for k in (0, 1)], 1)
    w /= w.sum(1, keepdims=True)
    mid = move.shift(even(M.mean(1), wide), c.dt, -lead)                                # a walker is a little ahead of the middle of the feet: it falls into the step
    h = np.arctan2(sum(np.sin(G["way"][k]) for k in (0, 1)), sum(np.cos(G["way"][k]) for k in (0, 1)))
    left = np.stack([-np.sin(h), np.cos(h)], 1)
    out = (((M * w[..., None]).sum(1) - mid) * left).sum(1)
    return mid + left * move.shift(move.spring(to_side * out[:, None], c.dt, 1.9, .9), c.dt, -soon), w


def within(c, P, pose, soft=.16, rounds=3):
    """The hips come down where a leg would not reach: at a long step, at the push-off. A leg that is too short slides its foot or snaps its knee; a real body sinks a little, early and evenly."""
    n = int(soft / c.dt) | 1
    k = np.hanning(n + 2)[1:-1]
    k /= k.sum()
    P = P.copy()
    for _ in range(rounds):
        J = pose(P)
        need = np.maximum(J["short"]["foot0"], J["short"]["foot1"]) * 1.1
        if need.max() < .001:
            break
        q = np.pad(need, n, "edge")
        q = np.max(np.lib.stride_tricks.sliding_window_view(q, n), 1)                    # the deepest need nearby
        P[:, 2] -= np.convolve(np.pad(q, n // 2, "edge"), k, "valid")[n // 2 + 1:][:len(P)] if len(q) > len(P) else q
    return P


def rise(c, begin, took=1.8, old=0., away=.36):
    """Getting up out of a seat. Returns down (1 sits, 0 stands) and lean (degrees, forward) for every step of the clock.
    Four parts, whoever it is: the trunk swings forward while the seat still carries (its speed is what lifts); the seat lets go near the deepest lean, weight over the feet; the legs push up, the trunk comes up later than the knees;
    then balance: a little too far, and back, before the first step. took: young 1.5, usual 1.8, old 2.5 to 4, with a rock or two before it. away: share of the time at which the seat lets go."""
    q = np.clip((c.t - begin) / took, 0, 1)
    z = np.clip((q - away) / (.94 - away), 0, 1)
    z = z ** (1.05 + .25 * old)
    down = 1 - z * z * z * (10 - 15 * z + 6 * z * z)
    top = 42 + 12 * old
    lean = move.trace(c, {min(0., begin - 1.): 0., begin - .02: 0., begin + (away + .03) * took: top, begin + (.62 + .06 * old) * took: .62 * top, begin + .93 * took: 6 + 8 * old, begin + 1.12 * took: -2 + 4 * old, begin + 1.45 * took: 2 + 5 * old, c.t[-1] + 2: 2 + 5 * old}, begin=min(0., begin - 1.), soft=7)
    return down, lean


def sit(c, begin, took=1.0, old=0.):
    """Sitting down: down (0 stands, 1 sits), lean. The trunk goes forward WHILE the seat goes back and down, slowly, then faster; the last hand's breadth is dropped; only then the trunk comes up."""
    q = np.clip((c.t - begin) / took, 0, 1)
    down = np.where(q < .86, .84 * (q / .86) ** 1.75, .84 + .16 * np.clip((q - .86) / .14, 0, 1) ** 1.2)
    top = 34 + 10 * old
    lean = move.trace(c, {min(0., begin - 1.): 0., begin - .15: 0., begin + .45 * took: top, begin + .92 * took: top + 1, begin + took + .5: 4., begin + took + 1.1: -8., c.t[-1] + 2: -6.}, begin=min(0., begin - 1.), soft=7)
    return down, lean


def between(c, p, down, seat, stand_xy, height, pose, least=.0, early=.10, rounds=5):
    """The hips' way between a seat and standing, so that the weight is where it can be carried: on the seat they stay on the seat, off it the CENTRE OF MASS goes over the feet, not the hips. Nobody can rise with the weight behind the heels.
    down: from rise() or sit() (the lower of several: np.minimum). seat (3,): the hip joints' middle when seated (the seat's height + about .09). stand_xy (n, 2): where the weight belongs (over()). height (n,): hips when standing.
    pose(pelvis) -> joints: your own call of solve() with everything else already in it. Returns pelvis (n, 3), and behind (n,): how far, along the ground, the weight still lags as the seat lets go."""
    seat = np.asarray(seat, float)
    off = np.clip((1 - down) / max(early, 1e-3), 0, 1)
    off = off * off * (3 - 2 * off)
    P = np.c_[seat[:2] + (stand_xy - seat[:2]) * (1 - down)[:, None], height + (seat[2] - height) * down]
    for _ in range(rounds):
        gap = stand_xy - p.centre(pose(P))[:, :2]
        P[:, :2] += gap * off[:, None] * .9
        P[:, :2] = P[:, :2] * off[:, None] + seat[:2] * (1 - off[:, None])
    P = move.spring(P, c.dt, 5., 1.)
    P = within(c, P, pose)
    return P, np.linalg.norm(stand_xy - p.centre(pose(P))[:, :2], axis=1) * (down > .75) * (down < .98)


def go(c, p, xy, mood=0., look=None, arms=None, held=(), seed=0, uneven=.03, swing=1., ground=None, tug=None):
    """A person who gets somewhere on two legs, at any pace: stroll, walk, jog, sprint, speeding up, slowing down, round a bend. xy: (n, 2) the way over the ground for every c.t, with its own uneven speed (move.trace of a few places); below about 2 m/s it walks, above it runs, by the length of the legs.
    Everything else follows from speed, its change and the bend: length and beat of the steps, the rise and dip (a walker is highest over the standing leg, a runner lowest), lean, twist, arms (long and loose, or bent and pumping).
    mood -1 heavy, tired .. 1 light, eager. look: (n, 2) degrees of yaw (+ = to the left) and pitch (+ = DOWN, up is minus) added to the head (default: ahead, a little down). arms: {side: (n, 3)} wrists given by you (a load, a phone, a rail), held: sides whose arm does not swing. swing: how much the arms do. ground: height function of (x, y).
    tug: {side: (n, 3)} something pulls at that hand, in shares of the body's weight (move.tether gives it): the shoulder goes first, the trunk after it, then it leans against the pull and holds.
    Returns J (joints, for dress and bones) and G (feet: on, F, way, ankle, ball; speed, run 0..1, phase, heading). Steps set by hand, turns on the spot, getting up: feet(), rise()."""
    from types import SimpleNamespace
    dt, k, L = c.dt, p.k, p.stand
    pad = int(1.3 / dt)                                                                  # it was on its way before the first frame and goes on after the last
    wide = lambda x, how="reflect": None if x is None else np.pad(np.asarray(x, float), ((pad, pad), (0, 0)), "edge" if how == "edge" else "constant")
    e0, e1 = np.asarray(xy[1], float) - xy[0], np.asarray(xy[-1], float) - xy[-2]
    xy = np.concatenate([xy[0] + e0 * np.arange(-pad, 0)[:, None], np.asarray(xy, float), xy[-1] + e1 * np.arange(1, pad + 1)[:, None]])
    arms = None if arms is None else {q: wide(x, "edge") for q, x in arms.items()}
    look = None if look is None else wide(look, "edge")
    n = len(xy)
    t = np.arange(n) * dt + c.t[0] - pad * dt
    c = SimpleNamespace(t=t, dt=dt)
    v2 = np.gradient(xy, dt, axis=0)
    m = np.hanning(int(.25 / dt) | 1)
    m /= m.sum()
    calm = lambda x: np.convolve(np.pad(x, len(m) // 2, "reflect", reflect_type="odd"), m, "valid")
    v2 = np.stack([calm(v2[:, 0]), calm(v2[:, 1])], 1)
    v = np.linalg.norm(v2, axis=1)
    fwd = np.unwrap(np.arctan2(v2[:, 1], v2[:, 0] + 1e-9))
    if (v < .05).any() and (v >= .05).any():                                             # who stands keeps the way he faced
        i = np.flatnonzero(v >= .05)
        fwd = np.interp(np.arange(n), i, fwd[i])
    s = v / np.sqrt(L / .9)                                                              # speed for legs of this length
    run = np.clip((s - 1.85) / .55, 0, 1)
    run = move.spring(run * run * (3 - 2 * run), dt, 1.6, 1.)
    f = np.array([1, 0, 0.])
    walk_l, run_l = 1.17 * np.sqrt(np.maximum(s, .2)) * (1 + .05 * mood) * (1 - .22 * p.old), s / (1.36 + .010 * s * s) * (1 + .04 * mood)
    stride = (walk_l * (1 - run) + run_l * run) * L / .9
    down = (.61 - .03 * np.clip(s - 1.2, -1, 1)) * (1 - run) + np.clip(.46 - .035 * s, .22, .4) * run
    off = p.hip * (1.05 - .75 * run)                                                     # a runner's feet land nearly on one line
    path = np.c_[xy, 0 * t, fwd]
    homes = np.stack([np.c_[0 * off, off], np.c_[0 * off, -off]], 1)                    # at every moment its own: who walks and then runs brings the feet onto one line as he starts to run, and apart again after it
    walk_ = lambda first: move.gait(c, path, homes, stride, np.stack([first, first + .5], 1), down=down, lift=(.035 + .075 * run) * k + .02 * k * max(mood, 0), uneven=uneven, seed=seed, least=.5, **({} if ground is None else dict(ground=ground)))
    beat = np.zeros(n)                                                                   # phase added on the way: which foot goes first and when, and with which it arrives
    still = v < .15
    if still.any() and not still.all():                                                  # it sets off or stops on the way: that decides whether the body falls into its first step, and whether a foot is left behind at the end
        side_ = np.stack([-np.sin(fwd), np.cos(fwd)], 1)
        go_ = np.flatnonzero(~still)
        a0, b0 = go_[0], go_[-1]

        def strain(F, on, i0, i1):
            """How far the standing feet are from under the body, and how far apart both, between two moments."""
            d = [F[i0:i1, q, :2] - xy[i0:i1] - (1 - 2 * q) * off[i0:i1, None] * side_[i0:i1] for q in (0, 1)]
            f_ = [np.linalg.norm(x, axis=1) * (on[i0:i1, q] > .5) for q, x in enumerate(d)]
            return max(f_[0].max(), f_[1].max()) + max((f_[0] + f_[1]).max() - .7 * L, 0)
        w9 = int(1.1 / dt)
        if a0 > 0:
            beat = beat + min(np.arange(16) / 16, key=lambda q: strain(*walk_(beat + q)[:2], a0, min(a0 + w9, n)))
        if b0 < n - 1:
            m0, m1 = max(b0 - int(3.5 / dt), a0 + w9), max(b0 - int(.7 / dt), a0 + w9 + 1)
            ramp = np.clip((np.arange(n) - m0) / max(m1 - m0, 1), 0, 1)

            def ends(q):
                F, on = walk_(beat + q * ramp)[:2]
                return strain(F, on, max(b0 - w9 // 2, 0), min(b0 + w9, n)) + 2 * max(np.linalg.norm(F[-1, u, :2] - xy[-1] - (1 - 2 * u) * off[-1] * side_[-1]) for u in (0, 1))
            beat = beat + ramp * min(np.arange(-8, 8) / 16, key=lambda q: ends(q) + .05 * abs(q))
    F, on, ph = walk_(beat)
    ph = np.asarray(ph, float).reshape(-1) + beat
    r_ = run                                                                             # never one number for the whole take: a take may hold a walk and a run
    G = dict(F={}, on={}, way={}, ankle={}, ball={}, speed=v, run=run, phase=ph, heading=fwd)
    for q in (0, 1):
        g = 1 - 2 * q
        G["F"][q], G["on"][q], G["way"][q] = F[:, q], on[:, q], fwd + g * np.radians(7 - 4 * r_)
        sprint = np.clip((s - 5) / 2, 0, 1)
        easy = G["easy"] = (1 - run) * np.clip(np.clip((1.15 - s) / .9, 0, 1) + .35 * p.old, 0, 1)            # slowly, or old: the foot hardly rolls off, it is lifted and put
        an, bl, a = move.soles(c, F[:, q], on[:, q], G["way"][q], p.foot, stand=13.9, peel=(60 - 27 * easy) + 4 * r_, hang=4 + 22 * r_, reach=-3 + 9 * r_ + 8 * sprint, off=.45 + .08 * (1 - r_), late=1.3 + 1.5 * (1 - r_))
        z = np.sin(np.radians(np.maximum(13.9 - a, 0)))
        up, back = p.foot * (.151 + .367 * z), .219 * p.foot * z[:, None] * np.stack([np.cos(G["way"][q]), np.sin(G["way"][q]), 0 * t], 1)
        G["ankle"][q], G["ball"][q] = an + up[:, None] * UP - back, bl + up[:, None] * UP - back
    ph = np.asarray(ph, float).reshape(n, -1)[:, 0]
    w = 2 * np.pi * ph                                                                   # leg 0 lands at 0, leg 1 half a turn later
    mid = np.pi * down                                                                   # and stands straight under the body at this angle
    a_ = np.gradient(calm(v), dt)
    bend = v * np.gradient(calm(fwd), dt)
    a_, bend = calm(a_), calm(bend)
    lean = np.clip(np.degrees(np.arctan2(a_, 9.81)) * .75, -14, 24) + (2.5 + 2 * p.old) * (1 - run) + (4.5 + .6 * s) * run + 9 * p.old - 2.5 * mood
    into = np.clip(np.degrees(np.arctan2(bend, 9.81)) * .85, -24, 24)
    turned = 0.
    for q, h in (tug or {}).items():                                                     # quick: what the pull does to the body; slow: what the body does about it
        h = wide(h)
        quick, slow = move.spring(h, dt, 2.1, .45), move.spring(h, dt, .75, 1.)
        ahead = lambda x: x[:, 0] * np.cos(fwd) + x[:, 1] * np.sin(fwd)
        aside = lambda x: -x[:, 0] * np.sin(fwd) + x[:, 1] * np.cos(fwd)
        lean = lean + np.clip(150 * ahead(quick) - 215 * ahead(slow), -16, 20)
        into = into + np.clip(120 * aside(quick) - 170 * aside(slow), -14, 14)
        turned = turned + (2 * q - 1) * np.clip(170 * ahead(quick), -22, 26)
    wob = lambda rate, much, sd: much * move.unrest(t, seed + sd, 1, rate).ravel()
    bob = (.018 * np.cos(2 * (w - mid))) * (1 - run) * np.clip(s / 1.3, 0, 1.3) - ((.036 - .003 * np.clip(s - 2.4, 0, 6)) * np.cos(2 * (w - mid))) * run      # the faster, the shorter in the air, the less it can rise and fall
    low = (.010 + .012 * np.clip(s - 1, 0, 1)) * (1 - run) + .058 * run - .012 * mood + .03 * p.old
    z = p.stand + (bob - low) * k
    if ground is not None:
        z = z + move.spring(np.asarray(ground(xy[:, 0], xy[:, 1]), float), dt, 2., 1.)
    left = np.stack([-np.sin(fwd), np.cos(fwd), 0 * t], 1)
    sway = (.022 * (1 - run) + .008 * run) * k * np.cos(w - mid)
    rests = move.spring(np.clip((.16 - v) / .1, 0, 1), dt, .8, 1.)                        # whoever stands carries it on one leg, then on the other: the hip goes over it, the free side drops, that knee softens
    leg = rests * move.spring(np.tanh(2.2 * move.unrest(t, seed + 90, 1, .30).ravel()), dt, .75, .9)
    idle = move.unrest(t, seed + 91, 6, .55) * rests[:, None]                            # and between two such shifts nobody is a statue: it sways over the feet, breathes, and the eyes find something
    air = np.sin(2 * np.pi * (.27 * t + .12 * move.unrest(t, seed + 92, 1, .2).ravel())) * rests
    glance = move.unrest(t, seed + 93, 2, .42) * rests[:, None] * ((13., 4.) if look is None else (3., 1.5))
    sway, z = sway + .030 * k * leg, z - .010 * k * np.abs(leg)
    P = np.c_[xy + idle[:, :2] * .011 * k, z] + left * sway[:, None] - left * (np.tan(np.radians(into)) * .5 * L)[:, None] * -1. * .35
    deg = np.degrees(fwd)
    pace = np.clip(s / 1.3, 0, 1)
    hy = -(5.5 + 3.5 * run) * pace * np.cos(w - .15)                                     # the hip of the leg in front is in front
    cy = (4.5 + 9 * run) * pace * np.cos(w - .35) * swing ** .5
    Rh = turn(deg + hy + .35 * turned, .55 * lean + 1.5 * np.cos(2 * w) * pace, -.45 * into - (2.6 - .8 * run) * pace * np.cos(w - mid) - 3.2 * leg + wob(.5, .5, 2))
    nod = (1.2 + 1.3 * run) * np.cos(2 * (w - mid) - .8)
    Rc = turn(deg + cy + turned + wob(.5, 1., 3) + 2.6 * idle[:, 3] + .3 * glance[:, 0], lean + nod + wob(.5, .8, 4) + 1.7 * idle[:, 2] - .9 * air, -into * .9 + 1.4 * pace * np.cos(w - mid) + 1.8 * leg + wob(.4, .6, 5))
    look = np.zeros((n, 2)) + np.stack([0 * r_, 5. - 3 * r_], 1) if look is None else np.asarray(look, float)
    turnto = np.degrees(np.interp(t + .35, t, fwd)) - deg                                # the head goes into a bend first
    Rd = turn(deg + turnto + glance[:, 0] + look[:, 0] + .12 * cy + wob(.7, 1.6, 6), look[:, 1] + glance[:, 1] + .25 * lean - .3 * nod + wob(.7, 1.1, 7), -.35 * into + wob(.5, .8, 8))
    sh = P + p.trunk * .96 * Rc[:, :, 2]
    W = {}
    for q in (0, 1):
        g = 1 - 2 * q
        if arms is not None and q in arms:
            W[q] = np.asarray(arms[q], float)
            continue
        b = w + np.pi * q - .22                                                          # the arm goes with the leg of the other side, a little late
        sw = 0. if q in held else swing * (1 + .16 * move.unrest(t, seed + 60 + q, 1, .6).ravel())
        u = -np.cos(b) * sw                                                              # + = forward
        th = np.radians(np.clip(4 + (12 + 9 * np.clip(s, 0, 2)) * u * pace, -40, 40))
        long = np.stack([np.sin(th), 0 * t + g * .10, -np.cos(th)], 1) * ((p.uarm + p.farm) * (.945 - .04 * np.clip(u, 0, 1) * pace))[:, None]
        ua = np.radians(-14 + (30 + 3.5 * np.clip(s, 0, 9)) * u)                          # a runner's: the upper arm swings, the elbow stays bent, a little wider behind
        el = np.radians(92 - 14 * u + 4 * wob(.6, 1., 30 + q))
        up_ = np.stack([np.sin(ua), 0 * t + g * .22, -np.cos(ua)], 1) * p.uarm
        fo = np.stack([np.sin(ua + el), -g * (.18 + .30 * np.clip(u, 0, 1)), -np.cos(ua + el)], 1) * p.farm
        r1 = run[:, None]
        rel = long * (1 - r1) + (up_ + fo) * r1
        R = turn(deg + .75 * cy, .55 * lean * run + .15 * lean, -.5 * into)
        W[q] = sh + g * (p.wide + (.02 + .012 * (1 - run)) * k)[:, None] * Rc[:, :, 1] + ap(R, rel) + .010 * k * move.unrest(t, seed + 40 + q, 3, .7)
        W[q] = move.shift(move.spring(W[q] - P, dt, 7., .8), dt, -.03) + P
    palm = {q: -ap(Rc, (0, (1 - 2 * q) * 1., 0)) for q in (0, 1)}
    from .act import pchip
    ahead = np.stack([np.cos(fwd), np.sin(fwd), 0 * t], 1)
    a1, b1 = p.thigh, p.shank

    def swung(Q):
        """In the air the foot belongs to the leg, not to the ground: thigh and knee go their own way from where the foot left to where it lands."""
        An, Bl = {}, {}
        for q in (0, 1):
            an, bl = G["ankle"][q].copy(), G["ball"][q].copy()
            hip = Q + ap(Rh, (0, (1 - 2 * q) * p.hip, 0))
            d = an - hip
            x, z_, side = (d * ahead).sum(1), -d[:, 2], (d * left).sum(1)
            R = np.clip(np.hypot(x, z_), abs(a1 - b1) + 1e-3, (a1 + b1) * .9995)
            K = np.pi - np.arccos(np.clip((a1 ** 2 + b1 ** 2 - R ** 2) / (2 * a1 * b1), -1, 1))
            H = np.arctan2(x, z_) + np.arccos(np.clip((a1 ** 2 + R ** 2 - b1 ** 2) / (2 * a1 * R), -1, 1))
            u = bl - an
            fx, fz = (u * ahead).sum(1), u[:, 2]
            foot = np.arctan2(-fz, fx) - (H - K) * -1.                                   # how far the toes point down against the shank
            for a, b in move._runs(G["on"][q] < .5):
                if a < 2 or b > n - 2:
                    continue
                i0, i1 = a - 1, b
                w_ = (np.arange(a, b) - i0) / (i1 - i0)
                ru, sp = float(run[a:b].mean()), float(s[a:b].mean())
                ez = float(easy[a:b].mean())
                kmax = np.radians((56 + 3 * mood - 24 * ez) * (1 - ru) + min(78 + 7.5 * sp, 128) * ru)
                hmax = np.radians((27 + 3 * sp - 8 * ez) * (1 - ru) + min(27 + 5.2 * sp, 72) * ru)
                hh = pchip((0, .12, .72, 1), (H[i0], H[i0] - np.radians(1 + 7 * ru), max(hmax, H[i1]), H[i1]))(w_) if ru > .5 else pchip((0, .21, .47, .74, 1), H[i0] + (H[i1] - H[i0]) * np.array([0, .46, .89, 1., 1.]))(w_)      # a walker's thigh is already on its way forward when the toes leave, a runner's still trails
                kk = pchip((0, .42 - .02 * ru, .90, 1), (K[i0], max(kmax, K[i0] + .15), K[i1] * 1.05, K[i1]))(w_) if ru > .5 else pchip((0, .27, .50, .80, 1), (K[i0], max(kmax, K[i0] + .12), .76 * max(kmax, K[i0] + .12), K[i1] + .03, K[i1]))(w_)
                pf = pchip((0, .40, .85, 1), (foot[i0], np.radians(24 + 14 * ru - 12 * ez), foot[i1], foot[i1]))(w_) if ru > .5 else pchip((0, .06, .47, .85, 1), (foot[i0], foot[i0] + .03, foot[i1] - .05, foot[i1] - .04, foot[i1]))(w_)      # the toes come up at once, or they would scrape
                sd = side[i0] + (side[i1] - side[i0]) * w_ ** 2 * (3 - 2 * w_)
                fw, lf, hp = ahead[a:b], left[a:b], hip[a:b]
                kn = np.stack([np.sin(hh) * a1 + np.sin(hh - kk) * b1, -np.cos(hh) * a1 - np.cos(hh - kk) * b1], 1)
                an[a:b] = hp + fw * kn[:, :1] + lf * sd[:, None] + UP * kn[:, 1:]
                th = pf - (hh - kk)
                ln = np.linalg.norm(u[i0])
                out_ = (u[i0] @ left[i0]) / ln
                bl[a:b] = an[a:b] + ln * ((fw * np.cos(th)[:, None] - UP * np.sin(th)[:, None]) * np.sqrt(1 - out_ ** 2) + lf * out_)
                low = np.minimum(bl[a:b, 2] - .022 * k - (0 if ground is None else np.asarray(ground(bl[a:b, 0], bl[a:b, 1]))), 0)      # toes clear the floor
                bl[a:b, 2] -= low
                an[a:b, 2] -= low
            for a, b in move._runs(G["on"][q] < .5):                                     # leaving and landing without a corner: a shin has weight
                for at_, much in ((a, .028), (b, .016)):
                    e_ = np.exp(-((np.arange(n) - at_) * dt / much) ** 4)[:, None]
                    for x_, held_ in ((an, 1.), (bl, (G["on"][q] < .5)[:, None])):
                        h_ = np.hanning(int(2.2 * much / dt) | 1)
                        i_, j_ = max(at_ - 3 * len(h_), 0), min(at_ + 3 * len(h_), n)
                        y_ = np.stack([np.convolve(np.pad(x_[i_:j_, m_], len(h_) // 2, "reflect", reflect_type="odd"), h_ / h_.sum(), "valid") for m_ in range(3)], 1)
                        x_[i_:j_] += (y_ - x_[i_:j_]) * (e_ * held_)[i_:j_]
            An[q], Bl[q] = an, bl
        return An, Bl

    def reach(P):
        """The hips come down where a standing leg would not reach."""
        P = P.copy()
        for _ in range(4):                                                                   # the hips come down where a standing leg would not reach
            miss = np.zeros(n)
            for q in (0, 1):
                g = 1 - 2 * q
                hip = P + ap(Rh, (0, g * p.hip, 0))
                d = G["ankle"][q] - hip
                flat, most = np.hypot(d[:, 0], d[:, 1]), (.992 + .0065 * goes) * (a1 + b1)
                miss = np.maximum(miss, np.where(G["on"][q] > .5, -d[:, 2] - np.sqrt(np.maximum(most ** 2 - flat ** 2, (.5 * most) ** 2)), 0))
            if miss.max() < .001:
                break
            tops = []                                                                    # a runner stays low from step to step: coming up between them would need a longer fall than the step has time for; a walker does not
            for wide_ in (0., 3. * float(np.median((stride / np.maximum(v, .3))[run > .5])) / 2 if (run > .5).any() else 0.):
                m_ = np.hanning(int((.13 + wide_) / dt) | 1)
                top = np.max(np.lib.stride_tricks.sliding_window_view(np.pad(miss, len(m_) // 2, "edge"), len(m_)), 1)
                tops.append(np.convolve(np.pad(top, len(m_) // 2, "edge"), m_ / m_.sum(), "valid"))
            P[:, 2] -= tops[0] * (1 - run) + tops[1] * run
        return P
    goes = (1 - run) * np.clip((v - .15) / .45, 0, 1)

    def carried(P):
        """A walker rides on the leg that stands, and that leg is nearly straight: it gives a little as it takes the weight, then it is a pole. The knee's bend decides the height of the hips, never the other way round."""
        if goes.max() <= 0:
            return P
        P, z_, ws = P.copy(), np.zeros(n), np.zeros(n)
        for q in (0, 1):
            u = (ph + .5 * q) % 1.
            bent = np.radians(pchip((0, .06, .13, .27, .40, .50, .62, 1), (9, 13, 17, 8.5, 5, 9, 22, 22))(u) + 5 * p.old - 3 * min(mood, 0))
            far = np.sqrt(a1 ** 2 + b1 ** 2 + 2 * a1 * b1 * np.cos(bent))
            off_ = ap(Rh, (0, (1 - 2 * q) * p.hip, 0))
            d = G["ankle"][q] - P - off_
            w9 = np.clip(np.where(u < .3, (u + .11) / .10, (.49 - u) / .10), 0, 1) * (G["on"][q] > .5) + 1e-6
            w9 = w9 * w9 * (3 - 2 * w9)
            z_ += w9 * (G["ankle"][q][:, 2] - off_[:, 2] + np.sqrt(np.maximum(far ** 2 - d[:, 0] ** 2 - d[:, 1] ** 2, (.5 * far) ** 2)))
            ws += w9
        h_ = np.hanning(int(.25 / dt) | 1)
        P[:, 2] += goes * (np.convolve(np.pad(z_ / ws, len(h_) // 2, "edge"), h_ / h_.sum(), "valid") - P[:, 2])
        return P
    hung, was = W, P
    P = carried(P)
    high = P[:, 2].copy()
    P = reach(P)
    from .effort import effort, settle
    still_ok = ground is None and not (tug or arms)
    for again in range(4):                                                               # the weight has to stand on the feet: slower over each foot, quicker between two, over to the side that carries
        G["ankle"], G["ball"] = swung(P)
        W = {q: x if arms is not None and q in arms else x + P - was for q, x in hung.items()}      # the arms hang on the body: wherever it is moved, they go too
        J = p.solve(P, Rh, Rc, Rd, G["ankle"], G["ball"], G["way"], W, palm=palm, curl=.28 + .25 * run, limp={q: (dt, 4 + 4 * r_) for q in (0, 1) if arms is None or q not in arms})
        if again == 3 or not still_ok:
            break
        d_ = .75 * settle(effort(J, 1 / dt, on=G["on"], floor=0., say=False), 1 / dt) / (again + 1)
        P = reach(carried(np.c_[P[:, :2] + d_, high]))

    def cut(x):
        return {a: cut(b) for a, b in x.items()} if isinstance(x, dict) else x[pad:-pad] if isinstance(x, np.ndarray) and len(x) == n else x
    return cut(J), cut(G)
