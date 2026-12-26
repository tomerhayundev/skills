// Parts of a finished, rigged model on a rig of our own: its head, its hands, a boot. Only the triangles that hang on the chosen bones are taken, with their weights and the expressions asked for.
// Everything comes out in the rest space of OUR rig, and every bone comes out without a turn at rest, so a finger bends the same way whatever file it came from.
import * as THREE from 'three/webgpu';
import { texture, uv, vec2, smoothstep } from 'three/tsl';

const V = () => new THREE.Vector3();
export class Donor {
  // scene: what the loader gave (gltf.scene), still in the pose it was modelled in
  constructor(scene) { this.scene = scene; scene.updateMatrixWorld(true); this.bones = {}; this.meshes = []; scene.traverse((o) => { if (o.isBone) this.bones[o.name] = o; if (o.isMesh) this.meshes.push(o); }); }
  static async load(url, loader) { if (!loader) loader = new (await import('three/addons/loaders/GLTFLoader.js')).GLTFLoader(); const gltf = await loader.loadAsync(url), json = gltf.parser?.json;
    // some files keep the names of the expressions on the primitive, where the loader does not look: without this they are called 0, 1, 2
    gltf.scene.traverse((m) => { const a = m.isMesh && gltf.parser?.associations.get(m), prim = a && json.meshes[a.meshes]?.primitives[a.primitives ?? 0], names = prim?.extras?.targetNames; if (names && m.morphTargetDictionary) m.morphTargetDictionary = Object.fromEntries(names.map((n, i) => [n, i])); }); return new Donor(gltf.scene); }
  at(name) { const b = this.bones[name]; if (!b) throw new Error(`no bone ${name}; there are: ${Object.keys(this.bones).join(' ')}`); return b.getWorldPosition(V()); }
  // what is in the file, before anything is built on it
  list() { return { bones: Object.keys(this.bones), parts: this.meshes.map((m) => ({ mesh: m.name, material: m.material.name, triangles: (m.geometry.index?.count ?? m.geometry.attributes.position.count) / 3 })), morphs: [...new Set(this.meshes.flatMap((m) => Object.keys(m.morphTargetDictionary ?? {})))] }; }
  // root: the bone the part hangs on; its children come along. part(materialName, meshName): true for the surfaces wanted. morphs: { ours: 'name in the file, or its end' }. to: Matrix4 from the file's space to the rest space of our rig.
  // keep(p, materialName): false for places to leave behind; files hide strange leftovers inside a body. p is in our rest space, before bend.
  // bend(p, materialName): moves a point of the rest shape, to make the face another person's; the expressions bend with it. extra: { name: (p) => p } an expression the file does not have, as a move of rest points. Returns { root, bone, rest, meshes, set(weights) }
  take({ root, part = () => true, morphs = {}, to = new THREE.Matrix4(), bend = (p) => p, extra = {}, keep = null }) {
    const names = [], up = {}, walk = (b, u) => { names.push(b.name); up[b.name] = u; b.children.forEach((c) => c.isBone && walk(c, b.name)); }; this.at(root); walk(this.bones[root], null);
    const rest = {}, bone = {}, order = Object.fromEntries(names.map((n, i) => [n, i])); for (const n of names) { rest[n] = bend(this.at(n).applyMatrix4(to), ''); const b = bone[n] = new THREE.Bone(); b.name = n; if (up[n]) { b.position.subVectors(rest[n], rest[up[n]]); bone[up[n]].add(b); } }
    const skeleton = new THREE.Skeleton(names.map((n) => bone[n]), names.map((n) => new THREE.Matrix4().makeTranslation(rest[n].clone().negate()))), turn = new THREE.Matrix3().getNormalMatrix(to), meshes = [], p = V(), q = V();
    for (const m of this.meshes) {
      if (!part(m.material.name, m.name)) continue; const g = m.geometry, A = g.attributes, index = g.index ? g.index.array : Uint32Array.from({ length: A.position.count }, (_, i) => i), own = [], N = new THREE.Matrix3().getNormalMatrix(m.matrixWorld);
      let holder = m.parent; while (holder && !(holder.name in order)) holder = holder.parent;
      const skin = (i) => { if (!m.isSkinnedMesh) return holder ? [[order[holder.name], 1]] : []; const o = []; for (let k = 0; k < 4; k++) { const w = A.skinWeight.getComponent(i, k); if (w > 0) o.push([order[m.skeleton.bones[A.skinIndex.getComponent(i, k)].name] ?? -1, w]); } return o.sort((a, b) => b[1] - a[1]); }, mine = (i) => own[i] ??= (skin(i)[0]?.[0] ?? -1) >= 0;
      const at = (i, d, out, raw) => { out.fromBufferAttribute(A.position, i); if (d) out.add(d); if (m.isSkinnedMesh) m.applyBoneTransform(i, out); out.applyMatrix4(m.matrixWorld).applyMatrix4(to); return raw ? out : bend(out, m.material.name); }, stays = [], kept = (i) => stays[i] ??= keep(at(i, null, V(), true), m.material.name);
      const map = new Map(), idx = [], pos = [], nor = [], uv = [], si = [], sw = []; for (let t = 0; t < index.length; t += 3) { const T = [index[t], index[t + 1], index[t + 2]]; if (!T.some(mine) || (keep && !T.every(kept))) continue; for (const i of T) { if (!map.has(i)) { map.set(i, map.size); at(i, null, p); pos.push(p.x, p.y, p.z); if (A.normal) { q.fromBufferAttribute(A.normal, i).applyMatrix3(N).applyMatrix3(turn).normalize(); nor.push(q.x, q.y, q.z); } if (A.uv) uv.push(A.uv.getX(i), A.uv.getY(i)); const s = skin(i).filter(([b]) => b >= 0), sum = s.reduce((a, [, w]) => a + w, 0); for (let k = 0; k < 4; k++) { si.push(s[k]?.[0] ?? 0); sw.push(s.length ? (s[k]?.[1] ?? 0) / sum : k ? 0 : 1); } } idx.push(map.get(i)); } }
      if (!idx.length) continue; const n = new THREE.BufferGeometry(); n.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); if (uv.length) n.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); n.setAttribute('skinIndex', new THREE.Uint16BufferAttribute(si, 4)); n.setAttribute('skinWeight', new THREE.Float32BufferAttribute(sw, 4)); n.setIndex(idx); if (nor.length) n.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); else n.computeVertexNormals();
      const o = new THREE.SkinnedMesh(n, m.material), dict = m.morphTargetDictionary, list = [], known = {};
      if (dict) for (const [ours, theirs] of Object.entries(morphs)) { const k = Object.keys(dict).find((x) => x === theirs || x.endsWith(theirs)); if (k === undefined) throw new Error(`no expression ${theirs}; there are: ${Object.keys(dict).join(' ')}`); const M = g.morphAttributes.position[dict[k]], d = new Float32Array(map.size * 3); let any = false; for (const [i, j] of map) { q.fromBufferAttribute(M, i); if (!g.morphTargetsRelative) q.sub(p.fromBufferAttribute(A.position, i)); if (q.lengthSq() < 1e-14) continue; any = true; const a = at(i, q.clone(), V()), b = V().fromArray(pos, j * 3); a.sub(b).toArray(d, j * 3); } if (any) { known[ours] = list.length; list.push(new THREE.BufferAttribute(d, 3)); } }
      for (const [name, move] of Object.entries(extra)) { const d = new Float32Array(map.size * 3); let any = false; for (let j = 0; j < map.size; j++) { p.fromArray(pos, j * 3); q.copy(move(p.clone(), m.material.name)).sub(p); if (q.lengthSq() > 1e-12) any = true; q.toArray(d, j * 3); } if (any) { known[name] = list.length; list.push(new THREE.BufferAttribute(d, 3)); } }
      if (list.length) { n.morphAttributes.position = list; n.morphTargetsRelative = true; o.updateMorphTargets(); o.morphTargetDictionary = known; o.morphTargetInfluences = list.map(() => 0); }
      o.name = m.material.name; o.frustumCulled = false; o.bind(skeleton, new THREE.Matrix4()); meshes.push(o);
    }
    if (!meshes.length) throw new Error(`nothing hangs on ${root} with those materials`);
    return { root: bone[root], bone, rest, meshes, set(w) { for (const m of meshes) for (const k in m.morphTargetDictionary ?? {}) m.morphTargetInfluences[m.morphTargetDictionary[k]] = w[k] ?? 0; } };
  }
}
// hangs a taken part on a bone of our rig. at: the rest place of that bone
export function graft(part, host, at) { part.root.position.copy(part.rest[part.root.name]).sub(at); host.add(part.root); for (const m of part.meshes) { m.position.copy(at).negate(); host.add(m); } return part; }

