// Read the movement of the real thing off a video that plays in a browser tab, as numbers. Nothing is downloaded or saved.
// Paste the whole file into the page (a browser tool's "run JavaScript"), then, in this order:
//   study.grab(59, 67.4, 24, 427)      from second 59 to 67.4, 24 frames a second, 427 pixels wide. Runs by itself and waits out an advertisement; ask study.state until done, then look at error.
//                                      First pass over a whole film: study.grab(0, 120, 4, 200). For a moment that blurs: 15 or 24 a second
//   study.show(59, 67.4, .7, 4)        a sheet of what was grabbed, .7 s apart, 4 in a row, over the page: wait 2 to 5 seconds (a picture taken at once is grey), take a screenshot, read the pixels of
//                                      the points you want (scale: one picture of the sheet is study.state.w pixels wide in track units). study.hide()
//   study.track("eye", 59.7, 258, 58, 59.2, 61.1)   follows the spot at x 258, y 58 of second 59.7 back to 59.2 and on to 61.1. It stops by itself where it
//                                      loses the spot: look at from, to and worst. Below .75 the spot is not to be trusted.
//   study.pace(101)                    speeds of every tracked spot. 101 = height of its head (or another length of its body) in pixels of the grab.
//   study.data()                       the raw places, to keep and to compare with move.pace / move.beside
// Choose spots with an edge or a corner that turns little: an eye, a nostril, a knuckle, a bolt, a mark on a wheel. A smooth patch slides.
// The camera must stand still; if it does not, track a spot on the background too and subtract it. Leave out cuts.
window.study = (() => {
  const S = { state: { done: true, n: 0, w: 0, h: 0 }, F: [], fps: 24, t0: 0, T: {} };
  const wait = ms => new Promise(r => setTimeout(r, ms));
  S.grab = (t0, t1, fps = 24, w = 427) => {
    const v = [...document.querySelectorAll('video')].sort((a, b) => b.clientWidth - a.clientWidth)[0];
    const h = Math.round(w * v.videoHeight / v.videoWidth), c = document.createElement('canvas');
    if (!h) return 'the video has no picture yet: let it start, then call again';
    c.width = w; c.height = h;
    const g = c.getContext('2d', { willReadFrequently: true });
    S.F = []; S.fps = fps; S.t0 = t0; S.T = {}; S.state = { done: false, n: 0, w, h };
    (async () => {
      // an advertisement plays in the same player: wait it out, or the sheet shows the wrong film
      const ad = () => !!document.querySelector('.ad-showing');
      if (ad()) { S.state.ad = true; v.play(); }
      for (let k = 0; ad() && k < 180; k++) await wait(1000);
      if (ad()) { S.state.done = true; S.state.error = 'an advertisement is still playing'; return; }
      S.state.ad = false;
      v.pause();
      if (Math.abs(v.videoWidth / v.videoHeight - w / h) > .02) { S.state.done = true; S.state.error = 'the picture has another shape now: call again'; return; }
      for (let i = 0; t0 + i / fps < t1; i++) {
        await new Promise(r => { const d = () => { v.removeEventListener('seeked', d); r(); }; v.addEventListener('seeked', d); v.currentTime = t0 + i / fps; setTimeout(d, 3000); });
        await wait(8);
        g.drawImage(v, 0, 0, w, h);
        const p = g.getImageData(0, 0, w, h).data, a = new Float32Array(w * h);
        for (let k = 0; k < a.length; k++) a[k] = (p[4 * k] + p[4 * k + 1] + p[4 * k + 2]) / 3;
        S.F.push(a); S.state.n = S.F.length;
      }
      S.state.done = true;
    })();
    return S.state;
  };
  S.hide = () => document.getElementById('__study')?.remove();
  S.show = (t0, t1, step, cols = 4) => {
    S.hide();
    const { w, h } = S.state, N = Math.floor((t1 - t0) / step), s = document.createElement('canvas');
    s.id = '__study'; s.width = cols * w; s.height = Math.ceil(N / cols) * h;
    s.style.cssText = 'position:fixed;inset:0;width:100vw;height:100vh;object-fit:contain;background:#fff;z-index:2147483647';
    const g = s.getContext('2d'); g.font = 'bold 14px sans-serif'; g.fillStyle = '#ff0';
    for (let i = 0; i < N; i++) {
      const a = S.F[Math.round((t0 + i * step - S.t0) * S.fps)]; if (!a) continue;
      const d = g.createImageData(w, h);
      for (let k = 0; k < a.length; k++) { d.data[4 * k] = d.data[4 * k + 1] = d.data[4 * k + 2] = a[k]; d.data[4 * k + 3] = 255; }
      const x = i % cols * w, y = (i / cols | 0) * h;
      g.putImageData(d, x, y); g.fillText((t0 + i * step).toFixed(2), x + 4, y + 14);
      for (const q of Object.values(S.T)) { const m = q.find(z => Math.abs(z[0] - (t0 + i * step)) < .6 / S.fps); if (m) g.fillRect(x + m[1] - 2, y + m[2] - 2, 4, 4); }
    }
    document.body.append(s);
    return [s.width, s.height];
  };
  const patch = (a, cx, cy, r) => {
    const { w, h } = S.state, p = new Float32Array((2 * r + 1) ** 2); let k = 0, m = 0, n = 0;
    for (let v = -r; v <= r; v++) for (let u = -r; u <= r; u++) {
      const X = Math.min(w - 1.01, Math.max(0, cx + u)), Y = Math.min(h - 1.01, Math.max(0, cy + v)), i = X | 0, j = Y | 0, f = X - i, e = Y - j;
      const z = a[j * w + i] * (1 - f) * (1 - e) + a[j * w + i + 1] * f * (1 - e) + a[(j + 1) * w + i] * (1 - f) * e + a[(j + 1) * w + i + 1] * f * e;
      p[k++] = z; m += z;
    }
    m /= k; for (let q = 0; q < k; q++) { p[q] -= m; n += p[q] * p[q]; } n = Math.sqrt(n) + 1e-6; for (let q = 0; q < k; q++) p[q] /= n;
    return p;
  };
  const dot = (p, q) => { let z = 0; for (let k = 0; k < p.length; k++) z += p[k] * q[k]; return z; };
  const one = (t, x, y, dir, end, r, s) => {
    let i = Math.round((t - S.t0) * S.fps), T = patch(S.F[i], x, y, r), vx = 0, vy = 0;
    const out = [[+(i / S.fps + S.t0).toFixed(3), x, y, 1]];
    for (i += dir; i >= 0 && i < S.F.length && dir * (i / S.fps + S.t0 - end) <= 0; i += dir) {
      let best = -2, bx = x, by = y;
      for (let v = -s; v <= s; v += 2) for (let u = -s; u <= s; u += 2) { const c = dot(T, patch(S.F[i], x + vx + u, y + vy + v, r)); if (c > best) { best = c; bx = x + vx + u; by = y + vy + v; } }
      for (const q of [1, .5, .25, .12]) for (let go = true; go;) { go = false; for (const [u, v] of [[q, 0], [-q, 0], [0, q], [0, -q]]) { const c = dot(T, patch(S.F[i], bx + u, by + v, r)); if (c > best + 1e-6) { best = c; bx += u; by += v; go = true; } } }
      if (best < .72) break;
      vx = (bx - x) * .6; vy = (by - y) * .6; x = bx; y = by;
      const P = patch(S.F[i], x, y, r); let n = 0;                 // the spot turns and changes: the pattern learns a quarter of each new frame
      T = T.map((z, k) => { const q = .75 * z + .25 * P[k]; n += q * q; return q; }); n = Math.sqrt(n); T = T.map(z => z / n);
      out.push([+(i / S.fps + S.t0).toFixed(3), +x.toFixed(2), +y.toFixed(2), +best.toFixed(2)]);
    }
    return out;
  };
  S.track = (name, t, x, y, from, to, r = 11, s = 16) => {
    const q = [...one(t, x, y, -1, from, r, s).slice(1).reverse(), ...one(t, x, y, 1, to, r, s)];
    S.T[name] = q;
    return { name, from: q[0][0], to: q[q.length - 1][0], frames: q.length, worst: Math.min(...q.map(z => z[3])) };
  };
  S.pace = size => Object.entries(S.T).map(([n, q]) => {
    const v = q.slice(1).map((z, i) => Math.hypot(z[1] - q[i][1], z[2] - q[i][2]) * S.fps / size), b = [...v].sort((a, c) => a - c), at = k => +b[Math.min(b.length - 1, Math.floor(k * b.length))].toFixed(2);
    return { name: n, frames: v.length, typical: at(.5), quick: at(.9), top: at(1), still: +(v.filter(z => z < .15).length / v.length).toFixed(2) };
  });
  S.data = () => JSON.stringify(Object.fromEntries(Object.entries(S.T).map(([n, q]) => [n, { from: q[0][0], fps: S.fps, xy: q.map(z => [Math.round(z[1] * 10) / 10, Math.round(z[2] * 10) / 10]) }])));
  return S;
})();
'ready';
