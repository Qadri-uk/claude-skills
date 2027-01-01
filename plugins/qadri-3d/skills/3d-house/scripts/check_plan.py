#!/usr/bin/env python3
"""Check plan.json for reading mistakes and draw it back as plan_check.svg to lay beside the architect's sheet.
usage: python3 check_plan.py plan.json      exit 1 when something is WRONG"""
import json, re, sys, os
from collections import defaultdict
P = json.load(open(sys.argv[1])); ft = P.get('units') == 'ft'; U = .3048 if ft else 1; bad = []; note = []
FL = P.get('floors') or [dict(name='Ground Floor', rooms=P.get('rooms', []), openings=P.get('openings', []), stairs=P.get('stairs', []))]
OPEN = {'balcony', 'terrace', 'porch', 'deck', 'patio', 'roofgarden'}; e = .06 / U
wrong = bad.append; say = note.append; f = lambda v: f'{v:.2f}'.rstrip('0').rstrip('.')
def size_of(t):   # "15' × 8'6"" -> (15, 8.5); "4.2 x 3 m" -> (4.2, 3)
    p = re.split(r'\s*[×xX]\s*', t.replace('”', '"').replace('’', "'"))
    if len(p) != 2: return None
    def one(s):
        m = re.match(r"\s*(\d+(?:\.\d+)?)\s*'\s*(?:-?\s*(\d+(?:\.\d+)?)\s*\"?)?", s)
        if m: return float(m[1]) + float(m[2] or 0) / 12
        m = re.match(r'\s*(\d+(?:\.\d+)?)', s); return float(m[1]) if m else None
    a = [one(x) for x in p]; return a if None not in a else None
def touch(r, o):
    x, y = o['x'], o['y']; h = (abs(y - r['y']) < e or abs(y - r['y'] - r['d']) < e) and r['x'] - e < x < r['x'] + r['w'] + e
    v = (abs(x - r['x']) < e or abs(x - r['x'] - r['w']) < e) and r['y'] - e < y < r['y'] + r['d'] + e; return h or v
