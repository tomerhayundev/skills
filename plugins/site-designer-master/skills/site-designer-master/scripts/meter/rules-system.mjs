// System rules: the type scale and the spacing scale as the page really renders them, counted the way a designer
// counts a screen (sizes, weights, gaps). The limits come from references/visual-system.md and assets/rules.json.
// The development pages /_review/ and /_system/ show every component at once on purpose: their sizes and weights
// are not counted, but their gaps are (some states are only drawn there).

const DENSE = new Set(['operate', 'read']);

// Sizes within half a pixel are one size (fluid type rounds differently at each width).
export function distinctSizes(sizes) {
  const out = [];
  for (const s of [...sizes].sort((a, b) => a - b)) if (!out.length || s - out[out.length - 1] > 0.5) out.push(s);
  return out;
}

export function systemRules(f, { pass, t, brief, page }) {
  if (pass !== 'main') return [];
  const out = [];
  const add = (id, detail, selector) => out.push({ id, detail, selector });
  const text = /^\/_/.test(page || '') ? [] : f.text || [];

  const dense = DENSE.has(brief?.modes?.[page]);
  const max = dense ? t.TYPE_SIZES_MAX_DENSE : t.TYPE_SIZES_MAX;
  const sizes = distinctSizes(text.map((x) => Math.round(x.size * 10) / 10));
  if (sizes.length > max) add('TYPE_SIZES', `${sizes.length} font sizes on the page (${sizes.map((s) => `${s}px`).join(', ')}); at most ${max} for a ${dense ? 'dense' : 'persuade or experience'} page`);

  const byFamily = new Map();
  for (const x of text) (byFamily.get(x.family) || byFamily.set(x.family, new Set()).get(x.family)).add(x.weight);
  for (const [family, weights] of byFamily) {
    if (weights.size > t.TYPE_WEIGHTS_MAX) add('TYPE_WEIGHTS', `${family} in ${weights.size} weights (${[...weights].sort((a, b) => a - b).join(', ')}); at most ${t.TYPE_WEIGHTS_MAX}`);
  }

  // One finding per value, naming where it first shows and how often, so a single stray em padding reads as one line.
  const off = new Map();
  for (const o of f.extra?.offScale || []) {
    const e = off.get(o.value) || { ...o, count: 0 };
    e.count++;
    off.set(o.value, e);
  }
  for (const e of off.values()) add('OFF_SCALE', `${e.value}px ${e.prop.replace(/[A-Z]/g, (c) => `-${c.toLowerCase()}`)} is off the ${t.SPACE_BASE_PX}px scale${e.count > 1 ? ` (${e.count} places)` : ''}`, e.sel);
  return out;
}
