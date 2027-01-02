"""The build story: the same house going up on its plot, from bare ground to finished at dusk, as numbered frames.
usage: python story.py <project folder> [--frames 96] [--w 1600] [--portrait] [--spp 40] [--only 0,12,30] [--draft]
Everything comes from the plan (walls, floors, plot), so it works for any house. A run can be stopped and started again."""
import argparse, os, sys
a = argparse.ArgumentParser(); a.add_argument('dir'); a.add_argument('--frames', type=int, default=96); a.add_argument('--w', type=int, default=1600); a.add_argument('--portrait', action='store_true'); a.add_argument('--spp', type=int, default=40); a.add_argument('--only'); a.add_argument('--draft', action='store_true'); A = a.parse_args()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene import *
if A.draft: A.w, A.spp = 640, 24
S.cycles.max_bounces = 5; R = random.Random(11); FLS = X['floors']; NF = len(FLS); T_ = lambda f: FLS[f]['L'] + FLS[f]['H']
cl = lambda v, a=0, b=1: max(a, min(b, v)); sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(cl((x - a) / (b - a))); lerp = lambda a, b, t: a + (b - a) * t
mt = lambda n, *k, **q: pbr(bpy.data.materials.new('s_' + n), *k, **q)
M = {'brick': mt('brick', 'red_brick_03', 1.9, lin('#a06852'), None, .8, .25), 'conc': mt('conc', 'white_stucco', 3, lin('#a8a49b'), .9, .4, .3), 'wet': mt('wet', 'concrete_floor_worn_001', 3.2, lin('#77756f'), .35, .2, .3), 'ply': mt('ply', 'plywood', 2.44, lin('#a08a6b'), None, .2, .3), 'plank': mt('plank', 'weathered_planks', 1.6, lin('#a18b6a'), None, .5, .3), 'sheet': mt('sheet', 'corrugated_iron_02', 2.2, lin('#6f8a94'), .5, .8, .25), 'soil': mt('soil', 'brown_mud_dry', 4.5, lin('#85786a'), .95, .8, .35), 'pit': mt('pit', 'excavated_soil_wall', 3, lin('#7b6a57'), .95, .8, .35), 'sand': mt('sand', 'brown_mud_dry', 2, lin('#c2a878'), .95, .5, .2), 'grav': mt('grav', 'gravel_floor', 1.6, None, None, .8, .2),
     'stack': mt('stack', 'red_brick_03', 1.9, lin('#a06852'), None, .8, .25), 'steel': flat(bpy.data.materials.new('s_steel'), (.5, .51, .52), .45, .4), 'prop': flat(bpy.data.materials.new('s_prop'), (.42, .1, .05), .5, .3), 'bar': flat(bpy.data.materials.new('s_bar'), (.16, .085, .05), .7, .5), 'bag': flat(bpy.data.materials.new('s_bag'), (.55, .51, .42), .9)}
