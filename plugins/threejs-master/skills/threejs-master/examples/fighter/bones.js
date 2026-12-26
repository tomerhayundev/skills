// The fighter before there is a fighter: joints at true size, and the handles that steer them (hips, hands, feet, the way elbows and knees point, the look).
import * as THREE from 'three/webgpu';
import { Rig, Face, look, PERSON } from '@kit/index.js';

const v = (a) => new THREE.Vector3(...a);
export const R = ([x, y, z]) => [-x, y, z], D = [0.643, -0.766], S = [0.165, 1.39, -0.01], E = [S[0] + 0.265 * D[0], S[1] + 0.265 * D[1], -0.01], W = [E[0] + 0.25 * D[0], E[1] + 0.25 * D[1], 0];
// the tip of each last bone, and the ball of the foot that carries the weight
export const ENDS = { handL: [D[0] * 0.17, D[1] * 0.17, 0], handR: [-D[0] * 0.17, D[1] * 0.17, 0], footL: [0, -0.05, 0.14], footR: [0, -0.05, 0.14] }, SOLE = { footL: [0, -0.05, 0.1], footR: [0, -0.05, 0.1] };
// the head: measured from the chin, which lies 9 mm under the joint. Everything the drawing needs hangs on these marks
const both = (o) => Object.fromEntries(Object.entries(o).flatMap(([k, [x, y, z]]) => [[`${k}R`, [-x, y, z]], [`${k}L`, [x, y, z]]]));
export const CHIN = [0, 1.506, 0], MARKS = { crown: [0, 0.236, -0.012], brow: [0, 0.15, 0.085], nose: [0, 0.066, 0.095], chin: [0, 0.004, 0.078], lipUp: [0, 0.0445, 0.0785], lipLow: [0, 0.0425, 0.078],
  ...both({ jaw: [0.052, 0.05, 0.005], corner: [0.0158, 0.0435, 0.073], eye: [0.038, 0.1105, 0.042], lidUp: [0.038, 0.125, 0.0636], lidLow: [0.038, 0.097, 0.0642], browIn: [0.015, 0.1295, 0.084], browMid: [0.037, 0.141, 0.078], browOut: [0.0635, 0.1415, 0.057], cheek: [0.046, 0.075, 0.062], nose: [0.009, 0.064, 0.084], ear: [0.074, 0.1, -0.012], earTip: [0.084, 0.13, -0.03] }) }, HINGE = [0, 0.088, -0.008];
// how far a person's joints go, in degrees
export const LIMITS = { bend: { fore: 150, shin: 150, hand: 85, foot: 60, neck: 45, head: 45, chest: 40, spine: 40 }, twist: { hand: 95, neck: 50, head: 60, chest: 35, spine: 30 } };

export function makeBones() {
  const joints = { hips: { at: [0, 0.95, 0] }, spine: { at: [0, 1.07, 0], up: 'hips' }, chest: { at: [0, 1.22, 0], up: 'spine' }, neck: { at: [0, 1.43, -0.012], up: 'chest' }, head: { at: [0, 1.515, -0.005], up: 'neck' } };
  for (const [q, f] of [['L', (a) => a], ['R', R]]) Object.assign(joints, { [`arm${q}`]: { at: f(S), up: 'chest' }, [`fore${q}`]: { at: f(E), up: `arm${q}` }, [`hand${q}`]: { at: f(W), up: `fore${q}` }, [`thigh${q}`]: { at: f([0.092, 0.9, 0]), up: 'hips' }, [`shin${q}`]: { at: f([0.1, 0.49, 0.005]), up: `thigh${q}` }, [`foot${q}`]: { at: f([0.1, 0.09, -0.01]), up: `shin${q}` } });
  const rig = new Rig(joints).join(new Face(MARKS, HINGE), 'head', CHIN), d0 = { L: v([D[0], D[1], 0]), R: v([-D[0], D[1], 0]) }, n0 = { L: v([D[1], -D[0], 0]).normalize(), R: v([-D[1], -D[0], 0]).normalize() }, back = v([0, 0, -1]), front = v([0, 0, 1]);
  const bones = { rig, missed: 0, look: () => look(rig, SOLE, PERSON),
    pose(p) {
      bones.missed = 0; const short = () => { bones.missed = Math.max(bones.missed, rig.missed); };
      rig.pos.hips.copy(rig.rest.hips).add(v(p.hips)); rig.turn('hips', p.hipsRot).turn('spine', p.spine).turn('chest', p.chest).turn('neck', p.neck).turn('head', p.head);
      for (const q of ['L', 'R']) { rig.reach(`arm${q}`, `fore${q}`, `hand${q}`, v(p[`hand${q}`]), v(p[`elbow${q}`]), back); short(); rig.point(`hand${q}`, d0[q], n0[q], v(p[`dir${q}`]), v(p[`palm${q}`]), 82); // the foot turns about its ball, so a heel can rise without the foot sliding
        const turn = new THREE.Quaternion().setFromEuler(new THREE.Euler(p[`toe${q}`][0], p[`toe${q}`][1], 0, 'YXZ')), ankle = v(p[`foot${q}`]).sub(v(SOLE[`foot${q}`]).applyQuaternion(turn)); rig.reach(`thigh${q}`, `shin${q}`, `foot${q}`, ankle, v(p[`knee${q}`]), front); short(); rig.rot[`foot${q}`].copy(turn); }
      rig.write(); return bones.face(p);
    },
    face(p) { rig.solveFace(p.face, p.look && v(p.look)); return bones; } };
  return bones;
}
