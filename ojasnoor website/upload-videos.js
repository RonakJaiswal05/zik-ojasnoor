/*
 * Uploads videos to Shopify Content > Files and prints the reference a theme
 * `video` setting takes (shopify://files/videos/<filename>).
 *
 * Same three steps as upload-files.js, with the VIDEO resource:
 *   1. stagedUploadsCreate (resource VIDEO, needs the byte size)
 *   2. POST the bytes to the signed target
 *   3. fileCreate (contentType VIDEO), then wait until Shopify has
 *      transcoded it and the file is READY
 *
 *   node upload-videos.js "<source.mp4>=<name-on-shopify.mp4>" [...]
 */
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const STORE = 'ojasnoor-cuqwacv5.myshopify.com';
// The project path contains spaces, and the CLI is invoked through a shell,
// so query files live under the system temp folder instead.
const tmp = path.join(require('os').tmpdir(), 'ojasnoor-gql');
if (!fs.existsSync(tmp)) fs.mkdirSync(tmp);

let n = 0;
function gql(doc, { mutation = false } = {}) {
  const file = path.join(tmp, 'v' + (++n) + '.graphql');
  fs.writeFileSync(file, doc);
  const args = ['store', 'execute', '--store', STORE, '--query-file', '"' + file + '"', '--json', '--no-input'];
  if (mutation) args.push('--allow-mutations');
  const out = execFileSync('shopify', args, { encoding: 'utf8', shell: true, maxBuffer: 20 * 1024 * 1024 });
  const start = out.indexOf('{');
  if (start === -1) throw new Error('no JSON: ' + out.slice(0, 300));
  const chunks = out.slice(start, out.lastIndexOf('}') + 1).split('\n{').map((c, i) => (i ? '{' + c : c));
  for (let i = chunks.length - 1; i >= 0; i--) {
    try { const p = JSON.parse(chunks[i]); if (p && !p.type) return p.data || p; } catch { /* keep looking */ }
  }
  throw new Error('unparseable: ' + out.slice(0, 300));
}
const esc = s => JSON.stringify(String(s));

async function uploadOne(src, name) {
  const bytes = fs.readFileSync(src);
  const staged = gql(`mutation {
    stagedUploadsCreate(input: [{
      filename: ${esc(name)}, mimeType: "video/mp4", resource: VIDEO,
      fileSize: ${esc(bytes.length)}, httpMethod: POST
    }]) {
      stagedTargets { url resourceUrl parameters { name value } }
      userErrors { field message }
    }
  }`, { mutation: true });
  const err = staged.stagedUploadsCreate.userErrors[0];
  if (err) throw new Error('staging failed: ' + err.message);
  const t = staged.stagedUploadsCreate.stagedTargets[0];

  const form = new FormData();
  for (const p of t.parameters) form.append(p.name, p.value);
  form.append('file', new Blob([bytes], { type: 'video/mp4' }), name);
  const res = await fetch(t.url, { method: 'POST', body: form });
  if (!res.ok) throw new Error('upload failed: HTTP ' + res.status + ' ' + (await res.text()).slice(0, 300));

  const created = gql(`mutation {
    fileCreate(files: [{ originalSource: ${esc(t.resourceUrl)}, contentType: VIDEO, alt: ${esc(name.replace(/\.mp4$/, ''))} }]) {
      files { id fileStatus }
      userErrors { field message }
    }
  }`, { mutation: true });
  const cErr = created.fileCreate.userErrors[0];
  if (cErr) throw new Error('fileCreate failed: ' + cErr.message);
  return created.fileCreate.files[0].id;
}

(async () => {
  const jobs = process.argv.slice(2).map(a => { const [src, name] = a.split('='); return { src, name }; });
  const results = [];
  for (const j of jobs) {
    process.stdout.write('uploading ' + path.basename(j.src) + ' (' + (fs.statSync(j.src).size / 1e6).toFixed(1) + ' MB) as ' + j.name + ' ... ');
    const id = await uploadOne(j.src, j.name);
    console.log('ok ' + id);
    results.push({ ...j, id });
  }

  console.log('\nwaiting for Shopify to process...');
  for (let attempt = 0; attempt < 60; attempt++) {
    await new Promise(r => setTimeout(r, 10000));
    let done = 0;
    for (const r of results) {
      if (r.status === 'READY') { done++; continue; }
      const q = gql(`query { node(id: ${esc(r.id)}) { ... on Video { fileStatus filename
        fileErrors { message } sources { url height format } } } }`);
      const v = q.node || {};
      r.status = v.fileStatus; r.filename = v.filename;
      r.sources = (v.sources || []).map(s => s.height + 'p ' + s.format);
      if (v.fileErrors && v.fileErrors.length) r.errors = v.fileErrors.map(e => e.message);
      if (r.status === 'READY' || r.status === 'FAILED') done++;
    }
    console.log('  ' + results.map(r => r.name + ': ' + r.status).join(' | '));
    if (done === results.length) break;
  }
  for (const r of results) {
    console.log('\n' + r.name + '\n  status: ' + r.status + '\n  setting: shopify://files/videos/' + r.filename +
      '\n  renditions: ' + (r.sources || []).join(', ') + (r.errors ? '\n  errors: ' + r.errors.join('; ') : ''));
  }
  fs.writeFileSync(path.join(__dirname, 'manifest-videos.json'), JSON.stringify(results, null, 2) + '\n');
})().catch(e => { console.error('\nFAILED: ' + e.message); process.exit(1); });
