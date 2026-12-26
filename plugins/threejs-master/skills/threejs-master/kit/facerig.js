// The rig inside a face: a skull that never bends, and on it everything that has a joint of its own. Built and moved bare, before there is a skin or a drawing.
import * as THREE from 'three/webgpu';

const R = Math.PI / 180, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), X = V(1), Y = V(0, 1), ease = (x) => { const u = Math.min(1, Math.max(0, x)); return u * u * (3 - 2 * u); };
const LINKS = [['crown', 'brow'], ['brow', 'nose'], ['nose', 'noseR'], ['nose', 'noseL'], ['jawR', 'chin'], ['jawL', 'chin'], ['hingeR', 'jawR'], ['hingeL', 'jawL'], ['hingeR', 'hingeL'], ['lipUp', 'cornerR'], ['lipUp', 'cornerL'], ['lipLow', 'cornerR'], ['lipLow', 'cornerL'], ['tongue0', 'tongue1'], ['tongue1', 'tongue2'], ...['R', 'L'].flatMap((q) => [['browIn', 'browMid'], ['browMid', 'browOut'], ['ear', 'earTip'], ['cheek', 'corner'], ['eye', 'gaze']].map((p) => p.map((n) => n + q)))];
export const REST = { open: 0, side: 0, seal: 0, bare: 0, reach: 0, smile: [0, 0], wide: [0, 0], blink: [0, 0], look: [0, 0], brow: [[0, 0], [0, 0]], cheek: [0, 0], flare: 0, ear: [0, 0], tongue: [0, 0] };

