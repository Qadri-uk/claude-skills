// node shoot.cjs <film 1|2> <outdir> <w> <h> [frames=240] [only=comma list of frame idx]
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const [film, out, w, h, n = 240, only] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: +w, height: +h } });
  p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => m.type()==='error' && console.log('CONSOLE', m.text()));
  await p.goto('file://' + path.join(__dirname, 'render.html'));
  await p.evaluate(([w, h]) => film.setSize(w, h), [+w, +h]);
  const idx = only ? only.split(',').map(Number) : [...Array(+n).keys()];
  for (const i of idx) {
    const t0 = Date.now();
    const data = await p.evaluate(([i, n, f]) => { film.render(f, i / (n - 1)); return film.canvas.toDataURL('image/jpeg', 0.95); }, [i, +n, +film]);
    fs.writeFileSync(path.join(out, `f${String(i).padStart(4, '0')}.jpg`), Buffer.from(data.split(',')[1], 'base64'));
    if (idx.length < 20 || i % 20 === 0) console.log('frame', i, Date.now() - t0, 'ms');
  }
  await b.close();
})();
