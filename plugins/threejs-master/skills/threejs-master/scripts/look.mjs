#!/usr/bin/env node
// See the real page, on a desktop and on a phone, use it, and read what it costs.
//   node look.mjs http://localhost:5199/town/ --out shots --sizes desktop,phone --do "wait 1; shot start; key KeyW 2000; shot riding; drag .5,.5 .8,.5 600; shot turned"
//   node look.mjs URL --at 0,1.5,3          pictures of exact seconds (uses ?t=)
//   node look.mjs URL --at 1.5 --part .3,.1,.5,.4   the same second, one part of it three times as large: faces and hands are judged like this
//   Each picture comes with its light: how much of it is black, its middle tone (0 to 100), how much is burnt white. Read it for the subject, not the page.
//   node look.mjs URL --calm | --webgl | --tier low | --query "sky=night"
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { open, sleep } from './chrome.mjs';

const [url, ...rest] = process.argv.slice(2);
if (!url) { console.log('node look.mjs <url> [--out dir] [--sizes desktop,phone] [--do "..."] [--at 0,2] [--part x0,y0,x1,y1] [--calm] [--webgl] [--tier low] [--query a=b] [--name x] [--ready expr] [--slow 4]'); process.exit(1); }
const arg = (k, d) => { const i = rest.indexOf(`--${k}`); return i < 0 ? d : rest[i + 1]?.startsWith('--') || rest[i + 1] === undefined ? true : rest[i + 1]; };
const out = arg('out', 'shots'), name = arg('name', ''); mkdirSync(out, { recursive: true });
const address = (extra = {}) => { const u = new URL(url); for (const [k, v] of new URLSearchParams(arg('query', '') || '')) u.searchParams.set(k, v); if (arg('webgl')) u.searchParams.set('webgl', ''); if (arg('tier')) u.searchParams.set('tier', arg('tier')); for (const [k, v] of Object.entries(extra)) u.searchParams.set(k, v); return u.href; };

// How much of the picture (or of the part asked for) is lost in black or burnt white. Shares of the area, after shrinking, so that thin lines and grain do not count.
const light = (page, png) => page.run(`(async () => { const i = new Image(); i.src = 'data:image/png;base64,${png.toString('base64')}'; await i.decode(); const c = new OffscreenCanvas(240, Math.max(1, Math.round(240 * i.height / i.width))), g = c.getContext('2d'); g.drawImage(i, 0, 0, c.width, c.height);
  const d = g.getImageData(0, 0, c.width, c.height).data, l = []; for (let k = 0; k < d.length; k += 4) l.push((d[k] * .2126 + d[k + 1] * .7152 + d[k + 2] * .0722) / 255); l.sort((a, b) => a - b); const p = (v) => Math.round(v * 100);
  return '   black ' + p(l.filter((v) => v < .08).length / l.length) + '%  middle ' + p(l[l.length >> 1]) + '  burnt ' + p(l.filter((v) => v > .97).length / l.length) + '%'; })()`).catch(() => '');

const chrome = await open(); let failed = false;
try {
  for (const size of String(arg('sizes', 'desktop')).split(',')) {
    const page = await chrome.page(size, { calm: !!arg('calm'), slow: +arg('slow', 0) });
    const save = async (label, part) => { const hurt = await page.run("document.querySelector('vite-error-overlay')?.shadowRoot?.querySelector('.message')?.textContent ?? ''"); if (hurt) console.log(`  ! an error message covers the page: ${hurt.slice(0, 300)}`); const f = join(out, [name, size, label].filter(Boolean).join('-') + '.png'); const png = await page.shot(part); writeFileSync(f, png); console.log(`  ${f}${await light(page, png)}`); };
    const until = arg('ready', "document.querySelector('[data-stage]')");
    if (arg('at')) {
      const times = String(arg('at')).split(',').map(Number).sort((a, b) => a - b); await page.go(address({ t: times[0] }), { until }); await sleep(600); const shots = [];
      for (const t of times) { await page.run(`__stage.seek(${t})`); await sleep(60); await save(`t${t}`, arg('part') && String(arg('part')).split(',').map(Number)); shots.push(join(out, [name, size, `t${t}`].filter(Boolean).join('-') + '.png')); }
      if (arg('sheet')) { const { sheet } = await import('./sheet.mjs'); await sheet(join(out, [name, size, 'sheet'].filter(Boolean).join('-') + '.png'), shots.map((f, i) => ({ f, label: `${times[i]} s` })), { cols: +arg('cols', size === 'desktop' ? 3 : 5) }); }
    } else {
      const ms = await page.go(address(), { until });
      const gap = await page.run('new Promise((done) => { let last = performance.now(), worst = 0; const end = last + 1500, f = () => { const n = performance.now(); worst = Math.max(worst, n - last); last = n; n < end ? requestAnimationFrame(f) : done(Math.round(worst)); }; requestAnimationFrame(f); })');
      console.log(`${size}: first picture after ${ms} ms, longest pause after it ${gap} ms, ${(page.bytes / 1048576).toFixed(2)} MB${await page.run('globalThis.__stage?.took ? `  (build ${__stage.took.build}, shaders ${__stage.took.shaders}, card ${__stage.took.card} ms)` : ""')}`);
      await page.run('globalThis.__stage && (__stage.meter.on = true)');
      for (const step of String(arg('do', 'wait 1; shot page')).split(/;\s*(?=(?:wait|shot|key|tap|drag|scroll|run|reset)\b)/).map((x) => x.trim()).filter(Boolean)) {
        const [verb, ...a] = step.split(/\s+/); const xy = (v) => v.split(',').map(Number);
        if (verb === 'wait') await sleep(a[0] * 1000);
        else if (verb === 'shot') await save(a[0], a[1]?.split(',').map(Number)); // shot face 0.4,0.2,0.6,0.5 looks closely at one part
        else if (verb === 'key') await page.key(a[0], +(a[1] ?? 80));
        else if (verb === 'tap') await page.tap(...xy(a[0]));
        else if (verb === 'drag') await page.drag(a.filter((v) => v.includes(',')).map(xy), +(a.find((v) => !v.includes(',')) ?? 400));
        else if (verb === 'scroll') await page.run(`scrollTo({ top: ${a[0]} * (document.documentElement.scrollHeight - innerHeight), behavior: 'instant' })`);
        else if (verb === 'run') console.log('  =', JSON.stringify(await page.run(a.join(' '))));
        else if (verb === 'reset') await page.run('__stage.meter.frames.length = __stage.meter.gpu.length = __stage.meter.cpu.length = 0');
        else throw new Error(`unknown step: ${verb}`);
      }
      const r = await page.run('globalThis.__stage ? { ...__stage.meter.report(), tier: __stage.tier.name, ratio: __stage.governor.ratio, webgpu: __stage.webgpu, wide: innerWidth, overflow: document.documentElement.scrollWidth > innerWidth } : null');
      if (r) console.log(`  ${r.webgpu ? 'WebGPU' : 'WebGL2'} ${r.tier} x${r.ratio?.toFixed(2)}  frame ${r.frame.median}/${r.frame.worst5} ms  gpu ${r.gpu.median} ms  cpu ${r.cpu.median} ms  ${r.calls} calls  ${Math.round(r.triangles / 1000)}k tris  ${r.memory.mb} MB  page ${r.wide}px${r.overflow ? '  SIDEWAYS SCROLL' : ''}`);
    }
    for (const l of [...new Set(page.log)]) { console.log('  ! ' + l); if (!l.startsWith('warning')) failed = true; }
    await page.close();
  }
} finally { await chrome.close(); }
process.exit(failed ? 2 : 0);
