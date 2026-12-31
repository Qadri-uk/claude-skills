#!/usr/bin/env node
// The Explore page: turn the house, open a floor, step into rooms and look around.
//   node explore.cjs init <project>     picks rooms and cameras -> photo/explore/data.json (edit names, notes, order; positions in metres)
//   BL photo/explore.py <project>       makes its pictures
//   node explore.cjs build <project> [folder]   writes the page into <project>/site/explore (or folder/explore)
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process'), { createHash } = require('crypto');
const [cmd, dir, dest] = process.argv.slice(2), at = (...a) => path.join(dir, ...a), read = f => JSON.parse(fs.readFileSync(f, 'utf8')), esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])), slug = s => s.toLowerCase().replace(/\W+/g, '-').replace(/^-|-$/g, ''), n1 = v => +v.toFixed(2);
if (!/^(init|build)$/.test(cmd || '') || !dir) { console.log('usage: node explore.cjs init|build <project> [folder]'); process.exit(2); }
if (cmd === 'init') {
  const out = at('photo/explore/data.json'); if (fs.existsSync(out)) { console.log(out, 'exists: delete it to start again'); process.exit(1); }
  const X = read(at('photo/scene.json')), J = fs.existsSync(at('site.json')) ? read(at('site.json')) : null, W = X.floors.flatMap(f => f.walls), x0 = Math.min(...W.map(w => w[0])), x1 = Math.max(...W.map(w => w[1])), z0 = Math.min(...W.map(w => w[4])), z1 = Math.max(...W.map(w => w[5])), H = Math.max(...W.map(w => w[3])), S = Math.max(x1 - x0, z1 - z0, H * 1.3), cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, A0 = Math.atan2(X.front[0], X.front[1]) * 180 / Math.PI;
  const text = n => { for (const f of J ? J.floors : []) for (const r of f.rooms) if (r.name === n) return r.text; return ''; }, RM = [], used = {}, main = /^(living|drawing|kitchen|dining|bedroom|prayer|office|roofgarden)$/;
  X.shots.filter(q => q.interior || /roof/i.test(q.name)).forEach(q => { const r = X.rooms.find(r => r.name === q.name && Math.abs(r.L + 1.6 - q.p[1]) < 1.6 && !r.void); if (!r || r.type === 'stair' || RM.some(m => m.name === q.name && m.f === r.fi)) return; const k = r.type === 'bathroom' ? 'b' : r.type === 'hall' ? 'h' : r.type === 'closet' ? 'c' : 'm', n = used[k] = (used[k] || 0) + 1, area = (r.x1 - r.x0) * (r.z1 - r.z0); if (k === 'm' && !main.test(r.type) || k === 'h' && area < 8 || k !== 'm' && n > (k === 'h' ? 2 : 1)) return;
    let id = slug(q.name); while (RM.some(m => m.id === id)) id += '-2'; RM.push({ id, f: r.fi, n: q.name, name: q.name, size: r.size, pin: [n1((r.x0 + r.x1) / 2), n1(r.L), n1((r.z0 + r.z1) / 2)], auto: !r.open, p: r.open ? [n1((r.x0 + r.x1) / 2), n1(r.L + 1.65), n1((r.z0 + r.z1) / 2)] : q.p.map(n1), t: q.l.map(n1), note: text(q.name) }); });
  const D = { title: X.title, note: 'Visualisation made from the drawings. Furniture, finishes and neighbours are illustrative.', C: { n: 61, rest: 30, a0: n1(A0 - 35), span: 60, t: [n1(cx), n1(H * .47), n1(cz)], R: n1(S * 1.9), y: n1(Math.max(3, H * .28)), mx: n1(cx), mz: n1(cz + S * .05), up: n1(S * 1.42), back: n1(S * .66), msx: .15 },
    FL: X.floors.map((f, i) => ({ id: slug(f.name), n: f.name, s: f.name.replace(/ floor$/i, ''), y: n1(f.L), pin: [n1(cx + X.front[0] * (x1 - x0) / 2), n1(f.L + f.H * .55), n1(cz + X.front[1] * (z1 - z0) / 2)], d: J && (J.floors.find(q => q.name === f.name) || {}).text || '', rest: X.rooms.filter(r => r.fi === i && !r.void && r.type !== 'stair' && !RM.some(m => m.f === i && m.name === r.name)).map(r => [r.name, r.size]) })).filter(f => RM.some(m => X.floors[m.f].name === f.n) || f.rest.length), RM };
  fs.mkdirSync(path.dirname(out), { recursive: true }); fs.writeFileSync(out, JSON.stringify(D, null, 1)); console.log('wrote', out, `with ${RM.length} rooms: ${RM.map(r => r.n).join(', ')}\nshorten the list, write a note for each room and a line for each floor (d), then run explore.py --draft`); process.exit(0);
}
const D = read(at('photo/explore/data.json')), P = at('photo/explore'), site = dest ? path.resolve(dest) : at('site'), O = (...a) => path.join(site, 'explore', ...a), J = fs.existsSync(at('site.json')) ? read(at('site.json')) : {}, SK = path.join(__dirname, '../assets/explore');
const miss = [...Array(D.C.n)].map((_, i) => `hero/${String(i).padStart(2, '0')}.jpg`).concat(D.FL.map((_, i) => `map/${i}.jpg`), D.RM.map(r => `pano/${r.id}.jpg`)).filter(f => !fs.existsSync(path.join(P, f))); if (miss.length) { console.log('pictures missing, run explore.py:', miss.slice(0, 6).join(', '), miss.length > 6 ? `and ${miss.length - 6} more` : ''); process.exit(1); }
const blank = D.RM.filter(r => !r.note).map(r => r.n).concat(D.FL.filter(f => !f.d).map(f => f.n)); if (blank.length) { console.log('write a line first for:', blank.join(', ')); process.exit(1); }
fs.rmSync(O(), { recursive: true, force: true }); ['hero', 'map', 'pano', 'thumb'].forEach(d => fs.mkdirSync(O(d), { recursive: true }));
execFileSync('python3', ['-c', `
import sys, os, json, math
from PIL import Image
P, O = sys.argv[1:]; D = json.load(open(P + '/data.json'))
for i in range(D['C']['n']): Image.open(f'{P}/hero/{i:02d}.jpg').convert('RGB').save(f'{O}/hero/{i:02d}.webp', quality=80)
for i in range(len(D['FL'])): Image.open(f'{P}/map/{i}.jpg').convert('RGB').save(f'{O}/map/{i}.webp', quality=84)
for r in D['RM']:   # the page shows rows 15% to 85% of the sphere; the small picture is the middle of the first view
    im = Image.open(f'{P}/pano/{r["id"]}.jpg').convert('RGB'); w, h = im.size; im.crop((0, round(h * .15), w, round(h * .85))).save(f'{O}/pano/{r["id"]}.webp', quality=84)
    tw = w * .26; im.crop((round(w / 2 - tw / 2), round(h * .53 - tw * 9 / 32), round(w / 2 + tw / 2), round(h * .53 + tw * 9 / 32))).resize((720, 405), Image.LANCZOS).save(f'{O}/thumb/{r["id"]}.webp', quality=80)
`, P, O()]);
const H = createHash('sha256'); fs.readdirSync(O(), { recursive: true }).sort().forEach(f => fs.statSync(O(f)).isFile() && H.update(fs.readFileSync(O(f)))); D.v = '?v=' + H.digest('hex').slice(0, 8);
fs.copyFileSync(path.join(SK, 'explore.css'), O('explore.css')); fs.copyFileSync(path.join(SK, 'explore.js'), O('explore.js')); fs.cpSync(path.join(SK, '../site/fonts'), path.join(site, 'fonts'), { recursive: true, force: false });
const url = D.url || J.url || 'https://example.com/', V = { title: esc(D.title), note: esc(D.note), lang: D.lang || J.lang || 'en-GB', url: esc(url), v: D.v, rest: String(D.C.rest).padStart(2, '0'), robots: D.private ?? J.private ?? true ? '<meta name="robots" content="noindex">\n' : '', description: esc(D.description || `Turn ${D.title}, open it floor by floor and step into ${D.RM.length} furnished rooms to look around.`), list: D.RM.map(r => `<li>${esc(r.n)}${r.size ? ', ' + esc(r.size) : ''}. ${esc(r.note)}</li>`).join(''), data: JSON.stringify(D).replace(/</g, '\\u003c') };
fs.writeFileSync(O('index.html'), fs.readFileSync(path.join(SK, 'index.html'), 'utf8').replace(/\{\{(\w+)\}\}/g, (m, k) => V[k]));
const mb = fs.readdirSync(O(), { recursive: true }).reduce((a, f) => a + (fs.statSync(O(f)).isFile() ? fs.statSync(O(f)).size : 0), 0) / 1e6; console.log(`Explore page in ${O()}: ${mb.toFixed(1)} MB, ${D.RM.length} rooms, ${D.C.n} outside frames`);