# walls show brick, and plaster climbs up them
w = M['brick']; N = w.node_tree.nodes; K = w.node_tree.links; o_ = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); b_ = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); p_ = N.new('ShaderNodeBsdfPrincipled'); p_.inputs['Base Color'].default_value = (.6, .57, .51, 1); p_.inputs['Roughness'].default_value = .93; mx = N.new('ShaderNodeMixShader'); g = N.new('ShaderNodeNewGeometry'); sp = N.new('ShaderNodeSeparateXYZ'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.2; ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 1.6; lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'
for a_, b in ((g.outputs['Position'], sp.inputs[0]), (g.outputs['Position'], nz.inputs['Vector']), (nz.outputs[0], ad.inputs[0]), (sp.outputs[2], ad.inputs[2]), (ad.outputs[0], lt.inputs[0]), (lt.outputs[0], mx.inputs[0]), (b_.outputs[0], mx.inputs[1]), (p_.outputs[0], mx.inputs[2]), (mx.outputs[0], o_.inputs[0])): K.new(a_, b)

UNIT = [(x, y, z) for z in (0, 1) for y in (0, 1) for x in (0, 1)]; QUAD = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
P = []   # every part: [object, kind, data]
def boxes(kind, L, mat, **d):   # L: (x0,x1,y0,y1,z0,z1) in plan axes (y up), joined into one object
    v, f = [], []
    for q in L: n = len(v); v += [B((q[0] + (q[1] - q[0]) * u[0], q[2] + (q[3] - q[2]) * u[2], q[5] + (q[4] - q[5]) * u[1])) for u in UNIT]; f += [tuple(n + i for i in k) for k in QUAD]
    me = bpy.data.meshes.new(kind); me.from_pydata(v, [], f); me.materials.append(M[mat]); o = O.new('s_' + kind, me); S.collection.objects.link(o); P.append([o, kind, d]); return o
def rod(p, q, r=.024): d = [(min(a, b) - r, max(a, b) + r) for a, b in zip(p, q)]; return (*d[0], *d[1], *d[2])
W = [(f, w) for f, F_ in enumerate(FLS) for w in F_['walls']]; hx0, hx1, hz0, hz1 = min(w[0] for _, w in W), max(w[1] for _, w in W), min(w[4] for _, w in W), max(w[5] for _, w in W); HT = max(w[3] for _, w in W); CX, CZ = (hx0 + hx1) / 2, (hz0 + hz1) / 2; SW = max(hx1 - hx0, hz1 - hz0); BASE = FLS[0]['L']; DEEP = 1.3
site = X['site'] or dict(x0=hx0 - 6, x1=hx1 + 6, z0=hz0 - 6, z1=hz1 + 6)
for i, (f, w) in enumerate(W): e = R.uniform(.0003, .004); boxes('wall', [(w[0] + e, w[1] - e, w[2], w[3] - .02 - e, w[4] + e, w[5] - e)], 'brick', f=f, y0=w[2], y1=w[3], z=w[2], e=e)
RM = [[r for r in X['rooms'] if r['fi'] == f and not r['open']] for f in range(NF)]
for f in range(NF):   # floors: the ground slab, then one over every storey (rooms above, or the roof)
    rs = [r for r in RM[f] if not r['void'] and (f == 0 or r['type'] != 'stair')]
    boxes('slab', [(r['x0'] - .11 + (e := R.uniform(0, .004)), r['x1'] + .11 - e, FLS[f]['L'] - (.18 if f else max(.15, BASE)) - e, FLS[f]['L'] - e * .5, r['z0'] - .11 + e, r['z1'] + .11 - e) for r in rs], 'conc', k=f)
    up = {(r['x0'], r['z0'], r['x1'], r['z1']) for r in (RM[f + 1] if f + 1 < NF else [])}; roof = [r for r in RM[f] if not any(u[0] <= (r['x0'] + r['x1']) / 2 <= u[2] and u[1] <= (r['z0'] + r['z1']) / 2 <= u[3] for u in up)]
    if roof: boxes('slab', [(r['x0'] - .11 + (e := R.uniform(0, .004)), r['x1'] + .11 - e, T_(f) - .18 - e, T_(f) - e * .5, r['z0'] - .11 + e, r['z1'] + .11 - e) for r in roof], 'conc', k=f + 1)
    if not RM[f]: continue
    cs = []   # columns where walls meet
    for r in RM[f]:
        for x in (r['x0'], r['x1']):
            for z in (r['z0'], r['z1']):
                if all(math.hypot(x - c[0], z - c[1]) > 2.4 for c in cs): cs.append((x, z))
    boxes('col', [(x - .13, x + .13, FLS[f]['L'], T_(f) - .18, z - .13, z + .13) for x, z in cs], 'conc', f=f, y0=FLS[f]['L']); boxes('bars', [rod((x + a, FLS[f]['L'], z + b), (x + a, T_(f) + .6, z + b), .009) for x, z in cs for a in (-.08, .08) for b in (-.08, .08)], 'bar', f=f)
    if f == 0: boxes('stub', [(x - .13, x + .13, -DEEP + .4, 0, z - .13, z + .13) for x, z in cs], 'conc')
    dk = [(r['x0'] + .1, r['x1'] - .1, T_(f) - .2, T_(f) - .182, r['z0'] + .1, r['z1'] - .1) for r in RM[f]]; boxes('deck', dk, 'ply', f=f)
    boxes('props', [rod((x, FLS[f]['L'] if not r['void'] else BASE, z), (x, T_(f) - .2, z), .03) for r in RM[f] for x in np.arange(r['x0'] + .6, r['x1'] - .3, 1.25) for z in np.arange(r['z0'] + .6, r['z1'] - .3, 1.25)], 'prop', f=f)
LN = {}   # strip footings and foundation walls run on under the doorways: one strip a wall line, along every room edge of the ground floor
for r in RM[0]:
    for a, c, q0, q1 in (('x', r['z0'], r['x0'], r['x1']), ('x', r['z1'], r['x0'], r['x1']), ('z', r['x0'], r['z0'], r['z1']), ('z', r['x1'], r['z0'], r['z1'])): LN.setdefault((a, round(c, 2)), []).append((q0, q1))
RUN = []
for (a, c), L in LN.items():
    L.sort(); cur = list(L[0])
    for q0, q1 in L[1:] + [(1e9, 1e9)]:
        if q0 <= cur[1] + .05: cur[1] = max(cur[1], q1)
        else: RUN.append((a, c, *cur)); cur = [q0, q1]
strip = lambda w, y0, y1: [(q0 - w - e, q1 + w + e, y0, y1 - e, c - w - e, c + w + e) if a == 'x' else (c - w - e, c + w + e, y0, y1 - e, q0 - w - e, q1 + w + e) for (a, c, q0, q1), e in zip(RUN, np.arange(len(RUN)) * .0007)]   # each a hair different: crossing strips that share a face render black
boxes('foot', strip(.38, -DEEP, -DEEP + .35), 'conc'); boxes('base', strip(.17, -DEEP + .3, BASE - .16), 'brick', y0=-DEEP + .3)
LIFT = 1.9; nl = int(HT / LIFT) + 1; ring = [(hx0 - 1.25, hz0 - 1.25), (hx1 + 1.25, hz0 - 1.25), (hx1 + 1.25, hz1 + 1.25), (hx0 - 1.25, hz1 + 1.25)]
for i in range(nl):   # scaffold, a lift at a time
    y, st, bd = i * LIFT, [], []
    for off in (0, .85):
        c = [(x + (off if x < CX else -off), z + (off if z < CZ else -off)) for x, z in ring]
        for (xa, za), (xb, zb) in zip(c, c[1:] + c[:1]):
            n = max(1, round(math.hypot(xb - xa, zb - za) / 2.1))
            for j in range(n): x, z = lerp(xa, xb, j / n), lerp(za, zb, j / n); st.append(rod((x, y, z), (x, y + LIFT + .9, z)))
            for h in (LIFT, LIFT + .5, LIFT + 1) if off == 0 else (LIFT,): st.append(rod((xa, y + h, za), (xb, y + h, zb)))
    for (xa, za), (xb, zb) in zip(ring, ring[1:] + ring[:1]):
        for j in range(3): q = .14 + j * .26; bd.append((min(xa, xb) + .05, max(xa, xb) - .05, y + LIFT + .03, y + LIFT + .07, (za + q if za < CZ else za - q - .23), (za + q + .23 if za < CZ else za - q)) if za == zb else ((xa + q if xa < CX else xa - q - .23), (xa + q + .23 if xa < CX else xa - q), y + LIFT + .03, y + LIFT + .07, min(za, zb) + .9, max(za, zb) - .9))
    boxes('scaf', st, 'steel', i=i); boxes('scaf', bd, 'plank', i=i)
# hoarding round the plot, open at the front; stacks and a soil heap in the biggest gap
fx, fz = X['front']; edge = [(site['x0'], site['z0'], site['x1'], site['z0'], (0, -1)), (site['x0'], site['z1'], site['x1'], site['z1'], (0, 1)), (site['x0'], site['z0'], site['x0'], site['z1'], (-1, 0)), (site['x1'], site['z0'], site['x1'], site['z1'], (1, 0))]; k = 0; hd = []
for xa, za, xb, zb, n in edge:
    Ln = abs(xb - xa) + abs(zb - za); m = max(1, round(Ln / 2.4))
    for j in range(m):
        if n[0] * fx + n[1] * fz > .5 and abs((j + .5) / m - .5) < 2.2 / Ln + .02: continue   # the way in
        u0, u1 = j / m, (j + 1) / m; q = (lerp(xa, xb, u0), lerp(xa, xb, u1), .05, 2.1, za - .02, za + .02) if za == zb else (xa - .02, xa + .02, .05, 2.1, lerp(za, zb, u0), lerp(za, zb, u1)); hd.append(q)
for j, q in enumerate(hd): boxes('hoard', [q], 'sheet', i=j, n=len(hd))
gaps = sorted([(site['x1'] - hx1, ((hx1 + site['x1']) / 2, CZ), (0, 1)), (hx0 - site['x0'], ((hx0 + site['x0']) / 2, CZ), (0, 1)), (site['z1'] - hz1, (CX, (hz1 + site['z1']) / 2), (1, 0)), (hz0 - site['z0'], (CX, (hz0 + site['z0']) / 2), (1, 0))], key=lambda q: -q[0]); gw, (gx, gz), ax = gaps[0]
if gw > 2.6:
    for j, (mat, dim) in enumerate([('stack', (1.1, 1.0, .9)), ('stack', (1.1, .8, .9)), ('bag', (1.2, .6, .8)), ('plank', (2.4, .4, .7)), ('steel', (3.0, .12, .4))]): c = (j - 2) * 2.6; x, z = gx + ax[0] * c, gz + ax[1] * c; dx, dz = (dim[0], dim[2]) if ax[0] else (dim[2], dim[0]); boxes('stock', [(x - dx / 2, x + dx / 2, 0, dim[1], z - dz / 2, z + dz / 2)], mat, i=j, n=5)
gw2, (sx, sz), ax2 = gaps[1]
def mound(x, z, r, h, mat, kind, **d):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, location=B((x, -.05, z))); o = bpy.context.object; o.scale = (r, r, h); o.data.materials.append(M[mat]); t = bpy.data.textures.new('cl', 'CLOUDS'); t.noise_scale = .6; m = o.modifiers.new('d', 'DISPLACE'); m.texture = t; m.strength = .35; m.texture_coords = 'GLOBAL'; o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); d['s'] = h; P.append([o, kind, d])
rr = cl((gw2 - .9) * .4, .6, 2.2); ox, oz = (.45 * (1 if sx > CX else -1), 0) if ax2[1] else (0, .45 * (1 if sz > CZ else -1)); [mound(sx + ox + ax2[0] * c, sz + oz + ax2[1] * c, rr, rr * .55, 'soil', 'heap', i=i) for i, c in enumerate((-rr * 1.7, 0, rr * 1.7))]   # clear of the pit edge
# bare earth with an open pit under the house (the finished ground is hidden while building)
m_ = .9; px0, px1, pz0, pz1 = max(hx0 - m_, site['x0'] + .05), min(hx1 + m_, site['x1'] - .05), max(hz0 - m_, site['z0'] + .05), min(hz1 + m_, site['z1'] - .05); E = 0   # never past the plot line
boxes('earth', [(site['x0'], site['x1'], -.3, E, site['z0'], pz0), (site['x0'], site['x1'], -.3, E, pz1, site['z1']), (site['x0'], px0, -.3, E, pz0, pz1), (px1, site['x1'], -.3, E, pz0, pz1)], 'soil'); lid = boxes('lid', [(px0, px1, -DEEP - .1, E - .004, pz0, pz1)], 'pit')
boxes('sides', [(px0 - .3, px0 + .02, -DEEP - .1, -.01, pz0, pz1), (px1 - .02, px1 + .3, -DEEP - .1, -.01, pz0, pz1), (px0, px1, -DEEP - .1, -.01, pz0 - .3, pz0 + .02), (px0, px1, -DEEP - .1, -.01, pz1 - .02, pz1 + .3)], 'pit')   # 2 cm proud of the earth's own edge: faces in the same place render black
SITEG = []   # what belongs to the finished plot
inb = lambda o: (lambda v: v[:, 0].min() > site['x0'] - .6 and v[:, 0].max() < site['x1'] + .6 and -v[:, 1].max() > site['z0'] - .6 and -v[:, 1].min() < site['z1'] + .6)(np.array([(o.matrix_world @ Vector(c))[:] for c in o.bound_box]))
for g in ('site', 'ground'): SITEG += [o for o in PART.get(g, []) if o.type == 'MESH' and o is not far and inb(o)]
SITEG += [e for e, i in TREES if i]; HOUSE = [o for g, L in PART.items() if g[:5] == 'floor' or g[:4] == 'roof' for o in L if o.type == 'MESH']
if far:   # the wide ground must not cover the pit
    fz_ = -.02; me = bpy.data.meshes.new('field'); xs, ys = [-400, site['x0'], site['x1'], 400], [-400, -site['z1'], -site['z0'], 400]; me.from_pydata([(x, y, fz_) for y in ys for x in xs], [], [(j * 4 + i, j * 4 + i + 1, j * 4 + i + 5, j * 4 + i + 4) for j in range(3) for i in range(3) if (i, j) != (1, 1)]); me.materials.append(far.data.materials[0]); S.collection.objects.link(O.new('field', me)); me2 = bpy.data.meshes.new('in'); me2.from_pydata([(xs[1], ys[1], fz_), (xs[2], ys[1], fz_), (xs[2], ys[2], fz_), (xs[1], ys[2], fz_)], [], [(0, 1, 2, 3)]); me2.materials.append(far.data.materials[0]); q = O.new('fieldin', me2); S.collection.objects.link(q); SITEG.append(q); far.hide_render = True

