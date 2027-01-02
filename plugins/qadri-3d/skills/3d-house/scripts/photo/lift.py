"""Light atlas clean-up, run by bake.py (safe to run again).   usage: python lift.py <project>
The texels along a face's edge are measured right on the joint with the next wall, so some come out black and show as smudges.
Where the two outer texels of a face are much darker than the third, they take its light; real shadows are wider than that and stay."""
import glob, json, sys
import numpy as np
from PIL import Image
B = sys.argv[1] + '/photo/bake'; A = {}
def lift(a, u0, u1, v0, v1):
    x0, x1, y0, y1 = int(np.floor(u0 - .5)), int(np.ceil(u1 - .5)), int(np.floor(v0 - .5)), int(np.ceil(v1 - .5)); n = 0
    if x0 < 0 or y0 < 0 or x1 >= a.shape[1] or y1 >= a.shape[0]: return 0
    for t in (a[y0:y1 + 1, x0:x1 + 1], a[y0:y1 + 1, x0:x1 + 1].transpose(1, 0, 2)):
        if t.shape[1] < 9: continue
        for w in (t, t[:, ::-1]):
            ref = w[:, 3].astype(np.float32); lum = ref.max(1)
            for k in (2, 1, 0): bad = w[:, k].max(1) < lum * .85; w[bad, k] = (ref[bad] * .95).astype(np.uint8); n += bad.sum()
    return n
t = np.full((12, 12, 3), 100, np.uint8); t[:, 1] = 5; t[:, 6] = 5; lift(t, 1, 11, 1, 11); assert t[5, 1, 0] == 95 and t[5, 6, 0] == 5   # an edge line goes, a shadow inside stays
total = 0
for f in sorted(glob.glob(B + '/*_1.json')):
    J = json.load(open(f)); at = J['atlas']; raw = open(f.replace('.json', '.bin'), 'rb').read()
    if at not in A: A[at] = np.array(Image.open(f'{B}/tex/{at}.webp').convert('RGB'))
    a = A[at]; S = a.shape[0]
    for p in J['prims']:
        if p['mat']['kind'] in ('glass', 'mirror', 'emit', 'cap'): continue
        W = p['w']; uv = np.frombuffer(raw, np.float32, p['n'] * W, p['at']).reshape(-1, W)[:, 8:10] * S; ix = np.frombuffer(raw, np.uint32, p['i'], p['at'] + p['n'] * W * 4).reshape(-1, 3)
        r = np.arange(len(uv))
        while True:   # corners joined by triangles form one face
            m = r[ix].min(1); q = r.copy(); [np.minimum.at(q, ix[:, k], m) for k in range(3)]
            if (q == r).all(): break
            r = q
        T = uv[ix]; area = np.abs((T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 2, 0] - T[:, 0, 0]) * (T[:, 1, 1] - T[:, 0, 1])) / 2; tr = r[ix[:, 0]]
        for g in np.unique(tr):
            c = uv[r == g]; lo, hi = c.min(0), c.max(0)
            if area[tr == g].sum() > .97 * np.prod(hi - lo): total += lift(a, lo[0], hi[0], lo[1], hi[1])
for at, a in A.items(): Image.fromarray(a).save(f'{B}/tex/{at}.webp', quality=92)
print('LIFT', total, 'edge texels in', len(A), 'atlases')
