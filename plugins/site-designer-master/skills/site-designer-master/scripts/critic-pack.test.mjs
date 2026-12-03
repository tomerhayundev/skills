import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { SKILL_DIR } from './lib/cli.mjs';
import { findChrome } from './lib/chrome.mjs';
import { pngSize } from './lib/png.mjs';
import { buildSite } from './build.mjs';
import { criticPack } from './critic-pack.mjs';

const skip = !findChrome() && 'no Chrome or Edge on this machine';
const tmp = () => fs.mkdtempSync(path.join(os.tmpdir(), 'sdm-'));

test('the pack holds the first screens, every page in full at two widths, and the prompt', { skip }, () => {
  const site = tmp();
  buildSite(path.join(SKILL_DIR, 'scripts', 'fixtures', 'site-src'), site);
  const out = tmp();
  const brief = { business: 'a small room builder', primaryAction: 'Book a visit', arrivals: ['a neighbour on a phone'] };
  const res = criticPack(site, { brief, meterReport: '0 failures, 1 warnings', out });
  for (const f of ['first-375.png', 'first-1440.png', 'page-home-375.png', 'page-home-1440.png', 'page-about-375.png', 'page-contact-1440.png', 'index.md']) assert.ok(res.files.includes(f) && fs.existsSync(path.join(out, f)), f);
  assert.equal(res.files.some((f) => /404|_review/.test(f)), false);
  assert.deepEqual(pngSize(fs.readFileSync(path.join(out, 'first-375.png'))).width, 375);
  const tall = pngSize(fs.readFileSync(path.join(out, 'page-home-375.png')));
  assert.ok(tall.height > 900, `full page is ${tall.height}px tall`);
  const md = fs.readFileSync(path.join(out, 'index.md'), 'utf8');
  for (const s of ['5-second', 'Book a visit', 'caps at 6', 'caps at 5', 'creativity at 7', 'at most 5 fixes', '0 failures, 1 warnings']) assert.ok(md.includes(s), s);
});

test('review 8: a full-screen hero stays one screen tall in the full-page picture', { skip }, async () => {
  const { fullPageShot } = await import('./critic-pack.mjs');
  const { decodePng } = await import('./lib/png.mjs');
  const dir = tmp();
  const f = path.join(dir, 'p.html');
  fs.writeFileSync(f, '<!doctype html><style>body{margin:0}.h{block-size:100vh;background:#ff0000}.g{block-size:1000px;background:#00ff00}</style><div class="h"></div><div class="g"></div>');
  const out = path.join(dir, 'full.png');
  fullPageShot(f, out, { width: 1024, viewport: 900 });
  const img = decodePng(fs.readFileSync(out));
  assert.equal(img.height, 1900);
  const px = (y) => [...img.data.subarray((y * img.width + 10) * 4, (y * img.width + 10) * 4 + 3)];
  assert.deepEqual(px(850), [255, 0, 0]);
  assert.deepEqual(px(950), [0, 255, 0]);
  assert.deepEqual(px(1890), [0, 255, 0]);
});