// The outline of a real head as tables for Skull, so that hair, hats and glasses made in code sit on it. meshes: skin of the face and the cap under the hair, without the ears.
export function outlines(meshes, { chin, crown, steps = 24, nose = 0.35 } = {}) {
  const P = []; for (const m of meshes) { const a = m.geometry.attributes.position, i = m.geometry.index.array, A = V(), B = V(), C = V(); for (let t = 0; t < i.length; t += 3) { A.fromBufferAttribute(a, i[t]); B.fromBufferAttribute(a, i[t + 1]); C.fromBufferAttribute(a, i[t + 2]); for (let u = 0; u <= 6; u++) for (let v = 0; v <= 6 - u; v++) { const w = 6 - u - v; P.push([(A.x * u + B.x * v + C.x * w) / 6, (A.y * u + B.y * v + C.y * w) / 6, (A.z * u + B.z * v + C.z * w) / 6]); } } }
  const tall = crown - chin, width = [], front = [], back = [], core = [], dy = tall / steps * 0.6; for (let k = 0; k <= steps; k++) { const u = k / steps, y = chin + u * tall, s = P.filter((p) => Math.abs(p[1] - y) < dy); if (!s.length) continue; const wide = s.reduce((a, b) => (Math.abs(b[0]) > Math.abs(a[0]) ? b : a)), mid = s.filter((p) => Math.abs(p[0]) < 0.012); width.push([u, Math.abs(wide[0])]); core.push([u, wide[2]]); if (mid.length) { const z = mid.map((p) => p[2]), far = Math.max(...z), near = Math.min(...z); front.push([u, far]); if (far - near > 0.25 * tall) back.push([u, near]); } }
  if (!back.length) throw new Error('outlines: no back of the head in these meshes'); // where only skin of the front was found there is no back to measure
  return { chin, tall, width, front, back, core };
}

