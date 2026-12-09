// Proves every scroll-scrubbed video on a page really scrubs, in a real browser,
// and that the words on top of it can be read.
//
//   node check-scrub.mjs http://localhost:4321/            (dev server running)
//   node check-scrub.mjs http://localhost:4321/ "[data-scrub] video"
//
// For each video it scrolls through its section with the mouse wheel (so Lenis
// and other smooth scrollers behave as they do for a person) and checks:
//   1. currentTime rises at 0 / 25 / 50 / 75 / 100 % and falls again on the way back
//   2. the pixels on screen change too (a frame that never paints is the iOS-style failure)
//   3. the end lands near the last frame, without running off it
//   4. smoothness: during one continuous scroll the film never freezes for more than
//      250 ms while the page moves (one re-run before it fails; long frames are reported)
//   5. contrast: every line of text visible over the film, measured against the real
//      pixels behind it at each step (WCAG: 4.5:1, or 3:1 for large text)
//   6. no console errors or failed media requests, and how long the first frame took
// Then it repeats at phone size with touch, and once with reduced motion, where
// the film must stay still on its poster. Exit code 1 on any failure.
import { createHash } from 'node:crypto';
import { createRequire } from 'node:module';
import path from 'node:path';

// Resolve Playwright from the project this is run in (or NODE_PATH), not from this file.
const { chromium } = createRequire(path.join(process.cwd(), 'x.js'))('playwright');

const url = process.argv[2] ?? 'http://localhost:4321/';
const selector = process.argv[3] ?? '[data-scrub] video';
const STALL_MS = 250;
let failures = 0;
const fail = (msg) => { failures++; console.log(`  FAIL ${msg}`); };
const pass = (msg) => console.log(`  ok   ${msg}`);
const info = (msg) => console.log(`  ..   ${msg}`);

async function scrollToY(page, y) {
  for (let i = 0; i < 30; i++) {
    const d = y - (await page.evaluate(() => scrollY));
    if (Math.abs(d) < 3) break;
    await page.mouse.wheel(0, Math.max(-1500, Math.min(1500, d)));
    await page.waitForTimeout(120);
  }
  // Settle: scroll position and the film's clock both stop moving.
  let last = '';
  for (let i = 0; i < 40; i++) {
    await page.waitForTimeout(150);
    const now = await page.evaluate(
      (s) => `${Math.round(scrollY)}|${[...document.querySelectorAll(s)].map((v) => v.currentTime.toFixed(3)).join()}`,
      selector,
    );
    if (now === last) return;
    last = now;
  }
}

// Contrast of every visible text element in `section` against the pixels behind it.
async function measureContrast(page, sectionHandle) {
  const items = await sectionHandle.evaluate((section) => {
    const out = [];
    let n = 0;
    const visibleOpacity = (el) => {
      let o = 1;
      for (let e = el; e && e !== document.documentElement; e = e.parentElement) {
        const cs = getComputedStyle(e);
        if (cs.visibility === 'hidden' || cs.display === 'none') return 0;
        o *= Number(cs.opacity);
      }
      return o;
    };
    section.querySelectorAll('*').forEach((el) => {
      const ownText = [...el.childNodes].some((c) => c.nodeType === 3 && c.textContent.trim());
      if (!ownText || visibleOpacity(el) < 0.6) return;
      const r = el.getBoundingClientRect();
      if (r.width < 4 || r.height < 4 || r.bottom < 0 || r.top > innerHeight || r.right < 0 || r.left > innerWidth) return;
      const cs = getComputedStyle(el);
      el.setAttribute('data-cc', String(n));
      const size = parseFloat(cs.fontSize), weight = Number(cs.fontWeight) || 400;
      out.push({
        id: n++, color: cs.color, large: size >= 24 || (size >= 18.66 && weight >= 700),
        box: { x: Math.max(0, r.left), y: Math.max(0, r.top), w: Math.min(innerWidth, r.right) - Math.max(0, r.left), h: Math.min(innerHeight, r.bottom) - Math.max(0, r.top) },
        text: [...el.childNodes].filter((c) => c.nodeType === 3).map((c) => c.textContent).join('').trim().slice(0, 40),
      });
    });
    return out;
  });
  if (!items.length) return [];
  // Screenshot the screen with the text made invisible, so only the background remains.
  await page.addStyleTag({ content: '[data-cc]{color:transparent!important;text-shadow:none!important;-webkit-text-fill-color:transparent!important}' }).then((h) => h.evaluate((s) => s.setAttribute('data-cc-style', '')));
  const png = (await page.screenshot()).toString('base64');
  await page.evaluate(() => {
    document.querySelector('[data-cc-style]')?.remove();
    document.querySelectorAll('[data-cc]').forEach((e) => e.removeAttribute('data-cc'));
  });
  return page.evaluate(async ({ png, items }) => {
    const img = new Image();
    img.src = `data:image/png;base64,${png}`;
    await img.decode();
    const k = img.naturalWidth / innerWidth;
    const c = document.createElement('canvas');
    c.width = img.naturalWidth; c.height = img.naturalHeight;
    const g = c.getContext('2d', { willReadFrequently: true });
    g.drawImage(img, 0, 0);
    const lin = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
    const lum = (r, gg, b) => 0.2126 * lin(r) + 0.7152 * lin(gg) + 0.0722 * lin(b);
    // Computed colours are not always rgb(): Tailwind 4 tokens come back as oklch(...) or
    // color(srgb ...). Paint the colour on a 1 px canvas and read it back as sRGB bytes.
    const probe = Object.assign(document.createElement('canvas'), { width: 1, height: 1 }).getContext('2d', { willReadFrequently: true });
    const rgba = (css) => {
      probe.clearRect(0, 0, 1, 1);
      probe.fillStyle = css;
      probe.fillRect(0, 0, 1, 1);
      const [r, gg, b, a] = probe.getImageData(0, 0, 1, 1).data;
      return [r, gg, b, a / 255];
    };
    return items.map((it) => {
      const [r, gg, b, a] = rgba(it.color);
      const d = g.getImageData(Math.round(it.box.x * k), Math.round(it.box.y * k), Math.max(1, Math.round(it.box.w * k)), Math.max(1, Math.round(it.box.h * k))).data;
      // The background at its brightest (90th percentile) and darkest (10th) decides the worst case.
      const px = [];
      for (let i = 0; i < d.length; i += 16) px.push([d[i], d[i + 1], d[i + 2]]);
      px.sort((p, q) => lum(...p) - lum(...q));
      const bright = px[Math.floor(px.length * 0.9)], dark = px[Math.floor(px.length * 0.1)];
      const ratio = (bg) => {
        const t = [r, gg, b].map((v, j) => v * a + bg[j] * (1 - a)); // text colour with its alpha over this background
        const L1 = lum(...t), L2 = lum(...bg);
        return (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05);
      };
      return { text: it.text, need: it.large ? 3 : 4.5, ratio: Math.min(ratio(bright), ratio(dark)) };
    });
  }, { png, items });
}

