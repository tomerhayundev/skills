// The rig before it has a body: seen as bones, moved, and tried by a check that can say FAIL. Movement that is wrong here is wrong and expensive in colour.
import * as THREE from 'three/webgpu';

const v = (a) => (a.isVector3 ? a : new THREE.Vector3(...a)), t1 = new THREE.Vector3(), t2 = new THREE.Vector3(), q1 = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0);

// The bones as sticks and joints. ends: what stands at the tip of a bone that has no child, { handL: [0.12, -0.12, 0], head: [0, 0.2, 0], footL: [0, -0.05, 0.14] }, at rest.
// flat: the names whose end is a slab, so that a palm shows its side. Left is warm, right is cold, the middle white. Call update() after the rig was posed.
export function bare(rig, { ends = {}, flat = [], thick = 0.018, colors = { L: '#e8743b', R: '#3b82c4', mid: '#f4f1ea' } } = {}) {
  const g = new THREE.Group(), stick = new THREE.CylinderGeometry(0.45, 1, 1, 7).translate(0, 0.5, 0), ball = new THREE.SphereGeometry(1, 12, 8), slab = new THREE.BoxGeometry(1, 1, 1).translate(0, 0.5, 0), mats = Object.fromEntries(Object.entries(colors).map(([k, c]) => [k, new THREE.MeshLambertNodeMaterial({ color: c })])), of = (n) => mats[/L$/.test(n) ? 'L' : /R$/.test(n) ? 'R' : 'mid'], list = [];
  for (const n of rig.names) {
    const b = new THREE.Mesh(ball, of(n)); b.scale.setScalar(thick * 1.25); g.add(b); list.push(() => b.position.copy(rig.pos[n]));
    const kids = rig.names.filter((k) => rig.up[k] === n), to = kids.map((k) => () => t2.copy(rig.pos[k])); if (ends[n]) to.push(() => t2.copy(v(ends[n])).applyQuaternion(rig.rot[n]).add(rig.pos[n]));
    to.forEach((f, i) => { const end = i >= kids.length, m = new THREE.Mesh(end && flat.includes(n) ? slab : stick, of(end ? n : kids[i])); g.add(m); list.push(() => { f(); t1.subVectors(t2, rig.pos[n]); const l = t1.length(); m.position.copy(rig.pos[n]); m.scale.set(thick * (end && flat.includes(n) ? 1 : 1), l, thick * (end && flat.includes(n) ? 4 : 1)); if (end) m.quaternion.copy(rig.rot[n]).multiply(q1.setFromUnitVectors(Y, t2.copy(v(ends[n])).normalize())); else m.quaternion.setFromUnitVectors(Y, t1.normalize()); }); });
  }
  if (rig.face) { // the head is part of the rig: skull, jaw, eyes with their lids and look, brows, lips
    const at = rig.faceAt, thin = thick * 0.34, seen = new THREE.MeshLambertNodeMaterial({ color: '#ffffff' }), ends3 = [...rig.face.links.map(([a, b]) => [() => at[a], () => at[b], b]), ...['hingeR', 'hingeL'].map((h) => [() => rig.pos[rig.on], () => at[h], h])];
    for (const [a, b, n] of ends3) { const m = new THREE.Mesh(stick, of(n)); g.add(m); list.push(() => { t1.subVectors(b(), a()); const l = t1.length(); m.position.copy(a()); m.scale.set(thin, l, thin); m.quaternion.setFromUnitVectors(Y, t1.normalize()); }); }
    for (const k in at) { const eye = /^eye/.test(k), lid = /^lid/.test(k), r = eye ? rig.face.m[k].distanceTo(rig.face.m['lidUp' + k.at(-1)] ?? rig.face.m[k]) * 0.96 : thin * (lid ? 1.5 : 1.3), b = new THREE.Mesh(ball, eye ? seen : of(k)); if (/^gaze/.test(k)) continue; b.scale.setScalar(r); g.add(b); list.push(() => b.position.copy(at[k])); }
  }
  g.update = () => { for (const f of list) f(); return g; }; return g.update();
}

