"""Bakes the evening light of the photoreal scene into the 3D walk, so phones show real light and shadow.
usage: python bake.py <project> [--draft] [--size 2048] [--spp 192] [--only f0,t0,...]      then: node bake_pack.cjs <project>
Writes photo/bake/: one raw geometry file per part (f0.. floors, t0.. ceilings and roofs, site, nb), light atlases, textures."""
import argparse, hashlib, json, math, os, re, sys, time
a = argparse.ArgumentParser(); a.add_argument('dir'); a.add_argument('--draft', action='store_true'); a.add_argument('--size', type=int, default=2048); a.add_argument('--spp', type=int, default=128); a.add_argument('--only'); a.add_argument('--corners', action='store_true', help='furniture light only; keep the atlases'); A = a.parse_args()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene import *
import bmesh
from PIL import Image
if A.draft: A.size, A.spp = 1024, 24
OUT = f'{PH}/bake'; os.makedirs(OUT + '/tex', exist_ok=True); light('dusk'); NF = len(X['floors']); [setattr(o, 'hide_render', False) for o in PART.get('nb', [])]; T0 = time.time(); say = lambda *s: print('BAKE', f'{time.time() - T0:.0f}s', *s, flush=True)

# ---------- what each material becomes in the browser: kind~name~texture, a colour, and how the texture repeats in metres
def srgb(v): v = np.clip(v, 0, 1); return np.where(v < .0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - .055)
def unsrgb(v): return np.where(v < .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
def veins(c):   # a veined slab that repeats without a seam
    n = 512; r = np.random.default_rng(3); f = np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(n)[None] ** 2; out = np.ones((n, n))
    for p, w, k in ((1.9, .10, .74), (1.5, .07, .88)):
        q = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) / (f + 2e-5) ** (p / 2)).real; q /= q.std(); out *= 1 - (1 - k) * np.exp(-(q / w) ** 2)
    return np.clip(out[:, :, None] * np.array(c), 0, 1)
TEXD = {}
def save(name, arr, q=82):
    if name not in TEXD: Image.fromarray((srgb(arr) * 255 + .5).astype(np.uint8)).save(f'{OUT}/tex/{name}.webp', quality=q); TEXD[name] = 1
    return name