// One continuous scroll through the section, sampling every animation frame.
async function measureSmoothness(page, video, range) {
  await scrollToY(page, range.top);
  await video.evaluate((v) => {
    window.__samples = [];
    const tick = (t) => { window.__samples.push([t, scrollY, v.currentTime, v.duration || 0]); if (window.__samples.length < 4000) requestAnimationFrame(tick); };
    requestAnimationFrame(tick);
  });
  const steps = 80, dy = (range.end - range.top) / steps;
  for (let i = 0; i < steps; i++) { await page.mouse.wheel(0, dy); await page.waitForTimeout(40); }
  await page.waitForTimeout(800);
  const s = await page.evaluate(() => { const x = window.__samples; window.__samples = [].concat(); return x; });
  const gaps = s.slice(1).map((x, i) => x[0] - s[i][0]).sort((a, b) => a - b);
  let stall = 0, since = s[0];
  for (const x of s) {
    const [t, y, ct, dur] = x;
    const pinned = ct < 0.04 || (dur && ct > dur - 0.1);
    if (ct !== since[2] || pinned) { since = x; continue; }
    if (Math.abs(y - since[1]) > 2) stall = Math.max(stall, t - since[0]); // the page moved, the film did not
  }
  return { stall, p95: gaps[Math.floor(gaps.length * 0.95)] ?? 0, long: gaps.filter((g) => g > 50).length, frames: s.length };
}

