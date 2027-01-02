// shared helpers: serve a folder to a headless browser, open the walkthrough
const fs = require('fs'), path = require('path');
let chromium; try { ({ chromium } = require('playwright')); } catch (e) { console.error('Playwright is needed: npm i -D playwright && npx playwright install chromium'); process.exit(2); }
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.css': 'text/css', '.glb': 'model/gltf-binary', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.avif': 'image/avif', '.svg': 'image/svg+xml', '.woff2': 'font/woff2' };
async function serve(page, root) {
  root = path.resolve(root);
  await page.route('http://site.test/**', r => { let f = path.join(root, decodeURIComponent(new URL(r.request().url()).pathname)); if (f.endsWith('/') || (fs.existsSync(f) && fs.statSync(f).isDirectory())) f = path.join(f, 'index.html');
    if (!f.startsWith(root) || !fs.existsSync(f)) return r.fulfill({ status: 404, body: 'not found' }); r.fulfill({ status: 200, contentType: TYPES[path.extname(f)] || 'application/octet-stream', body: fs.readFileSync(f) }); });
}
async function openHouse(root, { width = 1000, height = 700, url = '/', models = false, ...ctx } = {}) {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width, height }, ...ctx }), errors = [];
  p.on('pageerror', e => errors.push(e.message)); p.on('console', m => m.type() === 'error' && !/404/.test(m.text()) && errors.push(m.text().slice(0, 200)));
  await serve(p, root); await p.goto('http://site.test' + url);
  try { await p.waitForFunction('window.__house || window.__fallback', null, { timeout: 60000 }); } catch (e) { console.log('the page did not start:', errors.join(' | ')); await b.close(); process.exit(1); }
  if (models) await p.waitForFunction('window.__models !== undefined && !window.__fxn && (!window.__baked || window.__ready)', null, { timeout: 90000 });
  return { b, p, errors };
}
module.exports = { chromium, serve, openHouse, TYPES };
