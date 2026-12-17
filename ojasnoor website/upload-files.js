/*
 * Uploads images to Shopify Content > Files and writes a manifest mapping
 * each source file to its CDN URL.
 *
 * Three steps per file, which is what the Files API requires:
 *   1. stagedUploadsCreate  - ask Shopify for a signed upload target
 *   2. POST the bytes       - straight to that target, no Shopify auth
 *   3. fileCreate           - register the uploaded object as a File
 *
 * GraphQL goes through `shopify store execute`, so it reuses the CLI's
 * stored store auth.
 *
 *   node upload-files.js <dir> [<dir> ...]
 */
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const STORE = 'ojasnoor-cuqwacv5.myshopify.com';
const tmp = path.join(__dirname, '.gql');
if (!fs.existsSync(tmp)) fs.mkdirSync(tmp);

let n = 0;
function gql(doc, { mutation = false } = {}) {
  const file = path.join(tmp, 'u' + (++n) + '.graphql');
  fs.writeFileSync(file, doc);
  const args = ['store', 'execute', '--store', STORE, '--query-file', '"' + file + '"', '--json', '--no-input'];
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

/* A readable alt/name from OJN_BT-01_Shatavari.png -> "Shatavari" */
function pretty(filename) {
  return path.basename(filename, path.extname(filename))
    .replace(/^OJN_[A-Z]{2}-\d+_/, '')
    .replace(/_/g, ' ')
    .replace(/-/g, ' ')
    .trim();
}

async function uploadOne(filePath) {
  const filename = path.basename(filePath);
  const bytes = fs.readFileSync(filePath);

  const staged = gql(`mutation {
    stagedUploadsCreate(input: [{
      filename: ${esc(filename)},
      mimeType: "image/png",
      resource: FILE,
      httpMethod: POST
    }]) {
      stagedTargets { url resourceUrl parameters { name value } }
      userErrors { field message }
    }
  }`, { mutation: true });

  const err = staged.stagedUploadsCreate.userErrors[0];
  if (err) throw new Error('staging failed: ' + err.message);
  const target = staged.stagedUploadsCreate.stagedTargets[0];

  const form = new FormData();
  for (const p of target.parameters) form.append(p.name, p.value);
  form.append('file', new Blob([bytes], { type: 'image/png' }), filename);

  const res = await fetch(target.url, { method: 'POST', body: form });
  if (!res.ok && res.status !== 201 && res.status !== 204) {
    throw new Error('upload failed: HTTP ' + res.status + ' ' + (await res.text()).slice(0, 200));
  }

  const created = gql(`mutation {
    fileCreate(files: [{
      originalSource: ${esc(target.resourceUrl)},
      contentType: IMAGE,
      alt: ${esc(pretty(filename))}
    }]) {
      files { id fileStatus alt }
      userErrors { field message }
    }
  }`, { mutation: true });

  const cErr = created.fileCreate.userErrors[0];
  if (cErr) throw new Error('fileCreate failed: ' + cErr.message);
  return created.fileCreate.files[0].id;
}

(async () => {
  const dirs = process.argv.slice(2);
  const files = [];
  for (const dir of dirs) {
    for (const f of fs.readdirSync(dir).sort()) {
      if (/\.(png|jpe?g|webp)$/i.test(f)) files.push(path.join(dir, f));
    }
  }
  console.log('Uploading ' + files.length + ' files to ' + STORE + '\n');

  const ids = [];
  for (const f of files) {
    process.stdout.write('  ' + path.basename(f).padEnd(44));
    try {
      ids.push({ id: await uploadOne(f), file: path.basename(f), name: pretty(f) });
      console.log('ok');
    } catch (e) {
      console.log('FAIL ' + e.message.slice(0, 90));
    }
  }

  if (!ids.length) return;

  // Files process asynchronously; wait for URLs to appear.
  console.log('\nWaiting for Shopify to process the uploads...');
  let manifest = {};
  for (let attempt = 0; attempt < 12; attempt++) {
    await new Promise(r => setTimeout(r, 5000));
    const q = gql(`query { files(first: 250, sortKey: CREATED_AT, reverse: true) {
      nodes { ... on MediaImage { id fileStatus alt image { url width height } } }
    } }`);
    const nodes = (q.files && q.files.nodes) || [];
    const byId = Object.fromEntries(nodes.filter(x => x && x.id).map(x => [x.id, x]));
    manifest = {};
    let ready = 0;
    for (const entry of ids) {
      const node = byId[entry.id];
      if (node && node.image && node.image.url) {
        manifest[entry.name] = { url: node.image.url, file: entry.file, id: entry.id };
        ready++;
      }
    }
    console.log('  ' + ready + '/' + ids.length + ' ready');
    if (ready === ids.length) break;
  }

  fs.writeFileSync(path.join(__dirname, 'file-manifest.json'), JSON.stringify(manifest, null, 2) + '\n');
  console.log('\nWrote file-manifest.json (' + Object.keys(manifest).length + ' entries)');
})();
