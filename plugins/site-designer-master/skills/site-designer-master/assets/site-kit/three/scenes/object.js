/* object: the business's own product, from its own 3D model, lit like a studio shot and turning slowly. three.js.
   data-model     the site's own .glb (plain glTF binary, no Draco or meshopt compression), with its own materials
   data-motion    idle (a slow turn, the pointer tilts it a little) | scroll (it turns as the page passes) | still
   There is no drawn stand-in: without the business's own model, use its photograph (and the ripple recipe).
   data-finish    metal | gloss | matte | glass; left out, it is read from the model's own materials (by area)
   The light is a photographer's: what a surface needs is something to mirror. Metal gets dark walls with bright
   panels, gloss one large fading softbox, matte a broad window from the side, glass a pale field with dark edges.
   Every model is brought to one working size first, so a ring and a sofa get the same shadow, contact and lens.
   Neutral tone mapping keeps the product's colours true. The background stays the page's. */
SDMStage.scene('object', { three: true }, function (ctx) {
  var T = ctx.THREE, P = ctx.params;
  var renderer = new T.WebGLRenderer({ canvas: ctx.canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  renderer.toneMapping = T.NeutralToneMapping;
  renderer.toneMappingExposure = 1.0;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = T.VSMShadowMap;
  var scene = new T.Scene();
  var pmrem = new T.PMREMGenerator(renderer);

  // One card: where it stands (azimuth from the camera's side, elevation), its size in degrees, brightness, and how
  // it fades (0 even, 1 from full on one side to nothing on the other). Cards fade at their rims like a softbox.
  var LIGHT = {
    //        walls  floor   cards: az, el, w, h, level, fade                                      key  env
    metal: { wall: 0.10, floor: 0.16, cards: [[-62, 18, 58, 95, 7, 0.75], [58, 12, 16, 100, 9, 0], [150, 30, 60, 50, 3, 0.3], [0, 82, 70, 40, 2.4, 0]], key: 0.9, env: 1 },
    gloss: { wall: 0.30, floor: 0.30, cards: [[-55, 28, 60, 80, 6, 0.8], [75, 15, 14, 90, 5, 0], [170, 30, 80, 40, 2, 0]], key: 1.1, env: 1 },
    matte: { wall: 0.42, floor: 0.34, cards: [[-65, 32, 85, 75, 5.5, 0.4], [160, 35, 70, 50, 2.2, 0]], key: 1.5, env: 0.85 },
    glass: { wall: 0.95, floor: 0.80, cards: [[-85, 10, 26, 110, 0.03, 0], [85, 10, 26, 110, 0.03, 0], [-40, 45, 40, 40, 5, 0.6]], key: 0.7, env: 1 },
  };
  function studio(set) {
    var room = new T.Scene(), rad = Math.PI / 180;
    room.add(new T.Mesh(new T.SphereGeometry(20, 32, 16).scale(-1, 1, 1), new T.ShaderMaterial({ side: T.FrontSide,
      uniforms: { w: { value: set.wall }, f: { value: set.floor } },
      vertexShader: 'varying vec3 p; void main(){ p = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: 'varying vec3 p; uniform float w, f; void main(){ gl_FragColor = vec4(vec3(mix(f, w, smoothstep(-0.25, 0.1, p.y))), 1.0); }' })));
    set.cards.forEach(function (c) {
      var d = 10, m = new T.Mesh(new T.PlaneGeometry(2 * d * Math.tan(c[2] / 2 * rad), 2 * d * Math.tan(c[3] / 2 * rad)), new T.ShaderMaterial({
        transparent: true, side: T.DoubleSide, uniforms: { l: { value: c[4] }, g: { value: c[5] } },
        vertexShader: 'varying vec2 u; void main(){ u = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
        fragmentShader: 'varying vec2 u; uniform float l, g; void main(){ vec2 e = smoothstep(0.0, 0.22, u) * smoothstep(0.0, 0.22, 1.0 - u); gl_FragColor = vec4(vec3(l * mix(1.0, u.x, g)), e.x * e.y); }' }));
      m.position.set(d * Math.sin(c[0] * rad) * Math.cos(c[1] * rad), d * Math.sin(c[1] * rad), d * Math.cos(c[0] * rad) * Math.cos(c[1] * rad));
      m.lookAt(0, 0, 0);
      room.add(m);
    });
    var map = pmrem.fromScene(room, 0.01, 0.1, 50).texture;
    room.traverse(function (o) { if (o.isMesh) { o.geometry.dispose(); o.material.dispose(); } });
    return map;
  }
  // The finish that covers most of the product decides the light; a small steel ring on a painted flask does not.
  function finishOf(obj) {
    var sum = { metal: 0, gloss: 0, matte: 0, glass: 0 }, a = new T.Vector3(), b = new T.Vector3(), c = new T.Vector3();
    obj.updateWorldMatrix(true, true);
    obj.traverse(function (o) {
      if (!o.isMesh) return;
      var g = o.geometry, pos = g.attributes.position, ix = g.index, n = ix ? ix.count : pos.count, step = 3 * Math.max(1, Math.floor(n / 9000)), area = 0;
      for (var i = 0; i + 2 < n; i += step) {
        a.fromBufferAttribute(pos, ix ? ix.getX(i) : i).applyMatrix4(o.matrixWorld);
        b.fromBufferAttribute(pos, ix ? ix.getX(i + 1) : i + 1).applyMatrix4(o.matrixWorld);
        c.fromBufferAttribute(pos, ix ? ix.getX(i + 2) : i + 2).applyMatrix4(o.matrixWorld);
        area += b.sub(a).cross(c.sub(a)).length() * step / 6;
      }
      var m = Array.isArray(o.material) ? o.material[0] : o.material;
      sum[m.transmission > 0.3 || (m.transparent && m.opacity < 0.6) ? 'glass' : m.metalness > 0.5 && !m.metalnessMap ? 'metal' : m.roughness < 0.3 || m.clearcoat > 0.3 ? 'gloss' : 'matte'] += area;
    });
    return Object.keys(sum).reduce(function (x, y) { return sum[y] > sum[x] ? y : x; }, 'matte');
  }

  var camera = new T.PerspectiveCamera(20, 1, 0.1, 100);   // a product lens: long, so nothing bulges
  var key = new T.DirectionalLight('#fff6ec', 1.4);
  key.position.set(-2.2, 5.4, 2.4);
  key.castShadow = true;
  key.shadow.mapSize.set(512, 512);
  key.shadow.radius = 20;
  key.shadow.blurSamples = 25;
  key.shadow.bias = -0.0005;
  key.shadow.normalBias = 0.02;
  key.shadow.camera.left = key.shadow.camera.bottom = -2.6;
  key.shadow.camera.right = key.shadow.camera.top = 2.6;
  scene.add(key);

  var holder = new T.Group();
  scene.add(holder);
  var reach = { value: 2 };
  var floor = new T.Mesh(new T.PlaneGeometry(12, 12), new T.ShadowMaterial({ opacity: 0.26 }));
  // The shadow thins out with distance and is gone before the canvas ends: a cut shadow shows the picture's edge.
  floor.material.onBeforeCompile = function (sh) {
    sh.uniforms.reach = reach;
    sh.vertexShader = sh.vertexShader.replace('void main() {', 'varying vec2 vAt;\nvoid main() {\n  vAt = position.xy;');
    sh.fragmentShader = sh.fragmentShader.replace('void main() {', 'varying vec2 vAt;\nuniform float reach;\nvoid main() {')
      .replace('opacity * (', 'opacity * (1.0 - smoothstep(reach * 0.35, reach, length(vAt))) * (');
  };
  floor.rotation.x = -Math.PI / 2;
  floor.receiveShadow = true;
  scene.add(floor);
  // Contact: the dark line where a thing touches what it stands on. Without it every product floats.
  var contact = new T.Mesh(new T.PlaneGeometry(1, 1), new T.ShaderMaterial({ transparent: true, depthWrite: false,
    vertexShader: 'varying vec2 u; void main(){ u = uv * 2.0 - 1.0; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'varying vec2 u; void main(){ float r = length(u); gl_FragColor = vec4(0.0, 0.0, 0.0, 0.5 * smoothstep(1.0, 0.62, r)); }' }));
  contact.rotation.x = -Math.PI / 2;
  holder.add(contact);

  // Glass shows what is behind it, and behind a see-through canvas there is nothing: it came out as a white blob. So a
  // product with glass gets the page's own plain ground inside the canvas, and dark edges, which are what draws glass.
  function pageGround() {
    for (var e = ctx.el; e; e = e.parentElement) {
      var m = getComputedStyle(e).backgroundColor.match(/[\d.]+/g);
      if (m && m.length >= 3 && (m.length === 3 || +m[3] === 1)) return new T.Color().setRGB(m[0] / 255, m[1] / 255, m[2] / 255, T.SRGBColorSpace);
    }
    return new T.Color('#ffffff');
  }
  function glassEdges(m) {
    m.onBeforeCompile = function (sh) {
      sh.fragmentShader = sh.fragmentShader.replace('#include <opaque_fragment>',
        '#include <opaque_fragment>\n  { float e = 1.0 - abs(dot(normalize(normal), normalize(vViewPosition))); gl_FragColor.rgb *= 1.0 - 0.62 * smoothstep(0.55, 1.0, e); }');
    };
  }

  var tall = 1, wide = 1;   // half height, and the half width of a full turn
  function place(obj) {
    obj.traverse(function (o) { if (o.isMesh) o.castShadow = o.receiveShadow = true; });
    var box = new T.Box3().setFromObject(obj), size = box.getSize(new T.Vector3());
    var k = 2 / Math.max(size.x, size.y, size.z);   // the longest side is 2 units, whatever the file's units
    obj.scale.multiplyScalar(k);
    obj.position.multiplyScalar(k);
    box.setFromObject(obj);
    obj.position.sub(box.getCenter(new T.Vector3()));
    holder.add(obj);
    size.multiplyScalar(k);
    tall = size.y / 2;
    wide = Math.hypot(size.x, size.z) / 2;
    floor.position.y = -tall - 0.002;
    // The contact patch is as big as what really stands on the floor (the lowest 2%), not the whole outline.
    var foot = new T.Box3(), v = new T.Vector3();
    obj.updateWorldMatrix(true, true);
    obj.traverse(function (o) {
      if (!o.isMesh) return;
      var pos = o.geometry.attributes.position;
      for (var i = 0; i < pos.count; i++) { v.fromBufferAttribute(pos, i).applyMatrix4(o.matrixWorld); if (v.y < -tall + 0.04) foot.expandByPoint(v); }
    });
    if (!foot.isEmpty()) {
      foot.getCenter(v); contact.position.set(v.x, -tall - 0.001, v.z);
      foot.getSize(v); contact.scale.set(v.x * 1.22 + 0.03, v.z * 1.22 + 0.03, 1);
    }
    var glassy = false;
    obj.traverse(function (o) { if (o.isMesh) [].concat(o.material).forEach(function (m) { if (m.transmission > 0) { glassy = true; glassEdges(m); } }); });
    if (glassy) renderer.setClearColor(pageGround(), 1);
    var finish = LIGHT[P.finish] ? P.finish : finishOf(obj);
    ctx.el.setAttribute('data-lit-as', finish);
    scene.environment = studio(LIGHT[finish]);
    scene.environmentIntensity = LIGHT[finish].env;
    key.intensity = LIGHT[finish].key;
    frame();
  }
  var aspect = 1;
  function frame() {
    // Fit the height, and the width of the whole turn, with air around: a long product fills the frame like a photo.
    var t = Math.tan(camera.fov * Math.PI / 360), fit = Math.max(tall * 1.28 / t, wide * 1.04 / (t * aspect)) + wide * 0.7;
    camera.position.set(0, fit * 0.16, fit);
    camera.lookAt(0, -tall * 0.03, 0);
    reach.value = t * aspect * fit * 0.95;
    camera.near = fit / 20; camera.far = fit * 10;
    camera.updateProjectionMatrix();
  }

  // Only the business's own model: never a drawn stand-in (the build refuses an object scene without one).
  if (!P.model) throw new Error('object needs the own 3D model of the business (data-model)');
  var ready = new Promise(function (resolve, reject) {
    // Read with XMLHttpRequest, then parse: fetch never reads a file of a site opened from disk, which is how the
    // meter and the poster maker open it.
    var x = new XMLHttpRequest();
    x.open('GET', P.model); x.responseType = 'arraybuffer';
    x.onload = function () {
      if (x.status && x.status !== 200) return reject(new Error('the model did not load: ' + P.model));
      new T.GLTFLoader().parse(x.response, P.model.replace(/[^/]*$/, ''), function (gltf) { place(gltf.scene); resolve(); }, function (e) { reject(new Error('the model could not be read: ' + (e && e.message || P.model))); });
    };
    x.onerror = function () { reject(new Error('the model did not load: ' + P.model)); };
    x.send();
  });

  var motion = P.motion || 'idle', tiltX = 0, tiltY = 0;
  return {
    ready: ready,
    render: function (f) {
      if (motion === 'scroll') holder.rotation.y = -0.6 + f.progress * Math.PI * 1.2;
      else if (motion === 'idle') holder.rotation.y = f.t * 0.18;
      tiltX += (f.pointer.y * 0.12 - tiltX) * Math.min(1, f.dt * 2.5);
      tiltY += (f.pointer.x * 0.2 - tiltY) * Math.min(1, f.dt * 2.5);
      holder.rotation.x = -tiltX;
      holder.position.x = tiltY * 0.1;
      renderer.render(scene, camera);
    },
    resize: function (w, h, dpr) {
      renderer.setPixelRatio(dpr);
      renderer.setSize(w, h, false);
      camera.aspect = aspect = w / h;
      frame();
    },
    dispose: function () { if (scene.environment) scene.environment.dispose(); renderer.dispose(); pmrem.dispose(); },
  };
});