def describe(m):
    n = re.sub(r'\.\d{3}$', '', m.name); N = m.node_tree.nodes if m.use_nodes else []; b = next((q for q in N if q.type == 'BSDF_PRINCIPLED'), None); col = list(b.inputs['Base Color'].default_value)[:3] if b else [.6, .6, .6]; ro = b.inputs['Roughness'].default_value if b else .7; me = b.inputs['Metallic'].default_value if b else 0
    d = dict(kind='std', name=re.sub(r'[~]', '', n)[:28], tex='', color=col, rough=ro, metal=me, size=None)
    if n in ('mat_glass', 'mat_winGlass'): d.update(kind='glass', name='winGlass' if n == 'mat_winGlass' else 'glassin'); return d
    if n == 'mat_MIRRORM': d.update(kind='mirror'); return d
    if n in ('mat_LEDM', 'mat_DLM', 'mat_BULBM', 'mat_CRYSTM'): d.update(kind='emit', name='led', color=[1, .8, .55]); return d
    if n == 'mat_SHADEM': d.update(kind='emit', name='shade', color=[1, .86, .68]); return d
    if n == 'mat_TOPC': d.update(kind='cap'); return d
    if n == 'mat_INT': d['name'] = 'INT'
    im = [q for q in N if q.type == 'TEX_IMAGE' and q.image and q.image.colorspace_settings.name == 'sRGB']
    if n.startswith('keep_GLOWM'): d.update(kind='emit', name='glow')
    if any(q.type == 'TEX_NOISE' for q in N) and not im:   # veined stone
        v = next(q for q in N if q.type == 'VECT_MATH' and not q.inputs[1].is_linked); c = list(v.inputs[1].default_value); k = 'slab_' + hashlib.md5(str([round(x, 2) for x in c]).encode()).hexdigest()[:6]; d.update(tex=save('r32_' + k, veins(c)), color=[1, 1, 1], size=(2.4, 2.4)); return d
    if not im: return d
    t = next((q for q in im if q.projection == 'BOX'), None)
    if t is None:   # a model or picture with its own mapping
        i = im[0].image; k = re.sub(r'\W', '_', i.name)[:30] + '_' + hashlib.md5(i.packed_file.data if i.packed_file else i.name.encode()).hexdigest()[:6]   # by content: exports number their pictures afresh, and floors can be baked from different ones
        if k not in TEXD:
            w, h = i.size; px = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(px); px = px.reshape(h, w, 4)[::-1]; z = Image.fromarray((np.clip(px[:, :, :3], 0, 1) * 255).astype(np.uint8)); z.thumbnail((512, 512) if max(w, h) <= 1024 else (1024, 1024)); alpha = px[:, :, 3].min() < .5
            if alpha: z = z.convert('RGBA'); z.putalpha(Image.fromarray((px[:, :, 3] * 255).astype(np.uint8)).resize(z.size))
            z.save(f'{OUT}/tex/{k}.webp', quality=80); TEXD[k] = 2 if alpha else 1
        fac = b.inputs['Base Color'].is_linked if b else True; d.update(tex=k, color=[1, 1, 1] if fac else col, kind='leaf' if TEXD[k] == 2 else d['kind'], size='uv'); return d
    name = os.path.basename(t.image.filepath).rsplit('_', 1)[0]; mp = next(q for q in N if q.type == 'MAPPING'); size = 1 / mp.inputs['Scale'].default_value[0]; mix = [q for q in N if q.type == 'MIX' and q.data_type == 'RGBA' and q.blend_type == 'MULTIPLY' and not q.inputs[7].is_linked]; k = np.array(mix[0].inputs[7].default_value[:3]) if mix else np.ones(3); br = next((q for q in N if q.type == 'TEX_BRICK'), None)
    if name == 'white_stucco' and not br: d.update(color=[float(min(1, v)) for v in k * np.array(MEAN[name])]); return d
    key = 'r32_' + name + '_' + hashlib.md5(str([round(float(x), 2) for x in k] + [round(size, 2), br and round(br.inputs['Brick Width'].default_value, 2)]).encode()).hexdigest()[:6]
    if key not in TEXD:
        src = Image.open(f'{CACHE}/tex/{name}_d.jpg').convert('RGB')
        if br:   # cut the joints into one repeat of the tiling
            w, hh = br.inputs['Brick Width'].default_value, br.inputs['Row Height'].default_value; off = br.offset; W, H_ = w * max(1, round(size / w)), hh * 2 * max(1, round(size / (2 * hh))); pw = 1024; ph = max(64, round(pw * H_ / W)); z = np.asarray(src.resize((pw, ph), Image.LANCZOS)) / 255.; z = unsrgb(z) * k; rr = np.random.default_rng(5); R_ = round(H_ / hh); rows = np.arange(ph) * R_ // ph; jx = max(1.2, br.inputs['Mortar Size'].default_value * 2 / W * pw)
            for r_ in range(R_):
                sel = rows == r_; o = (off * pw * w / W) if r_ % 2 else 0; cn = round(W / w)
                for c_ in range(cn): x0 = int(o + c_ * pw / cn) % pw; idx = (np.arange(int(pw / cn)) + x0) % pw; z[np.ix_(np.where(sel)[0], idx)] *= rr.uniform(.9, 1); z[np.ix_(np.where(sel)[0], [(x0 + i) % pw for i in range(round(jx))])] *= .62
                z[np.where(sel)[0][:round(max(1.2, br.inputs['Mortar Size'].default_value * 2 / H_ * ph))]] *= .62
            size = (W, H_)
        else: z = unsrgb(np.asarray(src.resize((1024, 1024) if size > 1.5 else (512, 512), Image.LANCZOS)) / 255.) * k; size = (size, size)
        save(key, np.clip(z, 0, 1)); TEXD[key] = ('s', size)
    d.update(tex=key, color=[1, 1, 1], size=TEXD[key][1]); return d
DESC = {}; desc = lambda m: DESC.setdefault(m.name, describe(m))

# ---------- the evening sky as seen from the roof (its middle looks along +x)
if not os.path.exists(f'{OUT}/tex/sky.webp'):
    vis = [o for o in O if o.type in ('MESH', 'EMPTY') and not o.hide_render]; [setattr(o, 'hide_render', True) for o in vis]; C.location = (0, 0, 20); cd.type = 'PANO'; cd.panorama_type = 'EQUIRECTANGULAR'; C.rotation_euler = Vector((1, 0, 0)).to_track_quat('-Z', 'Y').to_euler()
    shoot(f'{OUT}/sky.jpg', 2048, 1024, 12, .34); Image.open(f'{OUT}/sky.jpg').save(f'{OUT}/tex/sky.webp', quality=80); cd.type = 'PERSP'; [setattr(o, 'hide_render', False) for o in vis]; say('sky')

