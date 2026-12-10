import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { coversScript, fetchFamilies, familyUrl, OPEN_LICENCES } from './fonts.mjs';

const tmp = () => fs.mkdtempSync(path.join(os.tmpdir(), 'sdm-'));
const WOFF2 = new Uint8Array([119, 79, 70, 50, 0, 0]);

// A catalogue entry shaped like the open font catalogue's answer.
const entry = (family, { subsets = ['hebrew', 'latin', 'latin-ext', 'cyrillic'], weights = [400, 700], license = 'OFL-1.1', type = 'google' } = {}) => ({
  id: family.toLowerCase().replace(/ /g, '-'), family, subsets, weights, styles: ['normal'], license, type, version: 'v1', source: 'https://example.org/fonts',
  unicodeRange: Object.fromEntries(subsets.map((s) => [s, s === 'hebrew' ? 'U+0590-05FF' : 'U+0000-00FF'])),
  variants: Object.fromEntries(weights.map((w) => [w, { normal: Object.fromEntries(subsets.map((s) => [s, { url: { woff2: `https://cdn.example/${family}/${s}-${w}.woff2` } }])) }])),
});
const fakeFetch = (catalogue) => async (url) => {
  const u = String(url);
  if (u.startsWith('https://api.fontsource.org/')) {
    const id = u.split('/').pop();
    const e = Object.values(catalogue).find((x) => x.id === id);
    return e ? new Response(JSON.stringify(e), { status: 200 }) : new Response('{}', { status: 404 });
  }
  return new Response(WOFF2, { status: 200 });
};

test('script coverage comes from the subsets; a one-file face counts for every script', () => {
  assert.equal(coversScript(['hebrew', 'latin'], 'hebrew'), true);
  assert.equal(coversScript(['latin', 'latin-ext'], 'hebrew'), false);
  assert.equal(coversScript(['latin-ext'], 'latin'), true);
  assert.equal(coversScript(['full'], 'hebrew'), true);
});

test('the catalogue is asked for the family by its id', () => {
  assert.equal(familyUrl('IBM Plex Sans Hebrew'), 'https://api.fontsource.org/v1/fonts/ibm-plex-sans-hebrew');
});

test('only open licences pass', () => {
  for (const l of ['OFL-1.1', 'Apache-2.0', 'UFL-1.0', 'CC0-1.0', 'MIT', 'OFL-1.1 AND CC-BY-4.0']) assert.ok(OPEN_LICENCES.test(l), l);
  for (const l of ['', 'Proprietary', 'CC-BY-NC-4.0']) assert.equal(OPEN_LICENCES.test(l), false, l); // scan:allow
});

test('a Hebrew site keeps only the hebrew and latin files, points at local copies and records the licence', async () => {
  const out = tmp();
  const res = await fetchFamilies([{ name: 'Some Sans', weights: [400, 700], scripts: ['hebrew', 'latin'] }], out, { fetch: fakeFetch({ a: entry('Some Sans') }) });
  assert.deepEqual([res.missing, res.refused], [[], []]);
  assert.equal(res.files.length, 6);
  for (const f of res.files) assert.ok(fs.existsSync(path.join(out, f)), f);
  assert.ok(res.files.every((f) => /^assets\/fonts\/some-sans-(400|700)-normal-(hebrew|latin|latin-ext)\.woff2$/.test(f)), res.files.join());
  assert.doesNotMatch(res.css, /cdn\.example/);
  assert.match(res.css, /url\(assets\/fonts\/some-sans-400-normal-hebrew\.woff2\) format\('woff2'\);\n  unicode-range: U\+0590-05FF;/);
  assert.match(res.css, /font-display: swap/);
  assert.equal(fs.readFileSync(path.join(out, 'fonts.css'), 'utf8'), res.css);
  assert.match(fs.readFileSync(path.join(out, 'assets', 'fonts', 'LICENCES.md'), 'utf8'), /Some Sans: OFL-1\.1, from https:\/\/example\.org\/fonts/);
});