clear_view(1)

# ---------- the timeline: one function of p (0..1)
f0, f1 = .30, .70; H_ = [FLS[f]['H'] * (1 if len(RM[f]) > 2 else .6) for f in range(NF)]; acc = np.cumsum([0] + H_) / sum(H_); SPAN = [(lerp(f0, f1, acc[f]), lerp(f0, f1, acc[f + 1])) for f in range(NF)]
KEYS = [(0, .95, 46, 2.35, 0, 36), (.2, .8, 42, 2.0, 0, 36), (.38, .7, 34, 2.0, .08, 36), (.62, .55, 25, 2.0, .25, 36), (.82, .45, 18, 1.95, .33, 36), (1, .36, 13, 1.9, .38, 36)]
STEPS = [(.74, .78, 'fit'), (.86, .90, 'site'), (.93, .975, 'dusk')]   # dissolves
CAP = [(0, 'The plot'), (.03, 'Site set up'), (.09, 'Excavation'), (.2, 'Foundations')] + [(a, f'{FLS[f]["name"]} goes up') for f, (a, b) in enumerate(SPAN)] + [(.70, 'Plaster'), (.74, 'Windows, stone and finishes'), (.80, 'Scaffold comes down'), (.86, 'Drive, garden and gates'), (.93, 'Finished')]
def state(p):
    s = dict(p=p, hoard=sm(.03, .09, p), pit=sm(.09, .2, p), heap=sm(.1, .2, p), stock=sm(.17, .3, p), foot=sm(.2, .24, p), base=lerp(-DEEP, BASE, sm(.23, .28, p)), fill=sm(.305, .35, p), pour=sm(.275, .3, p), clip=-9, col=0, form=0, strike=0, scaf=0, plaster=-99, fit=0, site=0, dusk=0)
    for f, (a, b) in enumerate(SPAN):
        if p < a: break
        u = cl((p - a) / (b - a)); s.update(col=f + sm(0, .25, u), clip=lerp(FLS[f]['L'], T_(f) + (1 if f == NF - 1 else 0), sm(.18, .62, u)), form=f + sm(.58, .78, u), pour=1 + f + sm(.78, .99, u), strike=f - 1 + sm(.4, .6, u) if f else 0)
        s['scaf'] = max(0, s['clip'] - 1)
    if p >= f1: s.update(clip=99, strike=99, scaf=99, plaster=lerp(-1, HT + 2, sm(.70, .74, p)))
    if p > .8: s['scaf'] = lerp(HT + 1, -1, sm(.8, .86, p))
    alt = None; w = 0
    for a, b, k in STEPS:
        if p >= b: s[k] = 1
        elif p > a: alt, w = {**s, k: 1}, sm(a, b, p)
    return s, alt, w