# ---------- join each part into two meshes: large plain surfaces (light atlas) and detail (light per corner)
S.cycles.use_denoising = False; S.render.use_persistent_data = False   # kept scene data would leave the separate pieces in place and block the light
def joined(name, objs, big):
    dup = []
    for o in objs:
        me = o.data.copy(); c = O.new(name, me); S.collection.objects.link(c); dup.append(c)
        if len(me.polygons) > 3500: q = c.modifiers.new('d', 'DECIMATE'); q.ratio = 3500 / len(me.polygons); me = bpy.data.meshes.new_from_object(c.evaluated_get(bpy.context.evaluated_depsgraph_get())); c.modifiers.clear(); c.data = me
        if big and len(me.polygons) > 1:   # rectangles, not triangles: fewer seams in the light (never larger faces: a ring of skirting would close into a lid over the floor)
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0004); bmesh.ops.join_triangles(bm, faces=[f for f in bm.faces if len(f.verts) == 3], cmp_seam=False, cmp_sharp=False, cmp_uvs=True, cmp_vcols=False, cmp_materials=True, angle_face_threshold=.01, angle_shape_threshold=.1); len(bm.faces) > 5 and bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            for f in bm.faces: f.smooth = False
            bm.to_mesh(me); bm.free(); q = me.attributes.get('custom_normal'); q and me.attributes.remove(q)
        for l in me.uv_layers: l.name = 'src'; break
        if not me.uv_layers: me.uv_layers.new(name='src')
        while len(me.uv_layers) > 1: me.uv_layers.remove(me.uv_layers[-1])
        for s_ in c.material_slots: s_.link = 'DATA'
    bpy.ops.object.select_all(action='DESELECT'); [c.select_set(True) for c in dup]; bpy.context.view_layer.objects.active = dup[0]
    if len(dup) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name
    if not big:   # long thin faces need corners along them to hold a change of light
        bm = bmesh.new(); bm.from_mesh(o.data)
        for _ in range(3):
            E_ = [e for e in bm.edges if e.calc_length() > .8]
            if not E_ or len(bm.faces) > 900000: break
            bmesh.ops.subdivide_edges(bm, edges=E_, cuts=1, use_grid_fill=True)
        bm.to_mesh(o.data); bm.free()
    return o
def is_big(o):
    d = sorted(o.dimensions); n = len(o.data.polygons)
    if d[1] < .25 or d[2] < .4 or n > 400: return False
    return (n <= 60 or sum(p.area for p in o.data.polygons) / n > .02) and not any(s.material and desc(s.material)['kind'] in ('leaf', 'mirror', 'glass', 'emit') for s in o.material_slots)
GROUPS = [(f'f{i}', f'floor{i}', f'A{i}') for i in range(NF)] + [(f't{i}', f'roof{i}', f'A{i}') for i in range(NF)] + [('site', 'site', f'A{NF}'), ('ground', 'ground', f'A{NF}'), ('nb', 'nb', f'A{NF}')]
parts = []; atlas = {}
for part, g, at in GROUPS:
    if A.draft and A.only and part[1:] not in [q[1:] for q in A.only.split(',')]: [setattr(o, 'hide_render', part[0] == 'n') for o in PART.get(g, []) if o.type == 'MESH']; continue   # a quick look at one floor
    L = [o for o in PART.get(g, []) if o.type == 'MESH' and o.name in S.objects and len(o.data.polygons)]
    B_ = [o for o in L if is_big(o)]; D_ = [o for o in L if o not in set(B_)]
    for o in L: o.hide_render = True; o.hide_set(True)
    for big, ls in ((1, B_), (0, D_)):
        if ls: j = joined(f'{part}_{big}', ls, big); parts.append([part, big, at, j]); big and atlas.setdefault(at, []).append(j)
    say(part, len(B_), 'large', len(D_), 'detail')

if A.only and not A.corners: w_ = A.only.split(','); at_ = {p[2] for p in parts if p[0] in w_}; A.only = ','.join(dict.fromkeys(w_ + [p[0] for p in parts if p[2] in at_]))   # parts that share a light atlas are laid out together: writing only one leaves the others reading the old layout

