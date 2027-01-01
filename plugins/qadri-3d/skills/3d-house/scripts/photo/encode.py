"""Web copies of the renders: python encode.py <photo folder> <site img folder>. Prints a JSON list of what exists."""
import glob, json, os, sys
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
src, out = sys.argv[1:3]; R = {'stills': [], 'panos': [], 'd': 0, 'm': 0}; jobs = []; AV = bool(__import__('PIL.features', fromlist=['x']).check('avif')); R['ext'] = 'avif' if AV else 'webp'
def put(f, o, w, q, **k):
    if os.path.exists(o) and os.path.getmtime(o) > os.path.getmtime(f): return
    im = Image.open(f).convert('RGB'); im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS) if im.width > w else im; os.makedirs(os.path.dirname(o), exist_ok=True); im.save(o, quality=q, **k)
for kind in ('stills', 'panos'):
    for f in sorted(glob.glob(f'{src}/{kind}/*.jpg')):
        n = os.path.basename(f)[:-4]; w, h = Image.open(f).size; R[kind].append([n, w, h])
        jobs += [(f, f'{out}/{n}.webp', 1920, 84), (f, f'{out}/{n}-800.webp', 800, 80)] if kind == 'stills' else [(f, f'{out}/360/{n}.webp', 4096, 82)]
for s in 'dm':
    F = sorted(q for q in glob.glob(f'{src}/story-{s}/*.jpg') if os.path.basename(q)[0] != '_'); R[s] = len(F)
    for i, f in enumerate(F): jobs += [(f, f'{out}/build/{s}-{i:03d}.{R["ext"]}', 1600 if s == 'd' else 900, 58 if AV else 72)] + ([(f, f'{out}/build/{s}-{i:03d}.webp', 1280, 76)] if AV else [])
with ThreadPoolExecutor(4) as ex: list(ex.map(lambda j: put(*j), jobs))
print(json.dumps(R))
