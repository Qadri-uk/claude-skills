// The finished tour -> photo/house.glb + photo/scene.json for Blender.   usage: node export.cjs <project folder>
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process'), { openHouse } = require('../lib.cjs');
const dir = path.resolve(process.argv[2] || '.'), out = path.join(dir, 'photo'), lib = path.join(__dirname, '.cache-GLTFExporter.js');
if (!fs.existsSync(lib)) execFileSync('curl', ['-sSfL', '-o', lib, 'https://cdn.jsdelivr.net/npm/three@0.147.0/examples/js/exporters/GLTFExporter.js']);
(async () => {
  fs.mkdirSync(out, { recursive: true }); const { b, p, errors } = await openHouse(path.join(dir, 'tour'), { width: 960, height: 600, models: true, url: '/#parts' });
  await p.waitForTimeout(1500); await p.addScriptTag({ content: fs.readFileSync(lib, 'utf8') });
  const r = await p.evaluate(async () => {
    const x = window.__x, h = window.__house, T = x.THREE, hex = c => '#' + c.clone().convertLinearToSRGB().getHexString();
    const name = (m, n) => { if (m && !m.userData.n) { m.userData.n = 1; m.name = n; m.map = null; } };
    Object.entries(x.floorMat).forEach(([k, m]) => name(m, 'floor_' + k)); Object.entries(x.FMC).forEach(([k, v]) => name(v.m, 'facade_' + k.replace('#', '_#')));
    name(x.ground.stone, 'ground_stone'); name(x.ground.pave, 'ground_pave'); Object.entries(x.mats).forEach(([k, m]) => { if (k === 'GLOWM') return void (m.name = 'keep_GLOWM'); name(m, 'mat_' + k); });
    const root = new T.Scene(), add = (g, n) => { g.updateMatrixWorld(true); const c = g.clone(); c.name = n; const dead = []; c.traverse(o => { if (o.name === 'soft' || o.isLight || o.isSprite) dead.push(o); if (!o.isMesh) return; const ms = Array.isArray(o.material) ? o.material : [o.material]; ms.forEach(m => { if (o.name === 'wetTile') name(m, 'mat_wet'); else if (!m.name || /^(Material|)$/.test(m.name)) m.name = m.map ? 'keep_' + m.id : 'c_' + hex(m.color); }); }); dead.forEach(o => o.parent.remove(o)); root.add(c); };
    x.FL.forEach(F => { F.g.visible = F.roofG.visible = true; add(F.g, 'floor' + F.fi); add(F.roofG, 'roof' + F.fi); }); add(x.siteG, 'site'); add(x.groundG, 'ground');
    const glb = await new Promise((ok, no) => new T.GLTFExporter().parse(root, ok, no, { binary: true, onlyVisible: false, maxTextureSize: 1024 }));
    let s = ''; const u = new Uint8Array(glb); for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768));
    const v = q => [q.x, q.y, q.z].map(n => +n.toFixed(3)), shots = []; h.shots.forEach(q => { if (q.walk || !q.cap[0]) return; const [a, l] = q.f(q.interior ? 0.99 : 0.55); shots.push({ name: q.cap[0], sub: q.cap[1], interior: !!q.interior, p: v(a), l: v(l) }); });
    const rooms = x.FL.flatMap(F => F.rooms.map(q => ({ name: q.name, type: q.type, fi: F.fi, floor: F.name, size: h.sizeOf(q), x0: q.x0, x1: q.x1, z0: q.z0, z1: q.z1, L: q.L, top: q.void ? q.L : h.ceilingOf(q), open: !!q.open, void: !!q.void, face: q.items.filter(i => i.side != null).map(i => [i.kind, i.side]) })));
    return { glb: btoa(s), scene: { title: h.P.title, floors: x.FL.map(F => ({ name: F.name, L: F.L, H: F.H, walls: F.shell || [] })), rooms, shots, front: h.FDIR, site: h.SITE && { x0: h.SITE.x0, x1: h.SITE.x1, z0: h.SITE.z0, z1: h.SITE.z1 }, style: h.P.style || {}, design: h.DSN } };
  });
  fs.writeFileSync(path.join(out, 'house.glb'), Buffer.from(r.glb, 'base64')); fs.writeFileSync(path.join(out, 'scene.json'), JSON.stringify(r.scene)); await b.close();
  console.log('exported', (r.glb.length * 0.75 / 1e6).toFixed(1), 'MB,', r.scene.rooms.length, 'rooms,', r.scene.shots.length, 'camera positions', errors.join(' | '));
})().catch(e => { console.error(e); process.exit(1); });