# ---------- light atlases
for m in bpy.data.materials:   # bare metal has no diffuse light to bake: treat it as paint while baking (its look was noted above)
    desc(m) if m.use_nodes else 0
    for q in (m.node_tree.nodes if m.use_nodes else []):
        if q.type == 'BSDF_PRINCIPLED': [q.inputs['Metallic'].links and m.node_tree.links.remove(l) for l in list(q.inputs['Metallic'].links)]; q.inputs['Metallic'].default_value = 0
def arrays(me):
    g = lambda c, k, n, t=np.float32: (lambda z: (c.foreach_get(k, z), z)[1])(np.empty(n, t)); nl, np_ = len(me.loops), len(me.polygons); lv = g(me.loops, 'vertex_index', nl, np.int32); co = g(me.vertices, 'co', len(me.vertices) * 3).reshape(-1, 3); nr = g(me.corner_normals, 'vector', nl * 3).reshape(-1, 3); fn = g(me.polygons, 'normal', np_ * 3).reshape(-1, 3); lt = g(me.polygons, 'loop_total', np_, np.int32); f = np.repeat(np.arange(np_), lt); return lv, co, nr, fn, lt, f
def corner_light(o):
    v = one_side(o, 1); w = one_side(o, -1) if v.max(1).min() < 1e-4 else v; return np.where(v.max(1, keepdims=True) < 1e-4, w, v)
def one_side(o, way):   # light at every corner, measured a little inside its face and above it, where no neighbour touches
    me = o.data; lv, co, nr, fn, lt, f = arrays(me); P_ = co[lv]; cen = np.zeros((len(lt), 3)); np.add.at(cen, f, P_); cen /= lt[:, None]; d = cen[f] - P_; L_ = np.linalg.norm(d, axis=1, keepdims=True); side = np.sign((nr * fn[f]).sum(1, keepdims=True)); side[side == 0] = 1; side = side * way; N_ = nr * way
    Q = P_ + d * np.minimum(.22, .05 / np.maximum(L_, 1e-5)) + N_ * .004; r = bpy.data.meshes.new('recv'); r.vertices.add(len(Q)); r.vertices.foreach_set('co', Q.astype(np.float32).ravel()); r.loops.add(len(Q)); st = np.concatenate([[0], np.cumsum(lt)[:-1]]); ix = np.arange(len(Q)); neg = side[:, 0] < 0
    rev = st[f] + lt[f] - 1 - (ix - st[f]); ix = np.where(neg[st][f], rev, ix); r.loops.foreach_set('vertex_index', ix.astype(np.int32)); r.polygons.add(len(lt)); r.polygons.foreach_set('loop_start', st.astype(np.int32)); r.update(calc_edges=True); r.polygons.foreach_set('use_smooth', np.ones(len(lt), bool)); r.normals_split_custom_set(N_[ix].astype(np.float32)); g_ = bpy.data.materials.get('recv') or bpy.data.materials.new('recv'); flat(g_, (.7, .7, .7), .9); r.materials.append(g_)
    q = O.new('recv', r); S.collection.objects.link(q); [setattr(q, k, False) for k in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow', 'visible_volume_scatter')]; c = r.color_attributes.new('L', 'FLOAT_COLOR', 'CORNER'); r.color_attributes.active_color = c; pick_only(q); target([q], bpy.data.images.get('none') or bpy.data.images.new('none', 8, 8)); bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='VERTEX_COLORS')
    v = np.empty(len(ix) * 4, np.float32); c.data.foreach_get('color', v); v = v.reshape(-1, 4)[:, :3]; out = np.empty_like(v); out[ix] = v; O.remove(q); bpy.data.meshes.remove(r)
    key = np.concatenate([co[lv].round(3), N_.round(1)], 1).astype(np.float32); _, k_ = np.unique(key, axis=0, return_inverse=True); k_ = k_.ravel(); n = np.bincount(k_); m_ = np.stack([np.bincount(k_, np.minimum(out[:, i], 20)) for i in range(3)], 1) / n[:, None]; return m_[k_]   # corners that share a smooth surface share their light
def pick_only(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
def pad(px, n=16):   # spread each piece past its edge, only into empty space: Blender's own margin paints over the neighbours
    full = px[:, :, 0] >= 0; px = np.where(full[:, :, None], px, 0)
    for _ in range(n):
        s_ = np.zeros_like(px); c = np.zeros(full.shape, np.float32)
        for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)): f = np.roll(full, d, ax); s_ += np.roll(px, d, ax) * f[:, :, None]; c += f
        new = ~full & (c > 0); px[new] = s_[new] / c[new][:, None]; full |= new
    px[:, :, 3] = 1; return px
