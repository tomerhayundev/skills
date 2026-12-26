// Many copies of a few things: sorted into squares, each square one draw, each square with the detail its distance deserves.
import * as THREE from 'three/webgpu';

// geos: from fine to coarse. reach: up to which distance each one is used; past the last nothing is drawn.
export class Scatter {
  constructor(geos, material, matrices, { cell = 60, reach = [45, 140, 900], shadowLevels = 2, attributes = {} } = {}) {
    this.group = new THREE.Group(); this.reach = reach; this.cells = [];
    const map = new Map();
    matrices.forEach((m, i) => { const k = `${Math.floor(m.elements[12] / cell)},${Math.floor(m.elements[14] / cell)}`; (map.get(k) ?? map.set(k, []).get(k)).push(i); });
    for (const list of map.values()) {
      const first = new THREE.InstancedMesh(geos[0], material, list.length), mid = new THREE.Vector3();
      list.forEach((i, n) => { first.setMatrixAt(n, matrices[i]); mid.x += matrices[i].elements[12] / list.length; mid.y += matrices[i].elements[13] / list.length; mid.z += matrices[i].elements[14] / list.length; });
      const levels = geos.map((g, l) => {
        const mesh = l ? new THREE.InstancedMesh(g, material, list.length) : first;
        if (l) mesh.instanceMatrix = first.instanceMatrix; // one copy in memory for all levels
        mesh.castShadow = l < shadowLevels; mesh.receiveShadow = true; mesh.visible = false; mesh.computeBoundingSphere(); this.group.add(mesh); return mesh;
      });
      this.cells.push({ mid, levels, now: -1 });
    }
  }
  update(eye, scale = 1) {
    for (const c of this.cells) {
      const d = c.mid.distanceTo(eye) / scale; let l = this.reach.findIndex((r) => d < r);
      if (l !== c.now && l >= 0 && c.now >= 0 && Math.abs(d - this.reach[Math.min(l, c.now)]) < this.reach[Math.min(l, c.now)] * 0.08) l = c.now; // a band, so nothing flickers on the line
      if (l === c.now) continue; c.now = l; c.levels.forEach((m, i) => { m.visible = i === l; });
    }
  }
}
