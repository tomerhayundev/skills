#!/usr/bin/env node
// Stores the site's font families inside its source folder, so the built site runs offline and never calls a font
// service at view time.
//   node fonts.mjs <src>
// Reads the families from <src>/tokens.json (type.families) and the language from <src>/site.json. Writes
// <src>/assets/fonts/*.woff2, <src>/assets/fonts/LICENCES.md and <src>/fonts.css. Exits 1 when a family lacks a script
// the site needs (a Hebrew site with a Latin-only face), when it is not under an open licence, or when the brand's
// own files come without a statement of their licence.
//
// Two sources:
//   open   (default) any family in the open font catalogue (fontsource.org: the Google library plus open faces
//          published elsewhere), each with its licence; only open licences are taken.
//   brand  the brand's own files, bought or made for it: { name, role, source: "brand", licence: "<who sold it and
//          that the licence covers the web>", files: [{ file: "<path in src>", weight: 700, style: "normal" }] }
// This script holds no list of families: they come from the brand and the user's picks.
import fs from 'node:fs';
import path from 'node:path';
import { parseArgs, isMain, readJson } from './lib/cli.mjs';

export const API = 'https://api.fontsource.org/v1/fonts';
const SUBSETS = { latin: ['latin', 'latin-ext'], hebrew: ['hebrew'], arabic: ['arabic'], cyrillic: ['cyrillic', 'cyrillic-ext'], greek: ['greek', 'greek-ext'] };
const LANG_SCRIPTS = { he: ['hebrew', 'latin'], ar: ['arabic', 'latin'], ru: ['cyrillic', 'latin'], uk: ['cyrillic', 'latin'], el: ['greek', 'latin'] };
// Licences that allow a font to be embedded in any site, commercial included.
export const OPEN_LICENCES = /^(OFL-1\.1|Apache-2\.0|UFL-1\.0|CC0-1\.0|MIT|Unlicense)\b/i;

export const scriptsForLang = (lang) => LANG_SCRIPTS[String(lang || '').slice(0, 2)] || ['latin'];
export const familyId = (name) => name.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
export const familyUrl = (name) => `${API}/${familyId(name)}`;
// A face published as one file for every script carries the subset 'full': it counts for every script, and the
// meter's rendering check decides whether the glyphs are really there.
export const coversScript = (subsets, script) => subsets.includes('full') || (SUBSETS[script] || [script]).some((s) => subsets.includes(s));

const face = ({ family, weight, style, rel, range }) => `@font-face {\n  font-family: '${family}';\n  font-style: ${style};\n  font-weight: ${weight};\n  font-display: swap;\n  src: url(${rel}) format('woff2');${range ? `\n  unicode-range: ${range};` : ''}\n}`;

async function openFamily(fam, outDir, fetchImpl, out) {
  const res = await fetchImpl(familyUrl(fam.name)).catch(() => null);
  const meta = res && res.ok ? await res.json().catch(() => null) : null;
  const scripts = fam.scripts?.length ? fam.scripts : ['latin'];
  if (!meta?.variants) { for (const s of scripts) out.missing.push({ family: fam.name, script: s }); return; }
  if (!OPEN_LICENCES.test(meta.license || '')) { out.refused.push({ family: fam.name, reason: `licence ${meta.license || 'unknown'} is not an open licence` }); return; }
  for (const s of scripts) if (!coversScript(meta.subsets || [], s)) out.missing.push({ family: fam.name, script: s });
  const keep = new Set([...scripts.flatMap((s) => SUBSETS[s] || [s]), 'full']);
  const weights = [...new Set((fam.weights || [400, 700]).map(Number))].sort((a, b) => a - b);
  for (const w of weights) {
    const styles = meta.variants[w];
    if (!styles) { out.refused.push({ family: fam.name, reason: `no weight ${w} (has ${(meta.weights || []).join(', ')})` }); continue; }
    for (const style of (fam.styles || ['normal']).filter((x) => styles[x])) {
      for (const [subset, v] of Object.entries(styles[style]).filter(([k]) => keep.has(k))) {
        const rel = `assets/fonts/${familyId(fam.name)}-${w}-${style}-${subset}.woff2`;
        const bin = v.url?.woff2 ? await fetchImpl(v.url.woff2).catch(() => null) : null;
        if (!bin || !bin.ok) { out.missing.push({ family: fam.name, script: subset }); continue; }
        fs.mkdirSync(path.join(outDir, 'assets', 'fonts'), { recursive: true });
        fs.writeFileSync(path.join(outDir, rel), Buffer.from(await bin.arrayBuffer()));
        out.files.push(rel);
        out.blocks.push(face({ family: meta.family, weight: w, style, rel, range: subset === 'full' ? '' : meta.unicodeRange?.[subset] }));
      }
    }
  }
  out.licences.push(`- ${meta.family}: ${meta.license}, from ${meta.source || 'fontsource.org'} (catalogue ${meta.type}, version ${meta.version || '?'})`);
}

