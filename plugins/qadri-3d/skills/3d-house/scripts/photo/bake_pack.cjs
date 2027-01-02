// photo/bake/ -> tour/house/: compressed geometry, light atlases and textures for the baked 3D walk.   usage: node bake_pack.cjs <project> [out folder]
// Needs: npm i @gltf-transform/core @gltf-transform/extensions @gltf-transform/functions meshoptimizer  (in a folder named by GT, or found by node)
const fs = require('fs'), path = require('path'), { createRequire } = require('module'); const dir = path.resolve(process.argv[2] || '.'), B = path.join(dir, 'photo/bake'), OUT = path.resolve(process.argv[3] || path.join(dir, 'tour/house')), req = createRequire(path.join(process.env.GT || process.cwd(), 'x.js'));
// Flat pieces that only touch leave hairline gaps once positions are rounded: widen each by e metres in its own plane so neighbours overlap.
// An edge that runs inside another solid is drawn back instead, or it would poke through that solid's face.
function grow(P, ix, N0, e = .0006) {
  const at = i => [P[i * 3], P[i * 3 + 1], P[i * 3 + 2]], sub = (a, b) => a.map((v, k) => v - b[k]), dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], once = new Map(), out = new Map();
  for (let t = 0; t < ix.length; t += 3) for (let k = 0; k < 3; k++) { const a = ix[t + k], b = ix[t + (k + 1) % 3], key = Math.min(a, b) + '_' + Math.max(a, b); once.set(key, once.has(key) ? null : [a, b, ix[t + (k + 2) % 3]]); }
  for (const q of once.values()) { if (!q) continue; const [a, b, c] = q, A = at(a), d = sub(at(b), A), L = dot(d, d); if (L < 1e-12) continue; const w = sub(at(c), A), h = dot(w, d) / L, n = w.map((v, k) => d[k] * h - v), l = Math.hypot(...n); if (l < 1e-6) continue; const B_ = at(b), hid = N0 ? [.04, .35, .65, .96].filter(f => inside(A.map((v, k) => v + (B_[k] - v) * f - n[k] / l * .003 + N0[a * 3 + k] * .003))).length : 0, g = hid > 3 ? -.002 : hid ? 0 : e; for (const i of [a, b]) (out.get(i) || out.set(i, []).get(i)).push([...n.map(v => v / l), g]); }
  const R = P.slice(); for (const [i, N] of out) { const s = [0, 1, 2].map(k => N.reduce((t, n) => t + n[k] * n[3], 0)), m = N.length > 1 ? Math.max(.5, 1 + dot(N[0], N[1])) : 1; for (let k = 0; k < 3; k++) R[i * 3 + k] += s[k] / m; } return R;
}
{ const g = grow(new Float32Array([0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0]), [0, 1, 2, 0, 2, 3], null, .1), w = [-.1, -.1, 0, 1.1, -.1, 0, 1.1, 1.1, 0, -.1, 1.1, 0]; if (w.some((v, i) => Math.abs(v - g[i]) > 1e-5)) throw Error('grow() is wrong: ' + g); }
// Faces buried inside other solids (the ends of wall blocks that butt together) are never seen, but their edges win single pixels and show as dark dashes: drop them.
const tris = [];   // every large triangle: [x0,x1,y0,y1,z0,z1, a, b, c, normal]
function addTris(P, ix, N) { for (let t = 0; t < ix.length; t += 3) { const v = [0, 1, 2].map(k => [0, 1, 2].map(j => P[ix[t + k] * 3 + j])), b = []; for (let j = 0; j < 3; j++) b.push(Math.min(v[0][j], v[1][j], v[2][j]), Math.max(v[0][j], v[1][j], v[2][j])); tris.push([...b, ...v, [0, 1, 2].map(j => N[ix[t] * 3 + j])]); } }
function inside(p) {   // each way out must leave more solids than it enters (blocks may overlap)
  const out = Array(6).fill(0);
  for (const t of tris) for (let x = 0; x < 3; x++) { const u = (x + 1) % 3, w = (x + 2) % 3; if (p[u] < t[u * 2] || p[u] > t[u * 2 + 1] || p[w] < t[w * 2] || p[w] > t[w * 2 + 1]) continue;
    const [A, B, C] = [t[6], t[7], t[8]], d = (B[w] - C[w]) * (A[u] - C[u]) + (C[u] - B[u]) * (A[w] - C[w]); if (Math.abs(d) < 1e-9) continue; const i = ((B[w] - C[w]) * (p[u] - C[u]) + (C[u] - B[u]) * (p[w] - C[w])) / d, j = ((C[w] - A[w]) * (p[u] - C[u]) + (A[u] - C[u]) * (p[w] - C[w])) / d; if (i < 0 || j < 0 || i + j > 1) continue;
    const q = i * A[x] + j * B[x] + (1 - i - j) * C[x] - p[x], up = q > 0; out[x * 2 + (up ? 1 : 0)] += (t[9][x] > 0) === up ? 1 : -1; }
  return out.every(n => n > 0);
}
function visible(P, ix, N) {   // triangles that share corners are one face
  const up = new Map(), root = i => { while (up.has(i) && up.get(i) !== i) i = up.get(i); return i; }; for (let t = 0; t < ix.length; t += 3) { const r = root(ix[t]); for (const k of [1, 2]) up.set(root(ix[t + k]), r); up.set(r, r); }
  const ok = new Map(); for (let t = 0; t < ix.length; t += 3) { const r = root(ix[t]); if (ok.get(r)) continue; const v = [0, 1, 2].map(k => [0, 1, 2].map(j => P[ix[t + k] * 3 + j])), n = [0, 1, 2].map(j => N[ix[t] * 3 + j]);
    const seen = [[.94, .03, .03], [.03, .94, .03], [.03, .03, .94], [.34, .33, .33], [.48, .48, .04], [.04, .48, .48], [.48, .04, .48]].some(w => !inside([0, 1, 2].map(j => w[0] * v[0][j] + w[1] * v[1][j] + w[2] * v[2][j] + n[j] * .003))); ok.set(r, seen); }
  const out = []; for (let t = 0; t < ix.length; t += 3) if (ok.get(root(ix[t]))) out.push(ix[t], ix[t + 1], ix[t + 2]); return new Uint32Array(out);
}
(async () => {
  const { Document, NodeIO } = req('@gltf-transform/core'), { ALL_EXTENSIONS, EXTMeshoptCompression } = req('@gltf-transform/extensions'), { reorder, quantize } = req('@gltf-transform/functions'), { MeshoptEncoder, MeshoptDecoder } = req('meshoptimizer'); await MeshoptEncoder.ready;
  const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder }); fs.mkdirSync(OUT, { recursive: true });
  const parts = {}; fs.readdirSync(B).filter(f => /_[01]\.json$/.test(f)).forEach(f => (parts[f.replace(/_[01]\.json$/, '')] = parts[f.replace(/_[01]\.json$/, '')] || []).push(f)); const used = new Set(), sizes = {}; let bytes = 0;
  const read = (f, J, p) => { const W = p.w, bin = read[f] = read[f] || fs.readFileSync(path.join(B, f.replace('.json', '.bin'))), a = new Float32Array(bin.buffer.slice(bin.byteOffset + p.at, bin.byteOffset + p.at + p.n * W * 4)), ix = new Uint32Array(bin.buffer.slice(bin.byteOffset + p.at + p.n * W * 4, bin.byteOffset + p.at + p.n * W * 4 + p.i * 4)); return { ix, col: (o, k) => { const r = new Float32Array(p.n * k); for (let i = 0; i < p.n; i++) for (let j = 0; j < k; j++) r[i * k + j] = a[i * W + o + j]; return r; } }; };
  for (const [part, files] of Object.entries(parts)) if (/^[ft]\d/.test(part)) for (const f of files) { const J = JSON.parse(fs.readFileSync(path.join(B, f))); if (J.big) for (const p of J.prims) { const { ix, col } = read(f, J, p); if (!/glass|mirror|emit|leaf/.test(p.mat.kind)) addTris(col(0, 3), ix, col(3, 3)); } } let gone = 0;
  const srgbToLin = v => v;   // colours are already linear
  for (const [part, files] of Object.entries(parts)) {
    const d = new Document().setLogger({ debug() {}, info() {}, warn() {}, error: console.error }), buf = d.createBuffer(), sc = d.createScene(), mats = {};
    for (const f of files) { const J = JSON.parse(fs.readFileSync(path.join(B, f))), mesh = d.createMesh(part + '_' + J.big);
      for (const p of J.prims) { let { ix, col } = read(f, J, p); if (J.big && /^[ft]\d/.test(part)) { const was = ix.length; ix = visible(col(0, 3), ix, col(3, 3)); gone += (was - ix.length) / 3; if (!ix.length) continue; } const acc = (arr, t) => d.createAccessor().setType(t).setArray(arr).setBuffer(buf);
        const m = p.mat, key = JSON.stringify(m); if (!mats[key]) { mats[key] = d.createMaterial(`${m.kind}~${m.name}${m.tex ? '~' + m.tex : ''}`).setBaseColorFactor([...m.color.map(srgbToLin), 1]).setRoughnessFactor(m.rough).setMetallicFactor(m.metal).setDoubleSided(true); if (m.tex) used.add(m.tex); }
        const q = d.createPrimitive().setMaterial(mats[key]).setIndices(acc(ix, 'SCALAR')).setAttribute('POSITION', acc(J.big ? grow(col(0, 3), ix, /^[ft]\d/.test(part) ? col(3, 3) : null) : col(0, 3), 'VEC3')).setAttribute('NORMAL', acc(col(3, 3), 'VEC3')); if (m.tex) q.setAttribute('TEXCOORD_0', acc(col(6, 2), 'VEC2')); if (!/glass|mirror|emit|cap/.test(m.kind)) J.big ? q.setAttribute('TEXCOORD_1', acc(col(8, 2), 'VEC2')) : q.setAttribute('_LIGHT', acc(col(8, 3), 'VEC3')); mesh.addPrimitive(q); }
      sc.addChild(d.createNode(part + '_' + J.big).setMesh(mesh)); used.add(J.atlas); }
    await d.transform(reorder({ encoder: MeshoptEncoder, target: 'size' }), quantize({ quantizePosition: 16, quantizeNormal: 8, quantizeTexcoord: 14, quantizeGeneric: 8, quantizeColor: 8, pattern: /^(POSITION|NORMAL|TEXCOORD_\d|_LIGHT)$/, cleanup: true }));
    d.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
    const { json, resources } = await io.writeJSON(d); json.buffers.forEach(b => { if (b.uri && resources[b.uri]) b.uri = 'data:application/octet-stream;base64,' + Buffer.from(resources[b.uri]).toString('base64'); }); const s = JSON.stringify(json); fs.writeFileSync(path.join(OUT, part + '.json'), s); sizes[part] = s.length; bytes += s.length; }
  const tex = {}; for (const f of fs.readdirSync(path.join(B, 'tex'))) { const n = f.replace('.webp', ''); if (used.has(n) || n === 'sky') tex[n] = fs.readFileSync(path.join(B, 'tex', f)).toString('base64'); } const t = JSON.stringify(tex); fs.writeFileSync(path.join(OUT, 'tex.json'), t); bytes += t.length; sizes.tex = t.length;
  fs.writeFileSync(path.join(OUT, 'house.json'), JSON.stringify({ parts: Object.keys(parts), bytes })); console.log(gone, 'hidden triangles dropped;', 'baked walk', (bytes / 1e6).toFixed(1), 'MB', Object.entries(sizes).map(([k, v]) => k + ' ' + (v / 1e6).toFixed(1)).join(', '));
})().catch(e => { console.error(e); process.exit(1); });