front = [o for F in FL for o in F.get('openings', []) if o.get('front')]
if len(front) != 1: wrong(f'{len(front)} openings are marked "front": exactly one front door is needed')
total = 0; links = defaultdict(set)
for i, F in enumerate(FL):
    R = F['rooms']; n = F['name']; names = [r['name'] for r in R]
    span = {}   # an L-shaped room is several rectangles with one name
    for r in R:
        a = span.setdefault(r['name'], [r['x'], r['y'], r['x'] + r['w'], r['y'] + r['d'], 0]); a[:] = [min(a[0], r['x']), min(a[1], r['y']), max(a[2], r['x'] + r['w']), max(a[3], r['y'] + r['d']), a[4] + 1]
    for r in R:
        t = r.get('type', 'other').lower()
        if r['w'] <= 0 or r['d'] <= 0: wrong(f'{n}: {r["name"]} has no size')
        if t not in OPEN and t != 'void': total += r['w'] * r['d']
        s = size_of(r['size']) if r.get('size') else None
        if s:   # clear size on the drawing against centre-line size here: walls add up to about 1 ft / 0.3 m
            g = span[r['name']]; a, b = sorted(s), sorted((g[2] - g[0], g[3] - g[1]) if g[4] > 1 else (r['w'], r['d']))
            if any(not -.12 / U < q - p < .55 / U for p, q in zip(a, b)): (say if t in OPEN else wrong)(f'{n}: {r["name"]} is drawn {f(b[0])} × {f(b[1])} but the sheet says {r["size"]}')
        if t == 'bedroom' and min(r['w'], r['d']) * U < 2.3: say(f'{n}: {r["name"]} is only {min(r["w"], r["d"]) * U:.1f} m across')
        if t in ('wc', 'bathroom') and min(r['w'], r['d']) * U < .8: wrong(f'{n}: {r["name"]} is too narrow to use')
        if t not in ('void', 'roofgarden') and t not in OPEN and not any(touch(r, o) for o in F.get('openings', []) if o['kind'] != 'window') and not F.get('stairs') and i == 0: wrong(f'{n}: {r["name"]} has no door')
    for a in range(len(R)):
        for b in range(a):
            p, q = R[a], R[b]; ox = min(p['x'] + p['w'], q['x'] + q['w']) - max(p['x'], q['x']); oy = min(p['y'] + p['d'], q['y'] + q['d']) - max(p['y'], q['y'])
            if ox > e and oy > e: wrong(f'{n}: {p["name"]} and {q["name"]} overlap by {f(ox)} × {f(oy)}')
            if (-.5 / U < ox < -e and oy > 1 / U) or (-.5 / U < oy < -e and ox > 1 / U): say(f'{n}: a {f(-min(ox, oy))} wide gap between {p["name"]} and {q["name"]}: make them share the wall line')
    for o in F.get('openings', []):
        T = [k for k, r in enumerate(R) if touch(r, o)]
        if not T: wrong(f'{n}: {o["kind"]} at {o["x"]}, {o["y"]} is not on a wall'); continue
        if o['kind'] != 'window' and len(T) > 1:
            for a in T:
                for b in T:
                    if a != b: links[(i, a)].add((i, b))
        if o['kind'] == 'door' and o.get('w', 3 if ft else .9) * U < .55: wrong(f'{n}: door at {o["x"]}, {o["y"]} is only {o["w"] * U * 100:.0f} cm wide')
        if o['kind'] == 'window' and len([k for k in T if R[k].get('type') not in OPEN | {'void'}]) > 1 and not o.get('internal'): say(f'{n}: window at {o["x"]}, {o["y"]} is between two rooms, not in an outside wall')
    for s in F.get('stairs', []):
        seg = s.get('flights') or [s]; xs = [q['x'] for q in seg] + [q['x'] + q['w'] for q in seg]; ys = [q['y'] for q in seg] + [q['y'] + q['d'] for q in seg]; pad = .5 / U
        near = lambda G: [k for k, r in enumerate(G) if r.get('type') != 'void' and r['x'] < max(xs) + pad and r['x'] + r['w'] > min(xs) - pad and r['y'] < max(ys) + pad and r['y'] + r['d'] > min(ys) - pad]
        if i + 1 >= len(FL): wrong(f'{n}: a stair goes up but there is no floor above'); continue
        over = lambda G: [k for k, r in enumerate(G) if r.get('type') != 'void' and any(q['x'] < r['x'] + r['w'] - e and q['x'] + q['w'] > r['x'] + e and q['y'] < r['y'] + r['d'] - e and q['y'] + q['d'] > r['y'] + e for q in seg)]   # a stair inside a room of its own is reached through that room's doors only
        A, B = over(R) or near(R), over(FL[i + 1]['rooms']) or near(FL[i + 1]['rooms'])
        if not A or not B: wrong(f'{n}: the stair does not reach a room ' + ('below' if not A else 'above'))
        for a in A:
            for b in B: links[(i, a)].add((i + 1, b)); links[(i + 1, b)].add((i, a))
        if any('from' in q for q in seg):
            if abs(seg[0].get('from', 0)) > 1e-6 or max(q.get('to', 1) for q in seg) < .9: wrong(f'{n}: stair flights must start at 0 and reach the floor above')
        H = (F.get('height') or P.get('floorHeight') or 3 / U) * U; run = sum((q['w'] if str(q.get('up', 'N'))[0] in 'EW' else q['d']) for q in seg if q.get('from') != q.get('to') or 'from' not in q) * U
        if 'from' in seg[0] and run / max(1, round(H / .18)) < .2: say(f'{n}: the stair is steep: about {run / round(H / .18) * 100:.0f} cm per tread')
if front:
    i0 = next(i for i, F in enumerate(FL) if front[0] in F.get('openings', [])); q = [(i0, k) for k, r in enumerate(FL[i0]['rooms']) if touch(r, front[0])]; seen = set(q)
    while q:
        for b in links[q.pop()] - seen: seen.add(b); q.append(b)
    for i, F in enumerate(FL):
        for k, r in enumerate(F['rooms']):
            if (i, k) not in seen and r.get('type') != 'void': wrong(f'{F["name"]}: {r["name"]} cannot be reached from the front door')
S = P.get('site')
if S:
    for F in FL:
        for r in F['rooms']:
            if r['x'] < S['x'] - 3 / U or r['y'] < S['y'] - 3 / U or r['x'] + r['w'] > S['x'] + S['w'] + 3 / U or r['y'] + r['d'] > S['y'] + S['d'] + 3 / U: wrong(f'{F["name"]}: {r["name"]} lies outside the plot')
    if not S.get('gates'): say('the plot has no gate')
if P.get('area'):
    m = re.search(r'[\d,.]+', P['area']); a = float(m[0].replace(',', '')) if m else 0
    if a and abs(total - a) / a > .12: say(f'rooms add up to {total:,.0f}, the sheet says {P["area"]}: check the walls, voids and terraces')
