#!/usr/bin/env node
// Put pictures side by side on one page: old against new, ours against a reference, all the moments of a shot.
//   node sheet.mjs out.png --cols 3 a.png b.png=after c.png       --blind shuffles them, names them A B C and writes the key beside the sheet
import { readFileSync, writeFileSync } from 'node:fs';
import { basename, extname } from 'node:path';
import { pathToFileURL } from 'node:url';
import { open, sleep } from './chrome.mjs';

export async function sheet(out, items, { cols = 3, width = 1800, blind = false } = {}) {
  if (blind) { items = items.map((v) => [Math.random(), v]).sort((x, y) => x[0] - y[0]).map(([, v], i) => ({ ...v, label: String.fromCharCode(65 + i), was: v.label })); writeFileSync(out.replace(/\.\w+$/, '.key.txt'), items.map((v) => `${v.label} = ${v.was}`).join('\n')); }
  const html = `<body style="margin:0;background:#111;font:15px system-ui;color:#ddd"><div style="display:grid;grid-template-columns:repeat(${cols},1fr);gap:8px;padding:8px;align-items:start">${items.map((v) => `<figure style="margin:0"><img style="width:100%;display:block" src="data:image/${extname(v.f).slice(1).replace('jpg', 'jpeg')};base64,${readFileSync(v.f).toString('base64')}"><figcaption style="padding:4px 2px">${v.label}</figcaption></figure>`).join('')}</div>`;
  const chrome = await open();
  try {
    const page = await chrome.page({ width, height: 900, dpr: 1 });
    await page.run(`document.open(); document.write(${JSON.stringify(html)}); document.close()`); await sleep(300);
    const h = await page.run('Promise.all([...document.images].map((i) => i.decode())).then(() => Math.ceil(document.querySelector("div").getBoundingClientRect().height))');
    await page.send('Emulation.setDeviceMetricsOverride', { width, height: h, deviceScaleFactor: 1, mobile: false }); await sleep(150);
    writeFileSync(out, await page.shot());
  } finally { await chrome.close(); }
  console.log(out);
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const [out, ...rest] = process.argv.slice(2), take = (k, d) => { const i = rest.indexOf(k); return i < 0 ? d : rest.splice(i, 2)[1]; };
  const cols = +take('--cols', 3), width = +take('--width', 1800), b = rest.indexOf('--blind'); if (b >= 0) rest.splice(b, 1);
  if (!out || !rest.length) { console.log('node sheet.mjs out.png [--cols 3] [--blind] a.png[=label] ...'); process.exit(1); }
  await sheet(out, rest.map((r) => { const i = r.indexOf('=', 2); return i < 0 ? { f: r, label: basename(r, extname(r)) } : { f: r.slice(0, i), label: r.slice(i + 1) }; }), { cols, width, blind: b >= 0 });
}
