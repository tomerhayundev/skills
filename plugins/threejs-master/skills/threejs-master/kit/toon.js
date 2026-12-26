// The drawn look: light falls in flat steps with a clean edge, shade is a COLOUR and not black, and a line runs round the form.
import * as THREE from 'three/webgpu';
import { Fn, uniform, vec3, float, vec4, normalView, diffuseColor, smoothstep, mix, max, min, luminance, floor, dot, positionLocal, normalLocal, positionView, positionViewDirection, cameraPosition, modelViewMatrix, modelWorldMatrixInverse, modelWorldMatrix, cameraProjectionMatrix, pow } from 'three/tsl';

// one set for the whole picture, so every drawn thing sits in the same light
export const ink = { shade: uniform(new THREE.Color('#6a64a8')), edge: uniform(0.12), soft: uniform(0.025), rim: uniform(new THREE.Color('#000')), rimSide: uniform(new THREE.Vector3(1, 0.4, -0.6).normalize()),
  // where the main light stands, in the world: drawn shade on a face looks here to know which side of the nose is dark
  light: uniform(new THREE.Vector3(1, 1, 1).normalize()) };

class Steps extends THREE.LightingModel {
  constructor(m) { super(); this.m = m; }
  direct({ lightDirection, lightColor, reflectedLight, lightNode }) {
    const lamp = !!lightNode?.light?.isPointLight, whole = lamp && this.m.litNode, lit = whole ? float(1) : this.m.litNode && !lamp ? this.m.litNode : smoothstep(ink.edge.sub(ink.soft), ink.edge.add(ink.soft), dot(normalView, lightDirection));
    if (lamp) {
      // a lamp or a flame: its fall-off is cut into three bands instead of fading
      // (a part with a light of its own, such as a face, is only tinted by it: bands across a face read as dirt)
      const l = max(luminance(lightColor), 1e-4), b = min(l, 2.4), band = whole ? smoothstep(0, 2.4, b) : smoothstep(0.1, 0.16, b).mul(0.3).add(smoothstep(0.42, 0.5, b).mul(0.45)).add(smoothstep(1.3, 1.4, b).mul(0.6));
      reflectedLight.directDiffuse.addAssign(diffuseColor.rgb.mul(lightColor.div(l)).mul(band).mul(lit).mul(this.m.lamp));
    } else reflectedLight.directDiffuse.addAssign(diffuseColor.rgb.mul(lightColor).mul(lit));
  }
  indirect(builder) { builder.context.reflectedLight.indirectDiffuse.addAssign(diffuseColor.rgb.mul(this.m.shadeNode ? ink.shade.mul(this.m.shadeNode) : ink.shade)); }
}

export class ToonMaterial extends THREE.NodeMaterial {
  static get type() { return 'KitToonMaterial'; }
  constructor(p = {}) {
    super(); this.lights = true; this.flatShading = false; this.color = new THREE.Color(p.color ?? '#fff'); const { color, rim = 1, shade = null, lit = null, lamp = 1, ...rest } = p;
    // shade: a tint on the common shade (skin wants a warm one). lit: a node 0..1 that replaces the main light's own step. lamp: how strongly flames and lamps show
    this.shadeNode = shade ? vec3(...shade) : null; this.litNode = lit; this.lamp = lamp; this.setValues(rest);
    // light catching the edge that is turned away from us
    const edge = dot(normalView, positionViewDirection).oneMinus(), side = max(dot(normalView, ink.rimSide), 0);
    this.emissiveNode = null; this.rimNode = ink.rim.mul(smoothstep(0.55, 0.62, edge.mul(side.add(0.25)))).mul(rim);
  }
  setupLightingModel() { return new Steps(this); }
  setupOutgoingLight() { return super.setupOutgoingLight().add(this.rimNode); }
}

// A drawn face is lit by a light of its own: it follows the real one from side to side but never leaves the front, so shade stays on the far cheek and jaw and never cuts an eye.
// normal: the face's calm normals in its own space (z is ahead, y up). reach: how far to the side the light may go, 0..1
export const faceLight = (normal, { reach = 0.5, high = 0.32 } = {}) => {
  const to = (x, y, z) => dot(modelWorldMatrix.mul(vec4(x, y, z, 0)).xyz.normalize(), ink.light), x = to(1, 0, 0), z = to(0, 0, 1), side = x.div(x.mul(x).add(z.mul(z)).sqrt().max(1e-3)).clamp(-reach, reach);
  return smoothstep(ink.edge.sub(ink.soft), ink.edge.add(ink.soft), dot(normal, vec3(side, high, float(1).sub(side.mul(side)).sub(high * high).sqrt())));
};

// The line: the same body once more, inside out, pushed out along its normals. width in pixels at 900 px height, the same through any lens.
// by: a number or node 0..1 on the body, for places that want a finer line (a nose, lips, fingertips).
// back: metres the line stands behind the body, seen from the camera. A step in the surface shallower than that gets no line, so a face has its outline and not a scratch at every fold. About 0.012 for a head.
export function outline(mesh, { width = 2.2, color = '#1a1326', max: most = 0.02, by = 1, back = 0 } = {}) {
  const m = new THREE.MeshBasicNodeMaterial({ side: THREE.BackSide, color }), depth = modelViewMatrix.mul(vec4(positionLocal, 1)).z.negate();
  m.positionNode = positionLocal.add(normalLocal.normalize().mul(min(depth.mul(width * 0.00255).div(cameraProjectionMatrix.element(1).y), float(most)).mul(by)));
  if (back) { const eye = modelWorldMatrixInverse.mul(vec4(cameraPosition, 1)).xyz, at = m.positionNode; m.positionNode = at.add(at.sub(eye).normalize().mul(back)); }
  const line = mesh.isSkinnedMesh ? new THREE.SkinnedMesh(mesh.geometry, m) : new THREE.Mesh(mesh.geometry, m);
  if (mesh.isSkinnedMesh) line.bind(mesh.skeleton, mesh.bindMatrix);
  if (mesh.morphTargetInfluences) line.morphTargetInfluences = mesh.morphTargetInfluences; // the line pulls the same face
  line.frustumCulled = mesh.frustumCulled; line.castShadow = false; line.name = 'line'; mesh.add(line);
  return line;
}
