"""Turns photo/house.glb + scene.json into a lit, photoreal Blender scene. Imported by render.py and story.py."""
import bpy, json, math, os, random, re, sys, time
import numpy as np
from mathutils import Vector
CACHE = os.path.expanduser('~/.cache/3d-house'); DIR = os.path.abspath(sys.argv[1]); PH = DIR + '/photo'
X = json.load(open(PH + '/scene.json')); MEAN = json.load(open(CACHE + '/means.json')); STY = X['style']
B = lambda p: Vector((p[0], -p[2], p[1]))   # three.js axes to Blender axes
def lin(h): h = h.lstrip('#'); return [(c / 12.92 if c < .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))]
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; O = bpy.data.objects
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.use_denoising = True; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .03; S.cycles.max_bounces = 7; S.cycles.diffuse_bounces = 4; S.cycles.caustics_reflective = S.cycles.caustics_refractive = False; S.cycles.sample_clamp_indirect = 6
S.render.use_persistent_data = True; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'

# ---------- materials: real scanned surfaces, projected in world space at true size and tinted to the colour the plan asks for
def img(n, s):
    p = f'{CACHE}/tex/{n}_{s}.jpg'
    if not os.path.exists(p): return None
    i = bpy.data.images.load(p, check_existing=True); i.colorspace_settings.name = 'sRGB' if s == 'd' else 'Non-Color'; return i
def pbr(m, tex, size, color=None, rough=None, bump=.4, var=.12, tile=None, metal=0, bevel=0, gloss=1):
    """tile=(w,h,offset,joint) in metres cuts joints into the surface."""
    m.use_nodes = True; N = m.node_tree.nodes; K = m.node_tree.links; N.clear(); new = lambda t: N.new('ShaderNode' + t)
    out = new('OutputMaterial'); b = new('BsdfPrincipled'); K.new(b.outputs[0], out.inputs[0]); g = new('NewGeometry'); mp = new('Mapping'); mp.inputs['Scale'].default_value = (1 / size,) * 3; K.new(g.outputs['Position'], mp.inputs[0])
    def t(s):
        i = img(tex, s)
        if not i: return None
        n = new('TexImage'); n.image = i; n.projection = 'BOX'; n.projection_blend = .15; K.new(mp.outputs[0], n.inputs[0]); return n
    d = t('d'); k = [c / max(.02, a) for c, a in zip(color, MEAN[tex])] if color else (1, 1, 1)
    mul = lambda a, c: (lambda x: (setattr(x, 'data_type', 'RGBA'), setattr(x, 'blend_type', 'MULTIPLY'), setattr(x.inputs[0], 'default_value', 1), K.new(a, x.inputs[6]), (K.new(c, x.inputs[7]) if hasattr(c, 'links') else setattr(x.inputs[7], 'default_value', (*c, 1))), x.outputs[2])[-1])(new('Mix'))
    c = mul(d.outputs[0], k)
    if var: ns = new('TexNoise'); ns.inputs['Scale'].default_value = .5; K.new(g.outputs['Position'], ns.inputs['Vector']); r = new('MapRange'); r.inputs[1].default_value = .3; r.inputs[2].default_value = .7; r.inputs[3].default_value = 1 - var; r.inputs[4].default_value = 1 + var * .4; K.new(ns.outputs[0], r.inputs[0]); c = mul(c, r.outputs[0])
    h = d.outputs[0]
    if tile:   # joints on whichever plane the face lies in
        w, hh, off, j = tile; s = new('SeparateXYZ'); K.new(g.outputs['Position'], s.inputs[0]); nn = new('SeparateXYZ'); K.new(g.outputs['True Normal'], nn.inputs[0]); az = new('Math'); az.operation = 'ABSOLUTE'; K.new(nn.outputs[2], az.inputs[0]); ax = new('Math'); ax.operation = 'ABSOLUTE'; K.new(nn.outputs[0], ax.inputs[0])
        def pick(f, a, bb): q = new('Mix'); K.new(f, q.inputs[0]); K.new(a, q.inputs[2]); K.new(bb, q.inputs[3]); return q.outputs[0]
        rd = lambda v: (lambda q: (setattr(q, 'operation', 'ROUND'), K.new(v, q.inputs[0]), q.outputs[0])[-1])(new('Math'))
        fz, fx = rd(az.outputs[0]), rd(ax.outputs[0]); u = pick(fx, s.outputs[0], s.outputs[1]); v = pick(fz, s.outputs[2], s.outputs[1]); cv = new('CombineXYZ'); K.new(u, cv.inputs[0]); K.new(v, cv.inputs[1])
        br = new('TexBrick'); br.offset = off; br.inputs['Scale'].default_value = 1; br.inputs['Brick Width'].default_value = w; br.inputs['Row Height'].default_value = hh; br.inputs['Mortar Size'].default_value = j; br.inputs['Mortar Smooth'].default_value = .2; br.inputs['Color1'].default_value = (1, 1, 1, 1); br.inputs['Color2'].default_value = (.9, .9, .9, 1); br.inputs['Mortar'].default_value = (.45, .43, .4, 1); K.new(cv.outputs[0], br.inputs[0]); c = mul(c, br.outputs[0]); h = mul(h, br.outputs[0])
    K.new(c, b.inputs['Base Color']); r = t('r') if rough is None else None
    if r: K.new(r.outputs[0], b.inputs['Roughness'])
    else: b.inputs['Roughness'].default_value = .6 if rough is None else rough
    last = None
    if bevel: bv = new('Bevel'); bv.samples = 4; bv.inputs[0].default_value = bevel; last = bv.outputs[0]
    if bump: q = new('Bump'); q.inputs['Strength'].default_value = bump; q.inputs['Distance'].default_value = .008; K.new(h, q.inputs['Height']); last and K.new(last, q.inputs['Normal']); last = q.outputs[0]
    if last: K.new(last, b.inputs['Normal'])
    b.inputs['Metallic'].default_value = metal; return m
