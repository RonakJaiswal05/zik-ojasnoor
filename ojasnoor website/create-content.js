/*
 * Creates the Shopify records the theme's templates expect: a page per
 * custom template, the three products, and the Journal blog with its
 * articles.
 *
 * Runs through `shopify store execute`, so it uses the CLI's own stored
 * store auth - no API token file needed. Authorise first with:
 *   .\shopify-auth-chrome.ps1 -OpenIn none -ScopeFile shopify-scopes-content.txt
 *
 *   node create-content.js            # create what's missing
 *   node create-content.js --dry-run  # print the plan only
 *
 * Re-running is safe: existing handles are skipped, not duplicated.
 */
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const STORE = 'ojasnoor-cuqwacv5.myshopify.com';
const DRY = process.argv.includes('--dry-run');
const d = require('./artifact-data.json');

const tmp = path.join(__dirname, '.gql');
if (!fs.existsSync(tmp)) fs.mkdirSync(tmp);

let queryCount = 0;

function gql(doc, { mutation = false } = {}) {
  const file = path.join(tmp, 'q' + (++queryCount) + '.graphql');
  fs.writeFileSync(file, doc);
  const args = ['store', 'execute', '--store', STORE, '--query-file', file, '--json', '--no-input'];
  if (mutation) args.push('--allow-mutations');

  const out = execFileSync('shopify', args, {
    encoding: 'utf8',
    shell: true,
    maxBuffer: 20 * 1024 * 1024,
  });

  // The CLI interleaves progress lines with the JSON payload.
  const start = out.indexOf('{');
  const end = out.lastIndexOf('}');
  if (start === -1) throw new Error('no JSON in response: ' + out.slice(0, 300));

  // Take the last complete JSON object in the stream.
  const chunks = out.slice(start, end + 1).split('\n{').map((c, i) => (i ? '{' + c : c));
  for (let i = chunks.length - 1; i >= 0; i--) {
    try {
      const parsed = JSON.parse(chunks[i]);
      if (parsed && !parsed.type) return parsed;
    } catch { /* keep looking */ }
  }
  throw new Error('unparseable response: ' + out.slice(0, 300));
}

const esc = s => JSON.stringify(String(s == null ? '' : s));

/* ------------------------------- Pages ------------------------------- */
const PAGES = [
  ['story', 'Our Story', 'story'],
  ['ritual', 'The Ritual', 'ritual'],
  ['ingredients', 'Botanicals & Actives', 'ingredients'],
  ['glossary', 'Glossary', 'glossary'],
  ['faq', 'FAQ', 'faq'],
  ['contact', 'Contact', 'contact'],
  ['policies', 'Policies', 'policies'],
  ['journal', 'Journal', 'journal'],
  ['shop', 'Shop by Concern', 'shop'],
];
for (const id of d.ORDER) {
  const p = d.P[id];
  PAGES.push([p.route, p.name, p.route]);
}
for (const a of d.ARTS) {
  PAGES.push(['journal-' + a.id, a.t, 'journal-' + a.id]);
}

function existingPages() {
  const res = gql('query { pages(first: 250) { nodes { id handle templateSuffix } } }');
  return (res.pages && res.pages.nodes) || [];
}

function createPages() {
  console.log('\nPages');
  const have = new Set(existingPages().map(p => p.handle));
  const todo = PAGES.filter(([handle]) => !have.has(handle));

  console.log('  ' + have.size + ' exist, ' + todo.length + ' to create');
  if (DRY || !todo.length) { todo.forEach(p => console.log('    + /pages/' + p[0])); return; }

  // Chunked so a single mutation doesn't blow the query cost limit.
  for (let i = 0; i < todo.length; i += 6) {
    const chunk = todo.slice(i, i + 6);
    const body = chunk.map(([handle, title, suffix], n) =>
      `  c${n}: pageCreate(page: { title: ${esc(title)}, handle: ${esc(handle)}, templateSuffix: ${esc(suffix)}, isPublished: true }) {
    page { handle } userErrors { field message }
  }`).join('\n');

    const res = gql('mutation {\n' + body + '\n}', { mutation: true });
    chunk.forEach(([handle], n) => {
      const r = res['c' + n];
      const err = r && r.userErrors && r.userErrors[0];
      console.log('    ' + (err ? 'FAIL ' + handle + ': ' + err.message : 'created /pages/' + handle));
    });
  }
}