else: say(f'indoor area {total:,.0f} {"sq ft" if ft else "m²"}: compare with the schedule of areas if the sheet has one')
est = [r['name'] for F in FL for r in F['rooms'] if r.get('source') == 'estimated' and r.get('type') not in ('void', 'stair')]
if est: say('estimated, tell the owner: ' + ', '.join(est))
# ---- the plan drawn back
k = 11 if ft else 36; W = 0; out = []; esc = lambda s: str(s).replace('&', '&amp;').replace('<', '&lt;'); C = {'bathroom': '#d9eef2', 'wc': '#d9eef2', 'kitchen': '#fdebcf', 'bedroom': '#e6e2f5', 'closet': '#efe6d8', 'void': '#fff', 'terrace': '#e3efd9', 'balcony': '#e3efd9', 'roofgarden': '#e3efd9', 'stair': '#eee'}
allr = [r for F in FL for r in F['rooms']] + ([S] if S else []); x0 = min(r['x'] for r in allr) - 2; y0 = min(r['y'] for r in allr) - 6 / (1 if ft else 3); x1 = max(r['x'] + r['w'] for r in allr) + 2; y1 = max(r['y'] + r['d'] for r in allr) + 2
for F in FL:
    X = lambda v: W + (v - x0) * k; Y = lambda v: (v - y0) * k
    if S: out.append(f'<rect x="{X(S["x"])}" y="{Y(S["y"])}" width="{S["w"] * k}" height="{S["d"] * k}" fill="none" stroke="#999" stroke-dasharray="6 4"/>')
    for r in F['rooms']:
        out.append(f'<rect x="{X(r["x"])}" y="{Y(r["y"])}" width="{r["w"] * k}" height="{r["d"] * k}" fill="{C.get(r.get("type"), "#f7f4ee")}" stroke="#222" stroke-width="3"/>')
        cx, cy = X(r['x'] + r['w'] / 2), Y(r['y'] + r['d'] / 2); fs = min(12, max(6, r['w'] * k / max(6, len(r['name'])) * 1.7)); out.append(f'<text x="{cx}" y="{cy}" font-size="{fs:.0f}" text-anchor="middle">{esc(r["name"])}</text><text x="{cx}" y="{cy + fs + 2}" font-size="{fs * .85:.0f}" text-anchor="middle" fill="#555">{esc(r.get("size") or f(r["w"]) + " × " + f(r["d"]))}</text>')
    for s in F.get('stairs', []):
        for q in s.get('flights') or [s]: out.append(f'<rect x="{X(q["x"])}" y="{Y(q["y"])}" width="{q["w"] * k}" height="{q["d"] * k}" fill="#8883" stroke="#666" stroke-dasharray="3 2"/><text x="{X(q["x"] + q["w"] / 2)}" y="{Y(q["y"] + q["d"] / 2)}" font-size="13" text-anchor="middle">{dict(N="↑", S="↓", E="→", W="←")[str(q.get("up", "N"))[0].upper()]}</text>')
    for o in F.get('openings', []):
        w = o.get('w', 3 if ft else .9); hor = any((abs(o['y'] - r['y']) < e or abs(o['y'] - r['y'] - r['d']) < e) and r['x'] - e < o['x'] < r['x'] + r['w'] + e for r in F['rooms']); a, b = (w, 0) if hor else (0, w)
        out.append(f'<line x1="{X(o["x"] - a / 2)}" y1="{Y(o["y"] - b / 2)}" x2="{X(o["x"] + a / 2)}" y2="{Y(o["y"] + b / 2)}" stroke="{ {"window": "#2b8ad0", "door": "#d0492b"}.get(o["kind"], "#fff")}" stroke-width="6"/>')
    out.append(f'<text x="{X(x0 + 2)}" y="16" font-size="15" font-weight="bold">{esc(F["name"])}</text>'); W += (x1 - x0) * k
svg = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), 'plan_check.svg')
open(svg, 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{(y1 - y0) * k:.0f}" font-family="sans-serif"><rect width="100%" height="100%" fill="#fff"/>' + ''.join(out) + '</svg>')
for b in bad: print('WRONG ' + b)
for n in note: print('note  ' + n)
print(('ok    ' if not bad else '      ') + f'plan: {len(FL)} floors, {sum(len(F["rooms"]) for F in FL)} rooms, drawn back in {svg} (red doors, blue windows)')
sys.exit(1 if bad else 0)
