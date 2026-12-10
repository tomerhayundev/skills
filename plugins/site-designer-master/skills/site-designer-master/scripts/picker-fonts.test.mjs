import { test, before, after } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { startServer } from './serve.mjs';
import { registerPicker, cleanFonts } from './picker.mjs';
import { buildPrompt } from './prompt.mjs';
import { makeLibrary } from './fixtures/make-library.mjs';
import { LIST_URL, RANK_URL } from './font-catalogue.mjs';

const tmp = () => fs.mkdtempSync(path.join(os.tmpdir(), 'sdm-'));
const work = tmp();
const WOFF2 = new Uint8Array([119, 79, 70, 50, 7]);
const entry = (family, subsets, weights = [400, 700]) => ({ id: family.toLowerCase().replace(/ /g, '-'), family, category: 'serif', subsets, weights, styles: ['normal'], license: 'OFL-1.1', type: 'google' });
let asked = [];
// A font catalogue on this machine: two Hebrew faces, one Latin-only face, and the files.
const fontFetch = async (url) => {
  asked.push(String(url));
  if (url === LIST_URL) return new Response(JSON.stringify([entry('Hebrew Serif', ['hebrew', 'latin']), entry('Hebrew Sans', ['hebrew', 'latin']), entry('Latin Serif', ['latin'])]));
  if (url === RANK_URL) return new Response('{"familyMetadataList":[]}');
  if (/cdn\.jsdelivr\.net\/fontsource\/fonts\/hebrew-serif@latest\/hebrew-700-normal\.woff2$/.test(url)) return new Response(WOFF2);
  return new Response('', { status: 404 });
};
let srv;
before(async () => {
  registerPicker({ work, brief: { business: 'מאפייה', lang: 'he', modes: { '/': 'persuade' } }, libraryDir: makeLibrary(tmp(), { sites: 3 }), fontFetch });
  srv = await startServer({ root: work, dataDir: tmp(), port: 0 });
});
after(() => srv.close());
const get = (p) => fetch(srv.url + p);

test('the font list holds only faces that cover the site language, each with its specimen file', async () => {
  const r = await (await get('/_picker/api/fonts?role=heading')).json();
  assert.equal(r.available, true);
  assert.deepEqual(r.items.map((f) => f.family).sort(), ['Hebrew Sans', 'Hebrew Serif']);
  assert.deepEqual(r.items[0].specimen, { subset: 'hebrew', weight: 700 });
});

test('a specimen file is served from the catalogue, cached, and nothing else is fetched', async () => {
  const r = await get('/_picker/fontfile/hebrew-serif/hebrew/700.woff2');
  assert.equal(r.status, 200);
  assert.equal(r.headers.get('content-type'), 'font/woff2');
  assert.ok(fs.existsSync(path.join(work, '.font-cache', 'hebrew-serif-hebrew-700.woff2')));
  asked = [];
  assert.equal((await get('/_picker/fontfile/hebrew-serif/hebrew/700.woff2')).status, 200);
  assert.deepEqual(asked, []);
  assert.equal((await get('/_picker/fontfile/latin-serif/hebrew/400.woff2')).status, 404);
  assert.equal((await get('/_picker/fontfile/..%2F..%2Fx/hebrew/400.woff2')).status, 404);
});

test('saved font choices keep only clean names, and the build prompt carries them', () => {
  const f = cleanFonts({ heading: { id: 'hebrew-serif', family: 'Hebrew Serif', license: 'OFL-1.1' }, body: { id: '../x', family: 'Bad' }, brand: { name: 'Brand Face', licence: 'web licence, bought 2026' }, other: 1 });
  assert.deepEqual(Object.keys(f), ['heading', 'brand']);
  const p = buildPrompt({ taste: { fonts: f } });
  assert.match(p, /## Type\n\nThe user chose by sight, set in the site's own words: headings: "Hebrew Serif" \(OFL-1\.1\)\./);
  assert.match(p, /The brand's own font: "Brand Face"\. Licence in the user's words: "web licence, bought 2026"/);
  assert.match(buildPrompt({ taste: {} }), /No font chosen: choose from the brand/);
});
