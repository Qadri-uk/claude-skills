"""Photoreal pictures of the finished house.
usage: python render.py <project folder> stills|panos [day|dusk] [--w 1920] [--spp 160] [--only name,name] [--draft]
stills: outside views plus one picture of every room.  panos: a 360 degree picture of every room (open in any equirectangular viewer)."""
import os, re, sys
import argparse
a = argparse.ArgumentParser(); a.add_argument('dir'); a.add_argument('what', choices=['stills', 'panos']); a.add_argument('light', nargs='?', default='day'); a.add_argument('--w', type=int, default=1600); a.add_argument('--spp', type=int, default=64); a.add_argument('--only'); a.add_argument('--draft', action='store_true'); A = a.parse_args()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene import *
if A.draft: A.w, A.spp = 640, 32
slug = lambda s: re.sub(r'\W+', '-', s.lower()).strip('-'); pick = lambda n: not A.only or any(q in n for q in A.only.split(',')); out = f'{PH}/{A.what}'; os.makedirs(out, exist_ok=True); light(A.light)
n = 0; seen = {}
if A.what == 'stills':
    s = X['site'] or {}; W = [w for f in X['floors'] for w in f['walls']]; x0, x1, z0, z1 = min(w[0] for w in W), max(w[1] for w in W), min(w[4] for w in W), max(w[5] for w in W); H = max((o.matrix_world @ Vector(c)).z for g, L in PART.items() if g[:5] == 'floor' or g[:4] == 'roof' for o in L if o.type == 'MESH' for c in o.bound_box); cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; R = max(x1 - x0, z1 - z0, H * 1.25); fx, fz = X['front']; ang = math.atan2(fx, fz)
    def orbit(a_, dist, y, ly, lens): return ([cx + math.sin(ang + a_) * R * dist, y, cz + math.cos(ang + a_) * R * dist], [cx, ly, cz], lens)
    V = {'front': next(((q['p'], [cx, H * .4, cz], 22) for q in X['shots'] if q['sub'] == 'The frontage'), orbit(0, 1.9, 1.7, H * .42, 24)), 'corner': orbit(.36, 2.0, H * 1.05, H * .38, 30), 'aerial': orbit(.7, 2.3, H * 2.1, H * .3, 32), 'rear': orbit(2.5, 2.2, H * 1.3, H * .35, 30)}
    for k, (p, l, lens) in V.items():
        [setattr(o, 'hide_render', False) for o in PART.get('nb', [])]; k != 'front' and clear_view(1)
        if pick('outside-' + k): aim(p, l, lens, k == 'front'); shoot(f'{out}/outside-{k}-{A.light}.jpg', A.w, round(A.w * 9 / 16), A.spp, .52 if A.light == 'day' else .36); n += 1
    [setattr(o, 'hide_render', False) for o in PART.get('nb', [])]
    for q in X['shots']:
        k = slug(q['name']); seen[k] = seen.get(k, 0) + 1
        if not q['interior'] or seen[k] > 1 and abs(q['l'][1] - q['p'][1]) > 1: continue
        k += f'-{seen[k]}' if seen[k] > 1 else ''
        if not pick(k): continue
        aim(*view(q)); shoot(f'{out}/{k}.jpg', A.w, round(A.w * 9 / 16), A.spp, .5); n += 1
else:
    cd.type = 'PANO'; cd.panorama_type = 'EQUIRECTANGULAR'
    for q in X['shots']:
        k = slug(q['name'])
        if not q['interior'] or k in seen or not pick(k): continue
        seen[k] = 1; q['p'] = stand(q); aim(q['p'], q['l'], 20, False); cd.type = 'PANO'; d = B(q['l']) - B(q['p']); C.rotation_euler = Vector((d.x, d.y, 0)).to_track_quat('-Z', 'Y').to_euler(); shoot(f'{out}/{k}.jpg', A.w, A.w // 2, A.spp, .48); n += 1
print(n, 'pictures in', out, '- look at every one')