test('a face outside the Google library is fetched the same way', async () => {
  const res = await fetchFamilies([{ name: 'Other Grotesk', weights: [400], scripts: ['latin'] }], tmp(), { fetch: fakeFetch({ a: entry('Other Grotesk', { subsets: ['latin'], weights: [400], type: 'other' }) }) });
  assert.deepEqual([res.missing, res.refused, res.files.length], [[], [], 1]);
});

test('a family without Hebrew glyphs is reported as missing for a Hebrew site', async () => {
  const res = await fetchFamilies([{ name: 'Latin Serif', weights: [400], scripts: ['hebrew', 'latin'] }], tmp(), { fetch: fakeFetch({ a: entry('Latin Serif', { subsets: ['latin'] , weights: [400] }) }) });
  assert.deepEqual(res.missing, [{ family: 'Latin Serif', script: 'hebrew' }]);
});

test('a family under a closed licence, or without the weight asked for, is refused', async () => {
  const fetch = fakeFetch({ a: entry('Closed Face', { license: 'Proprietary' }), b: entry('Thin Face', { weights: [400] }) }); // scan:allow
  const res = await fetchFamilies([{ name: 'Closed Face', scripts: ['latin'] }, { name: 'Thin Face', weights: [400, 700], scripts: ['latin'] }], tmp(), { fetch });
  assert.equal(res.refused.length, 2, JSON.stringify(res.refused));
  assert.match(res.refused[0].reason, /not an open licence/);
  assert.match(res.refused[1].reason, /no weight 700/);
});

test('a family the catalogue does not know is reported, not thrown', async () => {
  const res = await fetchFamilies([{ name: 'No Such Face', weights: [400], scripts: ['latin'] }], tmp(), { fetch: fakeFetch({}) });
  assert.deepEqual(res.missing, [{ family: 'No Such Face', script: 'latin' }]);
});

test("the brand's own files are copied with their licence statement, and refused without one", async () => {
  const src = tmp();
  fs.mkdirSync(path.join(src, 'brand'));
  fs.writeFileSync(path.join(src, 'brand', 'Own-Bold.woff2'), WOFF2);
  fs.writeFileSync(path.join(src, 'brand', 'not-a-font.woff2'), 'hello');
  const fam = { name: 'Own Face', source: 'brand', files: [{ file: 'brand/Own-Bold.woff2', weight: 700 }] };
  const ok = await fetchFamilies([{ ...fam, licence: 'Web licence bought from the foundry, 2026, up to 100k views a month.' }], src);
  assert.deepEqual(ok.refused, []);
  assert.deepEqual(ok.files, ['assets/fonts/own-face-700-normal.woff2']);
  assert.match(ok.css, /font-family: 'Own Face';\n  font-style: normal;\n  font-weight: 700;/);
  assert.match(fs.readFileSync(path.join(src, 'assets', 'fonts', 'LICENCES.md'), 'utf8'), /Own Face: the brand's own files\. Web licence bought/);
  assert.match((await fetchFamilies([fam], src)).refused[0].reason, /no licence statement/);
  const bad = await fetchFamilies([{ ...fam, licence: 'bought', files: [{ file: 'brand/not-a-font.woff2' }, { file: '../outside.woff2' }] }], src);
  assert.equal(bad.refused.length, 2, JSON.stringify(bad.refused));
});

test('the real catalogue answers', { skip: process.env.SITE_OFFLINE === '1' && 'offline' }, async () => {
  const out = tmp();
  const res = await fetchFamilies([{ name: 'IBM Plex Sans Hebrew', weights: [400], scripts: ['hebrew'] }], out);
  assert.deepEqual([res.missing, res.refused], [[], []]);
  const first = fs.readFileSync(path.join(out, res.files[0]));
  assert.equal(first.subarray(0, 4).toString('latin1'), 'wOF2');
});
