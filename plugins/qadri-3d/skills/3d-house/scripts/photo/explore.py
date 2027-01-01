"""Pictures for the Explore page: the house turning at dusk, every floor opened up from above, and a 360 degree picture of each chosen room.
usage: python explore.py <project folder> [--draft] [--only hero,map,pano,<room id>] [--pano 3072]      needs photo/explore/data.json (explore.cjs init)
A run can be stopped and started again: pictures that exist are kept. Delete one to redo it."""
import argparse, os, sys
a = argparse.ArgumentParser(); a.add_argument('dir'); a.add_argument('--draft', action='store_true'); a.add_argument('--only'); a.add_argument('--pano', type=int, default=3072); A = a.parse_args()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene import *
import bmesh
OUT = f'{PH}/explore'; D = json.load(open(OUT + '/data.json')); C_ = D['C']; do = lambda *n: not A.only or any(q in n for q in A.only.split(',')); sp = 16 if A.draft else 32
for k in ('hero', 'map', 'pano'): os.makedirs(f'{OUT}/{k}', exist_ok=True)
for q in D['RM']:   # the clearest spot near the middle of each room, unless a position was given by hand
    if q.pop('auto', 0): q['p'] = [round(float(v), 2) for v in stand(dict(name=q['name'], p=q['p'], l=q['t']))]
json.dump(D, open(OUT + '/data.json', 'w'), indent=1)
def frame(p, t, fov, sx, sy): aim(p, t, 20.25 / 2 / math.tan(math.radians(fov) / 2), False); cd.shift_x = sx * 9 / 16; cd.shift_y = sy * 9 / 16
if do('hero'):
    light('dusk'); clear_view(1); clear_view(-1); fx, fz = X['front']
    for o in PART.get('nb', []):   # houses across the road would stand between the camera and the house
        if o.type == 'MESH' and ST_: c = sum((Vector(q) for q in o.bound_box), Vector()) / 8; o.hide_render |= (c.x - C_['t'][0]) * fx + (-c.y - C_['t'][2]) * fz > max(ST_['x1'] - ST_['x0'], ST_['z1'] - ST_['z0']) / 2 + 3
    for e, inside in TREES: e.hide_render = not inside and (e.location.x - C_['t'][0]) * fx + (-e.location.y - C_['t'][2]) * fz > 0   # nor may street trees
    def hero(i): g = math.radians(C_['a0'] + C_['span'] * i / (C_['n'] - 1)); frame([C_['t'][0] + C_['R'] * math.sin(g), C_['y'], C_['t'][2] + C_['R'] * math.cos(g)], C_['t'], 36, -.06, .05)
    hero(C_['rest']); ex = None
    for i in sorted(range(C_['n']), key=lambda i: abs(i - C_['rest'])):
        if A.draft and i not in (0, C_['rest'], C_['n'] - 1): continue
        f = f'{OUT}/hero/{i:02d}.jpg'
        if os.path.exists(f) and ex is not None: continue
        hero(i); ex = shoot(f, *((640, 360) if A.draft else (1280, 720)), sp - 8, .36, ex)
    for o in PART.get('nb', []): o.hide_render = False
    for e, _ in TREES: e.hide_render = False
light('day')
if do('map'):
    for i, F_ in enumerate(D['FL']):
        f = f'{OUT}/map/{i}.jpg'
        if os.path.exists(f): continue
        hid = [o for g, L in PART.items() for o in L if (g[:5] == 'floor' and int(g[5:]) > i or g[:4] == 'roof' and int(g[4:]) >= i or g == 'nb') and not o.hide_render]; [setattr(o, 'hide_render', True) for o in hid]
        cut = X['floors'][i]['L'] + X['floors'][i]['H']; keep = []   # slice off whatever rises past this floor's walls
        for g, L in PART.items():
            for o in L if g[:5] == 'floor' or g == 'site' else []:
                if o.type != 'MESH' or o.hide_render: continue
                z = [c[2] for c in o.bound_box]
                if min(z) > cut - .02: o.hide_render = True; hid.append(o)
                elif max(z) > cut + .02: b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, cut), plane_no=(0, 0, 1), clear_outer=True); keep.append((o, o.data)); o.data = o.data.copy(); b.to_mesh(o.data); b.free()
        frame([C_['mx'], F_['y'] + C_['up'], C_['mz'] + C_['back']], [C_['mx'], F_['y'], C_['mz']], 40, C_['msx'], 0); shoot(f, *((640, 360) if A.draft else (1920, 1080)), sp, .5); [setattr(o, 'hide_render', False) for o in hid]; [setattr(o, 'data', d) for o, d in keep]
cd.shift_x = 0
for q in D['RM']:
    f = f'{OUT}/pano/{q["id"]}.jpg'
    if os.path.exists(f) or not do('pano', q['id']): continue
    aim(q['p'], q['t'], 20, False); cd.type = 'PANO'; cd.panorama_type = 'EQUIRECTANGULAR'; d = B(q['t']) - B(q['p']); C.rotation_euler = Vector((d.x, d.y, 0)).to_track_quat('-Z', 'Y').to_euler(); w = 1024 if A.draft else A.pano; shoot(f, w, w // 2, sp - 4, .47)
print('EXPLORE pictures in', OUT, '- look at every one')