function brandFamily(fam, srcDir, outDir, out) {
  if (!String(fam.licence || '').trim()) { out.refused.push({ family: fam.name, reason: 'the brand files come with no licence statement: ask who sold them and whether the licence covers the web' }); return; }
  for (const f of fam.files || []) {
    const from = path.resolve(srcDir, f.file);
    if (!from.startsWith(path.resolve(srcDir) + path.sep) || !fs.existsSync(from)) { out.refused.push({ family: fam.name, reason: `${f.file} is not a file inside the source folder` }); continue; }
    const head = fs.readFileSync(from).subarray(0, 4).toString('latin1');
    if (head !== 'wOF2') { out.refused.push({ family: fam.name, reason: `${f.file} is not a woff2 file` }); continue; }
    const style = f.style || 'normal';
    const rel = `assets/fonts/${familyId(fam.name)}-${f.weight || 400}-${style}.woff2`;
    fs.mkdirSync(path.join(outDir, 'assets', 'fonts'), { recursive: true });
    if (path.resolve(outDir, rel) !== from) fs.copyFileSync(from, path.join(outDir, rel));
    out.files.push(rel);
    out.blocks.push(face({ family: fam.name, weight: f.weight || 400, style, rel }));
  }
  out.licences.push(`- ${fam.name}: the brand's own files. ${fam.licence.trim()}`);
}

export async function fetchFamilies(families, outDir, { fetch: fetchImpl = globalThis.fetch, srcDir = outDir } = {}) {
  const out = { files: [], blocks: [], missing: [], refused: [], licences: [] };
  for (const fam of families) {
    if (fam.source === 'brand') brandFamily(fam, srcDir, outDir, out);
    else await openFamily(fam, outDir, fetchImpl, out);
  }
  const css = out.blocks.length ? `${out.blocks.join('\n')}\n` : '';
  fs.mkdirSync(outDir, { recursive: true });
  fs.writeFileSync(path.join(outDir, 'fonts.css'), css);
  if (out.licences.length) {
    fs.mkdirSync(path.join(outDir, 'assets', 'fonts'), { recursive: true });
    fs.writeFileSync(path.join(outDir, 'assets', 'fonts', 'LICENCES.md'), `# Font licences\n\n${out.licences.join('\n')}\n`);
  }
  return { css, files: out.files, missing: out.missing, refused: out.refused };
}

if (isMain(import.meta.url)) {
  const args = parseArgs(process.argv.slice(2));
  const src = args._[0];
  if (!src) {
    console.error('usage: node fonts.mjs <src>');
    process.exit(2);
  }
  const site = readJson(path.join(src, 'site.json'));
  const tokens = readJson(path.join(src, 'tokens.json'));
  const need = scriptsForLang(site.lang);
  const families = (tokens.type?.families || []).map((f) => ({ ...f, weights: f.weights || [400, 700], scripts: [...new Set([...need, ...(f.scripts || [])])] }));
  const res = await fetchFamilies(families, src, { srcDir: src });
  for (const m of res.missing) console.log(`fail: ${m.family} has no ${m.script} glyphs`);
  for (const r of res.refused) console.log(`fail: ${r.family}: ${r.reason}`);
  console.log(`stored ${res.files.length} font files in ${path.join(src, 'assets', 'fonts')}, licences in assets/fonts/LICENCES.md`);
  process.exit(res.missing.length || res.refused.length ? 1 : 0);
}
