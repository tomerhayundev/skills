import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { SKILL_DIR, readJson } from './lib/cli.mjs';
import { candidates, loadCatalogue, specimen, specimenFile, LIST_URL, RANK_URL } from './font-catalogue.mjs';

const tmp = () => fs.mkdtempSync(path.join(os.tmpdir(), 'sdm-'));
const OVER = readJson(path.join(SKILL_DIR, 'assets', 'slop-catalogue.json')).overusedFonts;
const fam = (family, o = {}) => ({ id: family.toLowerCase().replace(/ /g, '-'), family, category: 'sans-serif', subsets: ['latin', 'latin-ext', 'hebrew'], weights: [400, 700], styles: ['normal'], license: 'OFL-1.1', type: 'google', rank: 900, added: '2024-01-01', script: '', ...o });
const names = (list) => list.map((f) => f.family);

const CAT = { families: [
  fam('Quiet Sans'),
  fam('Newer Serif', { category: 'serif', added: '2026-05-01' }),
  fam(OVER.list[0]),                                                        // on the dated list
  fam('Everywhere Sans', { rank: OVER.popularRank }),                       // at the popularity cut
  fam('Latin Only', { subsets: ['latin'] }),
  fam('Closed Face', { license: 'Proprietary' }), // scan:allow
  fam('Script Face', { category: 'display', weights: [400], added: '2023-01-01' }),
  fam('Script Face Glitch', { category: 'display', weights: [400], added: '2023-02-01' }),   // an effect cut
  fam('Redact'), fam('Redact 20', { added: '2024-01-01' }),                // released together: folded
  fam('Thin Display', { category: 'display', weights: [400] }),
  fam('Code Face', { category: 'monospace' }),
  fam('Other Script', { script: 'Deva' }),
  fam('Outside Face', { type: 'other', rank: null, added: null }),
] };

test('only open, unlisted, not-too-popular faces that cover the site scripts are offered', () => {
  const he = names(candidates(CAT, { lang: 'he', role: 'heading' }));
  assert.deepEqual(he, ['Newer Serif', 'Quiet Sans', 'Redact', 'Thin Display', 'Script Face', 'Outside Face']);
  assert.ok(names(candidates(CAT, { lang: 'en', role: 'heading' })).includes('Latin Only'));
});

test('the brand font is offered even when it is on the list', () => {
  const listed = OVER.list[0];
  assert.ok(names(candidates(CAT, { lang: 'en', role: 'heading', brandFonts: [listed] })).includes(listed));
});

test('body text needs a text face with a regular and a bold; monospace only when asked for', () => {
  const body = names(candidates(CAT, { lang: 'en', role: 'body' }));
  assert.equal(body.includes('Thin Display'), false);
  assert.equal(body.includes('Code Face'), false);
  assert.ok(names(candidates(CAT, { lang: 'en', role: 'body', category: 'monospace' })).includes('Code Face'));
});

test('the specimen file is the site script at the weight the role uses', () => {
  assert.deepEqual(specimenFile(fam('A', { weights: [300, 600, 800] }), ['hebrew', 'latin'], 'heading'), { subset: 'hebrew', weight: 600 });
  assert.deepEqual(specimenFile(fam('A', { weights: [300, 400] }), ['latin'], 'body'), { subset: 'latin', weight: 400 });
});

test('the catalogue is fetched once and kept a week; ranks, dates and finer kinds come from the library metadata', async () => {
  const work = tmp();
  let calls = 0;
  const fetch = async (url) => {
    calls++;
    if (url === LIST_URL) return new Response(JSON.stringify([{ id: 'a', family: 'A', category: 'sans-serif', subsets: ['latin'], weights: [400], styles: ['normal'], license: 'OFL-1.1', type: 'google' }]));
    if (url === RANK_URL) return new Response(`)]}'\n${JSON.stringify({ familyMetadataList: [{ family: 'A', popularity: 12, dateAdded: '2020-01-01', primaryScript: '', category: 'Monospace' }] })}`);
    return new Response('', { status: 404 });
  };
  const c = await loadCatalogue(work, { fetch, now: 1000 });
  assert.deepEqual(c.families[0], { id: 'a', family: 'A', category: 'monospace', subsets: ['latin'], weights: [400], styles: ['normal'], license: 'OFL-1.1', type: 'google', rank: 12, added: '2020-01-01', script: '' });
  await loadCatalogue(work, { fetch, now: 2000 });
  assert.equal(calls, 2);
  assert.equal(await loadCatalogue(tmp(), { fetch: async () => new Response('', { status: 500 }) }), null);
});

test('a specimen file is checked against the catalogue and must be a woff2', async () => {
  const work = tmp();
  const cat = { families: [fam('Quiet Sans')] };
  const ok = async () => new Response(new Uint8Array([119, 79, 70, 50, 1]));
  assert.ok(await specimen(work, cat, { id: 'quiet-sans', subset: 'hebrew', weight: 700 }, { fetch: ok }));
  assert.equal(await specimen(work, cat, { id: 'quiet-sans', subset: 'arabic', weight: 700 }, { fetch: ok }), null);
  assert.equal(await specimen(work, cat, { id: 'no-such', subset: 'latin', weight: 400 }, { fetch: ok }), null);
  assert.equal(await specimen(tmp(), cat, { id: 'quiet-sans', subset: 'latin', weight: 400 }, { fetch: async () => new Response('<html>') }), null);
});
