#!/usr/bin/env node
// node run.mjs http://localhost:5199/check/      runs page.js in the installed Chrome and prints what passed. Exit 1 when something failed.
import { open, sleep } from '../scripts/chrome.mjs';
const url = process.argv[2]; if (!url) { console.log('node run.mjs <address of the page that loads tests/page.js>'); process.exit(1); }
const chrome = await open(); let failed = 1;
try {
  const page = await chrome.page({ width: 900, height: 900, dpr: 1 }), end = Date.now() + 45000; await page.go(url, { until: 'document.querySelector("#out")' });
  let r = null; while (!r && Date.now() < end) { await sleep(300); r = await Promise.race([page.run('globalThis.__tests ?? null'), sleep(4000)]); }
  if (r) { failed = r.failed; console.log(r.lines.join('\n')); console.log(failed ? `${failed} failed` : `all ${r.lines.length} passed`); }
  else console.log('stopped after 45 s; so far:\n' + ((await Promise.race([page.run('document.querySelector("#out").textContent'), sleep(3000)])) ?? 'the page does not answer: an endless loop'));
  for (const l of new Set(page.log)) console.log('  ! ' + l);
} finally { await chrome.close(); }
process.exit(failed ? 1 : 0);