def calm(c, k=.3): y = .3 * c[0] + .59 * c[1] + .11 * c[2]; return [v + (y - v) * k for v in c]
def flat(m, c, rough=.6, metal=0, bevel=0, emit=None):
    m.use_nodes = True; N = m.node_tree.nodes; N.clear(); out = N.new('ShaderNodeOutputMaterial'); b = N.new('ShaderNodeBsdfPrincipled'); m.node_tree.links.new(b.outputs[0], out.inputs[0]); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if bevel: v = N.new('ShaderNodeBevel'); v.samples = 4; v.inputs[0].default_value = bevel; m.node_tree.links.new(v.outputs[0], b.inputs['Normal'])
    if emit: b.inputs['Emission Color'].default_value = (*emit[0], 1); b.inputs['Emission Strength'].default_value = emit[1]
    return m
def glazing(m):   # clear to light, mirror-like at a glance: no noisy refraction
    m.use_nodes = True; N = m.node_tree.nodes; K = m.node_tree.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); x = N.new('ShaderNodeMixShader'); f = N.new('ShaderNodeFresnel'); f.inputs[0].default_value = 1.35; ge = N.new('ShaderNodeNewGeometry'); bk = N.new('ShaderNodeMath'); bk.operation = 'SUBTRACT'; bk.use_clamp = True; K.new(f.outputs[0], bk.inputs[0]); K.new(ge.outputs['Backfacing'], bk.inputs[1]); t = N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (.96, .98, .97, 1); g = N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .02
    K.new(bk.outputs[0], x.inputs[0]); K.new(t.outputs[0], x.inputs[1]); K.new(g.outputs[0], x.inputs[2]); K.new(x.outputs[0], o.inputs[0])
