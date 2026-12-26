// Read places off a picture of the real thing: puts one picture of the page (the largest image, or the frame a video stands on) over the whole page with a grid, so that a screenshot can be read as numbers.
// Send this whole text as the code of one browser call, last line set to what you want:
//   measure()                      the largest picture on the page, or the video where it stands now
//   measure({ t: 12.4 })           the video at second 12.4
//   measure({ cut: [20, 10, 60, 80] })   only a part, in per cent from the left and the top: from x 20, y 10 to x 60, y 80. The numbers on the grid stay those of the whole picture
// Lines every 5, numbers every 10, both in per cent of the picture's WIDTH, down as well, so that lengths may be compared. Then take a screenshot and write the places down for kit/likeness.py. measure.hide() takes it away.
window.measure = async (o = {}) => {
  measure.hide();
  const big = a => [...a].sort((p, q) => q.clientWidth * q.clientHeight - p.clientWidth * p.clientHeight)[0];
  const v = big(document.querySelectorAll('video')), im = v && v.videoHeight ? v : big(document.querySelectorAll('img'));
  if (o.t !== undefined) { v.pause(); await new Promise(r => { v.addEventListener('seeked', r, { once: true }); v.currentTime = o.t; setTimeout(r, 3000); }); }
  const W = im.videoWidth || im.naturalWidth, H = im.videoHeight || im.naturalHeight, [a, b, c, d] = o.cut || [0, 0, 100, 100 * H / W], w = 1800, k = w / (c - a), h = Math.round((d - b) * k);
  const q = document.createElement('canvas'), g = q.getContext('2d'); q.id = '__measure'; q.width = w; q.height = h;
  g.drawImage(im, a / 100 * W, b / 100 * W, (c - a) / 100 * W, (d - b) / 100 * W, 0, 0, w, h);
  const step = c - a > 45 ? 5 : c - a > 18 ? 2 : 1;
  g.font = 'bold 20px sans-serif'; g.direction = 'ltr'; g.textAlign = 'left';
  for (const [from, to, across] of [[a, c, true], [b, d, false]]) for (let x = Math.ceil(from / step) * step; x <= to; x += step) {
    const p = (x - from) * k, ten = x % (2 * step) === 0; g.strokeStyle = ten ? 'rgba(255,255,0,.75)' : 'rgba(255,255,255,.35)'; g.lineWidth = ten ? 1.5 : 1;
    g.beginPath(); across ? (g.moveTo(p, 0), g.lineTo(p, h)) : (g.moveTo(0, p), g.lineTo(w, p)); g.stroke();
    if (ten) { const [tx, ty] = across ? [p + 3, 20] : [3, p - 4]; g.fillStyle = 'rgba(0,0,0,.6)'; g.fillRect(tx - 2, ty - 17, 34, 21); g.fillStyle = '#ff0'; g.fillText(x, tx, ty); }
  }
  q.style.cssText = 'position:fixed;inset:0;width:100vw;height:100vh;object-fit:contain;background:#fff;z-index:2147483647'; document.body.append(q);
  return `${W} x ${H}`;
};
measure.hide = () => document.getElementById('__measure')?.remove();
measure()
