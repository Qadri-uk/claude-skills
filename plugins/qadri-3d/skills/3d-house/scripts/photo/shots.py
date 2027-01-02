"""Pictures from cameras you choose.   usage: python shots.py <project> [--only a,b] [--draft] [--w 1600] [--spp 96]
Reads <project>/shots.json: {"name": {"p": [x, height, z], "l": [x, height, z], "lens": 18, "light": "dusk", "hide": ["roof0"]}} in metres; writes photo/shots/."""
import argparse, json, os, sys
a = argparse.ArgumentParser(); a.add_argument('dir'); a.add_argument('--only'); a.add_argument('--draft', action='store_true'); a.add_argument('--w', type=int, default=1600); a.add_argument('--spp', type=int, default=96); A = a.parse_args()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene import *
if A.draft: A.w, A.spp = 640, 24
TREES = [o for o in O if o.instance_collection and o.instance_collection.name == 'tree']
V = json.load(open(f'{A.dir}/shots.json')); out = f'{PH}/shots'; os.makedirs(out, exist_ok=True)
for k, v in V.items():
    if A.only and k not in A.only.split(','): continue
    f = f'{out}/{k}.jpg'
    if not A.draft and os.path.exists(f): continue
    light(v.get('light', 'dusk')); hid = [o for g in v.get('hide', []) for o in (TREES if g == 'trees' else PART.get(g, [])) if not o.hide_render]; [setattr(o, 'hide_render', True) for o in hid]
    aim(v['p'], v['l'], v.get('lens', 18), v.get('upright', True)); shoot(f, A.w, round(A.w * 9 / 16), A.spp, v.get('bright', .5)); [setattr(o, 'hide_render', False) for o in hid]