def calm(a, r=3, k=.1):   # grain the denoiser took for texture: average it where the light barely varies, leave edges alone
    def box(z):
        for ax in (0, 1): z = sum(np.roll(z, d, ax) for d in range(-r, r + 1)) / (2 * r + 1)
        return z
    for _ in range(2): m = box(a); v = np.maximum(box(a * a) - m * m, 0); a = m + np.maximum(v - (k * m) ** 2, 0) / np.maximum(v, 1e-9) * (a - m)
    return a
def heal(im, n=28):   # black strips are surface buried under walls and furniture: let the light beside them run in, so no dark line shows at a joint
    a_ = np.asarray(im).astype(np.float32); full = a_.max(2) > 5
    for _ in range(n):
        s_ = np.zeros_like(a_); c = np.zeros(full.shape, np.float32)
        for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)): f = np.roll(full, d, ax); s_ += np.roll(a_, d, ax) * f[:, :, None]; c += f
        new = ~full & (c > 0); a_[new] = s_[new] / c[new][:, None]; full |= new
    return Image.fromarray((a_ + .5).astype(np.uint8))
def target(objs, img):
    for m in {s.material for o in objs for s in o.material_slots if s.material}:
        if not m.use_nodes: m.use_nodes = True
        N = m.node_tree.nodes; t = N.get('BAKE') or N.new('ShaderNodeTexImage'); t.name = 'BAKE'; t.image = img; N.active = t
        for q in N: q.select = q == t
def denoise(px, n):
    im = bpy.data.images.new('dn', n, n, float_buffer=True); im.pixels.foreach_set(px.ravel()); im.update(); sc = bpy.data.scenes.new('dn'); sc.use_nodes = True; T_ = sc.node_tree; T_.nodes.clear(); i = T_.nodes.new('CompositorNodeImage'); i.image = im; d = T_.nodes.new('CompositorNodeDenoise'); c = T_.nodes.new('CompositorNodeComposite'); v = T_.nodes.new('CompositorNodeViewer'); T_.links.new(i.outputs[0], d.inputs[0]); T_.links.new(d.outputs[0], c.inputs[0]); sc.render.resolution_x = sc.render.resolution_y = n; sc.render.resolution_percentage = 100; sc.view_settings.view_transform = 'Raw'; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'; sc.render.filepath = f'{OUT}/dn.exr'; cm = bpy.data.objects.new('dnc', bpy.data.cameras.new('dnc')); sc.collection.objects.link(cm); sc.camera = cm
    bpy.ops.render.render(write_still=True, scene=sc.name); r = bpy.data.images.load(f'{OUT}/dn.exr'); out = np.empty(n * n * 4, np.float32); r.pixels.foreach_get(out); bpy.data.scenes.remove(sc); bpy.data.images.remove(r); return out.reshape(n, n, 4)
S.render.bake.use_pass_direct = S.render.bake.use_pass_indirect = True; S.render.bake.use_pass_color = False; S.cycles.samples = A.spp; code = lambda L_: np.clip(np.sqrt(np.maximum(L_, 0) * EXPO / 6), 0, 1); EXPO = None
RAW = {}
for at, objs in atlas.items():
    if A.corners: break
    if A.only and not any(p[0] in A.only.split(',') for p in parts if p[2] == at): continue
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]
    for o in objs: l = o.data.uv_layers.new(name='lm'); o.data.uv_layers.active = l; o.data.uv_layers['src'].active_render = True
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.1, island_margin=0, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, rotate_method='CARDINAL', scale=True, margin_method='FRACTION', margin=1.6 / A.size, shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT'); say(at, 'unwrapped')
    img = bpy.data.images.new(at, A.size, A.size, float_buffer=True); img.colorspace_settings.name = 'Non-Color'; img.pixels.foreach_set(np.full(A.size ** 2 * 4, -1, np.float32)); img.update(); target(objs, img)
    for i, o in enumerate(objs): pick_only(o); bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, use_clear=False, margin=0, target='IMAGE_TEXTURES')
    px = np.empty(A.size ** 2 * 4, np.float32); img.pixels.foreach_get(px); px = pad(px.reshape(A.size, A.size, 4)); RAW[at] = denoise(np.clip(px, 0, 60), A.size); say(at, 'baked', px[:, :, :3].mean())