def marble(m, c, rough):   # polished stone with faint veins and no joints, so worktops read as one slab
    flat(m, c, rough, 0, .002); N = m.node_tree.nodes; K = m.node_tree.links; b = next(q for q in N if q.type == 'BSDF_PRINCIPLED'); g = N.new('ShaderNodeNewGeometry'); a = None
    for sc, w, k in ((1.1, .035, .72), (3.1, .02, .86)):
        t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = sc; t.inputs['Detail'].default_value = 7; t.inputs['Distortion'].default_value = 1.4; K.new(g.outputs['Position'], t.inputs['Vector']); r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .5 - w; e[0].color = (1, 1, 1, 1); e[1].position = .5 + w; e[1].color = (1, 1, 1, 1); v = e.new(.5); v.color = (k, k * .97, k * .93, 1); K.new(t.outputs[0], r.inputs[0])
        if a is None: a = r.outputs[0]
        else: x = N.new('ShaderNodeVectorMath'); x.operation = 'MULTIPLY'; K.new(a, x.inputs[0]); K.new(r.outputs[0], x.inputs[1]); a = x.outputs[0]
    x = N.new('ShaderNodeVectorMath'); x.operation = 'MULTIPLY'; x.inputs[1].default_value = c; K.new(a, x.inputs[0]); K.new(x.outputs[0], b.inputs['Base Color']); return m
def cloth(m, c):   # woven, with the soft edge glow real fabric has
    pbr(m, 'poly_wool_herringbone', .28, c, .95, .55, .07, bevel=.006); b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); b.inputs['Sheen Weight'].default_value = .35; b.inputs['Sheen Roughness'].default_value = .4; b.inputs['Sheen Tint'].default_value = (*[min(1, v * 1.3 + .1) for v in c], 1); b.inputs['Specular IOR Level'].default_value = .2; return m