test('the critic names the feeling of the first screens before reading the brief\'s, and a mismatch fails the test', async () => {
  const { criticIndex } = await import('./critic-pack.mjs');
  const md = criticIndex({ brief: { primaryAction: 'Book a visit', firstFeeling: { word: 'calm', shows: 'one photo, one line' } }, meterReport: '', files: ['first-375.png'] });
  assert.match(md, /write the one word for the\s+feeling they give/i);
  assert.match(md, /the brief's\s+first feeling is not what you wrote, the test fails/i);
  assert.match(md, /- \*\*firstFeeling\*\*: calm \(one photo, one line\)/);
  assert.match(md, /the end of each journey/i);
});

test('the critic is told to judge pages against the system page when the pack has it', async () => {
  const { criticIndex } = await import('./critic-pack.mjs');
  const md = criticIndex({ brief: {}, meterReport: '', files: ['system-1440.png', 'first-375.png'] });
  assert.match(md, /system-1440\.png/);
  assert.match(md, /drifts from the system/i);
});

test('phone references: the user picks first, then marked yardsticks (one light, one dark), then a plain family', async () => {
  const { phoneRefs } = await import('./critic-pack.mjs');
  const lib = tmp();
  fs.mkdirSync(path.join(lib, 'pack', 'sites'), { recursive: true });
  const site = (id, family, colour, extra = {}, phone = true) => {
    for (const f of [`${id}.webp`, ...(phone ? [`${id}-phone.webp`] : [])]) fs.writeFileSync(path.join(lib, 'pack', 'sites', f), 'x');
    return { id, shelf: 'sites', url: 'https://example.org/', description: 'd', bestUse: [], tags: { family, type: 'sans', colour, density: 3 }, added: '2026-12-03', preview: `sites/${id}.webp`, ...(phone ? { phone: `sites/${id}-phone.webp` } : {}), ...extra };
  };
  const all = [site('poster', 'type-poster', 'dark'), site('dark-1', 'other', 'dark', { phoneYardstick: true }), site('dark-2', 'other', 'dark', { phoneYardstick: true }), site('light-1', 'other', 'light', { phoneYardstick: true }), site('picked', 'giant-wordmark', 'light'), site('plain', 'split-text-media', 'light'), site('nophone', 'split-text-media', 'light', {}, false)];
  const write = (entries) => fs.writeFileSync(path.join(lib, 'sites.json'), JSON.stringify({ shelf: 'sites', entries }));
  write(all);
  const work = tmp();
  fs.mkdirSync(path.join(work, 'own'));
  fs.writeFileSync(path.join(work, 'own', 'p.webp'), 'x');
  fs.writeFileSync(path.join(work, 'own', 'own.json'), JSON.stringify([{ id: 'own-1', own: 'link', phone: '../../escape/p.webp' }]));
  const name = (f) => path.basename(f);
  assert.deepEqual(phoneRefs({ taste: { picks: [{ id: 'own-1' }, { id: 'picked' }, { id: 'nophone' }] }, work, libraryDir: lib }).map(name), ['p.webp', 'picked-phone.webp']);
  assert.ok(phoneRefs({ taste: { picks: [{ id: 'own-1' }] }, work, libraryDir: lib })[0].startsWith(path.join(work, 'own')), 'an own picture stays inside own/');
  assert.deepEqual(phoneRefs({ taste: { picks: [{ id: 'nophone' }] }, libraryDir: lib }).map(name), ['light-1-phone.webp', 'dark-1-phone.webp']);
  write(all.filter((e) => !e.phoneYardstick));
  assert.deepEqual(phoneRefs({ libraryDir: lib }).map(name), ['plain-phone.webp'], 'never a poster or a wordmark as a fallback');
});

test('the pack sets our phone screen beside real ones at one pixel per CSS pixel', { skip }, async () => {
  const { decodePng } = await import('./lib/png.mjs');
  const { phoneRefs } = await import('./critic-pack.mjs');
  const site = tmp();
  buildSite(path.join(SKILL_DIR, 'scripts', 'fixtures', 'site-src'), site);
  const refs = phoneRefs({});
  if (refs.length < 2) return; // the picture pack is not on this machine
  const out = tmp();
  const res = criticPack(site, { brief: {}, out, refs });
  assert.ok(res.files.includes('phone-compare.png'));
  const img = decodePng(fs.readFileSync(path.join(out, 'phone-compare.png')));
  assert.equal(img.width, 32 + 375 + 2 * (32 + 390));
  assert.equal(img.height, 32 + 24 + 844);
  const md = fs.readFileSync(path.join(out, 'index.md'), 'utf8');
  assert.match(md, /phone-compare\.png/);
  assert.match(md, /never shrinks it to fit/);
  assert.match(md, /each section runs in one direction/);
});