# ---------- light per corner
S.cycles.samples = max(24, A.spp // 2); VL = {}
for part, big, at, o in parts:
    if big or A.only and part not in A.only.split(','): continue
    VL[part] = corner_light(o); say(part, 'corners', len(VL[part]))
# ---------- exposure: a lit room should sit where the photographs put it
if os.path.exists(f'{OUT}/expo.json') and A.only: EXPO = json.load(open(f'{OUT}/expo.json'))
else: z = np.concatenate([RAW[k][:, :, :3].max(2)[RAW[k][:, :, :3].max(2) > .002] for k in RAW if k != f'A{NF}']); EXPO = float(.66 / np.percentile(z, 80)); json.dump(EXPO, open(f'{OUT}/expo.json', 'w'))
say('exposure', EXPO)
for at, r in RAW.items(): heal(Image.fromarray((calm(code(r[::-1, :, :3])) * 255 + .5).astype(np.uint8))).save(f'{OUT}/tex/{at}.webp', quality=92)

# ---------- geometry
for part, big, at, o in parts:
    if A.only and part not in A.only.split(',') or A.corners and big: continue
    me = o.data; me.calc_loop_triangles(); nT = len(me.loop_triangles); g = lambda c, k, n, t=np.float32: (lambda z: (c.foreach_get(k, z), z)[1])(np.empty(n, t)); tl = g(me.loop_triangles, 'loops', nT * 3, np.int32); tm = g(me.loop_triangles, 'material_index', nT, np.int32); lv = g(me.loops, 'vertex_index', len(me.loops), np.int32); co = g(me.vertices, 'co', len(me.vertices) * 3).reshape(-1, 3); nr = g(me.corner_normals, 'vector', len(me.loops) * 3).reshape(-1, 3); uv = g(me.uv_layers['src'].data, 'uv', len(me.loops) * 2).reshape(-1, 2); lm = g(me.uv_layers['lm'].data, 'uv', len(me.loops) * 2).reshape(-1, 2) if big else code(VL[part])
    prims = []; blob = open(f'{OUT}/{part}_{big}.bin', 'wb'); pos = 0; slots = [s.material for s in o.material_slots]; same = {}
    for i, m in enumerate(slots): same.setdefault(json.dumps(desc(m)) if m else 'none', []).append(i)
    for key, ids in same.items():
        d = json.loads(key) if key != 'none' else dict(kind='std', name='none', tex='', color=[.7, .7, .7], rough=.8, metal=0, size=None); L = tl.reshape(-1, 3)[np.isin(tm, ids)].ravel()
        if not len(L): continue
        P_, N_ = co[lv[L]], nr[L]; T_ = uv[L]
        if d['tex'] and d['size'] != 'uv' and d['size']:
            tri = P_.reshape(-1, 3, 3); fn = np.abs(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])); ax = np.repeat(fn.argmax(1), 3); u = np.where(ax == 0, P_[:, 1], P_[:, 0]); w = np.where(ax == 2, P_[:, 1], P_[:, 2]); ce = lambda q, s_: (q / s_) - np.repeat(np.floor((q / s_).reshape(-1, 3).min(1)), 3); T_ = np.stack([ce(u, d['size'][0]), ce(w, d['size'][1])], 1) / 32
        elif not d['tex']: T_ = np.zeros_like(T_)
        Q = np.stack([P_[:, 0], P_[:, 2], -P_[:, 1]], 1); R = np.stack([N_[:, 0], N_[:, 2], -N_[:, 1]], 1); T_ = np.stack([T_[:, 0], T_[:, 1] if d['size'] not in (None, 'uv') else 1 - T_[:, 1]], 1); E_ = lm[L] if not big else np.stack([lm[L][:, 0], 1 - lm[L][:, 1]], 1); rows = np.concatenate([Q.round(4), R.round(2), T_.round(4), E_.round(4)], 1).astype(np.float32); un, ix = np.unique(rows, axis=0, return_inverse=True); ix = ix.ravel().astype(np.uint32)
        blob.write(un.tobytes()); blob.write(ix.tobytes()); prims.append(dict(mat=d, n=len(un), i=len(ix), at=pos, w=rows.shape[1])); pos += un.nbytes + ix.nbytes
    json.dump(dict(big=big, atlas=at, prims=prims), open(f'{OUT}/{part}_{big}.json', 'w')); say(part, big, sum(p['i'] for p in prims) // 3, 'triangles', len(prims), 'materials')
say('done', len(TEXD), 'textures')
import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lift.py'), DIR], check=True)   # dark lines along the joints
