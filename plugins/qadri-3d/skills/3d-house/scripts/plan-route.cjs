// Runs inside the page. Plans one continuous walk through every room with the same collision model a visitor walks with. Returns { legs, missed }.
module.exports = function planRoute() {
  const h = __house, { U, FL, P } = h, C = 0.12, Z0 = FL[0].L;
  const memo = new Map();
  const probe = (i, j, f, rad) => { const x = i * C, z = j * C; return h.solids.some(b => f + 0.2 < b.y1 && f + 1.75 > b.y0 && x > b.x0 - rad && x < b.x1 + rad && z > b.z0 - rad && z < b.z1 + rad); };
  const cost = (i, j, f) => { const k = i + ',' + j + ',' + Math.round(f * 20); let v = memo.get(k); if (v === undefined) { v = probe(i, j, f, 0.24) ? 0 : probe(i, j, f, 0.36) ? 3.2 : probe(i, j, f, 0.5) ? 1.6 : 1; if (v && v < 3.5) for (const [a, b] of [[2.6, 0], [-2.6, 0], [0, 2.6], [0, -2.6]]) { const g = h.groundAt((i + a) * C, (j + b) * C, f); if (g == null) { v += 2.5; break; } } memo.set(k, v); } return v; };   // keep to the middle of openings
  const N8 = [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]];
  const inHouse = (x, z) => FL.some(F => F.rooms.some(r => x > r.x0 - 0.2 && x < r.x1 + 0.2 && z > r.z0 - 0.2 && z < r.z1 + 0.2));
  function flood(s) {   // Dijkstra from s over floors and stairs
    const D = new Map(), Q = [[0, s.i, s.j, s.f, null]], key = (i, j, f) => i + ',' + j + ',' + Math.round(f * 3);
    const push = e => { let n = Q.push(e) - 1; while (n) { const m = (n - 1) >> 1; if (Q[m][0] <= e[0]) break; Q[n] = Q[m]; n = m; } Q[n] = e; };
    const pop = () => { const t = Q[0], e = Q.pop(); if (Q.length) { let n = 0; for (;;) { let c = 2 * n + 1; if (c >= Q.length) break; if (c + 1 < Q.length && Q[c + 1][0] < Q[c][0]) c++; if (Q[c][0] >= e[0]) break; Q[n] = Q[c]; n = c; } Q[n] = e; } return t; };
    while (Q.length) { const [d, i, j, f, from] = pop(), k = key(i, j, f); if (D.has(k)) continue; D.set(k, { d, i, j, f, from });
      for (const [a, b] of N8) { const x = (i + a) * C, z = (j + b) * C; if (!inHouse(x, z)) continue; const g = h.groundAt(x, z, f); if (g == null || Math.abs(g - f) > 0.34) continue; const c = cost(i + a, j + b, g); if (!c || (a && b && (!cost(i + a, j, g) || !cost(i, j + b, g)))) continue; if (!D.has(key(i + a, j + b, g))) push([d + Math.hypot(a, b) * c * (1 + Math.abs(g - f)), i + a, j + b, g, k]); } }
    return D;
  }
  const sees = (x, z, y, tx, tz) => { for (let t = 0.05; t < 0.97; t += 0.05) { const X = x + (tx - x) * t, Z = z + (tz - z) * t; if (h.solids.some(b => y > b.y0 && y < b.y1 && X > b.x0 && X < b.x1 && Z > b.z0 && Z < b.z1)) return false; } return true; };
  const [dx, dz] = h.FDIR, start = { x: h.front.px - dx * 0.8, z: h.front.pz - dz * 0.8, f: Z0 };
  let cur = { i: Math.round(start.x / C), j: Math.round(start.z / C), f: Z0 };
  const all = FL.flatMap(F => F.rooms).filter(r => !r.void && r.type !== 'stair' && r.type !== 'porch' && r.tour !== false && !(r.type === 'hall' && r.W * r.D < 2.5) && Math.min(r.W, r.D) >= 0.75);
  const shut = [], todo = new Set(all), legs = [], pu = v => +(v / U).toFixed(2), sum = [];
  // What a person standing at x, z would see: for 32 directions, how much of the room's furniture is in front of the lens and how deep the view is
  const BIG = { bed: 5, sofa: 5, island: 4, dining: 5, bathtub: 4, mihrab: 5, counter: 1.2, vanity: 3, toilet: 2, shower: 2, bay: 3, desk: 4, tv: 2, table: 2, wardrobe: 1.5, quranShelf: 1.5, prayerMat: 2, basin: 2, handBasin: 2, shelf: 2 }, rad = a => Math.abs(((a + 3 * Math.PI) % (2 * Math.PI)) - Math.PI);
  const ray = (r, x, z, y, a) => { const inside = x > r.x0 && x < r.x1 && z > r.z0 && z < r.z1; let t = 0.1; for (; t < 9; t += 0.15) { const X = x + Math.sin(a) * t, Z = z + Math.cos(a) * t; if (inside && !r.open && (X < r.x0 || X > r.x1 || Z < r.z0 || Z > r.z1) || h.solids.some(b => y > b.y0 && y < b.y1 && X > b.x0 && X < b.x1 && Z > b.z0 && Z < b.z1)) break; } return t; };
  function views(r, x, z) {
    const inside = x > r.x0 && x < r.x1 && z > r.z0 && z < r.z1, y = r.L + 1.3, it = r.items.filter(q => q.kind === 'prayerMat' || !q.flat).map(q => { const d = Math.hypot(q.x - x, q.z - z), own = Math.max(q.w || 0.5, q.d || 0.5) / 2 + 0.1, a = Math.atan2(q.x - x, q.z - z); let vis = 1; for (let t = 0.1; t < d - own; t += 0.12) { const X = x + Math.sin(a) * t, Z = z + Math.cos(a) * t; if (h.solids.some(b => y > b.y0 && y < b.y1 && X > b.x0 && X < b.x1 && Z > b.z0 && Z < b.z1)) { vis = 0; break; } }
      return { q, a, d, s: vis * (BIG[q.kind] || 1) * (/bay|counter|wardrobe|vanity|tv|shelf|mihrab/i.test(q.kind) ? Math.max(0.15, -Math.sin(a) * Math.sin(q.rot) - Math.cos(a) * Math.cos(q.rot)) : 1) * (d < 0.8 ? 0.1 : d < 1.4 ? 0.6 : d < 5 ? 1 : 0.7) }; });
    const dep = Array.from({ length: 32 }, (_, k) => ray(r, x, z, y, k * Math.PI / 16));
    return dep.map((_, k) => { const a = k * Math.PI / 16, open = Math.min(dep[k], 6) * 0.5 + Math.min(dep[(k + 2) % 32], 4) * 0.25 + Math.min(dep[(k + 30) % 32], 4) * 0.25, near = Math.min(dep[k], dep[(k + 1) % 32], dep[(k + 31) % 32]); const seen = it.filter(o => o.s && rad(o.a - a) < 0.6);
      return { a, dep: dep[k], seen, s: seen.reduce((m, o) => m + o.s * Math.cos(rad(o.a - a) * 1.6), 0) + (inside ? open : seen.length ? 1 : -1e6) - (near < 1 ? 4 : near < 1.5 ? 1.5 : 0) }; });
  }
  const looksAt = (r, x, z, V) => { const A = V.reduce((a, b) => b.s > a.s ? b : a), left = v => v.s - v.seen.filter(o => A.seen.includes(o)).reduce((m, o) => m + o.s * 0.9, 0), C2 = V.filter(v => rad(v.a - A.a) > 0.7 && rad(v.a - A.a) < 2.5 && v.dep > 1.3 && v.s > -1e5).sort((a, b) => left(b) - left(a))[0];
    const at = (v, y) => { if (v.seen.length && r.W * r.D < 12) { const W = v.seen.reduce((m, o) => m + o.s, 0), m = k => v.seen.reduce((n, o) => n + o.q[k] * o.s, 0) / W; if (Math.hypot(m('x') - x, m('z') - z) > 0.7) return [m('x'), r.L + 0.8, m('z')]; }   // small rooms: aim at the fittings
      const t = v.seen.length ? Math.min(4, v.seen.reduce((m, o) => m + o.d, 0) / v.seen.length) : Math.min(v.dep, 4); return [x + Math.sin(v.a) * t, r.L + (v.seen.length && r.W * r.D < 9 ? 0.85 : y), z + Math.cos(v.a) * t]; };
    const out = C2 && left(C2) > 2.2 ? [at(C2, 1.15), at(A, 1.1)] : [at(A, 1.1)], top = h.ceilingOf(r); if (!r.open && r.W * r.D > 9 && top - r.L > 4.5) out.push([x + Math.sin(A.a) * 3.2, r.L + 4.0, z + Math.cos(A.a) * 3.2]); return out; };   // end on the best view of the room
  const M = r => r.open ? 0.3 : Math.min(r.W, r.D) < 1.3 || Math.max(r.W, r.D) < 1.9 ? -0.75 : Math.min(r.W, r.D) < 1.75 ? -0.1 : 0.3;   // tiny rooms are seen from the doorway, small ones from the threshold
  for (let guard = 0; todo.size && guard < 80; guard++) {
    const D = flood(cur), best = new Map();
    for (const n of D.values()) { const x = n.i * C, z = n.j * C; for (const r of todo) { if (Math.abs(n.f - r.L) > 0.02 || x < r.x0 + M(r) || x > r.x1 - M(r) || z < r.z0 + M(r) || z > r.z1 - M(r)) continue;
      const c = cost(n.i, n.j, n.f), e = best.get(r) || { near: 1e9, L: [] }; e.near = Math.min(e.near, n.d); e.L.push({ n, x, z, c }); best.set(r, e); } }
    if (!best.size) break;
    const lv = r => r.fi, here = cur.f, floorNow = FL.reduce((a, F) => Math.abs(F.L - here) < Math.abs(FL[a].L - here) ? F.fi : a, 0);
    const cand = [...best].sort((a, b) => (a[0].fi !== floorNow) - (b[0].fi !== floorNow) || a[0].fi - b[0].fi || (a[0].type === 'roofgarden') - (b[0].type === 'roofgarden') || a[1].near - b[1].near)[0], [r, e] = cand; todo.delete(r);
    const step = Math.max(1, Math.floor(e.L.length / 70)); let top = null; for (let k = 0; k < e.L.length; k += step) { const q = e.L[k], V = views(r, q.x, q.z), s = Math.max(...V.map(v => v.s)) - (q.c - 1) * 0.8 - (q.n.d - e.near) * 0.12; if (!top || s > top.s) top = { s, n: q.n, V }; } if (top.s < -1e5) { shut.push(r); continue; } e.n = top.n;
    // among the good places in the room keep one that sees the subject
    let path = [], n = e.n; for (let k = n; k;) { path.unshift(k); k = k.from ? D.get(k.from) : null; }
    const P3 = path.map(q => ({ x: q.i * C, z: q.j * C, f: h.groundAt(q.i * C, q.j * C, q.f) }));
    const at = q => cost(Math.round(q.x / C), Math.round(q.z / C), q.f) || 9;
    const clearLine = (a, b) => { const L = Math.hypot(b.x - a.x, b.z - a.z), m = Math.max(1, Math.ceil(L / 0.05)), lim = Math.max(1.7, at(a), at(b)); let f = a.f; for (let k = 1; k <= m; k++) { const x = a.x + (b.x - a.x) * k / m, z = a.z + (b.z - a.z) * k / m, g = h.groundAt(x, z, f); if (g == null || Math.abs(g - (a.f + (b.f - a.f) * k / m)) > 0.12) return false; f = g; if (at({ x, z, f: g }) > lim) return false; if (h.solids.some(s => g + 0.2 < s.y1 && g + 1.75 > s.y0 && x > s.x0 - 0.3 && x < s.x1 + 0.3 && z > s.z0 - 0.3 && z < s.z1 + 0.3)) return false; } return true; };
    const pts = [P3[0]]; for (let a = 0; a < P3.length - 1;) { let b = a + 1; for (let k = Math.min(P3.length - 1, a + 60); k > a + 1; k--) if (clearLine(P3[a], P3[k])) { b = k; break; } pts.push(P3[b]); a = b; }
    const fine = [pts[0]]; for (let k = 1; k < pts.length; k++) { const a = pts[k - 1], b = pts[k], m = Math.max(1, Math.ceil(Math.hypot(b.x - a.x, b.z - a.z) / 0.9)); for (let q = 1; q <= m; q++) { const x = a.x + (b.x - a.x) * q / m, z = a.z + (b.z - a.z) * q / m; fine.push({ x, z, f: q === m ? b.f : a.f + (b.f - a.f) * q / m }); } }
    const E = fine[fine.length - 1], len = fine.reduce((s, q, k) => k ? s + Math.hypot(q.x - fine[k - 1].x, q.z - fine[k - 1].z) : 0, 0), same = legs.length && sum[sum.length - 1].fi === r.fi, cut = legs.length > 0 && same && len > 13;
    let use = fine; if (cut) { let acc = 0, k = fine.length - 1; while (k > 0 && acc < 5) { acc += Math.hypot(fine[k].x - fine[k - 1].x, fine[k].z - fine[k - 1].z); k--; } use = fine.slice(k); }
    const sameName = legs.length && legs[legs.length - 1].name === r.name;
    legs.push({ name: r.name, sub: h.sizeOf(r) + (FL.length > 1 ? ' · ' + FL[r.fi].name : ''), pts: use.map(q => [pu(q.x), pu(q.z), pu(q.f - Z0)]), looks: looksAt(r, E.x, E.z, top.V).map(q => [pu(q[0]), pu(q[2]), pu(q[1] - Z0)]), ...(cut && !sameName ? { cut: true } : {}) });
    sum.push({ name: r.name, fi: r.fi, len: +len.toFixed(1) }); cur = { i: n.i, j: n.j, f: E.f };
  }
  return { legs, missed: [...todo, ...shut].map(r => FL[r.fi].name + ': ' + r.name), walk: sum };
};
