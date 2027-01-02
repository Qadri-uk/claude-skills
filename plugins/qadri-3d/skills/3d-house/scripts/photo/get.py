"""Download the CC0 materials, skies and models from Poly Haven into ~/.cache/3d-house (once per machine)."""
import json, os, sys, urllib.request as u
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
D = os.path.expanduser('~/.cache/3d-house')
TEX = 'laminate_floor_02 herringbone_parquet oak_veneer_01 marble_01 white_stucco red_brick_03 large_sandstone_blocks brown_planks_03 exterior_wall_cladding concrete_floor_02 concrete_floor_worn_001 wood_floor_deck leafy_grass asphalt_02 concrete_pavement gravel_floor brown_mud_dry excavated_soil_wall plywood weathered_planks corrugated_iron_02 poly_wool_herringbone roof_slates_02 clay_roof_tiles_02'.split()
HDR = ['kloofendal_48d_partly_cloudy_puresky', 'qwantani_dusk_2_puresky']; MOD = ['tree_small_02']
G = lambda x: u.urlopen(u.Request(x, headers={'User-Agent': 'asset-fetch'}), timeout=100).read()
J = lambda n: json.loads(G('https://api.polyhaven.com/files/' + n))
def save(p, url):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p): b = G(url); open(p + '.part', 'wb').write(b); os.replace(p + '.part', p)
def tex(n):
    if os.path.exists(f'{D}/tex/{n}_d.jpg'): return n
    f = J(n); col = 'Diffuse' if 'Diffuse' in f else next(k for k in f if k.lower().startswith(('col', 'diff')))
    for k, s in ((col, 'd'), ('nor_gl', 'n'), ('Rough', 'r')):
        if k in f: save(f'{D}/tex/{n}_{s}.jpg', f[k]['2k']['jpg']['url'])
    return n
def hdr(n):
    if not os.path.exists(f'{D}/tex/{n}.hdr'): save(f'{D}/tex/{n}.hdr', J(n)['hdri']['2k']['hdr']['url'])
    return n
def mod(n):
    if os.path.exists(f'{D}/mod/{n}/{n}.gltf'): return n
    g = J(n)['gltf']['1k']['gltf']; [save(f'{D}/mod/{n}/{k}', v['url']) for k, v in g['include'].items()]; save(f'{D}/mod/{n}/{n}.gltf', g['url']); return n
def safe(a):
    try: return a[0](a[1])
    except Exception as e: return f'{a[1]} FAILED {str(e)[:80]}'
r = list(ThreadPoolExecutor(6).map(safe, [(tex, n) for n in TEX] + [(hdr, n) for n in HDR] + [(mod, n) for n in MOD]))
means = {}
for n in TEX:   # average colour in linear light, so any texture can be tinted to the colour on the plan
    p = f'{D}/tex/{n}_d.jpg'
    if os.path.exists(p): a = np.asarray(Image.open(p).convert('RGB').resize((64, 64))) / 255; means[n] = [float(v) for v in np.where(a < .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4).mean((0, 1))]
json.dump(means, open(f'{D}/means.json', 'w')); bad = [x for x in r if 'FAILED' in x]; print(len(r) - len(bad), 'assets ready in', D, *bad, sep='\n'); sys.exit(bool(bad))