EMIT = {}   # name: day and dusk strength
def skin(m):
    n = m.name.rsplit('.', 1)[0] if m.name[-4:-3] == '.' else m.name; k = n.split('_'); hx = next((q for q in k if q[:1] == '#'), None); col = lin(hx) if hx else None
    if n.startswith('fin_'):   # finishes named by the interior design
        f = k[1]; c = lin(k[2])
        if f == 'paint': pbr(m, 'white_stucco', 2.5, c, .9, .05, .03)
        elif f == 'cloth': cloth(m, calm([v * .86 for v in c], .22))
        elif f == 'timber': pbr(m, 'oak_veneer_01', 1.9, calm([v * .9 for v in c], .25), .42, .14, .08, bevel=.003)
        elif f == 'slab': flat(m, c, .08) if max(c) < .02 else marble(m, c, .16)
        elif f == 'lacquer': flat(m, c, .38, 0, .0025)
        elif f == 'leather': pbr(m, 'white_stucco', .25, c, .5, .12, .05, bevel=.005)
        elif f == 'brass': flat(m, c, .3, .9, .0015)
        else: flat(m, c, .22, 0, .003)
    elif n.startswith('floor_'):
        a = {'wood': ('laminate_floor_02', 2.2, None, None, .25, .06, None), 'herringbone': ('herringbone_parquet', 1.8, None, None, .3, .06, None), 'deck': ('wood_floor_deck', 2, None, None, .5, .12, None), 'tile': ('marble_01', 2.4, lin('#cfcac0'), .22, .15, .05, (.6, .6, 0, .0015)), 'marble': ('marble_01', 3.2, lin('#ded7ca'), .12, .06, .05, (1.2, 1.2, 0, .001)), 'stone': ('marble_01', 2.6, lin('#a89c8b'), .35, .12, .08, (.6, .6, 0, .002)), 'carpet': ('poly_wool_herringbone', .5, lin('#b3a795'), .95, .5, .1, None), 'concrete': ('concrete_floor_worn_001', 3, None, None, .3, .15, None)}.get(k[1])
        if a: pbr(m, a[0], a[1], a[2], a[3], a[4], a[5], a[6])
    elif n.startswith('facade_'):
        a = {'render': ('white_stucco', 1.6, .85, .25, None), 'stucco': ('white_stucco', 1.2, .9, .6, None), 'brick': ('red_brick_03', 1.6, None, .8, None), 'stone': ('large_sandstone_blocks', 2.4, None, .8, None), 'wood': ('brown_planks_03', 1.6, .6, .5, None), 'board': ('exterior_wall_cladding', 2, .7, .6, None), 'travertine': ('marble_01', 2.2, .55, .2, (1.2, .3, .37, .0015)), 'concrete': ('concrete_floor_02', 2.6, .8, .3, (1.2, 2.4, 0, .003))}.get(k[1], ('white_stucco', 1.6, .85, .25, None)); pbr(m, a[0], a[1], col, a[2], a[3], .1, a[4])
    elif n.startswith('tile_'): pbr(m, 'marble_01', 2.6, lin(k[1]), .16, .05, .05, (.6, 1.2, 0, .0015))
    elif n == 'mat_wet': pbr(m, 'marble_01', 2.6, lin(STY.get('tileColor') or X.get('design', {}).get('tile', '#cbbfac')), .16, .05, .05, (.6, 1.2, 0, .0015))
    elif n == 'mat_INT': pbr(m, 'white_stucco', 2.5, lin(STY.get('interiorWall') or X.get('design', {}).get('wall', '#ece4d8')), .9, .05, .03)
    elif n in ('mat_slabMat', 'mat_TOPC'): flat(m, lin('#e6e1d8'), .9)
    elif n == 'mat_stairMat': pbr(m, 'marble_01', 2.6, lin('#ddd5c8'), .2, .05, .05, bevel=.006)
    elif n == 'mat_frameMat': flat(m, lin(STY.get('frameColor', '#26282c')), .35, .4, .003)
    elif n == 'mat_grassMat': pbr(m, 'leafy_grass', 2.4, lin('#6f7d4a'), .95, .8, .3)
    elif n in ('mat_glass', 'mat_winGlass'): glazing(m)
    elif n == 'mat_MIRRORM': flat(m, (.9, .92, .92), .02, 1)
    elif n in ('mat_LEDM', 'mat_DLM', 'mat_CRYSTM', 'mat_BULBM', 'mat_SHADEM', 'keep_GLOWM'):
        EMIT[m.name] = {'mat_LEDM': (6, 14), 'mat_DLM': (6, 10), 'mat_CRYSTM': (.6, 4), 'mat_BULBM': (1, 12), 'mat_SHADEM': (1.6, 5), 'keep_GLOWM': (.4, 5)}[n]
        if n != 'keep_GLOWM': flat(m, (.9, .86, .78), .3, 0, 0, ((1, .78, .5), 1))
    elif n == 'ground_asphalt': pbr(m, 'asphalt_02', 5, None, None, .6, .2)
    elif n == 'ground_stone': pbr(m, 'marble_01', 2.6, lin('#9c9384'), .7, .3, .12, (.6, .6, 0, .003))
    elif n == 'ground_pave': pbr(m, 'concrete_pavement', 2.4, lin('#a8a196'), None, .6, .12)
    elif n.startswith('c_') and col:
        b = next((q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'), None) if m.use_nodes else None; ro = b.inputs['Roughness'].default_value if b else .7; me = b.inputs['Metallic'].default_value if b else 0
        r, g, bl = (int(hx[i:i + 2], 16) / 255 for i in (1, 3, 5)); hi, lo = max(r, g, bl), min(r, g, bl); sat = (hi - lo) / max(hi, .01)
        if me < .1 and ro <= .93 and r > g > bl and .25 < sat < .68 and .22 < hi < .8: pbr(m, 'oak_veneer_01', 2.4, calm(col), .45, .12, .06, bevel=.004)   # browns are timber
        elif me < .1 and ro > .9: pbr(m, 'poly_wool_herringbone', .35, col, .95, .5, .06, bevel=.008)   # matt colours are cloth
        else: flat(m, col, ro, me, .004)

bpy.ops.import_scene.gltf(filepath=PH + '/house.glb')
for m in list(bpy.data.materials): skin(m)
top = {o.name.split('.')[0]: o for o in O if o.type == 'EMPTY' and o.name.split('.')[0] in ['site', 'ground'] + [f'{a}{i}' for a in ('floor', 'roof') for i in range(len(X['floors']))]}
kids = lambda o: [c for c in o.children_recursive]
def group(o):
    while o:
        n = o.name.split('.')[0]
        if n in top or n == 'nb': return n
        o = o.parent
PART = {}
for o in list(O): PART.setdefault(group(o) or 'other', []).append(o)
TPOS = [(t, t.matrix_world.translation.copy(), t.matrix_world.to_scale().x) for t in O if t.name.split('.')[0] == 'tree' and t.type == 'EMPTY']; TKID = {c for t, _, _ in TPOS for c in t.children_recursive}
def item(o):
    while o:
        if o.name[:3] == 'it_': return o.name.split('.')[0]
        o = o.parent
ITEM = {o.name: (lambda n: None if n and re.match(r'it_(picture|mirror|towels|runnerMat|bathMat)', n) else n)(item(o)) for o in O if o.type == 'MESH'}; GROW = {'mat_INT', 'mat_TOPC', 'mat_slabMat'}
RN = random.Random(7); MW = {o: o.matrix_world.copy() for o in O if o.type == 'MESH'}
for o, mw in MW.items():   # bake positions (box projection reads object space) and shave a different hair off every part (walls and ceilings grow instead, so no joints open), so no two faces lie in the same plane
    if o.data.users > 1: o.data = o.data.copy()
    me = o.data; me.transform(mw); o.parent = None; o.matrix_world.identity(); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
    if len(v) <= 24: a, b = v.min(0), v.max(0); c, h = (a + b) / 2, (b - a) / 2; e = RN.uniform(.0003, .003) * (-1 if me.materials and me.materials[0] and (me.materials[0].name.split('.')[0] in GROW or me.materials[0].name[:6] == 'floor_') else 1); v = c + (v - c) * np.where(h > .006, 1 - e / np.maximum(h, .006), 1); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.update()
# real trees in place of the simple ones
random.seed(4); before = set(O); bpy.ops.import_scene.gltf(filepath=CACHE + '/mod/tree_small_02/tree_small_02.gltf'); tc = bpy.data.collections.new('tree'); new = [o for o in O if o not in before]; TH = max((o.matrix_world @ Vector(c)).z for o in new if o.type == 'MESH' for c in o.bound_box)
for o in new: [c.objects.unlink(o) for c in o.users_collection]; tc.objects.link(o)
TREES = []; ST_ = X['site']; inplot = lambda p, m=0: ST_ and ST_['x0'] - m < p.x < ST_['x1'] + m and -ST_['z1'] - m < p.y < -ST_['z0'] + m
for g_ in PART: PART[g_] = [o for o in PART[g_] if o not in TKID]
for c in TKID: O.remove(c)
for t, p, sc in TPOS:
    k = 4.6 * sc / TH
    e = O.new('t', None); e.instance_type = 'COLLECTION'; e.instance_collection = tc; e.scale = (k, k, k * random.uniform(.95, 1.1)); e.rotation_euler = (0, 0, random.uniform(0, 6.28)); e.location = (p.x, p.y, 0); S.collection.objects.link(e); TREES.append((e, bool(inplot(p))))
far = max((o for o in PART.get('ground', []) if o.type == 'MESH'), key=lambda o: o.dimensions.x * o.dimensions.y, default=None)
if far: m = bpy.data.materials.new('far'); pbr(m, 'leafy_grass', 3, lin('#6f7550'), .95, .4, .4); far.data = far.data.copy(); far.data.materials.clear(); far.data.materials.append(m)

# ---------- light
def sky(name, tex, strength, az, seen=0, tint=(1, 1, 1)):   # seen: how much brighter the sky itself looks than the light it gives
    w = bpy.data.worlds.new(name); w.use_nodes = True; N = w.node_tree.nodes; K = w.node_tree.links; e = N.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(f'{CACHE}/tex/{tex}.hdr'); W, H = e.image.size; px = np.empty(W * H * 4, np.float32); e.image.pixels.foreach_get(px); L = px.reshape(H, W, 4)[:, :, :3].sum(2); iy, ix = np.unravel_index(L.argmax(), L.shape)
    mp = N.new('ShaderNodeMapping'); tx = N.new('ShaderNodeTexCoord'); K.new(tx.outputs['Generated'], mp.inputs[0]); K.new(mp.outputs[0], e.inputs[0]); tn = N.new('ShaderNodeVectorMath'); tn.operation = 'MULTIPLY'; tn.inputs[1].default_value = tint; K.new(e.outputs[0], tn.inputs[0]); K.new(tn.outputs[0], N['Background'].inputs[0]); lp = N.new('ShaderNodeLightPath'); ma = N.new('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = strength * seen; ma.inputs[2].default_value = strength; K.new(lp.outputs['Is Camera Ray'], ma.inputs[0]); K.new(ma.outputs[0], N['Background'].inputs[1]); mp.inputs['Rotation'].default_value = (0, 0, math.pi - (ix + .5) / W * 2 * math.pi - az); return w
F = B((X['front'][0], 0, X['front'][1])); FA = math.atan2(F.y, F.x)   # the sun stands over the front right corner
DAY = sky('day', 'kloofendal_48d_partly_cloudy_puresky', .9, FA + .75, .9); DUSK = sky('dusk', 'qwantani_dusk_2_puresky', .5, FA + .9, tint=(.8, 1.04, 1.12)); LAMPS = []
for r in X['rooms']:   # one soft ceiling light a room
    if r['open'] or r['void']: continue
    w, d = r['x1'] - r['x0'], r['z1'] - r['z0']
    if w * d < 1.2: continue
    l = bpy.data.lights.new('l', 'AREA'); l.shape = 'RECTANGLE'; l.size = w * .55; l.size_y = d * .55; l.color = (1, .92, .82); l['p'] = w * d; o = O.new('l', l); o.location = B(((r['x0'] + r['x1']) / 2, r['top'] - (.2 if X.get('design', {}).get('ceiling') == 'tray' and min(w, d) > 2.7 else .08), (r['z0'] + r['z1']) / 2)); o.visible_camera = o.visible_glossy = False; S.collection.objects.link(o); LAMPS.append(o)
    if X.get('design', {}).get('ceiling') == 'tray' and min(w, d) > 2.7 and r['type'] not in ('kitchen', 'bathroom', 'hall', 'closet', 'laundry'):   # hidden light washing the raised ceiling
        l = bpy.data.lights.new('up', 'AREA'); l.shape = 'RECTANGLE'; l.size = w * .6; l.size_y = d * .6; l.color = (1, .86, .68); l['p'] = w * d * .14; o = O.new('up', l); o.location = B(((r['x0'] + r['x1']) / 2, r['top'] - .45, (r['z0'] + r['z1']) / 2)); o.rotation_euler = (math.pi, 0, 0); o.visible_camera = o.visible_glossy = False; S.collection.objects.link(o); LAMPS.append(o)
SUN = bpy.data.lights.new('sun', 'SUN'); SUN.angle = .009; SUN.color = (1, .93, .82); so = O.new('sun', SUN); so.rotation_euler = Vector((-math.cos(FA + .75), -math.sin(FA + .75), -1.05)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(so)
def light(mode):
    dusk = mode == 'dusk'; SUN.energy = 0 if dusk else 4.5; S.world = DUSK if dusk else DAY
    for l in LAMPS: l.data.energy = l.data['p'] * (9 if dusk else 3.5)
    for n, e in EMIT.items():
        for q in bpy.data.materials[n].node_tree.nodes:
            if q.type == 'BSDF_PRINCIPLED': q.inputs['Emission Strength'].default_value = e[dusk]

def clear_view(side):   # leave the plot next door empty on the side the camera flies (+1 or -1), so the house is never hidden
    if not ST_: return
    fx, fz = X['front']; sx, sz = side * fz, -side * fx; cx, cz = (ST_['x0'] + ST_['x1']) / 2, (ST_['z0'] + ST_['z1']) / 2; hs = (abs(sx) * (ST_['x1'] - ST_['x0']) + abs(sz) * (ST_['z1'] - ST_['z0'])) / 2; hf = (abs(fx) * (ST_['x1'] - ST_['x0']) + abs(fz) * (ST_['z1'] - ST_['z0'])) / 2
    for o in PART.get('nb', []):
        if o.type != 'MESH': continue
        c = sum((Vector(q) for q in o.bound_box), Vector()) / 8; x, z = c.x - cx, -c.y - cz
        if x * sx + z * sz > hs - .3 and abs(x * fx + z * fz) < hf + 1.5: o.hide_render = True

# ---------- camera: upright walls (shift instead of tilt) and exposure measured from a small preview
cd = bpy.data.cameras.new('c'); C = O.new('c', cd); S.collection.objects.link(C); S.camera = C; cd.clip_start = .03; cd.clip_end = 3000; cd.sensor_width = 36
def aim(p, l, lens, upright=True):
    a, b = B(p), B(l); d = b - a; f = Vector((d.x, d.y, 0)); pitch = math.atan2(d.z, max(.01, f.length)); C.location = a; cd.type = 'PERSP'; cd.lens = lens; cd.shift_y = 0
    if upright and abs(pitch) < .45: d = f; cd.shift_y = math.tan(pitch) * lens / 36
    C.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
def shoot(file, w, h, spp, target=.42, ex=None, q=92):
    r = S.render; r.image_settings.file_format = 'PNG'; tmp = file + '.tmp.png'
    if ex is None:
        from PIL import Image
        ex = 0; r.resolution_x, r.resolution_y, S.cycles.samples = 160, max(8, round(160 * h / w)), 16; r.filepath = tmp
        for _ in range(3):
            S.view_settings.exposure = ex; bpy.ops.render.render(write_still=True); m = float((np.asarray(Image.open(tmp).convert('L')) / 255).mean())
            if abs(target - m) < .02: break
            ex = max(-3, min(5, ex + (target - m) * 6))
        os.remove(tmp)
    r.resolution_x, r.resolution_y, S.cycles.samples, S.view_settings.exposure = w, h, spp, ex; r.filepath = file; r.image_settings.file_format = 'JPEG' if file.endswith('.jpg') else 'PNG'; r.image_settings.quality = q; t = time.time(); bpy.ops.render.render(write_still=True); print('SHOT', os.path.basename(file), f'{time.time() - t:.0f}s', f'exposure {ex:+.1f}', flush=True); return ex

# ---------- where to stand: try the tour's stop, every corner and every wall, and keep the view that shows most of the room
def ray(o, d, far_=60):
    o = o.copy(); go = 0
    while True:
        ok, p, n, i, ob, _ = S.ray_cast(bpy.context.evaluated_depsgraph_get(), o, d, distance=far_ - go)
        if not ok: return far_, None, ''
        m = ob.material_slots[0].name if ob.material_slots else ''; go += (p - o).length
        if 'lass' not in m: return go, ob.name, m
        o = p + d * .01
def rects(name, fl=None): return [r for r in X['rooms'] if r['name'] == name and (fl is None or r['fi'] == fl)]
MAIN = __import__('re').compile('it_(bed|twin|bunk|sofa|lounge|dining|island|counter|bay|mihrab|prayerMat|toilet|vanity|desk|washer)')
def view(q):   # -> camera point, target, lens
    p0 = q['p'][:]; p0[1] -= .25; R_ = min(rects(q['name']), key=lambda r: abs(r['L'] + 1.6 - q['p'][1]), default=None); R_ = R_ and max(rects(q['name'], R_['fi']), key=lambda r: (r['x1'] - r['x0']) * (r['z1'] - r['z0']))
    if not R_: return p0, q['l'], 20
    if R_['open']:   # outdoors: step aside until no post or planter stands in the middle of the picture
        o, d = B(p0), B(q['l']) - B(p0); f = Vector((d.x, d.y, 0)).normalized(); s_ = Vector((f.y, -f.x, 0)); best = (-9, 0)
        for k in np.arange(-3, 3.1, .5):
            c = o + s_ * k; x, z = c.x, -c.y
            if k and not (R_['x0'] + .2 < x < R_['x1'] - .2 and R_['z0'] + .2 < z < R_['z1'] - .2) or k and ray(c, s_ * (1 if k > 0 else -1), .4)[0] < .4: continue
            D_ = [ray(c, (f + s_ * u + Vector((0, 0, v))).normalized())[0] for u in np.linspace(-.6, .6, 25) for v in (0, .15)]; sc = np.mean([min(q_, 8) for q_ in D_]) - 30 * np.mean([q_ < 3 for q_ in D_]) - .15 * abs(k)
            if sc > best[0]: best = (sc, k)
        k = s_ * best[1]; return [p0[0] + k.x, p0[1], p0[2] - k.y], [q['l'][0] + k.x, q['l'][1], q['l'][2] - k.y], 20
    x0, x1, z0, z1 = R_['x0'] + .38, R_['x1'] - .38, R_['z0'] + .38, R_['z1'] - .38; cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; TO = next(((k, *[(0, -1), (1, 0), (0, 1), (-1, 0)][s]) for want in ('bed', 'twin', 'mihrab', 'washer', 'toilet') for k, s in R_.get('face', []) if k == want), None); lens = 16 if min(x1 - x0, z1 - z0) < 2.2 else 19; y = R_['L'] + 1.45; best = None
    for i, (x, z) in enumerate([(p0[0], p0[2])] + [(a, b) for a in (x0, cx, x1) for b in (z0, cz, z1) if (a, b) != (cx, cz)]):
        p = [x, y, z]; l = q['l'] if i == 0 else [cx + (cx - x) * .35, R_['L'] + 1.02, cz + (cz - z) * .35]; o = B(p); d = B(l) - o; f = Vector((d.x, d.y, 0)).normalized(); s_ = Vector((f.y, -f.x, 0)); seen, cutoff, near, win, n, far, face = {}, {}, 0, 0, 0, 0, 0
        if i and min(ray(o, Vector((math.cos(a), math.sin(a), 0)), 1)[0] for a in np.arange(0, 6.2, .785)) < .28: continue
        for u in np.linspace(-.92, .92, 27):
            for v in np.linspace(-.95, .7, 13):
                dist, ob, m = ray(o, (f + s_ * u * 18 / lens + Vector((0, 0, v * 10.1 / lens + d.z / max(.5, (d - Vector((0, 0, d.z))).length)))).normalized()); w_ = 1.35 - .9 * u * u; n += w_; near += w_ * (dist < 1.15) + .9 * (abs(u) > .55 and dist < 2.4 and v < .3); far += w_ * min(dist, 9); face += dist < .75
                it = ITEM.get(ob or ''); win += w_ * (dist > 25 or ob is None)
                if it: seen[it] = seen.get(it, 0) + w_; u * u > .8 and cutoff.__setitem__(it, cutoff.get(it, 0) + w_)
        sc = sum(math.sqrt(min(max(0, c - 4 * cutoff.get(k, 0)) / n, .14)) * (1.6 if MAIN.match(k) else 1) for k, c in seen.items()) + .5 * math.sqrt(min(win / n, .1)) - 1.6 * near / n - 4 * face / 351 + (0 if any(MAIN.match(k) for k in R_.get('kinds', []) or seen) else (.5 if R_['type'] == 'hall' else .16) * far / n) + (.1 if i == 0 else 0) + (.4 * (f.x * TO[1] - f.y * TO[2]) if TO else 0)
        if best is None or sc > best[0]: best = (sc, p, l)
    return best[1], best[2], lens
def stand(q):   # for a 360 picture: the clearest spot near the middle of the room
    R_ = min(rects(q['name']), key=lambda r: abs(r['L'] + 1.6 - q['p'][1]), default=None)
    if not R_ or R_['open']: return q['p']
    R_ = max(rects(q['name'], R_['fi']), key=lambda r: (r['x1'] - r['x0']) * (r['z1'] - r['z0'])); cx, cz = (R_['x0'] + R_['x1']) / 2, (R_['z0'] + R_['z1']) / 2; y = R_['L'] + 1.5; best = (-9, q['p'])
    for x in np.arange(R_['x0'] + .35, R_['x1'] - .3, .3):
        for z in np.arange(R_['z0'] + .35, R_['z1'] - .3, .3):
            p = B((x, y, z)); d, ob, m = ray(p, Vector((0, 0, -1)), 3)
            if d < 1.42: continue
            c = min(ray(p - Vector((0, 0, h)), Vector((math.cos(a), math.sin(a), 0)), 1.2)[0] for a in np.arange(0, 6.2, .785) for h in (0, .8)); s_ = c - .22 * math.hypot(x - cx, z - cz)
            if s_ > best[0]: best = (s_, [float(x), y, float(z)])
    return best[1]
