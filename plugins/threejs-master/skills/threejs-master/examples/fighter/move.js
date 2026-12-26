// The movement, on the handles of the bare rig. It knows nothing of skin, cloth or fire; the scene is told when the blow leaves the hands. Tried in rig.html before anything was dressed.
import { smooth, clamp, hash2 } from '@kit/index.js';
import { POSES } from './poses.js';

const part = (k) => (k === 'look' ? 'eyes' : /^(hips|hipsRot)$/.test(k) ? 'hips' : /^(foot|toe|knee)/.test(k) ? `leg${k.at(-1)}` : k === 'grip' ? 'armR' : /^(hand|dir|palm|elbow)/.test(k) ? `arm${k.at(-1)}` : k), mixed = (x, y, k) => (typeof x === 'number' ? x + (y - x) * k : Array.isArray(x) ? x.map((q, i) => mixed(q, y[i], k)) : Object.fromEntries(Object.keys(x).map((q) => [q, mixed(x[q], y[q], k)])));
// from one pose to the next, each part with its own [start, length]: the middle leads, the ends follow. A foot that goes somewhere is lifted there, a hand swings through an arc.
function pass(a, b, t, plan, { ease = smooth, arc = {}, lift = 0.05 } = {}) {
  const out = {}; for (const k in b) {
    const g = part(k), [late, took] = plan[g] ?? plan.rest, q = clamp((t - late) / took), e = ease(q), bow = 4 * q * (1 - q); out[k] = mixed(a[k], b[k], e);
    if (/^foot/.test(k) && Math.hypot(a[k][0] - b[k][0], a[k][2] - b[k][2]) > 0.01) { const s = clamp((q - 0.12) / 0.76); out[k] = mixed(a[k], b[k], smooth(s)); out[k][1] += lift * Math.sin(Math.PI * q); }
    if (arc[k]) out[k] = out[k].map((x, i) => x + arc[k][i] * bow);
  } return out;
}
// the way of the hands between hip and target: out past the body, and the palms turned on the way so that no forearm is wrung
export const SWING = { handL: [0, -0.08, 0], handR: [-0.12, -0.12, 0], dirL: [0, 0.4, 0] };
const PLAN = {
  gather: { hips: [0, 0.5], spine: [0.04, 0.46], chest: [0.08, 0.44], neck: [0.02, 0.4], head: [0, 0.42], armR: [0.05, 0.42], armL: [0.12, 0.44], legL: [0.24, 0.28], legR: [0.03, 0.26], face: [0.02, 0.2], eyes: [0, 0.05] },
  coil: { hips: [0, 0.2], spine: [0.02, 0.2], chest: [0.04, 0.2], armL: [0.05, 0.18], armR: [0.04, 0.19], rest: [0.01, 0.2] },
  thrust: { hips: [0, 0.23], spine: [0.03, 0.21], chest: [0.05, 0.19], neck: [0.08, 0.19], head: [0.06, 0.2], armR: [0.075, 0.165], armL: [0.09, 0.15], legL: [0, 0.2], legR: [0.03, 0.24], face: [0.03, 0.12], eyes: [0, 0.05] },
  spent: { hips: [0.3, 0.85], spine: [0.36, 0.8], chest: [0.4, 0.75], neck: [0.5, 0.6], head: [0.55, 0.6], armL: [0.42, 0.56], armR: [0.46, 0.52], face: [0.5, 0.3], rest: [0.35, 0.8] },
  recover: { armR: [0, 0.6], armL: [0.07, 0.6], hips: [0.05, 0.62], spine: [0.1, 0.58], chest: [0.12, 0.55], neck: [0.2, 0.5], head: [0.24, 0.5], legL: [0.12, 0.3], legR: [0.44, 0.28], face: [0.12, 0.4], eyes: [0, 0.05] },
};
const wander = (w, s) => 0.55 * Math.sin(w * 2.3 + s * 1.7) + 0.3 * Math.sin(w * 3.71 + s * 4.1) + 0.15 * Math.sin(w * 5.9 + s * 2.3), plus = (a, ...b) => a.map((x, i) => x + (b[i] ?? 0));
// nobody alive stands still: the seat travels, the chest breathes, the hands float, now and then a foot is put down anew
function live(p, w, k, blinks) {
  const x = 0.026 * k * wander(w, 1), y = 0.016 * k * wander(w * 1.35, 2), z = 0.024 * k * wander(w, 3), b = k * Math.sin(w * 2.4), o = { ...p };
  o.hips = plus(p.hips, x, y, z); o.hipsRot = plus(p.hipsRot, 0, 0.05 * k * wander(w, 4)); o.spine = plus(p.spine, -0.02 * b, 0.03 * k * wander(w - 0.1, 4), -0.5 * x); o.chest = plus(p.chest, -0.03 * b, 0.05 * k * wander(w - 0.18, 4), -0.5 * x); o.head = plus(p.head, 0.02 * b, -0.09 * k * wander(w - 0.1, 4), 0.02 * k * wander(w, 7));
  o.handL = plus(p.handL, 0.7 * x + 0.014 * k * wander(w, 5), y + 0.012 * b, 0.8 * z + 0.02 * k * wander(w, 8)); o.handR = plus(p.handR, 0.7 * x + 0.012 * k * wander(w - 0.15, 6), y + 0.01 * b, 0.8 * z + 0.018 * k * wander(w - 0.15, 9));
  // eyes jump and rest; a blink closes in .07 s and opens slower, at uneven times
  const j = Math.floor(w / 0.8 + 0.4 * Math.sin(w)), n = Math.floor(w / 2.7), b0 = (n + 0.25 + 0.5 * hash2(n, 7, 1)) * 2.7, u = w - b0, lid = u < 0 || u > 0.27 ? 0 : u < 0.07 ? u / 0.07 : u < 0.11 ? 1 : 1 - (u - 0.11) / 0.16; o.look = plus(p.look, (hash2(j, 1, 4) - 0.5) * 1.2, (hash2(j, 2, 4) - 0.5) * 0.5); if (lid && blinks) o.face = { ...p.face, blink: p.face.blink.map((x) => Math.max(x, lid)) };
  return o;
}