CUT = {}
def clip_y(o, d, y):   # shorten a joined box object to height y; crossing strips end a hair apart, so their tops do not flicker
    me = o.data; n = len(me.vertices) * 3
    if o not in CUT: v = np.empty(n, np.float32); me.vertices.foreach_get('co', v); CUT[o] = v
    v = CUT[o].copy(); v[2::3] = np.minimum(v[2::3], y - (np.arange(n // 3) // 8 % 40) * .0007 * (n > 24)); me.vertices.foreach_set('co', v); me.update()
def clip_x(o, x):   # boxes past the cut shrink to nothing below ground: left as flat sheets they render black
    me = o.data; n = len(me.vertices) * 3
    if o not in CUT: v = np.empty(n, np.float32); me.vertices.foreach_get('co', v); CUT[o] = v
    v = CUT[o].copy(); b = v.reshape(-1, 8, 3); e = x - np.arange(len(b)) % 40 * .0007; gone = b[:, :, 0].min(1) >= e - .01; b[:, :, 0] = np.minimum(b[:, :, 0], e[:, None]); b[gone] = (hx0, -hz0, -DEEP - 1); me.vertices.foreach_set('co', v); me.update()
def pose(s):
    raw, bare = not s['fit'], not s['site']; light('dusk' if s['dusk'] else 'day'); lt.inputs[1].default_value = s['plaster'] + .8
    if not s['dusk']: [setattr(l.data, 'energy', l.data['p'] * (1.5 if s['fit'] else 0)) for l in LAMPS]
    for o in HOUSE: o.hide_render = raw
    for o in SITEG: o.hide_render = bare
    for o, k, d in P:
        v = True
        if k == 'wall': v = raw and s['clip'] > d['y0'] + .02; v and clip_y(o, d, math.floor(s['clip'] / .085) * .085 + d['e'])
        elif k == 'slab': j = d['k']; v = raw and s['pour'] > j; o.data.materials[0] = M['conc' if s['pour'] >= j + 1 else 'wet']; v and clip_x(o, lerp(hx0 - 1, hx1 + 1, cl(s['pour'] - j)))
        elif k == 'col': u = s['col'] - d['f']; v = raw and u > .02; v and clip_y(o, d, lerp(d['y0'], T_(d['f']), cl(u * 1.2 - .2)))
        elif k == 'bars': u = s['col'] - d['f']; v = raw and u > 0 and s['col'] < d['f'] + 1.6 and s['clip'] < T_(d['f']) + .7
        elif k in ('deck', 'props'): v = raw and s['strike'] <= d['f'] + .5 and s['form'] > d['f']; v and clip_x(o, lerp(hx0 - 1, hx1 + 1, cl((s['form'] - d['f']) * (1 if k == 'deck' else 1.5))))
        elif k == 'foot': v = raw and s['foot'] > 0; v and clip_y(o, d, lerp(-DEEP, -DEEP + .4, s['foot']))
        elif k == 'stub': v = raw and s['foot'] >= 1
        elif k == 'base': v = raw and s['base'] > d['y0']; v and clip_y(o, d, s['base'])
        elif k == 'scaf': v = bare and s['scaf'] > d['i'] * LIFT + .3
        elif k in ('hoard', 'stock'): v = bare and (d['i'] + .5) / d['n'] <= s[k]
        elif k == 'heap': u = cl(s['heap'] * 3 - d['i']); v = bare and u > .03; o.scale.z = d['s'] * max(.01, u)
        elif k == 'earth': v = bare
        elif k == 'lid': v = bare; clip_y(o, d, lerp(-.02, -DEEP, s['pit'] * (1 - s['fill'])))
        elif k == 'sides': v = bare and s['pit'] > .01 and s['fill'] < .99
        o.hide_render = not v
    i = max(j for j, q in enumerate(KEYS[:-1]) if s['p'] >= q[0]); a, b = KEYS[i], KEYS[i + 1]; u = cl((s['p'] - a[0]) / (b[0] - a[0])); az, el, di, th, lens = (lerp(a[j], b[j], u) for j in range(1, 6))
    if A.portrait: di *= 1.2; lens = 30; el = max(el, 27)   # tall frame: close enough to fill it, high enough to see over the houses opposite
    else: k = sm(.55, .74, s['p']); di *= 1 + .15 * k; cd.shift_y = .03 * k   # wide frame: room above the finished roof for a page's menu bar
    e = math.radians(el); r = di * 1.12 * max(SW, HT * 1.1); t = (CX, HT * th, CZ); q = math.atan2(fx, fz) + az; aim((CX + r * math.cos(e) * math.sin(q), HT * th + r * math.sin(e), CZ + r * math.cos(e) * math.cos(q)), t, lens, False)
    if A.portrait: cd.shift_y = -.13   # a caption covers the foot of a phone screen: the house stands above it
from PIL import Image
out = f'{PH}/story-{"m" if A.portrait else "d"}'; os.makedirs(out, exist_ok=True); w, h = (A.w * 9 // 16, A.w) if A.portrait else (A.w, A.w * 9 // 16); EX = {}
json.dump([{'p': p, 'text': t} for p, t in CAP], open(f'{PH}/story.json', 'w'))
for i in (map(int, A.only.split(',')) if A.only else range(A.frames)):
    f = f'{out}/{i:03d}.jpg'
    if os.path.exists(f) and not A.only: continue
    s, alt, mixw = state(i / (A.frames - 1)); ims = []
    for j, q in enumerate([s, alt] if alt else [s]): pose(q); t = f'{out}/_{j}.png'; shoot(t, w, h, A.spp, ex=-.2 if q['dusk'] else -.75); ims.append(Image.open(t).convert('RGB'))   # one exposure throughout, so the film never flickers
    im = Image.blend(ims[0], ims[1], mixw) if alt else ims[0]; im.save(f, quality=93)
print('frames in', out)
