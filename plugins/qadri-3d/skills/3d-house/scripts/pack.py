"""Pack this skill as 3d-house.skill beside its folder (a zip that Claude's skill upload accepts)."""
import os, re, sys, zipfile
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)));
# a // comment in the middle of a line switches off the code after it (see lessons.md): refuse to pack that
bad = [i for i, l in enumerate(open(f'{root}/assets/template.html', encoding='utf8'), 1) if (m := re.search(r'(?<![:"\'/])//(?!/)(.*)$', l)) and re.search(r'\b(const|let|return|function)\b [\w({\[]|=>|\w\([^)]*\);', m[1])]
if bad: sys.exit(f'WRONG code after a // comment in template.html, lines {bad}')
out = root + '.skill'; n = 0
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for d, D, F in os.walk(root):
        D[:] = [x for x in D if x != '__pycache__']
        for f in sorted(F):
            if not f.startswith('.'): z.write(os.path.join(d, f), os.path.relpath(os.path.join(d, f), os.path.dirname(root))); n += 1
print(f'{out}: {n} files, {os.path.getsize(out) / 1e6:.1f} MB')