async function run(label, contextOpts, reduced) {
  console.log(`\n${label}`);
  const started = Date.now();
  const browser = await chromium.launch();
  const context = await browser.newContext({ ...contextOpts, reducedMotion: reduced ? 'reduce' : 'no-preference' });
  const page = await context.newPage();
  const errors = [];
  page.on('console', (m) => m.type() === 'error' && errors.push(m.text()));
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('requestfailed', (r) => /\.(mp4|webm|mov)/.test(r.url()) && !/ERR_ABORTED/.test(r.failure()?.errorText ?? '') && errors.push(`${r.url()} ${r.failure()?.errorText}`));
  await page.goto(url, { waitUntil: 'load' });
  if (contextOpts.hasTouch) await page.touchscreen.tap(5, 5).catch(() => {}); // the first-touch unlock path

  const count = await page.locator(selector).count();
  if (!count) fail(`no element matches ${selector}`);
  if (count && !reduced) {
    const ms = await page.locator(selector).first().evaluate((v) => new Promise((res) => {
      const done = () => res(Math.round(performance.now()));
      if (v.readyState >= 2) done(); else { v.addEventListener('loadeddata', done, { once: true }); setTimeout(() => res(-1), 15000); }
    }));
    ms < 0 ? fail('the first film showed no frame within 15 s') : info(`first film ready ${ms} ms after navigation started`);
  }

  for (let i = 0; i < count; i++) {
    const video = page.locator(selector).nth(i);
    const section = await video.evaluateHandle((v) => v.closest('[data-scrub]') ?? v.parentElement);
    const range = await section.evaluate((s) => {
      const top = s.getBoundingClientRect().top + scrollY;
      return { top, end: top + s.offsetHeight - innerHeight };
    });
    const worst = new Map();
    const at = async (p) => {
      await scrollToY(page, range.top + (range.end - range.top) * p);
      const t0 = await video.evaluate((v) => v.currentTime);
      if (!reduced) {
        // Wait for metadata and data on lazy sources.
        await video.evaluate((v) => v.readyState >= 2 || new Promise((r) => v.addEventListener('loadeddata', r, { once: true }) || setTimeout(r, 8000)));
        await scrollToY(page, range.top + (range.end - range.top) * p);
      }
      for (const c of await measureContrast(page, section)) {
        const w = worst.get(c.text);
        if (!w || c.ratio < w.ratio) worst.set(c.text, { ...c, at: p });
      }
      if (reduced) return { p, t: t0, shot: '' }; // nothing loads or moves; the poster stands in
      const t = await video.evaluate((v) => v.currentTime);
      // A video that is still hidden or unpainted counts as a frame that did not change.
      const shot = (await video.isVisible()) ? createHash('sha1').update(await video.screenshot()).digest('hex') : `hidden-${p}`;
      if (shot.startsWith('hidden')) fail(`the video is not visible at ${Math.round(p * 100)}%`);
      return { p, t, shot };
    };

    const steps = [];
    for (const p of [0, 0.25, 0.5, 0.75, 1, 0.5, 0]) steps.push(await at(p));
    const { duration, src, seekable, full } = await video.evaluate(async (v) => ({
      duration: v.duration,
      src: v.currentSrc.startsWith('data:') ? 'inline data: URI' : v.currentSrc.split('/').pop(),
      seekable: v.seekable.length ? v.seekable.end(0) : 0,
      // A server that ignores Range requests makes the film unseekable.
      // (data: and blob: films are in memory, always seekable).
      full: /^https?:/.test(v.currentSrc) ? (await fetch(v.currentSrc, { headers: { Range: 'bytes=0-1' } })).status === 200 : false,
    }));
    console.log(`  video ${i + 1} (${src}, ${duration?.toFixed(2)} s): ${steps.map((s) => `${Math.round(s.p * 100)}%=${s.t.toFixed(2)}`).join('  ')}`);
    if (full || (src && !seekable)) fail('the server ignores Range requests (answers 200, not 206), so the browser cannot seek. Use a server with byte-range support.');

    const low = [...worst.values()].filter((c) => c.ratio < c.need);
    low.length
      ? low.forEach((c) => fail(`text "${c.text}" has ${c.ratio.toFixed(2)}:1 contrast at ${Math.round(c.at * 100)}% (needs ${c.need}:1)`))
      : worst.size && pass(`all ${worst.size} text elements readable (lowest ${Math.min(...[...worst.values()].map((c) => c.ratio)).toFixed(1)}:1)`);

    if (reduced) {
      steps.every((s) => s.t === 0) ? pass('stays on its first frame with reduced motion') : fail('moves although reduced motion is on');
      continue;
    }
    const fwd = steps.slice(0, 5), back = steps.slice(4);
    fwd.every((s, k) => k === 0 || s.t > fwd[k - 1].t) ? pass('time rises with scroll') : fail('time does not rise at every step');
    back.every((s, k) => k === 0 || s.t < back[k - 1].t) ? pass('time falls when scrolling back') : fail('time does not fall on the way back');
    new Set(fwd.map((s) => s.shot)).size === fwd.length ? pass('a different frame is painted at each step') : fail('the picture did not change at every step (frames not painting)');
    const last = fwd[4].t;
    last > duration - 0.25 && last < duration ? pass(`ends on the last frames (${last.toFixed(2)} of ${duration.toFixed(2)} s)`) : fail(`ends at ${last.toFixed(2)} of ${duration.toFixed(2)} s`);
    Math.abs(steps[2].t - steps[5].t) < 0.1 ? pass('same frame at 50% going down and coming back') : fail('50% shows a different frame on the way back');

    // Timing is noisy on a busy machine: measure again before calling it a freeze.
    let sm = await measureSmoothness(page, video, range);
    if (sm.stall > STALL_MS) {
      info(`froze for ${Math.round(sm.stall)} ms on the first pass; measuring again`);
      sm = await measureSmoothness(page, video, range);
    }
    sm.stall <= STALL_MS
      ? pass(`smooth: the film never froze while scrolling (longest pause ${Math.round(sm.stall)} ms; frame p95 ${Math.round(sm.p95)} ms, ${sm.long} of ${sm.frames} frames over 50 ms)`)
      : fail(`the film froze for ${Math.round(sm.stall)} ms while the page scrolled (limit ${STALL_MS} ms)`);
  }
  errors.length ? errors.forEach((e) => fail(`console: ${e}`)) : pass('no console errors or failed video requests');
  info(`${label} took ${((Date.now() - started) / 1000).toFixed(0)} s`);
  await browser.close();
}

await run('Desktop 1440x900', { viewport: { width: 1440, height: 900 } });
await run('Phone 390x844, touch', { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 1 });
await run('Reduced motion', { viewport: { width: 1440, height: 900 } }, true);
console.log(failures ? `\n${failures} check(s) failed` : '\nAll checks passed');
process.exit(failures ? 1 : 0);