// The shares of a person's weight, [from, to, share]: a bone's far end is the next joint, or a point seen from the joint at rest. Change them for a big head, a belly, a load in the hand.
export const PERSON = [['hips', 'chest', 0.28], ['chest', 'neck', 0.217], ['neck', 'head', 0.02], ['head', [0, 0.16, 0], 0.061], ...['L', 'R'].flatMap((q) => [[`arm${q}`, `fore${q}`, 0.028], [`fore${q}`, `hand${q}`, 0.022], [`thigh${q}`, `shin${q}`, 0.1], [`shin${q}`, `foot${q}`, 0.0465], [`foot${q}`, [0, -0.04, 0.08], 0.0145]])];
// where the weight of the whole body hangs
export function centre(rig, mass = PERSON) { const c = new THREE.Vector3(); let w = 0; for (const [a, b, k] of mass) { const A = rig.pos[a], B = typeof b === 'string' ? rig.pos[b] : t2.set(...b).applyQuaternion(rig.rot[a]).add(A); c.addScaledVector(A, 0.55 * k).addScaledVector(B, 0.45 * k); w += k; } return c.multiplyScalar(1 / w); }

// What the rig does at this moment, as numbers. contacts: the point of a foot (or hand) that touches the ground, seen from its joint at rest: { footL: [0, -0.05, 0.1] }.
// bend: how far each bone is bent away from its rest against its parent, twist: how far it is turned about itself, both in degrees.
export function look(rig, contacts = {}, mass = null) {
  const p = {}, tip = {}, bend = {}, twist = {}, touch = {};
  for (const n of rig.names) {
    p[n] = rig.pos[n].toArray(); tip[n] = t1.set(0, 0, 0.15).applyQuaternion(rig.rot[n]).add(rig.pos[n]).toArray(); const u = rig.up[n]; if (!u) continue;
    const ax = t1.subVectors(rig.rest[n], rig.rest[u]).normalize().clone(), q = q1.copy(rig.rot[u]).invert().multiply(rig.rot[n]); bend[n] = ax.angleTo(t2.copy(ax).applyQuaternion(q)) * 180 / Math.PI; const w = 2 * Math.atan2(ax.dot(t2.set(q.x, q.y, q.z)), q.w) * 180 / Math.PI; twist[n] = ((w + 540) % 360) - 180;
  }
  if (rig.face) for (const k of ['chin', 'gazeR', 'gazeL', 'browInR', 'browInL']) if (rig.faceAt[k]) { p[k] = rig.faceAt[k].toArray(); tip[k] = p[k]; }
  for (const n in contacts) touch[n] = t1.copy(v(contacts[n])).applyQuaternion(rig.rot[n]).add(rig.pos[n]).toArray();
  return { p, tip, bend, twist, touch, com: mass && centre(rig, mass).toArray(), eyes: rig.handles ? { look: rig.handles.look ?? [0, 0], blink: Math.max(...(rig.handles.blink ?? [0, 0])) } : null };
}

// how far a point lies outside the patch of ground that a few contacts span, seen from above
function outside(c, P) {
  const cross = (a, b, p) => (b[0] - a[0]) * (p[2] - a[2]) - (b[2] - a[2]) * (p[0] - a[0]), edge = (a, b) => { const x = b[0] - a[0], z = b[2] - a[2], t = Math.max(0, Math.min(1, ((c[0] - a[0]) * x + (c[2] - a[2]) * z) / (x * x + z * z || 1))); return Math.hypot(c[0] - a[0] - t * x, c[2] - a[2] - t * z); }; let least = Infinity;
  P.forEach((a, i) => P.slice(i).forEach((b, j) => { least = Math.min(least, edge(a, b)); P.slice(i + j + 1).forEach((d) => { const s = [cross(a, b, c), cross(b, d, c), cross(d, a, c)]; if (s.every((x) => x > 0) || s.every((x) => x < 0)) least = 0; }); })); return least;
}
const runs = (n, f) => { const out = []; let a = -1; for (let i = 0; i <= n; i++) { const on = i < n && f(i); if (on && a < 0) a = i; if (!on && a >= 0) { out.push([a, i]); a = -1; } } return out; };
const pct = (a, k) => { const s = [...a].sort((x, y) => x - y); return s[Math.min(s.length - 1, Math.floor(s.length * k))] ?? 0; }, dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);