// Fingers told what to do in plain degrees, the same for every file. dir: where the fingers point at rest, palm: where the palm looks, thumb: the side the thumb is on. name(finger, joint 1..3): the bone's name.
// Returns pose(grip, other, t): a grip is { index, middle, ring, little: [three bends], spread: [index .. little], thumb: [[across, under, in] x 3] }; across bends it with the fingers, under turns it below the palm, in lays it against the hand.
export function fingers(part, { dir, palm, thumb, name }) {
  const d = V().set(...dir).normalize(), n = V().set(...palm).normalize(), t = V().set(...thumb).normalize(), flex = V().crossVectors(d, n), under = V().crossVectors(t, n), inn = V().crossVectors(t, d), Q = new THREE.Quaternion(), R = Math.PI / 180, L = ['index', 'middle', 'ring', 'little'];
  const turn = (b, list) => { b.quaternion.identity(); for (const [axis, a] of list) b.quaternion.multiply(Q.setFromAxisAngle(axis, a * R)); };
  return (a, b = a, k = 0) => { const m = (x, y) => x + (y - x) * k; L.forEach((f, i) => { for (let j = 0; j < 3; j++) turn(part.bone[name(f, j + 1)], [[inn, j ? 0 : m(a.spread[i], b.spread[i])], [flex, m(a[f][j], b[f][j])]]); }); for (let j = 0; j < 3; j++) { const x = a.thumb[j], y = b.thumb[j]; turn(part.bone[name('thumb', j + 1)], [[inn, m(x[2], y[2])], [under, m(x[1], y[1])], [flex, m(x[0], y[0])]]); } };
}

// How near each point is to an open edge of the surface (1 on it, 0 one triangle in): the edge of the lips, of an eye, of a sleeve. A drawn face needs a line there and a file has none. where(p): only edges there count. Puts it in the attribute `name`.
export function rims(geometry, where = () => true, name = 'edge') {
  const P = geometry.attributes.position, I = geometry.index.array, same = new Map(), id = Array.from({ length: P.count }, (_, i) => { const k = [P.getX(i), P.getY(i), P.getZ(i)].map((x) => Math.round(x * 2e4)).join(); if (!same.has(k)) same.set(k, i); return same.get(k); }), used = new Map(), key = (a, b) => (a < b ? `${a}_${b}` : `${b}_${a}`);
  for (let t = 0; t < I.length; t += 3) for (let k = 0; k < 3; k++) { const e = key(id[I[t + k]], id[I[t + (k + 1) % 3]]); used.set(e, (used.get(e) ?? 0) + 1); }
  const open = new Set(); for (const [e, n] of used) if (n === 1) for (const v of e.split('_')) if (where(V().fromBufferAttribute(P, +v))) open.add(+v);
  geometry.setAttribute(name, new THREE.Float32BufferAttribute(id.map((v) => (open.has(v) ? 1 : 0)), 1)); return open.size;
}
// The alpha of a painted line, made thicker and hard-edged: painted lashes and brows are soft and thin, and far from the camera they fade away. by: how far it grows, as a share of the picture
export function thicker(map, by = 0.006, from = 0.12, to = 0.3) { let a = texture(map).a; for (let i = 0; i < 8; i++) { const w = i * Math.PI / 4; a = a.max(texture(map, uv().add(vec2(Math.cos(w) * by, Math.sin(w) * by))).a); } return smoothstep(from, to, a); }
