// See the real thing first: a sheet of pictures out of a video that plays in a browser tab, in colour. Short on purpose: send this whole text as the code of one browser call,
// with the last line set to the seconds you want: look(from, to, pictures a second, in a row). Ask look.state until it says done, then take a screenshot of the whole page
// (a cut-out of a page that was not on screen comes back grey). First the film at 1 a second, then the act at 4, then its quickest half second at 24. look.hide() takes it away.
// To read speeds off it: scripts/track.js. Nothing is downloaded or saved. If the pictures are flat black, the page forbids reading them: use another video.
// A thing that is small in the picture: a fifth value cuts a part out, in per cent of width and height [left, top, right, bottom]: look(3, 4, 24, 6, [40, 20, 70, 80]).
window.look = async (a, b, fps = 4, cols = 6, cut = [0, 0, 100, 100]) => {
  const v = [...document.querySelectorAll('video')].sort((p, q) => q.clientWidth - p.clientWidth)[0], z = ms => new Promise(r => setTimeout(r, ms));
  look.hide(); look.state = 'waiting for an advertisement';
  for (let k = 0; document.querySelector('.ad-showing') && k < 120; k++) await z(1000);
  for (let k = 0; !(v.readyState > 1 && v.videoHeight) && k < 50; k++) await z(200);
  v.pause(); look.state = 'working';
  const n = Math.max(1, Math.round((b - a) * fps)), w = 320, VW = v.videoWidth / 100, VH = v.videoHeight / 100, h = Math.round(w * (cut[3] - cut[1]) * VH / ((cut[2] - cut[0]) * VW)), c = document.createElement('canvas'), g = c.getContext('2d');
  c.id = '__look'; c.width = cols * w; c.height = Math.ceil(n / cols) * h; g.font = 'bold 15px sans-serif'; g.direction = 'ltr'; g.textAlign = 'left';
  c.style.cssText = 'position:fixed;inset:0;width:100vw;height:100vh;object-fit:contain;background:#fff;z-index:2147483647'; document.body.append(c);
  for (let i = 0; i < n; i++) {
    const t = a + i / fps, x = i % cols * w, y = (i / cols | 0) * h;
    await new Promise(r => { v.addEventListener('seeked', r, { once: true }); v.currentTime = t; setTimeout(r, 3000); }); await z(20);
    g.drawImage(v, cut[0] * VW, cut[1] * VH, (cut[2] - cut[0]) * VW, (cut[3] - cut[1]) * VH, x, y, w, h); g.fillStyle = '#000'; g.fillRect(x, y, 48, 19); g.fillStyle = '#ff0'; g.fillText(t.toFixed(2), x + 3, y + 15);
  }
  look.state = 'done';
};
look.hide = () => document.getElementById('__look')?.remove();
look(10, 34, 1, 6); 'ask look.state'