// frames: one look() for each step of 1 / fps, taken from the movement itself and not from a version that is held for drawing. Answers { verdict, fail, note, numbers }.
// middle: what everything hangs on. bend, twist: the utmost for a joint, { fore: 150, neck: 45 } counts for foreL and foreR too. ground: height of a contact that touches. reach: metres each limb was short, a number a frame.
// sole: how far a foot carries around its contact point (needs frames made with look(rig, contacts, PERSON)).
// holds: [from, to] seconds in which it is meant to be still. alive: metres a second under which a viewer sees nothing (for a person's size).
// A part that was not handed in cannot fail. PASS is needed, it is not enough: a stranger still has to call it alive.
export function audit(frames, fps, { middle = [], bend = {}, twist = {}, ground = 0.02, reach = null, holds = [], alive = 0.02, slip = 0.03, sole = 0.1 } = {}) {
  const names = Object.keys(frames[0].p), n = frames.length - 1, fail = [], note = [], at = (i) => `${(i / fps).toFixed(2)} s`, S = {}, held = (i) => holds.some(([a, b]) => i / fps >= a && i / fps < b), base = (k) => k.replace(/[LR]$/, '');
  for (const k of names) S[k] = Array.from({ length: n }, (_, i) => Math.max(dist(frames[i].p[k], frames[i + 1].p[k]), dist(frames[i].tip[k], frames[i + 1].tip[k])) * fps);
  for (const k of names) { const top = pct(S[k], 0.9); for (let i = 1; i < n - 1; i++) if (S[k][i] > 3.5 * Math.max(S[k][i - 1], S[k][i + 1]) && S[k][i] > 1.5 * top && S[k][i] / fps > 0.01) fail.push(`${k} jumps for one frame at ${at(i)}`); }
  const moves = (k, i) => S[k][i] > alive, free = Array.from({ length: n }, (_, i) => i).filter((i) => !held(i)), part = (f) => free.filter(f).length / Math.max(1, free.length), many = (i) => names.filter((k) => moves(k, i)).length;
  const numbers = { still: part((i) => many(i) === 0), alone: part((i) => many(i) === 1), together: free.reduce((s, i) => s + many(i), 0) / Math.max(1, free.length) / names.length };
  for (const [a, b] of runs(n, (i) => !held(i) && many(i) === 0)) if (b - a > 0.25 * fps) fail.push(`everything stands still for ${((b - a) / fps).toFixed(2)} s from ${at(a)}`);
  if (numbers.still > 0.08) fail.push(`move, stop, move, stop: still ${Math.round(numbers.still * 100)} % of the time`);
  for (const k of middle) { const q = part((i) => !moves(k, i)); if (q > 0.35) fail.push(`${k} takes no part ${Math.round(q * 100)} % of the time: the middle answers every move`); }
  for (const k of names) { const foot = k in frames[0].touch; for (const [a, b] of runs(n, (i) => !held(i) && !moves(k, i))) if (b - a > (foot ? 5 : 1.5) * fps) fail.push(`${k} does nothing for ${((b - a) / fps).toFixed(1)} s from ${at(a)}`); }
  // one act that starts everywhere on the same frame is a puppet pulled by one string: hips, chest, hand, a little later each
  const ref = Object.fromEntries(names.map((k) => [k, Math.max(pct(S[k], 0.95), 1e-6)])), on = names.map((k) => runs(n, (i) => S[k][i] > 0.25 * ref[k]).filter(([a, b]) => b - a > 0.06 * fps && a > 0).map(([a]) => a)); let same = 0, near = 0; on.forEach((A, i) => on.slice(i + 1).forEach((B) => A.forEach((a) => B.forEach((b) => { if (Math.abs(a - b) <= 0.2 * fps) { near++; if (a === b) same++; } }))));
  numbers.sameStart = near ? same / near : 0; if (near >= 12 && numbers.sameStart > 0.45) fail.push(`${Math.round(numbers.sameStart * 100)} % of the starts fall on one frame: the middle leads, the ends follow`);
  for (const [what, most] of [['bend', bend], ['twist', twist]]) for (const k in frames[0][what]) { const m = most[k] ?? most[base(k)]; if (m === undefined) continue; for (const [a, b] of runs(n + 1, (i) => Math.abs(frames[i][what][k]) > m)) fail.push(`${k} ${what} ${Math.round(Math.max(...frames.slice(a, b).map((f) => Math.abs(f[what][k]))))} degrees at ${at(a)}, it goes to ${m}`); }
  for (const k in frames[0].touch) { const T = frames.map((f) => f.touch[k]), flat = (i, j) => Math.hypot(T[i][0] - T[j][0], T[i][2] - T[j][2]), down = (i) => T[i][1] < ground + 0.012 && T[i + 1][1] < ground + 0.012; let far = 0, first = -1; for (let i = 0; i < n; i++) if (down(i) && flat(i, i + 1) * fps > slip) { far += flat(i, i + 1); if (first < 0) first = i; } numbers[`${k} slid`] = far; if (far > 0.01) fail.push(`${k} slides ${Math.round(far * 100)} cm while it stands, first at ${at(first)}`); const deep = Math.min(...T.map((p) => p[1])); if (deep < ground - 0.02) fail.push(`${k} goes ${Math.round((ground - deep) * 100)} cm into the ground`); }
  if (frames[0].eyes) { const E = frames.map((f) => f.eyes), shut = runs(n, (i) => E[i].blink > 0.8); numbers.blinks = shut.length; if (n / fps > 6 && !shut.length) fail.push(`no blink in ${(n / fps).toFixed(1)} s`); for (const [a, b] of shut) if (b - a > 0.3 * fps && !held(a)) note.push(`eyes shut for ${((b - a) / fps).toFixed(2)} s at ${at(a)}`); for (const [a, b] of runs(n + 1, (i) => Math.abs(E[i].look[0]) > 34.5 || Math.abs(E[i].look[1]) > 24.5)) if (b - a > 0.15 * fps) fail.push(`the eyes are at the end of their range for ${((b - a) / fps).toFixed(2)} s at ${at(a)}: the head turns too little`); }
  if (frames[0].com) { // slow and standing, the weight hangs over what carries it. In a leap or a lunge it may leave, but not stay away
    const C = frames.map((f) => f.com), off = frames.map((f) => { const P = Object.values(f.touch).filter((p) => p[1] < ground + 0.02); return P.length ? Math.max(0, outside(f.com, P) - sole) : 0; }), slow = (i) => dist(C[i], C[Math.min(n, i + 1)]) * fps < 0.25; numbers.unbalanced = Math.max(...off.filter((_, i) => slow(i)), 0); for (const [a, b] of runs(n, (i) => slow(i) && off[i] > 0.01)) if (b - a > 0.3 * fps) fail.push(`the weight hangs ${Math.round(Math.max(...off.slice(a, b)) * 100)} cm outside the feet at ${at(a)}`); }
  if (reach) for (const [a, b] of runs(reach.length, (i) => reach[i] > 0.005)) (b - a > 0.1 * fps ? fail : note).push(`a limb is ${Math.round(Math.max(...reach.slice(a, b)) * 100)} cm short of its target at ${at(a)}`);
  return { verdict: fail.length ? 'FAIL' : 'PASS', fail, note, numbers };
}
