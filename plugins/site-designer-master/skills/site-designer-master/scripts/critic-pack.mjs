#!/usr/bin/env node
// What the fresh-eyes critic looks at, made the same way every round, into one folder:
//   first-375.png, first-1440.png   the first screen at phone and desktop width (the 5-second test)
//   page-<name>-375.png / -1440.png every page in full at both widths
//   phone-compare.png               our phone first screen beside real sites' phone pictures, one pixel per CSS pixel
//   index.md                        the critic's brief (assets/critic-prompt.md), the site brief and the meter report
//   node critic-pack.mjs <site> --brief=brief.json [--taste=taste.json] [--meter=meter.txt] [--out=out/_critic]
// The critic sees only this folder: never the code.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { SKILL_DIR, parseArgs, isMain, readJson, writeText } from './lib/cli.mjs';
import { probeAtWidth, screenshotAtWidth } from './lib/chrome.mjs';
import { decodePng, encodePng } from './lib/png.mjs';
import { loadLibrary, picturePath } from './library.mjs';

const MAX_HEIGHT = 12000;
const LIBRARY = path.join(SKILL_DIR, 'assets', 'library');
// Calm, readable families: a fallback reference shows normal phone type, not a giant wordmark or a poster.
const PLAIN = new Set(['split-text-media', 'centred-statement-media-below', 'left-statement-quiet', 'editorial-masthead']);
const WIDTHS = [375, 1440];

function pages(dir, base = dir) {
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((e) => {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) return e.name.startsWith('_') ? [] : pages(p, base);
    return e.name === 'index.html' ? [path.relative(base, p).replace(/\\/g, '/')] : [];
  });
}
const nameOf = (rel) => (rel === 'index.html' ? 'home' : rel.replace(/\/index\.html$/, '').replace(/[^\w-]+/g, '-'));

function pageHeight(file, width) {
  const probe = file.replace(/\.html$/, `.__h${width}.html`);
  const html = fs.readFileSync(file, 'utf8');
  const tag = `<script>addEventListener('load',function(){setTimeout(function(){__emit({h:document.documentElement.scrollHeight})},300)})</script>`;
  const i = html.lastIndexOf('</body>');
  fs.writeFileSync(probe, i < 0 ? html + tag : html.slice(0, i) + tag + html.slice(i));
  try { return Math.min(MAX_HEIGHT, probeAtWidth(probe, { width, height: 900 }).h); } finally { fs.rmSync(probe, { force: true }); }
}

// The whole page as a visitor scrolls it: one screen at a time, stitched, so units like 100vh keep their
// real size (rendering the page at its full height would stretch a full-screen hero to the whole page).
export function fullPageShot(file, out, { width, viewport = 900 } = {}) {
  const total = pageHeight(file, width);
  const parts = [];
  for (let y = 0; y < total; y += viewport) {
    const sy = Math.max(0, Math.min(y, total - viewport));
    const tmpOut = `${out}.${y}.png`;
    screenshotAtWidth(file, tmpOut, { width, height: Math.min(viewport, total), scrollY: sy });
    const img = decodePng(fs.readFileSync(tmpOut));
    fs.rmSync(tmpOut, { force: true });
    const from = y - sy, rows = Math.min(viewport, total - y);
    parts.push(img.data.subarray(from * img.width * 4, (from + rows) * img.width * 4));
  }
  const data = new Uint8Array(parts.reduce((n, p) => n + p.length, 0));
  let off = 0;
  for (const p of parts) { data.set(p, off); off += p.length; }
  fs.writeFileSync(out, encodePng(width, total, data));
  return out;
}

// Real sites' phone pictures (captured at 390 px, one image pixel per CSS pixel, like first-375.png): the user's
// picks first (library sites and links they brought), then the library's marked yardsticks.
// A squeezed phone screen looks normal alone and tiny beside a real one at the same scale.
export function phoneRefs({ taste = {}, work = null, libraryDir = LIBRARY, max = 2 } = {}) {
  const { entries } = loadLibrary(libraryDir);
  const byId = new Map(entries.map((e) => [e.id, e]));
  let own = [];
  if (work) { try { own = JSON.parse(fs.readFileSync(path.join(work, 'own', 'own.json'), 'utf8')); } catch { own = []; } }
  const out = [];
  const add = (f) => { if (out.length < max && f && !out.includes(f) && fs.existsSync(f) && fs.statSync(f).size > 0) out.push(f); };
  for (const p of taste.picks || []) {
    const o = own.find((e) => e.id === p.id);
    if (o?.phone) add(path.join(work, 'own', path.basename(String(o.phone))));
    const e = byId.get(p.id);
    if (e?.shelf === 'sites' && e.phone) add(picturePath(libraryDir, e.phone));
  }
  const sites = entries.filter((e) => e.shelf === 'sites' && e.phone);
  // Yardsticks: library sites marked by hand because their phone screen shows a plain headline, running text and a
  // button at normal size. One light and one dark, then the rest; then any plain family as a last resort.
  const marks = sites.filter((e) => e.phoneYardstick);
  for (const tone of ['light', 'dark']) { const e = marks.find((m) => m.tags?.colour === tone); if (e) add(picturePath(libraryDir, e.phone)); }
  for (const e of marks) add(picturePath(libraryDir, e.phone));
  for (const e of sites) if (PLAIN.has(e.tags?.family)) add(picturePath(libraryDir, e.phone));
  return out;
}

