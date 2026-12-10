import { test, before } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { SKILL_DIR, readJson } from './lib/cli.mjs';
import { findChrome } from './lib/chrome.mjs';
import { measure, score } from './meter.mjs';
import { distinctSizes } from './meter/rules-system.mjs';
import { makeSite } from './fixtures/make-site.mjs';

const skip = !findChrome() && 'no Chrome or Edge on this machine';
const RULES = readJson(path.join(SKILL_DIR, 'assets', 'rules.json'));
const ids = (findings, page) => new Set(findings.filter((f) => f.page === page).map((f) => f.id));
const p = (body) => `<section>${body}</section>`;
// Eight sizes, the way a first try sets a screen: every line its own size.
const eight = [40, 32, 28, 24, 20, 18, 16, 14].map((s, i) => (i ? `<p style="font-size:${s}px">Line at ${s}</p>` : `<h1 style="font-size:${s}px">Line at ${s}</h1>`)).join('');

let m;
before(() => {
  if (skip) return;
  m = measure(makeSite({
    index: p('<h1>Bread baked at five</h1><p>Sourdough from the corner oven.</p>'),
    sizes: p(eight),
    dense: p(eight),
    _review: p(eight),
    weights: p('<h1 style="font-weight:800">Heavy</h1><p style="font-weight:300">Light</p><p style="font-weight:500">Medium</p><p>Regular words.</p>'),
    gaps: p('<h1>Gaps</h1><p style="padding:10px;margin-block:0">Ten pixels of padding.</p><div style="display:flex;gap:18px"><p>A</p><p>B</p></div><p style="padding:12px">On the scale.</p>'),
  }), { widths: [1440] });
});

test('sizes within half a pixel count once', () => {
  assert.deepEqual(distinctSizes([16, 16.4, 17, 24, 24.2]), [16, 17, 24]);
});

test('too many sizes, too many weights and off-scale gaps are caught; a clean page stays clean', { skip }, () => {
  const { fails } = score({ ...m, brief: { modes: { '/dense/': 'operate' } } }, RULES);
  assert.ok(ids(fails, '/sizes/').has('TYPE_SIZES'), JSON.stringify(fails.filter((f) => f.page === '/sizes/')));
  assert.ok(ids(fails, '/weights/').has('TYPE_WEIGHTS'));
  const gaps = fails.filter((f) => f.page === '/gaps/' && f.id === 'OFF_SCALE').map((f) => f.detail);
  assert.ok(gaps.some((d) => /^10px padding/.test(d)), gaps.join(' | '));
  assert.ok(gaps.some((d) => /^18px (row|column)-gap/.test(d)), gaps.join(' | '));
  assert.equal(gaps.some((d) => /^12px/.test(d)), false);
  for (const id of ['TYPE_SIZES', 'TYPE_WEIGHTS', 'OFF_SCALE']) assert.equal(ids(fails, '/').has(id), false, `${id} on the clean page`);
});

test('a dense page may use up to nine sizes, and the review page is not counted', { skip }, () => {
  const { fails } = score({ ...m, brief: { modes: { '/dense/': 'operate' } } }, RULES);
  assert.equal(ids(fails, '/dense/').has('TYPE_SIZES'), false);
  assert.equal(ids(fails, '/_review/').has('TYPE_SIZES'), false);
});

test('a face that claims every character but has no Hebrew glyphs is caught by drawing it', { skip }, () => {
  const css = "@font-face { font-family: 'Whole Latin'; src: url(/assets/whole-latin.woff2) format('woff2'); }\n"
    + "@font-face { font-family: 'Whole Hebrew'; src: url(/assets/whole-hebrew.woff2) format('woff2'); }\n"
    + '.wl { font-family: "Whole Latin", serif; } .wh { font-family: "Whole Hebrew", serif; }\n';
  const out = makeSite({
    latin: p('<h1>Latin</h1><p class="wl">שלום לכולם, זה טקסט בעברית.</p>'),
    hebrew: p('<h1>Hebrew</h1><p class="wh">שלום לכולם, זה טקסט בעברית.</p>'),
  }, { css });
  const fonts = path.join(SKILL_DIR, 'assets', 'picker', 'fonts');
  fs.copyFileSync(path.join(fonts, 'jetbrains-mono-400-normal-latin.woff2'), path.join(out, 'assets', 'whole-latin.woff2'));
  fs.copyFileSync(path.join(fonts, 'heebo-400-normal-hebrew.woff2'), path.join(out, 'assets', 'whole-hebrew.woff2'));
  const { fails } = score(measure(out, { widths: [1440] }), RULES);
  assert.ok(ids(fails, '/latin/').has('FONT_SCRIPT_COVERAGE'), JSON.stringify(fails.filter((f) => f.page === '/latin/')));
  assert.equal(ids(fails, '/hebrew/').has('FONT_SCRIPT_COVERAGE'), false, JSON.stringify(fails.filter((f) => f.page === '/hebrew/')));
});
