// The fonts the picker shows: every open-licence family in the open font catalogue that covers the site's scripts,
// minus the overused ones. "Overused" is both the dated list in assets/slop-catalogue.json and a measure: the most
// used families of the Google library (its own popularity rank) set so many sites that they read as the default.
// No family is named here; the catalogue and the measure decide, so the choice keeps up as fonts come and go.
import fs from 'node:fs';
import path from 'node:path';
import { SKILL_DIR, readJson } from './lib/cli.mjs';
import { OPEN_LICENCES, scriptsForLang, coversScript } from './fonts.mjs';

export const LIST_URL = 'https://api.fontsource.org/v1/fonts';
export const RANK_URL = 'https://fonts.google.com/metadata/fonts';
export const FILE_URL = (id, subset, weight) => `https://cdn.jsdelivr.net/fontsource/fonts/${id}@latest/${subset}-${weight}-normal.woff2`;
const DAY = 24 * 60 * 60 * 1000;
const CAT = () => readJson(path.join(SKILL_DIR, 'assets', 'slop-catalogue.json')).overusedFonts;

// The catalogue and the popularity ranks, fetched once and kept in the work folder for a week.
export async function loadCatalogue(work, { fetch: fetchImpl = globalThis.fetch, now = Date.now() } = {}) {
  const file = path.join(work, '.font-catalogue.json');
  try {
    const c = readJson(file);
    if (now - c.at < 7 * DAY && c.families?.length) return c;
  } catch { /* none yet */ }
  const list = await fetchImpl(LIST_URL).then((r) => (r.ok ? r.json() : null)).catch(() => null);
  if (!Array.isArray(list)) return null;
  const raw = await fetchImpl(RANK_URL).then((r) => (r.ok ? r.text() : '')).catch(() => '');
  let meta = {};
  try { meta = Object.fromEntries(JSON.parse(raw.slice(raw.indexOf('{'))).familyMetadataList.map((f) => [f.family, f])); } catch { /* ranks and dates are a help, not a need */ }
  // The Google library's own category is the finer one (it files coding faces as monospace); the catalogue's otherwise.
  const kind = (c) => ({ 'Sans Serif': 'sans-serif', Serif: 'serif', Display: 'display', Handwriting: 'handwriting', Monospace: 'monospace' }[c]);
  const families = list.map((f) => ({ id: f.id, family: f.family, category: kind(meta[f.family]?.category) || f.category, subsets: f.subsets || [], weights: f.weights || [], styles: f.styles || [], license: f.license || '', type: f.type,
    rank: meta[f.family]?.popularity ?? null, added: meta[f.family]?.dateAdded || null, script: meta[f.family]?.primaryScript || '' }));
  const c = { at: now, families };
  fs.mkdirSync(work, { recursive: true });
  fs.writeFileSync(file, JSON.stringify(c));
  return c;
}

const BODY_CATEGORIES = new Set(['serif', 'sans-serif', 'monospace']);
// The catalogue's own code for the scripts a site needs; a face made for another script (its main script) is left out.
const SCRIPT_CODE = { hebrew: 'Hebr', arabic: 'Arab', cyrillic: 'Cyrl', greek: 'Grek', latin: '' };

// role 'heading': any open family covering the scripts with a weight to set a heading in (a one-weight display face is
// fine). role 'body': a text face (serif, sans or mono) with a regular and a bold. Brand fonts are never filtered.
export function candidates(catalogue, { lang = 'en', role = 'heading', category = '', q = '', brandFonts = [] } = {}) {
  const over = CAT();
  const listed = new Set(over.list.map((s) => s.toLowerCase()));
  const brand = new Set(brandFonts.map((s) => s.toLowerCase()));
  const scripts = scriptsForLang(lang);
  const needle = String(q || '').trim().toLowerCase();
  const all = catalogue?.families || [];
  const names = new Set(all.map((f) => f.family));
  const byName = new Map(all.map((f) => [f.family, f]));
  // A sibling released with its base family (an optical size, a width, an inline cut) is folded into the base card.
  const sibling = (f) => { const base = byName.get(f.family.split(' ').slice(0, -1).join(' ')); return !!base && base.added === f.added; };
  const codes = new Set(scripts.map((s) => SCRIPT_CODE[s] ?? s));
  return all.filter((f) => {
    // An effect cut of another family (its name plus a word, one weight, for display): a costume, not a face.
    if (f.weights.length === 1 && f.category === 'display' && names.has(f.family.split(' ').slice(0, -1).join(' '))) return false;
    if (f.family.split(' ').length > 2 && f.weights.length === 1 && f.category === 'display' && names.has(f.family.split(' ')[0])) return false;
    if (f.script && !codes.has(f.script)) return false;
    if (sibling(f)) return false;
    if (!OPEN_LICENCES.test(f.license) || !f.styles.includes('normal')) return false;
    // A one-file face cannot show which scripts it covers before it is drawn; for a non-Latin site it is left out.
    if (!scripts.every((s) => (s === 'latin' ? coversScript(f.subsets, s) : (f.subsets.includes(s))))) return false;
    if (!brand.has(f.family.toLowerCase()) && (listed.has(f.family.toLowerCase()) || (f.rank !== null && f.rank <= over.popularRank))) return false;
    // Code faces set headings only when the user asks for monospace.
    if (f.category === 'monospace' && category !== 'monospace') return false;
    if (role === 'body' && (!BODY_CATEGORIES.has(f.category) || !f.weights.includes(400) || !f.weights.some((w) => w >= 600))) return false;
    if (category && f.category !== category) return false;
    if (needle && !f.family.toLowerCase().includes(needle)) return false;
    return true;
  }).map((f) => ({ ...f, specimen: specimenFile(f, scripts, role) }))
    // Newest first: recent releases carry the current craft, and none of them has had time to become the default.
    // Faces published outside the Google library carry no date and follow (the category filter and search reach them).
    .sort((a, b) => (b.added || '').localeCompare(a.added || '') || a.family.localeCompare(b.family));
}

// The one file a specimen needs: the site's first script at the weight the role would use.
export function specimenFile(f, scripts, role) {
  const subset = f.subsets.includes(scripts[0]) ? scripts[0] : f.subsets.includes('latin') ? 'latin' : f.subsets[0];
  const want = role === 'body' ? 400 : 700;
  const weight = f.weights.reduce((best, w) => (Math.abs(w - want) < Math.abs(best - want) ? w : best), f.weights[0] || 400);
  return { subset, weight };
}

// A specimen file is fetched once into the work folder; the id, subset and weight are checked against the catalogue.
export async function specimen(work, catalogue, { id, subset, weight }, { fetch: fetchImpl = globalThis.fetch } = {}) {
  const f = (catalogue?.families || []).find((x) => x.id === id);
  if (!f || !f.subsets.includes(subset) || !f.weights.includes(Number(weight)) || !OPEN_LICENCES.test(f.license)) return null;
  const dir = path.join(work, '.font-cache');
  const file = path.join(dir, `${id}-${subset}-${Number(weight)}.woff2`);
  if (fs.existsSync(file)) return fs.readFileSync(file);
  const res = await fetchImpl(FILE_URL(id, subset, Number(weight))).catch(() => null);
  if (!res || !res.ok) return null;
  const buf = Buffer.from(await res.arrayBuffer());
  if (buf.subarray(0, 4).toString('latin1') !== 'wOF2') return null;
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(file, buf);
  return buf;
}
