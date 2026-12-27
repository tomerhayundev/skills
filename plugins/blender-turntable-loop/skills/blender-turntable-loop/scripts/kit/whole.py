"""Whole-body movement as one thing. You say what must be true and when (a hand on a knee, food at the teeth, eyes on a place, a pose passed through); the solver finds the movement of ALL joints together that does it with the
least effort: every bone has its weight, and the change of force (jerk) of every bone is what it saves on. So a reach is shared by hips, back, shoulder and arm, nothing starts or stops with a kick, and one act runs into the next.
Numbers only (numpy; scipy is used when it is there, so the solver also runs in Blender's own Python and on a render machine). Lengths in metres, angles in radians, z up. Bones as in act.Rig: names, heads, tails, parents at rest; R[b] is the world turn of a bone from its rest."""
import numpy as np
def banded(ab, b, **_):
    """A x = b for a symmetric positive definite A with a narrow band, lower storage (ab[k, j] = A[j+k, j]): Cholesky in blocks as wide as the band, numpy only. LinAlgError when A is not positive definite."""
    m, n = ab.shape; B = max(m - 1, 1); N = -(-n//B); L, W = [], []; y = np.zeros(N*B); y[:n] = b; r, c = np.arange(B)[:, None], np.arange(B)[None]; ab = np.concatenate([ab, np.zeros((m, N*B - n + 1))], 1)
    ab[0, n:] = 1.; ab[(np.arange(m)[:, None] + np.arange(ab.shape[1])[None] >= n) & (np.arange(m)[:, None] > 0)] = 0.          # what lies outside the matrix does not count
    for i in range(N):
        a = i*B; k = r - c; D = np.where(k >= 0, ab[np.clip(k, 0, m - 1), a + c], 0.); D = D + np.tril(D, -1).T
        if i: D = D - W[-1]@W[-1].T; y[a:a+B] -= W[-1]@y[a-B:a]
        l = np.linalg.cholesky(D); L.append(l); y[a:a+B] = np.linalg.solve(l, y[a:a+B])
        if i < N - 1: k = B + r - c; E = np.where(k < m, ab[np.clip(k, 0, m - 1), a + c], 0.); W.append(np.linalg.solve(l, E.T).T)
    for i in range(N - 1, -1, -1): a = i*B; y[a:a+B] = np.linalg.solve(L[i].T, y[a:a+B] - (W[i].T@y[a+B:a+2*B] if i < N - 1 else 0.))
    return y[:n]
try: from scipy.linalg import solveh_banded
except ImportError: solveh_banded = banded
def unit(a): a = np.asarray(a, float); return a/np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
def skew(v): z = 0*v[..., 0]; return np.stack([np.stack([z, -v[..., 2], v[..., 1]], -1), np.stack([v[..., 2], z, -v[..., 0]], -1), np.stack([-v[..., 1], v[..., 0], z], -1)], -2)
def expm(v):
    t = np.linalg.norm(v, axis=-1)[..., None, None]; K = skew(v); s = np.sinc(t/np.pi); c = .5*np.sinc(t/2/np.pi)**2; return np.eye(3) + s*K + c*(K@K)
def left(v):                                                     # how the world turns when a rotation vector changes
    t = np.linalg.norm(v, axis=-1)[..., None, None]; K = skew(v); c = .5*np.sinc(t/2/np.pi)**2; d = np.where(t < 1e-3, 1/6., (1 - np.sinc(t/np.pi))/np.maximum(t*t, 1e-9)); return np.eye(3) + c*K + d*(K@K)
class Body:
    """bones: the ones that are steered (others ride along). hinge: {bone: axis in the world of the base pose} one bend plus a twist along the bone; all others turn freely about three axes, 0 = the base pose."""
    def __init__(s, names, heads, tails, parents, base, hinge={}):
        s.names = list(names); s.i = {n: k for k, n in enumerate(s.names)}; s.h, s.t = np.asarray(heads, float), np.asarray(tails, float); s.par = [s.i.get(p, -1) for p in parents]; n = len(s.names)
        s.loc = [base[k] if p < 0 else base[p].T@base[k] for k, p in enumerate(s.par)]; s.base = base; s.hinge = {}; s.dof = {}; d = 3                                            # 0..2: where the root is
        for k, b in enumerate(s.names):
            m = 2 if b in hinge else 3; s.dof[b] = np.arange(d, d + m); d += m
            if b in hinge: s.hinge[b] = (unit(base[k].T@np.asarray(hinge[b], float)), unit(s.t[k] - s.h[k]))
        s.nd = d; s.anc = np.zeros((n, d)); s.anc[:, :3] = 1
        for k, b in enumerate(s.names): s.anc[k] = np.maximum(s.anc[k], s.anc[s.par[k]] if s.par[k] >= 0 else 0); s.anc[k, s.dof[b]] = 1
    def pose(s, q):
        """q (T, nd) -> R (T, n, 3, 3), P (T, n, 3); keeps the axes and pivots of every freedom for the slopes."""
        T = len(q); n = len(s.names); R, P = np.zeros((T, n, 3, 3)), np.zeros((T, n, 3)); A, O = np.zeros((T, s.nd, 3)), np.zeros((T, s.nd, 3)); A[:, :3] = np.eye(3)
        for k, b in enumerate(s.names):
            p = s.par[k]; d = s.dof[b]
            if p < 0: P[:, k] = q[:, :3] + s.h[k]; pre = np.broadcast_to(s.loc[k], (T, 3, 3))
            else: P[:, k] = P[:, p] + np.einsum("tij,j->ti", R[:, p], s.h[k] - s.h[p]); pre = R[:, p]@s.loc[k]
            if b in s.hinge: e, u = s.hinge[b]; R1 = pre@expm(q[:, d[:1]]*e); R[:, k] = R1@expm(q[:, d[1:]]*u); A[:, d[0]] = pre@e; A[:, d[1]] = R1@u
            else: v = q[:, d]; R[:, k] = pre@expm(v); A[:, d] = np.swapaxes(pre@left(v), 1, 2)
            O[:, d] = P[:, k:k+1]
        s.R, s.P, s.A, s.O = R, P, A, O; return R, P
    def at(s, b, p):                                              # a point given at rest, carried by its bone: place and slope
        k = s.i[b]; p = np.asarray(p, float); v = np.einsum("tij,tj->ti", s.R[:, k], np.broadcast_to(p - s.h[k], (len(s.R), 3))); X = s.P[:, k] + v; J = np.cross(s.A, X[:, None] - s.O)*s.anc[k][None, :, None]; J[:, :3] = np.eye(3); return X, np.swapaxes(J, 1, 2)
    def along(s, b, d):
        k = s.i[b]; v = np.einsum("tij,tj->ti", s.R[:, k], np.broadcast_to(np.asarray(d, float), (len(s.R), 3))); J = np.cross(s.A, v[:, None])*s.anc[k][None, :, None]; J[:, :3] = 0; return v, np.swapaxes(J, 1, 2)
def gap(a0, a1, b0, b1):
    """The least distance of two bones, whole length against whole length, every moment ((T,3) each)."""
    def ps(p, a, b): u = b - a; k = np.clip(((p - a)*u).sum(1)/np.maximum((u*u).sum(1), 1e-12), 0, 1)[:, None]; return np.linalg.norm(p - a - k*u, axis=1)
    d = np.minimum.reduce([ps(a0, b0, b1), ps(a1, b0, b1), ps(b0, a0, a1), ps(b1, a0, a1)]); u, v, w = a1 - a0, b1 - b0, a0 - b0; a, b, c, e, f = (u*u).sum(1), (u*v).sum(1), (v*v).sum(1), (u*w).sum(1), (v*w).sum(1); D = a*c - b*b; g = np.maximum(D, 1e-12); s, t = (b*f - c*e)/g, (a*f - b*e)/g; ok = (D > 1e-12) & (s > 0) & (s < 1) & (t > 0) & (t < 1)
    return np.where(ok, np.minimum(d, np.linalg.norm(w + s[:, None]*u - t[:, None]*v, axis=1)), d)
def crossings(body, q, pairs, fps=48):
    """Does a limb pass through another? pairs: (bone, bone, metres their flesh needs between the two axes). Rows (least gap, bone, bone, from, to), worst first; empty = clear. A few guarded points on a limb miss a quick crossing; this does not."""
    body.pose(q); at = lambda n: (body.at(n, body.h[body.i[n]])[0], body.at(n, body.t[body.i[n]])[0]); out = []
    for a, b, k in pairs:
        d = gap(*at(a), *at(b)); e = np.flatnonzero(np.diff(np.r_[0, (d < k).astype(int), 0])); out += [(float(d[u:v].min()), a, b, u/fps, (v - 1)/fps) for u, v in zip(e[::2], e[1::2])]
    return sorted(out)
def fits(body, q, bones, a, b):
    """Before a hand is asked to rest somewhere: does the limb FIT? bones: the limb's bones in order; a, b: where it starts and where it must reach (T,3) or (3,). Returns (least, most) share of its full length it would be stretched to. Above .97 it snaps straight; under about .55 the joint between has to go somewhere, and shoves the body if it finds no room."""
    L = sum(np.linalg.norm(body.t[body.i[n]] - body.h[body.i[n]]) for n in bones); d = np.linalg.norm(np.atleast_2d(np.asarray(b, float) - np.asarray(a, float)), axis=1)/L; return float(d.min()), float(d.max())
def dtd(T, dt, k, w=None):                                        # bands of D'WD for the k-th difference
    c = {1: [-1, 1], 2: [1, -2, 1], 3: [-1, 3, -3, 1]}[k]; w = np.ones(T - k) if w is None else w[k//2:k//2 + T - k]; B = np.zeros((4, T))
    for i in range(k + 1):
        for j in range(i, k + 1): B[j - i, i:i + T - k] += c[i]*c[j]*w/dt**(2*k)
    return B
class Plan:
    """The wants. Everything is a row with a weight per moment; weights: 1 means 'one centimetre off (or .06 of a direction) hurts as much as a strong effort'."""
    def __init__(s, body, seconds, fps=48): s.b, s.T, s.dt, s.fps = body, int(round(seconds*fps)) + 1, 1/fps, fps; s.t = np.arange(s.T)/fps; s.rows = []; s.mass = []; s.bend = np.ones(s.b.nd)*.004; s.calm = np.ones(s.b.nd)*.02; s.solid = []; s.cone = []; s.lim = []; s.effort = np.ones(s.T); s.pin = {}; s.push = {}; s.hush = []
    def w(s, a, b=None, soft=.04, much=1.):
        """a weight over time: full from a to b, soft edges; one moment when b is not given."""
        b = a if b is None else b; x = np.maximum(np.maximum(a - s.t, s.t - b), 0)/soft; return much*np.exp(-.5*x*x)*(x < 3.2)
    def place(s, bone, p, to, w, other=None, pin=None):
        """pin: None = a spring, it gives way to other wants. 0 = held exactly while the weight is full; .003 = free inside 3 mm, never outside."""
        s.rows.append(["place", bone, p, to, np.asarray(w, float)*1e2, other]); n = len(s.rows) - 1; (s.pin.__setitem__(n, float(pin)) if pin is not None else None); return n
    def quiet(s, bone, p, much=.05, w=1., slow=.04):
        """The TIME this point spends on the move has a price (much, for each moment; w: a weight over time), hardly how far or how fast it goes. Least effort alone smears each move over all the free time, and the body swims; with this a move is short and the time between is still, as in a living animal. slow: about this speed (m/s) counts as moving. (A price on the length of the way does not do it: the way is as long at a crawl.)"""
        s.hush.append((bone, np.asarray(p, float), much*np.broadcast_to(np.asarray(w, float), (s.T,)), slow))
    def off(s, n):                                               # how far row n is from its place, every moment (after a pose)
        _, bn, p, to, _, oth = s.rows[n]; return s.b.at(bn, p)[0] - (s.b.at(*oth)[0] if oth is not None else 0) - np.broadcast_to(to, (s.T, 3))
    def firm(s):                                                 # a pin that is still off leans harder, by just what it lacks: exact contacts without stiff springs
        worst = 0.
        for n, m in s.pin.items():
            w = s.rows[n][4]; f = (w/max(w.max(), 1e-9))[:, None]; e = s.off(n); u = s.push.get(n, (np.zeros((s.T, 3)), 0))[0]; v = e + u; d = np.linalg.norm(v, axis=1, keepdims=True); z = v*np.minimum(1, m/np.maximum(d, 1e-9)); k = 1 + 1.5*f**3; s.push[n] = ((v - z)*f**2/k**2, z*f); s.rows[n][4] = w*k[:, 0]; on = f[:, 0] > .95; worst = max(worst, (np.linalg.norm(e[on], axis=1) - m).max() if on.any() else 0)
        return worst
    def slip(s, least=.35, limit=.01):
        """The scoreboard of contacts: every place held for longer than `least` seconds and what it really does there. Rows (bone, on, from, to, worst miss mm, mean and top slip mm/s, share of moments over the limit in m/s)."""
        out = []
        for n, (kind, bn, p, to, w, oth) in enumerate(s.rows):
            if kind != "place" or not w.max() > 0: continue
            on = w > .97*w.max(); i = np.nonzero(on)[0]
            if len(i) < least*s.fps or len(i) != i[-1] - i[0] + 1: continue
            e = s.off(n); x = e + np.broadcast_to(to, (s.T, 3)); v = np.linalg.norm(np.diff(x[on], axis=0), axis=1)*s.fps; out.append((bn, oth[0] if oth is not None else "-", s.t[i[0]], s.t[i[-1]], np.linalg.norm(e[on], axis=1).max()*1e3, v.mean()*1e3, v.max()*1e3, float((v > limit).mean())))
        return out
    def pulls(s, q, a, b, bones, top=8):
        """Who lurches it? The force every want puts on the joints of `bones` (the trunk, say) between a and b seconds, largest first. Rows (force, kind, bone, on, full from, to, off by: metres, or 2 sin(half the angle))."""
        s.b.pose(q); on = (s.t >= a) & (s.t <= b); D = np.concatenate([np.atleast_1d(np.arange(s.b.nd)[s.b.dof[n]]) for n in bones]); out = []
        for kind, bn, p, to, w, oth in s.rows:
            if kind == "angle" or not (w[on] > 1e-3).any(): continue
            f = s.b.at if kind == "place" else s.b.along; x, J = f(bn, p)
            if oth is not None: x2, J2 = f(*oth); x, J = x - x2, J - J2
            e = x - np.broadcast_to(to, x.shape); g = np.einsum("tij,ti->tj", J*(w*w)[:, None, None], e)[on][:, D]; full = s.t[w > .5*w.max()]; out.append((float(np.abs(g).sum(1).mean()), kind, bn, oth[0] if oth is not None else "-", float(full[0]), float(full[-1]), float(np.linalg.norm(e[on], axis=1).mean())))
        return sorted(out, key=lambda r: -r[0])[:top]
    def way(s, bone, d, to, w, other=None): s.rows.append(["way", bone, d, to, np.asarray(w, float)*16., other]); return len(s.rows) - 1
    def angle(s, bone, k, to, w): s.rows.append(["angle", s.b.dof[bone][k] if isinstance(bone, str) else bone, None, to, np.asarray(w, float)*8., None]); return len(s.rows) - 1
    def weigh(s, bone, p, kg): s.mass.append((bone, np.asarray(p, float), kg))
    def solve(s, q=None, rounds=14, ja=.05, jj=.0022, say=False, keep=None, firmer=4, near=.0005):
        s.push = {}; soft = {n: s.rows[n][4] for n in s.pin}; q = s._solve(q, rounds, ja, jj, say)
        for k in range(firmer if s.pin else 0):                   # pins: lean, solve again from there, until they hold
            worst = s.firm()
            if say: print(f"   pins off by {worst*1e3:.2f} mm", flush=True)
            if worst < near: break
            q = s._solve(q, 4, ja, jj, say)
        for n, w in soft.items(): s.rows[n][4] = w                 # the weights as they were given
        return q
    def _solve(s, q=None, rounds=14, ja=.05, jj=.0022, say=False):
        T, nd, b = s.T, s.b.nd, s.b; q = np.zeros((T, nd)) if q is None else q.copy(); ew = s.effort; D2, D3 = dtd(T, s.dt, 2, ew), dtd(T, s.dt, 3, ew); C = ja**2*0 + 1.; band = D2*ja**2*C + D3*jj**2*1.; lam = 1e-3; last = None
        def bmul(B, X):                                          # symmetric band times X (T, m)
            Y = B[0][:, None]*X
            for k in (1, 2, 3): Y[:-k] += B[k][:-k, None]*X[k:]; Y[k:] += B[k][:-k, None]*X[:-k]
            return Y
        def look(q, slopes=True):
            b.pose(q); H = np.zeros((T, 4, nd, nd)) if slopes else None; g = np.zeros((T, nd)); cost = {}; e = 0.; hit = {}
            Xs, Js = zip(*[(lambda r: (r[0]*np.sqrt(m), r[1]*np.sqrt(m)))(b.at(n, p)) for n, p, m in s.mass]); X, J = np.concatenate(Xs, 1), np.concatenate(Js, 1); Y = bmul(band, X); cost["effort"] = (X*Y).sum(); g += np.einsum("tij,ti->tj", J, Y)
            if slopes:
                for k in range(4): H[:T-k, k] += np.einsum("tia,tib->tab", J[:T-k]*band[k][:T-k, None, None], J[k:], optimize=True)
            jb = band*1.; Yq = bmul(jb, q)*s.bend; cost["joints"] = (q*Yq).sum(); g += Yq
            if slopes:
                for k in range(4): H[:, k, np.arange(nd), np.arange(nd)] += jb[k][:, None]*s.bend
            cost["ease"] = (q*q*s.calm).sum(); g += q*s.calm
            if slopes: H[:, 0, np.arange(nd), np.arange(nd)] += s.calm
            for n_, (kind, bn, p, to, w, oth) in enumerate(s.rows):
                on = np.nonzero(w > 1e-4)[0]
                if not len(on): continue
                ww = w[on]
                if kind == "angle":
                    r = (q[on, bn] - np.broadcast_to(to, (T,))[on])*ww; g[on, bn] += r*ww; cost[n_] = (r*r).sum()
                    if slopes: H[on, 0, bn, bn] += ww*ww
                    continue
                f = b.at if kind == "place" else b.along; x, j = f(bn, p)
                if oth is not None: x2, j2 = f(*oth); x, j = x - x2, j - j2
                r = x - np.broadcast_to(to, (T, 3)); r = (r + s.push[n_][0] - s.push[n_][1] if n_ in s.push else r)[on]*ww[:, None]; j = j[on]*ww[:, None, None]; g[on] += np.einsum("tij,ti->tj", j, r); cost[n_] = (r*r).sum()
                if slopes: H[on, 0] += np.einsum("tia,tib->tab", j, j, optimize=True)
            for bn, p, w, slow in s.hush:                            # log(1 + (v/slow)^2): steep where it nearly stands, flat where it runs; re-weighted squares, so that it stays a band
                x, j = b.at(bn, p); v2 = (np.diff(x, axis=0)**2).sum(1)/s.dt**2; wv = .5*(w[1:] + w[:-1]); cost["quiet"] = cost.get("quiet", 0) + (wv*np.log1p(v2/slow**2)).sum(); B = dtd(T, s.dt, 1, np.r_[wv/(v2 + slow**2), 0]); g += np.einsum("tij,ti->tj", j, bmul(B, x))
                if slopes:
                    for k in (0, 1): H[:T-k, k] += np.einsum("tia,tib->tab", j[:T-k]*B[k][:T-k, None, None], j[k:], optimize=True)
            for d, lo, hi, w in s.lim:
                o = np.where(q[:, d] < lo, q[:, d] - lo, np.where(q[:, d] > hi, q[:, d] - hi, 0.))*w; g[:, d] += o*w; cost["limits"] = cost.get("limits", 0) + (o*o).sum()
                if slopes: H[:, 0, d, d] += np.where(o != 0, w*w, 0)
            for b1, d1, b2, d2, most, w in s.cone:                   # the TRUE bend between two bones (their directions at rest, unit) stays under `most` degrees; a limit per axis counts from the resting pose, which may be bent already
                x, j = b.along(b1, d1); y, i = b.along(b2, d2); cs = np.clip((x*y).sum(1), -1, 1); sn = np.maximum(np.sqrt(1 - cs*cs), 1e-3); o = np.maximum(np.arccos(cs) - np.radians(most), 0)*w; on = np.nonzero(o > 0)[0]; cost["limits"] = cost.get("limits", 0) + (o*o).sum()
                if len(on): jj_ = -(np.einsum("ti,tij->tj", y[on], j[on]) + np.einsum("ti,tij->tj", x[on], i[on]))/sn[on, None]*w; g[on] += jj_*o[on, None]; (H.__setitem__((on, 0), H[on, 0] + jj_[:, :, None]*jj_[:, None]) if slopes else None)
            for bn, p, c1, p1, c2, p2, rad, w in s.solid:            # a point that has to stay out of a capsule between two carried points
                x, j = b.at(bn, p); a1, j1 = b.at(c1, p1); a2, j2 = b.at(c2, p2); u = a2 - a1; k = np.clip(((x - a1)*u).sum(1)/np.maximum((u*u).sum(1), 1e-9), 0, 1)[:, None]; v = x - a1 - k*u; dist = np.linalg.norm(v, axis=1); n = v/np.maximum(dist, 1e-6)[:, None]; w = np.broadcast_to(w, (T,)); o = np.maximum(rad - dist, 0)*w*1e2; on = np.nonzero(o > 0)[0]; cost["solid"] = cost.get("solid", 0) + (o*o).sum()
                if len(on): jj_ = -np.einsum("ti,tij->tj", n[on], j[on] - (1 - k[on, :, None])*j1[on] - k[on, :, None]*j2[on])*w[on, None]*1e2; g[on] += jj_*o[on, None]; (H.__setitem__((on, 0), H[on, 0] + jj_[:, :, None]*jj_[:, None]) if slopes else None)
            return sum(cost.values()), cost, g, H
        c, parts, g, H = look(q)
        for it in range(rounds):
            Ab = np.zeros((4*nd, T*nd)); ia, ib = np.meshgrid(np.arange(nd), np.arange(nd), indexing="ij")
            for k in range(4):                                    # lower band storage: row = i-j, column = j; block (t, t+k) is below the diagonal as its own transpose
                off = k*nd + ib - ia; ok = off >= 0; o_, a_, b_ = off[ok], ia[ok], ib[ok]; fr = np.arange(T - k); Ab[o_[None], fr[:, None]*nd + a_[None]] = H[:T-k, k][:, a_, b_]
            while True:
                A2 = Ab.copy(); A2[0] += lam*(1e-2 + Ab[0]); dq = solveh_banded(A2, -g.ravel(), lower=True, check_finite=False, overwrite_ab=True).reshape(T, nd); m = np.abs(dq[:, 3:]).max(); dq *= min(1, .6/max(m, 1e-9)); c2, p2, g2, H2 = look(q + dq)
                if c2 < c or lam > 1e4: break
                lam *= 8
            if c2 >= c: break
            gain = (c - c2)/c; q, c, parts, g, H = q + dq, c2, p2, g2, H2; lam = max(lam/6, 1e-7)
            if say: print(f"   round {it}: {c:.4g} (effort {parts['effort']:.3g}, joints {parts['joints']:.3g}, solid {parts.get('solid', 0):.3g}, limits {parts.get('limits', 0):.3g}, quiet {parts.get('quiet', 0):.3g}) lam {lam:.1e} step {m:.2f}", flush=True)
            if gain < 2e-3 and it > 2: break
        s.q = q; s.parts = parts; b.pose(q); return q