// the next act starts from where he really is, the feet where they were last put down
export function begin(S, mode) { const put = S.put ?? { L: 0, R: 0 }; S.from = { ...S.pose, footL: plus(S.pose.footL, 0, 0, put.L), footR: plus(S.pose.footR, 0, 0, put.R) }; S.put = { L: 0, R: 0 }; S.wait = null; S.mode = mode; S.t = 0; }

// S: { mode, t, w, charge, base }. on.throw: the blow begins; on.launch: the hands have arrived; on.rest: the act is over.
export function move(S, dt, { calm = false, held = false, auto = false, tremble = 1 } = {}, on) {
  S.put ??= { L: 0, R: 0 }; const go = (m) => begin(S, m); let p, rate = 12, mood = 0, life = 1; S.pose ??= POSES.guard;
  if (S.mode === 'idle') { // now and then a foot is put down anew: lifted, carried, set
    p = { ...POSES.guard }; S.wait ??= { q: 'R', at: S.t + 0.7, from: 0, to: -0.045 }; const s = S.wait, u = clamp((S.t - s.at) / 0.24), z = s.from + (s.to - s.from) * smooth(clamp((u - 0.12) / 0.76)); if (!calm) { S.put[s.q] = z; for (const q of ['L', 'R']) p[`foot${q}`] = plus(p[`foot${q}`], 0, q === s.q ? 0.03 * Math.sin(Math.PI * u) : 0, S.put[q]); if (u === 1) { const q = s.q === 'L' ? 'R' : 'L', k = hash2(Math.floor(S.w * 10), 3, 2); S.wait = { q, at: S.t + 0.5 + 1.3 * k, from: S.put[q], to: (k - 0.5) * 0.09 }; } } }
  else if (S.mode === 'gather') { S.charge = Math.min(1, S.charge + dt / 1.5); const c = 0.8 * smooth(clamp((S.t - 0.25) / 1.2)); p = pass(S.from, POSES.gather, S.t, PLAN.gather, { arc: { handL: [0.1, -0.05, 0.12], handR: [-0.1, -0.1, 0.02] } }); const deep = pass(p, POSES.coil, 1, { rest: [0, 1] }); for (const k in p) p[k] = mixed(p[k], deep[k], c); const open = 0.05 * S.charge; p.handL = plus(p.handL, 0, open * 0.6, open); p.handR = plus(p.handR, 0, -open * 0.2, -open * 0.5); mood = 2; life = 0.6; if (S.t > (auto ? 1.25 : 0.5) && !held) go('coil'); }
  else if (S.mode === 'coil') { p = pass(S.from, POSES.coil, S.t, PLAN.coil); mood = 2; rate = 24; life = 0.6; if (S.t > 0.22) { S.power = S.charge; S.pose = p; go('thrust'); on.throw(); } }
  else if (S.mode === 'thrust') { rate = 60; mood = 3; p = pass(S.from, POSES.thrust, S.t, PLAN.thrust, { ease: (q) => smooth(q ** 0.8), lift: 0.035, arc: SWING }); if (S.t > 0.3) p = pass(p, POSES.spent, S.t, PLAN.spent); const late = Math.max(0, S.t - 0.24), kick = Math.exp(-late * 6) * Math.sin(late * 22) * 0.05; p.hips = plus(p.hips, 0, 0, -kick * 0.6); p.handL = plus(p.handL, 0, 0, -kick); p.handR = plus(p.handR, 0, 0.3 * kick, -kick); life = 0.7 * clamp((S.t - 0.15) / 0.4); if (S.t > 0.235) on.launch(); if (S.t > 1.1) { S.pose = p; go('recover'); } }
  else { p = pass(S.from, POSES.guard, S.t, PLAN.recover, { arc: { handL: [0.08, -0.08, 0], handR: [-0.1, -0.1, 0] } }); if (S.t > 0.75) { S.mode = 'idle'; S.t = 0; S.from = null; on.rest(); } }
  S.pose = S.mode === 'idle' ? POSES.guard : p; S.life = (S.life ?? 1) + (life - (S.life ?? 1)) * (1 - Math.exp(-9 * dt));
  const shown = calm ? { ...p } : live(p, S.w, S.life, S.mode !== 'coil' && S.mode !== 'thrust'); if (S.mode === 'gather' && !calm && tremble) shown.hips = plus(shown.hips, ...[0, 2, 4].map((k) => tremble * 0.003 * S.charge * Math.sin(S.w * 83 + k)));
  return { pose: shown, rate, mood };
}