// marks: { name: [x, y, z] } at rest in the head's own frame, metres: x to the character's left, y up, z forward. Give only what this face has: a beak has no lips, a robot may have nothing but lids.
// Names: chin, jawR/L (its corner), lipUp, lipLow, cornerR/L, tongue0..2 (root to tip), eyeR/L (middle of the ball), lidUpR/L, lidLowR/L, browIn/browMid/browOut R/L, cheekR/L, noseR/L (wings), earR/L, earTipR/L. Any other name is skull and stays.
// hinge: the middle of the line through both jaw joints, in front of the ears.
export class Face {
  constructor(marks, hinge) {
    this.m = Object.fromEntries(Object.entries(marks).map(([k, p]) => [k, V(...p)])); this.hinge = V(...hinge); const w = Math.abs(this.m.jawR?.x ?? 0); this.m.hingeR = this.hinge.clone().add(V(-w)); this.m.hingeL = this.hinge.clone().add(V(w));
    this.size = (this.m.chin ?? this.hinge.clone().add(V(0, 0, 1))).distanceTo(this.hinge); this.links = LINKS.filter(([a, b]) => this.m[a] && (this.m[b] || /^gaze/.test(b)));
  }
  // a point that goes with the jaw: it turns about the hinge and, opened wide, the joint also slides forward and down. share: 1 bone and lower teeth, about .5 the corner of the mouth
  jaw(p, open = 0, side = 0, share = 1) { const u = ease((open - 4) / 22), q = p.clone().sub(this.hinge).applyAxisAngle(X, open * share * R).applyAxisAngle(Y, side * share * R).add(this.hinge); return q.add(V(0.01 * side, -0.02 * u, 0.012 * u).multiplyScalar(this.size * share)); }
  // The handles. Pairs are [right, left] of the character. open, side: the jaw in degrees. seal 0..1: lips kept shut while the jaw drops. bare 0..1: lips drawn off the teeth. reach: lips forward. smile: corners out and up (minus: down). wide: corners straight out (minus: pursed).
  // blink 0..1. look: degrees to the character's left and up; the lids go with it. brow: [inner end, outer end] raised. cheek: raised. flare: wings of the nose. ear: degrees back. tongue: [tip raised in degrees, put out]. Lengths in metres.
  // Returns { name: Vector3 } in the head's frame, gazeR/L ahead of each eye.
  solve(h = {}) {
    const { open, side, seal, bare, reach, smile, wide, blink, look, brow, cheek, flare, ear, tongue } = { ...REST, ...h }, P = {}, J = (p, k = 1) => this.jaw(p, open, side, k), off = 0.085 * this.size * bare;
    for (const k in this.m) {
      const s = /[RL]$/.test(k) ? k.at(-1) : '', n = s ? k.slice(0, -1) : k, j = s === 'L' ? 1 : 0, x = s === 'L' ? 1 : -1, m = this.m[k]; let p = m.clone();
      if (n === 'chin' || n === 'jaw') p = J(m);
      else if (n === 'lipUp') p.lerp(J(m), 0.5 * seal).add(V(0, 0.0007 * this.size * open * (1 - seal) + off, reach));
      else if (n === 'lipLow') { const up = this.m.lipUp ?? m, a = J(m); p = a.clone().lerp(m.clone().lerp(a, 0.5), seal).add(V(0, -off, reach)); p.y = Math.min(p.y, up.y + 0.5 * (J(up).y - up.y) * seal + off); }
      else if (n === 'corner') { p = J(m, 0.5 * (1 - 0.5 * seal)); p.add(V(x * (smile[j] + wide[j] - 0.06 * reach + 0.5 * off) - 0.17 * p.x * Math.min(open / 28, 1.2) * (1 - seal), 0.8 * smile[j], 0.4 * reach - 1.3 * Math.max(0, smile[j]) - 0.45 * wide[j])); p.z = Math.max(p.z - 0.24 * this.size * ease(open / 16) * (1 - seal) * Math.max(0.3, Math.min(1, 1 + 60 * wide[j])), m.z - 0.3 * this.size); // the lips go round the jaw: open or smiling, the corner slides back along the teeth, a sixth of the head's depth in a shout. Pursed, it stays in front
        }
      else if (n.startsWith('tongue')) { const i = +n.at(-1); p = J(m); if (i) p.add(V(0, Math.tan(tongue[0] * R) * Math.abs(p.z - P.tongue0.z), tongue[1] * i / 2)); }
      else if (n === 'lidUp' || n === 'lidLow') { // a lid turns round the ball, it never slides
        const c = this.m['eye' + s], up = n === 'lidUp', d = m.clone().sub(c), at = (q) => Math.atan2(q.y - c.y, q.z - c.z) / R, rest = at(m), low = this.m['lidLow' + s], shut = low ? at(low) : 0; let to = rest + (up ? 0.75 : 0.25) * look[1]; to = up ? to + (shut + 3 - to) * blink[j] : to + 4 * blink[j]; p = c.clone().add(d.applyAxisAngle(X, -(to - rest) * R)); }
      else if (n === 'browIn') p.y += brow[j][0]; else if (n === 'browMid') p.y += (brow[j][0] + brow[j][1]) / 2; else if (n === 'browOut') p.y += brow[j][1];
      else if (n === 'cheek') p.add(V(0, cheek[j], 0.3 * cheek[j])); else if (n === 'nose' && s) p.add(V(x * flare, 0.2 * flare, 0));
      else if (n === 'earTip') { const e = this.m['ear' + s]; p = m.clone().sub(e).applyAxisAngle(Y, x * ear[j] * R).add(e); }
      P[k] = p;
    }
    for (const q of ['R', 'L']) if (this.m['eye' + q]) P['gaze' + q] = V(0, 0, 0.45 * this.size).applyAxisAngle(X, -look[1] * R).applyAxisAngle(Y, look[0] * R).add(this.m['eye' + q]);
    return P;
  }
  // where the eyes must turn to see a place given in the head's frame. The rest is for the head and the chest: eyes go to 35 degrees aside and 25 up or down
  to(p) { const e = this.m.eyeR.clone().add(this.m.eyeL).multiplyScalar(0.5), d = p.clone().sub(e), c = (a, m) => Math.max(-m, Math.min(m, a / R)); return [c(Math.atan2(d.x, d.z), 35), c(Math.atan2(d.y, Math.hypot(d.x, d.z)), 25)]; }
}