// One picture: our phone first screen, then each real site's, side by side at their natural pixel size.
export function phoneCompare(ours, refs, out) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'sdm-compare-'));
  try {
    fs.copyFileSync(ours, path.join(dir, 'ours.png'));
    const figs = refs.map((f, i) => {
      const name = `ref-${i}${path.extname(f).toLowerCase()}`;
      fs.copyFileSync(f, path.join(dir, name));
      return `<figure><figcaption>a real site at phone width</figcaption><img src="${name}" width="390" alt=""></figure>`;
    });
    const html = path.join(dir, 'compare.html');
    fs.writeFileSync(html, `<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0;background:#fff}main{display:flex;gap:32px;padding:16px;align-items:flex-start}figure{margin:0}figcaption{block-size:24px;font:600 14px/1 system-ui,sans-serif;color:#111}img{display:block;outline:1px solid #bbb}</style></head><body><main><figure><figcaption>this site, first screen at 375</figcaption><img src="ours.png" width="375" alt=""></figure>${figs.join('')}</main></body></html>`);
    const width = 32 + 375 + refs.length * (32 + 390);
    screenshotAtWidth(html, out, { width, height: 32 + 24 + 844 });
    return out;
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
}

function briefMd(brief) {
  const show = (k, v) => (k === 'firstFeeling' && v?.word ? `${v.word}${v.shows ? ` (${v.shows})` : ''}` : typeof v === 'string' ? v : JSON.stringify(v));
  return Object.entries(brief || {}).map(([k, v]) => `- **${k}**: ${show(k, v)}`).join('\n');
}

// The critic's index.md: its instructions, the brief, the meter's report and the list of screenshots.
export function criticIndex({ brief = {}, meterReport = '', files = [] }) {
  const prompt = fs.readFileSync(path.join(SKILL_DIR, 'assets', 'critic-prompt.md'), 'utf8');
  return `${prompt}\n## The brief\n\n${briefMd(brief)}\n\n## The meter's report\n\n\`\`\`\n${meterReport || '(not run)'}\n\`\`\`\n\n## Screenshots\n\n${files.map((f) => `- ${f}`).join('\n')}\n`;
}

export function criticPack(siteDir, { brief = {}, meterReport = '', out, refs = [] }) {
  fs.mkdirSync(out, { recursive: true });
  const work = fs.mkdtempSync(path.join(os.tmpdir(), 'sdm-critic-'));
  const files = [];
  try {
    fs.cpSync(siteDir, work, { recursive: true });
    const list = pages(work);
    for (const rel of list) {
      const file = path.join(work, rel);
      for (const width of WIDTHS) {
        if (rel === 'index.html') {
          screenshotAtWidth(file, path.join(out, `first-${width}.png`), { width, height: width < 768 ? 812 : 900 });
          files.push(`first-${width}.png`);
        }
        const name = `page-${nameOf(rel)}-${width}.png`;
        fullPageShot(file, path.join(out, name), { width });
        files.push(name);
      }
    }
    if (refs.length && files.includes('first-375.png')) {
      phoneCompare(path.join(out, 'first-375.png'), refs, path.join(out, 'phone-compare.png'));
      files.push('phone-compare.png');
    }
    // The visual system page of a development build: the critic judges every page against it.
    const system = path.join(work, '_system', 'index.html');
    if (fs.existsSync(system)) { fullPageShot(system, path.join(out, 'system-1440.png'), { width: 1440 }); files.push('system-1440.png'); }
  } finally {
    fs.rmSync(work, { recursive: true, force: true });
  }
  writeText(path.join(out, 'index.md'), criticIndex({ brief, meterReport, files }));
  files.push('index.md');
  return { files };
}

if (isMain(import.meta.url)) {
  const args = parseArgs(process.argv.slice(2));
  if (!args._[0] || !args.brief) {
    console.error('usage: node critic-pack.mjs <site> --brief=brief.json [--taste=taste.json] [--meter=meter.txt] [--out=out/_critic]');
    process.exit(2);
  }
  const out = path.resolve(args.out || path.join('out', '_critic'));
  const taste = args.taste ? readJson(args.taste) : {};
  const refs = phoneRefs({ taste, work: args.taste ? path.dirname(path.resolve(args.taste)) : null });
  const res = criticPack(path.resolve(args._[0]), { brief: readJson(args.brief), meterReport: args.meter ? fs.readFileSync(args.meter, 'utf8') : '', out, refs });
  console.log(`wrote ${res.files.length} files into ${out}; give the critic only this folder`);
}