/* ------------------------------ Products ------------------------------ */
function createProducts() {
  console.log('\nProducts');
  const res = gql('query { products(first: 250) { nodes { handle } } }');
  const have = new Set(((res.products && res.products.nodes) || []).map(p => p.handle));
  const todo = d.ORDER.map(id => d.P[id]).filter(p => !have.has(p.route));

  console.log('  ' + have.size + ' exist, ' + todo.length + ' to create');
  if (DRY || !todo.length) { todo.forEach(p => console.log('    + ' + p.name)); return; }

  const body = todo.map((p, n) =>
    `  c${n}: productCreate(product: {
    title: ${esc(p.name)},
    handle: ${esc(p.route)},
    descriptionHtml: ${esc('<p>' + (p.desc || p.promise) + '</p>')},
    productType: ${esc(p.type)},
    vendor: "OjasNoor",
    tags: ${esc((p.concerns || []).join(', '))},
    status: ACTIVE
  }) { product { handle } userErrors { field message } }`).join('\n');

  const out = gql('mutation {\n' + body + '\n}', { mutation: true });
  todo.forEach((p, n) => {
    const r = out['c' + n];
    const err = r && r.userErrors && r.userErrors[0];
    console.log('    ' + (err ? 'FAIL ' + p.name + ': ' + err.message : 'created ' + p.name));
  });
}

/* ------------------------------- Journal ------------------------------- */
function createBlog() {
  console.log('\nJournal blog');
  const res = gql('query { blogs(first: 50) { nodes { id handle } } }');
  const blogs = (res.blogs && res.blogs.nodes) || [];
  let blog = blogs.find(b => b.handle === 'journal');

  if (!blog) {
    if (DRY) { console.log('  + blog "Journal"'); return null; }
    const out = gql('mutation { blogCreate(blog: { title: "Journal", handle: "journal" }) { blog { id handle } userErrors { field message } } }', { mutation: true });
    const err = out.blogCreate && out.blogCreate.userErrors && out.blogCreate.userErrors[0];
    if (err) { console.log('  FAIL: ' + err.message); return null; }
    blog = out.blogCreate.blog;
    console.log('  created blog "Journal"');
  } else {
    console.log('  blog exists');
  }
  if (!blog) return null;

  const existing = gql(`query { blog(id: ${esc(blog.id)}) { articles(first: 100) { nodes { handle } } } }`);
  const have = new Set((((existing.blog || {}).articles || {}).nodes || []).map(a => a.handle));
  const todo = d.ARTS.filter(a => !have.has(a.id));

  console.log('  ' + have.size + ' articles exist, ' + todo.length + ' to create');
  if (DRY || !todo.length) { todo.forEach(a => console.log('    + ' + a.t)); return blog; }

  for (let i = 0; i < todo.length; i += 3) {
    const chunk = todo.slice(i, i + 3);
    const body = chunk.map((a, n) =>
      `  c${n}: articleCreate(article: {
    blogId: ${esc(blog.id)},
    title: ${esc(a.t)},
    handle: ${esc(a.id)},
    body: ${esc(a.body)},
    summary: ${esc('<p>' + a.dek + '</p>')},
    tags: ${esc(a.cat)},
    isPublished: true,
    author: { name: "OjasNoor" }
  }) { article { handle } userErrors { field message } }`).join('\n');

    const out = gql('mutation {\n' + body + '\n}', { mutation: true });
    chunk.forEach((a, n) => {
      const r = out['c' + n];
      const err = r && r.userErrors && r.userErrors[0];
      console.log('    ' + (err ? 'FAIL ' + a.t + ': ' + err.message : 'created ' + a.t));
    });
  }
  return blog;
}

(function () {
  console.log(DRY ? 'DRY RUN' : 'Writing to ' + STORE);
  try {
    createPages();
    createProducts();
    createBlog();
    console.log('\nDone.');
  } catch (e) {
    console.error('\nFailed: ' + e.message);
    process.exit(1);
  }
})();
