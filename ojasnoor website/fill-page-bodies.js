/*
 * Shopify search indexes a page's body, not the theme sections that render
 * it. All of this site's page content lives in section settings, so pages
 * were only findable by title.
 *
 * This walks each page's JSON template, collects the text it actually
 * renders, and writes that into the page body. The body is not output by
 * the custom templates, so nothing changes visually - it exists so search
 * can see the same words a visitor sees.
 *
 *   node fill-page-bodies.js            # write
 *   node fill-page-bodies.js --dry-run  # print what would be written
 */
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const STORE = 'ojasnoor-cuqwacv5.myshopify.com';
const DRY = process.argv.includes('--dry-run');
const TDIR = path.join(__dirname, 'ojasnoor-theme', 'templates');
const tmp = path.join(__dirname, '.gql');
if (!fs.existsSync(tmp)) fs.mkdirSync(tmp);

let n = 0;
function gql(doc, { mutation = false } = {}) {
  const file = path.join(tmp, 'b' + (++n) + '.graphql');
  fs.writeFileSync(file, doc);
  const args = ['store', 'execute', '--store', STORE, '--query-file', file, '--json', '--no-input'];
  if (mutation) args.push('--allow-mutations');
  const out = execFileSync('shopify', args, { encoding: 'utf8', shell: true, maxBuffer: 20 * 1024 * 1024 });
  const start = out.indexOf('{');
  if (start === -1) throw new Error('no JSON: ' + out.slice(0, 200));
  const chunks = out.slice(start, out.lastIndexOf('}') + 1).split('\n{').map((c, i) => (i ? '{' + c : c));
  for (let i = chunks.length - 1; i >= 0; i--) {
    try { const p = JSON.parse(chunks[i]); if (p && !p.type) return p; } catch { /* keep looking */ }
  }
  throw new Error('unparseable: ' + out.slice(0, 200));
}
const esc = s => JSON.stringify(String(s));

/* Setting keys that carry prose. Anything else (urls, colours, asset
   filenames, booleans) is skipped. */
const TEXT_KEYS = new Set([
  'eyebrow', 'heading', 'intro', 'lead', 'text', 'body', 'note', 'quote',
  'name', 'latin', 'benefit', 'title', 'subtitle', 'promise', 'panel_heading',
  'question', 'answer', 'term', 'definition', 'cell_1', 'cell_2', 'cell_3',
  'source', 'steps', 'stat_text', 'role', 'headline', 'description',
  'synergy_heading', 'free_from', 'rule_line', 'excerpt', 'bundle_text',
  'bundle_heading', 'nl_text', 'nl_heading', 'text_1', 'text_2',
  'title_1', 'title_2', 'placeholder_label',
]);

const SKIP_VALUES = /^(#|\/|https?:|ojas-|favicon|bg-|h[123]$|true$|false$)/i;

function collect(obj, out) {
  if (!obj || typeof obj !== 'object') return;
  for (const [k, v] of Object.entries(obj)) {
    if (typeof v === 'string') {
      if (!TEXT_KEYS.has(k)) continue;
      const t = v.trim();
      if (t.length < 3 || SKIP_VALUES.test(t)) continue;
      out.push(t);
    } else {
      collect(v, out);
    }
  }
}

function bodyFor(templateFile) {
  const j = JSON.parse(fs.readFileSync(path.join(TDIR, templateFile), 'utf8')
    .replace(/^\s*\/\*[\s\S]*?\*\//, ''));
  const parts = [];
  for (const id of j.order || Object.keys(j.sections || {})) {
    const sec = j.sections[id];
    if (!sec) continue;
    collect(sec.settings, parts);
    for (const bid of sec.block_order || Object.keys(sec.blocks || {})) {
      const b = (sec.blocks || {})[bid];
      if (b) collect(b.settings, parts);
    }
  }

  // De-duplicate while keeping order; headings repeat across sections.
  const seen = new Set();
  const lines = parts.filter(p => { const k = p.toLowerCase(); if (seen.has(k)) return false; seen.add(k); return true; });

  const html = lines
    .map(l => (/^<(p|ul|ol|h[1-6])[ >]/i.test(l) ? l : '<p>' + l.replace(/<[^>]+>/g, '') + '</p>'))
    .join('\n');

  return html.length > 20000 ? html.slice(0, 20000) : html;
}

(function () {
  const res = gql('query { pages(first: 60) { nodes { id handle title templateSuffix body } } }');
  const pages = (res.pages && res.pages.nodes) || [];
  const templates = new Set(fs.readdirSync(TDIR));

  const jobs = [];
  for (const p of pages) {
    const file = 'page.' + (p.templateSuffix || '') + '.json';
    if (!p.templateSuffix || !templates.has(file)) {
      console.log('  skip  ' + p.handle + ' (no matching template)');
      continue;
    }
    let body = bodyFor(file);

    // The policies page renders shop.policies, not template settings, so
    // its searchable text has to come from the policies themselves.
    if (p.templateSuffix === 'policies') {
      // Needs the read_legal_policies scope, which this grant doesn't have.
      // Shopify already serves the policy text at /policies/*, so skip
      // rather than re-run the consent flow for one page.
      try {
        const pol = gql('query { shop { shopPolicies { type title body } } }');
        const list = ((pol && pol.shop && pol.shop.shopPolicies) || [])
          .filter(x => x && x.body && x.body.trim())
          .map(x => '<h2>' + x.title + '</h2>' + x.body);
        if (list.length) body = list.join('');
      } catch (e) {
        console.log('  note  policies: ' + (/read_legal_policies/.test(String(e)) ? 'needs read_legal_policies scope' : 'policy fetch failed') + ' - leaving body as is');
      }
    }

    if (!body) { console.log('  skip  ' + p.handle + ' (no text found)'); continue; }
    jobs.push({ ...p, body });
  }

  console.log('\n' + jobs.length + ' pages to update' + (DRY ? ' (dry run)' : ''));
  for (const j of jobs) {
    const words = j.body.replace(/<[^>]+>/g, ' ').split(/\s+/).filter(Boolean).length;
    console.log('  ' + j.handle.padEnd(46) + String(words).padStart(5) + ' words');
  }
  if (DRY) return;

  for (let i = 0; i < jobs.length; i += 4) {
    const chunk = jobs.slice(i, i + 4);
    const doc = 'mutation {\n' + chunk.map((j, k) =>
      `  u${k}: pageUpdate(id: ${esc(j.id)}, page: { body: ${esc(j.body)} }) {
    page { handle } userErrors { field message }
  }`).join('\n') + '\n}';
    const out = gql(doc, { mutation: true });
    chunk.forEach((j, k) => {
      const r = out['u' + k];
      const err = r && r.userErrors && r.userErrors[0];
      console.log('    ' + (err ? 'FAIL ' + j.handle + ': ' + err.message : 'updated ' + j.handle));
    });
  }
  console.log('\nDone.');
})();
