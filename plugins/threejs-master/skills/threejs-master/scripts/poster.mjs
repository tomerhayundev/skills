#!/usr/bin/env node
// The picture that stands in the page before, and instead of, the scene: its own first frame, once wide and once tall.
//   node poster.mjs http://localhost:5173/scene/ public/scene --t 0      writes public/scene/poster-wide.webp and poster-tall.webp
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { open } from './chrome.mjs';
const [url, out, ...rest] = process.argv.slice(2), t = rest[rest.indexOf('--t') + 1] ?? 0;
if (!out) { console.log('node poster.mjs <address> <folder> [--t seconds] [--sizes 1600x900,600x1200]'); process.exit(1); }
mkdirSync(out, { recursive: true }); const chrome = await open();
try {
  const sizes = rest.includes('--sizes') ? rest[rest.indexOf('--sizes') + 1] : '1600x900,600x1200';
  for (const [name, width, height] of sizes.split(',').map((s) => s.split('x').map(Number)).map(([w, h]) => [w >= h ? 'wide' : 'tall', w, h])) { // one after the other: a page behind another one sleeps
    const page = await chrome.page({ width, height, dpr: 1 }); await page.go(`${url}${url.includes('?') ? '&' : '?'}t=${rest.includes('--t') ? t : 0}`, { until: 'document.querySelector("[data-stage=on]")' });
    const data = await page.run('(__stage.act.render(), __stage.canvas.toDataURL("image/webp", 0.72))'); const buf = Buffer.from(data.split(',')[1], 'base64');
    writeFileSync(join(out, `poster-${name}.webp`), buf); console.log(`${join(out, `poster-${name}.webp`)}  ${Math.round(buf.length / 1024)} kB`);
  }
} finally { await chrome.close(); }
